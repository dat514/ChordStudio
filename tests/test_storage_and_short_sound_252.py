import sys,tempfile,unittest,json
from pathlib import Path
from unittest.mock import patch
import numpy as np
from scipy.io.wavfile import write
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
import sound_analyzer as sa, storage_overview as so, engine_storage as es

class ShortSoundTests(unittest.TestCase):
 def test_short_pitched_sample(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/'shot.wav';t=np.arange(int(.08*sa.SR))/sa.SR;write(p,sa.SR,(.4*np.sin(2*np.pi*311.127*t)).astype('f'))
   for mode in ('mono','poly','auto'):
    r=sa.analyze_sample(p,mode,engine_root=Path(td),prefer_ai=False)
    self.assertEqual(r['root'],'D#');self.assertTrue(r['events']);self.assertEqual(r['stats']['noteCount'],len(r['events']));json.dumps(r,allow_nan=False)
 def test_silence_still_has_measurements(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/'silence.wav';write(p,sa.SR,np.zeros(sa.SR,dtype='f'))
   r=sa.analyze_sample(p,'auto',engine_root=Path(td),prefer_ai=False)
   self.assertEqual(r['kind'],'unpitched');self.assertIsNone(r['key']);self.assertEqual(r['stats']['noteCount'],0);self.assertIsNone(r['stats']['peakDbfs']);json.dumps(r,allow_nan=False)
class StorageTests(unittest.TestCase):
 def test_managed_counts_and_refresh(self):
  with tempfile.TemporaryDirectory() as td:
   home=Path(td)/'home';root=home/'engines';data=home/'data';model=es.engine_dir(root,'basic-pitch');model.mkdir(parents=True);(model/'weights').write_bytes(b'x'*100)
   for path,n in [(data/'library'/'song.wav',200),(home/'runtime'/'python.exe',300),(home/'apps'/'app.py',400),(data/'logs'/'x.log',50),(data/'prefs.json',10)]:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b'x'*n)
   with patch.object(es,'default_root',return_value=root):
    r=so.inventory(home,data,root);self.assertEqual(r['totalBytes'],1060);self.assertEqual(r['groups']['models'],100);self.assertEqual(r['groups']['music'],200);self.assertEqual(r['groups']['runtime'],300);self.assertTrue(next(x for x in r['models'] if x['id']=='basic-pitch')['deletionAllowed']);self.assertTrue(next(x for x in r['models'] if x['id']=='crepe')['estimate']['downloadMB']);(model/'weights').unlink();self.assertEqual(so.inventory(home,data,root)['totalBytes'],960)
 def test_external_folder_excludes_unmanaged_files(self):
  with tempfile.TemporaryDirectory() as td:
   home=Path(td)/'home';root=Path(td)/'external';root.mkdir();(root/'personal.wav').write_bytes(b'x'*1000);p=es.engine_dir(root,'btc');p.mkdir(parents=True);(p/'model').write_bytes(b'x'*10)
   r=so.inventory(home,home/'data',root);self.assertEqual(r['totalBytes'],10);self.assertFalse(next(x for x in r['models'] if x['id']=='btc')['deletionAllowed'])
