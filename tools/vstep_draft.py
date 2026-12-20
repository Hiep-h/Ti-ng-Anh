#!/usr/bin/env python3
"""VLE draft editorial handoff. Never write answer keys into content/ or the repo.
Usage: python tools/vstep_draft.py check-public content-src/vstep/lo10.public.json
       python tools/vstep_draft.py export /outside/repo/units.json /outside/repo/export
Uses existing VLE v1 payload schema. Does not connect to Supabase.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

PUBLIC_FIELDS = {'id','family_id','version','status','split','skill','part','topic','target','origin','title','text','questions','audio_status','audio_path','prompt','options','ideas','follow_up','requirements','target_words'}
Q_PUBLIC = {'id','qtype','q','options'}
Q_PRIVATE = {'id','qtype','answer','explain_vi','evidence','evidence_quote','why_vi'}
EXPECTED = {('reading',None):4,('listening',1):8,('listening',2):3,('listening',3):3,
            ('speaking',1):2,('speaking',2):2,('speaking',3):2,('writing',1):2,('writing',2):2}
PROFILES = {10: EXPECTED, 11: {**EXPECTED, ('reading',None):6, ('speaking',1):4, ('speaking',2):4, ('speaking',3):4, ('writing',1):4, ('writing',2):4}}
PROFILES[12] = {**EXPECTED, ('speaking',1):3, ('speaking',2):3, ('speaking',3):3, ('writing',1):3, ('writing',2):3}
PROFILES[13] = PROFILES[12].copy()
PROFILES[14] = {("reading",None):8,("listening",1):8,("listening",2):3,("listening",3):3}
PROFILES[16] = {("reading",None):4,("writing",1):4,("writing",2):4}
PROFILES[19] = {("listening",1):32,("listening",2):12,("listening",3):12}
PROFILES[20] = {("speaking",1):3,("speaking",2):3,("speaking",3):3,("writing",1):6,("writing",2):6}
PROFILES[18] = {("reading",None):22}
PROFILES[15] = {("reading",None):4,("writing",1):3,("writing",2):3}
Q_COUNTS = {('reading',None):10,('listening',1):1,('listening',2):4,('listening',3):5}
FORBIDDEN = {'answer','script','translation_vi','evidence','evidence_quote','explain_vi','why_vi','guide','private_payload','transcript','model_answers'}
ROOT=Path(__file__).resolve().parents[1]

def need(ok,message):
    if not ok: raise ValueError(message)

def string(x):return isinstance(x,str) and bool(x.strip())

def recursively_safe(obj):
    if isinstance(obj,dict):
        need(not (set(obj)&FORBIDDEN), 'private field in public payload')
        for x in obj.values():recursively_safe(x)
    elif isinstance(obj,list):
        for x in obj:recursively_safe(x)

def validate(bank, private=False):
    need(set(bank)=={'schema_version','status','units'},'unknown bank field')
    need(bank.get('schema_version')==1 and bank.get('status')=='draft','bank must be draft schema 1')
    units=bank.get('units')
    need(isinstance(units,list),'units must be list')
    need(bool(units) and isinstance(units[0],dict),'bank must contain units')
    match=re.fullmatch(r'(?:R|L[123]|S[123]|W[12])-L(10|11|12|13|14|15|16|18|19|20)-\d{2}',str(units[0].get('id')))
    need(match is not None,'unknown lot')
    lot=int(match.group(1));expected=PROFILES[lot]
    counts=Counter();qids=set();ids=set();families=set();prompts=set();answers={}
    for u in units:
        uid=u.get('id')
        need(isinstance(uid,str) and re.fullmatch(rf'(?:R|L[123]|S[123]|W[12])-L{lot}-\d{{2}}',uid),f'invalid ID {uid}')
        need(uid not in ids and u.get('family_id')==uid and uid not in families,f'duplicate ID/family {uid}')
        ids.add(uid);families.add(uid)
        allowed_versions={1,2} if lot==18 or uid in {'W1-L16-01','W1-L16-03','W1-L16-04'} else {1}
        need(type(u.get('version')) is int and u['version'] in allowed_versions,f'{uid}: invalid draft version')
        need(u.get('status')=='draft' and u.get('split')=='practice' and u.get('origin')=='original_practice',f'{uid}: invalid status/split/origin')
        sk=u.get('skill');part=u.get('part');k=(sk,part)
        need(k in expected,f'{uid}: invalid skill/part');counts[k]+=1
        prefix={'reading':'R','listening':f'L{part}','speaking':f'S{part}','writing':f'W{part}'}[sk]
        need(uid.startswith(prefix+'-'),f'{uid}: skill/ID mismatch')
        need(string(u.get('topic')) and string(u.get('target')),f'{uid}: missing metadata')
        need(set(u)<=PUBLIC_FIELDS|({'script'} if private else set()),f'{uid}: unknown field')
        if k in Q_COUNTS:
            qs=u.get('questions');need(isinstance(qs,list) and len(qs)==Q_COUNTS[k],f'{uid}: question count')
            if sk=='reading':
                body=u.get('text');need(string(body) and 300<=len(body.split())<=550,f'{uid}: passage length')
                paragraphs={int(n):p for n,p in re.findall(r'\[(\d+)\]\s*(.*?)(?=\n\n\[\d+\]|\Z)',body,re.S)}
                need(sorted(paragraphs)==list(range(1,len(paragraphs)+1)),f'{uid}: paragraph numbering')
            else:
                need(u.get('audio_status')=='missing' and u.get('audio_path') is None,f'{uid}: unreviewed audio must not be ready')
                need('text' not in u,f'{uid}: transcript leak')
                body=u.get('script') if private else None
                if private:
                    ranges={1:(15,70),2:(100,220),3:(160,300)}
                    need(string(body) and ranges[part][0]<=len(body.split())<=ranges[part][1],f'{uid}: script length')
            for i,q in enumerate(qs,1):
                qid=q.get('id')
                need(qid==f'{uid}-Q{i:02}' and qid not in qids,f'{uid}: question ID')
                qids.add(qid)
                need(set(q)<=Q_PUBLIC|(Q_PRIVATE if private else set()),f'{qid}: invalid fields')
                need(string(q.get('q')) and string(q.get('qtype')),f'{qid}: missing question/type')
                opts=q.get('options');need(isinstance(opts,list) and len(opts)==4 and all(string(o) for o in opts) and len({o.strip().casefold() for o in opts})==4,f'{qid}: options')
                if private:
                    ans=q.get('answer')
                    need(type(ans) is int and 0<=ans<=3,f'{qid}: answer')
                    answers.setdefault(k,Counter())[ans]+=1
                    need(string(q.get('explain_vi')),f'{qid}: explanation')
                    if sk=='reading':
                        ev=q.get('evidence')
                        need(isinstance(ev,list) and bool(ev),f'{qid}: evidence')
                        for e in ev:
                            need(type(e.get('paragraph')) is int and e['paragraph'] in paragraphs and string(e.get('quote')) and e['quote'] in paragraphs[e['paragraph']],f'{qid}: evidence not found in paragraph')
                    else:
                        quote=q.get('evidence_quote')
                        need(string(quote) and quote in body,f'{qid}: evidence missing from script')
        else:
            need(string(u.get('prompt')) and u['prompt'] not in prompts,f'{uid}: prompt missing/duplicate')
            prompts.add(u['prompt'])
            need('questions' not in u and 'script' not in u,f'{uid}: open task contains answers')
            if sk=='speaking':
                if part==1:need(len(re.findall(r'^Topic [12]:',u['prompt'],re.M))==2 and len(re.findall(r'^[123]\. ',u['prompt'],re.M))==6,f'{uid}: Part 1 requires 2 topics, 6 questions')
                if part==2:need(len(u.get('options',[]))==3 and len(set(u['options']))==3,f'{uid}: Part 2 options')
                if part==3:need(len(u.get('ideas',[]))==3 and len(u.get('follow_up',[]))>=2,f'{uid}: Part 3 ideas and follow-up')
            if sk=='writing':
                need(u.get('target_words')==(120 if part==1 else 250),f'{uid}: word requirement')
                if part==1:need(len(u.get('requirements',[]))==3,f'{uid}: Task 1 requirements')
    if lot in (12,13,15,16):
        reading_words=sum(len(re.findall(r"\b[\w]+(?:['’-][\w]+)*\b",re.sub(r"\[\d+\]","",u['text']))) for u in units if u['skill']=='reading')
        need(1900<=reading_words<=2050, f'lot{lot} reading word total {reading_words}')
    if lot in (14,18):
        for start in ((1,5) if lot==14 else (1,5,9,13,17)):
            group=[u for u in units if u['skill']=='reading' and start<=int(u['id'].rsplit('-',1)[1])<start+4]
            need(len(group)==4, f'lot{lot} reading group IDs')
            words=sum(len(re.findall(r"\b[\w]+(?:['’-][\w]+)*\b",re.sub(r"\[\d+\]","",u['text']))) for u in group)
            need(1900<=words<=2050, f'lot{lot} reading group {start}: {words} words')
    if lot==18:
        need(ids=={f'R-L18-{i:02}' for i in range(1,23)},'lot18 reading ID coverage')
        need(Counter(u['target'].split()[0].split('–')[0] for u in units)==Counter({'B1':11,'B2':11}),'lot18 level coverage')
        for u in units:
            words=len(re.findall(r"\b[\w]+(?:['’-][\w]+)*\b",re.sub(r"\[\d+\]","",u['text'])))
            need(450<=words<=525,f"{u['id']}: lot18 individual word count {words}")
            types=Counter(q['qtype'] for q in u['questions'])
            need(set(types)<={'detail','inference','main_idea','vocabulary','reference','not_mentioned','purpose'} and all(types[t]>=1 for t in ('detail','inference','main_idea','vocabulary')),f"{u['id']}: subskill coverage")
    if lot in (19,20):
        expected_ids={f"{'L' if sk=='listening' else 'S' if sk=='speaking' else 'W'}{part}-L{lot}-{i:02}" for (sk,part),n in expected.items() for i in range(1,n+1)}
        need(ids==expected_ids,f'lot{lot}: ID coverage')
    need(counts==expected,f'coverage mismatch {counts}')
    if private:
        if lot in (14,18):
            for start in ((1,5) if lot==14 else (1,5,9,13,17)):
                a=Counter(q['answer'] for u in units if u['skill']=='reading' and start<=int(u['id'].rsplit('-',1)[1])<start+4 for q in u['questions'])
                need(a==Counter({0:10,1:10,2:10,3:10}),f'lot{lot} reading group {start}: unbalanced answers')
        for k,a in answers.items():
            need(set(a)==set(range(4)) and max(a.values())-min(a.values())<=1,f'{k}: unbalanced answer positions')
    else:recursively_safe(bank)
    return dict(units=len(units),questions=len(qids),by_skill=dict(Counter(u['skill'] for u in units)))

def project(bank):
    validate(bank,True)
    public=[];private=[]
    for u in bank['units']:
        p={k:v for k,v in u.items() if k in PUBLIC_FIELDS and k!='questions'}
        x={'id':u['id'],'version':u['version'],'questions':[]}
        if 'questions' in u:
            p['questions']=[{k:q[k] for k in ('id','qtype','q','options')} for q in u['questions']]
            x['questions']=[{k:v for k,v in q.items() if k in Q_PRIVATE} for q in u['questions']]
        if 'script' in u:x['script']=u['script']
        public.append(p);private.append(x)
    output=dict(schema_version=1,status='draft',units=public)
    validate(output)
    return output,private

def sql_seed(public, private):
    def quote(s):return "'"+str(s).replace("'","''")+"'"
    def j(d):return quote(json.dumps(d,ensure_ascii=False,separators=(',',':')))+'::jsonb'
    lines=['-- PRIVATE VLE editorial seed: no frontend or GitHub publication.','-- Import only after reviewing draft IDs in staging.','begin;','set local standard_conforming_strings = on;']
    for u,p in zip(public['units'],private):
        uid=quote(u['id']);fam=quote(u['family_id']);part='null' if u['part'] is None else str(u['part']);v=u['version']
        lines.append(f"insert into public.vle_families(family_id,split) values ({fam},'practice') on conflict do nothing;")
        lines.append(f"insert into public.vle_units(id,version,family_id,skill,part,topic,status,public_payload) values ({uid},{v},{fam},{quote(u['skill'])},{part},{quote(u['topic'])},'draft',{j(u)}) on conflict do nothing;")
        lines.append(f"insert into public.vle_unit_private(unit_id,unit_version,private_payload) values ({uid},{v},{j(p)}) on conflict do nothing;")
        # Abort entire transaction if a conflicting ID already contains different data.
        lines.append(f"do $$ begin if not exists(select 1 from public.vle_units where id={uid} and version={v} and family_id={fam} and skill={quote(u['skill'])} and part is not distinct from {part} and topic={quote(u['topic'])} and public_payload={j(u)}) or not exists(select 1 from public.vle_unit_private where unit_id={uid} and unit_version={v} and private_payload={j(p)}) or not exists(select 1 from public.vle_families where family_id={fam} and split='practice') then raise exception 'VLE conflicting ID: %', {uid}; end if; end $$;")
    return '\n'.join(lines+['commit;',''])

def dump(path,obj):path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['check-public','export']);p.add_argument('input',type=Path);p.add_argument('output',type=Path,nargs='?')
    a=p.parse_args();bank=json.loads(a.input.read_text(encoding='utf-8'))
    if a.action=='check-public':print(json.dumps(validate(bank)));return
    need(a.output is not None,'export requires outside-repo output');dest=a.output.resolve()
    need(not dest.is_relative_to(ROOT),'Do not export answer keys inside repository')
    dest.mkdir(parents=True,exist_ok=True);pub,priv=project(bank)
    dump(dest/'units.public.json',pub);dump(dest/'units.private.json',priv);(dest/f"seed_lot{pub['units'][0]['id'].split('-')[1][1:]}.sql").write_text(sql_seed(pub,priv),encoding='utf-8')
    print(json.dumps(validate(bank,True)))
if __name__=='__main__':main()
