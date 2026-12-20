import unittest
from datetime import date
from vstep_progress import summarize
TODAY=date(2026,12,20)
def a(i,skill='reading',family=None,day='2026-12-20',**kw):
    z=dict(id=str(i),owner_id='hi',verified=True,unit_id=str(i),version=1,family_id=family or str(i),skill=skill,date=day,submitted_at=day+'T12:00:00+07:00',submitted=True,independent=True,hinted=False,answer_seen=False)
    if skill in ('reading','listening'):z.update(correct=8,total=10)
    z.update(kw);return z
def run(rows=(),plans=()):return summarize('hi',TODAY,rows,plans,history_complete=True)
class TestProgress(unittest.TestCase):
    def test_empty(self):
        x=run();self.assertIsNone(x['current']['skills']['reading']['accuracy_pct']);self.assertIsNone(x['current']['plan']['completion_pct']);self.assertIsNone(x['pass_prediction'])
    def test_incomplete_history(self):
        x=summarize('hi',TODAY,[a(1),a(2)])
        self.assertFalse(x['history_complete']);self.assertIsNone(x['current']['skills']['reading']['accuracy_pct'])
    def test_mcq_threshold(self):
        self.assertIsNone(run([a(1)])['current']['skills']['reading']['accuracy_pct'])
        self.assertEqual(run([a(1),a(2)])['current']['skills']['reading']['accuracy_pct'],80)
    def test_weighted(self):
        x=run([a(1,total=15,correct=12),a(2,total=5,correct=1)])
        self.assertEqual(x['current']['skills']['reading']['accuracy_pct'],65)
    def test_repeat_family(self):
        x=run([a(1,family='x'),a(2,family='x'),a(3,family='x')])['current']['skills']['reading']
        self.assertEqual(x['submitted'],3);self.assertEqual(x['independent_families'],1);self.assertIsNone(x['accuracy_pct'])
    def test_old_family(self):
        x=run([a(1,family='x',day='2026-11-30'),a(2,family='x'),a(3)])['current']['skills']['reading']
        self.assertEqual(x['independent_families'],1)
    def test_hinted_first(self):
        x=run([a(1,family='x',hinted=True),a(2,family='x'),a(3)])['current']['skills']['reading']
        self.assertEqual(x['independent_families'],1)
    def test_hint_excluded(self):
        for kwargs in ({'hinted':True},{'answer_seen':True},{'independent':False}, {'hinted':None}):
            self.assertIsNone(run([a(1),a(2,**kwargs)])['current']['skills']['reading']['accuracy_pct'])
    def test_ws_no_fake_score(self):
        x=run([a(1,'writing',self_checked=True,score=10),a(2,'speaking',audio_saved=True,score=10)])
        self.assertIsNone(x['current']['skills']['writing']['score']);self.assertEqual(x['current']['skills']['writing']['self_checked'],1);self.assertEqual(x['current']['skills']['speaking']['recordings'],1)
    def test_comparison(self):
        x=run([a(1,day='2026-12-13',correct=5),a(2,day='2026-12-08',correct=5),a(3),a(4)])
        self.assertEqual(x['current']['skills']['reading']['delta_pp'],30)
    def test_no_comparison(self):
        self.assertIsNone(run([a(1),a(2)])['current']['skills']['reading']['delta_pp'])
    def test_replay(self):
        x=a(1);self.assertEqual(run([x,x])['current']['submissions'],1)
        with self.assertRaises(ValueError):run([x,a(1,correct=4)])
    def test_ownership_and_future(self):
        for k in (dict(owner_id='other'),dict(verified=False),dict(date='2026-12-21'),dict(total=0),dict(correct=True),dict(version=0)):
            with self.assertRaises(ValueError):run([a(1,**k)])
    def test_unsubmitted(self):
        self.assertEqual(run([a(1,submitted=False)])['current']['submissions'],0)
        with self.assertRaises(ValueError):run([a(1,'writing',submitted=False,self_checked=True)])
    def test_plans(self):
        z=dict(owner_id='hi',verified=True,date='2026-12-20',assigned=5,done=3)
        self.assertEqual(run([], [z,z])['current']['plan']['completion_pct'],60)
        with self.assertRaises(ValueError):run([], [z,dict(z,done=4)])
    def test_plan_permissions(self):
        for z in [dict(owner_id='other'),dict(verified=False),dict(done=6)]:
            p=dict(owner_id='hi',verified=True,date='2026-12-20',assigned=5,done=3);p.update(z)
            with self.assertRaises(ValueError):run([], [p])
    def test_timestamp(self):
        with self.assertRaises(ValueError):run([a(1,submitted_at='2026-12-20T12:00:00')])
        with self.assertRaises(ValueError):run([a(1,submitted_at='2026-12-20T19:00:00Z')])
        # IDs don't decide which submission was first.
        x=run([a(1,family='x',submitted_at='2026-12-20T13:00:00+07:00',correct=10),a(9,family='x',submitted_at='2026-12-20T12:00:00+07:00',correct=2),a(2)])
        self.assertEqual(x['current']['skills']['reading']['accuracy_pct'],50)
    def test_low_priority(self):
        x=run([a(1,correct=5),a(2,correct=6)])
        self.assertIn(dict(skill='reading',action='review_errors_then_fresh_practice',reason='practice_accuracy_below_70'),x['recommendations'])
if __name__=='__main__':unittest.main()
