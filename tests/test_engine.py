import sys, tempfile, unittest, os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from scipy.io.wavfile import write
from analysis_engine import analyze, chord_notes, SR
from server import midi_file

def synth(path, bpm=120):
    labels=['C','Am','F','G','C','Am','F','G']; beat=60/bpm; dur=4*beat; n=int(SR*dur); t=np.arange(n)/SR; chunks=[]
    for lab in labels:
        pcs,r=chord_notes(lab); y=np.zeros(n); env=np.minimum(1,t/.015)*np.minimum(1,(dur-t)/.025)
        for pc in pcs:
            f=440*2**((60+pc-69)/12);y+=.09*(np.sin(2*np.pi*f*t)+.20*np.sin(4*np.pi*f*t)+.10*np.sin(6*np.pi*f*t))*env
        f=440*2**((36+r-69)/12);y+=.13*np.sin(2*np.pi*f*t)*env
        for k in range(4):
            i=int(k*beat*SR); z=np.arange(min(int(.10*SR),n-i))/SR; y[i:i+len(z)]+=.21*np.sin(2*np.pi*(85*z-160*z*z))*np.exp(-z*55)
        chunks.append(y)
    write(path,SR,(np.concatenate(chunks)*32767).astype('int16'));return labels,dur

class EngineTests(unittest.TestCase):
    def test_chord_parser(self):
        self.assertEqual(chord_notes('C#m7/G#'),([1,4,8,11],8));self.assertEqual(chord_notes('N'),([],None));self.assertEqual(chord_notes('G#7sus4'),([8,1,3,6],8));self.assertEqual(chord_notes('Ab7sus4'),chord_notes('G#7sus4'))
    def test_midi(self):
        cells=[{'start':0.,'end':.5,'chord':'C'},{'start':.5,'end':1.,'chord':'C'},{'start':1.,'end':2.,'chord':'Am'}]
        b=midi_file(cells,120);self.assertEqual(b[:4],b'MThd');self.assertEqual(b.count(b'MTrk'),3)
        try:import mido,io
        except ImportError:return
        m=mido.MidiFile(file=io.BytesIO(b));self.assertEqual(len(m.tracks),3);self.assertAlmostEqual(m.length,2)
    def test_synthetic(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'fixture.wav';labels,dur=synth(p);r=analyze(p,{'bpm':120,'offset':0,'detail':'triads'});hit=total=0
            for c in r['cells']:
                mid=(c['start']+c['end'])/2;truth=labels[min(len(labels)-1,int(mid/dur))];total+=1;hit+=c['chord'].split('/')[0]==truth
            print('Synthetic chord accuracy',hit,total,'key',r['key']);self.assertGreaterEqual(hit/total,.85)
            auto=analyze(p,{'detail':'triads'});print('Auto tempo',auto['bpm'],'phase',auto['offset']);self.assertLess(abs(auto['bpm']-120),2)
if __name__=='__main__':unittest.main()
