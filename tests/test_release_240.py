import os,tempfile,sys,json,unittest
from pathlib import Path
from unittest.mock import patch
with tempfile.TemporaryDirectory() as td:
 os.environ['CHORDSTUDIO_HOME']=td
 sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
 import engine_storage as st,desktop_services as ds,external_engines as ee,server,ai_engines as ai
 class Tests(unittest.TestCase):
  def setUp(self):
   self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);(self.root/st.MARKER).touch();self.old=ee.ENGINES;ee.ENGINES=self.root
  def tearDown(self):ee.ENGINES=self.old;self.tmp.cleanup()
  def put(self,p,n):
   path=self.root/p;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b'x'*n)
  def test_actual_size(self):
   self.put('btc/.venv/a',120);self.put('btc/model.pt',500);self.put('chordnet/weights.pth',250);self.put('ultra/old.zip',1000);self.put('qm-vamp/q.dll',200);self.put('outside/big',2048)
   (self.root/'btc'/'link').symlink_to(self.root/'outside',target_is_directory=True)
   d=st.model_usage(self.root);self.assertEqual(d['totalBytes'],1070);self.assertEqual(d['models']['btc']['bytes'],620);self.assertEqual(d['retiredUltra']['bytes'],1000);self.assertTrue(d['retiredUltra']['deletionAllowed'])
  def test_empty(self):
   st.ensure_subfolders(self.root);self.assertFalse((self.root/'ultra').exists());self.assertFalse(st.model_usage(self.root)['retiredUltra']['present']);self.assertEqual(st.model_usage(self.root)['totalBytes'],0)
  def test_cleanup(self):
   self.put('btc/file',10);self.put('chordnet/file',15);self.put('ultra/file',30);self.put('mid/file',5)
   with patch.object(ds,'capabilities',return_value={}):ds.delete('retired-ultra')
   self.assertFalse((self.root/'ultra').exists());self.assertTrue((self.root/'btc/file').exists());self.assertTrue((self.root/'chordnet/file').exists());self.assertTrue((self.root/'mid/file').exists())
  def test_protected(self):
   (self.root/st.MARKER).unlink();self.put('ultra/file',30)
   with self.assertRaises(ValueError):ds.delete('retired-ultra')
   self.assertTrue((self.root/'ultra/file').exists())
  def test_reject_link(self):
   self.put('btc/file',30);(self.root/'ultra').symlink_to(self.root/'btc',target_is_directory=True)
   with self.assertRaises(ValueError):ds.delete('retired-ultra')
   self.assertTrue((self.root/'btc/file').exists());self.assertFalse(st.model_usage(self.root)['retiredUltra']['deletionAllowed'])
  def test_retired_model_blocked(self):
   for e in ('ultra','mid'):
    for act in ('install','fix'):
     with self.assertRaises(ValueError):ds.launch(act,e)
    self.assertEqual(server.validate_options({'engine':e})['engine'],'btc');self.assertEqual(ds._defaults({'engine':e})['engine'],'btc');self.assertFalse(ai.ready(self.root,e))
  def test_caps(self):
   with patch.object(ee,'vamp_status',return_value='missing'),patch.object(ee,'btc_ready',return_value=False):c=ee.capabilities()
   self.assertEqual(set(c['installation']),{'btc','chordnet','lv-chordia','vamp','beat-this','basic-pitch','crepe'});self.assertNotIn('ultra',c);self.assertNotIn('mid',c)
  def test_preserve_stamp(self):
   for p in ('src/evaluation/test.py','config/ChordMini.yaml','requirements.txt'):self.put('chordnet/source/'+p,10)
   w=self.root/'chordnet/source/checkpoints/2e1d_model_best.pth';w.parent.mkdir();w.write_bytes(b'PK\x03\x04'+b'x'*100000)
   py=ai.python_path(self.root,'chordnet');py.parent.mkdir(parents=True);py.touch()
   stamp={'engine':'chordnet','verified':True,'adapter':2,'devices':['cpu'],'weights':[[w.stat().st_size,w.stat().st_mtime_ns]]}
   (self.root/'chordnet/verified.json').write_text(json.dumps(stamp));self.assertTrue(ai.ready(self.root,'chordnet'));self.assertEqual(ai.devices(self.root,'chordnet'),['cpu'])
if __name__=="__main__":unittest.main(verbosity=2)
