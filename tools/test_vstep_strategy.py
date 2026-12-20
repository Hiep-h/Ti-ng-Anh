import unittest
from datetime import date
from vstep_strategy import next_review, mastery, validate

class StrategyTest(unittest.TestCase):
    def test_catalogue_and_links(self):
        result=validate();self.assertEqual(result['lessons'],30);self.assertEqual(result['formative_checks'],30)
    def test_first_and_good(self):
        d=date(2026,12,20)
        self.assertEqual(next_review(d,None,'good')['due_date'],'2026-12-21')
        self.assertEqual(next_review(d,0,'good')['interval_days'],3)
    def test_again_and_hard(self):
        d=date(2026,12,20)
        self.assertEqual(next_review(d,4,'again')['step'],0)
        self.assertEqual(next_review(d,4,'again')['queue_retry_after'],2)
        self.assertEqual(next_review(d,0,'hard')['step'],0)
        self.assertEqual(next_review(d,3,'hard')['step'],2)
        self.assertEqual(next_review(d,0,'good',same_session_retry=True)['due_date'],'2026-12-21')
    def test_easy_evidence_and_cap(self):
        d=date(2026,12,20)
        self.assertEqual(next_review(d,0,'easy',1)['step'],1)
        self.assertEqual(next_review(d,0,'easy',2)['step'],2)
        self.assertEqual(next_review(d,4,'easy',3)['step'],4)
    def test_calendar(self):
        self.assertEqual(next_review(date(2026,12,31),None,'good')['due_date'],'2027-01-01')
        self.assertEqual(next_review(date(2028,2,28),None,'good')['due_date'],'2028-02-29')
    def test_invalid(self):
        with self.assertRaises(ValueError):next_review(date(2026,12,20),5,'good')
        with self.assertRaises(ValueError):next_review(date(2026,12,20),1,'whatever')
    def test_mastery(self):
        def a(f,r,**kw):return dict({'family_id':f,'ratio':r,'independent':True,'complete':True,'evidence':True},**kw)
        self.assertFalse(mastery([a('x',1),a('x',1)])['advance'])
        self.assertTrue(mastery([a('x',.8),a('y',1)])['advance'])
        self.assertFalse(mastery([a('x',.5),a('y',.8)])['advance'])
        self.assertFalse(mastery([a('x',1),a('y',.5)])['advance'])
        self.assertEqual(mastery([a('x',1,hinted=True),a('y',1,formative=True),a('z',1,evidence=False),a('q',float('nan'))])['families'],0)
    def test_no_evidence(self):
        self.assertIsNone(mastery([])['score'])

if __name__=='__main__':unittest.main()
