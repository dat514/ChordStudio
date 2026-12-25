"""Local harmonic analysis. No model weights or cloud service required."""
import os
for _v in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ.setdefault(_v,'2')
import numpy as np
from scipy import signal, ndimage, fft
import subprocess, shutil, csv, io, re
from pathlib import Path
import external_engines as exteng
SR=22050
NAMES='C C# D D# E F F# G G# A A# B'.split()
QUAL={'':[0,4,7],'m':[0,3,7],'7':[0,4,7,10],'maj7':[0,4,7,11],'m7':[0,3,7,10],'sus2':[0,2,7],'sus4':[0,5,7],'dim':[0,3,6],'aug':[0,4,8],'m7b5':[0,3,6,10],'6':[0,4,7,9],'m6':[0,3,7,9],'mMaj7':[0,3,7,11],'dim7':[0,3,6,9],'5':[0,7],'add9':[0,4,7,14],'maj9':[0,4,7,11,14],'m9':[0,3,7,10,14],'9':[0,4,7,10,14],'7sus4':[0,5,7,10],'11':[0,4,7,10,14,17],'13':[0,4,7,10,14,17,21],'m11':[0,3,7,10,14,17],'m13':[0,3,7,10,14,17,21],'maj11':[0,4,7,11,14,17],'maj13':[0,4,7,11,14,17,21]}
STATES=[(r,q) for r in range(12) for q in ('','m','7','maj7','m7','sus2','sus4','dim','aug','m7b5','6','m6')]+[(-1,'')]
LABELS=[NAMES[r]+q if r>=0 else 'N' for r,q in STATES]

def ffmpeg():
    p=os.environ.get('FFMPEG') or shutil.which('ffmpeg')
    if p: return p
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()

def decode(path):
    cmd=[ffmpeg(),'-nostdin','-v','error','-i',str(path),'-vn','-ac','1','-ar',str(SR),'-t','1801','-f','f32le','pipe:1']
    p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=240,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if p.returncode: raise ValueError('FFmpeg: '+p.stderr.decode(errors='replace')[-350:])
    x=np.frombuffer(p.stdout,dtype='<f4').copy()
    if len(x)<SR: raise ValueError('Audio must be at least 1 second long.')
    if len(x)>1800*SR: raise ValueError('Maximum duration is 30 minutes.')
    return x

def frames(x,n,hop):
    return np.lib.stride_tricks.sliding_window_view(np.pad(x,(n//2,n//2)),n)[::hop]

def rhythm(x,bpm=None,offset=None,meter=4):
    hop=256; dt=hop/SR; n=1024; f=frames(x,n,hop); prev=None; flux=[]; low=[]
    for a in range(0,len(f),512):
        s=np.abs(fft.rfft(f[a:a+512]*np.hanning(n).astype('f'),axis=1)); bands=[]
        for lo,hi in [(35,150),(150,500),(500,2000),(2000,6500),(6500,10000)]:
            z=s[:,max(1,int(lo*n/SR)):max(2,int(hi*n/SR))]
            bands.append(np.log1p(z*8).mean(axis=1))
        b=np.array(bands).T; d=np.diff(b,axis=0,prepend=b[:1] if prev is None else prev[None,:]);prev=b[-1]
        flux.extend(np.maximum(d,0) @ np.array([1.8,1.15,1,0.9,0.65])); low.extend(b[:,0])
    o=np.array(flux); o=np.maximum(0,o-ndimage.median_filter(o,size=17)); o=ndimage.gaussian_filter1d(o,0.8)
    ac=signal.fftconvolve(o-o.mean(),(o-o.mean())[::-1],mode='full')[len(o)-1:]; ac/=max(ac[0],1e-9)
    lo,hi=int(60/205/dt),int(60/55/dt); hi=min(hi,len(ac)-2)
    candidates=[]
    if hi>lo:
        peaks=signal.find_peaks(ac[lo:hi+1])[0]+lo
        if not len(peaks):peaks=np.array([lo+np.argmax(ac[lo:hi+1])])
        for k in peaks:
            t=float(k); den=ac[k-1]-2*ac[k]+ac[k+1]
            if abs(den)>1e-9:t+=float(np.clip(.5*(ac[k-1]-ac[k+1])/den,-.5,.5))
            b=60/(t*dt); score=float(ac[k]+.35*ac[min(2*k,len(ac)-1)]+.12*ac[min(3*k,len(ac)-1)])
            score*=float(.92+.08*np.exp(-((b-116)/50)**2))
            candidates.append((score,b))
    candidates.sort(reverse=True)
    b=float(bpm or (candidates[0][1] if candidates else 120)); b=float(np.clip(b,35,250))
    duration=len(x)/SR; peak_idx=signal.find_peaks(o,distance=max(1,int(.075/dt)),prominence=max(np.percentile(o,75)*.35,1e-7))[0]
    pt=peak_idx*dt; weights=o[peak_idx]
    # Optimize long-range phase coherence at a finely sampled tempo near autocorrelation peak.
    if bpm is None and len(pt)>8:
        ids=np.argsort(weights)[-min(2400,len(pt)):]; ts=pt[ids]; w=np.sqrt(weights[ids]+1e-9)
        spread=min(2.0,max(.35,b*.013)); grid=np.linspace(b-spread,b+spread,181)
        coh=np.abs(np.exp(2j*np.pi*ts[None,:]*grid[:,None]/60)@w)/(w.sum()+1e-9)
        # Avoid fitting a distant periodic subdivision merely because it has stronger phase.
        b=float(grid[np.argmax(coh-.035*((grid-b)/spread)**2)])
    period=60/b
    phase=0.0; strength=0.0
    if len(pt):
        z=np.sum(np.sqrt(weights+1e-9)*np.exp(2j*np.pi*pt/period)); strength=float(abs(z)/(np.sqrt(weights+1e-9).sum()+1e-9)); phase=float(np.angle(z)%(2*np.pi)*period/(2*np.pi))
        # Onset flux peaks trail the transient by a small amount.
        phase=(phase-.012)%period
        if phase>period-.035:phase=0.
    if offset is not None:phase=float(offset)
    first=phase
    while first-period>=0:first-=period
    while first<0:first+=period
    beats=np.arange(first,duration,period)
    if not len(beats):beats=np.array([0.])
    # Approximate bar phase from low-frequency onsets; user can set bar alignment later.
    accent=np.interp(beats/dt,np.arange(len(o)),np.asarray(low)) if len(o) else np.zeros(len(beats))
    pulse=np.interp(beats/dt,np.arange(len(o)),o)
    bar_scores=[np.mean((accent+0.5*pulse)[i::meter]) if len(accent[i::meter]) else -1 for i in range(meter)]
    down=int(np.argmax(bar_scores))
    return b,beats,down,strength,[round(v,2) for _,v in candidates[:5]]

def pitch_features(x,progress=lambda *_:None,return_pitches=False):
    n=8192;hop=1024; f=frames(x,n,hop); maxbin=int(6000*n/SR); win=np.hanning(n).astype('f')
    pitches=np.arange(28,97); freqs=440*2**((pitches-69)/12)
    # Estimate tuning using prominent peaks over a sample of the song.
    step=max(1,len(f)//120); ss=np.abs(fft.rfft(f[::step]*win,axis=1))[:,:maxbin].mean(axis=0)
    pk=signal.find_peaks(ss)[0];pk=pk[(pk>int(90*n/SR))&(pk<int(2000*n/SR))];pk=pk[np.argsort(ss[pk])[-60:]]
    if len(pk):
        logs=np.log(np.maximum(ss,1e-10)); d=logs[pk-1]-2*logs[pk]+logs[pk+1]; loc=pk+np.clip(.5*(logs[pk-1]-logs[pk+1])/np.minimum(d,-1e-8),-.5,.5)
        cents=69+12*np.log2(loc*SR/n/440); z=np.sum(ss[pk]*np.exp(2j*np.pi*cents)); tuning=float(np.angle(z)/(2*np.pi)) if abs(z)>0.25*ss[pk].sum() else 0.
    else:tuning=0.
    freqs*=2**(tuning/12)
    # Harmonic dictionary (two spectral envelopes per pitch), sparse nonnegative regression.
    bins=np.arange(maxbin); columns=[]
    for freq in freqs:
        for decay in (1.05,2.8):
            v=np.zeros(maxbin,dtype='f')
            for h in range(1,11):
                at=h*freq*n/SR
                if at>=maxbin-3: break
                width=max(.82,at*.0015); left=max(1,int(at-4*width));right=min(maxbin,int(at+4*width)+1)
                v[left:right]+=np.exp(-.5*((bins[left:right]-at)/width)**2)/h**decay
            columns.append(v)
    D=np.array(columns,dtype='f').T; D/=np.maximum(np.linalg.norm(D,axis=0),1e-8)
    G=D.T@D; L=float(np.linalg.norm(G,ord=np.inf)); result=[]; energy=[]
    for a in range(0,len(f),160):
        S=np.abs(fft.rfft(f[a:a+160]*win,axis=1))[:,:maxbin].astype('f'); S[:,0:8]=0
        # Suppress broadband noise while preserving note peaks.
        floor=ndimage.median_filter(S,size=(1,13)); S=np.maximum(S-.78*floor,0)
        energy.extend(np.sqrt(np.mean(S*S,axis=1))); S/=np.maximum(np.linalg.norm(S,axis=1,keepdims=True),1e-9)
        B=S@D; lam=.018; H=np.maximum(B-lam,0);Z=H.copy();t=1.
        for _ in range(26):
            H2=np.maximum(Z-(Z@G-B+lam)/L,0);t2=(1+np.sqrt(1+4*t*t))/2;Z=H2+((t-1)/t2)*(H2-H);H,t=H2,t2
        result.append(H.reshape(len(S),len(pitches),2).sum(axis=2))
        if a%800==0:progress(30+int(42*a/max(1,len(f))),'Tách phổ hòa âm / nốt bass')
    P=np.concatenate(result); P=ndimage.median_filter(P,size=(3,1)); pc=pitches%12
    C=np.zeros((len(P),12));B=np.zeros_like(C)
    for i,p in enumerate(pitches):
        C[:,pc[i]]+=P[:,i]*(.55 if p<45 else 1.0 if p<83 else .65)
        if p<=57:B[:,pc[i]]+=P[:,i]*(1.25 if p<=48 else .4)
    result=(C,B,np.array(energy),np.arange(len(P))*hop/SR,tuning)
    return (*result,P,pitches) if return_pitches else result

def normalize(v):return v/np.maximum(v.sum(axis=-1,keepdims=True),1e-9)

def chord_notes(label):
    if label=='N':return [],None
    m=re.fullmatch(r'([A-G])([#b]?)([^/]*)(?:/([A-G][#b]?))?',label)
    if not m:raise ValueError('Invalid chord: '+label)
    def pc(s):return ({'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}[s[0]]+s.count('#')-s.count('b'))%12
    r=pc(m[1]+m[2]); q=m[3].replace(':','');q={'maj':'','min':'m','min7':'m7','M7':'maj7','hdim7':'m7b5'}.get(q,q)
    if q not in QUAL:raise ValueError('Unsupported chord: '+label)
    return [(r+i)%12 for i in QUAL[q]],pc(m[4]) if m[4] else r

def key_estimate(c):
    maj=np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88]);mi=np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17]); v=c-c.mean()
    out=[]
    for r in range(12):
        for name,p in [('major',maj),('minor',mi)]:
            k=np.roll(p,r);k-=k.mean();out.append((float(v@k/(np.linalg.norm(v)*np.linalg.norm(k)+1e-9)),r,name))
    out.sort(reverse=True);return out

def estimate_track_key(C,E,segments):
    """Activity-weighted chroma with a small, independent chord-duration cue.

    Never change a model's chord roots to fit the estimated key. Quiet frames
    should not each count as much as a frame containing a full arrangement.
    """
    chroma=np.maximum(np.nan_to_num(np.asarray(C,dtype=float)),0)
    energy=np.maximum(np.nan_to_num(np.asarray(E,dtype=float)),0)
    unknown={'name':'Unknown','relative':'Unknown','score':0.,'method':'audio-chord','margin':0.}
    if len(energy)==0 or not np.any(chroma) or energy.max()<=1e-10:return unknown
    peak=max(float(np.percentile(energy,90)),float(energy.max())*.05,1e-10)
    weight=np.sqrt(np.clip(energy/peak,0,1));weight[energy<peak*.035]=0
    weight[chroma.sum(axis=1)<=1e-9]=0
    if not np.any(weight):return unknown
    audio=np.average(normalize(chroma),axis=0,weights=weight)
    harmony=np.zeros(12);total=0.
    for start,end,label in segments:
        if label=='N' or not np.isfinite(start) or not np.isfinite(end) or end<=start:continue
        try:notes,bass=chord_notes(label)
        except ValueError:continue
        if not notes:continue
        w=end-start;total+=w
        harmony[notes[0]]+=.45*w
        for n in notes:harmony[n]+=.55*w/len(notes)
    if total>0:
        # Audio remains dominant. Do not infer a key from a model's guesses alone.
        profile=.78*normalize(audio)+.22*normalize(harmony)
    else:profile=normalize(audio)
    if np.std(profile)<1e-5:return unknown
    keys=key_estimate(profile)
    best,second=keys[:2]
    return {'name':NAMES[best[1]]+' '+best[2], 'relative':NAMES[second[1]]+' '+second[2],
            'score':round(best[0],3),'margin':round(best[0]-second[0],3),'method':'audio-chord'}

def harmonies(C,B,E,T,starts,ends,detail='extended'):
    # Beat-synchronous robust pooling; ignore transitions at the edges of a cell.
    cs=[];bs=[];es=[]
    for s,e in zip(starts,ends):
        mask=(T>=s+min(.07,(e-s)*.12))&(T<e-min(.05,(e-s)*.1))
        if not mask.any():mask=np.abs(T-(s+e)/2)==np.min(np.abs(T-(s+e)/2))
        cs.append(np.mean(C[mask],axis=0));bs.append(np.mean(B[mask],axis=0));es.append(np.mean(E[mask]))
    c=normalize(np.array(cs));b=normalize(np.array(bs));keys=key_estimate(c.mean(axis=0)); kr,km=keys[0][1:]; scale={(kr+i)%12 for i in ([0,2,4,5,7,9,11] if km=='major' else [0,2,3,5,7,8,10])}
    scores=[]
    for r,q in STATES[:-1]:
        notes=[(r+i)%12 for i in QUAL[q]]; z=c[:,notes]; root=c[:,r]; third=c[:,notes[1]]; fifth=c[:,notes[2]]
        # Reward chord tone coverage and bass-root evidence, penalize missing defining tones.
        sc=1.9*z.sum(axis=1)+.42*np.log(12*np.maximum(third,.007))+.16*np.log(12*np.maximum(fifth,.009))+.24*np.log(12*np.maximum(root,.009))+.72*b[:,r]+.16*b[:,notes].max(axis=1)
        sc+=.035*sum(i in scale for i in notes)
        if len(notes)>3:sc+=.52*np.log(12*np.maximum(z[:,3],.005))-.44
        if q in ('sus2','sus4','dim','aug'):sc-=.18
        if detail=='triads' and q not in ('','m'):sc-=5
        scores.append(sc)
    S=np.array(scores).T; quiet=np.array(es)<max(1e-5,np.percentile(E,85)*.018); no=np.where(quiet,S.max(axis=1)+2,S.max(axis=1)-2.3); S=np.column_stack([S,no]);S[quiet,:-1]-=1.5
    n=len(STATES); cost=np.full((n,n),-.68);np.fill_diagonal(cost,0)
    for i,(r,q) in enumerate(STATES[:-1]):
        for j,(r2,q2) in enumerate(STATES[:-1]):
            if i!=j and r==r2:cost[i,j]=-.48
            elif (r-r2)%12 in (5,7):cost[i,j]=-.55
    dp=S[0].copy(); path=[]
    for row in S[1:]:
        a=dp[:,None]+cost; prev=a.argmax(axis=0); dp=a[prev,np.arange(n)]+row;path.append(prev)
    ids=[int(dp.argmax())]
    for p in path[::-1]:ids.append(int(p[ids[-1]]))
    ids=ids[::-1]; out=[]
    for i,j in enumerate(ids):
        r,q=STATES[j];label=LABELS[j]; sort=np.argsort(S[i])[::-1]; gap=float(S[i,j]-max(np.delete(S[i],j))); margin=float(np.clip(.5+gap/3,0,1)); alt=[LABELS[k] for k in sort if k!=j][:3]
        if r>=0:
            rootbass=int(b[i].argmax()); tones=[(r+v)%12 for v in QUAL[q]]
            if rootbass in tones and rootbass!=r and b[i,rootbass]>.43 and b[i,rootbass]>2.5*b[i,r]:label+='/'+NAMES[rootbass]
        out.append({'start':round(float(starts[i]),4),'end':round(float(ends[i]),4),'chord':label,'confidence':round(margin,3),'alternatives':alt})
    return out,{'name':NAMES[kr]+' '+km,'relative':NAMES[keys[1][1]]+' '+keys[1][2],'score':round(keys[0][0],3)}

def analyze(path,opts=None,progress=lambda *_:None):
    opts=opts or {};progress(5,'Giải mã audio');x=decode(path);duration=len(x)/SR;progress(15,'Dò tempo và phách')
    meter=int(opts.get('meter',4));meter=meter if meter in (3,4,6) else 4
    bpm,beats,down,beat_conf,cands=rhythm(x,opts.get('bpm'),opts.get('offset'),meter)
    from beat_structure import beat_cells,snap_segments,mark_bars,choose_downbeat,estimate_sections
    qm_used=False;qm_down=None;detected_down=[];rhythm_warnings=[];rhythm_used='local';rhythm_device='cpu'
    selected=opts.get('rhythm_engine','auto')
    if selected!='local' and opts.get('bpm') is None and opts.get('offset') is None:
        import rhythm_ai
        from scipy.io.wavfile import write
        modes=['casm','beat','qm'] if selected=='auto' else [selected]
        with exteng.tempfile.TemporaryDirectory(prefix='chordstudio-rhythm-') as d:
            wav=Path(d)/'audio.wav';write(wav,SR,(np.clip(x,-1,1)*32767).astype('int16'))
            for mode in modes:
                if mode in ('beat','casm') and not rhythm_ai.ready(exteng.ENGINES,mode):
                    if selected=='auto':continue
                    raise ValueError('Install and verify Beat This in Settings first.')
                if mode=='qm' and selected=='auto' and exteng.vamp_status(exteng.QM):continue
                try:
                    progress(19,{'beat':'Beat This! final0','casm':'Beat This! final0 + CASM','qm':'QM Vamp beat tracker'}[mode])
                    if mode=='qm':
                        qm_wav=Path(d)/'qm.wav';write(qm_wav,44100,(np.clip(signal.resample_poly(x,2,1),-1,1)*32767).astype('int16'))
                        new_bpm,new_beats,new_down=exteng.qm_beat_map(qm_wav,meter)
                        new_beats=new_beats[new_beats<duration];new_indices=[];new_device='cpu'
                    else:
                        new_bpm,new_beats,new_indices,new_device=rhythm_ai.track(exteng.ENGINES,wav,mode,duration)
                        new_down=(new_indices[0]%meter) if new_indices else None
                    if len(new_beats)<2:raise ValueError('Too few beats inside audio duration')
                    if mode in ('beat','casm') and not new_indices:raise ValueError('No usable downbeats detected')
                    bpm,beats,qm_down=new_bpm,new_beats,new_down;detected_down=new_indices;rhythm_device=new_device
                    cands=[round(bpm,2)]+cands;qm_used=True;rhythm_used=mode
                    if qm_down is not None:down=qm_down
                    break
                except Exception as e:
                    if selected!='auto':raise
                    rhythm_warnings.append(mode+' failed: '+str(e)[:180])
        if selected=='auto' and rhythm_used!='casm':rhythm_warnings.append('Recommended Beat This + CASM is not in use. Actual rhythm engine: '+rhythm_used+'. Install/verify it in Settings for high quality.')
    elif selected!='local':rhythm_warnings.append('Manual BPM/offset overrides the tracked rhythm engine.')
    if opts.get('downbeat') is not None:down=int(opts['downbeat'])%meter
    subdiv=2 if int(opts.get('subdivision',1))==2 else 1
    starts,ends,indexes=beat_cells(beats,duration,subdiv)
    progress(28,'Extracting pitch and song structure features');C,B,E,T,tune=pitch_features(x,progress)
    cells=[{'start':round(float(s),4),'end':round(float(e),4),'chord':'N','confidence':None,'alternatives':[]} for s,e in zip(starts,ends)]
    choice=opts.get('engine','btc')
    if choice not in ('btc','chordnet','lv-chordia'):raise ValueError('Select and verify an AI chord model first.')
    import ai_engines
    progress(78,ai_engines.NAMES[choice]+' inference')
    with exteng.tempfile.TemporaryDirectory(prefix='chordstudio-ai-audio-') as d:
        from scipy.io.wavfile import write
        wav=Path(d)/'audio.wav';write(wav,SR,(np.clip(x,-1,1)*32767).astype('int16'))
        if choice=='btc':
            if opts.get('device')=='gpu':raise ValueError('BTC GPU is not supported by the current verified CPU adapter. Choose Auto or CPU.')
            rows,unsupported=exteng.btc_segments(wav,duration,opts.get('detail')=='triads');device='cpu'
        else:rows,unsupported,device=ai_engines.segments(exteng.ENGINES,choice,wav,duration,opts.get('detail')=='triads',opts.get('device','auto'))
    key=estimate_track_key(C,E,rows)
    exteng.apply_segments(cells,snap_segments(rows,starts))
    if opts.get('downbeat') is None and qm_down is None:down=choose_downbeat(cells,indexes,meter,subdiv,down)
    if detected_down and opts.get('downbeat') is None:
        from beat_structure import mark_detected_bars
        mark_detected_bars(cells,indexes,meter,subdiv,detected_down)
    else:mark_bars(cells,indexes,meter,subdiv,down)
    progress(92,'Estimating song sections')
    sections=estimate_sections(cells,C,E,T,meter,subdiv)
    engine=ai_engines.NAMES[choice]+' ('+device.upper()+') + '+{'qm':'QM Vamp tracked beats','local':'local beat grid','beat':'Beat This! final0 ('+rhythm_device.upper()+')','casm':'Beat This! final0 + CASM ('+rhythm_device.upper()+')'}[rhythm_used]
    warnings=['Chord confidence is not calibrated. Small boundary jitter is snapped to nearby beats.','Song section names are estimated, not verified verse/chorus labels.']
    warnings.extend(rhythm_warnings)
    if not qm_used:warnings.append('Local beat grid assumes steady tempo. Use Beat This! or QM Vamp for variable-tempo recordings.')
    if unsupported:warnings.append('Unmapped external labels: '+', '.join(sorted(set(unsupported))[:20]))
    # Downsample waveform to peaks for browser overview.
    wave=[round(float(np.max(np.abs(a))),3) if len(a) else 0 for a in np.array_split(x,1000)]
    progress(95,'Hoàn tất timeline')
    return {'duration':round(duration,4),'bpm':round(bpm,3),'offset':round(float(beats[0]),4),'meter':meter,'subdivision':subdiv,'downbeat':down,'beatConfidence':round(beat_conf,3),'tempoCandidates':cands,'key':key,'tuningCents':round(tune*100,1),'cells':cells,'sections':sections,'beatMap':'tracked' if qm_used else 'fixed','rhythmEngine':rhythm_used,'rhythmDevice':rhythm_device,'detectedDownbeats':detected_down if opts.get('downbeat') is None else [],'chordSegments':rows,'waveform':wave,'engine':engine,'warnings':warnings}

