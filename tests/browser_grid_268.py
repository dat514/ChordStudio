"""Regression of real DOM geometry for mixed measures and audio-derived scores.
Run: CHROMIUM_PATH=/usr/bin/chromium python tests/browser_grid_268.py
Optional: --fixtures /path/to/private/audio-derived-json --screenshots /path
"""
import argparse, base64, copy, json, math, random, os
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]/'app'/'web'
parser=argparse.ArgumentParser();parser.add_argument('--fixtures',type=Path);parser.add_argument('--screenshots',type=Path);args=parser.parse_args()

def make(name,sizes,sections,meter=4,sub=1,bpm=120):
    cells=[];step=60/bpm/sub
    for b,size in enumerate(sizes):
        for j in range(size):
            i=len(cells);cells.append({'start':round(i*step,4),'end':round((i+1)*step,4),'bar':b+1,'beat':i//sub,'beatInBar':j//sub+1,'subbeat':j%sub,'downbeat':j==0,'chord':['Am','F','C','G','Em','Dm','N'][b%7],'confidence':.9,'alternatives':[]})
    labels=['Intro','Verse 1','Chorus 1','Verse 2','Bridge 1','Chorus 2','Outro']
    starts=sorted(set(x for x in sections if 0<=x<len(cells)))
    return name,{'duration':cells[-1]['end'],'bpm':bpm,'offset':0,'meter':meter,'subdivision':sub,'downbeat':0,'beatConfidence':.9,'tempoCandidates':[bpm],'key':{'name':'A minor','relative':'C major'},'engine':'Mixed meter layout fixture','waveform':[.25]*1000,'sections':[{'startCell':s,'endCell':starts[i+1] if i+1<len(starts) else len(cells),'label':labels[i%len(labels)]} for i,s in enumerate(starts)],'cells':cells}

rng=random.Random(268)
cases=[
    make('266-beat regression, screenshot pattern',[2]*53+[4]*38+[3,5], [0,29,56,110,186,237],bpm=65.22),
    make('regular 4/4',[4]*44,[0,32,64,96,128]),
    make('regular 3/4',[3]*55,[0,24,77,119],meter=3,bpm=78),
    make('6/8 subdivided',[12]*14,[0,1,35,67,113],meter=6,sub=2,bpm=100),
    make('long abnormal measures',[1,5,3,33,2,5,17,1,4,4,9,2],[0,3,4,7,35,59,66]),
    make('rapid short sections',[4]*11,[0,1,2,3,4,5,6,7,9,10,11,13,15,18,20,22,25,30,33,39,43]),
    make('legacy missing markers',[4,3,5,1,2,3,4,5]*6,[5,13,31,49,101]),
    make('one beat',[1],[0]),
    make('no sections',[3,2,4,6,2]*8,[],bpm=138),
    make('variable length downbeats',[rng.randrange(1,11) for _ in range(100)],[0,11,55,132,177,201,300],bpm=160),
]
# Specific input has exactly 266 beat cells, same count/BPM as screenshot.
assert len(cases[0][1]['cells'])==266
for c in cases[6][1]['cells'][::3]:c.pop('downbeat',None)
base_count=len(cases);audio_count=0
if args.fixtures:
    for path in sorted(args.fixtures.glob('audio-*.json')):
        real=json.loads(path.read_text());audio_count+=1
        cases.append((path.stem+' actual DSP timeline',real))
        # Keep every real timestamp/chord unchanged; stress the display with
        # realistic irregular tracked-bar metadata and off-row section cuts.
        irregular=copy.deepcopy(real);bar=0;left=0
        for i,c in enumerate(irregular['cells']):
            if left==0:bar+=1;left=rng.choice([1,2,3,4,4,4,5,7,9]);c['downbeat']=True;c['beatInBar']=1
            else:c['downbeat']=False;c['beatInBar']=2
            c['bar']=bar;left-=1
        n=len(irregular['cells']);cuts=sorted(set([0]+[min(n-1,max(1,s['startCell']+rng.choice([-3,-1,1,3]))) for s in real['sections']]+[n//3,n*2//3]))
        irregular['sections']=[{'startCell':s,'endCell':cuts[j+1] if j+1<len(cuts) else n,'label':['Intro','Verse 1','Chorus 1','Verse 2','Chorus 2','Outro'][j%6]} for j,s in enumerate(cuts)]
        assert [(c['start'],c['end'],c['chord']) for c in irregular['cells']]==[(c['start'],c['end'],c['chord']) for c in real['cells']]
        cases.append((path.stem+' irregular-downbeat stress',irregular))

fake={'library':[],'capabilities':{'btc':True,'local':True,'qm':True,'devices':{'btc':['cpu']},'installation':{}},'desktop/status':{'version':'2.6.8','channel':'stable','prefs':{}},'desktop/task':{'state':'idle','log':'','id':''},'desktop/preferences':{},'desktop/release':{'state':'ok','current':'2.6.8','latest':'2.6.8','available':False},'cover/find':{'state':'done','cover':False},'storage/media':{'total':0}}
html=BeautifulSoup((root/'index.html').read_text(),'html.parser')
html.select_one('.logo img')['src']='data:image/png;base64,'+base64.b64encode((root/'favicon.png').read_bytes()).decode()
for script in html.find_all('script',src=True):
    script.string=(root/script['src'].split('?')[0]).read_text().replace('</script','<\\/script');del script['src']
for link in html.find_all('link',rel='stylesheet'):
    css=html.new_tag('style');css.string=(root/link['href'].split('?')[0]).read_text();link.replace_with(css)
mock=html.new_tag('script');mock.string='window.fetch=async (u)=>new Response(JSON.stringify(('+json.dumps(fake)+')[String(u).split("/api/").pop()]||{}),{status:200,headers:{"Content-Type":"application/json"}});';html.head.insert(0,mock)

load='''({name,score,bars,theme})=>{
    document.documentElement.dataset.theme=theme;
    barsPerRow=bars;following=false;edits={};transpose=0;capo=0;
    song={id:'test',filename:name+'.wav',name,ready:true};data=score;
    show('empty',false);show('workspace');setView('grid');renderAll();
    $('bpm').textContent=String(score.bpm);$('engine').textContent=score.engine;
    $('usedEngine').textContent=score.engine;$('songTitle').textContent=name;
    $('total').textContent=fmt(score.duration);$('grid').scrollTop=0;
    return JSON.stringify(data);
}'''
verify='''()=>{
 const g=$('grid');layoutGrid();const cs=[...g.querySelectorAll(':scope>.cell')],cols=Number(g.style.getPropertyValue('--cols')),gap=parseFloat(getComputedStyle(g).columnGap)||0,rowGap=parseFloat(getComputedStyle(g).rowGap)||0;
 const actualRows=new Map(),bad=[],rs=cs.map(n=>n.getBoundingClientRect()),gutter=g.classList.contains('has-sections')?1:0;
 const fail=(...e)=>{if(bad.length<12)bad.push(e)};
 for(let i=0;i<cs.length;i++){
   const n=cs[i],r=rs[i],row=Math.floor(i/cols),col=i%cols;
   if(Number(n.dataset.i)!==i||Number(n.style.gridRowStart)!==row+1||Number(n.style.gridColumnStart)!==col+1+gutter||n.style.gridColumnEnd!=='span 1')fail('position',i,n.style.gridRow,n.style.gridColumn);
   actualRows.set(row,(actualRows.get(row)||0)+1);
   if(col&&Math.abs(r.left-rs[i-1].right-gap)>.75)fail('horizontal hole',i,r.left-rs[i-1].right-gap);
   if(row&&col===0&&Math.abs(r.top-rs[i-cols].bottom-rowGap)>.75)fail('vertical hole',i,r.top-rs[i-cols].bottom,rowGap);
   if(col===0&&Math.abs(r.left-rs[0].left)>.75)fail('row offset',i);
 }
 for(const [row,count] of actualRows)if(count!==Math.min(cols,cs.length-row*cols))fail('short row',row,count);
 const widths=rs.map(r=>r.width),heights=rs.map(r=>r.height),spreadW=Math.max(...widths)-Math.min(...widths),spreadH=Math.max(...heights)-Math.min(...heights);
 if(spreadW>=1||spreadH>=1)fail('unequal cell size',spreadW,spreadH);
 // Ribbons are disjoint and exactly cover rows whose first cell belongs to their section.
 const sections=[...new Set((data.sections||[]).map(s=>s.startCell).filter(i=>Number.isInteger(i)&&i>=0&&i<cs.length))].sort((a,b)=>a-b);
 const ribbonOwners=new Map();
 for(const [i,h] of sectionNodes){
   const p=cs[i],m=p.querySelector('.section-start-marker'),mid=i%cols!==0;
   if(!m||m.hidden===mid||p.classList.contains('has-section-marker')!==mid)fail('missing/extra marker',i);
   if(mid){
     const mr=m.getBoundingClientRect(),ink=p.querySelector('.chord-name,.rest-label,.rest-symbol');
     if(mr.height<=0)fail('hidden section marker',i);
     if(ink&&ink.getBoundingClientRect().bottom>mr.top+.75)fail('section marker covers chord/rest',i,ink.getBoundingClientRect().bottom-mr.top);
   }
   if(!h.hidden){
     const r=h.getBoundingClientRect();if(r.right>rs[0].left+.75)fail('ribbon overlaps cells',i);
     for(let row=Number(h.style.gridRowStart)-1;row<Number(h.style.gridRowEnd)-1;row++){
       if(ribbonOwners.has(row))fail('ribbon overlap',row);ribbonOwners.set(row,i);
     }
   }else if(!mid)fail('hidden row-start section',i);
 }
 for(const [r] of actualRows){const expected=sections.filter(i=>i<=r*cols).at(-1);if(ribbonOwners.get(r)!==expected)fail('ribbon owner',r,expected,ribbonOwners.get(r));}
 // Probe starts/ends, every section boundary, every row boundary and samples throughout.
 const probes=new Set([0,cs.length-1,...sections,...Array.from(actualRows.keys(),r=>r*cols),...Array.from({length:10},(_,k)=>Math.floor(k*(cs.length-1)/9))]);
 for(const i of probes){if(i<0||i>=cs.length)continue;updateActive(true,data.cells[i].start);if(!cs[i].classList.contains('active')||Number(cs[i].dataset.i)!==i||g.querySelectorAll(':scope>.cell.active').length!==1)fail('wrong active cell',i);}
 return {cols,count:cs.length,rows:actualRows.size,widthSpread:spreadW,heightSpread:spreadH,probes:probes.size,bad,score:JSON.stringify(data)};
}'''

with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox']);page=browser.new_page(viewport={'width':1665,'height':895});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(str(html));page.wait_for_timeout(400)
    runs=total=probes=0;max_width=max_height=0
    configs=[(1665,895,4,'dark'),(1280,800,8,'light'),(1024,768,2,'dark'),(390,844,4,'light')]
    for name,score in cases:
        for width,height,bars,theme in configs:
            page.set_viewport_size({'width':width,'height':height});before=page.evaluate(load,{'name':name,'score':score,'bars':bars,'theme':theme});page.wait_for_timeout(55)
            r=page.evaluate(verify);after=r.pop('score')
            assert before==after,(name,'source data mutated')
            assert r['count']==len(score['cells']) and r['rows']==math.ceil(r['count']/r['cols']) and not r['bad'],(name,width,bars,theme,r)
            assert not errors,errors
            max_width=max(max_width,r['widthSpread']);max_height=max(max_height,r['heightSpread']);runs+=1;total+=r['count'];probes+=r['probes']
            if args.screenshots and name.startswith('266-beat') and width in (1665,1280):
                args.screenshots.mkdir(parents=True,exist_ok=True)
                page.evaluate('()=>{updateActive(true,data.cells[6].start);$("grid").scrollTop=0;}');page.wait_for_timeout(150)
                page.screenshot(path=str(args.screenshots/f'grid-continuous-{theme}.png'),animations='disabled')
        print(f'PASS {name}: {len(score["cells"])} cells x 4 layouts',flush=True)
    print(f'PASS {runs} browser layouts from {base_count} synthetic songs and {audio_count} audio inputs (two layouts per input); {total} rendered cells; {probes} cursor probes; max width/height spread {max_width:.3f}/{max_height:.3f}px; zero interior holes or JS errors.',flush=True)
    browser.close()
