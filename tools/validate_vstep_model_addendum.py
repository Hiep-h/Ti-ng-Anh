"""Check a private model addendum against a materialized VSTEP release, offline."""
import argparse, hashlib, json, re
from pathlib import Path
from vstep_draft import need

def words(text):
    return len(re.findall(r"\b[\w]+(?:['’-][\w]+)*\b",text))

def validate(private,index,addendum):
    m=json.loads(index.read_text());units={};old=set()
    for pkg in m['unit_packages']:
        for u in json.loads((private/pkg['local']/'units.json').read_text())['units']:
            k=(u['id'],u['version']);need(k not in units,'duplicate unit');units[k]=u
    for row in m['support']:
        if row['kind']!='model':continue
        data=json.loads((private/row['local']).read_text())
        v=data.get('models',data.get('entries'))
        items=v.items() if isinstance(v,dict) else ((a['id'],a) for a in v)
        old.update((uid,a['version']) for uid,a in items)
    d=json.loads(addendum.read_text());need(d['status']=='draft_pending_independent_review','not draft')
    seen=set();counts={'writing':0,'speaking':0}
    for uid,a in d['models'].items():
        k=(uid,a['version']);need(k in units and k not in old,'unknown or existing model '+uid)
        u=units[k];need(u['skill'] in counts,'not open skill');counts[u['skill']]+=1
        need(a['status']=='draft_pending_independent_review','status')
        need(hashlib.sha256(u['prompt'].encode()).hexdigest()==a['prompt_sha256'],'prompt mismatch '+uid)
        text=a['text'].strip();need(text and text.casefold() not in seen,'duplicate text');seen.add(text.casefold())
        need(words(re.sub(r'^\d+\. ','',text,flags=re.M))==a['word_count'],'word count '+uid)
        if u['skill']=='writing':
            if u['part']==1:
                need(words('\n'.join(text.splitlines()[2:-2]))>=120,'email body length '+uid)
            else:need(words(text)>=250,'essay length '+uid)
        elif u['part']==1:
            need([int(v) for v in re.findall(r'^([1-6])\. ',text,re.M)]==list(range(1,7)),'six answers '+uid)
    need(len(seen)>0,'empty addendum')
    return counts

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--private-dir',type=Path,required=True);p.add_argument('--index',type=Path,required=True);p.add_argument('--addendum',type=Path,required=True);a=p.parse_args()
    print(json.dumps(validate(a.private_dir,a.index,a.addendum)))
