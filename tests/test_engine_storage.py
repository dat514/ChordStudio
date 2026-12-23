import os, tempfile, unittest, json
from pathlib import Path
from unittest.mock import patch
import engine_storage as es
import external_engines as ee
import desktop_services as ds

class EngineStorageTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name);self.home=self.base/'app';self.home.mkdir()
        self.env=patch.dict(os.environ,{'CHORDSTUDIO_HOME':str(self.home)});self.env.start();self.addCleanup(self.env.stop)
        os.environ.pop('CHORDSTUDIO_ENGINE_DIR',None)
    def legacy(self):
        old=self.base/'old install'/'ChordStudio'/'engines'
        src=old/'btc'/'BTC-ISMIR19-master'/'test';src.mkdir(parents=True)
        (src/'btc_model_large_voca.pt').write_bytes(b'x'*100001)
        (src.parent/'btc_model.py').write_text('# fake; discovery never executes')
        host=old/'sonic-annotator'/'nested';host.mkdir(parents=True);(host/'sonic-annotator.exe').touch()
        return old
    def test_new_path_and_no_music_move(self):
        (self.home/'data').mkdir();song=self.home/'data'/'song';song.write_text('preserve')
        path=self.base/'Models and plugins';self.assertEqual(es.choose('"'+str(path)+'"','new'),path)
        self.assertEqual(es.selected_root(),path);self.assertTrue(es.status(path)['configured'])
        self.assertTrue(es.deletion_allowed(path));self.assertEqual(song.read_text(),'preserve')
        self.assertEqual(set(p.name for p in path.iterdir()),set(es.NAMES)|{es.MARKER})
    def test_reuse_parent_and_deep_path(self):
        old=self.legacy();expected=str(old)
        for path in [self.base/'old install',old,old/'btc'/'BTC-ISMIR19-master'/'test']:
            self.assertIn(expected,[m['path'] for m in es.discover(str(path))])
        self.assertEqual(es.choose(expected,'reuse'),old);self.assertFalse(es.deletion_allowed(old))
        self.assertEqual((old/'btc'/'BTC-ISMIR19-master'/'test'/'btc_model_large_voca.pt').stat().st_size,100001)
    def test_auto_near_launcher(self):
        old=self.legacy()
        with patch.dict(os.environ,{'CHORDSTUDIO_LAUNCHER':str(self.base/'old install'/'ChordStudio.exe')}):
            self.assertIn(str(old),[m['path'] for m in es.discover()])
    def test_missing_saved_folder_fallback(self):
        path=self.base/'unplugged';es.save_config(path,'reuse')
        self.assertEqual(es.selected_root(),es.default_root());self.assertEqual(es.status(es.default_root())['missingSavedPath'],str(path))
        self.assertFalse(path.exists())
    def test_no_adopt_unrelated_or_root(self):
        folder=self.base/'music';folder.mkdir();(folder/'myfile.mp3').touch()
        for path,mode in [(folder,'reuse'),(self.home,'reuse'),(self.home/'data'/'nested','new'),(Path(self.base.anchor),'reuse')]:
            with self.assertRaises(ValueError):es.choose(str(path),mode)
        self.assertEqual(es.choose(str(folder),'new'),folder/'ChordStudio-engines')
        self.assertTrue((folder/'myfile.mp3').exists())
    def test_no_execution_on_scan_and_confirm(self):
        old=self.legacy()
        with patch.object(ee,'run',side_effect=AssertionError('must not execute')):
            self.assertTrue(ds.engine_location({'action':'scan','path':str(old)})['matches'])
        with self.assertRaises(ValueError):ds.engine_location({'action':'reuse','path':str(old)})
    def test_live_switch_and_child_environment(self):
        old=self.legacy();before=ee.ENGINES
        try:
            with patch.object(ds,'capabilities',return_value={'local':True,'btc':False}):
                r=ds.engine_location({'action':'reuse','path':str(old),'confirmed':True})
            self.assertEqual(ee.ENGINES,old);self.assertEqual(os.environ['CHORDSTUDIO_ENGINE_DIR'],str(old));self.assertEqual(es.read_config()['path'],str(old));self.assertFalse(r['storage']['deletionAllowed'])
            with self.assertRaises(ValueError):ds.delete('btc')
        finally:ee.ENGINES=before
    def test_unconfigured_install_requires_folder(self):
        before=ee.ENGINES;ee.ENGINES=es.default_root()
        try:
            with self.assertRaisesRegex(ValueError,'Choose an engine'):ds.launch('install','all')
        finally:ee.ENGINES=before
