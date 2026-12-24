import unittest,tempfile,json
from pathlib import Path
from unittest.mock import patch
import ai_engines as ai
from server import validate_options
from analysis_engine import analyze,chord_notes
from test_engine import synth
import external_engines as ext

class AITests(unittest.TestCase):
 def test_validate_device_and_mode(self):
  self.assertEqual(validate_options({'engine':'mid','device':'gpu'}),{'engine':'mid','device':'gpu'});self.assertEqual(validate_options({'engine':'low','device':'invalid'}),{'engine':'low'})
 def test_no_fake_ready(self):
  with tempfile.TemporaryDirectory() as d:
   self.assertFalse(ai.ready(d,'mid'));self.assertFalse(ai.ready(d,'ultra'))
   with self.assertRaises(ValueError):ai.segments(d,'mid','x',10)
 def test_adapter_output(self):
  with tempfile.TemporaryDirectory() as d,patch.object(ai,'ready',return_value=True),patch.object(ai,'devices',return_value=['cpu']),patch.object(ai,'invoke',return_value={'rows':[[0,1,'C:maj'],[1,2,'A:min11'],[2,3,'bad'],[3,10,'G:13']], 'device':'cpu'}):
   r,bad,dev=ai.segments(d,'mid','x',4);self.assertEqual(r,[(0,1,'C'),(1,2,'Am11'),(3,4,'G13')]);self.assertEqual(bad,['bad']);self.assertEqual(dev,'cpu');self.assertEqual(chord_notes('G13')[1],7)
   with self.assertRaises(ValueError):ai.segments(d,'mid','x',4,device='gpu')
 def test_adapter_integration(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'test.wav';synth(p)
   with patch.object(ai,'segments',return_value=([(0,2,'C'),(2,16,'Am')],[],'cpu')) as fn:
    r=analyze(p,{'engine':'mid','device':'cpu','bpm':120,'offset':0});self.assertIn('LV-Chordia (CPU)',r['engine']);self.assertEqual(r['cells'][0]['chord'],'C');self.assertEqual(fn.call_args.args[-1],'cpu')
   with patch.object(ext,'capabilities',return_value={'chordino':False}):
    r=analyze(p,{'engine':'low','bpm':120,'offset':0});self.assertIn('built-in CPU', ' '.join(r['warnings']))
