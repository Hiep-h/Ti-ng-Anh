"""L27 weekly practice progress: pure reference, trusted server evidence only.
Activity is not proficiency. Never grade writing/speaking or predict an exam result.
"""
from datetime import date,timedelta,datetime
from zoneinfo import ZoneInfo
from vstep_strategy import require

SKILLS=('reading','listening','writing','speaking')
MIN_Q={'reading':20,'listening':15}
MIN_FAMILIES=2
TZ=ZoneInfo('Asia/Ho_Chi_Minh')

def valid_date(value):
    require(isinstance(value,str),'date string')
    return date.fromisoformat(value)

def summarize(user,today,attempts,planned_days=(),*,history_complete=False):
    require(isinstance(user,str) and bool(user) and type(today) is date,'user/date')
    require(type(history_complete) is bool,'history flag')
    start=today-timedelta(days=6);prev=start-timedelta(days=7)
    unique={}
    for a in attempts:
        require(a.get('owner_id')==user and a.get('verified') is True,'untrusted evidence')
        require(isinstance(a.get('id'),str) and bool(a['id']) and isinstance(a.get('family_id'),str) and bool(a['family_id']),'identity')
        require(isinstance(a.get('unit_id'),str) and bool(a['unit_id']) and type(a.get('version')) is int and a['version']>=1,'unit ref')
        require(a.get('skill') in SKILLS,'skill')
        day=valid_date(a['date']);require(day<=today,'future evidence')
        if a.get('submitted') is True:
            stamp=a.get('submitted_at')
            require(isinstance(stamp,str),'submission timestamp required')
            dt=datetime.fromisoformat(stamp)
            require(dt.tzinfo is not None and dt.astimezone(TZ).date()==day,'submission local date mismatch')
        if a['id'] in unique:
            require(a==unique[a['id']],'conflicting replay');continue
        unique[a['id']]=a
        if a.get('submitted') is True and a['skill'] in MIN_Q:
            require(type(a.get('correct')) is int and type(a.get('total')) is int and 0<=a['correct']<=a['total'] and a['total']>0,'MCQ evidence')
        if a.get('self_checked') is True:require(a['skill'] in ('writing','speaking') and a.get('submitted') is True,'self-check before submission')
    # Earliest submission per family across ALL history, then test independence:
    # a repeated/hinted attempt is still activity, but never fresh evidence.
    first={}
    for a in sorted(unique.values(),key=lambda v:(datetime.fromisoformat(v['submitted_at']).timestamp(),v['id']) if v.get('submitted') is True else (float('inf'),v['id'])):
        if a.get('submitted') is True:
            first.setdefault((a['skill'],a['family_id']),a['id'])
    def window(lo,hi):
        active=[a for a in unique.values() if lo<=valid_date(a['date'])<=hi and a.get('submitted') is True]
        d={'active_days':len({a['date'] for a in active}),'submissions':len(active),'skills':{}}
        for s in SKILLS:
            rows=[a for a in active if a['skill']==s]
            z={'submitted':len(rows),'distinct_families':len({a['family_id'] for a in rows})}
            if s in MIN_Q:
                eligible=[a for a in rows if first[(s,a['family_id'])]==a['id'] and a.get('independent') is True and a.get('hinted') is False and a.get('answer_seen') is False]
                q=sum(a['total'] for a in eligible);c=sum(a['correct'] for a in eligible)
                adequate=history_complete and len(eligible)>=MIN_FAMILIES and q>=MIN_Q[s]
                z.update(independent_families=len(eligible),correct=c,questions=q,accuracy_pct=round(100*c/q,1) if adequate else None,
                         evidence='practice_accuracy' if adequate else 'insufficient_evidence')
            else:
                z.update(self_checked=sum(a.get('self_checked') is True for a in rows),
                         recordings=sum(a.get('audio_saved') is True for a in rows) if s=='speaking' else None,
                         score=None,evidence='activity_only_not_proficiency')
            d['skills'][s]=z
        return d
    current=window(start,today);previous=window(prev,start-timedelta(days=1))
    # Plan completion is measured on locked, server-owned daily plans, not on client flags.
    days={}
    for p in planned_days:
        require(p.get('owner_id')==user and p.get('verified') is True,'untrusted plan')
        day=valid_date(p['date']);require(day<=today,'future plan')
        require(type(p.get('assigned')) is int and type(p.get('done')) is int and 0<=p['done']<=p['assigned'],'plan counts')
        if day in days:require(days[day]==p,'duplicate conflicting plan')
        days[day]=p
    relevant=[p for d,p in days.items() if start<=d<=today and p['assigned']>0]
    assigned=sum(p['assigned'] for p in relevant);done=sum(p['done'] for p in relevant)
    current['plan']={'days':len(relevant),'assigned':assigned,'done':done,'completion_pct':round(100*done/assigned,1) if assigned else None}
    recommendations=[]
    for s in MIN_Q:
        c=current['skills'][s];p=previous['skills'][s]
        c['delta_pp']=round(c['accuracy_pct']-p['accuracy_pct'],1) if c['accuracy_pct'] is not None and p['accuracy_pct'] is not None else None
        if c['accuracy_pct'] is None:recommendations.append({'skill':s,'action':'collect_fresh_practice','reason':'insufficient_independent_questions'})
        elif c['accuracy_pct']<70:recommendations.append({'skill':s,'action':'review_errors_then_fresh_practice','reason':'practice_accuracy_below_70'})
    for s in ('writing','speaking'):
        z=current['skills'][s]
        if z['distinct_families']<2:recommendations.append({'skill':s,'action':'complete_two_distinct_tasks','reason':'weekly_activity_target'})
        elif z['self_checked']<z['submitted']:recommendations.append({'skill':s,'action':'self_review_submitted_task','reason':'unchecked_submissions'})
    # Local practice targets are not CEFR or a pass threshold; planner may select one
    # action after due/resume with explicit time/budget, never override existing plan.
    return {'current':current,'previous':previous,'recommendations':recommendations,
            'window_days':7,'history_complete':history_complete,'api_calls':0,'not_proficiency':True,'not_cefr':True,'pass_prediction':None}
