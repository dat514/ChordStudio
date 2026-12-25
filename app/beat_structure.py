"""Beat-synchronous chord grid and conservative, estimated song sections."""
import math,re
import numpy as np

def beat_cells(beats,duration,subdivision):
    beats=np.array([b for b in beats if 0<=b<duration],dtype=float)
    if not len(beats):beats=np.array([0.])
    bounds=[];indexes=[]
    if beats[0]>.025:bounds.append(0.);indexes.append(-1)
    else:beats[0]=0.
    period=float(np.median(np.diff(beats))) if len(beats)>1 else duration
    for i,b in enumerate(beats):
        end=beats[i+1] if i+1<len(beats) else min(duration,b+period)
        for k in range(subdivision):
            t=b+(end-b)*k/subdivision
            if t<duration-1e-6:bounds.append(float(t));indexes.append(i*subdivision+k)
    ends=bounds[1:]+[duration]
    return np.array(bounds),np.array(ends),indexes

def snap_segments(rows,beats):
    """Correct small model boundary jitter, but preserve intentional offbeats."""
    from bisect import bisect_left
    beats=list(beats)
    if len(beats)<2:return list(rows)
    def snap(t):
        i=bisect_left(beats,t);choices=[j for j in (i-1,i) if 0<=j<len(beats)]
        j=min(choices,key=lambda k:abs(beats[k]-t))
        period=min([beats[j]-beats[j-1]] if j==len(beats)-1 else [beats[j+1]-beats[j]] if j==0 else [beats[j]-beats[j-1],beats[j+1]-beats[j]])
        return beats[j] if abs(t-beats[j])<=min(.12,.22*period) else t
    out=[]
    for s,e,l in rows:
        a,b=snap(s),snap(e)
        out.append((a,b,l) if b>a else (s,e,l))
    return out

def mark_bars(cells,indexes,meter,subdivision,down):
    for c,k in zip(cells,indexes):
        c['beat']=k//subdivision if k>=0 else -1;c['subbeat']=k%subdivision if k>=0 else 0
        c['bar']=(c['beat']-down)//meter+1 if k>=0 else None
        c['downbeat']=k>=0 and k%subdivision==0 and (c['beat']-down)%meter==0

def mark_detected_bars(cells,indexes,meter,subdivision,down_indices):
    from bisect import bisect_right
    first=down_indices[0]
    for c,k in zip(cells,indexes):
        beat=k//subdivision if k>=0 else -1
        c['beat']=beat;c['subbeat']=k%subdivision if k>=0 else 0
        n=bisect_right(down_indices,beat)
        c['bar']=n if k>=0 else None
        c['beatInBar']=beat-down_indices[n-1]+1 if n else (beat-first)%meter+1 if beat>=0 else None
        c['downbeat']=k>=0 and k%subdivision==0 and n>0 and beat==down_indices[n-1]

def choose_downbeat(cells,indexes,meter,subdivision,initial):
    votes=np.zeros(meter);votes[initial]+=.8
    def root(v):
        m=re.match(r'^[A-G][#b]?',v);return m.group() if m else None
    for i in range(1,len(cells)):
        k=indexes[i]
        if k<0 or k%subdivision:continue
        a,b=root(cells[i-1]['chord']),root(cells[i]['chord'])
        if a and b and a!=b:votes[(k//subdivision)%meter]+=1
    order=np.sort(votes)
    return int(votes.argmax()) if order[-1]>=2.5 and order[-1]>order[-2]*1.3 else initial

def estimate_sections(cells,C,E,T,meter,subdivision):
    """Four-bar audio/chord phrase similarity. Names are estimates, not lyrics labels."""
    n=len(cells)
    if not n:return []
    starts=[i for i,c in enumerate(cells) if c.get('downbeat')]
    if not starts:return [{'startCell':0,'endCell':n,'label':'Part 1','estimated':True}]
    # 4-bar blocks, using audio texture and the sequence of chord roots as features.
    edges=starts[::4];edges=([0]+edges if edges[0]!=0 else edges)+[n]
    edges=sorted(set(edges));blocks=[]
    for a,b in zip(edges,edges[1:]):
        s,e=cells[a]['start'],cells[b-1]['end'];mask=(T>=s)&(T<e)
        chroma=np.mean(C[mask],axis=0) if mask.any() else np.zeros(12)
        energy=float(np.mean(E[mask])) if mask.any() else 0.
        hist=np.zeros(12);seq=[]
        for i in range(a,b):
            m=re.match(r'([A-G])([#b]?)',cells[i]['chord'])
            pc=({'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}[m[1]]+m[2].count('#')-m[2].count('b'))%12 if m else -1
            seq.append(pc)
            if pc>=0:hist[pc]+=1
        blocks.append({'a':a,'b':b,'energy':energy,'chroma':chroma,'hist':hist,'seq':seq})
    def cos(a,b):return float(a@b/(np.linalg.norm(a)*np.linalg.norm(b)+1e-9))
    energy_ref=max(float(np.median([v['energy'] for v in blocks])),1e-9)
    def sim(a,b):
        if len(a['seq'])!=len(b['seq']) or len(a['seq'])<meter*subdivision*3:return 0.
        pairs=[(x,y) for x,y in zip(a['seq'],b['seq']) if x>=0 and y>=0]
        if len(pairs)<len(a['seq'])*.5:return 0.
        seq=sum(x==y for x,y in pairs)/len(pairs)
        return .55*seq+.25*cos(a['chroma'],b['chroma'])+.20*cos(a['hist'],b['hist'])
    # A chorus candidate needs recurrence at nonadjacent locations and contrast.
    pairs=[]
    for i in range(len(blocks)):
        for j in range(i+2,len(blocks)):
            a,b=blocks[i],blocks[j];v=sim(a,b)
            if v>=.78 and min(a['energy'],b['energy'])>=.65*energy_ref:
                contrast=max((1-sim(a,z) for k,z in enumerate(blocks) if k not in (i,j) and len(z['seq'])==len(a['seq'])),default=0.)
                if contrast>=.32:pairs.append((v+.07*min(a['energy']/energy_ref,2.),i,j))
    chorus=set()
    if pairs and len(blocks)>=4:
        _,i,j=max(pairs);prototype=blocks[i];chorus={k for k,z in enumerate(blocks) if sim(prototype,z)>=.78 and z['energy']>=.65*energy_ref}|{i,j}
        # Identical backing throughout does not establish a chorus/verse distinction.
        if len(chorus)>len(blocks)*.75:chorus=set()
    types=[]
    for i,z in enumerate(blocks):
        if i==0 and (z['b']-z['a']<meter*subdivision*2 or (len(blocks)>=3 and z['energy']<energy_ref*.62)):kind='Intro'
        elif i==len(blocks)-1 and len(blocks)>=3 and z['energy']<energy_ref*.58:kind='Outro'
        elif i in chorus:kind='Chorus'
        elif chorus:kind='Verse'
        else:kind='Part'
        types.append(kind)
    out=[];counts={}
    for z,kind in zip(blocks,types):
        if out and out[-1]['kind']==kind and kind!='Part':out[-1]['endCell']=z['b'];continue
        counts[kind]=counts.get(kind,0)+1
        label=kind if kind in ('Intro','Outro') else kind+' '+str(counts[kind])
        out.append({'startCell':z['a'],'endCell':z['b'],'label':label,'kind':kind,'estimated':True})
    return out
