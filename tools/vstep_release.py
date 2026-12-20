"""Verify the VSTEP v1.0 source snapshot and materialized private handoff, offline.
Never copy the private input into the website build or public repo.
"""
from pathlib import Path
from collections import Counter
import argparse, hashlib, json
from vstep_draft import project, recursively_safe, need
from vstep_exam import catalog, validate_form, SKILLS
from vstep_placement import validate as validate_placement

ROOT=Path(__file__).resolve().parents[1]

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def checked(root,row):
    p=root/row['local']
    need(p.is_file() and digest(p)==row['sha256'],f"missing/hash mismatch: {row['local']}")
    return p

def public_check(root=ROOT):
    m=json.loads((root/'content-src/vstep/release-v1/manifest.json').read_text())
    need(m['release']=='VSTEP-v1.0' and m['status']=='reviewed_source_handoff_not_deployed','release metadata')
    for row in m['source_files']:checked(root,row)
    return {'source_files':len(m['source_files'])}

def private_check(root,private,index,require_audio=False):
    m=json.loads(index.read_text())
    need(m['release']=='VSTEP-v1.0','private index')
    files=[r for r in m['files'] if not r.get('audio')]
    for r in files:checked(private,r)
    units=[];keys=[];guides={};models={}
    for pkg in m['unit_packages']:
        d=private/pkg['local']
        full=json.loads((d/'units.json').read_text())
        pub=json.loads((d/'units.public.json').read_text())
        priv=json.loads((d/'units.private.json').read_text())
        if pkg['local']=='legacy':
            need(isinstance(pub,list),'legacy public format')
            recursively_safe(pub)
            need(len(full['units'])==len(pub)==len(priv),'legacy coverage')
            for f,u,k in zip(full['units'],pub,priv):
                need((f['id'],f['version'])==(u['id'],u['version'])==(k['id'],k['version']),'legacy ref')
                need(len(f.get('questions',[]))==len(u.get('questions',[]))==len(k.get('questions',[])),'legacy question coverage')
                for a,b,c in zip(f.get('questions',[]),u.get('questions',[]),k.get('questions',[])):
                    need(a['id']==b['id']==c['id'] and a['answer']==c['answer'] and 0<=a['answer']<len(b['options']),'legacy key')
                if f['skill']=='listening':need(f['script']==k['script'],'legacy script')
        else:
            p,k=project(full)
            need(p==pub and k==priv,'projection mismatch '+pkg['local'])
            need((d/'units.public.json').read_bytes()==(root/pkg['public']).read_bytes(),'public/private bytes mismatch '+pkg['local'])
        units.extend(full['units']);keys.extend(pub if isinstance(pub,list) else pub['units'])
    need(len(units)==len({u['id'] for u in units})==len({u['family_id'] for u in units})==320,'unit/family count')
    need(Counter(u['skill'] for u in units)=={'reading':60,'listening':140,'writing':60,'speaking':60},'skill count')
    q=[q for u in units for q in u.get('questions',[])]
    need(len(q)==len({r['id'] for r in q})==950,'question count')
    for field in ('text','prompt','script'):
        vals=[u[field].strip().casefold() for u in units if field in u]
        need(len(vals)==len(set(vals)),'duplicate '+field)
    idx=catalog(units)
    for row in m['support']:
        d=json.loads((private/row['local']).read_text());x=d.get('guides') or d.get('models') or d.get('entries')
        items=x.items() if isinstance(x,dict) else ((v['id'],v) for v in x)
        for uid,v in items:
            k=(uid,v['version']);need(k in idx and idx[k]['skill'] in ('writing','speaking'),'support exact version')
            target=guides if row['kind']=='guide' else models
            need(k not in target,'duplicate support')
            if row['kind']=='guide':need(bool(v.get('outline_vi')) and bool(v.get('checklist')),'guide fields')
            else:need(isinstance(v.get('text',v.get('answer')),str) and bool(v.get('text',v.get('answer')).strip()),'model fields')
            target[k]=v
    bp=json.loads((private/m['blueprint']).read_text())['groups']
    need(len(bp)==10,'blueprint count')
    refs=[]
    for g in bp:
        need(validate_form(g,idx)==23,'form size')
        for s in SKILLS:refs.extend(g[s]['unit_ids'])
    need(len(refs)==len(set(refs))==230,'blueprint overlap')
    placement=private/m['placement_key']
    need((placement.parent/'diagnostic.public.json').read_bytes()==(root/'content-src/vstep/placement/diagnostic.public.json').read_bytes(),'placement projection')
    validate_placement(root,placement)
    audio=m['audio'];ar={(r['id'],r['version']):r for r in audio}
    need(len(ar)==len(audio)==140 and set(ar)=={k for k,u in idx.items() if u['skill']=='listening'},'audio coverage')
    for k,r in ar.items():
        need(r['review']=='PASS' and r['script_sha256']==hashlib.sha256(idx[k]['script'].encode()).hexdigest(),'review/script mismatch')
        if require_audio:checked(private,{'local':r['local'],'sha256':r['sha256']})
    return {'units':len(units),'mcq':len(q),'guides':len(guides),'models':len(models),'forms':len(bp),'audio_reviewed':len(ar),'audio_bytes_verified':require_audio}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--private-dir',type=Path);p.add_argument('--index',type=Path);p.add_argument('--require-audio',action='store_true');a=p.parse_args()
    result=public_check(a.root)
    if a.private_dir or a.index:
        need(a.private_dir and a.index,'both private-dir and index required')
        result.update(private_check(a.root,a.private_dir,a.index,a.require_audio))
    elif a.require_audio:raise ValueError('private-dir required')
    print(json.dumps(result,ensure_ascii=False))
