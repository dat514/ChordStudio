"""Offline read-only sample pitch/key analysis with verified optional AI and DSP fallback."""
import subprocess
import numpy as np
from scipy import fft, ndimage
from analysis_engine import SR, ffmpeg, frames, pitch_features, key_estimate

MAX_SECONDS = 600
MAX_UPLOAD = 300 * 1024 * 1024
NAMES = 'C C# D D# E F F# G G# A A# B'.split()


def decode_sample(path):
    cmd = [ffmpeg(), '-nostdin', '-v', 'error', '-i', str(path), '-vn', '-ac', '1', '-ar', str(SR), '-t', str(MAX_SECONDS+1), '-f', 'f32le', 'pipe:1']
    p = subprocess.run(cmd, capture_output=True, timeout=240, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    if p.returncode:
        raise ValueError('Cannot decode sample: ' + p.stderr.decode(errors='replace')[-180:])
    x = np.frombuffer(p.stdout, dtype='<f4').copy()
    if len(x) < SR*.05 or len(x) > SR*MAX_SECONDS:
        raise ValueError('Sample duration must be 0.05–600 seconds.')
    if not np.isfinite(x).all():
        raise ValueError('Invalid audio samples.')
    return x


def mono_track(x, progress=lambda *_:None):
    # YIN cumulative-mean normalized difference with FFT acceleration. Each frame
    # compares a fixed window against candidate periods; choose the first stable dip.
    hop, width, maxlag, minlag = 220, 2048, 1104, 8
    window = width + maxlag
    f = frames(x, window, hop)
    nfft = fft.next_fast_len(window+width)
    energy = np.concatenate([np.sqrt(np.mean(f[a:a+128]**2, axis=1)) for a in range(0,len(f),128)])
    gate = max(1e-5, float(np.max(energy))*.025)
    pitches = np.full(len(f), np.nan)
    quality = np.zeros(len(f))
    for start in range(0, len(f), 128):
        if start%512==0:progress(start/max(1,len(f)))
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
            if 20 <= hz <= 2200:
                pitches[j] = 69+12*np.log2(hz/440)
                quality[j] = float(np.clip(1-bb,0,1))
    progress(1)
    return pitches, quality, hop/SR


def events_from_mono(x, progress=lambda *_:None):
    p, q, dt = mono_track(x,progress)
    return events_from_track(p,q,dt,len(x)/SR)

def events_from_track(p,q,dt,duration):
    label = np.where(np.isfinite(p), np.rint(np.nan_to_num(p)), -1).astype(int)
    # Remove isolated one-frame changes, never interpolate across an unvoiced gap.
    for i in range(1,len(label)-1):
        if label[i-1] == label[i+1] and label[i-1] >= 0 and label[i] >= 0:
            label[i] = label[i-1]
    edges = np.r_[0,np.flatnonzero(np.diff(label))+1,len(label)]
    events=[]
    for a,b in zip(edges[:-1],edges[1:]):
        midi = int(label[a])
        if midi < 0 or (b-a)*dt < min(.075,max(.03,duration*.35)): continue
        vals = p[a:b]; valid = np.isfinite(vals)
        if not np.any(valid): continue
        med = float(np.median(vals[valid])); hz=440*2**((med-69)/12)
        contour = [[round(i*dt,4), round(float((v-midi)*100),1)] for i,v in enumerate(vals) if np.isfinite(v) and abs(v-midi)<1.3]
        events.append({'start':round(float(max(0,(a-.5)*dt)),4),'end':round(float(min(duration,(b-.5)*dt)),4),'midi':midi,'hz':round(hz,3),'cents':round((med-midi)*100,1),'strength':round(float(np.mean(q[a:b])),3),'contour':contour[::max(1,len(contour)//200)]})
    return events


def events_from_poly(x, progress=lambda *_:None):
    # Reuse the existing harmonic dictionary solver. Approximate pitched events,
    # not source-separated voices or a neural transcription model.
    _,_,energy,t,tune,p,pitches = pitch_features(x, progress=lambda v,_:progress(max(0,min(1,(v-30)/42))), return_pitches=True)
    dt=1024/SR
    floor=max(1e-6,float(np.max(energy))*.035)
    events=[]
    active=(p>np.maximum(.12, np.max(p,axis=1,keepdims=True)*.32)) & (energy[:,None]>floor)
    for j,midi in enumerate(pitches):
        on=active[:,j]; edges=np.flatnonzero(np.diff(np.r_[False,on,False])).reshape(-1,2)
        for a,b in edges:
            if (b-a)*dt < min(.075,max(.03,len(x)/SR*.35)): continue
            events.append({'start':round(float(max(0,(a-.5)*dt)),4),'end':round(float(min(len(x)/SR,(b-.5)*dt)),4),'midi':int(midi),'hz':round(440*2**((int(midi)+tune-69)/12),3),'cents':None,'strength':None,'contour':[], 'envelope':[[round((k-a)*dt,4),round(float(p[k,j]/max(float(np.max(p[a:b,j])),1e-9)),3)] for k in range(a,b,max(1,(b-a)//48))]})
    return sorted(events,key=lambda z:(z['start'],z['midi']))


def events_auto(x, progress=lambda *_:None):
    """Use precise YIN for one voice, switch to the harmonic dictionary for
    sustained simultaneous pitches. A heuristic, not a neural transcriber.
    Overlap at note transitions and the overtones of a single voice are not
    sufficient evidence for a chord. Keep the original pitch contour in mono.
    """
    mono = events_from_mono(x,lambda v:progress(v*.40))
    poly = events_from_poly(x,lambda v:progress(.40+.57*v))
    return merge_events(mono,poly)

def merge_events(mono,poly,duration=None):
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
        fundamental=next((e['midi'] for e in ma if e['strength']>=.82),None)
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
        threshold=min(.20,max(.04,duration*.4)) if duration is not None else .20
        return mono or [e for e in poly if e['end']-e['start']>=threshold]
    def clipped(e,a,b):
        if b-a<.065:return None
        c=dict(e,start=round(a,4),end=round(b,4))
        shift=a-e['start'];c['contour']=[[round(t-shift,4),v] for t,v in e.get('contour',[]) if shift<=t<=b-e['start']]
        if 'envelope' in e:c['envelope']=[[round(t-shift,4),v] for t,v in e['envelope'] if shift<=t<=b-e['start']]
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
    """Separate measured pitch, a chord hint, and an estimated musical key.

    A short one-shot or pitch sweep is not necessarily in a major/minor key.
    Keep candidates visible without representing a profile score as certainty.
    """
    hist=np.zeros(12)
    longest=None
    for e in events:
        d=max(0,e['end']-e['start'])
        if not d:continue
        hist[e['midi']%12]+=d
        if longest is None or d>longest['end']-longest['start']:longest=e
    total=float(hist.sum()); root=int(np.argmax(hist)) if total else None
    if total<=0:
        return {'kind':'unpitched','root':None,'key':None,'candidates':[],'chordHint':None}
    used=int(np.count_nonzero(hist>=max(.025,total*.035)))
    if used==1:
        return {'kind':'single','root':NAMES[root],'key':None,'candidates':[],'chordHint':None}
    ranks=key_estimate(hist)
    candidates=[{'name':NAMES[r]+' '+mode,'score':round(s,3)} for s,r,mode in ranks[:3]]
    # Recognize a sustained major/minor triad as a chord, not a whole-song key.
    # Accumulate simultaneous pitch-class sets with a sweep, ignoring duplicates.
    edges={}
    for e in events:
        if e['end']<=e['start']:continue
        pc=e['midi']%12
        edges.setdefault(e['start'],[]).append((pc,1))
        edges.setdefault(e['end'],[]).append((pc,-1))
    counts=np.zeros(12,dtype=int);triads={};prev=None;voiced=0.
    for t,changes in sorted(edges.items()):
        if prev is not None and t>prev:
            dt=t-prev; pcs=set(np.flatnonzero(counts>0));voiced+=dt*bool(pcs)
            if len(pcs)==3:
                for r in pcs:
                    for third,mode in ((4,'major'),(3,'minor')):
                        if pcs=={r,(r+third)%12,(r+7)%12}:triads[(r,mode)]=triads.get((r,mode),0.)+dt
        for pc,delta in changes:counts[pc]+=delta
        prev=t
    chord=None
    if triads:
        (r,mode),seconds=max(triads.items(),key=lambda z:z[1])
        if seconds>=.12 and seconds>=.55*voiced and used==3:chord=NAMES[r]+' '+mode
    plausible=used>=4 and ranks[0][0]>.55 and ranks[0][0]-ranks[1][0]>.055
    return {'kind':'key' if plausible else 'chord' if chord else 'ambiguous','root':NAMES[root], 'key':candidates[0]['name'] if plausible else None,'candidates':candidates,'chordHint':chord}


def analyze_sample(path, mode='mono', progress=lambda *_:None, engine_root=None, prefer_ai=True):
    progress(8,'decode')
    x=decode_sample(path)
    last=0
    def tick(v):
        nonlocal last
        last=max(last,15+int(78*max(0,min(1,v))))
        progress(last,'pitch')
    tick(0)
    if mode not in ('mono','poly','auto'):raise ValueError('Invalid sound analysis mode.')
    import sound_ai
    if engine_root is None:
        import external_engines
        engine_root=external_engines.ENGINES
    methods=[];warnings=[]
    def mono(callback):
        # CREPE starts around 32.7 Hz. YIN covers very low synth/sub-bass.
        if prefer_ai and sound_ai.ready(engine_root,'crepe'):
            try:
                p,q,dt=sound_ai.invoke(engine_root,'crepe',x,SR,lambda v:callback(v*.75))
                neural=events_from_track(p,q,dt,len(x)/SR)
                dsp=events_from_mono(x,lambda v:callback(.75+.25*v))
                low=[e for e in dsp if e['hz']<36 and e['strength']>=.8]
                # Preserve confident sub-bass even if the neural tracker reports an octave harmonic.
                low_duration=sum(e['end']-e['start'] for e in low)
                if low_duration>=.1:
                    neural=[e for e in neural if not any(min(e['end'],z['end'])-max(e['start'],z['start'])>.5*(e['end']-e['start']) for z in low)] + low
                if neural:
                    methods.append('CREPE full'+(' + YIN sub-bass' if low else ''));return sorted(neural,key=lambda e:(e['start'],e['midi']))
                methods.append('YIN (CREPE no stable pitch)');warnings.append('CREPE returned no stable pitch; using YIN.');return dsp
            except Exception as e:warnings.append('CREPE unavailable: '+str(e)[-240:])
        methods.append('YIN');return events_from_mono(x,callback)
    def poly(callback):
        if prefer_ai and sound_ai.ready(engine_root,'basic-pitch'):
            try:
                events=sound_ai.invoke(engine_root,'basic-pitch',x,SR,callback)
                if events:methods.append('Basic Pitch ONNX');return events
                warnings.append('Basic Pitch returned no notes; using spectral analysis.')
            except Exception as e:warnings.append('Basic Pitch unavailable: '+str(e)[-240:])
        methods.append('Harmonic dictionary');return events_from_poly(x,callback)
    if mode=='mono':events=mono(tick)
    elif mode=='poly':events=poly(tick)
    else:
        mono_events=mono(lambda v:tick(v*.45));poly_events=poly(lambda v:tick(.45+.55*v));events=merge_events(mono_events,poly_events,len(x)/SR)
    if prefer_ai and not (sound_ai.ready(engine_root,'crepe') if mode=='mono' else sound_ai.ready(engine_root,'basic-pitch') if mode=='poly' else sound_ai.ready(engine_root,'crepe') and sound_ai.ready(engine_root,'basic-pitch')):
        warnings.append('Install and verify the missing pitch AI in Settings > Engine. Built-in DSP is used where AI is unavailable.')
    events=[e for e in events if e['end']>e['start']]
    progress(94,'envelope')
    # Monophonic note blob width follows measured time-domain RMS. Relative to
    # each event peak; polyphonic blobs use their own spectral activation above.
    for e in events[:12000]:
        if 'envelope' in e:continue
        a,b=max(0,int(e['start']*SR)),min(len(x),int(e['end']*SR))
        if b<=a:continue
        chunks=np.array_split(x[a:b],min(48,max(1,(b-a)//64)))
        rms=np.array([np.sqrt(np.mean(c*c)) for c in chunks]);peak=max(float(rms.max()),1e-9)
        e['envelope']=[[round((i+.5)/len(rms)*(e['end']-e['start']),4),round(float(v/peak),3)] for i,v in enumerate(rms)]
    progress(98,'summary')
    # Maximum 12,000 displayed events to keep the read-only viewer responsive.
    truncated=len(events)>12000
    peak=float(np.max(np.abs(x))); rms=float(np.sqrt(np.mean(x.astype(np.float64)**2)))
    stats={'sampleRate':SR,'peakDbfs':round(float(20*np.log10(peak)),2) if peak>0 else None,'rmsDbfs':round(float(20*np.log10(rms)),2) if rms>0 else None,'noteCount':len(events),'uniquePitches':len({e['midi'] for e in events})}
    peaks=[]
    for a in np.array_split(x,min(600,len(x))): peaks.append(round(float(np.max(np.abs(a))),4))
    return {'mode':mode,'method':' + '.join(methods),'warnings':warnings,'aiUsed':any(m.startswith(('CREPE full','Basic Pitch')) for m in methods),'duration':round(len(x)/SR,4),'events':events[:12000],'truncated':truncated,'waveform':peaks,'stats':stats,**summarize(events)}
