import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
import numpy as np
import analysis_engine as a
import external_engines as e
class TestKey(unittest.TestCase):
    def test_sharp_vocab(self):
        for src,out in [('C#:min','C#m'),('D♯:maj','D#'),('Gb:maj7','F#maj7'),('Ab:min','G#m'),('Bb:maj','A#'),('C#:maj/3','C#/F')]:
            self.assertEqual(e.normalize_label(src),out)
    def test_key_transposition_and_quiet_frames(self):
        # F# major tonal profile + long, low-energy C contamination.
        major=np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88])
        for r in range(12):
            profile=np.roll(major,r);C=np.vstack([np.tile(profile,(60,1)),np.tile(np.roll(major,(r+6)%12),(180,1))]);E=np.r_[np.ones(60),np.full(180,.0001)]
            key=a.estimate_track_key(C,E,[])
            self.assertEqual(key['name'],a.NAMES[r]+' major')
    def test_key_silence_unknown(self):
        self.assertEqual(a.estimate_track_key(np.zeros((20,12)),np.zeros(20),[])['name'],'Unknown')
    def test_chords_with_sharps_not_changed_by_grid(self):
        cells=[{'start':i*.5,'end':(i+1)*.5} for i in range(8)]
        e.apply_segments(cells,[(0,1,'F#'),(1,2,'C#'),(2,3,'D#m'),(3,4,'B')])
        self.assertEqual([x['chord'] for x in cells],['F#','F#','C#','C#','D#m','D#m','B','B'])
if __name__=='__main__':unittest.main(verbosity=2)
