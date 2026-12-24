"""End-to-end subprocess tests for the native JSON bridge (no GPU/display)."""
import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
import numpy as np
from scipy.io.wavfile import write, read
from test_engine import synth
ROOT=Path(__file__).resolve().parents[1]

class NativeBridgeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.d=Path(self.tmp.name)
        self.env={**os.environ,'CHORDSTUDIO_HOME':str(self.d/'home'),'CHORDSTUDIO_DATA':str(self.d/'home/data'),'CHORDSTUDIO_ENGINE_DIR':str(self.d/'home/engines'),'OPENBLAS_NUM_THREADS':'2','PYTHONIOENCODING':'utf-8'}
    def call(self,*args,ok=True):
        p=subprocess.run([sys.executable,str(ROOT/'native_bridge.py'),*map(str,args)],env=self.env,capture_output=True,text=True,encoding='utf-8',timeout=150)
        self.assertEqual(p.returncode,0 if ok else 1,p.stderr+'\n'+p.stdout)
        obj=json.loads(p.stdout)
        self.assertEqual('error' in obj,not ok,obj)
        return obj,p.stderr
    def test_runtime(self):
        self.assertTrue(self.call('self-test')[0]['ok'])
    def test_sound_and_audio(self):
        p=self.d/'test A4.wav';t=np.arange(22050*2)/22050;write(p,22050,(np.sin(2*np.pi*440*t)*12000).astype('int16'));old=p.read_bytes();out=self.d/'decoded.wav'
        r,log=self.call('sound','--path',p,'--mode','mono','--output',out)
        self.assertEqual(r['analysis']['kind'],'single');self.assertEqual(r['analysis']['root'],'A');self.assertIsNone(r['analysis']['key']);self.assertTrue(any(e['midi']==69 for e in r['analysis']['events']));self.assertEqual(p.read_bytes(),old)
        sr,y=read(out);self.assertEqual(sr,44100);self.assertEqual(y.shape[1],2);self.assertIn('CS_PROGRESS ',log)
        self.call('sound','--path',p,'--output',out,ok=False)
    def test_song_and_midi(self):
        p=self.d/'song.wav';synth(p);old=p.read_bytes();r,log=self.call('import','--path',p,'--engine','low','--device','cpu');self.assertEqual(r['kind'],'song');self.assertIn('CS_PROGRESS ',log);sid=r['meta']['id'];self.assertTrue(Path(r['audio']).is_file());self.assertEqual(p.read_bytes(),old)
        self.assertEqual(self.call('library')[0]['songs'][0]['id'],sid);self.assertEqual(self.call('song','--id',sid)[0]['analysis']['cells'],r['analysis']['cells']);out=self.d/'chords.mid';self.call('export-midi','--id',sid,'--output',out);self.assertEqual(out.read_bytes()[:4],b'MThd');self.call('export-midi','--id',sid,'--output',out,ok=False)
    def test_unverified_model_not_substituted(self):
        p=self.d/'sound.wav';write(p,22050,np.zeros(22050,dtype='int16'))
        for engine in ('mid','ultra'):
            r,_=self.call('import','--path',p,'--engine',engine,ok=False);self.assertIn('not verified',r['error'])
        self.assertEqual(self.call('library')[0]['songs'],[])
    def test_invalid_song_id(self):
        self.call('song','--id','../../etc',ok=False)

if __name__=='__main__':unittest.main()
