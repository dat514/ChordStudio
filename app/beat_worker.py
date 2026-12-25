"""Isolated Beat This inference; optional official CASM decoder. No network in analysis."""
import argparse, json, os
from pathlib import Path


def predict(audio, checkpoint, decoder, device):
    import numpy as np
    import torch
    from scipy.io.wavfile import read
    from beat_this.inference import Audio2Frames
    from beat_this.model.postprocessor import Postprocessor
    p=Path(checkpoint)
    if not p.is_file():raise ValueError('Local final0 checkpoint missing')
    if device=='gpu' and not torch.cuda.is_available():raise RuntimeError('No CUDA/ROCm device in this Python environment')
    target='cuda' if device=='gpu' else 'cpu'
    # The input is the app-decoded PCM WAV. No torchcodec/FFmpeg dependency for reading it.
    sr,x=read(audio)
    if x.dtype==np.int16:x=x.astype(np.float32)/32768
    elif x.dtype==np.int32:x=x.astype(np.float32)/2147483648
    elif x.dtype==np.uint8:x=(x.astype(np.float32)-128)/128
    else:x=x.astype(np.float32)
    if not len(x) or not np.isfinite(x).all():raise ValueError('Invalid audio')
    # Load only a local checkpoint; upstream loads it with weights_only=True.
    os.environ['TORCH_FORCE_WEIGHTS_ONLY_LOAD']='1'
    frames=Audio2Frames(checkpoint_path=str(p.resolve()),device=target,float16=False)
    b,d=frames(x,sr)
    if decoder=='casm':
        from casm_beat_tracking import CASMDecoder
        # Beat This outputs logits at 50 frames/s. CASM supports logits explicitly.
        beats,downs=CASMDecoder(fps=50).decode(b.detach().cpu().numpy(),d.detach().cpu().numpy(),input_type='logits')
    else:
        beats,downs=Postprocessor(type='minimal')(b,d)
    def values(x):
        if hasattr(x,'detach'):x=x.detach().cpu().numpy()
        return np.asarray(x,dtype=float).tolist()
    return {'beats':values(beats),'downbeats':values(downs),'decoder':decoder,'device':('rocm' if torch.version.hip else 'cuda') if target=='cuda' else 'cpu'}


def main():
    p=argparse.ArgumentParser();p.add_argument('--audio',required=True);p.add_argument('--checkpoint',required=True);p.add_argument('--out',required=True);p.add_argument('--decoder',choices=['beat','casm'],required=True);p.add_argument('--device',choices=['cpu','gpu'],required=True);a=p.parse_args()
    result=predict(a.audio,a.checkpoint,a.decoder,a.device)
    Path(a.out).write_text(json.dumps(result,allow_nan=False),encoding='utf-8')
if __name__=='__main__':main()
