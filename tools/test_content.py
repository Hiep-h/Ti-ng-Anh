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
            self.assertGreaterEqual(m['counts']['vocab_cards'], 1452)
            self.assertGreaterEqual(m['counts']['grammar_exercises'], 1440)
            self.assertGreaterEqual(m['counts']['dictation'], 100)
            self.assertGreaterEqual(m['counts']['shadowing'], 100)
            self.assertGreaterEqual(m['counts']['grammar_lessons'], 48)
            self.assertGreaterEqual(m['counts']['model_answers'], 50)
            self.assertEqual(m['counts']['curriculum_units'], 48)
            for level, minimum in {'A1':265,'A2':279,'B1':488,'B2':420}.items():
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

            for item in m['banks']['grammar']:
                lesson = json.loads((out / item['path']).read_text())
                exercises = lesson['exercises']
                self.assertGreaterEqual(len(exercises), 30)
                if len(exercises) == 30:
                    self.assertEqual(Counter(e['type'] for e in exercises),
                                     Counter(mcq=8, type=7, error=5, order=4, rewrite=3, trans=3))
                    self.assertEqual(Counter(e['answer'] for e in exercises if e['type']=='mcq'),
                                     Counter({0:2,1:2,2:2,3:2}))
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
            dpath = out / 'dict/index.json'
            dd = json.loads(dpath.read_text()); k = next(iter(dd['card_deck'])); dd['card_deck'][k] = 'a1-actions-01' if dd['card_deck'][k] != 'a1-actions-01' else 'b1-work-01'
            dpath.write_text(json.dumps(dd, ensure_ascii=False))
            m = json.loads(manifest.read_text())
            m['banks']['dictionary'][0].update(bytes=dpath.stat().st_size, sha256=hashlib.sha256(dpath.read_bytes()).hexdigest())
            m['content_revision'] = hashlib.sha256(json.dumps(m['banks'], sort_keys=True).encode()).hexdigest()
            manifest.write_text(json.dumps(m))
            self.assertIn('card_deck', run('validate_content.py', False))
            run('build_content.py')
            deck.unlink()
            self.assertIn('thiếu file', run('validate_content.py', False))
            run('build_content.py')
            self.assertEqual(original, snapshot())
            run('validate_content.py')

if __name__ == '__main__':
    unittest.main()
