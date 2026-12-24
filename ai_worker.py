"""Runs only inside the selected model's separate environment."""
import argparse,json,os,sys
from pathlib import Path

def main():
    p=argparse.ArgumentParser();p.add_argument('--engine',choices=('mid','ultra'),required=True);p.add_argument('--audio',required=True);p.add_argument('--out',required=True);p.add_argument('--source',required=True);p.add_argument('--device',choices=('auto','cpu','gpu'),default='auto');a=p.parse_args()
    if a.device=='cpu':os.environ['CUDA_VISIBLE_DEVICES']='-1';os.environ['HIP_VISIBLE_DEVICES']='-1'
    import torch
    available=torch.cuda.is_available()
    if a.device=='gpu' and not available:raise RuntimeError('No CUDA/ROCm device available in this PyTorch environment')
    use_gpu=a.device!='cpu' and available
    if not use_gpu:torch.cuda.is_available=lambda:False
    else:torch.cuda.set_device(0)
    backend=('rocm' if getattr(torch.version,'hip',None) else 'cuda') if use_gpu else 'cpu'
    hardware=torch.cuda.get_device_name(0) if use_gpu else 'CPU'
    if a.engine=='mid':
        from lv_chordia.chord_recognition import chord_recognition
        r=chord_recognition(audio_path=a.audio,chord_dict_name='submission')
        rows=[[float(z['start_time']),float(z['end_time']),str(z['chord'])] for z in r]
    else:
        # Research checkout is user supplied; follow its documented CLI/API.
        # The upstream GPU hardcode must be fixed by the owner of that checkout.
        # Never pretend a different engine or an untested device is ChordFormer.
        src=Path(a.source);os.chdir(src);sys.path.insert(0,str(src))
        from chord_recognition import chord_recognition
        lab=Path(a.out).with_suffix('.lab');chord_recognition(a.audio,str(lab),'submission')
        rows=[]
        for line in lab.read_text('utf-8').splitlines():
            parts=line.split(maxsplit=2)
            if len(parts)==3:rows.append([float(parts[0]),float(parts[1]),parts[2]])
    Path(a.out).write_text(json.dumps({'rows':rows,'device':backend,'hardware':hardware},allow_nan=False),'utf-8')
if __name__=='__main__':main()
