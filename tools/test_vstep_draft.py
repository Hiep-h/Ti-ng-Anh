"""Offline VLE draft tests. Set VSTEP_PRIVATE_INPUT to validate owner-only bank."""
import copy
import json
import os
from pathlib import Path
import unittest
from vstep_draft import validate, project, sql_seed, recursively_safe
ROOT=Path(__file__).resolve().parents[1]

class DraftTests(unittest.TestCase):
    def setUp(self):
        self.pub=json.loads((ROOT/'content-src/vstep/lo10.public.json').read_text())

    def test_public_coverage(self):
        self.assertEqual(validate(self.pub),{'units':28,'questions':75,'by_skill':{'reading':4,'listening':14,'speaking':6,'writing':4}})
        self.assertEqual(len({u['id'] for u in self.pub['units']}),28)

    def test_reject_answer_and_transcript(self):
        bad=copy.deepcopy(self.pub)
        bad['units'][0]['questions'][0]['answer']=0
        with self.assertRaises(ValueError):validate(bad)
        bad=copy.deepcopy(self.pub)
        next(u for u in bad['units'] if u['skill']=='listening')['script']='private'
        with self.assertRaises(ValueError):validate(bad)
        with self.assertRaises(ValueError):recursively_safe({'nested':[{'answer':0}]})

    def test_reject_ready_and_wrong_count(self):
        bad=copy.deepcopy(self.pub)
        next(u for u in bad['units'] if u['skill']=='listening')['audio_status']='ready'
        with self.assertRaises(ValueError):validate(bad)
        bad=copy.deepcopy(self.pub)
        bad['units'][0]['questions'].pop()
        with self.assertRaises(ValueError):validate(bad)

    @unittest.skipUnless(os.environ.get('VSTEP_PRIVATE_INPUT'),'private editorial package kept outside repo')
    def test_private_roundtrip(self):
        src=json.loads(Path(os.environ['VSTEP_PRIVATE_INPUT']).read_text())
        pub,priv=project(src)
        self.assertEqual(pub,self.pub)
        self.assertEqual(len(priv),28)
        for u,p,q in zip(src['units'],pub['units'],priv):
            for item,public,key in zip(u.get('questions',[]),p.get('questions',[]),q['questions']):
                self.assertEqual(item['id'],public['id'])
                self.assertEqual(item['options'][key['answer']],item['options'][item['answer']])
                self.assertNotIn('answer',public)
        sql=sql_seed(pub,priv)
        self.assertTrue(sql.endswith('commit;\n'))
        self.assertEqual(sql.count('insert into public.vle_units('),28)
        bad=copy.deepcopy(src)
        bad['units'][0]['questions'][0]['evidence'][0]['quote']='not in the passage'
        with self.assertRaises(ValueError):project(bad)
        bad=copy.deepcopy(src)
        bad['units'][0]['questions'][0]['answer']=True
        with self.assertRaises(ValueError):project(bad)
        bad=copy.deepcopy(src)
        for u in bad['units']:
            for q in u.get('questions',[]):q['answer']=0
        with self.assertRaises(ValueError):project(bad)

if __name__=='__main__':unittest.main()
