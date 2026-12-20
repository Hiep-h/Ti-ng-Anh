"""Validate Lot 21 teaching content and reference rules; no API, database or site changes."""
from pathlib import Path
from datetime import date, timedelta
from collections import Counter
import json
import math
import argparse

ROOT = Path(__file__).resolve().parents[1]
LEVELS = ('A1','A2','B1','B2')
SKILLS = {'foundation','reading','listening','writing','speaking'}
INTERVALS = (1,3,7,14,30)
RATINGS = {'again','hard','good','easy'}

def require(condition, msg):
    if not condition:
        raise ValueError(msg)

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def validate(root=ROOT):
    src=root/'content-src'
    d=src/'vstep/strategy'
    lessons=read(d/'lessons.json')
    policy=read(d/'policy.json')
    require(lessons['schema_version']==policy['schema_version']==1, 'schema')
    require(lessons['status']==policy['status']=='draft_review_required', 'draft required')
    us={}
    for f in (src/'vstep').glob('lo*.public.json'):
        for u in read(f)['units']:
            require(u['id'] not in us, f"duplicate bank {u['id']}")
            us[u['id']]=u
    grammar={u['id']:u for u in (read(p) for p in src.glob('gram_*.json')) if 'id' in u}
    decks={x['id']:x for x in (read(f) for f in src.glob('vocab_*.json'))}
    # The legacy .py deck is a special input in build_content.py; current links use JSON only.
    drill_levels={f"{bank}:{u['level']}" for f in src.glob('dictation_shadow_*.json') for bank in ('dictation','shadowing') for u in read(f).get(bank, [])}
    rows=lessons['lessons']
    ids={x['id']:x for x in rows}
    require(len(rows)==len(ids)==30,'30 unique lessons required')
    require(Counter(x['skill'] for x in rows)=={'foundation':6,'reading':8,'listening':6,'writing':5,'speaking':5}, 'skill distribution')
    seen=set()
    eligible_kinds={'vstep_unit','vocab_deck','grammar','drill_level','review_queue','error_queue','daily_plan','blueprint_selector'}
    for x in rows:
        key=x['id']
        require(x['version']==1 and x['skill'] in SKILLS and x['level'] in LEVELS, key+' metadata')
        require(5<=x['estimated_minutes']<=20, key+' duration')
        require(all(p in seen and LEVELS.index(ids[p]['level'])<=LEVELS.index(x['level']) for p in x['prerequisites']),key+' prerequisites order/level')
        seen.add(key)
        require(all(isinstance(x[k],str) and len(x[k].strip())>=10 for k in ('title_vi','objective_vi','worked_example','apply_vi')),key+' empty')
        require(len(x['steps_vi'])>=3 and len(x['common_errors_vi'])>=2, key+' depth')
        require(set(x['tags'])<=set(policy['error_tags'][x['skill']]), key+' tag')
        q=x['formative_check']; require(q['id']==key+'-check' and q['scope']=='public_learning_only', key+' formative scope')
        require(len(q['options'])==len(set(q['options']))==3 and type(q['answer_index'])==int and 0<=q['answer_index']<3, key+' options')
        require(len(q['question'])>10 and len(q['explain_vi'])>15, key+' formative explanation')
        require(x['complete_when']=={'check_correct':True,'apply_self_confirmed':True,'mastery_evidence':False},key+' mastery gate')
        require(bool(x['practice_links']),key+' missing practice')
        for r in x['practice_links']:
            k=r['kind'];v=r['id']
            require(k in eligible_kinds,key+' link kind')
            if k=='vstep_unit':
                require(v in us and us[v]['version']==r['version'] and us[v]['skill']==x['skill'] and us[v]['split']=='practice',key+' bad unit link')
                require(r['requires_approved'] is True and r['requires_audio']==(x['skill']=='listening'),key+' approval')
            elif k=='grammar':
                require(v in grammar and r['version']==grammar[v]['version'] and r['requires_approved'] is True,key+' grammar')
            elif k=='vocab_deck':
                require(v in decks and r['version']==decks[v]['version'] and r['requires_approved'] is True,key+' vocab')
            elif k=='drill_level':
                require(v in drill_levels,key+' drill')
            else:
                require(v in {'due-vocab','unresolved','mixed-practice','reading-40','listening-35'},key+' selector')
    require(Counter(x['formative_check']['answer_index'] for x in rows)=={0:10,1:10,2:10},'formative balance')
    route=policy['level_routes'];require(set(route)==set(LEVELS),'level routes')
    require(all(route[l]==[x['id'] for x in rows if x['level']==l] for l in LEVELS),'level route mismatch')
    for b in policy['daily_minutes']:
        require(sum(b[k] for k in ('review','grammar_error','weak_skill','secondary_skill','recap'))==b['total'],'budget')
    require([b['total'] for b in policy['daily_minutes']]==[15,30,45,60],'budget list')
    require(tuple(policy['review']['interval_days'])==INTERVALS,'intervals')
    require(set(policy['review']['ratings'])==RATINGS,'ratings')
    require(policy['planner']['api_calls_for_planner']==0,'planner must be offline')
    return {'lessons':len(rows),'by_skill':dict(Counter(x['skill'] for x in rows)), 'by_level':dict(Counter(x['level'] for x in rows)),
            'formative_checks':len(rows),'links':sum(len(x['practice_links']) for x in rows),'vstep_links':sum(r['kind']=='vstep_unit' for x in rows for r in x['practice_links'])}

def next_review(local_date, prior_step, rating, independent_successes=0, same_session_retry=False):
    """Pure reference, dates are already local; caller enforces dedup and retries."""
    require(type(local_date)==date and rating in RATINGS,'invalid review input')
    require(prior_step is None or (type(prior_step)==int and 0<=prior_step<len(INTERVALS)),'invalid step')
    require(type(independent_successes)==int and independent_successes>=0,'invalid successes')
    require(type(same_session_retry)==bool,'invalid retry')
    if same_session_retry or rating=='again' or prior_step is None:
        step=0
    elif rating=='hard':
        step=max(0,prior_step-1)
    else:
        step=min(len(INTERVALS)-1,prior_step+(2 if rating=='easy' and independent_successes>=2 else 1))
    return {'step':step,'interval_days':INTERVALS[step],'due_date':(local_date+timedelta(days=INTERVALS[step])).isoformat(),
            'queue_retry_after':2 if rating=='again' and not same_session_retry else None}

def mastery(attempts):
    """Independent unique family attempts in chronological order. Never CEFR."""
    families=set()
    last_ratios=[]
    score=None
    for a in attempts:
        ratio=a.get('ratio')
        if a.get('independent') is not True or a.get('complete') is not True or a.get('hinted') is True or a.get('formative') is True or a.get('evidence') is not True:
            continue
        family=a.get('family_id')
        if not isinstance(family,str) or not family or family in families:
            continue
        if type(ratio) not in (int,float) or not math.isfinite(ratio) or not 0<=ratio<=1:
            continue
        families.add(family)
        last_ratios=(last_ratios+[ratio])[-2:]
        score=ratio if score is None else .75*score+.25*ratio
    return {'families':len(families),'score':score,'advance':len(families)>=2 and score is not None and score>=.8 and min(last_ratios)>=.8}

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,default=ROOT)
    a=ap.parse_args()
    print(json.dumps(validate(a.root),ensure_ascii=False))
