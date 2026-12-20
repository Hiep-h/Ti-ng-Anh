"""Tests audio plumbing with mocked synthesis; not neural voice QA."""
import json
import math
import struct
import shutil
import tempfile
import unittest
import wave
from pathlib import Path
from render_vstep_piper import split_turns, word_count, load_units, render_one, ROOT, RATE, outside

class PiperTests(unittest.TestCase):
    def test_speakers(self):
        turns=split_turns('Woman: Could you help me?\nMan: Of course.\n')
        self.assertEqual([x[0] for x in turns],['female','male'])
        self.assertEqual(word_count(turns),6)
        with self.assertRaises(ValueError):split_turns('Unknown: Hello.')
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

if __name__=='__main__':unittest.main()
