"""Offline read-only sample pitch/key analysis, no additional model weights."""
import subprocess
import numpy as np
from scipy import fft, ndimage
from analysis_engine import SR, ffmpeg, frames, pitch_features, key_estimate

MAX_SECONDS = 120
MAX_UPLOAD = 64 * 1024 * 1024
NAMES = 'C C# D D# E F F# G G# A A# B'.split()


def decode_sample(path):
    cmd = [ffmpeg(), '-nostdin', '-v', 'error', '-i', str(path), '-vn', '-ac', '1', '-ar', str(SR), '-t', str(MAX_SECONDS+1), '-f', 'f32le', 'pipe:1']
    p = subprocess.run(cmd, capture_output=True, timeout=90, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    if p.returncode:
        raise ValueError('Cannot decode sample: ' + p.stderr.decode(errors='replace')[-180:])
    x = np.frombuffer(p.stdout, dtype='<f4').copy()
    if len(x) < SR*.05 or len(x) > SR*MAX_SECONDS:
        raise ValueError('Sample duration must be 0.05–120 seconds.')
    if not np.isfinite(x).all():
        raise ValueError('Invalid audio samples.')
    return x


def mono_track(x):
    # YIN cumulative-mean normalized difference with FFT acceleration. Each frame
    # compares a fixed window against candidate periods; choose the first stable dip.
    hop, width, maxlag, minlag = 220, 2048, 735, 8
    window = width + maxlag
    f = frames(x, window, hop)
    nfft = fft.next_fast_len(window+width)
    energy = np.sqrt(np.mean(f*f, axis=1))
    gate = max(1e-5, float(np.max(energy))*.025)
    pitches = np.full(len(f), np.nan)
    quality = np.zeros(len(f))
    for start in range(0, len(f), 128):
        y = np.asarray(f[start:start+128], dtype=np.float64)
        y -= y.mean(axis=1, keepdims=True)
        a = y[:, :width]
        cross = fft.irfft(fft.rfft(y, nfft, axis=1)*np.conj(fft.rfft(a, nfft, axis=1)), nfft, axis=1)[:, :maxlag+1]
        squares = np.pad(np.cumsum(y*y, axis=1), ((0,0),(1,0)))
        e = squares[:,width:width+maxlag+1]-squares[:,:maxlag+1]
        diff = np.maximum(squares[:,width,None]+e-2*cross, 0)
        cm = np.ones_like(diff)
        cm[:,1:] = diff[:,1:]*np.arange(1,maxlag+1)/np.maximum(np.cumsum(diff[:,1:],axis=1), 1e-20)
        for i, row in enumerate(cm):
            j = start+i
            if energy[j] < gate:
                continue
            dips = np.flatnonzero((row[1:-1] <= row[:-2]) & (row[1:-1] < row[2:]))+1
            dips = dips[(dips>=minlag)&(dips<maxlag)&(row[dips]<.18)]
            if not len(dips):
                continue
            lag = int(dips[0]); aa,bb,cc = row[lag-1:lag+2]
            period = lag + float(np.clip(.5*(aa-cc)/max(aa-2*bb+cc,1e-12),-.5,.5))
            hz = SR/period
            if 30 <= hz <= 2200:
                pitches[j] = 69+12*np.log2(hz/440)
                quality[j] = float(np.clip(1-bb,0,1))
    return pitches, quality, hop/SR


def events_from_mono(x):
    p, q, dt = mono_track(x)
    label = np.where(np.isfinite(p), np.rint(np.nan_to_num(p)), -1).astype(int)
    # Remove isolated one-frame changes, never interpolate across an unvoiced gap.
    for i in range(1,len(label)-1):
        if label[i-1] == label[i+1] and label[i-1] >= 0 and label[i] >= 0:
            label[i] = label[i-1]
    edges = np.r_[0,np.flatnonzero(np.diff(label))+1,len(label)]
    events=[]
    for a,b in zip(edges[:-1],edges[1:]):
        midi = int(label[a])
        if midi < 0 or (b-a)*dt < .075: continue
        vals = p[a:b]; valid = np.isfinite(vals)
        if not np.any(valid): continue
        med = float(np.median(vals[valid])); hz=440*2**((med-69)/12)
        contour = [[round(i*dt,4), round(float((v-midi)*100),1)] for i,v in enumerate(vals) if np.isfinite(v) and abs(v-midi)<1.3]
        events.append({'start':round(float(max(0,(a-.5)*dt)),4),'end':round(float(min(len(x)/SR,(b-.5)*dt)),4),'midi':midi,'hz':round(hz,3),'cents':round((med-midi)*100,1),'strength':round(float(np.mean(q[a:b])),3),'contour':contour[::max(1,len(contour)//200)]})
    return events


def events_from_poly(x):
    # Reuse the existing harmonic dictionary solver. Approximate pitched events,
    # not source-separated voices or a neural transcription model.
    _,_,energy,t,tune,p,pitches = pitch_features(x, return_pitches=True)
    dt=1024/SR
    floor=max(1e-6,float(np.max(energy))*.035)
    events=[]
    active=(p>np.maximum(.12, np.max(p,axis=1,keepdims=True)*.32)) & (energy[:,None]>floor)
    for j,midi in enumerate(pitches):
        on=active[:,j]; edges=np.flatnonzero(np.diff(np.r_[False,on,False])).reshape(-1,2)
        for a,b in edges:
            if (b-a)*dt < .075: continue
            events.append({'start':round(float(max(0,(a-.5)*dt)),4),'end':round(float(min(len(x)/SR,(b-.5)*dt)),4),'midi':int(midi),'hz':round(440*2**((int(midi)+tune-69)/12),3),'cents':None,'strength':None,'contour':[]})
    return sorted(events,key=lambda z:(z['start'],z['midi']))


def events_auto(x):
    """Use precise YIN for one voice, switch to the harmonic dictionary for
    sustained simultaneous pitches. A heuristic, not a neural transcriber.
    Overlap at note transitions and the overtones of a single voice are not
    sufficient evidence for a chord. Keep the original pitch contour in mono.
    """
    mono = events_from_mono(x)
    poly = events_from_poly(x)
    # Sweep the event boundaries, using a uniform interval of each active set.
    bounds = sorted({e[k] for e in mono+poly for k in ('start','end')})
    changes = []
    mi=pi=0; ma=[]; pa=[]
    for a,b in zip(bounds,bounds[1:]):
        if b<=a: continue
        while mi<len(mono) and mono[mi]['start']<=a+1e-6:
            ma.append(mono[mi]);mi+=1
        while pi<len(poly) and poly[pi]['start']<=a+1e-6:
            pa.append(poly[pi]);pi+=1
        ma=[e for e in ma if e['end']>a+1e-6]
        pa=[e for e in pa if e['end']>a+1e-6]
        pitches={e['midi'] for e in pa}
        if len(pitches)<2:continue
        # If a confidently detected fundamental is also present in the spectral
        # track, other pitches that are only its harmonics do not prove polyphony.
        fundamental=next((e['midi'] for e in ma if e['strength']>=.82 and e['midi'] in pitches),None)
        if fundamental is not None and all(any(abs(n-fundamental-12*np.log2(h))<.35 for h in range(1,9)) for n in pitches):
            continue
        if changes and abs(changes[-1][1]-a)<1e-5:
            changes[-1]=(changes[-1][0],b)
        else:changes.append((a,b))
    # Spectral frames overlap by ~0.1 s across adjacent notes; require a longer
    # simultaneous span before treating that segment as polyphonic.
    regions=[(a,b) for a,b in changes if b-a>=.14]
    if not regions:
        # With no stable mono evidence, keep only sustained spectral notes.
        return mono or [e for e in poly if e['end']-e['start']>=.20]
    def clipped(e,a,b):
        if b-a<.065:return None
        c=dict(e,start=round(a,4),end=round(b,4))
        shift=a-e['start'];c['contour']=[[round(t-shift,4),v] for t,v in e.get('contour',[]) if shift<=t<=b-e['start']]
        return c
    out=[]
    for e in mono:
        start=e['start'];end=e['end']
        for a,b in regions:
            if b<=start:continue
            if a>=end:break
            if a>start:
                c=clipped(e,start,min(a,end))
                if c:out.append(c)
            start=max(start,b)
            if start>=end:break
        c=clipped(e,start,end)
        if c:out.append(c)
    for e in poly:
        for a,b in regions:
            if b<=e['start']:continue
            if a>=e['end']:break
            c=clipped(e,max(a,e['start']),min(b,e['end']))
            if c:out.append(c)
    return sorted(out,key=lambda e:(e['start'],e['midi']))


def summarize(events):
    hist=np.zeros(12)
    for e in events: hist[e['midi']%12]+=max(0,e['end']-e['start'])
    total=float(hist.sum()); root=int(np.argmax(hist)) if total else None
    if total<=0:
        return {'kind':'unpitched','root':None,'key':None,'candidates':[]}
    used=int(np.count_nonzero(hist>=max(.03,total*.04)))
    if used==1:
        return {'kind':'single','root':NAMES[root],'key':None,'candidates':[]}
    ranks=key_estimate(hist)
    candidates=[{'name':NAMES[r]+' '+mode,'score':round(s,3)} for s,r,mode in ranks[:3]]
    # Short/ambiguous melodies should not be represented as a certain musical key.
    plausible=used>=4 and ranks[0][0]>.55 and ranks[0][0]-ranks[1][0]>.055
    return {'kind':'key' if plausible else 'ambiguous','root':NAMES[root], 'key':candidates[0]['name'] if plausible else None,'candidates':candidates}


def analyze_sample(path, mode='mono'):
    x=decode_sample(path)
    if mode=='mono': events=events_from_mono(x)
    elif mode=='poly': events=events_from_poly(x)
    elif mode=='auto': events=events_auto(x)
    else: raise ValueError('Invalid sound analysis mode.')
    events=[e for e in events if e['end']>e['start']]
    # Maximum 12,000 displayed events to keep the read-only viewer responsive.
    truncated=len(events)>12000
    peaks=[]
    for a in np.array_split(x,min(600,len(x))): peaks.append(round(float(np.max(np.abs(a))),4))
    return {'mode':mode,'duration':round(len(x)/SR,4),'events':events[:12000],'truncated':truncated,'waveform':peaks,**summarize(events)}
