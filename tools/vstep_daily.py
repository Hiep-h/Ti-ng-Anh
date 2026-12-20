"""Lot 24 pure daily planner reference. Trusted server inputs only; no IO/API."""
from datetime import date, timedelta
from copy import deepcopy
from math import isfinite
from vstep_strategy import LEVELS, require
from vstep_placement import eligible, BUDGETS
from vstep_srs import identity as review_identity, planner_profiles

VERSION=1
TIMEZONE='Asia/Ho_Chi_Minh'
SOURCES={'strategy','curriculum','grammar','vocab','vstep','toeic','dictation','shadowing'}
STEPS={'pending','in_progress','done','skipped','blocked'}
SKILLS={'foundation','vocabulary','grammar','reading','listening','writing','speaking'}
KINDS={'lesson','practice','drill'}
REVIEW_SOURCES=SOURCES|{'placement'}

def pair(c):
    require(isinstance(c.get('id'),str) and c['id'] and type(c.get('version')) is int and c['version']>=1,'identity')
    return c['id'],c['version']

def available(c):
    return eligible(c) and c.get('source') in SOURCES and c.get('kind') in KINDS and c.get('skill') in SKILLS and c.get('level') in LEVELS

def task_ref(c,kind,slot):
    id,ver=pair(c)
    return {'slot':slot,'kind':kind,'id':id,'version':ver,'source':c['source'],'skill':c.get('skill'),
            'minutes':c['minutes'],'state':'pending','attempt_id':None}

def build_day(user,today,budget,goal,profiles,candidates,completed,review_items,review_states,
              recent_families=(),carry=(),resume=None,revision=1,prerequisite_versions=None):
    """Trusted per-user snapshot. Store returned plan once per local day/revision.
    Carry is prior unfinished ID/version pairs, never historical task payloads.
    """
    require(isinstance(user,str) and user and type(today) is date and budget in BUDGETS and goal in LEVELS,'settings')
    require(type(revision) is int and revision>=1,'revision')
    tasks=[];remaining=budget;used=set();families=set();skills=set();warnings=[]
    done=set(tuple(x) for x in completed)
    require(all(len(x)==2 and isinstance(x[0],str) and type(x[1]) is int and x[1]>=1 for x in done),'completed')
    valid={}
    for c in candidates:
        if not available(c):continue
        ref=pair(c)
        require(ref not in valid,'duplicate candidate')
        require(type(c.get('minutes')) is int and c['minutes']>0 and isinstance(c.get('family_id'),str) and c['family_id'],'candidate metadata')
        valid[ref]=c
    registry=prerequisite_versions or {}
    def add(c,kind):
        nonlocal remaining
        require(type(c['minutes']) is int and c['minutes']>0,'duration')
        t=task_ref(c,kind,len(tasks)+1);tasks.append(t);remaining-=c['minutes'];used.add(pair(c))
        if c.get('family_id'):families.add(c['family_id'])
        if c.get('skill'):skills.add(c['skill'])
        return t
    if resume:
        # An existing authorized attempt may resume even when goal/budget changed.
        if eligible(resume) and resume.get('source') in REVIEW_SOURCES and resume.get('attempt_id'):
            t=add(resume,'resume');t['state']='in_progress';t['attempt_id']=resume['attempt_id']
        else:warnings.append('resume_unavailable')
    over=remaining<0
    reserved=max(0,min(remaining-2,budget//3));review_left=reserved
    review_count=0;due_count=0;due_served=0
    pool=[];review_seen=set();review_refs=set()
    for c in review_items:
        if not eligible(c):continue
        key=review_identity(c)
        require(key not in review_seen,'duplicate review item');review_seen.add(key)
        require(pair(c) not in review_refs,'duplicate review route across kinds');review_refs.add(pair(c))
        if key[0]=='error':require(c.get('source') in REVIEW_SOURCES,'error route source')
        require(type(c.get('minutes')) is int and c['minutes']>0,'review minutes')
        if pair(c) in used:continue
        st=review_states.get(key)
        if st is not None:
            require(review_identity(st)==key,'wrong review state')
            if not st.get('resolved') and date.fromisoformat(st['due_date'])<=today:
                pool.append((0,st['due_date'],0 if key[0]=='error' else 1,key,c));due_count+=1
        elif key[0]!='error':pool.append((1,'',0,key,c))
    long_due=[{'id':c['id'],'version':c['version'],'minutes':c['minutes'],
               'suggested_budget':next((b for b in sorted(BUDGETS) if b//3>=c['minutes']),None)}
              for fresh,_,_,key,c in pool if not fresh and c['minutes']>budget//3]
    if long_due:warnings.append('review_requires_longer_session')
    for fresh,_,_,key,c in sorted(pool,key=lambda x:x[:4]):
        if fresh and due_served<due_count:break
        if review_count>=BUDGETS[budget]:break
        if pair(c) in used or c['minutes']>review_left:continue
        source='vocab' if key[0]=='vocab' else 'grammar' if key[0]=='grammar' else c['source']
        # error source is a server-owned route identifier, not a stored answer.
        t=add(dict(c,source=source), 'new_review' if fresh else 'review')
        t['review_kind']=key[0]
        review_left-=c['minutes'];review_count+=1;due_served+=not fresh
    carry=set(tuple(x) for x in carry)
    recent=set(recent_families)
    def required(r):
        if isinstance(r,dict):return r.get('id'),r.get('version')
        return r,registry.get(r)
    def suitable(c):
        k=pair(c);p=profiles.get(c['skill'],{});entry=p.get('entry_level')
        if entry not in LEVELS:entry='A2' if c['skill'] in ('listening','writing','speaking') else 'A1'
        ceil=min(LEVELS.index(entry),LEVELS.index(goal))
        return (LEVELS.index(c['level'])<=ceil and k not in used and c['family_id'] not in families and
                c['family_id'] not in recent and k not in done and c['minutes']<=remaining-2 and
                all(required(r) in done for r in c.get('prerequisites',[])))
    def rank(c):
        ratio=profiles.get(c['skill'],{}).get('ratio')
        weak=ratio if type(ratio) in (int,float) and isfinite(ratio) and 0<=ratio<=1 else .5
        # prefer exact unfinished task; interleave; avoid always selecting A1 if profile is higher.
        entry=profiles.get(c['skill'],{}).get('entry_level')
        entry=entry if entry in LEVELS else ('A2' if c['skill'] in ('listening','writing','speaking') else 'A1')
        distance=abs(min(LEVELS.index(goal),LEVELS.index(entry))-LEVELS.index(c['level']))
        return (pair(c) not in carry,c['skill'] in skills,weak,distance,c['id'],c['version'])
    for _ in range(2):
        choices=[c for c in valid.values() if suitable(c)]
        if not choices:break
        c=min(choices,key=rank);add(c,c['kind'])
    if remaining>=2:
        add({'id':'daily-recap','version':1,'source':'local','skill':None,'minutes':2},'recap')
    if not any(t['kind'] not in ('recap','resume') for t in tasks):warnings.append('no_eligible_learning_task')
    if due_count>due_served:warnings.append('review_backlog')
    return {'user_id':user,'date':today.isoformat(),'timezone':TIMEZONE,'policy_version':VERSION,
            'revision':revision,'budget':budget,'goal':goal,'tasks':tasks,'remaining':max(0,remaining),
            'over_budget':over,'unserved_due':due_count-due_served,'long_due':sorted(long_due,key=lambda x:(x['id'],x['version'])),'warnings':warnings,'api_calls':0}

def get_or_build(user,today,stored,**kwargs):
    """Stable on refresh. No implicit replan on profile updates/settings changes."""
    if stored is not None:
        require(stored['user_id']==user and stored['date']==today.isoformat(),'wrong stored plan scope/date')
        return deepcopy(stored)
    return build_day(user,today,**kwargs)

def carry_pending(plan):
    return [(t['id'],t['version']) for t in plan['tasks'] if t['state'] in ('pending','blocked') and t['kind'] in KINDS]

def next_task(plan):
    for t in plan['tasks']:
        if t['state']=='in_progress':return deepcopy(t)
    for t in plan['tasks']:
        if t['state']=='pending':return deepcopy(t)
    return None

def update_task(plan,event,seen):
    """Atomic ledger + revision/CAS delegated to the caller. No client evidence trust."""
    require(event['user_id']==plan['user_id'] and event['date']==plan['date'] and isinstance(event['event_id'],str) and event['event_id'],'scope')
    if event['event_id'] in seen:return deepcopy(plan),False
    require(event['revision']==plan['revision'],'stale plan revision')
    result=deepcopy(plan);matches=[t for t in result['tasks'] if t['slot']==event['slot']]
    require(len(matches)==1,'slot')
    t=matches[0];require(pair(t)==(event['id'],event['version']),'task version')
    action=event['action'];state=t['state']
    if action=='start':
        require(state=='pending' and event.get('eligible') is True and not any(x['state']=='in_progress' for x in result['tasks']),'start eligibility/state')
        require(isinstance(event.get('attempt_id'),str) and event['attempt_id'],'attempt id')
        t.update(state='in_progress',attempt_id=event['attempt_id'])
    elif action=='complete':
        require(state=='in_progress' and event.get('attempt_id')==t['attempt_id'] and event.get('verified') is True,'completion evidence')
        types={'resume':{'submitted','lesson_complete','review_recorded','drill_complete'},'lesson':{'lesson_complete'},
               'practice':{'submitted'},'drill':{'drill_complete'},'review':{'review_recorded'},
               'new_review':{'review_recorded'},'recap':{'recap_confirmed'}}
        require(event.get('evidence_type') in types[t['kind']],'wrong evidence')
        t['state']='done'
    elif action in ('skip','block'):
        require(state in ('pending','in_progress') and isinstance(event.get('reason'),str) and event['reason'].strip(),'reason/state')
        # In-progress attempt retained separately; never delete a draft.
        t.update(state='skipped' if action=='skip' else 'blocked',reason=event['reason'])
    else:raise ValueError('unknown action')
    result['revision']+=1
    return result,True
