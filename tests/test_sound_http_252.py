"""Regression for the actual HTTP handler, not a mocked analysis endpoint."""
import json, threading, unittest, tempfile, sys, urllib.request, urllib.error, uuid
from pathlib import Path
from unittest.mock import patch
import numpy as np
from scipy.io.wavfile import write
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'app'))
import server

class SoundHTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.engines = patch.object(server.external_engines, 'ENGINES', Path(cls.tmp.name) / 'engines')
        cls.engines.start()
        cls.http = server.ThreadingHTTPServer(('127.0.0.1', 0), server.Handler)
        cls.thread = threading.Thread(target=cls.http.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f'http://127.0.0.1:{cls.http.server_port}'
        t = np.arange(44100) / 22050
        cls.sample = Path(cls.tmp.name) / 'sample.wav'
        write(cls.sample, 22050, (.5 * np.sin(2*np.pi*220*t) + .15 * np.sin(2*np.pi*440*t)).astype(np.float32))

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown(); cls.http.server_close(); cls.thread.join(5)
        cls.engines.stop(); cls.tmp.cleanup()

    def analyze(self, mode, quality, payload=None, name='sample.wav'):
        job = uuid.uuid4().hex
        req = urllib.request.Request(self.base+'/api/sound/analyze', data=self.sample.read_bytes() if payload is None else payload,
              headers={'X-ChordStudio':'1','X-Filename':name,'X-Sound-Mode':mode,'X-Sound-Quality':quality,'X-Sound-Job':job})
        try:
            with urllib.request.urlopen(req, timeout=60) as r: status, result = r.status, json.load(r)
        except urllib.error.HTTPError as e:
            status, result = e.code, json.load(e)
        return status, result, job

    def progress(self, job):
        with urllib.request.urlopen(self.base+'/api/sound/progress/'+job, timeout=5) as r: return json.load(r)

    def test_real_http_all_dsp_modes(self):
        for mode in ('mono','poly','auto'):
            with self.subTest(mode=mode):
                status,r,job=self.analyze(mode,'dsp')
                self.assertEqual(status,200,r); self.assertEqual(r['mode'],mode)
                self.assertAlmostEqual(r['duration'],2,places=2); self.assertTrue(r['events'])
                self.assertTrue(any(e['midi']==57 for e in r['events']),r)
                self.assertFalse(r['aiUsed']); self.assertEqual(self.progress(job),{'progress':100,'phase':'complete'})

    def test_ai_preferred_missing_model_falls_back(self):
        status,r,job=self.analyze('auto','ai')
        self.assertEqual(status,200,r);self.assertTrue(r['events']);self.assertFalse(r['aiUsed']);self.assertTrue(r['warnings'])

    def test_failed_decode_releases_lock_and_next_request_works(self):
        status,r,job=self.analyze('mono','dsp',b'not a WAV')
        self.assertEqual(status,400); self.assertIn('Cannot decode sample',r['error']);self.assertEqual(self.progress(job)['phase'],'error')
        status,r,job=self.analyze('mono','dsp')
        self.assertEqual(status,200,r);self.assertTrue(r['events'])

if __name__=='__main__': unittest.main()
