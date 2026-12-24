import io, json, unittest, urllib.error
from unittest.mock import patch
import updater
import desktop_services as ds
class ReleaseTest(unittest.TestCase):
 def sample(self,tag,**kwargs):
  with patch('updater.urllib.request.urlopen',return_value=io.BytesIO(json.dumps({'tag_name':tag,'draft':False,'prerelease':False,'body':'Notes',**kwargs}).encode())) as req:
   result=updater.check();self.assertEqual(req.call_args[0][0].full_url,'https://api.github.com/repos/dat514/ChordStudio/releases/latest');return result
 def test_new(self):
  x=self.sample('v2.10.0');self.assertTrue(x['available']);self.assertEqual(x['latest'],'2.10.0');self.assertEqual(x['url'],'https://github.com/dat514/ChordStudio/releases/tag/v2.10.0')
 def test_equal_and_older(self):
  for tag in ('v2.2.0','v2.2','v1.99.9'):
   x=self.sample(tag);self.assertFalse(x['available']);self.assertEqual(x['state'],'ok')
 def test_bad_tags_and_prerelease(self):
  self.assertEqual(self.sample('nightly')['state'],'error');self.assertEqual(self.sample('v3.0.0',prerelease=True)['state'],'error')
 def test_http_and_network(self):
  for code,state in ((404,'unavailable'),(403,'error'),(500,'error')):
   with patch('updater.urllib.request.urlopen',side_effect=urllib.error.HTTPError(updater.API,code,'',None,None)):
    x=updater.check();self.assertEqual(x['state'],state);self.assertFalse(x['available']);self.assertIsNone(x['latest'])
  with patch('updater.urllib.request.urlopen',side_effect=TimeoutError('offline')):self.assertEqual(updater.check()['state'],'error')
 def test_no_auto_update_action(self):
  with self.assertRaises(ValueError):ds.launch('update')
  self.assertFalse(hasattr(updater,'stage'));self.assertFalse(hasattr(updater,'apply_pending'))
if __name__=='__main__':unittest.main()
