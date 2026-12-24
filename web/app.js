'use strict';
const $=id=>document.getElementById(id),audio=$('audio'),N=['C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B'];
const SHARP=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'],FLAT=['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B'];
function pref(k,f){try{return localStorage.getItem('cs.'+k)||f}catch{return f}}
function savePref(k,v){try{localStorage.setItem('cs.'+k,v)}catch{}}
let notation=pref('notation','sharp');if(!['sharp','flat','mixed'].includes(notation))notation='sharp';
function noteName(n){return (notation==='sharp'?SHARP:notation==='flat'?FLAT:N)[(n+120)%12]}
const Q={'':[0,4,7],m:[0,3,7],'7':[0,4,7,10],maj7:[0,4,7,11],m7:[0,3,7,10],sus2:[0,2,7],sus4:[0,5,7],dim:[0,3,6],aug:[0,4,8],m7b5:[0,3,6,10],'6':[0,4,7,9],m6:[0,3,7,9],mMaj7:[0,3,7,11],dim7:[0,3,6,9],'5':[0,7],add9:[0,4,7,14],maj9:[0,4,7,11,14],m9:[0,3,7,10,14],'9':[0,4,7,10,14],'7sus4':[0,5,7,10],'11':[0,4,7,10,14,17],'13':[0,4,7,10,14,17,21],'m11':[0,3,7,10,14,17],'m13':[0,3,7,10,14,17,21],'maj11':[0,4,7,11,14,17],'maj13':[0,4,7,11,14,17,21]};
let engineCaps=null;
// v1.3: the visual cursor always represents the real cell, including held chords.
let highlighted=-1, barsPerRow=Number(pref('barsPerRow','4')), currentView='grid';
if(![2,4,6].includes(barsPerRow))barsPerRow=4;
let displayMode='beat',displayGroups=[],displayMap=[],displayFactor=1,cellNodes=[],sectionNodes=new Map();
let rhythmMarks=pref('rhythmMarks','1')==='1';
let nextSettings={engine:'btc',device:'auto',rhythm_engine:'local',meter:4,subdivision:1,detail:'extended'};try{Object.assign(nextSettings,JSON.parse(pref('analysisDefaults','{}')))}catch{}
let data=null, song=null, library=[], edits={}, undoStack=[], transpose=0,capo=0,simple=pref('mode','triads')!=='full',editing=false,following=true,active=-1,A=null,B=null,loop=false,busy=false,chosen=-1,jobToken=0,settings={engine:'local',meter:4,subdivision:1,detail:'extended'},toastTimer,ctx=null,guide=null,counting=false,countToken=0,lastGuide='',lastBeat=-1,saveVersion=0;
function el(tag,cls,txt){let a=document.createElement(tag);if(cls)a.className=cls;if(txt!==undefined)a.textContent=txt;return a}
function show(id,yes=true){$(id).classList.toggle('hidden',!yes)}function press(id,v){$(id).setAttribute('aria-pressed',String(v))}
function toast(msg){$('toast').textContent=msg;show('toast');clearTimeout(toastTimer);toastTimer=setTimeout(()=>show('toast',false),6000)}
function fmt(sec){sec=Math.max(0,Number(sec)||0);return `${Math.floor(sec/60)}:${String(Math.floor(sec%60)).padStart(2,'0')}`}
function escName(s){return String(s).replace(/[^\p{L}\p{N} ._\-]/gu,'_').slice(0,90)||'chords'}
async function api(path,body,headers={}){let init=body===undefined?{}:{method:'POST',headers:{'X-ChordStudio':'1',...headers},body};if(body!==undefined&&!(body instanceof Blob)){init.headers['Content-Type']='application/json';init.body=JSON.stringify(body)}let r=await fetch(path,init);if(!r.ok){let e;try{e=await r.json()}catch{}throw new Error(e?.error||`HTTP ${r.status}`)}return r}
async function japi(path,body,headers){return (await api(path,body,headers)).json()}
function pc(s){let b={C:0,D:2,E:4,F:5,G:7,A:9,B:11}[s[0]];return (b+(s.includes('#')?1:0)-(s.includes('b')?1:0)+12)%12}
function parse(label){if(label==='N')return null;let m=/^([A-G][#b]?)([^/]*)(?:\/([A-G][#b]?))?$/.exec(label);if(!m||!(m[2] in Q))throw Error(t('Hợp âm không hỗ trợ: ')+label);let root=pc(m[1]);return {root,q:m[2],bass:m[3]?pc(m[3]):null,notes:Q[m[2]].map(x=>(root+x)%12)}}
function transform(label,shift=0,simplify=simple){if(label==='N')return label;let p=parse(label);let q=simplify?(p.q.startsWith('m')&&!p.q.startsWith('maj')||p.q.startsWith('dim')?'m':''):p.q;let s=noteName(p.root+shift)+q;return s+(!simplify&&p.bass!==null?'/'+noteName(p.bass+shift):'')}
function raw(i){return edits[i]??data.cells[i].chord}function label(i){return transform(raw(i),transpose)}function shape(i){return transform(raw(i),transpose-($('instrument').value==='piano'?0:capo))}
function setBusy(v){busy=v;$('addBtn').disabled=v;$('emptyAdd').disabled=v;$('settingsBtn').disabled=v;if(typeof syncQuick==='function')syncQuick();show('progress',v)}
async function refreshLibrary(){library=await japi('/api/library');renderLibrary()}
function searchText(v){return String(v??'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/gi,'d').toLowerCase().trim()}
function matchingSongs(query){const words=searchText(query).split(/\s+/).filter(Boolean);return library.filter(x=>x.ready&&words.every(w=>searchText([x.name,x.filename,x.artist,x.youtube,x.analysisEngine].filter(Boolean).join(' ')).includes(w)))}
function libraryEngine(m){return typeof m.analysisEngine==='string'&&m.analysisEngine.trim()?m.analysisEngine.split(/\s+\+\s+/)[0].replace(/\s+\((?:CPU|CUDA|ROCM)\)$/i,''):tr('Model không rõ','Unknown model')}
function renderLibrary(){const list=matchingSongs($('filter').value);if(typeof closeLibraryMenu==='function')closeLibraryMenu();$('library').replaceChildren();$('count').textContent=library.filter(x=>x.ready).length;for(const m of list){const row=el('div','librarySongRow'+(m.id===song?.id?' active':'')),b=el('button','songItem'+(m.id===song?.id?' active':'')),i=el('span','songIcon','♫'),text=el('span','songName'),title=el('span','librarySongTitle',m.name),model=el('small','libraryModel',libraryEngine(m));b.type='button';b.dataset.songId=m.id;title.title=m.name;model.title=m.analysisEngine||libraryEngine(m);text.append(title,el('small','',`${Math.round(m.bpm)} BPM · ${fmt(m.duration)}`),model);b.append(i,text);b.onclick=()=>{if(!busy)loadSong(m.id).catch(e=>toast(e.message))};const more=el('button','libraryMore','⋯');more.type='button';more.title=tr('Thao tác bài hát','Song actions');more.setAttribute('aria-label',more.title+': '+m.name);more.setAttribute('aria-expanded','false');more.setAttribute('aria-haspopup','true');more.onclick=e=>{e.stopPropagation();openLibraryMenu(m,more)};row.append(b,more);$('library').append(row)}if(!list.length)$('library').append(el('p','libraryEmpty',library.some(x=>x.ready)?tr('Không tìm thấy bài.','No matching songs.'):tr('Chưa có bài đã phân tích.','No analyzed songs yet.')))}
async function upload(f){if(!f||busy)return;setBusy(true);show('empty',false);pause();$('progressText').textContent=t('Đang đưa file vào thư viện…');$('progressBar').style.width='0%';$('percent').textContent='0%';try{let r=await japi('/api/upload',f,{'X-Filename':encodeURIComponent(f.name),'X-Options':encodeURIComponent(JSON.stringify(nextSettings))});await watchJob(r.jobId,r.songId)}catch(e){toast(e.message);setBusy(false);show('empty',!data)}}
async function watchJob(id,sid){let token=++jobToken;while(token===jobToken){let j=await japi('/api/jobs/'+id);$('progressText').textContent=t(j.message);$('progressBar').style.width=j.progress+'%';$('percent').textContent=j.progress+'%';if(j.state==='done'){await loadSong(sid);await refreshLibrary();setBusy(false);return}if(j.state==='error'){await refreshLibrary();throw Error(j.message||'Analysis failed')}await new Promise(r=>setTimeout(r,500))}}
async function reanalyze(sid,opts){setBusy(true);pause();try{let r=await japi('/api/analyze',{songId:sid,options:opts});await watchJob(r.jobId,sid)}catch(e){toast(e.message);setBusy(false);show('empty',!data)}}
async function loadSong(id){pause();let r=await japi('/api/song/'+id);song=r.meta;data=r.analysis;edits=r.edits||{};undoStack=[];transpose=0;capo=0;editing=false;active=-1;highlighted=-1;A=B=null;loop=false;settings={...data.options};audio.classList.toggle('hidden',!song.video);audio.src=(song.video?'/api/video/':'/api/media/')+id;audio.load();audio.playbackRate=Number($('speed').value);audio.volume=Number($('musicVol').value);$('songTitle').textContent=song.name;$('songMeta').textContent=`${song.filename} · ${fmt(data.duration)} · ${data.meter} ${tr('phách/ô','beats/bar')} · ${data.cells.length} ${tr('ô hợp âm','chord cells')}`;$('playingName').textContent=song.name;$('engine').textContent=data.engine;$('bpm').textContent=Number(data.bpm.toFixed(2));$('duration').textContent=fmt(data.duration)+' · '+data.cells.length+tr(' ô',' cells');$('total').textContent=fmt(data.duration);$('beatQuality').textContent=t('Phách đầu ')+data.offset.toFixed(3)+'s';$('at').textContent=$('bt').textContent='—';press('loop',false);press('edit',false);$('simplify').value=simple?'triads':'full';show('empty',false);show('workspace');setView('grid');$('grid').scrollTop=0;renderAll();renderLibrary();tick(true)}
function renderAll(){
  if(!data)return;
  $('transValue').textContent=transpose>0?'+'+transpose:transpose;$('capoValue').textContent=capo;
  $('undo').disabled=!undoStack.length;show('transHint',transpose!==0||capo!==0);
  let k=data.key.name.split(' ');$('key').textContent=noteName(pc(k[0])+transpose)+' '+(k[1]==='minor'?'min':'maj');
  $('relative').textContent=t('Ứng viên: ')+data.key.relative.replace(/^[A-G][#b]?/,n=>noteName(pc(n)+transpose));
  $('modeHelp').textContent=simple?t('Trưởng/thứ · bỏ nốt mở rộng, sus và bass đảo. Nghe thử, MIDI và CSV theo bản rút gọn.'):t('Giữ hợp âm đầy đủ và bass đảo. Nghe thử, MIDI và CSV theo bản gốc.');
  const grid=$('grid'),fragment=document.createDocumentFragment(),labels=new Set();
  grid.replaceChildren();highlighted=-1;cellNodes=[];sectionNodes=new Map();
  const display=buildDisplayGroups(data.cells,data.bpm,data.subdivision,'beat',raw);
  displayGroups=display.groups;displayMap=display.mapping;displayFactor=1;
  const sections=Array.isArray(data.sections)?data.sections:[];
  const sectionStarts=new Map(sections.filter(x=>Number.isInteger(x.startCell)&&x.startCell>=0&&x.startCell<data.cells.length).map(x=>[x.startCell,x]));
  grid.classList.toggle('has-sections',sectionStarts.size>0);
  let prev=null;
  for(let i=0;i<data.cells.length;i++){
    const c=data.cells[i],l=label(i),changed=l!==prev||c.downbeat;
    if(sectionStarts.has(i)){
      const sec=sectionStarts.get(i),head=el('div','section-heading');const kind=String(sec.kind||sec.label||'Part').toLowerCase().split(' ')[0];head.dataset.kind=['intro','verse','chorus','bridge','outro'].includes(kind)?kind:'part';head.append(el('b','',/^(Intro|Outro)$/i.test(sec.label)?sec.label+' 1':sec.label));head.title=sec.label+' · '+fmt(c.start)+' · '+tr('Phân đoạn ước lượng','Estimated section');head.setAttribute('aria-label',head.title);sectionNodes.set(i,head);fragment.append(head);
    }
    if(l!=='N')labels.add(l);
    const low=c.confidence!=null&&c.confidence<.46;
    const b=el('button','cell'+(c.downbeat?' downbeat':'')+(changed&&l!=='N'?' changed':' quiet')+(low?' low':'')+(i in edits?' edited':''));
    // N means no detected chord (rest for accompaniment), not necessarily silence.
    // Each full cell corresponds to one original beat/subdivision; never assign
    // a whole-beat rest to a shortened pickup or truncated final cell.
    const kind=l==='N'?restKind(c,data.bpm,data.subdivision):null;
    const restLabel=kind==='quarter'?tr('Lặng đen (1 phách đen)','Quarter rest (1 quarter-note beat)'):kind==='eighth'?tr('Lặng đơn (1/2 phách đen)','Eighth rest (half a quarter-note beat)'):tr('N.C. · Không có hợp âm','N.C. · No chord');
    const text=l==='N'?'N.C.':changed?l:'';
    if(l==='N'){
      b.classList.add('rest-cell');
      if(rhythmMarks&&kind){b.append(restSVG(kind));b.dataset.rest=kind;}
      else b.append(el('span','rest-label','N.C.'));
    }else b.append(el('span',text?'chord-name':'held',text));
    // Ending barline stays inside the last source cell; no extra beat or delay.
    const ending=i===data.cells.length-1;
    if(ending&&rhythmMarks)b.classList.add('end-bar');
    const meaning=l==='N'?restLabel+tr(' · Nghỉ phần đệm; audio có thể vẫn có tiếng',' · Rest for accompaniment; audio may still contain sound'):changed?l:l+tr(' · Giữ hợp âm',' · Hold chord');
    const endText=ending?tr(' · Kết thúc bài',' · End of track'):'';
    b.title=`${fmt(c.start)} · ${meaning} · ${c.bar>0?tr('Ô nhịp ','Bar ')+c.bar:tr('Mở đầu','Intro')} · ${tr('Gốc','Original')}: ${transform(raw(i),transpose,false)}${low?' · '+tr('Cần kiểm tra','Review confidence'):''}${endText}`;
    b.setAttribute('aria-label',`${tr('Ô phách','Beat cell')} ${i+1}: ${meaning}${low?' · '+tr('Cần kiểm tra','Review confidence'):''}${endText}`);
    b.dataset.i=i;b.onclick=()=>{if(editing)openEdit(i);else{seek(c.start);if(audio.paused)play(false)}};
    fragment.append(b);cellNodes.push(b);prev=l;
  }
  grid.append(fragment);layoutGrid();$('unique').textContent=labels.size;
  press('rhythmMarks',rhythmMarks);
  const legend=$('rhythmLegend');legend.replaceChildren();
  if(rhythmMarks){
    const rest=el('span','rhythm-key');rest.append(restSVG(data.subdivision===2?'eighth':'quarter'),el('span','',tr('Lặng phần đệm','Accompaniment rest')));
    const end=el('span','rhythm-key');end.append(el('i','end-key'),el('span','',tr('Hết bài','End of track')));
    legend.append(rest,el('span','',tr('Ô trống: giữ','Blank: hold')),end);
  }else legend.append(el('span','',tr('N.C.: không có hợp âm · Ô trống: giữ','N.C.: no chord · Blank: hold')));

  $('gridSummary').textContent=`${data.meter} ${tr('phách/ô','beats/bar')} · ${data.cells.length} ${tr('ô','cells')}`;
  if($('displayHint'))$('displayHint').textContent=sections.length?tr('Phân đoạn ước lượng · mỗi ô một phách','Estimated sections · one cell per beat'):tr('Phân tích lại để có phân đoạn bài hát','Re-analyze to detect song sections');
  renderDiagrams();updateActive(true);revealCursor();updatePageInfo();
}
function renderDiagrams(){let list=$('diagramList');list.replaceChildren();let labels=new Set(data.cells.map((_,i)=>shape(i)).filter(x=>x!=='N'));for(let l of labels){let b=el('button','diagram');b.append(el('b','',l));let ins=$('instrument').value, p=parse(l);if(ins==='piano'){b.append(pianoSVG(p.notes));b.append(el('small','',p.notes.map(n=>noteName(n)).join(' · ')))}else{let strings=ins==='guitar'?[40,45,50,55,59,64]:[67,60,64,69];let voicing=findVoicing(p,strings);if(voicing){b.append(fretSVG(voicing));b.append(el('small','',voicing.map(n=>n<0?'×':n).join(' ')))}else b.append(el('small','',t('Không có thế bấm gọn')))}b.onclick=()=>{let hear=ins==='piano'?l:transform(l,capo,false);preview(hear,.8)};list.append(b)}}
const NS='http://www.w3.org/2000/svg';function svgEl(name,attrs){let e=document.createElementNS(NS,name);for(let [k,v]of Object.entries(attrs))e.setAttribute(k,v);return e}
// Small vector notation glyphs are independent of installed music fonts.
function restSVG(kind){
  const s=svgEl('svg',{viewBox:'0 0 24 32',class:'rest-symbol','aria-hidden':'true',focusable:'false'});
  if(kind==='eighth'){
    s.append(svgEl('circle',{cx:7.2,cy:8.1,r:3.1,fill:'currentColor'}));
    s.append(svgEl('path',{d:'M 7 10.5 Q 13 15 18 6 L 10.8 28',fill:'none',stroke:'currentColor','stroke-width':2.3,'stroke-linecap':'round','stroke-linejoin':'round'}));
  }else{
    s.append(svgEl('path',{d:'M 9 1 L 17 11 L 10.5 17.5 L 17 24 C 13 21 7 22 7 26 C 7 29 10 30.5 12.5 31 C 5 31 3 27 5 23 C 6 20.5 9 19.5 11 19.5 L 5.5 13 L 12 7.5 Z',fill:'currentColor'}));
  }
  return s;
}
function pianoSVG(notes){let s=svgEl('svg',{viewBox:'0 0 140 65',role:'img','aria-label':'Piano chord'});let white=[0,2,4,5,7,9,11],black=[1,3,6,8,10];white.forEach((n,i)=>s.append(svgEl('rect',{x:i*20+.5,y:2,width:19,height:60,rx:2,fill:notes.includes(n)?'#a9e88b':'#dfe6df',stroke:'#18201e'})));black.forEach(n=>{let j=white.filter(p=>p<n).length;s.append(svgEl('rect',{x:j*20-6,y:2,width:12,height:36,rx:2,fill:notes.includes(n)?'#6cc46a':'#283030',stroke:'#18201e'}))});return s}
const voicingCache=new Map();function findVoicing(p,strings){let key=JSON.stringify([p,strings]);if(voicingCache.has(key))return voicingCache.get(key);let best=null,bestScore=Infinity,opts=strings.map(n=>[-1,...Array.from({length:13},(_,i)=>i).filter(f=>p.notes.includes((n+f)%12))]);function rec(v,i){if(i===strings.length){let played=v.map((f,j)=>f<0?null:strings[j]+f).filter(n=>n!==null),pcs=new Set(played.map(n=>n%12));if(!p.notes.every(n=>pcs.has(n)))return;let pos=v.filter(f=>f>0),min=pos.length?Math.min(...pos):0,max=pos.length?Math.max(...pos):0;if(max-min>4)return;let bass=Math.min(...played)%12;if(p.bass!==null&&bass!==p.bass)return;let holes=v.slice(v.findIndex(f=>f>=0),v.findLastIndex(f=>f>=0)+1).filter(f=>f<0).length;let score=1.5*(max-min)+.65*min+.27*max+v.filter(f=>f<0).length*1.7+holes*1.6+(bass===p.root?0:1.5);if(score<bestScore){bestScore=score;best=v.slice()}return}for(let f of opts[i]){let pos=[...v,f].filter(n=>n>0);if(pos.length&&Math.max(...pos)-Math.min(...pos)>4)continue;rec([...v,f],i+1)}}rec([],0);voicingCache.set(key,best);return best}
function fretSVG(v){let s=svgEl('svg',{viewBox:'0 0 125 100',role:'img','aria-label':'Fret diagram'}),pos=v.filter(n=>n>0),base=pos.length&&Math.max(...pos)>4?Math.min(...pos):1,step=78/(v.length-1);for(let i=0;i<v.length;i++){let x=25+i*step;s.append(svgEl('line',{x1:x,x2:x,y1:16,y2:96,stroke:'var(--fret-line)','stroke-width':1}))}for(let j=0;j<6;j++)s.append(svgEl('line',{x1:25,x2:103,y1:16+j*16,y2:16+j*16,stroke:'var(--fret-line)','stroke-width':j===0&&base===1?3:1}));v.forEach((f,i)=>{let x=25+i*step;if(f>0)s.append(svgEl('circle',{cx:x,cy:24+(f-base)*16,r:5,fill:'var(--fret-dot)'}));else{let t=svgEl('text',{x,y:11,'text-anchor':'middle',fill:'var(--fret-ink)','font-size':11});t.textContent=f===0?'○':'×';s.append(t)}});if(base>1){let t=svgEl('text',{x:3,y:29,fill:'var(--fret-ink)','font-size':10});t.textContent=base+'fr';s.append(t)}return s}
function themeColor(k){return getComputedStyle(document.documentElement).getPropertyValue(k).trim()}
function drawWave(){if(!data)return;paintWaveform($('wave'),data.waveform,audio.currentTime/data.duration,A!==null&&B!==null?[A/data.duration,B/data.duration]:null)}
function findCell(t){let a=0,b=data.cells.length-1;while(a<b){let m=Math.ceil((a+b)/2);if(data.cells[m].start<=t)a=m;else b=m-1}return a}
// Beat cursor changes instantly at the actual cell boundary. Audio is the clock.
function layoutGrid(){
  if(!data)return;
  const grid=$('grid');if(!grid.clientWidth)return;
  const style=getComputedStyle(grid),gap=parseFloat(style.columnGap)||0;
  const totalWidth=grid.clientWidth-(parseFloat(style.paddingLeft)||0)-(parseFloat(style.paddingRight)||0);
  const gutter=sectionNodes.size>0?22:0;
  const width=totalWidth-(gutter?gutter+gap:0);grid.style.setProperty('--section-gutter',gutter+'px');
  const perBar=Math.max(1,data.meter*data.subdivision);
  // A row always contains whole bars; responsive density is based only on width.
  const available=Math.max(1,Math.floor((width+gap)/(perBar*(42+gap))));
  const bars=Math.max(1,Math.min(barsPerRow,available)),cols=perBar*bars;
  const tile=(width-(cols-1)*gap)/cols;
  const height=Math.round(Math.max(gutter?54:44,Math.min(72,tile)));
  const anchor=cellNodes.findIndex(n=>n.offsetTop+n.offsetHeight>grid.scrollTop);
  const oldCols=Number(grid.style.getPropertyValue('--cols'));
  grid.style.setProperty('--cols',cols);grid.style.setProperty('--colsMobile',cols);
  grid.style.setProperty('--cell-height',height+'px');
  grid.style.setProperty('--cell-font',Math.round(Math.max(15,Math.min(23,tile*.38)))+'px');
  const firstBar=data.cells.findIndex(c=>c.downbeat);
  let col=firstBar>0?(perBar-firstBar%perBar)%perBar:0,row=1;
  let section=null,sectionRow=1,lastCellRow=0;const separators=new Set();
  for(let i=0;i<cellNodes.length;i++){
    const head=sectionNodes.get(i);
    if(head){
      if(i>0){
        if(section)section.style.gridRow=sectionRow+' / '+(lastCellRow+1);
        if(col!==0){row++;col=data.cells[i].downbeat?0:col%perBar;}
        // A distinct blank track separates sections; it does not represent a beat.
        separators.add(row);row++;
      }
      section=head;sectionRow=row;head.style.gridColumn='1';
    }
    const cell=cellNodes[i];cell.style.gridRow=String(row);cell.style.gridColumnStart=String(col+1+(gutter?1:0));lastCellRow=row;
    col++;if(col>=cols){row++;col=0;}
  }
  if(section)section.style.gridRow=sectionRow+' / '+(lastCellRow+1);
  grid.style.gridTemplateRows=Array.from({length:lastCellRow},(_,i)=>separators.has(i+1)?'10px':'var(--cell-height)').join(' ');
  if(oldCols>0&&oldCols!==cols&&anchor>=0&&cellNodes[anchor])grid.scrollTop=cellNodes[anchor].offsetTop;

}
function updatePageInfo(){if(!data)return;const c=data.cells[active];if(c)$('gridPosition').textContent=`${active+1} / ${data.cells.length} ${tr('ô','cells')} · ${c.bar>0?tr('Ô nhịp ','Bar ')+c.bar:'Intro'}`;const g=$('grid');$('prevPage').disabled=g.scrollTop<=1;$('nextPage').disabled=g.scrollTop+g.clientHeight>=g.scrollHeight-1;}
function revealCursor(){if(!following||highlighted<0||currentView!=='grid')return;const grid=$('grid'),cur=cellNodes[highlighted];if(!cur||!grid.clientHeight)return;const top=cur.offsetTop,bottom=top+cur.offsetHeight;const viewTop=grid.scrollTop,viewBottom=viewTop+grid.clientHeight;if(top<viewTop-1||bottom>viewBottom+1){grid.scrollTop=Math.max(0,top-(parseFloat(getComputedStyle(grid).paddingTop)||0))}updatePageInfo()}
function updateActive(force=false){if(!data||!data.cells.length)return;const i=findCell(audio.currentTime);if(i===active&&!force)return;active=i;const grid=$('grid');const visual=displayMap[i]??i;if(highlighted!==visual||force){if(highlighted>=0)cellNodes[highlighted]?.classList.remove('active');highlighted=visual;cellNodes[visual]?.classList.add('active');if(!audio.paused)revealCursor();}const c=data.cells[i];$('currentChord').textContent=label(i)==='N'?'—':label(i);$('currentBar').textContent=`${tr("Ô","Bar")} ${c.bar>0?c.bar:'intro'} · ${tr("Phách","Beat")} ${c.beat<0?'—':((c.beat-data.downbeat)%data.meter+data.meter)%data.meter+1}`;renderReadout(i);updatePageInfo()}
function setView(mode){currentView=mode;show('gridView',mode==='grid');show('diagramsView',mode==='diagrams');press('gridTab',mode==='grid');press('diagramsTab',mode==='diagrams');if(mode==='grid'){layoutGrid();revealCursor();updatePageInfo()}}
$('gridTab').onclick=()=>setView('grid');$('diagramsTab').onclick=()=>setView('diagrams');
press('rhythmMarks',rhythmMarks);$('rhythmMarks').onclick=()=>{rhythmMarks=!rhythmMarks;savePref('rhythmMarks',rhythmMarks?'1':'0');press('rhythmMarks',rhythmMarks);renderAll()};
$('barsPerRow').value=String(barsPerRow);$('barsPerRow').onchange=()=>{barsPerRow=Number($('barsPerRow').value);savePref('barsPerRow',barsPerRow);layoutGrid();revealCursor();updatePageInfo()};
function browsePage(dir){following=false;press('follow',false);const g=$('grid');const row=g.firstElementChild?.offsetHeight||48;const gap=Number.parseFloat(getComputedStyle(g).rowGap)||0;const rowStep=row+gap;const count=Math.max(1,Math.floor(g.clientHeight/rowStep)-1);g.scrollTop=Math.max(0,g.scrollTop+dir*count*rowStep);updatePageInfo()}
$('prevPage').onclick=()=>browsePage(-1);$('nextPage').onclick=()=>browsePage(1);$('grid').addEventListener('scroll',updatePageInfo,{passive:true});
function setLibrary(open){document.body.classList.toggle('libraryClosed',!open);$('libraryToggle').setAttribute('aria-expanded',String(open));savePref('libraryOpen',open?'1':'0')}
setLibrary(pref('libraryOpen','1')==='1');$('libraryToggle').onclick=()=>setLibrary(document.body.classList.contains('libraryClosed'));
$('mixToggle').onclick=()=>{const open=$('mixPanel').classList.contains('hidden');show('mixPanel',open);$('mixToggle').setAttribute('aria-expanded',String(open));};
new ResizeObserver(()=>{if(data&&currentView==='grid'){layoutGrid();revealCursor();updatePageInfo()}}).observe($('grid'));
// Use the audio clock each animation frame for the cursor, without redrawing the waveform.
function cursorFrame(){if(data&&!audio.paused)updateActive();requestAnimationFrame(cursorFrame)}requestAnimationFrame(cursorFrame);

const QUALITY_NAMES={'':'Trưởng',m:'Thứ','7':'7 át',maj7:'Trưởng 7',m7:'Thứ 7',sus2:'Treo bậc 2',sus4:'Treo bậc 4',dim:'Giảm',aug:'Tăng',m7b5:'Thứ 7 giáng 5','6':'Trưởng 6',m6:'Thứ 6',mMaj7:'Thứ trưởng 7',dim7:'Giảm 7','5':'Power chord',add9:'Thêm bậc 9',maj9:'Trưởng 9',m9:'Thứ 9','9':'9 át','7sus4':'7 treo bậc 4'};
function renderReadout(i){let l=label(i),original=transform(raw(i),transpose,false),p=parse(l);$('readoutChord').textContent=l==='N'?'—':l;$('readoutMeaning').textContent=p?(t(QUALITY_NAMES[p.q]||p.q))+(p.bass!==null?' · Bass '+noteName(p.bass):''):t('Không có hợp âm');$('readoutNotes').textContent=p?p.notes.map(noteName).join(' · '):'—';$('readoutNotes').title=$('readoutNotes').textContent;$('readoutOriginal').textContent=l!==original?t('Gốc: ')+original+' · '+(t(QUALITY_NAMES[parse(original).q]||'')):t('Theo chế độ đang chọn');$('readoutOriginal').title=$('readoutOriginal').textContent;$('currentChord').title=$('readoutMeaning').textContent;let next=i+1;while(next<data.cells.length&&label(next)===l)next++;$('nextChord').textContent=next<data.cells.length?(label(next)==='N'?'—':label(next)):'—';$('nextWhen').textContent=next<data.cells.length?`${tr("Ô","Bar")} ${data.cells[next].bar>0?data.cells[next].bar:'intro'} · ${fmt(data.cells[next].start)}`:t('Cuối bài');}
function applyTheme(theme){document.documentElement.dataset.theme=theme;$('themeToggle').textContent=theme==='light'?tr('☾ Tối','☾ Dark'):tr('☀ Sáng','☀ Light');$('themeToggle').setAttribute('aria-pressed',String(theme==='light'));savePref('theme',theme);drawWave()}
$('themeToggle').onclick=()=>applyTheme(document.documentElement.dataset.theme==='light'?'dark':'light');
$('notation').value=notation;$('notation').onchange=()=>{notation=$('notation').value;savePref('notation',notation);renderAll()};
$('simplify').value=simple?'triads':'full';

function tick(force=false){if(!data)return;if(loop&&A!==null&&B!==null&&audio.currentTime>=B&&!audio.paused){seek(A)}$('time').textContent=fmt(audio.currentTime);$('seek').value=Math.min(1000,audio.currentTime/data.duration*1000);drawWave();updateActive(force);if(!audio.paused&&ctx){let c=data.cells[active],l=label(active);if(l!==lastGuide){stopGuide();if(Number($('chordVol').value)>0&&l!=='N')guide=makeTone(l,Number($('chordVol').value),0);lastGuide=l}if(c.beat!==lastBeat&&c.beat>=0){lastBeat=c.beat;if(Number($('metroVol').value)>0)click(c.downbeat,Number($('metroVol').value))}}}
function seek(t){if(!data)return;audio.currentTime=Math.max(0,Math.min(t,data.duration-.001));lastGuide='';lastBeat=-1;stopGuide();tick(true);revealCursor()}
function getCtx(){if(!ctx)ctx=new(window.AudioContext||window.webkitAudioContext)();if(ctx.state==='suspended')ctx.resume();return ctx}
function makeTone(l,vol,duration){let c=getCtx(),p=parse(l);if(!p)return null;let nodes=[],now=c.currentTime;let base=60+p.root;let notes=Q[p.q].map(n=>base+n);notes.unshift(36+(p.bass??p.root));for(let n of notes){let o=c.createOscillator(),g=c.createGain();o.type='triangle';o.frequency.value=440*2**((n-69)/12);g.gain.setValueAtTime(0,now);g.gain.linearRampToValueAtTime(vol/notes.length*.32,now+.018);g.gain.exponentialRampToValueAtTime(Math.max(.0001,vol/notes.length*.10),now+.4);o.connect(g).connect(c.destination);o.start();nodes.push({o,g});if(duration){g.gain.setTargetAtTime(.00001,now+duration,.04);o.stop(now+duration+.25)}}return nodes}
function stopGuide(){if(guide&&ctx){let t=ctx.currentTime;for(let {o,g}of guide){g.gain.cancelScheduledValues(t);g.gain.setTargetAtTime(.00001,t,.025);try{o.stop(t+.15)}catch{}}}guide=null}
function preview(l,d=.7){try{makeTone(l,.38,d)}catch(e){toast(e.message)}}function click(strong,vol){let c=getCtx(),o=c.createOscillator(),g=c.createGain(),t=c.currentTime;o.type='sine';o.frequency.value=strong?1200:830;g.gain.setValueAtTime(vol*.17,t);g.gain.exponentialRampToValueAtTime(.0001,t+.055);o.connect(g).connect(c.destination);o.start();o.stop(t+.065)}
async function play(useCount=true){if(!data||counting)return;getCtx();if(useCount&&$('countIn').checked){counting=true;syncMediaToggle();let token=++countToken;for(let i=0;i<data.meter;i++){if(token!==countToken)return;click(i===0,.5);$('play').textContent=String(data.meter-i);await new Promise(r=>setTimeout(r,60000/data.bpm/audio.playbackRate))}if(token!==countToken)return;counting=false}try{await audio.play()}catch(e){toast('Không phát được: '+e.message);$('play').textContent='▶';syncMediaToggle()}}
function syncMediaToggle(){const playing=counting||!audio.paused;const action=playing?tr('Tạm dừng','Pause'):tr('Phát','Play');$('coverPlaybackIcon').textContent=playing?'Ⅱ':'▶';for(const control of [$('coverTile'),audio]){control.title=action;control.setAttribute('aria-label',action);control.setAttribute('aria-pressed',String(playing))}}
function togglePlayback(){if(!data||!song)return;if(counting||!audio.paused)pause();else play()}
function pause(){countToken++;counting=false;audio.pause();stopGuide();lastGuide='';$('play').textContent='▶';syncMediaToggle()}
function openEdit(i){pause();chosen=i;$('editTitle').textContent=tr('Sửa ô ','Edit cell ')+(i+1)+' · '+fmt(data.cells[i].start);$('editInput').value=transform(raw(i),0,false);$('alternatives').replaceChildren();for(let l of data.cells[i].alternatives||[]){let shown=transform(l,0,false);let b=el('button','',shown);b.type='button';b.onclick=()=>$('editInput').value=shown;$('alternatives').append(b)}$('editDialog').showModal()}
async function persist(){let version=++saveVersion;let id=song.id;try{await japi('/api/edit',{songId:id,edits});if(version===saveVersion&&song.id===id)toast(t('Đã lưu bản chỉnh sửa'))}catch(e){toast(t('Lưu thất bại: ')+e.message)}}
function applyEdit(){let v=$('editInput').value.trim().replace('♭','b').replace('♯','#');try{parse(v);if(v!=='N'&&!/^[A-G]/.test(v))throw Error(t('Nhập hợp âm hợp lệ'));undoStack.push({...edits});if(transform(v,0,false)===transform(data.cells[chosen].chord,0,false))delete edits[chosen];else edits[chosen]=v;renderAll();persist();$('editDialog').close()}catch(e){toast(e.message)}}
function download(blob,ext){let a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=escName(song.name)+ext;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),10000)}
function exportRows(){return data.cells.map((c,i)=>({...c,chord:label(i)}))}
async function exportMidi(){if(!data)return;try{let quantize=await askDialog((simple?tr('Xuất hợp âm trưởng/thứ đã rút gọn. Muốn giữ 7/sus/slash, chọn Đầy đủ trước khi xuất.\n\n','Export simplified major/minor chords. To preserve 7/sus/slash chords, choose Full first.\n\n'):tr('Xuất hợp âm đầy đủ.\n\n','Export full chords.\n\n'))+tr('Chọn căn lưới FL Studio hoặc giữ thời gian gốc của audio.','Choose the FL Studio grid or preserve the original audio timing.'),{title:tr('Xuất MIDI','Export MIDI'),ok:tr('Căn lưới FL','FL grid'),alternative:tr('Thời gian gốc','Original timing')});if(quantize===null)return;let r=await api('/api/export/midi',{songId:song.id,edits,transpose,simplify:simple,bass:true,quantize});download(await r.blob(),'-chords.mid');toast(t('Đã xuất MIDI hợp âm + bass'))}catch(e){toast(e.message)}}
function openSettings(){let s=data?{...settings,engine:nextSettings.engine,rhythm_engine:nextSettings.rhythm_engine,bpm:settings.bpm,offset:settings.offset,downbeat:settings.downbeat,meter:data.meter,subdivision:data.subdivision}:nextSettings;$('engineSelect').value=s.engine||'btc';$('settingsDevice').value=nextSettings.device||'auto';$('rhythmEngine').value=s.rhythm_engine||'local';$('manualBpm').value=s.bpm??'';$('manualBpm').placeholder=data?'Auto · '+data.bpm:t('Tự động');$('offset').value=s.offset??'';$('offset').placeholder=data?'Auto · '+data.offset:t('Tự động');$('meter').value=s.meter||4;$('downbeat').value=s.downbeat??'';$('subdivision').value=s.subdivision||1;$('detail').value=s.detail||'extended';$('settingsInfo').textContent=data?tr(`BPM ứng viên: ${data.tempoCandidates.join(' / ')||'—'} BPM. Phách đầu ${data.offset.toFixed(3)}s. Để trống BPM/offset để QM tự dò.`,`Tempo candidates: ${data.tempoCandidates.join(' / ')||'—'} BPM. First beat ${data.offset.toFixed(3)}s. Leave BPM/offset empty for automatic detection.`):t('Grid đều phù hợp remix. Engine ngoài cần cài riêng.');$('settings').showModal();renderEngineGuide();refreshEngines()}
$('settingsForm').addEventListener('submit',async e=>{if(e.submitter?.value!=='apply')return;e.preventDefault();let selected=[$('engineSelect').value,$('rhythmEngine').value];if(selected.some(k=>!['local'].includes(k)&&engineCaps?.[k]!==true)){toast(t('Engine chưa sẵn sàng. Vào Cài đặt để cài hoặc kiểm tra model AI.'));return}let s={engine:$('engineSelect').value,device:$('settingsDevice').value,rhythm_engine:$('rhythmEngine').value,meter:Number($('meter').value),subdivision:Number($('subdivision').value),detail:$('detail').value};if(['btc','chordnet'].includes(s.engine)&&s.device!=='auto'&&!engineCaps?.devices?.[s.engine]?.includes(s.device)){toast(tr('Thiết bị này chưa được kiểm tra cho model.','This device is not verified for this model.'));return;}for(let [key,id]of [['bpm','manualBpm'],['offset','offset'],['downbeat','downbeat']])if($(id).value!=='')s[key]=Number($(id).value);if(song&&Object.keys(edits).length&&!await askDialog(t('Phân tích lại sẽ thay timeline; bản edit cũ được giữ trong backup. Tiếp tục?')))return;settings=s;nextSettings={engine:s.engine,device:s.device,rhythm_engine:s.rhythm_engine,meter:s.meter,subdivision:s.subdivision,detail:s.detail};savePref('analysisDefaults',JSON.stringify(nextSettings));if(typeof syncQuick==='function')syncQuick(true);$('settings').close();if(song){reanalyze(song.id,s)}else toast(t('Đã lưu cấu hình cho bài tiếp theo'))});
$('editForm').addEventListener('submit',e=>{if(e.submitter?.value==='save'){e.preventDefault();applyEdit()}});$('previewEdit').onclick=()=>preview($('editInput').value.trim());$('settingsBtn').onclick=openSettings;$('half').onclick=()=>{$('manualBpm').value=Math.max(35,Number($('manualBpm').value||data?.bpm||120)/2)};$('double').onclick=()=>{$('manualBpm').value=Math.min(250,Number($('manualBpm').value||data?.bpm||120)*2)};$('clearBpm').onclick=()=>{$('manualBpm').value='';$('offset').value='';$('downbeat').value=''};$('usePosition').onclick=()=>{let b=Number($('manualBpm').value||data?.bpm||120);$('offset').value=(audio.currentTime%(60/b)).toFixed(3)};
$('addBtn').onclick=$('emptyAdd').onclick=()=>$('file').click();$('file').onchange=()=>{upload($('file').files[0]);$('file').value=''};$('filter').oninput=renderLibrary;for(let event of ['dragenter','dragover'])$('drop').addEventListener(event,e=>{e.preventDefault();$('drop').classList.add('drag')});$('drop').addEventListener('dragleave',()=>$('drop').classList.remove('drag'));$('drop').addEventListener('drop',e=>{e.preventDefault();$('drop').classList.remove('drag');upload(e.dataTransfer.files[0])});
$('play').onclick=togglePlayback;$('coverTile').onclick=togglePlayback;audio.addEventListener('click',togglePlayback);audio.addEventListener('keydown',e=>{if(e.code==='Space'||e.key==='Enter'){e.preventDefault();e.stopPropagation();if(!e.repeat)togglePlayback()}});audio.addEventListener('play',()=>{syncMediaToggle();$('play').textContent='Ⅱ';lastGuide='';lastBeat=-1;updateActive(true);revealCursor()});audio.addEventListener('pause',()=>{syncMediaToggle();if(!counting)$('play').textContent='▶';stopGuide();lastGuide=''});audio.addEventListener('ended',()=>pause());audio.addEventListener('error',()=>{if(data)toast(t('Không đọc được audio đã lưu'))});$('restart').onclick=()=>seek(0);$('back').onclick=()=>seek(audio.currentTime-5);$('forward').onclick=()=>seek(audio.currentTime+5);$('seek').oninput=e=>seek(Number(e.target.value)/1000*data.duration);$('wave').onclick=e=>{let r=$('wave').getBoundingClientRect();seek((e.clientX-r.left)/r.width*data.duration)};$('speed').onchange=()=>{audio.playbackRate=Number($('speed').value);audio.preservesPitch=true};$('musicVol').oninput=()=>audio.volume=Number($('musicVol').value);$('chordVol').oninput=()=>{lastGuide='';stopGuide();if(Number($('chordVol').value)>0)getCtx()};$('metroVol').oninput=()=>{if(Number($('metroVol').value)>0)getCtx()};$('setA').onclick=()=>{A=audio.currentTime;$('at').textContent=fmt(A);if(B!==null&&A>=B){B=null;$('bt').textContent='—';loop=false;press('loop',false)}drawWave()};$('setB').onclick=()=>{B=audio.currentTime;if(A===null||B<=A){B=null;toast(t('Đặt A trước và B sau A'));return}$('bt').textContent=fmt(B);drawWave()};$('loop').onclick=()=>{if(A===null||B===null){toast(t('Chọn hai mốc A và B trước'));return}loop=!loop;press('loop',loop);if(loop&&(audio.currentTime<A||audio.currentTime>=B))seek(A)};$('follow').onclick=()=>{following=!following;press('follow',following);if(following)revealCursor()};
$('transDown').onclick=()=>{transpose=Math.max(-12,transpose-1);lastGuide='';renderAll()};$('transUp').onclick=()=>{transpose=Math.min(12,transpose+1);lastGuide='';renderAll()};$('capoDown').onclick=()=>{capo=Math.max(0,capo-1);renderAll()};$('capoUp').onclick=()=>{capo=Math.min(12,capo+1);renderAll()};$('simplify').onchange=()=>{simple=$('simplify').value==='triads';savePref('mode',simple?'triads':'full');lastGuide='';renderAll()};$('instrument').onchange=renderDiagrams;$('edit').onclick=()=>{editing=!editing;press('edit',editing);if(editing){pause();toast(t('Nhấn một ô để sửa hợp âm'))}renderAll()};$('undo').onclick=()=>{if(undoStack.length){edits=undoStack.pop();renderAll();persist()}};$('reset').onclick=async()=>{if(Object.keys(edits).length&&await askDialog(t('Trở về kết quả nhận dạng gốc?'))){undoStack.push({...edits});edits={};renderAll();persist()}};$('midi').onclick=exportMidi;$('csv').onclick=()=>{let lines=['start,end,bar,beat,chord,score',...exportRows().map(c=>[c.start,c.end,c.bar??'',c.beat,c.chord,c.confidence??''].join(','))];download(new Blob([lines.join('\n')],{type:'text/csv;charset=utf-8'}),'-chords.csv')};$('json').onclick=()=>download(new Blob([JSON.stringify({...data,cells:exportRows(),transpose,edits},null,2)],{type:'application/json'}),'-chords.json');$('print').onclick=()=>window.print();document.addEventListener('keydown',e=>{if(e.code==='Space'&&data&&!e.defaultPrevented&&!e.repeat&&!e.target.closest('input,button,select,textarea,[contenteditable],video')&&!document.querySelector('dialog[open]')){e.preventDefault();togglePlayback()}});new ResizeObserver(()=>drawWave()).observe($('wave'));let lastFrame=0;function playbackFrame(now){if(data&&!audio.paused&&now-lastFrame>=60){lastFrame=now;tick()}else if(data&&!audio.paused){updateActive()}requestAnimationFrame(playbackFrame)}requestAnimationFrame(playbackFrame);refreshLibrary().catch(e=>toast(e.message));

async function refreshEngines(){engineCaps=null;$('engineStatus').textContent=t('Đang kiểm tra engine…');try{let c=await japi('/api/capabilities');engineCaps=c;let status=$('engineStatus');status.replaceChildren();for(let [k,name] of [['btc','BTC'],['chordnet','ChordNet'],['qm','QM Vamp']]){let ready=['local'].includes(k)||c[k]===true;let row=el('div','statusRow');row.append(el('span','',name),el('span',ready?'readyState':'missingState',ready?'Sẵn sàng':t('Chưa sẵn sàng')));status.append(row)}status.append(el('small','',t('Cài hoặc sửa engine trong Cài đặt ứng dụng; kiểm tra lại sau khi cài.')));}catch(e){$('engineStatus').textContent=t('Không kiểm tra được engine: ')+e.message;}}
$('refreshEngines').onclick=refreshEngines;
const ENGINE_GUIDE={btc:['BTC / Transformer','Primary chord recognition model (large vocabulary).','CPU adapter; Auto uses CPU.'],chordnet:['ChordNet / ChordMini',tr('Model AI bổ sung để so sánh kết quả với BTC.','Alternative AI model for comparison with BTC.'),tr('Tự tải checkpoint chính chủ, cần xác minh trước khi dùng.','Downloads the official checkpoint; verification required.')]};ENGINE_GUIDE.local=ENGINE_GUIDE.btc;
function updateDeviceChoices(id,engine){const sel=$(id),gpu=sel.querySelector('option[value=gpu]'),supported=['chordnet'].includes(engine)&&engineCaps?.devices?.[engine]?.includes('gpu');gpu.disabled=!supported;gpu.textContent=supported?'GPU (CUDA / ROCm)':tr('GPU (chưa xác minh)','GPU (unverified)');if(!supported&&sel.value==='gpu')sel.value='auto';}
function renderEngineGuide(){$('settingsDevice').disabled=false;updateDeviceChoices('settingsDevice',$('engineSelect').value);let [title,use,limit]=ENGINE_GUIDE[$('engineSelect').value]||ENGINE_GUIDE.local;let g=$('engineGuide');g.replaceChildren(el('small','guideKicker',t('KHI NÀO NÊN DÙNG')),el('b','',t(title)),el('p','',t(use)),el('small','',t(limit)));$('rhythmGuide').textContent=$('rhythmEngine').value==='qm'?t('QM Vamp: giữ mốc phách thực tế, phù hợp bài có tempo biến thiên.'):t('Local BPM: ưu tiên remix/EDM/VinaHouse có tempo cố định. Nếu phách lệch, chỉnh BPM và phách đầu thủ công.');}
$('engineSelect').onchange=$('rhythmEngine').onchange=renderEngineGuide;
for(let b of document.querySelectorAll('[data-preset]'))b.onclick=()=>{let p=b.dataset.preset;let pair=p==='remix'?['btc','local','triads']:p==='acoustic'?['btc','qm','extended']:['btc','local','extended'];$('engineSelect').value=pair[0];$('rhythmEngine').value=pair[1];$('detail').value=pair[2];renderEngineGuide()};
applyTheme(pref('theme','light')==='light'?'light':'dark');

