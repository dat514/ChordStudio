import json,tempfile,unittest,sys,math
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
import numpy as np
from scipy.io.wavfile import write
import sound_ai as ai, sound_analyzer as sa, engine_storage as st

class SoundAITests(unittest.TestCase):
 def test_storage_and_ready_requires_fingerprint(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);self.assertEqual(ai.folder(root,'basic-pitch'),root/'pitch'/'basic-pitch');self.assertFalse(ai.ready(root,'crepe'))
   for name in ai.NAMES:
    py=ai.python_path(root,name);py.parent.mkdir(parents=True,exist_ok=True);py.touch()
    site=ai.folder(root,name)/('.venv/Lib/site-packages' if sys.platform=='win32' else '.venv/lib/python3.10/site-packages');site.mkdir(parents=True)
    for dep in ('basic_pitch','onnxruntime') if name=='basic-pitch' else ('torchcrepe','torch','torchaudio'):
     p=site/dep/'__init__.py';p.parent.mkdir(parents=True);p.write_text('')
    w=ai.weights(root,name);w.parent.mkdir(parents=True,exist_ok=True);w.write_bytes(b'1'*20000)
    self.assertEqual(ai.installed_state(root,name)['state'],'installed')
    ai.marker(root,name).write_text(json.dumps({'adapter':ai.ADAPTER,'model':name,'device':'cpu','fingerprint':ai.fingerprint(root,name)}))
    self.assertTrue(ai.ready(root,name));w.unlink();self.assertFalse(ai.ready(root,name))
 def test_crepe_validation_and_contours(self):
  data={'model':'crepe','device':'cpu','pitch':[57.2]*100+[None],'quality':[.9]*100+[0.],'dt':.01}
  p,q,dt=ai.validate_payload('crepe',data,1.)
  e=sa.events_from_track(p,q,dt,1.)[0];self.assertEqual(e['midi'],57);self.assertAlmostEqual(e['cents'],20,places=1);self.assertTrue(e['contour'])
  data['quality'][5]=2
  with self.assertRaises(ValueError):ai.validate_payload('crepe',data,1.)
 def test_basic_pitch_bounds(self):
  r={'model':'basic-pitch','device':'cpu','events':[{'start':.1,'end':1.1,'midi':57,'hz':220.,'strength':.8,'cents':0.,'contour':[[0,0],[.5,33.3],[1.0,0]]}]}
  e=ai.validate_payload('basic-pitch',r,1.)[0];self.assertEqual(e['end'],1.);self.assertEqual(e['contour'],[[0,0],[.5,33.3]])
 def test_ai_dispatch_and_fallback(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);file=root/'x.wav';sr=sa.SR;t=np.arange(sr)/sr;write(file,sr,(.6*np.sin(2*np.pi*220*t)).astype('f'))
   with patch.object(ai,'ready',return_value=True),patch.object(ai,'invoke',return_value=(np.full(101,57.),np.full(101,.95),.01)):
    r=sa.analyze_sample(file,'mono',engine_root=root);self.assertTrue(r['aiUsed']);self.assertEqual(r['root'],'A');self.assertIn('CREPE full',r['method'])
   with patch.object(ai,'ready',return_value=True),patch.object(ai,'invoke',side_effect=RuntimeError('simulated inference failure')):
    r=sa.analyze_sample(file,'mono',engine_root=root);self.assertFalse(r['aiUsed']);self.assertEqual(r['method'],'YIN');self.assertTrue(r['warnings'])
   with patch.object(ai,'ready',return_value=True),patch.object(ai,'invoke') as invoke:
    r=sa.analyze_sample(file,'mono',engine_root=root,prefer_ai=False);invoke.assert_not_called();self.assertFalse(r['aiUsed']);self.assertEqual(r['warnings'],[])
 def test_real_dsp_long_sample_and_sub_bass(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);file=root/'long.wav';sr=sa.SR;t=np.arange(sr*121)/sr;write(file,sr,(.35*np.sin(2*np.pi*25.9565*t)).astype('f'))
   r=sa.analyze_sample(file,'mono',engine_root=root,prefer_ai=False);self.assertGreater(r['duration'],120);self.assertEqual(r['root'],'G#');self.assertIsNone(r['key']);self.assertTrue(r['events'])
 def test_auto_merge_neural_polyphony(self):
  def e(m):return {'midi':m,'start':0.,'end':1.,'strength':.9,'contour':[]}
  self.assertEqual({z['midi'] for z in sa.merge_events([e(54)],[e(54),e(58),e(61)])},{54,58,61})

if __name__=='__main__':unittest.main()
