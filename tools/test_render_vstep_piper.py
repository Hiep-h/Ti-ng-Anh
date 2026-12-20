"""Tests audio plumbing with mocked synthesis; not neural voice QA."""
import json
import math
import struct
import shutil
import ctypes.util
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from render_vstep_piper import split_turns, word_count, apply_overrides, load_units, render_one, ROOT, RATE, outside
from verify_vstep_audio import inspect_mp3

class PiperTests(unittest.TestCase):
    def test_speakers(self):
        turns=split_turns('Woman: Could you help me?\nMan: Of course.\n')
        self.assertEqual([x[0] for x in turns],['female','male'])
        self.assertEqual(word_count(turns),6)
        with self.assertRaises(ValueError):split_turns('Unknown: Hello.')
        self.assertEqual(split_turns('Man: First line.\nContinuation.')[1][0],'male')
    @unittest.skipUnless(sys.platform=="linux" and ctypes.util.find_library("seccomp"), "Linux/libseccomp required")
    def test_offline_guard(self):
        child="""import socket, errno
for family in (socket.AF_INET, socket.AF_INET6):
    try:
        socket.socket(family, socket.SOCK_STREAM)
    except OSError as e:
        assert e.errno == errno.EPERM
    else:
        raise AssertionError("socket opened")
"""
        code=("from piper_offline_guard import deny_network\nimport subprocess,sys\ndeny_network()\n"
              + f"subprocess.run([sys.executable, '-c', {child!r}],check=True)")
        subprocess.run([sys.executable, '-c', code],cwd=ROOT/'tools',check=True)
    def test_inline_speaker_labels(self):
        x=split_turns('Customer: May I exchange this? Clerk: Yes, please bring the receipt.')
        self.assertEqual(x,[('female','May I exchange this?'),('male','Yes, please bring the receipt.')])
        y=split_turns('Waiter: The fish is sold out. Customer: I will have soup.')
        self.assertEqual(y,[('male','The fish is sold out.'),('female','I will have soup.')])
        self.assertEqual(word_count(y),9)
        self.assertEqual(split_turns('Man: First line.\nContinuation.'),[('male','First line.'),('male','Continuation.')])
    def test_phonetic_override(self):
        u=dict(id='L1-L14-04',turns=[('male','The Qin-period exhibition.')],words=4,script_sha256='original')
        apply_overrides([u],{'L1-L14-04':{'Qin':'tʃɪn'}})
        self.assertEqual(u['turns'][0][1],'The [[tʃɪn]]-period exhibition.')
        self.assertEqual((u['words'],u['script_sha256']),(4,'original'))
        self.assertEqual(len(u['synthesis_turns_sha256']),64)
        with self.assertRaises(ValueError):apply_overrides([u],{'L1-L14-04':{'Qin':'tʃɪn'}})
        with self.assertRaises(ValueError):apply_overrides([u],{'unknown':{'Qin':'tʃɪn'}})
    def test_reject_repo(self):
        with self.assertRaises(ValueError):outside(ROOT/'content')
    def test_duplicate_and_state(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'input.json'
            unit=dict(skill='listening',id='L1-L12-01',part=1,version=1,split='practice',audio_status='missing',script='Hello there.')
            p.write_text(json.dumps(dict(units=[unit,unit])))
            with self.assertRaises(ValueError):load_units([p])
            unit['audio_status']='ready';p.write_text(json.dumps(dict(units=[unit])))
            with self.assertRaises(ValueError):load_units([p])
    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg/ffprobe not installed")
    def test_mp3_plumbing(self):
        # Synthetic tone is a fixture only. No fixture is ever handed to learners.
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);dest=root/'preview.mp3'
            turns=[('male','one two three four five six seven eight nine ten')]
            unit=dict(id='L1-L12-99',source_version=1,part=1,turns=turns,words=10,script_sha256='fixture')
            def fake(role,text,path,scale):
                duration=4.1*scale
                with wave.open(str(path),'wb') as f:
                    f.setnchannels(1);f.setsampwidth(2);f.setframerate(RATE)
                    f.writeframes(b''.join(struct.pack('<h',int(1000*math.sin(i*2*math.pi*440/RATE))) for i in range(int(RATE*duration))))
            report=render_one(unit,dest,fake,root)
            self.assertTrue(135<=report['wpm']<=155)
            self.assertEqual(report['status'],'generated_preview_not_reviewed')
            self.assertGreater(report['bytes'],0)
            metrics=inspect_mp3(dest)
            self.assertEqual(metrics['clipped_samples'],0)
            self.assertAlmostEqual(metrics['duration'],report['duration_seconds'],places=2)

if __name__=='__main__':unittest.main()
