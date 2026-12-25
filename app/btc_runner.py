"""Adapter for the original BTC-ISMIR19 repository, in its isolated CPU venv."""
import argparse,json,os,sys,tempfile,hashlib
from pathlib import Path

def main():
    p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--audio');p.add_argument('--out');p.add_argument('--check',action='store_true');p.add_argument('--prepare',action='store_true');args=p.parse_args()
    source=Path(args.source).resolve(); audio=Path(args.audio).resolve() if args.audio else None;out=Path(args.out).resolve() if args.out else None
    os.environ['CUDA_VISIBLE_DEVICES']='-1';os.environ.setdefault('OMP_NUM_THREADS','2');os.environ.setdefault('OPENBLAS_NUM_THREADS','2')
    import numpy as np, yaml, torch, librosa
    from btc_checkpoint import prepare, load_checkpoint
    if args.prepare:
        prepare(source);return
    # Original 2019 sources predate NumPy/PyYAML/librosa API changes.
    for name,val in [('float',float),('int',int),('complex',complex),('bool',bool),('object',object)]:
        if name not in np.__dict__:setattr(np,name,val)
    old_yaml=yaml.load
    def compat_yaml(stream,Loader=None):return old_yaml(stream,Loader=Loader or yaml.SafeLoader)
    yaml.load=compat_yaml
    sys.path.insert(0,str(source));os.chdir(source)
    from btc_model import BTC_model,HParams
    from utils.mir_eval_modules import idx2voca_chord
    torch.set_num_threads(2)
    config=HParams.load('run_config.yaml');config.feature['large_voca']=True;config.model['num_chords']=170
    ckpt=load_checkpoint(source)
    mean,std=np.asarray(ckpt['mean']),np.asarray(ckpt['std']);model=BTC_model(config=config.model).to('cpu');model.load_state_dict(ckpt['model'],strict=True);model.eval();labels=idx2voca_chord()
    def infer(wav):
        # The upstream chunk loop references an uninitialized variable for
        # clips <=10 s. Continuous CQT uses the same feature settings and
        # exact hop timestamps, avoiding chunk-boundary drift.
        sr=int(config.mp3['song_hz']); hop=int(config.feature['hop_length'])
        y,_=librosa.load(str(wav),sr=sr,mono=True)
        length=len(y)/sr;unit=hop/sr
        if length<=0:raise RuntimeError('Empty BTC audio.')
        y=np.pad(y,(0,max(0,sr-len(y))))
        feature=librosa.cqt(y=y,sr=sr,n_bins=int(config.feature['n_bins']),bins_per_octave=int(config.feature['bins_per_octave']),hop_length=hop)
        feature=np.log(np.abs(feature[:,:max(1,int(np.ceil(length/unit)))])+1e-6)
        a=(np.asarray(feature).T-mean)/std;n=len(a);step=int(config.model['timestep']);a=np.pad(a,((0,(-n)%step),(0,0)))
        pred=[]
        with torch.inference_mode():
            for i in range(0,len(a),step):
                t=torch.as_tensor(a[i:i+step],dtype=torch.float32).unsqueeze(0)
                z,_=model.self_attn_layers(t);prediction,_=model.output_layer(z);pred.extend(prediction.reshape(-1).cpu().tolist())
        pred=pred[:n]
        if not pred:raise RuntimeError('No BTC frames.')
        rows=[];start=0
        for i in range(1,len(pred)+1):
            if i==len(pred) or pred[i]!=pred[start]:
                s=start*float(unit);e=min(float(length),i*float(unit));
                if i==len(pred):e=float(length)
                if e>s:rows.append([s,e,str(labels[int(pred[start])])])
                start=i
        return rows
    # FFmpeg decodes inputs to a simple mono PCM WAV, avoiding upstream MP3/platform issues.
    import imageio_ffmpeg,subprocess,wave
    with tempfile.TemporaryDirectory(prefix='btc-pcm-') as d:
        wav=Path(d)/'input.wav'
        if args.check:
            sr=22050;t=np.arange(sr*4)/sr;v=sum(np.sin(2*np.pi*f*t) for f in (130.81,261.63,329.63,392.0))*.15
            with wave.open(str(wav),'wb') as w:w.setparams((1,2,sr,0,'NONE','not compressed'));w.writeframes((v*32767).astype('<i2').tobytes())
        else:
            subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-nostdin','-v','error','-y','-i',str(audio),'-vn','-ac','1','-ar','22050','-c:a','pcm_s16le',str(wav)],check=True,timeout=300,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        rows=infer(wav)
    if not rows:raise RuntimeError('BTC inference returned no intervals.')
    if args.check:print('BTC CPU inference OK:',len(rows),'segments');return
    out.write_text(json.dumps(rows,ensure_ascii=False),encoding='utf-8')
if __name__=='__main__':main()
