"""Lot 25 practice-form assembly and readiness reference, no API or DB.
Public practice is not a calibrated or secret exam. Server binds all evidence to user/version.
"""
from collections import Counter
from datetime import date,timedelta
from math import isfinite
from vstep_strategy import require
from vstep_placement import eligible

SKILLS=('reading','listening','writing','speaking')
PARTS={'reading':{None:4},'listening':{1:8,2:3,3:3},'writing':{1:1,2:1},'speaking':{1:1,2:1,3:1}}
MINUTES={'reading':60,'listening':40,'writing':60,'speaking':12}

def ref(u):
    require(isinstance(u.get('id'),str) and u['id'] and type(u.get('version')) is int and u['version']>=1,'unit ref')
    return u['id'],u['version']

def ready(u):
    return eligible(u) and u.get('split')=='practice' and u.get('skill') in SKILLS and (u['skill']!='listening' or u.get('audio_ready') is True)

def catalog(units):
    out={}
    for u in units:
        k=ref(u);require(k not in out,'duplicate unit/version');out[k]=u
    return out

def section_refs(section):
    ids=section['unit_ids'];vs=section['unit_versions']
    require(len(ids)==len(set(ids)) and set(ids)==set(vs) and all(type(v)==int and v>=1 for v in vs.values()),'section versions')
    return [(i,vs[i]) for i in ids]

def validate_form(g,units):
    require(g.get('split')=='practice' and isinstance(g.get('id'),str),'practice form')
    families=set();ids=set()
    for skill in SKILLS:
        section=g[skill];rs=section_refs(section)
        require(section['minutes']==MINUTES[skill],'duration')
        rows=[]
        for k in rs:
            require(k in units,'missing exact source version')
            u=units[k];require(u['skill']==skill and u.get('split')=='practice','wrong skill/split')
            require(u['id'] not in ids and isinstance(u.get('family_id'),str) and u['family_id'] and u['family_id'] not in families,'duplicate family/unit')
            families.add(u['family_id']);ids.add(u['id']);rows.append(u)
        require(Counter(u.get('part') for u in rows)==PARTS[skill],'part counts')
        if skill=='reading':
            require(all(len(u.get('questions',[]))==10 for u in rows) and section['questions']==40,'reading counts')
        if skill=='listening':
            require(all(len(u.get('questions',[]))=={1:1,2:4,3:5}[u['part']] for u in rows) and section['questions']==35,'listening counts')
    return len(ids)

def open_form(g,units,approved_form=False,sections=SKILLS):
    """No partial full form: missing approval, unit or audio yields explicit blockers.
    Each skill practice can be opened independently; never advertise partial as full.
    """
    require(g.get('split')=='practice','practice only')
    require(bool(sections) and len(set(sections))==len(sections) and set(sections)<=set(SKILLS),'sections')
    blocked=[];tasks=[]
    if approved_form is not True:blocked.append('form_not_approved')
    for skill in sections:
        section=g[skill];rs=section_refs(section);rows=[]
        for k in rs:
            u=units.get(k)
            if u is None or not ready(u) or u['skill']!=skill:blocked.append(f'{k[0]}@{k[1]}:unavailable')
            else:rows.append(u)
        if len(rows)==len(rs):
            try:
                require(Counter(u.get('part') for u in rows)==PARTS[skill],'parts')
                require(section['minutes']==MINUTES[skill],'minutes')
                require(len({u['family_id'] for u in rows})==len(rows),'duplicate family')
                if skill=='reading':require(all(len(u.get('questions',[]))==10 for u in rows),'reading counts')
                if skill=='listening':require(all(len(u.get('questions',[]))=={1:1,2:4,3:5}[u['part']] for u in rows),'listening counts')
            except (ValueError,KeyError):blocked.append(skill+':invalid_structure')
        tasks.extend({'id':i,'version':v,'skill':skill,'part':units[(i,v)].get('part'),'questions':len(units[(i,v)].get('questions',[]))} for i,v in rs if (i,v) in units)
    if len({x['id'] for x in tasks})!=len(tasks):blocked.append('duplicate_unit')
    fam=[units[(x['id'],x['version'])].get('family_id') for x in tasks if (x['id'],x['version']) in units]
    if None in fam or len(fam)!=len(set(fam)):blocked.append('duplicate_or_missing_family')
    return {'id':g['id'],'mode':'timed_practice','available':not blocked,'blocked':blocked,'units':[] if blocked else tasks,
            'sections':list(sections),'full_four_skills':set(sections)==set(SKILLS),'official_exam':False,'api_calls':0}

def quick_practice(units,recent_families=(),goal='B1'):
    """15-min estimate: one 10Q reading passage + four Part1 clips (14 MCQ).
    Reuse approved practice, never truncate a passage/audio or generate new questions.
    """
    require(goal in ('B1','B2'),'quick goal')
    recent=set(recent_families)
    rows=[u for u in units if ready(u) and u.get('family_id') and u['family_id'] not in recent
          and isinstance(u.get('target'),str) and u['target'].startswith(goal+' ')]
    key=lambda u:(u['id'],u['version'])
    reading=sorted((u for u in rows if u['skill']=='reading' and len(u.get('questions',[]))==10),key=key)
    listening=sorted((u for u in rows if u['skill']=='listening' and u.get('part')==1 and len(u.get('questions',[]))==1),key=key)
    distinct=[];seen={reading[0]['family_id']} if reading else set()
    for u in listening:
        if u['family_id'] in seen:continue
        distinct.append(u);seen.add(u['family_id'])
        if len(distinct)==4:break
    ok=bool(reading) and len(distinct)==4
    return {'available':ok,'mode':'quick_practice','estimate_minutes':15,'questions':14 if ok else 0,
            'units':[{'id':u['id'],'version':u['version'],'skill':u['skill'],'part':u.get('part'),'questions':len(u['questions'])} for u in [reading[0]]+distinct] if ok else [],
            'blocked':[] if ok else ['not_enough_approved_unseen_units'], 'official_exam':False,'api_calls':0}

def practice_report(assigned,results):
    """Score practice only with all expected exact units and trusted completed results.
    No W/S scores from self-check, missing audio or pending AI.
    """
    expected={(t['id'],t['version']):t for t in assigned}
    require(len(expected)==len(assigned),'duplicate assigned')
    actual={}
    for r in results:
        k=ref(r);require(k in expected and k not in actual and r['skill']==expected[k]['skill'] and r.get('part')==expected[k].get('part'),'result mismatch')
        actual[k]=r
    report={}
    for skill in SKILLS:
        ks=[k for k,t in expected.items() if t['skill']==skill]
        rows=[actual[k] for k in ks if k in actual]
        if not ks or len(rows)!=len(ks) or not all(r.get('submitted') is True and r.get('verified') is True for r in rows):
            report[skill]={'status':'incomplete','score':None};continue
        independent=all(r.get('independent') is True and r.get('answer_seen') is not True and r.get('hinted') is not True for r in rows)
        if skill in ('reading','listening'):
            require(all(type(r.get('correct')) is int and type(r.get('total')) is int and 0<=r['correct']<=r['total'] and r['total']>0 and r['total']==expected[ref(r)]['questions'] for r in rows),'MCQ evidence')
            score=10*sum(r['correct'] for r in rows)/sum(r['total'] for r in rows)
        else:
            total_parts=2 if skill=='writing' else 3
            if len(rows)!=total_parts or not all(r.get('rubric_reviewed') is True and r.get('rubric_version')==2 and type(r.get('score')) in (int,float) and isfinite(r['score']) and 0<=r['score']<=10 for r in rows):
                report[skill]={'status':'submitted_unscored','score':None};continue
            require(Counter(r.get('part') for r in rows)==dict.fromkeys(range(1,total_parts+1),1),'open parts')
            if skill=='speaking' and not all(r.get('audio_evidence') is True for r in rows):
                report[skill]={'status':'submitted_unscored','score':None};continue
            score=sum(r['score']*(2 if skill=='writing' and r['part']==2 else 1) for r in rows)/3
        report[skill]={'status':'scored_practice','score':round(score,2),'independent':independent}
    full=Counter(t['skill'] for t in assigned)=={'reading':4,'listening':14,'writing':2,'speaking':3}
    all_scored=full and all(report[s]['score'] is not None for s in SKILLS)
    return {'skills':report,'practice_mean':round(sum(report[s]['score'] for s in SKILLS)/4,2) if all_scored else None,
            'not_official':True,'not_cefr':True,'api_calls':0}

def readiness(reports,today):
    """Recent independent complete four-skill forms; no pass probability or CEFR.
    Two disjoint family sets + <=30d; strengths/gaps per skill, no official threshold.
    """
    require(type(today) is date,'date')
    selected=[];used=set()
    for r in sorted(reports,key=lambda r:(r['date'],r['id']),reverse=True):
        d=date.fromisoformat(r['date']);require(d<=today,'future report')
        fs=r.get('family_ids',[])
        if (today-d).days>30 or r.get('full_four_skills') is not True or r.get('timed') is not True or not fs or len(fs)!=23 or len(set(fs))!=23 or used.intersection(fs):continue
        s=r['report']['skills']
        if not all(s.get(k,{}).get('status')=='scored_practice' and s[k].get('independent') is True and type(s[k].get('score')) in (int,float) and isfinite(s[k]['score']) and 0<=s[k]['score']<=10 for k in SKILLS):continue
        selected.append(r);used.update(fs)
        if len(selected)==2:break
    averages={k:round(sum(r['report']['skills'][k]['score'] for r in selected)/len(selected),2) if selected else None for k in SKILLS}
    weakest=sorted(SKILLS,key=lambda k:(averages[k],k))[:2] if selected else []
    return {'status':'practice_evidence_available' if len(selected)>=2 else 'insufficient_evidence','forms':len(selected),
            'skills':averages,'priority_skills':weakest,'not_official':True,'not_cefr':True,'pass_prediction':None}

def grade_permission(attempt,request,cache_hit=False,busy=False,quota_remaining=0):
    """Reference gate, not an API call. Server owns all attempt, cap/cache facts.
    Caller must atomically reserve quota/lease before actual provider call.
    """
    if attempt.get('owner_id')!=request.get('user_id') or request.get('attempt_id')!=attempt.get('id'):
        return 'denied'
    if attempt.get('skill') not in ('writing','speaking') or attempt.get('submitted') is not True or attempt.get('authorized') is not True:
        return 'denied'
    if type(attempt.get('version')) is not int or attempt['version']<1 or request.get('version')!=attempt['version']:
        return 'denied'
    if request.get('action')!='grade_open_skill' or request.get('explicit_click') is not True:
        return 'no_call'
    if cache_hit:return 'cached'
    if busy:return 'busy'
    if type(quota_remaining) is not int or quota_remaining<=0:return 'quota'
    return 'reserve_and_grade'
