"""Process-isolated AI pitch inference. Load only verified, user-installed models."""
import argparse, json, math, os
from pathlib import Path
import numpy as np
from scipy.io.wavfile import read
from scipy.signal import resample_poly


def crepe_track(audio, progress=lambda _:None):
    import torch
    import torchcrepe
    sr,x=read(audio)
    x=np.asarray(x,dtype=np.float32)
    if x.ndim!=1:raise ValueError('Expected normalized mono WAV')
    g=math.gcd(16000,sr); x=resample_poly(x,16000//g,sr//g).astype(np.float32)
    hop=160; n=len(x)//hop+1
    # Bounded inference windows with overlap; keep only the central frames.
    # This avoids storing all CREPE activations for long recordings.
    midi=np.full(n,np.nan,dtype=np.float32); confidence=np.zeros(n,dtype=np.float32)
    torch.set_num_threads(max(1,min(4,os.cpu_count() or 2)))
    gate=max(1e-5,float(np.max(np.abs(x)))*.004)
    for start in range(0,n,2000):
        end=min(start+2000,n); a=max(0,start-32); b=min(n,end+32)
        chunk=x[a*hop:min(len(x),b*hop)]
        if len(chunk)<512:chunk=np.pad(chunk,(0,512-len(chunk)))
        with torch.inference_mode():
            hz,q=torchcrepe.predict(torch.from_numpy(chunk.copy())[None,:],16000,hop,32.7,2000.,'full',batch_size=256,device='cpu',return_periodicity=True,pad=True)
        h=hz.reshape(-1).cpu().numpy(); c=q.reshape(-1).cpu().numpy(); count=min(end-start,len(h)-(start-a),len(c)-(start-a))
        for i in range(max(0,count)):
            j=start+i;k=start-a+i;t=j*hop
            rms=float(np.sqrt(np.mean(x[max(0,t-512):min(len(x),t+512)]**2)))
            if rms>=gate and np.isfinite(h[k]) and np.isfinite(c[k]) and c[k]>=.35 and 32.7<=h[k]<=2000:
                midi[j]=69+12*np.log2(h[k]/440);confidence[j]=np.clip(c[k],0,1)
        progress(end/n)
    return {'pitch':[float(p) if np.isfinite(p) else None for p in midi],'quality':confidence.tolist(),'dt':hop/16000}


def basic_pitch_events(audio):
    from basic_pitch import FilenameSuffix, build_icassp_2022_model_path
    from basic_pitch.inference import Model, predict
    model=Model(build_icassp_2022_model_path(FilenameSuffix.onnx))
    _,_,notes=predict(audio,model,onset_threshold=.5,frame_threshold=.3,minimum_note_length=70.,multiple_pitch_bends=True)
    events=[]
    for start,end,midi,amp,bends in notes:
        if end<=start:continue
        # Official Basic Pitch bend units are 1/3 semitone, not MIDI wheel units.
        contour=[] if bends is None else [[round(i*(end-start)/max(1,len(bends)-1),4),round(float(v)*100/3,2)] for i,v in enumerate(bends)]
        median=float(np.median([v for _,v in contour])) if contour else 0.
        events.append({'start':float(start),'end':float(end),'midi':int(midi),'hz':float(440*2**((midi+median/100-69)/12)),'cents':median if contour else None,'strength':float(np.clip(amp,0,1)),'contour':contour[::max(1,len(contour)//200)]})
    return {'events':events}


def main():
    p=argparse.ArgumentParser();p.add_argument('--model',choices=('crepe','basic-pitch'),required=True);p.add_argument('--audio',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--progress',type=Path,required=True);a=p.parse_args()
    def progress(v):
        tmp=a.progress.with_suffix('.tmp');tmp.write_text(str(float(v)),encoding='ascii');tmp.replace(a.progress)
    progress(0.)
    result=crepe_track(a.audio,progress) if a.model=='crepe' else basic_pitch_events(a.audio)
    result['model']=a.model;result['device']='cpu';a.out.write_text(json.dumps(result,allow_nan=False),encoding='utf-8');progress(1.)

if __name__=='__main__':main()
