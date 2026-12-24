import json,os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import desktop_services as ds

class StorageTests(unittest.TestCase):
    def test_saved_folder_is_next_launch_only(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); old=root/'old'; new=root/'new'; old.mkdir(); new.mkdir()
            marker=old/'test-song'; marker.write_text('preserve me');cfg=root/'storage.json'
            cfg.write_text(json.dumps({'home':str(new)}))
            with patch.dict(os.environ,{'CHORDSTUDIO_HOME':str(old),'CHORDSTUDIO_STORAGE_CONFIG':str(cfg)}):
                s=ds.storage_status(); self.assertEqual(s['home'],str(old));self.assertEqual(s['nextHome'],str(new));self.assertTrue(s['restartRequired']);self.assertEqual(marker.read_text(),'preserve me')
            with patch.dict(os.environ,{'CHORDSTUDIO_HOME':str(new),'CHORDSTUDIO_STORAGE_CONFIG':str(cfg)}):
                self.assertFalse(ds.storage_status()['restartRequired'])
    def test_invalid_preference_does_not_change_home(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);cfg=root/'storage.json';cfg.write_text('{bad')
            with patch.dict(os.environ,{'CHORDSTUDIO_HOME':str(root),'CHORDSTUDIO_STORAGE_CONFIG':str(cfg)}):
                self.assertEqual(ds.storage_status()['home'],ds.storage_status()['nextHome'])
    def test_arbitrary_storage_action_rejected(self):
        with self.assertRaises(ValueError): ds.storage_action('delete')
if __name__=='__main__':unittest.main()
