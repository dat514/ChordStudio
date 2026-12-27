import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'app'))
import server


class SavedKey(unittest.TestCase):
    def test_old_song_without_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            meta={'ready':True,'analysisEngine':'BTC'}
            (folder/'meta.json').write_text(json.dumps(meta))
            (folder/'analysis.json').write_text(json.dumps({'key':{'name':'F# minor'},'engine':'other'}))
            result=server.meta(folder)
            self.assertEqual(result['key'],'F# minor')
            self.assertEqual(result['analysisEngine'],'BTC')
            self.assertEqual(json.loads((folder/'meta.json').read_text()),meta)

    def test_missing_key_is_not_guessed(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            (folder/'meta.json').write_text('{"ready":true}')
            (folder/'analysis.json').write_text('{"engine":"BTC"}')
            self.assertFalse(server.meta(folder).get('key'))
