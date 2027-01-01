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
if(![2,4,6,8].includes(barsPerRow))barsPerRow=4;
let displayMode='beat',displayGroups=[],displayMap=[],displayFactor=1,cellNodes=[],sectionNodes=new Map(),loadGeneration=0,scoreData=null,syncOffsetMs=0,layoutKey="",lastLiveChord=null;
// Only the last outstanding seek owns the provisional clock. The browser's
// actual currentTime resumes authority as soon as the seek has settled.
let pendingSeek=null,sliderDragging=false,seekSerial=0,seekTimer=0,seekIntent=false,seekTrace=[];
let rhythmMarks=pref('rhythmMarks','1')==='1';
let nextSettings={engine:'btc',device:'auto',rhythm_engine:'auto',meter:4,subdivision:1,detail:'extended'};try{Object.assign(nextSettings,JSON.parse(pref('analysisDefaults','{}')))}catch{}
let data=null, song=null, library=[], edits={}, undoStack=[], transpose=0,capo=0,simple=pref('mode','triads')!=='full',editing=false,following=true,active=-1,A=null,B=null,loop=false,busy=false,chosen=-1,jobToken=0,settings={engine:'local',meter:4,subdivision:1,detail:'extended'},toastTimer,ctx=null,guide=null,counting=false,countToken=0,lastGuide='',lastBeat=-1,saveVersion=0;
function el(tag,cls,txt){let a=document.createElement(tag);if(cls)a.className=cls;if(txt!==undefined)a.textContent=txt;return a}
function show(id,yes=true){$(id).classList.toggle('hidden',!yes)}function press(id,v){$(id).setAttribute('aria-pressed',String(v))}
function toast(msg){const value=String(msg??'');if(/Cannot read properties of undefined|Cannot read property .* of undefined/i.test(value)){console.error(value);msg=tr('Không thể cập nhật bảng hợp âm. Hãy mở lại bài hoặc phân tích lại.','Could not update the chord grid. Reopen or re-analyze the song.')} $('toast').textContent=msg;show('toast');clearTimeout(toastTimer);toastTimer=setTimeout(()=>show('toast',false),6000)}
function fmt(sec){sec=Math.max(0,Number(sec)||0);if(sec>=3600)return [Math.floor(sec/3600),Math.floor(sec/60)%60,Math.floor(sec%60)].map((n,i)=>i?String(n).padStart(2,'0'):n).join(':');return `${Math.floor(sec/60)}:${String(Math.floor(sec%60)).padStart(2,'0')}`}
function escName(s){return String(s).replace(/[^\p{L}\p{N} ._\-]/gu,'_').slice(0,90)||'chords'}
async function api(path,body,headers={}){let init=body===undefined?{}:{method:'POST',headers:{'X-ChordStudio':'1',...headers},body};if(body!==undefined&&!(body instanceof Blob)){init.headers['Content-Type']='application/json';init.body=JSON.stringify(body)}let r=await fetch(path,init);if(!r.ok){let e;try{e=await r.json()}catch{}throw new Error(e?.error||`HTTP ${r.status}`)}return r}
async function japi(path,body,headers){return (await api(path,body,headers)).json()}
function pc(s){const m=/^([A-G])([#b]?)$/.exec(accidentalText(s));if(!m)return NaN;let b={C:0,D:2,E:4,F:5,G:7,A:9,B:11}[m[1]];return (b+(m[2]==='#'?1:0)-(m[2]==='b'?1:0)+12)%12}
function parse(label){label=accidentalText(label);if(['N','N.C.','X',''].includes(label))return null;let m=/^([A-G][#b]?)([^/]*)(?:\/([A-G][#b]?))?$/.exec(label);if(!m||!(m[2] in Q))throw Error(t('Hợp âm không hỗ trợ: ')+label);let root=pc(m[1]);return {root,q:m[2],bass:m[3]?pc(m[3]):null,notes:Q[m[2]].map(x=>(root+x)%12)}}
function transform(label,shift=0,simplify=simple){let p=parse(label);if(!p)return 'N';let q=simplify?(p.q.startsWith('m')&&!p.q.startsWith('maj')||p.q.startsWith('dim')?'m':''):p.q;let s=noteName(p.root+shift)+q;return s+(!simplify&&p.bass!==null?'/'+noteName(p.bass+shift):'')}
function raw(i){return edits[i]??data.cells[i].chord}function label(i){return transform(raw(i),transpose)}function shape(i){return transform(raw(i),transpose-($('instrument').value==='piano'?0:capo))}
function setBusy(v){busy=v;$('addBtn').disabled=v;$('emptyAdd').disabled=v;$('settingsBtn').disabled=v;if(typeof syncQuick==='function')syncQuick();show('progress',v)}
async function refreshLibrary(){library=await japi('/api/library');renderLibrary()}
function searchText(v){return String(v??'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/gi,'d').toLowerCase().trim()}
// Library keys describe the original recording, independent of the open score.
function libraryKey(m){
  const rawKey=accidentalText(m.key?.name??m.key);
  const match=/^([A-G][#b]?)(?:[ :]*(major|minor|maj|min|m|M))?$/.exec(rawKey);
  if(!match)return '—';
  return SHARP[pc(match[1])]+(['minor','min','m'].includes(match[2])?'m':'');
}
function libraryKeyBadge(m){
  const badge=el('span','libraryKey',libraryKey(m));
  badge.title=tr('Tông gốc ước lượng','Estimated original key')+' · '+(badge.textContent==='—'?tr('Chưa xác định','Unknown'):badge.textContent);
  badge.setAttribute('aria-label',badge.title);
  return badge;
}
function matchingSongs(query){const words=searchText(query).split(/\s+/).filter(Boolean);return library.filter(x=>x.ready&&words.every(w=>searchText([x.name,x.filename,x.artist,x.youtube,x.analysisEngine,libraryKey(x)].filter(Boolean).join(' ')).includes(w)))}
function libraryEngine(m){return typeof m.analysisEngine==='string'&&m.analysisEngine.trim()?m.analysisEngine.split(/\s+\+\s+/)[0].replace(/\s+\((?:CPU|CUDA|ROCM)\)$/i,''):tr('Model không rõ','Unknown model')}
function renderLibrary(){$('library').classList.toggle('filtered',!!$('filter').value.trim());const list=matchingSongs($('filter').value);if(typeof closeLibraryMenu==='function')closeLibraryMenu();$('library').replaceChildren();$('count').textContent=library.filter(x=>x.ready).length;for(const m of list){const row=el('div','librarySongRow'+(m.id===song?.id?' active':'')),b=el('button','songItem'+(m.id===song?.id?' active':'')),i=el('span','songIcon','♫'),text=el('span','songName'),title=el('span','librarySongTitle',m.name),model=el('small','libraryModel',libraryEngine(m));b.type='button';b.dataset.songId=m.id;title.title=m.name;model.title=m.analysisEngine||libraryEngine(m);const details=el('span','songKeyModel');details.append(libraryKeyBadge(m),model);text.append(title,el('small','',`${Math.round(m.bpm)} BPM · ${fmt(m.duration)}`),details);b.append(i,text);b.onclick=()=>{if(!busy)loadSong(m.id).catch(e=>toast(e.message))};const more=el('button','libraryMore');more.append(svgEl('svg',{viewBox:'0 0 20 20',width:18,height:18,'aria-hidden':'true'}));for(const cy of [4,10,16])more.firstChild.append(svgEl('circle',{cx:10,cy,r:1.65,fill:'currentColor'}));more.type='button';more.title=tr('Thao tác bài hát','Song actions');more.setAttribute('aria-label',more.title+': '+m.name);more.setAttribute('aria-expanded','false');more.setAttribute('aria-haspopup','true');more.onclick=e=>{e.stopPropagation();openLibraryMenu(m,more)};row.append(b,more);$('library').append(row)}if(!list.length)$('library').append(el('p','libraryEmpty',library.some(x=>x.ready)?tr('Không tìm thấy bài.','No matching songs.'):tr('Chưa có bài đã phân tích.','No analyzed songs yet.')))}
async function upload(f){if(!f||busy)return;setBusy(true);show('empty',false);pause();$('progressText').textContent=t('Đang đưa file vào thư viện…');$('progressBar').style.width='0%';$('percent').textContent='0%';try{let r=await japi('/api/upload',f,{'X-Filename':encodeURIComponent(f.name),'X-Options':encodeURIComponent(JSON.stringify(nextSettings))});await watchJob(r.jobId,r.songId)}catch(e){toast(e.message);setBusy(false);show('empty',!data)}}
async function watchJob(id,sid){let token=++jobToken;while(token===jobToken){let j=await japi('/api/jobs/'+id);$('progressText').textContent=t(j.message);$('progressBar').style.width=j.progress+'%';$('percent').textContent=j.progress+'%';if(j.state==='done'){await loadSong(sid);await refreshLibrary();setBusy(false);return}if(j.state==='error'){await refreshLibrary();throw Error(j.message||'Analysis failed')}await new Promise(r=>setTimeout(r,500))}}
async function reanalyze(sid,opts){setBusy(true);pause();try{let r=await japi('/api/analyze',{songId:sid,options:opts});await watchJob(r.jobId,sid)}catch(e){toast(e.message);setBusy(false);show('empty',!data)}}
async function loadSong(id){const generation=++loadGeneration;pause();cancelMediaSeek();let r=await japi('/api/song/'+id);if(generation!==loadGeneration)return false;const candidate=r.analysis;validateScore(candidate,r.edits||{});cancelMediaSeek();sliderDragging=false;scoreData=null;cellNodes=[];displayGroups=[];displayMap=[];sectionNodes=new Map();layoutKey="";lastLiveChord=null;song=r.meta;data=candidate;syncOffsetMs=readSyncOffset(song.id);syncOffsetControls();edits=r.edits||{};undoStack=[];transpose=0;capo=0;editing=false;active=-1;highlighted=-1;A=B=null;loop=false;settings={...data.options};audio.classList.toggle('hidden',!song.video);audio.src=(song.video?'/api/video/':'/api/playback/')+id;audio.load();audio.playbackRate=Number($('speed').value);audio.volume=Number($('musicVol').value);$('songTitle').textContent=song.name;$('songMeta').textContent=`${song.filename} · ${fmt(data.duration)} · ${data.meter} ${tr('phách/ô','beats/bar')} · ${data.cells.length} ${tr('ô hợp âm','chord cells')}`;$('playingName').textContent=song.name;$('engine').textContent=data.engine;$('bpm').textContent=Number(data.bpm.toFixed(2));$('duration').textContent=fmt(data.duration)+' · '+data.cells.length+tr(' ô',' cells');$('total').textContent=fmt(data.duration);$('beatQuality').textContent=t('Phách đầu ')+data.offset.toFixed(3)+'s';$('beatQuality').title=(data.warnings||[]).join('\n');$('at').textContent=$('bt').textContent='—';press('loop',false);press('edit',false);$('simplify').value=simple?'triads':'full';show('empty',false);show('workspace');setView('grid');$('grid').scrollTop=0;renderAll();renderLibrary();tick(true);return true}
function validateScore(candidate,changes){
  if(!candidate||!Array.isArray(candidate.cells)||!candidate.cells.length||!Number.isFinite(candidate.duration)||candidate.duration<=0)throw Error(tr('Dữ liệu phân tích không hợp lệ. Hãy phân tích lại.','Invalid analysis. Re-analyze this song.'));
  let prev=-Infinity;for(let i=0;i<candidate.cells.length;i++){const c=candidate.cells[i];if(!Number.isFinite(c.start)||!Number.isFinite(c.end)||c.start<=prev||c.end<=c.start)throw Error(tr('Mốc phách không hợp lệ. Hãy phân tích lại.','Invalid beat timestamps. Re-analyze this song.'));parse(changes[i]??c.chord);prev=c.start;}
}
function keyText(s){const m=/^([A-G][#b]?)\s+(major|minor|maj|min)$/i.exec(accidentalText(s));if(!m)return '—';return noteName(pc(m[1].toUpperCase()[0]+m[1].slice(1))+transpose)+' '+(/^(minor|min)$/i.test(m[2])?'min':'maj');}
function renderAll(){
  if(!data)return;
  $('transValue').textContent=transpose>0?'+'+transpose:transpose;$('capoValue').textContent=capo;
  $('undo').disabled=!undoStack.length;show('transHint',transpose!==0||capo!==0);
  $('key').textContent=keyText(data.key?.name);
  $('relative').textContent=t('Ứng viên: ')+keyText(data.key?.relative);
  $('key').title=(data.key?.method==='audio-chord'?'Audio + chord estimate. ':'')+tr('Giọng ước lượng, không phải độ chính xác đo được.','Estimated key, not measured accuracy.');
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
    const c=data.cells[i],l=label(i),barStart=isScoreBarStart(data.cells,i),changed=l!==prev||barStart||sectionStarts.has(i);
    if(sectionStarts.has(i)){
      const sec=sectionStarts.get(i),head=el('div','section-heading');const kind=String(sec.kind||sec.label||'Part').toLowerCase().split(' ')[0];head.dataset.kind=['intro','verse','chorus','bridge','outro'].includes(kind)?kind:'part';head.append(el('b','',/^(Intro|Outro)$/i.test(sec.label)?sec.label+' 1':sec.label));head.title=sec.label+' · '+fmt(c.start)+' · '+tr('Phân đoạn ước lượng','Estimated section');head.setAttribute('aria-label',head.title);sectionNodes.set(i,head);fragment.append(head);
    }
    if(l!=='N')labels.add(l);
    const low=c.confidence!=null&&c.confidence<.46;
    const b=el('button','cell'+(barStart?' downbeat':'')+(changed&&l!=='N'?' changed':' quiet')+(low?' low':'')+(i in edits?' edited':''));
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
    const section=sectionStarts.get(i),sectionLabel=section?String(section.label||'Part'):'';
    if(section){
      const marker=el('small','section-start-marker',sectionLabel);
      marker.dataset.kind=sectionNodes.get(i).dataset.kind;
      marker.dataset.label=sectionLabel;marker.title=sectionLabel;
      marker.setAttribute('aria-hidden','true');marker.hidden=true;b.append(marker);
      b.title+=' · '+sectionLabel;
    }
    b.setAttribute('aria-label',`${tr('Ô phách','Beat cell')} ${i+1}: ${meaning}${low?' · '+tr('Cần kiểm tra','Review confidence'):''}${endText}${sectionLabel?' · '+sectionLabel:''}`);
    b.dataset.i=i;b.dataset.chord=l;b.dataset.printed=text;b.type='button';b.onclick=()=>{if(editing)openEdit(i);else{seekCell(i);if(!playbackRequested())play(false)}};
    if(b.classList.contains('end-bar'))b.append(el('span','endMark'));
    fragment.append(b);cellNodes.push(b);prev=l;
  }
  grid.append(fragment);scoreData=data;layoutKey="";layoutGrid();$('unique').textContent=labels.size;
  press('rhythmMarks',rhythmMarks);
  const legend=$('rhythmLegend');legend.replaceChildren();
  if(rhythmMarks){
    const rest=el('span','rhythm-key');rest.append(restSVG(data.subdivision===2?'eighth':'quarter'),el('span','',tr('Lặng phần đệm','Accompaniment rest')));
    const end=el('span','rhythm-key');end.append(el('i','end-key'),el('span','',tr('Hết bài','End of track')));
    legend.append(rest,el('span','',tr('Ô trống: giữ','Blank: hold')),end);
  }else legend.append(el('span','',tr('N.C.: không có hợp âm · Ô trống: giữ','N.C.: no chord · Blank: hold')));

  $('songMeta').textContent=`${song?.filename||''} · ${fmt(data.duration)} · ${data.meter} ${tr('phách/ô','beats/bar')} · ${data.cells.length} ${tr('ô hợp âm','chord cells')}`;
  $('duration').textContent=fmt(data.duration)+' · '+data.cells.length+tr(' ô',' cells');
  $('detailBeats').textContent=data.cells.length;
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
function drawWave(){if(!data)return;paintWaveform($('wave'),data.waveform,mediaTime()/data.duration,A!==null&&B!==null?[A/data.duration,B/data.duration]:null)}
function findCell(t){
  // HTML media clocks commonly truncate to microseconds. Treat only the last
  // two microseconds before a boundary as equal, not an audible beat offset.
  const time=(Number(t)||0)+0.000002;let a=0,b=data.cells.length-1;
  while(a<b){const m=Math.ceil((a+b)/2);if(data.cells[m].start<=time)a=m;else b=m-1}return a;
}
// Beat cursor changes instantly at the actual cell boundary. Audio is the clock.
function layoutGrid(){
  if(!data||scoreData!==data||cellNodes.length!==data.cells.length)return;
  const grid=$('grid');if(!grid.clientWidth)return;
  const css=getComputedStyle(grid),gap=parseFloat(css.columnGap)||0;
  const total=grid.clientWidth-(parseFloat(css.paddingLeft)||0)-(parseFloat(css.paddingRight)||0);
  const gutter=sectionNodes.size?Math.min(total*.10,22):0;
  const width=Math.max(1,total-(gutter?gutter+gap:0));
  const perBar=Math.max(1,data.meter*data.subdivision);
  const bars=Math.max(1,Math.min(barsPerRow,Math.floor((width+gap)/(perBar*(32+gap)))));
  const cacheKey=[grid.clientWidth,bars,perBar,gutter,gap].join(':');if(cacheKey===layoutKey)return;layoutKey=cacheKey;
  const plan=planScoreRows(data.cells,[...sectionNodes.keys()].map(startCell=>({startCell})),perBar,bars);
  const tile=(width-(plan.cols-1)*gap)/plan.cols;
  const height=Math.round(Math.max(46,Math.min(66,tile*.94)));
  const oldCols=Number(grid.style.getPropertyValue('--cols'));
  const anchor=cellNodes.findIndex(n=>n.offsetTop+n.offsetHeight>grid.scrollTop);
  grid.style.setProperty('--section-gutter',gutter+'px');
  grid.style.setProperty('--cols',plan.cols);grid.style.setProperty('--colsMobile',plan.cols);
  grid.style.setProperty('--cell-height',height+'px');
  grid.style.setProperty('--cell-font',Math.round(Math.max(11,Math.min(19,tile*.30)))+'px');
  grid.style.gridTemplateRows=`repeat(${plan.rows.length},var(--cell-height))`;
  for(let i=0;i<cellNodes.length;i++){
    const p=plan.positions[i],cell=cellNodes[i];if(!p||!cell)continue;
    cell.style.gridRow=`${p.row+1} / span 1`;
    cell.style.gridColumn=`${p.col+1+(gutter?1:0)} / span 1`;
    cell.classList.toggle('row-first',p.col===0);
    const marker=cell.querySelector('.section-start-marker');
    if(marker){
      const mid=plan.midRowStarts.has(i);
      marker.hidden=!mid;cell.classList.toggle('has-section-marker',mid);
      const full=marker.dataset.label;
      const short=full.replace(/^(Intro|Verse|Chorus|Bridge|Outro|Part)\s*/i,m=>m[0].toUpperCase());
      marker.textContent=tile<64?short:full;
    }
    // Shrink long chord spellings to fit the existing beat, without moving it.
    const longest=Math.max(3,String(cell.dataset.chord||'').length);
    cell.style.setProperty('--name-scale',String(Math.min(1,3.6/longest))); 
  }
  for(const [i,h] of sectionNodes){
    const r=plan.headRows.get(i);
    // Short mid-row sections may have no row-start ribbon. Their exact
    // boundary is still visible on the corresponding source beat.
    h.hidden=!r;h.style.display=r?'':'none';
    if(!r){h.style.gridRow='';h.style.gridColumn='';continue;}
    h.style.gridColumn='1';h.style.gridRow=`${r.first+1} / ${r.last+2}`;h.classList.toggle('short-section',r.first===r.last);
  }
  if(oldCols>0&&oldCols!==plan.cols&&anchor>=0&&cellNodes[anchor])grid.scrollTop=cellNodes[anchor].offsetTop;
}
function updatePageInfo(){if(!data)return;const c=data.cells[active];if(c)$('gridPosition').textContent=`${active+1} / ${data.cells.length} ${tr('ô','cells')} · ${c.bar>0?tr('Ô nhịp ','Bar ')+c.bar:'Intro'}`;const g=$('grid');$('prevPage').disabled=g.scrollTop<=1;$('nextPage').disabled=g.scrollTop+g.clientHeight>=g.scrollHeight-1;}
function revealCursor(){if(!following||highlighted<0||currentView!=='grid')return;const grid=$('grid'),cur=cellNodes[highlighted];if(!cur||!grid.clientHeight)return;const rect=cur.getBoundingClientRect(),viewport=grid.getBoundingClientRect(),top=rect.top-viewport.top+grid.scrollTop-grid.clientTop,bottom=top+rect.height;const viewTop=grid.scrollTop,viewBottom=viewTop+grid.clientHeight;if(top<viewTop-1||bottom>viewBottom+1){grid.scrollTop=Math.max(0,top-(parseFloat(getComputedStyle(grid).paddingTop)||0))}updatePageInfo()}
function clearCursor(node){if(!node)return;node.classList.remove('active');node.removeAttribute('aria-current');}
function updateActive(force=false,position=scoreTime()){
  if(!data||scoreData!==data||!data.cells.length||cellNodes.length!==data.cells.length)return;
  const i=findCell(position),visual=displayMap[i]??i,node=cellNodes[visual];
  if(!node)return;
  if(i===active&&!force&&node.getAttribute('aria-current')==='true')return;
  // Reconcile stale marks on each change, not every animation frame.
  if(highlighted>=0&&cellNodes[highlighted]!==node)clearCursor(cellNodes[highlighted]);
  if(force)for(const old of $('grid').querySelectorAll('.cell.active,.cell[aria-current]'))if(old!==node)clearCursor(old);
  active=i;highlighted=visual;node.classList.add('active');node.setAttribute('aria-current','true');
  // The printed score is immutable during playback; held beats stay blank.
  // The live readout, piano and accessible cell label carry the sounding chord.
  const l=label(i);
  const currentText=l==='N'?'N.C.':l;if($('currentChord').textContent!==currentText)$('currentChord').textContent=currentText;
  const c=data.cells[i];$('currentBar').textContent=`${tr("Ô","Bar")} ${c.bar>0?c.bar:'intro'} · ${tr("Phách","Beat")} ${c.beat<0?'—':(c.beatInBar??(((c.beat-data.downbeat)%data.meter+data.meter)%data.meter+1))}`;
  renderReadout(i);updatePageInfo();if(!audio.paused)revealCursor();
}
function setView(mode){currentView=mode;show('gridView',mode==='grid');show('diagramsView',mode==='diagrams');press('gridTab',mode==='grid');press('diagramsTab',mode==='diagrams');if(mode==='grid'){layoutGrid();revealCursor();updatePageInfo()}}
$('gridTab').onclick=()=>setView('grid');$('diagramsTab').onclick=()=>setView('diagrams');
press('rhythmMarks',rhythmMarks);$('rhythmMarks').onclick=()=>{rhythmMarks=!rhythmMarks;savePref('rhythmMarks',rhythmMarks?'1':'0');press('rhythmMarks',rhythmMarks);renderAll()};
$('barsPerRow').value=String(barsPerRow);$('barsPerRow').onchange=()=>{barsPerRow=Number($('barsPerRow').value);savePref('barsPerRow',barsPerRow);layoutGrid();revealCursor();updatePageInfo()};
function browsePage(dir){following=false;press('follow',false);const g=$('grid');const row=cellNodes[0]?.offsetHeight||48;const gap=Number.parseFloat(getComputedStyle(g).rowGap)||0;const rowStep=row+gap;const count=Math.max(1,Math.floor(g.clientHeight/rowStep)-1);g.scrollTop=Math.max(0,g.scrollTop+dir*count*rowStep);updatePageInfo()}
$('prevPage').onclick=()=>browsePage(-1);$('nextPage').onclick=()=>browsePage(1);$('grid').addEventListener('scroll',updatePageInfo,{passive:true});
let sidebarMotion;
function setLibrary(open, animate=false){
  const panel=document.querySelector('body>.sidebar'), body=document.body;
  const enabled=animate && !matchMedia('(prefers-reduced-motion:reduce)').matches;
  const grid=getComputedStyle(body).display==='grid';
  const width=panel.getBoundingClientRect().width;
  if(sidebarMotion){
    sidebarMotion.cancel();
    panel.classList.remove('railMoving');
    panel.style.removeProperty('--rail-width');
  }
  body.classList.toggle('libraryClosed',!open);
  panel.inert=!open;
  $('libraryToggle').setAttribute('aria-expanded',String(open));
  savePref('libraryOpen',open?'1':'0');
  if(!enabled)return;
  const w=open?panel.getBoundingClientRect().width:width;
  const frames=grid?[{opacity:0,translate:'-22px 0'},{opacity:1,translate:'0 0'}]:
    [{opacity:0,maxHeight:'0px',translate:'0 -10px'},{opacity:1,maxHeight:'200px',translate:'0 0'}];
  const options={duration:240,easing:'cubic-bezier(.22,.75,.28,1)',direction:open?'normal':'reverse'};
  // Keep the rail in the grid until its exit finishes, without delaying the preference.
  panel.classList.add('railMoving');
  panel.style.setProperty('--rail-width',w+'px');
  sidebarMotion=panel.animate(frames,options);
  if(grid){
    const columns=body.animate([{gridTemplateColumns:'0px minmax(0,1fr)'},{gridTemplateColumns:w+'px minmax(0,1fr)'}],options);
    sidebarMotion.oncancel=()=>columns.cancel();
  }
  sidebarMotion.onfinish=()=>{
    panel.classList.remove('railMoving');
    panel.style.removeProperty('--rail-width');
    sidebarMotion=null;
  };
}
setLibrary(pref('libraryOpen','1')==='1');$('libraryToggle').onclick=()=>setLibrary(document.body.classList.contains('libraryClosed'),true);
$('mixToggle').onclick=()=>{const open=$('mixPanel').classList.contains('hidden');show('mixPanel',open);$('mixToggle').setAttribute('aria-expanded',String(open));};
new ResizeObserver(()=>{if(data&&currentView==='grid'){layoutGrid();revealCursor();updatePageInfo()}}).observe($('grid'));
// Use the audio clock each animation frame for the cursor, without redrawing the waveform.
// One playback animation loop below. Seek/pause events update synchronously too.
// Seek transactions use the actual decoder clock after the newest target is ready.
function onMediaPosition(event){
  if(!data||scoreData!==data||!cellNodes.length)return;
  const p=pendingSeek;
  if(p&&p.score===data){
    if(event.type==='loadedmetadata'&&p.waitingMetadata){issueSeek(p);return;}
    if(['seeked','canplay','loadeddata','timeupdate','playing'].includes(event.type))checkSeek(p);
  }
  tick(true);
}
for(const event of ['seeking','seeked','pause','loadedmetadata','loadeddata','canplay','playing','ratechange','ended'])audio.addEventListener(event,onMediaPosition);
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&data&&scoreData===data)tick(true);});
audio.addEventListener('timeupdate',()=>{if(pendingSeek)checkSeek(pendingSeek);if(data&&audio.paused&&cellNodes.length)tick(false)});

const QUALITY_NAMES={'':'Trưởng',m:'Thứ','7':'7 át',maj7:'Trưởng 7',m7:'Thứ 7',sus2:'Treo bậc 2',sus4:'Treo bậc 4',dim:'Giảm',aug:'Tăng',m7b5:'Thứ 7 giáng 5','6':'Trưởng 6',m6:'Thứ 6',mMaj7:'Thứ trưởng 7',dim7:'Giảm 7','5':'Power chord',add9:'Thêm bậc 9',maj9:'Trưởng 9',m9:'Thứ 9','9':'9 át','7sus4':'7 treo bậc 4'};
function animateReadout(node){
  if(!node||typeof node.animate!=='function'||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
  // Cancel only our own transition so fast scrubbing cannot queue animations.
  node._chordAnimation?.cancel();
  node._chordAnimation=node.animate([{opacity:.65,transform:'translateY(2px)'},{opacity:1,transform:'translateY(0)'}],{duration:125,easing:'cubic-bezier(.2,.65,.3,1)'});
}
function liveKeyboard(notes){
  const target=$('livePiano');if(!target)return;
  let keyboard=target.querySelector('svg[data-live-keyboard]');
  if(!keyboard){
    keyboard=svgEl('svg',{viewBox:'0 0 140 66',role:'img','aria-label':'Piano chord','data-live-keyboard':'true'});
    const white=[0,2,4,5,7,9,11];
    white.forEach((n,i)=>keyboard.append(svgEl('rect',{x:i*20+.5,y:2,width:19,height:60,rx:2,'data-note':n,class:'live-key white-key'})));
    [1,3,6,8,10].forEach(n=>{const j=white.filter(p=>p<n).length;keyboard.append(svgEl('rect',{x:j*20-6,y:2,width:12,height:36,rx:2,'data-note':n,class:'live-key black-key'}));});
    target.replaceChildren(keyboard);
  }
  const pressed=new Set(notes.map(n=>(n%12+12)%12));
  for(const key of keyboard.querySelectorAll('[data-note]'))key.classList.toggle('pressed',pressed.has(Number(key.dataset.note)));
  keyboard.setAttribute('aria-label',notes.length?notes.map(noteName).join(' · '):tr('Không có hợp âm','No chord'));
}
function renderReadout(i){
  const l=label(i),original=transform(raw(i),transpose,false),p=parse(l),notes=p?p.notes:[];
  const set=(id,value)=>{const node=$(id);if(node.textContent!==value){node.textContent=value;return true;}return false;};
  set('readoutChord',l==='N'?'—':l);set('readoutMeaning',p?(t(QUALITY_NAMES[p.q]||p.q))+(p.bass!==null?' · Bass '+noteName(p.bass):''):t('Không có hợp âm'));
  const notesChanged=set('readoutNotes',p?notes.map(noteName).join(' · '):'—');$('readoutNotes').title=$('readoutNotes').textContent;
  const signature=l+':'+notation;
  if(signature!==lastLiveChord){
    const previous=lastLiveChord;lastLiveChord=signature;liveKeyboard(notes);
    if(previous!==null){animateReadout($('currentChord'));if(notesChanged)animateReadout($('readoutNotes'));}
  }
  set('readoutOriginal',l!==original?t('Gốc: ')+original+' · '+(t(QUALITY_NAMES[parse(original)?.q]||'')):t('Theo chế độ đang chọn'));$('readoutOriginal').title=$('readoutOriginal').textContent;$('currentChord').title=$('readoutMeaning').textContent;
  let next=i+1;while(next<data.cells.length&&label(next)===l)next++;
  const nextChanged=set('nextChord',next<data.cells.length?(label(next)==='N'?'—':label(next)):'—');
  if(nextChanged)animateReadout($('nextChord'));
  set('nextWhen',next<data.cells.length?tr('Còn ','In ')+Number(((next-i)/(data.subdivision||1)).toFixed(1))+tr(' phách',' beats')+' · '+fmt(data.cells[next].start):t('Cuối bài'));
}
function applyTheme(theme){document.documentElement.dataset.theme=theme;$('themeToggle').textContent=theme==='light'?tr('☾ Tối','☾ Dark'):tr('☀ Sáng','☀ Light');$('themeToggle').setAttribute('aria-pressed',String(theme==='light'));savePref('theme',theme);drawWave()}
$('themeToggle').onclick=()=>applyTheme(document.documentElement.dataset.theme==='light'?'dark':'light');
$('notation').value=notation;$('notation').onchange=()=>{notation=$('notation').value;savePref('notation',notation);renderAll()};
$('simplify').value=simple?'triads':'full';

function mediaTime(){return pendingSeek?.score===data?pendingSeek.target:(Number(audio.currentTime)||0)}
function scoreTime(){return Math.max(0,mediaTime()-syncOffsetMs/1000)}
function readSyncOffset(id){const n=Number(pref('syncOffset.'+id,'0'));return Number.isFinite(n)?Math.max(-1000,Math.min(1000,n)):0}
function syncOffsetControls(){if(!$('syncOffset'))return;$('syncOffset').value=String(syncOffsetMs);$('syncOffset').disabled=!song;$('syncReset').disabled=!song;$('seekDiagnostic').disabled=!song;$('syncOffsetValue').textContent=(syncOffsetMs>0?'+':'')+syncOffsetMs+' ms'}
function setSyncOffset(value){const n=Number(value);if(!song||!Number.isFinite(n))return;syncOffsetMs=Math.round(Math.max(-1000,Math.min(1000,n)));savePref('syncOffset.'+song.id,String(syncOffsetMs));if(pendingSeek)pendingSeek.cell=null;syncOffsetControls();lastGuide='';lastBeat=-1;stopGuide();updateActive(true);revealCursor()}
$('syncOffset').oninput=e=>setSyncOffset(e.target.value);$('syncReset').onclick=()=>setSyncOffset(0);$('seekDiagnostic').onclick=()=>{if(!song)return;const report={version:'2.6.6',mode:song.video?'video':'PCM audio',timelineSource:data?.timelineSource||'legacy',mediaSource:audio.currentSrc?.split('/api/').pop()?.split('/')[0],duration:data?.duration,mediaDuration:Number.isFinite(audio.duration)?audio.duration:null,actual:audio.currentTime,scoreTime:scoreTime(),active,engine:data?.engine,offsetMs:syncOffsetMs,rate:audio.playbackRate,events:seekTrace.filter(x=>x.song===song.id).map(({song,...event})=>event)};download(new Blob([JSON.stringify(report,null,2)],{type:'application/json'}),'-seek-diagnostic.json')};syncOffsetControls();
let lastWavePaint=0;
function tick(force=false,now=performance.now()){
  if(!data||scoreData!==data)return;
  // No loop wrap or accompaniment while the decoder is seeking.
  if(!pendingSeek&&!audio.seeking&&loop&&A!==null&&B!==null&&audio.currentTime>=B&&!audio.paused){seek(A,true);return;}
  const time=mediaTime();updateActive(force,Math.max(0,time-syncOffsetMs/1000));
  if(force||now-lastWavePaint>=33){lastWavePaint=now;const clock=fmt(time);if($('time').textContent!==clock)$('time').textContent=clock;if(!sliderDragging)$('seek').value=Math.min(1000,time/data.duration*1000);drawWave()}
  if(!pendingSeek&&!audio.seeking&&!audio.paused&&ctx&&data.cells[active]){const soundCell=findCell(scoreTime());let c=data.cells[soundCell],l=label(soundCell);if(l!==lastGuide){stopGuide();if(Number($('chordVol').value)>0&&l!=='N')guide=makeTone(l,Number($('chordVol').value),0);lastGuide=l}if(c.beat!==lastBeat&&c.beat>=0){lastBeat=c.beat;if(Number($('metroVol').value)>0)click(c.downbeat,Number($('metroVol').value))}}
}
function traceSeek(phase,p,extra={}){
  seekTrace.push({phase,seq:p.id,song:song?.id,target:p.target,actual:Number(audio.currentTime)||0,ready:audio.readyState,seeking:audio.seeking,offset:syncOffsetMs,requestedCell:p.cell,shownCell:active,video:!!song?.video,at:Date.now(),...extra});
  if(seekTrace.length>80)seekTrace.shift();
}
function cancelMediaSeek(){clearTimeout(seekTimer);seekTimer=0;pendingSeek=null;seekIntent=false;seekSerial++;}
function playbackRequested(){return counting||seekIntent||!audio.paused;}
function clampMediaTarget(t){const end=Number.isFinite(audio.duration)&&audio.duration>0?Math.min(data.duration,audio.duration):data.duration;return Math.max(0,Math.min(t,Math.max(0,end-.001)));}
function seekMatches(p){
  if(p.waitingMetadata||audio.seeking||audio.readyState<2)return false;
  const actual=Number(audio.currentTime);
  if(!Number.isFinite(actual)||Math.abs(actual-p.target)>.025)return false;
  // A click at a beat boundary must land in that beat, not a prior beat
  // reported by a completed request for a different position.
  return p.cell===null||findCell(Math.max(0,actual-syncOffsetMs/1000))===p.cell;
}
function scheduleSeekCheck(p,delay=80){clearTimeout(seekTimer);seekTimer=setTimeout(()=>checkSeek(p),delay);}
function issueSeek(p){
  if(p!==pendingSeek||p.score!==data)return;
  if(audio.readyState<1){p.waitingMetadata=true;scheduleSeekCheck(p,120);return;}
  p.waitingMetadata=false;p.target=clampMediaTarget(p.requested);p.issued=performance.now();p.attempts++;
  traceSeek('issue',p);
  try{audio.currentTime=p.target;}catch(e){traceSeek('exception',p,{message:String(e)});}
  scheduleSeekCheck(p,60);
}
function finishSeek(p,ok){
  if(p!==pendingSeek||p.score!==data)return;
  clearTimeout(seekTimer);seekTimer=0;traceSeek(ok?'settled':'failed',p);pendingSeek=null;
  const resume=seekIntent;seekIntent=false;tick(true);revealCursor();
  if(!ok){toast(tr('Không tua được đến vị trí đã chọn. Hãy thử lại.','Could not seek to the requested position. Try again.'));syncMediaToggle();$('play').textContent='▶';return;}
  if(resume&&!sliderDragging)startMedia(p.score);
  else if(resume)seekIntent=true;
  syncMediaToggle();
}
function checkSeek(p){
  if(p!==pendingSeek||p.score!==data)return;
  if(seekMatches(p)){finishSeek(p,true);return;}
  const now=performance.now();
  if(now-p.created>9000){finishSeek(p,false);return;}
  if(p.waitingMetadata&&audio.readyState>=1){issueSeek(p);return;}
  // Some media backends emit seeked before committing the requested time.
  // Retry the newest target only, never trust a stale completion event.
  if(!p.waitingMetadata&&!audio.seeking&&audio.readyState>=1&&now-p.issued>180&&p.attempts<3){issueSeek(p);return;}
  scheduleSeekCheck(p,80);
}
function setMediaSeek(t,cell=null){
  const resume=playbackRequested();
  countToken++;counting=false;seekIntent=resume;
  // Silence old decoded audio during a seek. The actual media clock, not a
  // wall-clock extrapolation, resumes once the decoder has settled.
  audio.pause();
  const p={id:++seekSerial,score:data,requested:t,target:clampMediaTarget(t),cell,waitingMetadata:audio.readyState<1,created:performance.now(),issued:0,attempts:0};
  pendingSeek=p;traceSeek('request',p);issueSeek(p);syncMediaToggle();
}
function seek(t,internalLoop=false,cell=null){
  if(!data||!Number.isFinite(t))return;
  if(!internalLoop&&loop&&A!==null&&B!==null&&(t<A||t>=B)){loop=false;press('loop',false);}
  setMediaSeek(t,cell);lastGuide='';lastBeat=-1;stopGuide();tick(true);revealCursor();
}
function seekCell(i){
  const c=data?.cells[i];if(!c)return;
  // A small bounded margin covers compressed-frame and timer quantisation;
  // the grid's source boundaries and labels remain untouched.
  const inside=Math.min(.012,(c.end-c.start)/4);
  const wanted=c.start+inside+syncOffsetMs/1000;
  const clamped=clampMediaTarget(wanted);
  seek(wanted,false,findCell(Math.max(0,clamped-syncOffsetMs/1000))===i?i:null);
}
function getCtx(){if(!ctx)ctx=new(window.AudioContext||window.webkitAudioContext)();if(ctx.state==='suspended')ctx.resume();return ctx}
function makeTone(l,vol,duration){let c=getCtx(),p=parse(l);if(!p)return null;let nodes=[],now=c.currentTime;let base=60+p.root;let notes=Q[p.q].map(n=>base+n);notes.unshift(36+(p.bass??p.root));for(let n of notes){let o=c.createOscillator(),g=c.createGain();o.type='triangle';o.frequency.value=440*2**((n-69)/12);g.gain.setValueAtTime(0,now);g.gain.linearRampToValueAtTime(vol/notes.length*.32,now+.018);g.gain.exponentialRampToValueAtTime(Math.max(.0001,vol/notes.length*.10),now+.4);o.connect(g).connect(c.destination);o.start();nodes.push({o,g});if(duration){g.gain.setTargetAtTime(.00001,now+duration,.04);o.stop(now+duration+.25)}}return nodes}
function stopGuide(){if(guide&&ctx){let t=ctx.currentTime;for(let {o,g}of guide){g.gain.cancelScheduledValues(t);g.gain.setTargetAtTime(.00001,t,.025);try{o.stop(t+.15)}catch{}}}guide=null}
function preview(l,d=.7){try{makeTone(l,.38,d)}catch(e){toast(e.message)}}function click(strong,vol){let c=getCtx(),o=c.createOscillator(),g=c.createGain(),t=c.currentTime;o.type='sine';o.frequency.value=strong?1200:830;g.gain.setValueAtTime(vol*.17,t);g.gain.exponentialRampToValueAtTime(.0001,t+.055);o.connect(g).connect(c.destination);o.start();o.stop(t+.065)}
async function startMedia(source){
  if(source!==data||pendingSeek)return;
  const seq=seekSerial;
  try{await audio.play();}catch(e){if(source!==data||seq!==seekSerial||e.name==='AbortError')return;toast(tr('Không phát được: ','Playback failed: ')+e.message);$('play').textContent='▶';syncMediaToggle()}
}
async function play(useCount=true){
  if(!data||counting)return;const source=data;getCtx();
  if(pendingSeek||sliderDragging){seekIntent=true;syncMediaToggle();$('play').textContent='Ⅱ';return;}
  if(useCount&&$('countIn').checked){counting=true;syncMediaToggle();let token=++countToken;for(let i=0;i<data.meter;i++){if(token!==countToken||source!==data)return;click(i===0,.5);$('play').textContent=String(data.meter-i);await new Promise(r=>setTimeout(r,60000/data.bpm/audio.playbackRate))}if(token!==countToken||source!==data)return;counting=false}
  await startMedia(source);
}
function syncMediaToggle(){const playing=playbackRequested();$('videoStage').dataset.playing=String(playing);$('videoStage').dataset.seeking=String(!!pendingSeek);const action=playing?tr('Tạm dừng','Pause'):tr('Phát','Play');$('coverPlaybackIcon').textContent=playing?'Ⅱ':'▶';for(const control of [$('coverTile'),audio]){control.title=action;control.setAttribute('aria-label',action);control.setAttribute('aria-pressed',String(playing))}}
function togglePlayback(){if(!data||!song)return;if(playbackRequested())pause();else play()}
function pause(){countToken++;counting=false;seekIntent=false;audio.pause();stopGuide();lastGuide='';$('play').textContent='▶';syncMediaToggle()}
function openEdit(i){pause();chosen=i;$('editTitle').textContent=tr('Sửa ô ','Edit cell ')+(i+1)+' · '+fmt(data.cells[i].start);$('editInput').value=transform(raw(i),0,false);$('alternatives').replaceChildren();for(let l of data.cells[i].alternatives||[]){let shown=transform(l,0,false);let b=el('button','',shown);b.type='button';b.onclick=()=>$('editInput').value=shown;$('alternatives').append(b)}$('editDialog').showModal()}
async function persist(){let version=++saveVersion;let id=song.id;try{await japi('/api/edit',{songId:id,edits});if(version===saveVersion&&song.id===id)toast(t('Đã lưu bản chỉnh sửa'))}catch(e){toast(t('Lưu thất bại: ')+e.message)}}
function applyEdit(){let v=$('editInput').value.trim().replace('♭','b').replace('♯','#');try{parse(v);if(v!=='N'&&!/^[A-G]/.test(v))throw Error(t('Nhập hợp âm hợp lệ'));undoStack.push({...edits});if(transform(v,0,false)===transform(data.cells[chosen].chord,0,false))delete edits[chosen];else edits[chosen]=v;renderAll();persist();$('editDialog').close()}catch(e){toast(e.message)}}
function download(blob,ext){let a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=escName(song.name)+ext;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),10000)}
function exportRows(){return data.cells.map((c,i)=>({...c,chord:label(i)}))}
async function exportMidi(){if(!data)return;try{let quantize=await askDialog((simple?tr('Xuất hợp âm trưởng/thứ đã rút gọn. Muốn giữ 7/sus/slash, chọn Đầy đủ trước khi xuất.\n\n','Export simplified major/minor chords. To preserve 7/sus/slash chords, choose Full first.\n\n'):tr('Xuất hợp âm đầy đủ.\n\n','Export full chords.\n\n'))+tr('Chọn căn lưới FL Studio hoặc giữ thời gian gốc của audio.','Choose the FL Studio grid or preserve the original audio timing.'),{title:tr('Xuất MIDI','Export MIDI'),ok:tr('Căn lưới FL','FL grid'),alternative:tr('Thời gian gốc','Original timing')});if(quantize===null)return;let r=await api('/api/export/midi',{songId:song.id,edits,transpose,simplify:simple,bass:true,quantize});download(await r.blob(),'-chords.mid');toast(t('Đã xuất MIDI hợp âm + bass'))}catch(e){toast(e.message)}}
function openSettings(){let s=data?{...settings,engine:nextSettings.engine,rhythm_engine:nextSettings.rhythm_engine,bpm:settings.bpm,offset:settings.offset,downbeat:settings.downbeat,meter:data.meter,subdivision:data.subdivision}:nextSettings;$('engineSelect').value=s.engine||'btc';$('settingsDevice').value=nextSettings.device||'auto';$('rhythmEngine').value=s.rhythm_engine||'auto';$('manualBpm').value=s.bpm??'';$('manualBpm').placeholder=data?'Auto · '+data.bpm:t('Tự động');$('offset').value=s.offset??'';$('offset').placeholder=data?'Auto · '+data.offset:t('Tự động');$('meter').value=s.meter||4;$('downbeat').value=s.downbeat??'';$('subdivision').value=s.subdivision||1;$('detail').value=s.detail||'extended';$('settingsInfo').textContent=data?tr(`BPM ứng viên: ${data.tempoCandidates.join(' / ')||'—'} BPM. Phách đầu ${data.offset.toFixed(3)}s. Để trống BPM/offset để QM tự dò.`,`Tempo candidates: ${data.tempoCandidates.join(' / ')||'—'} BPM. First beat ${data.offset.toFixed(3)}s. Leave BPM/offset empty for automatic detection.`):t('Grid đều phù hợp remix. Engine ngoài cần cài riêng.');$('settings').showModal();renderEngineGuide();refreshEngines()}
$('settingsForm').addEventListener('submit',async e=>{if(e.submitter?.value!=='apply')return;e.preventDefault();let selected=[$('engineSelect').value,$('rhythmEngine').value];if(selected.some(k=>!['local','auto'].includes(k)&&engineCaps?.[k]!==true)){toast(t('Engine chưa sẵn sàng. Vào Cài đặt để cài hoặc kiểm tra model AI.'));return}let s={engine:$('engineSelect').value,device:$('settingsDevice').value,rhythm_engine:$('rhythmEngine').value,meter:Number($('meter').value),subdivision:Number($('subdivision').value),detail:$('detail').value};if(['btc','chordnet'].includes(s.engine)&&s.device!=='auto'&&!engineCaps?.devices?.[s.engine]?.includes(s.device)){toast(tr('Thiết bị này chưa được kiểm tra cho model.','This device is not verified for this model.'));return;}for(let [key,id]of [['bpm','manualBpm'],['offset','offset'],['downbeat','downbeat']])if($(id).value!=='')s[key]=Number($(id).value);if(song&&Object.keys(edits).length&&!await askDialog(t('Phân tích lại sẽ thay timeline; bản edit cũ được giữ trong backup. Tiếp tục?')))return;settings=s;nextSettings={engine:s.engine,device:s.device,rhythm_engine:s.rhythm_engine,meter:s.meter,subdivision:s.subdivision,detail:s.detail};savePref('analysisDefaults',JSON.stringify(nextSettings));if(typeof syncQuick==='function')syncQuick(true);$('settings').close();if(song){reanalyze(song.id,s)}else toast(t('Đã lưu cấu hình cho bài tiếp theo'))});
$('editForm').addEventListener('submit',e=>{if(e.submitter?.value==='save'){e.preventDefault();applyEdit()}});$('previewEdit').onclick=()=>preview($('editInput').value.trim());$('settingsBtn').onclick=openSettings;$('half').onclick=()=>{$('manualBpm').value=Math.max(35,Number($('manualBpm').value||data?.bpm||120)/2)};$('double').onclick=()=>{$('manualBpm').value=Math.min(250,Number($('manualBpm').value||data?.bpm||120)*2)};$('clearBpm').onclick=()=>{$('manualBpm').value='';$('offset').value='';$('downbeat').value=''};$('usePosition').onclick=()=>{let b=Number($('manualBpm').value||data?.bpm||120);$('offset').value=(audio.currentTime%(60/b)).toFixed(3)};
$('addBtn').onclick=$('emptyAdd').onclick=()=>chooseLocalMedia($('file'),upload);$('file').onchange=()=>{upload($('file').files[0]);$('file').value=''};$('filter').oninput=renderLibrary;for(let event of ['dragenter','dragover'])$('drop').addEventListener(event,e=>{e.preventDefault();$('drop').classList.add('drag')});$('drop').addEventListener('dragleave',()=>$('drop').classList.remove('drag'));$('drop').addEventListener('drop',e=>{e.preventDefault();$('drop').classList.remove('drag');upload(e.dataTransfer.files[0])});
$('play').onclick=togglePlayback;$('coverTile').onclick=togglePlayback;audio.addEventListener('click',()=>{togglePlayback();flashVideoFeedback()});audio.addEventListener('keydown',e=>{if(e.code==='Space'||e.key==='Enter'){e.preventDefault();e.stopPropagation();if(!e.repeat){togglePlayback();flashVideoFeedback()}}});audio.addEventListener('play',()=>{syncMediaToggle();$('play').textContent='Ⅱ';lastGuide='';lastBeat=-1;updateActive(true);revealCursor()});audio.addEventListener('pause',()=>{syncMediaToggle();if(!playbackRequested())$('play').textContent='▶';stopGuide();lastGuide=''});audio.addEventListener('ended',()=>pause());audio.addEventListener('error',()=>{cancelMediaSeek();sliderDragging=false;if(data){tick(true);toast(t('Không đọc được audio đã lưu'))}});$('restart').onclick=()=>seek(0);$('back').onclick=()=>seek(mediaTime()-5);$('forward').onclick=()=>seek(mediaTime()+5);$('seek').oninput=e=>{if(data)seek(Number(e.target.value)/1000*data.duration)};$('seek').addEventListener('pointerdown',()=>sliderDragging=true);const endSlider=()=>{if(sliderDragging){sliderDragging=false;if(data){if(pendingSeek)checkSeek(pendingSeek);else if(seekIntent){seekIntent=false;startMedia(data)}tick(true)}}};document.addEventListener('pointerup',endSlider,true);document.addEventListener('pointercancel',endSlider,true);window.addEventListener('blur',endSlider);$('wave').onclick=e=>{let r=$('wave').getBoundingClientRect();seek((e.clientX-r.left)/r.width*data.duration)};$('speed').onchange=()=>{audio.playbackRate=Number($('speed').value);audio.preservesPitch=true};$('musicVol').oninput=()=>audio.volume=Number($('musicVol').value);$('chordVol').oninput=()=>{lastGuide='';stopGuide();if(Number($('chordVol').value)>0)getCtx()};$('metroVol').oninput=()=>{if(Number($('metroVol').value)>0)getCtx()};$('setA').onclick=()=>{A=audio.currentTime;$('at').textContent=fmt(A);if(B!==null&&A>=B){B=null;$('bt').textContent='—';loop=false;press('loop',false)}drawWave()};$('setB').onclick=()=>{B=audio.currentTime;if(A===null||B<=A){B=null;toast(t('Đặt A trước và B sau A'));return}$('bt').textContent=fmt(B);drawWave()};$('loop').onclick=()=>{if(A===null||B===null){toast(t('Chọn hai mốc A và B trước'));return}loop=!loop;press('loop',loop);if(loop&&(mediaTime()<A||mediaTime()>=B))seek(A,true)};$('follow').onclick=()=>{following=!following;press('follow',following);if(following)revealCursor()};
$('transDown').onclick=()=>{transpose=Math.max(-12,transpose-1);lastGuide='';renderAll()};$('transUp').onclick=()=>{transpose=Math.min(12,transpose+1);lastGuide='';renderAll()};$('capoDown').onclick=()=>{capo=Math.max(0,capo-1);renderAll()};$('capoUp').onclick=()=>{capo=Math.min(12,capo+1);renderAll()};$('simplify').onchange=()=>{simple=$('simplify').value==='triads';savePref('mode',simple?'triads':'full');lastGuide='';renderAll()};$('instrument').onchange=renderDiagrams;$('edit').onclick=()=>{editing=!editing;press('edit',editing);if(editing){pause();toast(t('Nhấn một ô để sửa hợp âm'))}renderAll()};$('undo').onclick=()=>{if(undoStack.length){edits=undoStack.pop();renderAll();persist()}};$('reset').onclick=async()=>{if(Object.keys(edits).length&&await askDialog(t('Trở về kết quả nhận dạng gốc?'))){undoStack.push({...edits});edits={};renderAll();persist()}};$('midi').onclick=exportMidi;$('csv').onclick=()=>{let lines=['start,end,bar,beat,chord,score',...exportRows().map(c=>[c.start,c.end,c.bar??'',c.beat,c.chord,c.confidence??''].join(','))];download(new Blob([lines.join('\n')],{type:'text/csv;charset=utf-8'}),'-chords.csv')};$('json').onclick=()=>download(new Blob([JSON.stringify({...data,cells:exportRows(),transpose,edits},null,2)],{type:'application/json'}),'-chords.json');$('print').onclick=()=>window.print();document.addEventListener('keydown',e=>{if(e.code==='Space'&&data&&!document.body.classList.contains('soundOpen')&&!e.defaultPrevented&&!e.repeat&&!e.target.closest('input,button,select,textarea,[contenteditable],video')&&!document.querySelector('dialog[open]')){e.preventDefault();togglePlayback()}});new ResizeObserver(()=>drawWave()).observe($('wave'));function playbackFrame(now){if(data&&(pendingSeek||!audio.paused))tick(false,now);requestAnimationFrame(playbackFrame)}requestAnimationFrame(playbackFrame);refreshLibrary().catch(e=>toast(e.message));

async function refreshEngines(){engineCaps=null;$('engineStatus').textContent=t('Đang kiểm tra engine…');try{let c=await japi('/api/capabilities');engineCaps=c;let status=$('engineStatus');status.replaceChildren();for(let [k,name] of [['btc','BTC'],['chordnet','ChordNet'],['lv-chordia','LV-Chordia'],['qm','QM Vamp'],['beat','Beat This! final0'],['casm','Beat This! + CASM']]){let ready=['local'].includes(k)||c[k]===true;let row=el('div','statusRow');row.append(el('span','',name),el('span',ready?'readyState':'missingState',ready?'Sẵn sàng':t('Chưa sẵn sàng')));status.append(row)}status.append(el('small','',t('Cài hoặc sửa engine trong Cài đặt ứng dụng; kiểm tra lại sau khi cài.')));}catch(e){$('engineStatus').textContent=t('Không kiểm tra được engine: ')+e.message;}}
$('refreshEngines').onclick=refreshEngines;
function updateDeviceChoices(id,engine){const sel=$(id),gpu=sel.querySelector('option[value=gpu]'),supported=['chordnet','lv-chordia'].includes(engine)&&engineCaps?.devices?.[engine]?.includes('gpu');gpu.disabled=!supported;gpu.textContent=supported?'GPU (CUDA / ROCm)':tr('GPU (chưa xác minh)','GPU (unverified)');if(!supported&&sel.value==='gpu')sel.value='auto';}
function renderEngineGuide(){$('settingsDevice').disabled=false;updateDeviceChoices('settingsDevice',$('engineSelect').value);let [title,use,limit]=ENGINE_GUIDE[$('engineSelect').value]||ENGINE_GUIDE.local;let g=$('engineGuide');g.replaceChildren(el('small','guideKicker',t('KHI NÀO NÊN DÙNG')),el('b','',t(title)),el('p','',t(use)),el('small','',t(limit)));$('rhythmGuide').textContent=rhythmGuideText($('rhythmEngine').value);}
$('engineSelect').onchange=$('rhythmEngine').onchange=renderEngineGuide;
for(let b of document.querySelectorAll('[data-preset]'))b.onclick=()=>{let p=b.dataset.preset;let pair=p==='remix'?['btc','local','triads']:['btc','auto','extended'];$('engineSelect').value=pair[0];$('rhythmEngine').value=pair[1];$('detail').value=pair[2];renderEngineGuide()};
applyTheme(pref('theme','dark')==='light'?'light':'dark');


// Keep one playback clock; the overlay never intercepts video clicks.
let videoFeedbackTimer=0;
function flashVideoFeedback(){const stage=$('videoStage');stage.classList.add('videoFeedback');clearTimeout(videoFeedbackTimer);videoFeedbackTimer=setTimeout(()=>stage.classList.remove('videoFeedback'),850)}
audio.addEventListener('loadedmetadata',()=>{const stage=$('videoStage');const ratio=audio.videoWidth&&audio.videoHeight?audio.videoWidth/audio.videoHeight:16/9;stage.style.setProperty('--video-ratio',String(Math.max(1,Math.min(2.4,ratio))))});
$('videoExpand').addEventListener('click',async e=>{e.stopPropagation();const stage=$('videoStage');try{if(document.fullscreenElement===stage)await document.exitFullscreen();else if(stage.classList.contains('videoLarge'))stage.classList.remove('videoLarge');else if(stage.requestFullscreen)await stage.requestFullscreen();else stage.classList.toggle('videoLarge')}catch{stage.classList.toggle('videoLarge')}});
document.addEventListener('fullscreenchange',()=>{const expanded=document.fullscreenElement===$('videoStage');$('videoExpand').title=expanded?tr('Thoát toàn màn hình','Exit fullscreen'):tr('Toàn màn hình','Fullscreen');$('videoExpand').setAttribute('aria-label',$('videoExpand').title)});
document.addEventListener('keydown',e=>{if(e.key==='Escape')$('videoStage').classList.remove('videoLarge')});
