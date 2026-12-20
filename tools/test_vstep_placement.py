import unittest, json, os, tempfile, shutil
from pathlib import Path
from datetime import date
from vstep_placement import (ROOT,validate,grade_core,band_summary,listening_profile,apply_review,select_variant,daily_plan,read)
from vstep_strategy import validate as validate_strategy

D=date(2026,12,20)
def cand(id,skill='reading',level='A1',minutes=6,**kw):
    return dict({'id':id,'version':1,'skill':skill,'level':level,'minutes':minutes,'kind':'lesson','approved':True,'authorized':True,'exact_version':True,'family_id':id,'tags':['detail'],'prerequisites':[]},**kw)
def event(id,day,correct,**kw):
    return dict({'event_id':id,'local_date':day,'correct':correct,'independent':True,'source':'diagnostic_scored','item_id':'D22-X','version':1,'skill':'reading','tag':'detail','family_id':'F'},**kw)

class PlacementTest(unittest.TestCase):
    def test_clean_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            r=Path(tmp);shutil.copytree(ROOT/'content-src',r/'content-src')
            self.assertFalse((r/'content').exists())
            self.assertEqual(validate_strategy(r)['lessons'],30)
            self.assertEqual(validate(r)['core_mcq'],36)
    def test_private_optional(self):
        path=os.environ.get('PLACEMENT_KEYS')
        if not path:self.skipTest('private keys not supplied')
        self.assertTrue(validate(ROOT,Path(path))['private_checked'])
        d=read(ROOT/'content-src/vstep/placement/diagnostic.public.json');k=read(Path(path))
        answers={x['id']:x['answer_index'] for x in k['keys']}
        self.assertEqual(len(grade_core(d,k,answers)['errors']),0)
        self.assertEqual(len(grade_core(d,k,{id:(a+1)%4 for id,a in answers.items()})['errors']),36)
    def test_band_contiguous(self):
        p=band_summary({'A1':{'answered':3,'correct':2},'A2':{'answered':3,'correct':1},'B1':{'answered':3,'correct':3}})
        self.assertEqual(p['observed_through'],'A1');self.assertEqual(p['entry_level'],'A2')
        self.assertEqual(p['bands']['B2']['status'],'unknown')
    def test_incomplete(self):
        self.assertEqual(band_summary({'A1':{'answered':2,'correct':2}})['confidence'],'incomplete')
        self.assertIsNone(band_summary({})['observed_through'])
    def test_listening(self):
        self.assertIsNone(listening_profile({})['entry_level'])
        self.assertEqual(listening_profile({'B1':{'answered':6,'correct':3}})['entry_level'],'A2')
        self.assertEqual(listening_profile({'B1':{'answered':6,'correct':4}})['entry_level'],'B2')
    def test_grade(self):
        # Synthetic balanced keys, not actual assessment answers.
        d=read(ROOT/'content-src/vstep/placement/diagnostic.public.json')
        k={'id':d['id'],'version':d['version'],'keys':[{'id':q['id'],'answer_index':i%4,'explain_vi':'synthetic only'} for i,q in enumerate(d['questions'])]}
        ans={q['id']:i%4 for i,q in enumerate(d['questions'])}
        self.assertTrue(all(x['observed_through']=='B2' for x in grade_core(d,k,ans)['skills'].values()))
        id=next(iter(ans));ans[id]=(ans[id]+1)%4
        self.assertEqual(len(grade_core(d,k,ans)['errors']),1)
        with self.assertRaises(ValueError):grade_core(d,k,{'invalid':0})
    def test_wrong_and_retry(self):
        s,ok=apply_review(None,event('a','2026-12-20',False),set())
        self.assertTrue(ok);self.assertEqual(s['due_date'],'2026-12-21')
        t,_=apply_review(s,event('b','2026-12-20',True),{'a'})
        self.assertEqual(t['due_date'],s['due_date']);self.assertEqual(t['step'],0)
        self.assertEqual(apply_review(t,event('b','2026-12-20',True),{'a','b'}),(t,False))
    def test_resolve_reopen(self):
        s,_=apply_review(None,event('a','2026-12-20',False),set())
        s,_=apply_review(s,event('b','2026-12-21',True),{'a'})
        self.assertEqual(s['due_date'],'2026-12-24');self.assertFalse(s['resolved'])
        assisted,_=apply_review(s,event('assist','2026-12-24',True,independent=False),{'a','b'})
        self.assertFalse(assisted['resolved']);self.assertEqual(assisted['step'],s['step'])
        s,_=apply_review(s,event('c','2026-12-23',True),{'a','b'})
        self.assertEqual(s['due_date'],'2026-12-24')
        s,_=apply_review(s,event('d','2026-12-24',True),{'a','b','c'})
        self.assertTrue(s['resolved'])
        s,_=apply_review(s,event('e','2026-12-25',False),{'a','b','c','d'})
        self.assertFalse(s['resolved']);self.assertEqual(s['lapse_count'],2)
    def test_reject_bad_event(self):
        with self.assertRaises(ValueError):apply_review(None,event('x','2026-12-20',False,source='client'),set())
    def test_variant(self):
        e={'skill':'reading','tag':'detail','family_id':'F','level':'A1'}
        self.assertEqual(select_variant(e,[cand('x',family_id='F'),cand('y',authorized=False),cand('z')])['id'],'z')
        self.assertIsNone(select_variant(e,[cand('x',approved=False),cand('too-hard',level='B2')]))
    def test_planner_budget_and_determinism(self):
        cs=[cand('r'),cand('g',skill='grammar'),cand('blocked',authorized=False),cand('audio',requires_audio=True,audio_ready=False)]
        due=[cand('err',minutes=2,kind='error',due_date='2026-12-19')]
        ps={'reading':{'ratio':.8,'entry_level':'A1'},'grammar':{'ratio':.2,'entry_level':'A1'}}
        p=daily_plan(D,15,ps,cs,[],due)
        self.assertEqual([t['id'] for t in p['tasks']],['err','g','daily-recap'])
        self.assertEqual(p,daily_plan(D,15,ps,list(reversed(cs)),[],due))
        self.assertEqual(sum(t['minutes'] for t in p['tasks'])+p['remaining'],15)
    def test_prereq_exact_version(self):
        cs=[cand('base'),cand('advanced',level='A2',prerequisites=['base'])]
        self.assertEqual(daily_plan(D,15,{'reading':{'entry_level':'A2'}},cs,[('base',0)],[])['tasks'][0]['id'],'base')
        self.assertEqual(daily_plan(D,15,{'reading':{'entry_level':'A2'}},cs,[('base',1)],[])['tasks'][0]['id'],'advanced')
    def test_prerequisite_not_in_candidates(self):
        cs=[cand('advanced',level='A2',prerequisites=['base'])]
        ps={'reading':{'entry_level':'A2'}}
        self.assertEqual(daily_plan(D,15,ps,cs,[('base',1)],[],prerequisite_versions={'base':1})['tasks'][0]['id'],'advanced')
        self.assertEqual(daily_plan(D,15,ps,cs,[('base',1)],[],prerequisite_versions={'base':2})['tasks'][0]['id'],'daily-recap')
        self.assertEqual(daily_plan(D,15,ps,cs,[('base',1)],[])['tasks'][0]['id'],'daily-recap')
        cs[0]['prerequisites']=[{'id':'base','version':1}]
        self.assertEqual(daily_plan(D,15,ps,cs,[('base',1)],[])['tasks'][0]['id'],'advanced')
    def test_resume_and_no_eligible(self):
        p=daily_plan(D,15,{},[],[],[],cand('resume',minutes=30))
        self.assertTrue(p['over_budget']);self.assertEqual(len(p['tasks']),1)
        self.assertEqual(daily_plan(D,15,{},[cand('b2',level='B2')],[],[])['tasks'][0]['id'],'daily-recap')
    def test_review_quota(self):
        due=[cand(str(i),minutes=1,kind='error',due_date='2026-12-18') for i in range(9)]
        p=daily_plan(D,15,{},[],[],due)
        self.assertEqual(sum(t['kind']=='review' for t in p['tasks']),3)
if __name__=='__main__':unittest.main()
