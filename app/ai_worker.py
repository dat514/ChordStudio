"""Runs only inside the selected model's separate environment."""
import argparse,json,os,sys
from pathlib import Path

def main():
    p=argparse.ArgumentParser();p.add_argument('--engine',choices=('chordnet','lv-chordia'),required=True);p.add_argument('--audio',required=True);p.add_argument('--out',required=True);p.add_argument('--source',required=True);p.add_argument('--device',choices=('auto','cpu','gpu'),default='auto');a=p.parse_args()
    if a.device=='cpu':os.environ['CUDA_VISIBLE_DEVICES']='-1';os.environ['HIP_VISIBLE_DEVICES']='-1'
    import torch
    available=torch.cuda.is_available()
    if a.device=='gpu' and not available:raise RuntimeError('No CUDA/ROCm device available in this PyTorch environment')
    use_gpu=a.device!='cpu' and available
    if not use_gpu:
        torch.cuda.is_available=lambda:False
        torch.cuda.device_count=lambda:0
    else:torch.cuda.set_device(0)
    backend=('rocm' if getattr(torch.version,'hip',None) else 'cuda') if use_gpu else 'cpu'
    hardware=torch.cuda.get_device_name(0) if use_gpu else 'CPU'
    if a.engine=='lv-chordia':
        # The published v1.1.0 ensemble ships five checkpoints. Never infer with missing/random weights.
        import numpy as np
        os.environ['TORCH_FORCE_WEIGHTS_ONLY_LOAD']='1'
        torch.serialization.add_safe_globals([np.core.multiarray.scalar,np.dtype,type(np.dtype('float64')),type(np.dtype('float32')),type(np.dtype('int64'))])
        from lv_chordia.chord_recognition import chord_recognition, MODEL_NAMES
        from lv_chordia.mir.common import CACHE_DATA_PATH
        if len(MODEL_NAMES)!=5 or any(not (Path(CACHE_DATA_PATH)/(n+'.sdict')).is_file() for n in MODEL_NAMES):raise RuntimeError('Missing LV-Chordia ensemble checkpoint')
        rows=[[float(z['start_time']),float(z['end_time']),str(z['chord'])] for z in chord_recognition(audio_path=str(Path(a.audio).resolve()),chord_dict_name='submission')]
        Path(a.out).write_text(json.dumps({'rows':rows,'device':backend,'hardware':hardware},allow_nan=False),'utf-8');return
    import runpy
    import numpy as np
    os.environ['TORCH_FORCE_WEIGHTS_ONLY_LOAD']='1'
    torch.serialization.add_safe_globals([np.core.multiarray.scalar,np.dtype,type(np.dtype('float64')),type(np.dtype('float32')),type(np.dtype('int64'))])
    src=Path(a.source).resolve();os.chdir(src);sys.path.insert(0,str(src))
    out=Path(a.out).resolve().parent/'chordnet-output';out.mkdir(exist_ok=True)
    entry=src/'src/evaluation/test.py'
    sys.argv=[str(entry),'--model_type','ChordNet','--checkpoint',str(src/'checkpoints/2e1d_model_best.pth'),'--config',str(src/'config/ChordMini.yaml'),'--audio_dir',str(Path(a.audio).resolve()),'--save_dir',str(out),'--use_overlap','--use_gaussian','--kernel_size','9','--vote_aggregation','logit','--smooth_predictions']
    runpy.run_path(str(entry),run_name='__main__')
    rows=[]
    for line in (out/(Path(a.audio).stem+'.lab')).read_text('utf-8').splitlines():
        p=line.split(maxsplit=2)
        if len(p)==3:rows.append([float(p[0]),float(p[1]),p[2]])
    Path(a.out).write_text(json.dumps({'rows':rows,'device':backend,'hardware':hardware},allow_nan=False),'utf-8')
if __name__=='__main__':main()
