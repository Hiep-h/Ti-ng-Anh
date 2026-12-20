#!/usr/bin/env python3
"""Offline smoke/regression tests. Run from any directory; never modifies content/."""
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parent

class ContentTests(unittest.TestCase):
    def test_build_validate_and_corruption(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            env = dict(os.environ, CONTENT_OUT=str(out))
            def run(script, okay=True):
                result = subprocess.run([sys.executable, str(TOOLS / script)],
                                        env=env, capture_output=True, text=True)
                self.assertEqual(result.returncode == 0, okay, result.stdout + result.stderr)
                return result.stdout
            def snapshot():
                return {p.relative_to(out).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in out.rglob('*.json')}
            run('build_content.py')
            run('validate_content.py')
            manifest = out / 'manifest.json'
            m = json.loads(manifest.read_text())
            self.assertGreaterEqual(m['counts']['vocab_cards'], 1876)
            self.assertGreaterEqual(m['counts']['grammar_exercises'], 1440)
            self.assertGreaterEqual(m['counts']['dictation'], 100)
            self.assertGreaterEqual(m['counts']['shadowing'], 100)
            self.assertGreaterEqual(m['counts']['grammar_lessons'], 48)
            self.assertGreaterEqual(m['counts']['model_answers'], 50)
            self.assertEqual(m['counts']['curriculum_units'], 48)
            for level, minimum in {'A1':318,'A2':302,'B1':651,'B2':561}.items():
                self.assertGreaterEqual(m['vocab_by_level'][level], minimum)
            # Coverage and balance of the complete public practice bank and 30-question lessons.
            complete = set()
            for item in m['banks']['model']:
                complete.update(json.loads((out / item['path']).read_text())['answers'])
            registry = json.loads((TOOLS.parent / 'content-src/practice_model_registry.json').read_text())['prompts']
            self.assertEqual(complete, set(registry))
            lot6_ids = {'b1-rep', 'a2-verbpat', 'b2-passadv', 'b2-verbmean', 'a2-adv', 'b2-relnd', 'b2-cond3', 'b2-compadv', 'b1-quant', 'b2-purpose'}
            actual_grammar_ids = {json.loads((out / x['path']).read_text())['id'] for x in m['banks']['grammar']}
            self.assertTrue(lot6_ids <= actual_grammar_ids)
            # All 48 A1-B2 curriculum IDs must have actual static lessons.
            curriculum = json.loads((out / 'curriculum/a1-b2.json').read_text())['units']
            core_ids = {u['grammar_id'] for u in curriculum}
            self.assertEqual(len({u['can_do_vi'] for u in curriculum}), 48)
            goals = json.loads((TOOLS.parent / 'content-src/curriculum_can_do.json').read_text())
            self.assertEqual({u['grammar_id']: u['can_do_vi'] for u in curriculum}, goals)
            self.assertEqual(len(core_ids),48)
            self.assertEqual({g for g in actual_grammar_ids if g[:2] in ('a1','a2','b1','b2')}, core_ids)
            for bank in ('dictation','shadowing'):
                drills = [x for item in m['banks'][bank]
                          for x in json.loads((out / item['path']).read_text())['items']]
                level_counts = Counter(x['level'] for x in drills)
                for level, minimum in {'A1':10,'A2':23,'B1':35,'B2':32}.items():
                    self.assertGreaterEqual(level_counts[level], minimum)
                scripts = [' '.join(x['segments']) if bank=='dictation'
                           else ' '.join(seg['text'] for seg in x['segments']) for x in drills]
                self.assertEqual(len(scripts), len(set(scripts)), f'{bank}: duplicate script')
                if bank == 'shadowing':
                    lot7 = [x for x in drills if '-lo7-' in x['id']]
                    self.assertEqual(len(lot7),25)
                    self.assertTrue(all(any(' | ' in s['text'] for s in x['segments']) for x in lot7))

            for item in m['banks']['grammar']:
                lesson = json.loads((out / item['path']).read_text())
                exercises = lesson['exercises']
                self.assertGreaterEqual(len(exercises), 30)
                if len(exercises) == 30:
                    self.assertEqual(Counter(e['type'] for e in exercises),
                                     Counter(mcq=8, type=7, error=5, order=4, rewrite=3, trans=3))
                    self.assertEqual(Counter(e['answer'] for e in exercises if e['type']=='mcq'),
                                     Counter({0:2,1:2,2:2,3:2}))
            a1 = json.loads((out/'grammar/a1-art.json').read_text())
            b2 = json.loads((out/'grammar/b2-art.json').read_text())
            self.assertFalse({q['q'] for q in a1['exercises'] if q['type']=='mcq'} &
                             {q['q'] for q in b2['exercises'] if q['type']=='mcq'})
            # Catalog, stable IDs, and exact practice coverage.
            toeic = [json.loads((out / e['path']).read_text()) for e in m['banks']['toeic']]
            self.assertGreaterEqual(len(toeic), 43)
            floor = {2:36,3:21,4:21,5:88,6:36,7:45}
            for part, minimum in floor.items():
                qs = [q for t in toeic if t['part']==part for q in t['items']]
                self.assertGreaterEqual(len(qs), minimum)
                answer_positions = Counter(q['answer'] for q in qs)
                self.assertEqual(set(answer_positions), set(range(3 if part==2 else 4)))
                self.assertLessEqual(max(answer_positions.values()) - min(answer_positions.values()),
                                     max(2,len(qs)//5))
            self.assertGreaterEqual(m['counts']['toeic_questions'], 265)
            self.assertEqual(len({q['id'] for t in toeic for q in t['items']}), m['counts']['toeic_questions'])
            self.assertTrue(all(e['version']==t['version'] for e,t in zip(m['banks']['toeic'],toeic)))
            for part in (3,4):
                self.assertGreaterEqual(sum(t['version']>=2 for t in toeic if t['part']==part),3)
            self.assertTrue(all(t['split']=='practice' for t in toeic))
            all_cards = {c['id']:d['id'] for e in m['banks']['vocab']
                         for d in [json.loads((out/e['path']).read_text())] for c in d['cards']}
            self.assertEqual(json.loads((out/'dict/index.json').read_text())['card_deck'], all_cards)
            self.assertTrue(all('version' in e and 'n' in e and 'status' in e for bank in ('vocab','grammar') for e in m['banks'][bank]))
            self.assertFalse((out/'vstep').exists(), 'VLE draft content must never be emitted as public static bank')
            entries = [c for e in m['banks']['vocab'] for c in json.loads((out/e['path']).read_text())['cards']]
            self.assertEqual(len(entries),len({(c['w'].strip().casefold(),c['pos'].strip().casefold()) for c in entries}))
            original = snapshot()
            run('build_content.py')
            self.assertEqual(original, snapshot(), 'rebuild must be deterministic')
            # Invalid manifest count even though every file hash is valid.
            m['counts']['vocab_cards'] += 1
            manifest.write_text(json.dumps(m))
            self.assertIn('counts', run('validate_content.py', False))
            run('build_content.py')
            # Invalid file contents (manifest hash and byte count mismatch).
            deck = out / 'vocab/b1-work-01.json'
            deck.write_bytes(deck.read_bytes() + b' ')
            self.assertIn('hash', run('validate_content.py', False))
            run('build_content.py')
            # Duplicate card ID with valid byte count and hash.
            deck_data = json.loads(deck.read_text())
            deck_data['cards'].append(deck_data['cards'][0])
            deck.write_text(json.dumps(deck_data, ensure_ascii=False))
            m = json.loads(manifest.read_text())
            entry = next(f for f in m['banks']['vocab'] if f['path'] == 'vocab/b1-work-01.json')
            entry.update(bytes=deck.stat().st_size, sha256=hashlib.sha256(deck.read_bytes()).hexdigest())
            m['content_revision'] = hashlib.sha256(json.dumps(m['banks'], sort_keys=True).encode()).hexdigest()
            manifest.write_text(json.dumps(m))
            self.assertIn('trùng id', run('validate_content.py', False))
            run('build_content.py')
            # A seemingly similar stem without an actual word/form must be rejected.
            deck_data = json.loads(deck.read_text())
            deck_data['cards'][0]['ex'] = 'The application was received yesterday.'
            deck.write_text(json.dumps(deck_data, ensure_ascii=False))
            m = json.loads(manifest.read_text())
            entry = next(f for f in m['banks']['vocab'] if f['path'] == 'vocab/b1-work-01.json')
            entry.update(bytes=deck.stat().st_size, sha256=hashlib.sha256(deck.read_bytes()).hexdigest())
            m['content_revision'] = hashlib.sha256(json.dumps(m['banks'], sort_keys=True).encode()).hexdigest()
            manifest.write_text(json.dumps(m))
            self.assertIn('ví dụ không chứa nguyên mục từ', run('validate_content.py', False))
            run('build_content.py')
            model = out / 'model/vle-lo3.json'
            model_data = json.loads(model.read_text())
            model_data['answers']['S2-02']['prompt_version'] = 999
            model.write_text(json.dumps(model_data, ensure_ascii=False))
            m = json.loads(manifest.read_text())
            entry = next(f for f in m['banks']['model'] if f['path'] == 'model/vle-lo3.json')
            entry.update(bytes=model.stat().st_size, sha256=hashlib.sha256(model.read_bytes()).hexdigest())
            m['content_revision'] = hashlib.sha256(json.dumps(m['banks'], sort_keys=True).encode()).hexdigest()
            manifest.write_text(json.dumps(m))
            self.assertIn('prompt/version/split', run('validate_content.py', False))
            run('build_content.py')
            # Tóm tắt trong manifest (loader tải lười dựa vào) phải khớp nội dung file
            m = json.loads(manifest.read_text())
            next(f for f in m['banks']['vocab'] if f['path'] == 'vocab/b1-work-01.json')['n'] += 1
            m['content_revision'] = hashlib.sha256(json.dumps(m['banks'], sort_keys=True).encode()).hexdigest()
            manifest.write_text(json.dumps(m))
            self.assertIn('tóm tắt sai', run('validate_content.py', False))
            run('build_content.py')
            # Corruption with correct manifest hashes must still fail semantic validation.
            def tamper(bank, path, edit, expected):
                m = json.loads(manifest.read_text())
                entry = next(e for e in m['banks'][bank] if e['path']==path)
                p = out/path
                d = json.loads(p.read_text())
                edit(d)
                p.write_text(json.dumps(d, ensure_ascii=False))
                entry.update(bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest())
                m['content_revision'] = hashlib.sha256(json.dumps(m['banks'], sort_keys=True).encode()).hexdigest()
                manifest.write_text(json.dumps(m))
                self.assertIn(expected, run('validate_content.py', False))
                run('build_content.py')
            path = next(e['path'] for e in m['banks']['toeic'] if e['part']==3)
            tamper('toeic',path,lambda d:d['items'][0].update(answer=True),'answer index invalid')
            tamper('toeic',path,lambda d:d['items'][0]['evidence'][0].update(quote='not in the script'),'evidence not found')
            tamper('toeic',path,lambda d:d.update(split='mock'),'only practice may be public')
            tamper('toeic',path,lambda d:d.update(version=True),'version must be a positive integer')
            # Recreate Anti's Part 3 skew by moving every D answer to A. All hashes
            # and individual set schemas remain valid, so the aggregate check must catch it.
            m = json.loads(manifest.read_text())
            for entry in m['banks']['toeic']:
                if entry['part']!=3: continue
                p = out/entry['path']
                d = json.loads(p.read_text())
                for q in d['items']:
                    if q['answer']==3:
                        q['options'][0],q['options'][3]=q['options'][3],q['options'][0]
                        q['answer']=0
                p.write_text(json.dumps(d,ensure_ascii=False))
                entry.update(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
            m['content_revision'] = hashlib.sha256(json.dumps(m['banks'],sort_keys=True).encode()).hexdigest()
            manifest.write_text(json.dumps(m))
            self.assertIn('TOEIC Part 3: phân bố',run('validate_content.py',False))
            run('build_content.py')
            tamper('dictionary','dict/index.json',lambda d:d['card_deck'].clear(),'card_deck')
            tamper('model','model/vle-lo3.json',lambda d:d['answers']['S2-02'].update(prompt_version=True),'số nguyên')
            deck.unlink()
            self.assertIn('thiếu file', run('validate_content.py', False))
            run('build_content.py')
            self.assertEqual(original, snapshot())
            run('validate_content.py')

if __name__ == '__main__':
    unittest.main()
