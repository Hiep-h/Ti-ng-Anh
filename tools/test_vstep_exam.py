import unittest,os,json
from pathlib import Path
from datetime import date,timedelta
from vstep_exam import *
from vstep_placement import ROOT
D=date(2026,12,20)
def fixture():
    us=[];g={'id':'practice','split':'practice'}
    for sk,parts in PARTS.items():
        rows=[]
        for part,n in parts.items():
            for i in range(n):
                id=f'{sk}-{part}-{i}';q=10 if sk=='reading' else {1:1,2:4,3:5}[part] if sk=='listening' else 0
                rows.append(dict(id=id,version=1,skill=sk,part=part,family_id=id,split='practice',target='B1 practice',questions=[{}]*q,approved=True,authorized=True,exact_version=True,audio_ready=True))
        g[sk]=dict(unit_ids=[u['id'] for u in rows],unit_versions={u['id']:1 for u in rows},minutes=MINUTES[sk],questions=sum(len(u['questions']) for u in rows))
        us+=rows
    return g,us
def results(tasks):
    return [dict(t,submitted=True,verified=True,independent=True,correct=t['questions'],total=t['questions'],rubric_reviewed=True,rubric_version=2,score=7 if t['part']==2 else 4,audio_evidence=True) for t in tasks]
class Exam(unittest.TestCase):
    def test_form_structure(self):
        g,us=fixture();idx=catalog(us);self.assertEqual(validate_form(g,idx),23)
        self.assertTrue(open_form(g,idx,True)['available'])
        self.assertFalse(open_form(g,idx,False)['available'])
    def test_audio_gate(self):
        g,us=fixture();next(u for u in us if u['skill']=='listening')['audio_ready']=False
        x=open_form(g,catalog(us),True)
        self.assertFalse(x['available']);self.assertEqual(x['units'],[])
        self.assertTrue(open_form(g,catalog(us),True,sections=['reading'])['available'])
    def test_version_and_draft(self):
        g,us=fixture();us[0]['version']=2;self.assertFalse(open_form(g,catalog(us),True)['available'])
        g,us=fixture();us[0]['approved']=False;self.assertFalse(open_form(g,catalog(us),True)['available'])
    def test_quick(self):
        g,us=fixture();x=quick_practice(us);self.assertTrue(x['available']);self.assertEqual(x['questions'],14)
        self.assertFalse(quick_practice(us,[u['family_id'] for u in us if u['skill']=='listening'])['available'])
    def test_report(self):
        g,us=fixture();ts=open_form(g,catalog(us),True)['units']
        r=practice_report(ts,results(ts))
        self.assertEqual(r['skills']['reading']['score'],10)
        self.assertEqual(r['skills']['writing']['score'],6)
        self.assertEqual(r['skills']['speaking']['score'],5)
        self.assertIsNotNone(r['practice_mean'])
    def test_unscored(self):
        g,us=fixture();ts=open_form(g,catalog(us),True)['units'];rs=results(ts)
        for r in rs:
            if r['skill']=='speaking':r['audio_evidence']=False
        x=practice_report(ts,rs);self.assertIsNone(x['practice_mean']);self.assertEqual(x['skills']['speaking']['status'],'submitted_unscored')
    def test_incomplete(self):
        g,us=fixture();ts=open_form(g,catalog(us),True)['units']
        self.assertIsNone(practice_report(ts,results(ts)[:-1])['practice_mean'])
        q=quick_practice(us)['units'];self.assertIsNone(practice_report(q,results(q))['practice_mean'])
    def test_reject_mismatch(self):
        g,us=fixture();ts=open_form(g,catalog(us),True)['units'];rs=results(ts);rs[0]['total']=99
        with self.assertRaises(ValueError):practice_report(ts,rs)
    def test_readiness(self):
        g,us=fixture();ts=open_form(g,catalog(us),True)['units'];r=practice_report(ts,results(ts))
        a={'id':'a','date':D.isoformat(),'full_four_skills':True,'timed':True,'family_ids':[u['family_id'] for u in us],'report':r}
        b=dict(a,id='b',date=(D-timedelta(days=2)).isoformat(),family_ids=['b'+u['family_id'] for u in us])
        self.assertEqual(readiness([a,b],D)['forms'],2)
        self.assertIsNone(readiness([a,b],D)['pass_prediction'])
        self.assertEqual(readiness([a,dict(a,id='other')],D)['forms'],1)
        self.assertEqual(readiness([a,b],D+timedelta(days=31))['forms'],0)
        self.assertEqual(readiness([a,dict(b,timed=False)],D)['forms'],1)
    def test_explicit_ai_gate(self):
        a={'id':'a','owner_id':'u','skill':'writing','version':1,'submitted':True,'authorized':True}
        q={'attempt_id':'a','user_id':'u','version':1,'action':'grade_open_skill','explicit_click':True}
        self.assertEqual(grade_permission(a,q,quota_remaining=1),'reserve_and_grade')
        self.assertEqual(grade_permission(a,q,cache_hit=True),'cached')
        self.assertEqual(grade_permission(a,q,busy=True,quota_remaining=1),'busy')
        self.assertEqual(grade_permission(a,q),'quota')
        self.assertEqual(grade_permission(a,dict(q,explicit_click=False),quota_remaining=1),'no_call')
        self.assertEqual(grade_permission(dict(a,skill='reading'),q,quota_remaining=1),'denied')
        self.assertEqual(grade_permission(a,dict(q,user_id='another'),quota_remaining=1),'denied')
        self.assertEqual(grade_permission(a,dict(q,version=2),quota_remaining=1),'denied')
    def test_private_blueprints(self):
        bp,legacy=os.getenv('VSTEP_BLUEPRINTS'),os.getenv('VSTEP_LEGACY_PUBLIC')
        if not bp or not legacy:self.skipTest('private editorial source not supplied')
        us=json.loads(Path(legacy).read_text())
        for p in (ROOT/'content-src/vstep').glob('lo*.public.json'):us+=json.loads(p.read_text())['units']
        idx=catalog(us);groups=json.loads(Path(bp).read_text())['groups'];ids=set()
        self.assertEqual(len(groups),10)
        for g in groups:
            self.assertEqual(validate_form(g,idx),23)
            for skill in SKILLS:
                for i,v in section_refs(g[skill]):
                    self.assertNotIn(i,ids);ids.add(i)
        self.assertEqual(len(ids),230)
if __name__=='__main__':unittest.main()
