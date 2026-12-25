import unittest,sys,json,io,tempfile,urllib.error
from pathlib import Path
from unittest.mock import patch,Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
import updater,desktop
class TestUpdate(unittest.TestCase):
 def check(self,tag,old='2.4.1',channel='test',**extra):
  data={'tag_name':tag,'body':'Notes','draft':False,'prerelease':False,**extra}
  with patch.object(updater,'current',return_value={'version':old,'channel':channel}),patch.object(updater.urllib.request,'urlopen',return_value=io.BytesIO(json.dumps(data).encode())):return updater.check()
 def test_old_stable(self):
  r=self.check('v2.4.0');self.assertFalse(r['available']);self.assertEqual(r['latest'],'2.4.0');self.assertEqual(r['channel'],'test')
 def test_new_stable(self):
  self.assertTrue(self.check('v2.5.0')['available'])
 def test_same_stable_supersedes_test(self):
  self.assertTrue(self.check('v2.4.1')['available']);self.assertFalse(self.check('v2.4.1',channel='stable')['available'])
 def test_prerelease_rejected(self):
  self.assertEqual(self.check('v2.6.0',prerelease=True)['state'],'error')
 def test_rate_limit(self):
  with patch.object(updater.urllib.request,'urlopen',side_effect=urllib.error.HTTPError(updater.API,403,'Forbidden',{},None)):
   self.assertEqual(updater.check()['state'],'error')
 def test_unexpected_json_type(self):
  with patch.object(updater.urllib.request,'urlopen',return_value=io.BytesIO(b'[]')):
   r=updater.check();self.assertEqual(r['state'],'error');self.assertFalse(r['available'])
 def test_offline(self):
  with patch.object(updater.urllib.request,'urlopen',side_effect=OSError('offline')):self.assertEqual(updater.check()['state'],'error')
class TestShell(unittest.TestCase):
 def test_native_fallback(self):
  with patch.object(desktop,'native_process',side_effect=RuntimeError('not ready')),patch.object(desktop,'notify') as n,patch.object(desktop,'open_window',return_value='app') as app:
   self.assertEqual(desktop.launch_mode('native'),'app');app.assert_called_once();n.assert_called_once()
 def test_native_ok(self):
  with patch.object(desktop,'native_process',return_value='native') as n,patch.object(desktop,'open_window') as app:
   self.assertEqual(desktop.launch_mode('native'),'native');app.assert_not_called()
 def test_missing_runtime(self):
  with patch.object(desktop,'native_runtime_available',return_value=False):
   with self.assertRaisesRegex(RuntimeError,'Runtime is missing'):desktop.native_process()
 def test_source_only_dependency_exception(self):
  from pip._internal.models.format_control import FormatControl
  f=FormatControl();FormatControl.handle_mutual_excludes(':all:',f.only_binary,f.no_binary);FormatControl.handle_mutual_excludes('proxy-tools',f.no_binary,f.only_binary)
  self.assertEqual(f.get_allowed_formats('proxy-tools'),frozenset({'source'}));self.assertEqual(f.get_allowed_formats('pythonnet'),frozenset({'binary'}))
if __name__=='__main__':unittest.main(verbosity=2)
