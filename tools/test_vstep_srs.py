import unittest
from datetime import date,datetime,timezone,timedelta
from vstep_srs import transition,review_queue,mastery_profile,retry_allowed,local_day,migrate_l22_error,planner_profiles
from vstep_strategy import read
from vstep_placement import ROOT

D=date(2026,12,20)
def ev(n,day=0,rating='good',kind='vocab',**kw):
    return dict({'kind':kind,'id':'word','version':1,'event_id':str(n),'local_date':(D+timedelta(days=day)).isoformat(),'source':{'vocab':'vocab_recall','grammar':'grammar_scored','error':'error_scored'}[kind],'rating':rating,'independent':True},**kw)
def candidate(id,kind='vocab',**kw):
    return dict({'kind':kind,'id':id,'version':1,'minutes':1,'approved':True,'authorized':True,'exact_version':True},**kw)
def evidence(n,day=0,ratio=.9,**kw):
    return dict({'event_id':str(n),'local_date':(D+timedelta(days=day)).isoformat(),'source':'vle_scored','skill':'reading','level':'B1','tag':'detail','family_id':str(n),'ratio':ratio,'independent':True,'complete':True,'evidence':True},**kw)
class SRS(unittest.TestCase):
    def test_timezone(self):
        self.assertEqual(local_day(datetime(2026,12,19,17,tzinfo=timezone.utc)),D)
        with self.assertRaises(ValueError):local_day(datetime(2026,12,20))
    def test_first_good(self):
        s,ok=transition(None,ev(1),set());self.assertTrue(ok)
        self.assertEqual((s['step'],s['due_date']),(0,'2026-12-21'))
    def test_spacing(self):
        s=None
        for i,day in enumerate([0,1,4,11,25,55]):
            s,_=transition(s,ev(i,day),set())
            self.assertEqual(s['step'],min(i,4))
        self.assertEqual(s['due_date'],(D+timedelta(days=85)).isoformat())
    def test_hard_easy(self):
        s,_=transition(None,ev(1),set())
        s,_=transition(s,ev(2,1,'easy'),set());self.assertEqual(s['step'],1)
        s,_=transition(s,ev(3,4,'easy'),set());self.assertEqual(s['step'],3)
        s,_=transition(s,ev(4,18,'hard'),set());self.assertEqual(s['step'],2)
    def test_early_and_same_day(self):
        s,_=transition(None,ev(1),set())
        a,_=transition(s,ev(2,0,'easy'),set())
        self.assertEqual(a['due_date'],s['due_date'])
        self.assertEqual(a['successes'],1)
    def test_guided(self):
        self.assertIsNone(transition(None,ev(1,independent=False),set())[0])
        s,_=transition(None,ev(2),set())
        a,_=transition(s,ev(3,1,independent=False),set())
        self.assertEqual(a['step'],s['step'])
    def test_lapse_duplicate(self):
        s,_=transition(None,ev(1,0,'again'),set())
        a,_=transition(s,ev(2,0,'again'),{'1'})
        self.assertEqual(a['lapses'],1)
        self.assertEqual(transition(a,ev(2,0,'again'),{'1','2'}),(a,False))
        t,_=transition(a,ev(3,1,'again'),set());self.assertEqual(t['lapses'],2)
    def test_overdue_no_penalty(self):
        s,_=transition(None,ev(1),set())
        t,_=transition(s,ev(2,20),set())
        self.assertEqual(t['due_date'],(D+timedelta(days=23)).isoformat())
    def test_error_resolve_reopen(self):
        self.assertIsNone(transition(None,ev(1,kind='error'),set())[0])
        s,_=transition(None,ev(2,0,'again','error'),set())
        s,_=transition(s,ev(3,1,kind='error'),set());self.assertFalse(s['resolved'])
        s,_=transition(s,ev(4,4,kind='error'),set());self.assertTrue(s['resolved'])
        s,_=transition(s,ev(5,5,'again','error'),set());self.assertFalse(s['resolved'])
    def test_invalid(self):
        s,_=transition(None,ev(1),set())
        for bad in [ev(2,-1),ev(2,version=2),ev(2,source='client'),ev(2,rating='bogus')]:
            with self.assertRaises(ValueError):transition(s,bad,set())
        with self.assertRaises(ValueError):transition(None,ev(2,kind='grammar',rating='easy'),set())
    def test_queue_oldest_caps(self):
        cs=[candidate('new'),candidate('word'),candidate('err','error'),candidate('bad',approved=False)]
        a,_=transition(None,ev(1,-4),set())
        b,_=transition(None,ev(2,-4,'again','error',id='err'),set())
        st={('vocab','word',1):a,('error','err',1):b}
        out=review_queue(D,15,cs,st)
        self.assertEqual([x['id'] for x in out['items']],['err','word','new'])
        self.assertEqual(out,review_queue(D,15,list(reversed(cs)),st))
    def test_backlog_blocks_new(self):
        cs=[candidate('new'),candidate('word',minutes=8)]
        a,_=transition(None,ev(1,-4),set())
        q=review_queue(D,15,cs,{('vocab','word',1):a})
        self.assertEqual(q['items'],[]);self.assertEqual(q['unserved_due'],1)
    def test_retry(self):
        self.assertFalse(retry_allowed(1,0));self.assertTrue(retry_allowed(2,0));self.assertFalse(retry_allowed(3,1))
    def test_mastery_unique(self):
        es=[evidence(1),evidence(2,1,family_id='1'),evidence(3,2)]
        p=mastery_profile(es,D+timedelta(days=2))[0]
        self.assertEqual(p['families'],2);self.assertTrue(p['advance'])
        self.assertEqual(p,mastery_profile(list(reversed(es))+[es[0]],D+timedelta(days=2))[0])
    def test_mastery_weak_stale(self):
        self.assertEqual(mastery_profile([evidence(1),evidence(2,ratio=.5)],D)[0]['status'],'learning')
        self.assertEqual(mastery_profile([evidence(1),evidence(2)],D+timedelta(days=31))[0]['status'],'review_due')
        self.assertEqual(mastery_profile([evidence(1)],D)[0]['status'],'insufficient')
    def test_evidence_exclusions(self):
        flags=['hinted','formative','placement','self_rated','answer_seen']
        es=[evidence(i,**{flag:True}) for i,flag in enumerate(flags)]
        es += [evidence(10,complete=False),evidence(11,skill='speaking'),evidence(12,source='diagnostic_scored')]
        self.assertEqual(mastery_profile(es,D),[])
    def test_separate_tags_levels(self):
        es=[evidence(1),evidence(2,level='B2'),evidence(3,tag='inference')]
        self.assertEqual(len(mastery_profile(es,D)),3)
        self.assertTrue(all(not p['advance'] for p in mastery_profile(es,D)))
    def test_legacy_error_migration(self):
        old={'item_id':'word','version':1,'step':1,'due_date':'2026-12-24','last_date':'2026-12-23','lapse_count':3,'success_days':['2026-12-21'],'resolved':False,'last_event_id':'old'}
        s=migrate_l22_error(old)
        self.assertEqual((s['due_date'],s['lapses'],s['last_scheduled_date']),('2026-12-24',3,'2026-12-21'))
        a,_=transition(s,ev(1,4,kind='error'),{'old'})
        self.assertTrue(a['resolved'])
    def test_planner_profiles_unknown(self):
        rows=mastery_profile([evidence(1),evidence(2)],D)
        p=planner_profiles({'reading':{'entry_level':'B1'}},rows)
        self.assertAlmostEqual(p['reading']['ratio'],.9)
        self.assertEqual(p['reading']['entry_level'],'B1')
        self.assertIsNone(p['listening']['ratio'])
        self.assertIsNone(planner_profiles({'reading':{'entry_level':'B2'}},rows)['reading']['ratio'])
    def test_review_due_distinct_from_unknown(self):
        rows=mastery_profile([evidence(1),evidence(2)],D+timedelta(days=31))
        p=planner_profiles({'reading':{'entry_level':'B1'}},rows)
        self.assertEqual(p['reading']['review_due_tags'],['detail']);self.assertIsNone(p['reading']['ratio'])
        self.assertEqual(p['listening']['review_due_tags'],[])
    def test_source_skill_mismatch(self):
        self.assertEqual(mastery_profile([evidence(1,skill='grammar'),evidence(2,source='vocab_scored')],D),[])
    def test_policy(self):
        p=read(ROOT/'content-src/vstep/srs/policy.json')
        self.assertEqual(p['interval_days'],[1,3,7,14,30]);self.assertEqual(p['api_calls'],0)
if __name__=='__main__':unittest.main()
