#!/usr/bin/env python3
"""Offline smoke/regression tests. Run from any directory; never modifies content/."""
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
            self.assertGreaterEqual(m['counts']['vocab_cards'], 92)
            self.assertGreaterEqual(m['counts']['grammar_exercises'], 60)
            self.assertGreaterEqual(m['counts']['dictation'], 10)
            self.assertGreaterEqual(m['counts']['shadowing'], 10)
            self.assertEqual(m['counts']['curriculum_units'], 48)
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
            deck.unlink()
            self.assertIn('thiếu file', run('validate_content.py', False))
            run('build_content.py')
            self.assertEqual(original, snapshot())
            run('validate_content.py')

if __name__ == '__main__':
    unittest.main()
