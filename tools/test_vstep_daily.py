from datetime import date,timedelta
import unittest
from vstep_daily import build_day,get_or_build,update_task,next_task,carry_pending
from vstep_srs import transition

D=date(2026,12,20)
def c(id,**kw):
    return dict({'id':id,'version':1,'kind':'lesson','source':'strategy','skill':'foundation','level':'A1','family_id':id,'minutes':5,'approved':True,'authorized':True,'exact_version':True},**kw)
def rev(id,kind='vocab',**kw):return c(id,kind=kind,**kw)
def state(id,kind='vocab',**kw):
    e={'kind':kind,'id':id,'version':1,'event_id':id,'local_date':'2026-12-18','source':{'vocab':'vocab_recall','grammar':'grammar_scored','error':'error_scored'}[kind],'rating':'again','independent':True}
    return transition(None,e,set())[0]
def plan(**kw):
    return build_day('u',D,**dict({'budget':30,'goal':'B1','profiles':{},'candidates':[c('a'),c('b')],'completed':[],'review_items':[],'review_states':{}},**kw))
def evt(p,task,**kw):
    return dict({'user_id':'u','date':D.isoformat(),'revision':p['revision'],'slot':task['slot'],'id':task['id'],'version':task['version'],'event_id':'e','action':'start','attempt_id':'att','eligible':True},**kw)
class Daily(unittest.TestCase):
    def test_no_ai(self):
        p=plan(candidates=[c('x',source='ai'),c('y',source='ai',kind='practice')])
        self.assertEqual([t['id'] for t in p['tasks']],['daily-recap'])
        self.assertEqual(p['api_calls'],0)
    def test_eligibility(self):
        p=plan(candidates=[c('draft',approved=False),c('auth',authorized=False),c('audio',requires_audio=True,audio_ready=False),c('valid')])
        self.assertEqual(p['tasks'][0]['id'],'valid')
    def test_goal(self):
        p=plan(goal='A1',profiles={'reading':{'entry_level':'B2'}},candidates=[c('hard',skill='reading',level='B2'),c('easy',skill='reading')])
        self.assertEqual(p['tasks'][0]['id'],'easy')
    def test_completed_prereq(self):
        cs=[c('b',prerequisites=[{'id':'a','version':2}])]
        self.assertEqual(plan(candidates=cs,completed=[('a',1)])['tasks'][0]['id'],'daily-recap')
        self.assertEqual(plan(candidates=cs,completed=[('a',2)])['tasks'][0]['id'],'b')
        cs[0]['prerequisites']=['a']
        self.assertEqual(plan(candidates=cs,completed=[('a',2)],prerequisite_versions={'a':2})['tasks'][0]['id'],'b')
    def test_resume(self):
        p=plan(budget=15,resume=c('old',minutes=25,attempt_id='oldatt'))
        self.assertTrue(p['over_budget']);self.assertEqual(len(p['tasks']),1)
        self.assertEqual(next_task(p)['attempt_id'],'oldatt')
    def test_resume_unauthorized(self):
        p=plan(resume=c('old',attempt_id='oldatt',authorized=False))
        self.assertIn('resume_unavailable',p['warnings'])
    def test_due_priority(self):
        reviews=[rev('new',minutes=1),rev('err','error',source='placement',minutes=1),rev('v',minutes=1)]
        states={('error','err',1):state('err','error'),('vocab','v',1):state('v')}
        p=plan(budget=15,review_items=reviews,review_states=states)
        self.assertEqual([t['id'] for t in p['tasks'][:3]],['err','v','new'])
        self.assertEqual(p['tasks'][0]['source'],'placement')
    def test_backlog(self):
        reviews=[rev('new',minutes=1),rev('due',minutes=7)]
        p=plan(budget=15,review_items=reviews,review_states={('vocab','due',1):state('due')})
        self.assertEqual(p['unserved_due'],1);self.assertFalse(any(t['id']=='new' for t in p['tasks']))
        self.assertEqual(p['long_due'][0]['suggested_budget'],30)
        self.assertIn('review_requires_longer_session',p['warnings'])
        x=plan(budget=15,review_items=[rev('due',minutes=25)],review_states={('vocab','due',1):state('due')})
        self.assertIsNone(x['long_due'][0]['suggested_budget'])
    def test_no_double_review(self):
        with self.assertRaises(ValueError):plan(review_items=[rev('x',minutes=1),rev('x','error',source='vocab',minutes=1)])
    def test_deterministic_budget(self):
        cs=[c(str(i),skill='reading' if i%2 else 'grammar') for i in range(8)]
        for budget in (15,30,45,60):
            p=plan(budget=budget,candidates=cs)
            self.assertEqual(p,plan(budget=budget,candidates=list(reversed(cs))))
            self.assertEqual(sum(t['minutes'] for t in p['tasks'])+p['remaining'],budget)
            self.assertLessEqual(sum(t['kind']=='lesson' for t in p['tasks']),2)
    def test_carry_recent(self):
        p=plan(candidates=[c('a'),c('b'),c('c')],carry=[('c',1)],recent_families=['a'])
        self.assertEqual([t['id'] for t in p['tasks'][:2]],['c','b'])
    def test_refresh_scope(self):
        p=plan()
        self.assertEqual(get_or_build('u',D,p,budget=60),p)
        with self.assertRaises(ValueError):get_or_build('other',D,p)
    def test_task_lifecycle(self):
        p=plan();t=next_task(p);e=evt(p,t)
        p2,ok=update_task(p,e,set());self.assertTrue(ok);self.assertEqual(next_task(p2)['state'],'in_progress')
        self.assertEqual(update_task(p2,e,{'e'}),(p2,False))
        with self.assertRaises(ValueError):update_task(p2,evt(p2,p2['tasks'][1]),set())
        with self.assertRaises(ValueError):update_task(p2,evt(p2,t,action='complete',verified=True,evidence_type='submitted'),set())
        p3,_=update_task(p2,evt(p2,t,event_id='e2',action='complete',verified=True,evidence_type='lesson_complete'),set())
        self.assertEqual(p3['tasks'][0]['state'],'done')
        self.assertEqual(carry_pending(p3),[('b',1)])
    def test_block(self):
        p=plan();t=next_task(p)
        q,_=update_task(p,evt(p,t,action='block',reason='audio_unavailable'),set())
        self.assertEqual(next_task(q)['id'],'b');self.assertIn(('a',1),carry_pending(q))
    def test_scope_revision(self):
        p=plan();t=next_task(p)
        for e in (evt(p,t,user_id='other'),evt(p,t,revision=99),evt(p,t,version=2),evt(p,t,eligible=False)):
            with self.assertRaises(ValueError):update_task(p,e,set())
if __name__=='__main__':unittest.main()
