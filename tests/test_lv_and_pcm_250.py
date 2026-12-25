import json, tempfile, unittest, wave, subprocess, sys
from pathlib import Path
from unittest.mock import patch
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
import ai_engines as ai, engine_storage as st, server, desktop_services as ds, media_tools as mt, analysis_engine as ae

class LVTests(unittest.TestCase):
    def test_storage_legacy_and_grouped(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)
            self.assertEqual(st.engine_dir(root,'lv-chordia'),root/'chords'/'lv-chordia')
            legacy=root/'mid';legacy.mkdir();(legacy/'existing').write_bytes(b'old')
            self.assertEqual(st.engine_dir(root,'lv-chordia'),legacy)
            self.assertEqual(st.model_usage(root)['models']['lv-chordia']['bytes'],3)
    def test_all_five_weights_required_and_marker(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);folder=st.engine_dir(root,'lv-chordia');py=ai.python_path(root,'lv-chordia');py.parent.mkdir(parents=True);py.touch()
            site=ai.site_packages(root,'lv-chordia')
            if sys.platform!='win32':site=folder/'.venv/lib/python3.12/site-packages'
            for name in ('lv_chordia/chord_recognition.py','lv_chordia/data/submission_chord_list.txt'):
                f=site/name;f.parent.mkdir(parents=True,exist_ok=True);f.touch()
            for name in ('torch','librosa'):(site/name).mkdir()
            weights=ai.checkpoint_files(root,'lv-chordia');self.assertEqual(len(weights),5)
            for w in weights:
                w.parent.mkdir(parents=True,exist_ok=True);w.write_bytes(b'PK\x03\x04'+b'x'*100000)
            self.assertEqual(ai.installed_state(root,'lv-chordia')['state'],'installed')
            marker=folder/'verified.json';marker.write_text(json.dumps({'engine':'lv-chordia','verified':True,'adapter':2,'devices':['cpu'],'weights':[[w.stat().st_size,w.stat().st_mtime_ns] for w in weights]}))
            self.assertTrue(ai.ready(root,'lv-chordia'));weights[-1].unlink();self.assertFalse(ai.ready(root,'lv-chordia'));self.assertEqual(ai.installed_state(root,'lv-chordia')['state'],'partial')
    def test_accept_new_engine_and_keep_default(self):
        self.assertEqual(server.validate_options({'engine':'lv-chordia'})['engine'],'lv-chordia')
        self.assertEqual(ds._defaults({'engine':'lv-chordia'})['engine'],'lv-chordia')
        self.assertEqual(server.validate_options({})['engine'],'btc')
        self.assertEqual(ai.validate_smoke([[0,2,'F#:maj'],[2,4,'D#:min']],4),['F#','D#m'] )
    def test_no_reinstall_for_valid_legacy_environment(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);(root/'mid').mkdir();py=ai.python_path(root,'lv-chordia') # empty legacy not reused
            legacy=root/'mid'/'.venv';legacy.mkdir();py=ai.python_path(root,'lv-chordia');py.parent.mkdir(parents=True);py.touch()
            with patch('builtins.input',return_value='y'),patch.object(ai,'verify',return_value={}) as verify,patch.object(ai.subprocess,'run') as run:
                ai.setup_lv_chordia(root);verify.assert_called_once_with(root,'lv-chordia');run.assert_not_called()

class PCMTests(unittest.TestCase):
    def test_vbr_decode_and_sample_addressing(self):
        with tempfile.TemporaryDirectory() as t:
            d=Path(t);src=d/'source.wav';sr=44100
            x=np.concatenate([.3*np.sin(2*np.pi*f*np.arange(sr*2)/sr) for f in (220,330,440,550)])
            with wave.open(str(src),'wb') as w:
                w.setparams((1,2,sr,0,'NONE','not compressed'));w.writeframes((x*32767).astype('<i2').tobytes())
            mp3=d/'source.mp3';subprocess.run([ae.ffmpeg(),'-v','error','-i',str(src),'-codec:a','libmp3lame','-q:a','4',str(mp3)],check=True);src.unlink()
            target=mt.sync_audio(d,mp3,ae.ffmpeg());stamp=target.stat().st_mtime_ns
            with wave.open(str(target),'rb') as w:
                self.assertEqual(w.getframerate(),44100);self.assertEqual(w.getnchannels(),2)
                for second,hz in [(6.4,550),(2.7,330),(.8,220),(4.4,440)]:
                    w.setpos(round(second*sr));samples=np.frombuffer(w.readframes(sr//2),dtype='<i2').reshape(-1,2)[:,0]
                    peak=np.argmax(np.abs(np.fft.rfft(samples*np.hanning(len(samples)))))*sr/len(samples)
                    self.assertAlmostEqual(peak,hz,delta=3)
            self.assertEqual(mt.sync_audio(d,mp3,ae.ffmpeg()).stat().st_mtime_ns,stamp)
            self.assertGreater(mt.sizes(d)['audio'],0);self.assertTrue(mp3.is_file())
if __name__=='__main__':unittest.main()
