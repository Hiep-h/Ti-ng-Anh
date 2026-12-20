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

    def test_lot11_and_cross_lot(self):
        new=json.loads((ROOT/'content-src/vstep/lo11.public.json').read_text())
        self.assertEqual(validate(new),{'units':40,'questions':95,'by_skill':{'reading':6,'listening':14,'speaking':12,'writing':8}})
        lot12=json.loads((ROOT/'content-src/vstep/lo12.public.json').read_text())
        self.assertEqual(validate(lot12),{'units':33,'questions':75,'by_skill':{'reading':4,'listening':14,'speaking':9,'writing':6}})
        bad=copy.deepcopy(lot12)
        for u in bad['units']:
            if u['skill']=='reading':
                # shorten all passages without breaking their basic min length
                u['text']="[1] "+("word "*320)
        with self.assertRaises(ValueError):validate(bad)
        lot13=json.loads((ROOT/'content-src/vstep/lo13.public.json').read_text())
        self.assertEqual(validate(lot13),{'units':33,'questions':75,'by_skill':{'reading':4,'listening':14,'speaking':9,'writing':6}})
        lot14=json.loads((ROOT/'content-src/vstep/lo14.public.json').read_text())
        self.assertEqual(validate(lot14),{'units':22,'questions':115,'by_skill':{'reading':8,'listening':14}})
        lot15=json.loads((ROOT/'content-src/vstep/lo15.public.json').read_text())
        self.assertEqual(validate(lot15),{'units':10,'questions':40,'by_skill':{'reading':4,'writing':6}})
        lot16=json.loads((ROOT/'content-src/vstep/lo16.public.json').read_text())
        self.assertEqual(validate(lot16),{'units':12,'questions':40,'by_skill':{'reading':4,'writing':8}})
        self.assertEqual({u['id'] for u in lot16['units'] if u['version']==2},{'W1-L16-01','W1-L16-03','W1-L16-04'})
        bad=copy.deepcopy(lot16);bad['units'][0]['version']=2
        with self.assertRaises(ValueError):validate(bad)
        combined=lot16['units']+self.pub['units']+new['units']+lot12['units']+lot13['units']+lot14['units']+lot15['units']
        for field in ('id','family_id'):
            self.assertEqual(len({u[field] for u in combined}),len(combined))
        for field in ('text','prompt'):
            values=[u[field].strip().casefold() for u in combined if field in u]
            self.assertEqual(len(set(values)),len(values))
        bad=copy.deepcopy(new)
        bad['units'][0]['id']='R-L10-99'
        with self.assertRaises(ValueError):validate(bad)
        bad=copy.deepcopy(new)
        bad['units'][0]['questions'][0]['explain_vi']='private'
        with self.assertRaises(ValueError):validate(bad)

    def test_lot13_references(self):
        bank=json.loads((ROOT/'content-src/vstep/lo13.public.json').read_text())
        refs=json.loads((ROOT/'content-src/vstep/lo13.references.json').read_text())
        by_id={u['id']:u for u in bank['units']}
        self.assertEqual(refs['lot'],13)
        self.assertEqual(len(refs['units']),len(by_id))
        self.assertEqual({u['unit_id'] for u in refs['units']},set(by_id))
        for row in refs['units']:
            unit=by_id[row['unit_id']]
            self.assertEqual(len(row['references']),2 if unit['skill']=='speaking' and unit['part']==1 else 1)
            for ref in row['references']:
                self.assertEqual(ref['skill'],unit['skill'])
                self.assertTrue(ref['summary_vi'])
                self.assertTrue(ref['occurrences'])
                for occurrence in ref['occurrences']:
                    self.assertFalse(occurrence['original_verified'])
                    self.assertTrue(occurrence['occurrence_id'])
                    if unit['skill'] in ('speaking','writing'):
                        self.assertEqual(occurrence['reported_part'],unit['part'])
                    self.assertTrue(occurrence['sources'])
                    for source in occurrence['sources']:
                        self.assertTrue(source['source_url'].startswith('https://'))
                        self.assertTrue(source['source_locator'])
        recursively_safe(refs)

    def test_lot14_references_and_groups(self):
        bank=json.loads((ROOT/'content-src/vstep/lo14.public.json').read_text())
        refs=json.loads((ROOT/'content-src/vstep/lo14.references.json').read_text())
        old=json.loads((ROOT/'content-src/vstep/lo13.references.json').read_text())
        used={r['topic_id'] for u in old['units'] for r in u['references']}
        by_id={u['id']:u for u in bank['units']}
        self.assertEqual(refs['lot'],14)
        self.assertEqual(len(refs['units']),len(by_id))
        self.assertEqual({r['unit_id'] for r in refs['units']},set(by_id))
        topic_ids=set()
        for row in refs['units']:
            self.assertEqual(len(row['references']),1)
            ref=row['references'][0]
            self.assertEqual(ref['skill'],by_id[row['unit_id']]['skill'])
            self.assertNotIn(ref['topic_id'],used)
            topic_ids.add(ref['topic_id'])
            self.assertTrue(row['adaptation'])
            self.assertTrue(ref['summary_vi'])
            self.assertTrue(ref['occurrences'])
            for o in ref['occurrences']:
                self.assertFalse(o['original_verified'])
                self.assertTrue(o['occurrence_id'])
                self.assertTrue(o['sources'])
                for src in o['sources']:
                    self.assertTrue(src['source_url'].startswith('https://'))
                    self.assertTrue(src['source_locator'])
        self.assertEqual(len(topic_ids),15)
        recursively_safe(refs)
        bad=copy.deepcopy(bank)
        for u in bad['units']:
            if u['skill']=='reading' and int(u['id'].rsplit('-',1)[1])<=4:
                u['text']="[1] "+("word "*320)
        with self.assertRaises(ValueError):validate(bad)

    def test_lot15_references(self):
        bank=json.loads((ROOT/'content-src/vstep/lo15.public.json').read_text())
        refs=json.loads((ROOT/'content-src/vstep/lo15.references.json').read_text())
        used={r['topic_id'] for lot in (13,14) for u in json.loads((ROOT/f'content-src/vstep/lo{lot}.references.json').read_text())['units'] for r in u['references']}
        by_id={u['id']:u for u in bank['units']}
        self.assertEqual(len(refs['units']),len(by_id))
        self.assertEqual({u['unit_id'] for u in refs['units']},set(by_id))
        for row in refs['units']:
            u=by_id[row['unit_id']]
            self.assertEqual(len(row['references']),1)
            ref=row['references'][0]
            self.assertNotIn(ref['topic_id'],used)
            self.assertEqual(ref['skill'],u['skill'])
            self.assertTrue(ref['occurrences'])
            for o in ref['occurrences']:
                self.assertFalse(o['original_verified'])
                self.assertTrue(o['occurrence_id'])
                if u['skill']=='writing': self.assertEqual(o['reported_part'],u['part'])
                for src in o['sources']:
                    self.assertTrue(src['source_url'].startswith('https://'))
                    self.assertTrue(src['source_locator'])
        recursively_safe(refs)

    def test_lot16_references(self):
        bank=json.loads((ROOT/'content-src/vstep/lo16.public.json').read_text())
        refs=json.loads((ROOT/'content-src/vstep/lo16.references.json').read_text())
        used={r['topic_id'] for lot in (13,14,15) for u in json.loads((ROOT/f'content-src/vstep/lo{lot}.references.json').read_text())['units'] for r in u['references']}
        by_id={u['id']:u for u in bank['units']}
        self.assertEqual(len(refs['units']),len(by_id))
        self.assertEqual({u['unit_id'] for u in refs['units']},set(by_id))
        for row in refs['units']:
            u=by_id[row['unit_id']]
            self.assertEqual(len(row['references']),1)
            ref=row['references'][0]
            self.assertNotIn(ref['topic_id'],used)
            self.assertEqual(ref['skill'],u['skill'])
            self.assertTrue(ref['occurrences'])
            for o in ref['occurrences']:
                self.assertFalse(o['original_verified'])
                self.assertTrue(o['occurrence_id'])
                if u['skill']=='writing': self.assertEqual(o['reported_part'],u['part'])
                for src in o['sources']:
                    self.assertTrue(src['source_url'].startswith('https://'))
                    self.assertTrue(src['source_locator'])
        recursively_safe(refs)

    def test_lot18_reading_and_provenance(self):
        bank=json.loads((ROOT/'content-src/vstep/lo18.public.json').read_text())
        refs=json.loads((ROOT/'content-src/vstep/lo18.references.json').read_text())
        self.assertEqual(validate(bank),{'units':22,'questions':220,'by_skill':{'reading':22}})
        previous=[u for lot in (10,11,12,13,14,15,16) for u in json.loads((ROOT/f'content-src/vstep/lo{lot}.public.json').read_text())['units']]
        combined=previous+bank['units']
        for field in ('id','family_id','text','prompt'):
            values=[u[field].strip().casefold() for u in combined if field in u]
            self.assertEqual(len(values),len(set(values)),field)
        used={r['topic_id'] for lot in (13,14,15,16) for u in json.loads((ROOT/f'content-src/vstep/lo{lot}.references.json').read_text())['units'] for r in u['references']}
        self.assertEqual({u['unit_id'] for u in refs['units']},{u['id'] for u in bank['units']})
        topics=[]
        for row in refs['units']:
            self.assertEqual(len(row['references']),1)
            ref=row['references'][0]
            self.assertEqual(ref['skill'],'reading')
            self.assertNotIn(ref['topic_id'],used)
            topics.append(ref['topic_id'])
            self.assertTrue(ref['occurrences'])
            for o in ref['occurrences']:
                self.assertFalse(o['original_verified'])
                self.assertIn(o['year'],range(2023,2027))
                self.assertTrue(o['occurrence_id'])
                for src in o['sources']:
                    self.assertTrue(src['source_url'].startswith('https://'))
                    self.assertTrue(src['source_locator'])
        self.assertEqual(len(topics),len(set(topics)))
        recursively_safe(refs)
        bad=copy.deepcopy(bank)
        bad['units'][0]['text']='[1] '+('word '*400)
        with self.assertRaises(ValueError):validate(bad)
        bad=copy.deepcopy(bank)
        bad['units'][0]['questions'][0]['answer']=0
        with self.assertRaises(ValueError):validate(bad)

    def test_lot19_lot20_and_cross_lot(self):
        import collections
        lots=(10,11,12,13,14,15,16,18,19,20)
        data={lot:json.loads((ROOT/f'content-src/vstep/lo{lot}.public.json').read_text()) for lot in lots}
        self.assertEqual(validate(data[19]),{'units':56,'questions':140,'by_skill':{'listening':56}})
        self.assertEqual(validate(data[20]),{'units':21,'questions':0,'by_skill':{'speaking':9,'writing':12}})
        combined=[u for lot in lots for u in data[lot]['units']]
        for field in ('id','family_id','text','prompt'):
            values=[u[field].strip().casefold() for u in combined if field in u]
            self.assertEqual(len(values),len(set(values)),field)
        used={r['topic_id'] for lot in (13,14,15,16,18) for u in json.loads((ROOT/f'content-src/vstep/lo{lot}.references.json').read_text())['units'] for r in u['references']}
        for lot in (19,20):
            refs=json.loads((ROOT/f'content-src/vstep/lo{lot}.references.json').read_text())
            byid={u['id']:u for u in data[lot]['units']}
            self.assertEqual(set(byid),{row['unit_id'] for row in refs['units']})
            topic_ids=set()
            for row in refs['units']:
                u=byid[row['unit_id']]
                self.assertEqual(len(row['references']),2 if u['skill']=='speaking' and u['part']==1 else 1)
                for r in row['references']:
                    self.assertEqual(r['skill'],u['skill'])
                    self.assertTrue(r['occurrences'])
                    if lot==20:
                        self.assertNotIn(r['topic_id'],used|topic_ids)
                    topic_ids.add(r['topic_id'])
                    for o in r['occurrences']:
                        self.assertFalse(o['original_verified'])
                        self.assertIn(o['year'],range(2023,2027))
                        if lot==20:self.assertEqual(o['reported_part'],u['part'])
                        for src in o['sources']:
                            self.assertTrue(src['source_url'].startswith('https://'))
                            self.assertTrue(src['source_locator'])
            recursively_safe(refs)
        self.assertEqual(collections.Counter(u['part'] for u in data[19]['units']),{1:32,2:12,3:12})
        bad=copy.deepcopy(data[19]);bad['units'][0]['script']='hidden'
        with self.assertRaises(ValueError):validate(bad)

    def test_reject_answer_and_transcript(self):
        bad=copy.deepcopy(self.pub)
        bad['units'][0]['questions'][0]['answer']=0
        with self.assertRaises(ValueError):validate(bad)
        bad=copy.deepcopy(self.pub)
        next(u for u in bad['units'] if u['skill']=='listening')['script']='private'
        with self.assertRaises(ValueError):validate(bad)
        with self.assertRaises(ValueError):recursively_safe({'nested':[{'answer':0}]})
        with self.assertRaises(ValueError):recursively_safe({'nested':[{'transcript':'private'}]})
        bad=copy.deepcopy(self.pub);bad['extra']='unexpected'
        with self.assertRaises(ValueError):validate(bad)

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
        lot=src['units'][0]['id'].split('-')[1][1:]
        expected=json.loads((ROOT/f'content-src/vstep/lo{lot}.public.json').read_text())
        self.assertEqual(pub,expected)
        self.assertEqual(len(priv),len(expected['units']))
        for u,p,q in zip(src['units'],pub['units'],priv):
            for item,public,key in zip(u.get('questions',[]),p.get('questions',[]),q['questions']):
                self.assertEqual(item['id'],public['id'])
                self.assertEqual(item['options'][key['answer']],item['options'][item['answer']])
                self.assertNotIn('answer',public)
        sql=sql_seed(pub,priv)
        self.assertTrue(sql.endswith('commit;\n'))
        self.assertEqual(sql.count('insert into public.vle_units('),len(expected['units']))
        if any(u.get('questions') for u in src['units']):
            bad=copy.deepcopy(src)
            u=next(u for u in bad['units'] if u.get('questions'))
            if u['skill']=='reading':u['questions'][0]['evidence'][0]['quote']='not in the passage'
            else:u['questions'][0]['evidence_quote']='not in the recording'
            with self.assertRaises(ValueError):project(bad)
            bad=copy.deepcopy(src)
            next(u for u in bad['units'] if u.get('questions'))['questions'][0]['answer']=True
            with self.assertRaises(ValueError):project(bad)
            bad=copy.deepcopy(src)
            for u in bad['units']:
                for q in u.get('questions',[]):q['answer']=0
            with self.assertRaises(ValueError):project(bad)
        else:
            bad=copy.deepcopy(src);bad['units'][0]['prompt']=''
            with self.assertRaises(ValueError):project(bad)

if __name__=='__main__':unittest.main()
