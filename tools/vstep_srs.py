"""Lot 23 deterministic learning scheduler and mastery reference.
No DB/network; server must authenticate evidence and atomically persist ledger.
"""
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
from collections import defaultdict
from math import isfinite
from vstep_strategy import LEVELS, INTERVALS, RATINGS, require, next_review
from vstep_placement import eligible, ALIAS, BUDGETS

TIMEZONE = 'Asia/Ho_Chi_Minh'
POLICY_VERSION = 1
KINDS = ('vocab', 'grammar', 'error')
SKILLS = ('vocabulary','grammar','reading','listening','writing','speaking')
SOURCES = {'vocab':'vocab_recall', 'grammar':'grammar_scored', 'error':'error_scored'}
MASTERY_SOURCES = {'vocabulary':'vocab_scored','grammar':'grammar_scored','reading':'vle_scored','listening':'vle_scored','writing':'rubric_reviewed','speaking':'rubric_reviewed'}

def local_day(timestamp):
    require(isinstance(timestamp,datetime) and timestamp.utcoffset() is not None,'timezone-aware timestamp required')
    return timestamp.astimezone(ZoneInfo(TIMEZONE)).date()

def identity(x):
    require(x.get('kind') in KINDS and isinstance(x.get('id'),str) and x['id'] and type(x.get('version')) is int and x['version']>=1,'item identity')
    return x['kind'],x['id'],x['version']

def transition(state, event, seen):
    """Return (new state, accepted). Event and seen ledger scoped to authenticated user.
    One assessment can change step at most once per local day; wrong can reset at any time.
    Repeated network submissions return unchanged, including after newer events.
    """
    key=identity(event)
    require(event.get('source')==SOURCES[key[0]] and isinstance(event.get('event_id'),str) and event['event_id'],'event provenance')
    if event['event_id'] in seen:return state,False
    today=date.fromisoformat(event['local_date'])
    require(event['rating'] in RATINGS and type(event.get('independent')) is bool,'rating / independence')
    if key[0]=='error':
        require(event['rating'] in ('again','good'),'scored error binary only')
    if key[0]=='grammar':
        require(event['rating'] in ('again','good'),'scored grammar binary only')
    if state:
        require(identity(state)==key and state['policy_version']==POLICY_VERSION,'state identity/version')
        require(today>=date.fromisoformat(state['last_date']),'out-of-order event')
    v=dict(state or {'kind':key[0],'id':key[1],'version':key[2],'policy_version':POLICY_VERSION,
                     'step':None,'due_date':None,'lapses':0,'successes':0,'last_scheduled_date':None,
                     'last_date':None,'resolved':False})
    same=v['last_scheduled_date']==today.isoformat()
    early=v['due_date'] is not None and today<date.fromisoformat(v['due_date'])
    rating=event['rating']
    if state is None and key[0]=='error' and rating!='again':return None,True
    if rating=='again':
        # One lapse per local day, not per repeated attempt. Preserve earliest due on repeats.
        if v.get('last_lapse_date')!=today.isoformat():
            v['lapses']+=1;v['last_lapse_date']=today.isoformat()
        result=next_review(today,v['step'],'again')
        v.update(step=result['step'],due_date=result['due_date'],successes=0,resolved=False,last_scheduled_date=today.isoformat())
    elif event['independent'] and not same and not early and not v['resolved']:
        result=next_review(today,v['step'],rating,independent_successes=v['successes'])
        v.update(step=result['step'],due_date=result['due_date'],last_scheduled_date=today.isoformat())
        v['successes']=v['successes']+1 if rating in ('good','easy') else 0
        if key[0]=='error' and v['successes']>=2 and v['step']>=2:v['resolved']=True
    # First guided success should not create a fictitious scheduled review.
    if v['step'] is None:return state,True
    v.update(last_date=today.isoformat(),last_event_id=event['event_id'])
    return v,True

def review_queue(today,budget,items,states):
    """Choose eligible due reviews first, new items second. Caller persists daily plan.
    Time cap matches L22 planner; caller must not add duplicate review time.
    """
    require(type(today) is date and budget in BUDGETS,'budget/date')
    cap=BUDGETS[budget]; remaining=budget//3; result=[]
    candidates={}
    for c in items:
        if not eligible(c):continue
        key=identity(c)
        require(key not in candidates,'duplicate candidate')
        require(type(c.get('minutes')) is int and c['minutes']>0,'minutes')
        candidates[key]=c
    pool=[]
    for key,c in candidates.items():
        s=states.get(key)
        if s is not None:
            require(identity(s)==key and s['policy_version']==POLICY_VERSION,'state identity/version')
            if not s['resolved'] and date.fromisoformat(s['due_date'])<=today:
                pool.append((0,s['due_date'],0 if key[0]=='error' else 1,key,c))
        elif key[0]!='error':
            pool.append((1,'',0,key,c))
    due_count=sum(p[0]==0 for p in pool);served=0
    for fresh,_,_,key,c in sorted(pool,key=lambda p:p[:4]):
        # No new items while any eligible due reviews remain unserved.
        if fresh and served<due_count:break
        if len(result)>=cap:break
        if c['minutes']>remaining:continue
        result.append({'kind':key[0],'id':key[1],'version':key[2],'minutes':c['minutes'],'new':bool(fresh)})
        remaining-=c['minutes'];served+=not fresh
    return {'items':result,'unserved_due':due_count-served,'remaining_review_minutes':remaining}

def retry_allowed(other_distinct_items,previous_retries):
    require(type(other_distinct_items) is int and other_distinct_items>=0 and type(previous_retries) is int and previous_retries>=0,'retry counters')
    return other_distinct_items>=2 and previous_retries==0

def mastery_profile(events,today):
    """Compute per skill/tag/level from complete, truly independent scored attempts.
    First qualifying family per group only; sort by trusted time and ID. No CEFR estimate.
    """
    require(type(today) is date,'today')
    grouped=defaultdict(list);seen=set()
    for e in sorted(events,key=lambda e:(e['local_date'],e['event_id'])):
        eid=e['event_id']
        require(isinstance(eid,str) and eid,'event id')
        if eid in seen:continue
        seen.add(eid)
        day=date.fromisoformat(e['local_date'])
        require(day<=today,'future evidence')
        if e.get('source') not in MASTERY_SOURCES.values() or any(e.get(k) is not True for k in ('independent','complete','evidence')) or any(e.get(k) is True for k in ('hinted','formative','placement','self_rated','answer_seen')):continue
        skill,level=e.get('skill'),e.get('level')
        require(skill in SKILLS and level in LEVELS,'skill/level')
        # Open skills must have independent rubric-based evidence, never self rating or text-only guess.
        if e['source']!=MASTERY_SOURCES[skill]:continue
        tag=ALIAS.get(e.get('tag'),e.get('tag')); family=e.get('family_id');ratio=e.get('ratio')
        require(isinstance(tag,str) and tag and isinstance(family,str) and family,'evidence identity')
        require(type(ratio) in (int,float) and isfinite(ratio) and 0<=ratio<=1,'ratio')
        grouped[(skill,tag,level)].append((day,family,ratio))
    result=[]
    for (skill,tag,level),rows in sorted(grouped.items()):
        families=set();latest=[];score=None;last=None
        for day,family,ratio in rows:
            if family in families:continue
            families.add(family);latest=(latest+[ratio])[-2:]
            score=ratio if score is None else .75*score+.25*ratio;last=day
        stale=(today-last).days>30
        status='insufficient' if len(families)<2 else ('review_due' if stale else ('mastered' if score>=.8 and min(latest)>=.8 else 'learning'))
        result.append({'skill':skill,'tag':tag,'level':level,'families':len(families),'score':score,'latest_two':latest,
                       'last_evidence_date':last.isoformat(),'status':status,'advance':status=='mastered','not_cefr':True})
    return result


def migrate_l22_error(old):
    """One-time adapter for the L22 error notebook; do not run both schedulers.
    Keep original history/tag/family metadata outside the schedule projection.
    """
    step=old['step']
    require(type(step) is int and 0<=step<len(INTERVALS),'legacy step')
    due=date.fromisoformat(old['due_date'])
    scheduled=(due-timedelta(days=INTERVALS[step])).isoformat()
    require(scheduled<=old['last_date'],'legacy chronology')
    successes=len(set(old.get('success_days',[])))
    v={'kind':'error','id':old['item_id'],'version':old['version'],'policy_version':POLICY_VERSION,
       'step':step,'due_date':due.isoformat(),'lapses':old['lapse_count'],'successes':successes,
       'last_scheduled_date':scheduled,'last_date':old['last_date'],
       'resolved':old['resolved'],'last_event_id':old['last_event_id']}
    if step==0 and not successes:v['last_lapse_date']=scheduled
    identity(v)
    return v

def planner_profiles(placement, mastery_rows):
    """Attach observed mean to existing entry levels, never infer a new band.
    Only evidence at the entry level contributes; missing/insufficient remains unknown.
    """
    result={}
    for skill in SKILLS:
        entry=placement.get(skill,{}).get('entry_level')
        if entry not in LEVELS:entry=None
        rows=[r for r in mastery_rows if r['skill']==skill and r['level']==entry and r['status'] not in ('insufficient','review_due')]
        stale=sorted({r['tag'] for r in mastery_rows if r['skill']==skill and r['level']==entry and r['status']=='review_due'})
        result[skill]={'entry_level':entry,'ratio':sum(r['score'] for r in rows)/len(rows) if rows else None,
                       'review_due_tags':stale,
                       'observed_tags':len(rows),'not_cefr':True}
    return result
