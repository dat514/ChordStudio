import sys, unittest, tempfile, zipfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import external_engines as e
from setup_engines import unzip_safe
from analysis_engine import analyze, chord_notes
from test_engine import synth
from server import validate_options
class ExternalAdapterTests(unittest.TestCase):
 def test_normalize(self):
  for src,dst in [('C:maj','C'),('Bb:min7','Bbm7'),('C:maj/3','C/E'),('D:min/b3','Dm/F'),('G:hdim7','Gm7b5'),('A:minmaj7','AmMaj7'),('B:dim7','Bdim7'),('X','N')]:
   self.assertEqual(e.normalize_label(src),dst);chord_notes(dst)
 def test_overlap(self):
  cells=[{'start':0,'end':1},{'start':1,'end':2},{'start':2,'end':3}]
  e.apply_segments(cells,[(0,.2,'C'),(.2,1.9,'Am')]);self.assertEqual([c['chord'] for c in cells],['Am','Am','N'])
 def test_qm(self):
  with patch.object(e,'vamp_rows',return_value=[(i*.5+.1,[str(i%4+1)]) for i in range(20)]):
   bpm,offset,down,err=e.qm_grid('unused',4);self.assertAlmostEqual(bpm,120);self.assertAlmostEqual(offset,.1);self.assertEqual(down,0);self.assertLess(err,.001)
 def test_chordino_adapter(self):
  with patch.object(e,'vamp_rows',return_value=[(0,['C:maj']),(.5,['A:min']),(1,['F:maj']),(1.5,['G:7'])]):
   seg,bad=e.chordino_segments('unused',2);self.assertEqual(seg,[(0,.5,'C'),(.5,1,'Am'),(1,1.5,'F'),(1.5,2,'G7')]);self.assertFalse(bad)
 def test_analyzer_integration(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'f.wav';synth(p)
   with patch.object(e,'btc_segments',return_value=([(0,2,'C'),(2,16,'Am')],[])),patch.object(e,'qm_grid',return_value=(120.,0.,0,0.)):
    r=analyze(p,{'engine':'btc','rhythm_engine':'qm'});self.assertIn('BTC Transformer',r['engine']);self.assertIn('QM Vamp',r['engine']);self.assertEqual(r['cells'][0]['chord'],'C');self.assertEqual(r['cells'][4]['chord'],'Am');self.assertEqual(r['cells'][0]['confidence'],None)
  self.assertEqual(validate_options({'engine':'btc','rhythm_engine':'qm'}),{'engine':'btc','rhythm_engine':'qm'})
 def test_zip_traversal(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'bad.zip'
   with zipfile.ZipFile(p,'w') as z:z.writestr('../bad.txt','bad')
   with self.assertRaises(ValueError):unzip_safe(p,Path(d)/'out')
if __name__=='__main__':unittest.main()
