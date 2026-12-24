import tempfile,unittest,json
from pathlib import Path
import numpy as np
from scipy.io.wavfile import write
from sound_analyzer import SR,analyze_sample,events_from_mono,events_from_poly,summarize

def tone(midi,duration=1,cents=0):
 t=np.arange(int(SR*duration))/SR
 return (.3*np.sin(2*np.pi*440*2**((midi-69+cents/100)/12)*t)).astype('float32')

class SoundTests(unittest.TestCase):
 def test_single_note(self):
  x=tone(69,1);events=events_from_mono(x);self.assertEqual([e['midi'] for e in events],[69]);self.assertAlmostEqual(events[0]['hz'],440,delta=.5);self.assertEqual(summarize(events)['kind'],'single');self.assertIsNone(summarize(events)['key'])
 def test_detuned_bass(self):
  r=events_from_mono(tone(36,1,20));self.assertEqual(r[0]['midi'],36);self.assertAlmostEqual(r[0]['cents'],20,delta=2)
 def test_melody(self):
  notes=[60,64,67,72,67,64,60];r=events_from_mono(np.concatenate([tone(m,.5) for m in notes]));self.assertEqual([e['midi'] for e in r],notes)
 def test_poly(self):
  r=events_from_poly(sum(tone(m) for m in (60,64,67))*.5);self.assertEqual({e['midi'] for e in r},{60,64,67});self.assertIn('C major',[k['name'] for k in summarize(r)['candidates']]);self.assertTrue(all(e['cents'] is None for e in r))
 def test_silence_noise(self):
  for x in (np.zeros(SR,dtype='float32'),np.random.default_rng(0).normal(0,.1,SR).astype('float32')):self.assertEqual(summarize(events_from_mono(x))['kind'],'unpitched')
 def test_full_decode(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'a.wav';write(p,SR,(tone(60)*32767).astype('int16'));r=analyze_sample(p);self.assertEqual(r['events'][0]['midi'],60);self.assertEqual(r['duration'],1);json.dumps(r,allow_nan=False)
