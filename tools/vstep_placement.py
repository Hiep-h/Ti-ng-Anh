"""Lot 22 diagnostic, personalized planner and error-review reference (no I/O to DB/API).
Inputs for grading and review must be server-authoritative. This is not production code.
"""
from pathlib import Path
from datetime import date, timedelta
from collections import Counter
import argparse, hashlib, json, math
from vstep_strategy import LEVELS, next_review, require, read

ROOT=Path(__file__).resolve().parents[1]
CORE=('grammar','vocabulary','reading')
BUDGETS={15:3,30:5,45:8,60:10}
SKILLS=('grammar','vocabulary','reading','listening','writing','speaking','foundation')
ALIAS={'discourse':'discourse_management'}

def validate(root=ROOT, keys_path=None):
    p=root/'content-src/vstep/placement'
    f=p/'diagnostic.public.json'
    d=read(f);policy=read(p/'policy.json')
    require(d['status']==policy['status']=='draft_review_required' and d['version']==policy['version']==policy['assessment']['version']==2,'version/status')
    require(d['scope']=='low_stakes_screening_not_cefr','scope')
    require(set(d)=={'schema_version','id','version','status','scope','estimated_minutes','passages','questions','listening_refs','open_tasks'},'unexpected public field')
    q=d['questions']; ids={x['id'] for x in q}
    require(len(q)==len(ids)==36,'36 questions')
    require(Counter((x['skill'],x['level']) for x in q)=={(s,l):3 for s in CORE for l in LEVELS},'distribution')
    passages={x['id']:x for x in d['passages']}
    require(len(passages)==4 and {p['level'] for p in passages.values()}==set(LEVELS),'passages')
    for x in q:
        require(set(x)=={'id','skill','level','tag','prompt','choices','passage_id'},'public leak/unknown field')
        require(len(x['choices'])==len(set(x['choices']))==4 and all(isinstance(c,str) and c.strip() for c in x['choices']),'options')
        require((x['skill']=='reading' and x['passage_id'] in passages and passages[x['passage_id']]['level']==x['level']) or (x['skill']!='reading' and x['passage_id'] is None),'passage ref')
    bank={u['id']:u for f in (root/'content-src/vstep').glob('lo*.public.json') for u in read(f)['units']}
    cnt=Counter()
    for r in d['listening_refs']:
        require(set(r)=={'id','version','level','requires_audio_ready','requires_approved'},'listening fields')
        u=bank[r['id']]
        require(u['skill']=='listening' and u['version']==r['version'] and u['target'].startswith(r['level']+' ') and r['requires_audio_ready'] is True and r['requires_approved'] is True,'listening eligibility')
        cnt[r['level']]+=len(u['questions'])
    require(len(d['listening_refs'])==len({r['id'] for r in d['listening_refs']})==6 and cnt=={'B1':6,'B2':6},'listening counts')
    require(Counter(t['skill'] for t in d['open_tasks'])=={'writing':2,'speaking':2},'open tasks')
    require(all(set(t)=={'id','skill','level','prompt','self_check'} and len(t['self_check'])==3 for t in d['open_tasks']),'open tasks fields')
    if keys_path:
        k=read(Path(keys_path));validate_keys(d,k,hashlib.sha256(f.read_bytes()).hexdigest())
    return {'core_mcq':36,'listening_refs':6,'listening_items':sum(cnt.values()),'open_tasks':4,'private_checked':bool(keys_path)}

def validate_keys(d,k,sha=None):
    require(k['id']==d['id'] and k['version']==d['version'],'key version')
    if sha is not None:require(k['public_sha256']==sha,'projection hash')
    ks=k['keys'];require(len(ks)==len({x['id'] for x in ks})==len(d['questions']) and {x['id'] for x in ks}=={x['id'] for x in d['questions']},'key coverage')
    require(all(type(x['answer_index'])==int and 0<=x['answer_index']<4 and len(x['explain_vi'])>2 for x in ks),'key range')
    require(Counter(x['answer_index'] for x in ks)==dict.fromkeys(range(4),9),'balanced keys')

def band_summary(counts, levels=LEVELS, threshold=2, total=3):
    """Only contiguous fully observed passed levels; incomplete remains unknown."""
    passed=None
    bands={}
    for lv in levels:
        c=counts.get(lv,{'answered':0,'correct':0})
        a,b=c['answered'],c['correct']
        require(type(a)==type(b)==int and 0<=b<=a<=total,'bad band result')
        bands[lv]={'answered':a,'correct':b,'total':total,'status':'unknown' if a<total else ('pass' if b>=threshold else 'review')}
    for lv in levels:
        if bands[lv]['status']!='pass':break
        passed=lv
    next_level=levels[0] if passed is None else levels[min(levels.index(passed)+1,len(levels)-1)]
    return {'observed_through':passed,'entry_level':next_level,'bands':bands,
            'confidence':'provisional' if all(b['status']!='unknown' for b in bands.values()) else 'incomplete',
            'not_cefr':True}

def grade_core(d,k,responses):
    validate_keys(d,k)
    q={x['id']:x for x in d['questions']};ks={e['id']:e for e in k['keys']}
    require(set(responses)<=set(q) and all(type(v)==int and 0<=v<4 for v in responses.values()),'invalid responses')
    profiles={s:{} for s in CORE};errors=[]
    for id,value in responses.items():
        item=q[id]; skill,lv=item['skill'],item['level']
        c=profiles[skill].setdefault(lv,{'answered':0,'correct':0});c['answered']+=1
        if value==ks[id]['answer_index']:c['correct']+=1
        else:errors.append({'item_id':id,'version':d['version'],'skill':skill,'level':lv,'tag':item['tag'],'family_id':item['passage_id'] or id})
    return {'skills':{s:band_summary(c) for s,c in profiles.items()},'errors':errors,'answered':len(responses),'no_cefr':True}

def listening_profile(trusted_counts):
    # No A1/A2 listening screening exists. Entry A2 below B1 is an orientation choice, not a measured band.
    p=band_summary(trusted_counts,('B1','B2'),4,6)
    if p['observed_through'] is None:p['entry_level']='A2' if p['bands']['B1']['status']=='review' else None
    p['foundation_not_measured']=True
    return p

def eligible(c):
    return c.get('approved') is True and c.get('authorized') is True and c.get('exact_version') is True and (not c.get('requires_audio') or c.get('audio_ready') is True)

def apply_review(state,event,seen_event_ids):
    """Reference state transition; caller persists event ledger atomically per user, never trusts client correctness."""
    require(event['source'] in ('diagnostic_scored','vle_scored','grammar_scored') and type(event['correct'])==bool and event['event_id'],'bad event')
    require(event['skill'] in SKILLS and type(event['version'])==int and event['version']>=1 and event['item_id'] and event['family_id'] and event['tag'],'bad item')
    today=date.fromisoformat(event['local_date'])
    if event['event_id'] in seen_event_ids:return state,False
    if state:
        require(all(state[k]==event[k] for k in ('item_id','version','skill','family_id')),'wrong item/state')
        require(today>=date.fromisoformat(state['last_date']),'out-of-order event')
    if state is None and event['correct']:return None,True
    if state and state.get('resolved') and event['correct']:return state,True
    v=dict(state or {k:event[k] for k in ('item_id','version','skill','family_id','tag')})
    v['tag']=ALIAS.get(v['tag'],v['tag'])
    if event.get('level') in LEVELS:v['level']=event['level']
    prior=v.get('step',0); same=v.get('last_date')==event['local_date']
    if not event['correct']:
        result=next_review(today,prior,'again')
        v.update(step=result['step'],due_date=result['due_date'],lapse_count=v.get('lapse_count',0)+1,success_days=[],resolved=False)
    elif event.get('independent') is not True or same or (v.get('due_date') and today<date.fromisoformat(v['due_date'])):
        # Same-session correction or early attempt cannot postpone a due review.
        pass
    else:
        days=list(v.get('success_days',[]));days.append(event['local_date'])
        result=next_review(today,prior,'good')
        v.update(step=result['step'],due_date=result['due_date'],success_days=days,resolved=len(set(days))>=2 and result['step']>=2)
    v.update(last_event_id=event['event_id'],last_date=event['local_date'])
    return v,True

def select_variant(error,candidates,max_level=None):
    ceiling=max_level or error.get('level')
    if ceiling not in LEVELS:return None
    matches=[c for c in candidates if eligible(c) and c.get('level') in LEVELS and LEVELS.index(c['level'])<=LEVELS.index(ceiling) and c.get('skill')==error['skill'] and ALIAS.get(error['tag'],error['tag']) in [ALIAS.get(t,t) for t in c.get('tags',[])] and c.get('family_id') and c['family_id']!=error['family_id']]
    return min(matches,key=lambda c:(LEVELS.index(c['level']),c['id'],c['version'])) if matches else None

def daily_plan(today,budget,profiles,candidates,completed,due,resume=None,prerequisite_versions=None):
    """Pure selection. candidates/dues are eligibility-projected for one user. Persist output/day in app."""
    require(type(today)==date and budget in BUDGETS,'budget/date')
    tasks=[];remaining=budget;used=set()
    def add(c,kind,minutes):
        nonlocal remaining
        require(type(minutes)==int and minutes>0,'minutes')
        if minutes>remaining:return False
        tasks.append({'kind':kind,'id':c['id'],'version':c['version'],'minutes':minutes,'skill':c.get('skill')});remaining-=minutes;used.add((c['id'],c['version']));return True
    if resume and eligible(resume):
        # Existing timed attempt is never truncated; if longer, resume-only with explicit over-budget.
        if resume['minutes']>budget:return {'tasks':[{'kind':'resume','id':resume['id'],'version':resume['version'],'minutes':resume['minutes'],'skill':resume.get('skill')}],'budget':budget,'remaining':0,'over_budget':True}
        add(resume,'resume',resume['minutes'])
    # reserve at least 2 minutes for recap when available; review quota cannot consume all remaining time
    review_limit=max(0,min(remaining-2,budget//3));spent=0;review_count=0
    for c in sorted(due,key=lambda c:(c['due_date'],0 if c.get('kind')=='error' else 1,c['id'],c['version'])):
        if not eligible(c) or c.get('resolved') or date.fromisoformat(c['due_date'])>today or (c['id'],c['version']) in used:continue
        if review_count>=BUDGETS[budget]:break
        if spent+c['minutes']>review_limit:continue
        if add(c,'review',c['minutes']):spent+=c['minutes'];review_count+=1
    completed=set(tuple(x) for x in completed)
    require(all(len(x)==2 and isinstance(x[0],str) and type(x[1])==int for x in completed),'completed must be exact (id, version) pairs')
    chosen_skills=set();chosen_families=set();n=0
    valid=[c for c in candidates if eligible(c)]
    byid={c['id']:c for c in valid}
    require(len(byid)==len(valid),'one authorized version per candidate ID')
    def done(c):return (c['id'],c['version']) in completed
    registry=dict(prerequisite_versions or {})
    require(all(isinstance(k,str) and k and type(v)==int and v>=1 for k,v in registry.items()),'invalid prerequisite registry')
    def prereq_pair(req):
        if isinstance(req,dict):
            require(set(req)=={'id','version'} and isinstance(req['id'],str) and type(req['version'])==int and req['version']>=1,'invalid prerequisite ref')
            return req['id'],req['version']
        require(isinstance(req,str) and req,'invalid prerequisite ID')
        return req,registry.get(req,byid.get(req,{}).get('version'))
    def prereq_done(req):
        return prereq_pair(req) in completed
    def weak(c):
        p=profiles.get(c['skill'],{})
        ratio=p.get('ratio')
        return ratio if type(ratio) in (float,int) and math.isfinite(ratio) and 0<=ratio<=1 else .5
    def matched(c):
        e=profiles.get(c['skill'],{}).get('entry_level')
        if e not in LEVELS:e='A2' if c['skill'] in ('listening','writing','speaking') else 'A1'
        return LEVELS.index(c['level'])<=LEVELS.index(e)
    def actionable(c, trail=()):
        if not matched(c) or not eligible(c) or (c['id'],c['version']) in used:return None
        if c['id'] in trail or (c.get('kind')=='lesson' and done(c)):return None
        for req in c.get('prerequisites',[]):
            if not prereq_done(req):
                ref_id,ref_version=prereq_pair(req)
                p=byid.get(ref_id);return actionable(p,trail+(c['id'],)) if p and p['version']==ref_version and p.get('kind')=='lesson' else None
        return c
    for _ in range(2):
        pool=[]
        for c in candidates:
            if not eligible(c):continue
            a=actionable(c)
            if not a or (a['id'],a['version']) in used or a.get('family_id',a['id']) in chosen_families or a['minutes']>remaining-2:continue
            # Sort by target weakness, then reward skill variety. Stable tie-break.
            pool.append((c['skill'] in chosen_skills,weak(c),LEVELS.index(a['level']),a['id'],a))
        if not pool:break
        _,_,_,_,a=min(pool,key=lambda x:x[:4])
        if add(a,'learn' if a.get('kind')=='lesson' else 'practice',a['minutes']):
            chosen_skills.add(a['skill']);chosen_families.add(a.get('family_id',a['id']));n+=1
    if remaining>=2:
        tasks.append({'kind':'recap','id':'daily-recap','version':1,'minutes':2,'skill':None});remaining-=2
    return {'tasks':tasks,'budget':budget,'remaining':remaining,'over_budget':False}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--keys',type=Path);a=p.parse_args()
    print(json.dumps(validate(a.root,a.keys),ensure_ascii=False))
