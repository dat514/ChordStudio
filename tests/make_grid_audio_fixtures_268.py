"""Build private display-test fixtures from user-supplied audio; not AI benchmarks.
No audio or generated results are bundled. Use existing offline beat and
harmonic feature functions (not production BTC/ChordNet/LV-Chordia adapters).
"""
from pathlib import Path
import argparse, json, sys, time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from analysis_engine import decode, rhythm, pitch_features, harmonies, SR
from beat_structure import beat_cells, mark_bars, estimate_sections
import numpy as np

def main():
    p=argparse.ArgumentParser();p.add_argument('audio_dir',type=Path);p.add_argument('out_dir',type=Path);a=p.parse_args();a.out_dir.mkdir(parents=True,exist_ok=True)
    for k,f in enumerate(sorted(a.audio_dir.iterdir())):
        if f.suffix.lower() not in ('.mp3','.wav','.flac','.m4a','.mp4'):continue
        t=time.monotonic();x=decode(f);duration=len(x)/SR
        bpm,beats,down,conf,cands=rhythm(x,meter=4)
        C,B,E,T,tune=pitch_features(x)
        starts,ends,indices=beat_cells(beats,duration,1)
        cells,key=harmonies(C,B,E,T,starts,ends,detail='triads');mark_bars(cells,indices,4,1,down)
        sections=estimate_sections(cells,C,E,T,4,1)
        wave=[round(float(np.max(np.abs(v))),3) if len(v) else 0 for v in np.array_split(x,1000)]
        result={'duration':round(duration,4),'bpm':round(bpm,3),'offset':round(float(beats[0]),4),'meter':4,'subdivision':1,'downbeat':down,'beatConfidence':round(conf,3),'tempoCandidates':cands,'key':key,'engine':'Local DSP (layout test only)','waveform':wave,'sections':sections,'cells':cells,'detectedDownbeats':[]}
        (a.out_dir/f'audio-{k+1:02}.json').write_text(json.dumps(result,ensure_ascii=False),encoding='utf8')
        print(f'{f.name}: {duration:.1f}s, {bpm:.2f} BPM, {len(cells)} cells, {len(sections)} sections, {time.monotonic()-t:.1f}s',flush=True)
if __name__=='__main__':main()
