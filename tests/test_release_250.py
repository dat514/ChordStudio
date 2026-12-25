import io,json,math,sys,unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
import startup_ui,updater,sound_analyzer as sa
from analysis_engine import SR

class FinalReleaseTests(unittest.TestCase):
    def test_sub_bass_and_sharp(self):
        for hz in (24.5,32.703,51.913,55,103.826,207.652,440):
            with self.subTest(hz=hz):
                t=np.arange(SR*2)/SR
                x=(.4*np.sin(2*np.pi*hz*t)+.1*np.sin(4*np.pi*hz*t)).astype(np.float32)
                events=sa.events_from_mono(x)
                expected=round(69+12*math.log2(hz/440))
                self.assertTrue(any(e['midi']==expected and abs(e['hz']-hz)<1 for e in events))
    def test_single_note_not_fake_key(self):
        r=sa.summarize([{'midi':32,'start':0,'end':2}])
        self.assertEqual(r['root'],'G#'); self.assertEqual(r['kind'],'single'); self.assertIsNone(r['key'])
    def test_short_chord_not_key(self):
        for notes,name in [([54,58,61],'F# major'),([58,61,65],'A# minor')]:
            r=sa.summarize([{'midi':m,'start':0,'end':1.5} for m in notes]);self.assertEqual(r['kind'],'chord');self.assertEqual(r['chordHint'],name);self.assertIsNone(r['key'])
    def test_ambiguous_glide_shows_pitch_and_candidates(self):
        r=sa.summarize([{'midi':m,'start':i*.15,'end':(i+1)*.15} for i,m in enumerate(range(48,60))]);self.assertEqual(r['kind'],'ambiguous');self.assertIsNotNone(r['root']);self.assertTrue(r['candidates']);self.assertIsNone(r['key'])
    def test_no_pitched_events(self):
        r=sa.summarize([]);self.assertEqual(r['kind'],'unpitched');self.assertIsNone(r['root'])
    def test_release_relation(self):
        for tag,relation,available in [('v2.4.0','older',False),('v2.5.0','equal',False),('v2.6.0','newer',True)]:
            with patch.object(updater,'current',return_value={'version':'2.5.0','channel':'stable'}),patch.object(updater.urllib.request,'urlopen',return_value=io.BytesIO(json.dumps({'tag_name':tag,'draft':False,'prerelease':False}).encode())):
                r=updater.check();self.assertEqual(r['relation'],relation);self.assertEqual(r['available'],available)
    def test_chooser_png_and_version(self):
        self.assertEqual(startup_ui.VERSION,json.loads((Path(__file__).resolve().parents[1]/'app'/'version.json').read_text())['version'])
        for lang in ('vi','en'):
            ps=startup_ui.winforms_script(lang)
            self.assertIn('CHORDSTUDIO_CHOOSER_MARK',ps);self.assertNotIn('ToBitmap()',ps)
            self.assertIn('RadioButton',ps);self.assertIn('CHORDSTUDIO_VERSION',ps)

if __name__=='__main__':unittest.main()
