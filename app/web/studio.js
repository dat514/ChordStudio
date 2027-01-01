'use strict';
// V2.3: independent display cadence, task visibility, music theory catalog and media workflows.
(()=>{
const translate={
 'Nhịp hiển thị':'Display pulse','Tự nhiên (~0,5 giây)':'Natural (~0.5 s)','Từng phách gốc':'Every original beat','Ô trống = giữ hợp âm trước. Nhịp tự nhiên có thể bỏ qua ô giữ; MIDI không đổi.':'Blank cells hold the previous chord. Natural pulse may skip held cells; MIDI is unchanged.','Tìm trên YouTube':'Search YouTube','Tên bài hoặc link…':'Song title or link…','Hợp âm trong bài':'Chords in this song','Lưu MP3…':'Save MP3…','Tra cứu hợp âm độc lập với bài nhạc đang mở.':'Explore chords independently of the current song.','Về phân tích':'Back to analysis','Tìm C#m7, F#sus4, G13…':'Search C#m7, F#sus4, G13…','YouTube & dung lượng':'YouTube & storage','Cài công cụ YouTube khi cần. Chỉ tải video bạn có quyền lưu.':'Install the optional YouTube helper. Only download videos you are authorized to save.','Cài / cập nhật YouTube':'Install / update YouTube helper','Quản lý dữ liệu nhạc':'Manage music storage','Cần bạn xác nhận':'Your confirmation is needed','Đọc câu hỏi và chỉ đồng ý nếu bạn tin cậy nguồn cài đặt.':'Read the question and agree only if you trust the installation source.','Không':'No','Đồng ý':'Yes','Tiếp tục':'Continue','Thêm bài & phân tích':'Add & analyze song','Tôi có quyền tải và lưu video này.':'I am authorized to download and save this video.','Bắt đầu phân tích':'Start analysis','Tìm video YouTube':'Find YouTube videos','Tìm theo tên hoặc dán link video. Kết quả tối đa 60 video; không hỗ trợ video bị hạn chế.':'Search by title or paste a video link. Up to 60 results; restricted videos are not supported.','Tìm kiếm':'Search','Xem thêm':'Show more','Lưu MP3 ra thư mục riêng':'Save MP3 to a separate folder','File đã xuất không bị xóa khi dọn dữ liệu trong app.':'Exported files are not deleted when app data is cleaned.','Lưu MP3':'Save MP3','Chỉ xóa bản sao do ChordStudio quản lý. File MP3 đã xuất ngoài thư mục dữ liệu không bị ảnh hưởng.':'Only remove copies managed by ChordStudio. MP3s exported outside its data folder are unaffected.','Chọn tất cả':'Select all','Xóa MP4 cache':'Remove MP4 cache','Xóa bài đã chọn':'Delete selected songs'};
Object.assign(MESSAGES,translate,{
 'Tìm bài hát':'Find songs','Tìm bài hát / YouTube':'Find songs / YouTube','ĐÃ PHÂN TÍCH':'ANALYZED SONGS','Tìm bài đã phân tích':'Find analyzed songs','Tìm bài đã phân tích…':'Find analyzed songs…','Cài engine':'Install','Cài đặt engine':'Engine setup','Nhập tên bài hoặc dán link YouTube. Tìm bài đã phân tích trên máy hoặc tìm video trực tuyến.':'Enter a title or paste a YouTube link. Find analyzed songs on this device or search online.','Tên bài, nghệ sĩ hoặc link YouTube…':'Title, artist or YouTube link…','Đã phân tích trên máy':'Analyzed on this device','Tìm hợp âm, ví dụ C#, Am, G7…':'Find chords, e.g. C#, Am, G7…','Tự động nhận diện':'Automatic detection','Đơn âm + đa âm · CPU':'Mono + polyphonic · CPU'});translateUI();
const listen=(id,fn)=>$(id).onclick=fn;
const mb=n=>{n=Number(n)||0;return n>=1073741824?(n/1073741824).toFixed(2)+' GB':(n/1048576).toFixed(n>10485760?1:2)+' MB'};
$('displayMode').value=displayMode;$('displayMode').onchange=()=>{displayMode=$('displayMode').value;savePref('displayMode',displayMode);renderAll()};
// Native media time remains the source of truth. Cursor redraw is instant, never eased.
const fillRange=el=>{const a=Number(el.min||0),b=Number(el.max||100);el.style.setProperty('--fill',100*(Number(el.value)-a)/Math.max(.001,b-a)+'%')};
for(const range of document.querySelectorAll('input[type=range]')){fillRange(range);range.addEventListener('input',()=>fillRange(range))}
const oldTick=tick;tick=function(force=false){oldTick(force);fillRange($('seek'))};
const oldFill=fillDetail;fillDetail=function(){oldFill();if(song){$('mediaSize').textContent=song.bytes?tr('File nhạc: ','Music file: ')+mb(song.bytes):'';$('saveMP3').disabled=!song.ready}};
// Replace symbolic nav decorations with small consistent vector icons.
const icons={navAnalysis:'M3 12h2m3-6v12m4-15v18m4-13v8m4-4h1',navPractice:'M8 5v14l11-7z',navChords:'M12 5v15M12 5C8 3 4 3 2 5v15c3-2 7-2 10 0 3-2 7-2 10 0V5c-3-2-7-2-10 0z',navTools:'M4 7h16M7 4v6m10-6v6M4 17h16M10 14v6',desktopSettings:'M12 3v3m0 12v3M3 12h3m12 0h3M5.6 5.6l2.1 2.1m8.6 8.6 2.1 2.1M5.6 18.4l2.1-2.1m8.6-8.6 2.1-2.1M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0z'};
for(const [id,d] of Object.entries(icons)){const btn=$(id),span=btn.querySelector('[data-i18n]');if(span){const orig=span.dataset.i18n;const clean=orig.replace(/^\S+ /,'');const en=(MESSAGES[orig]||clean).replace(/^[◉▷▤◫⚙]\s*/,'');MESSAGES[clean]=en;span.dataset.i18n=clean;span.textContent=t(clean)}const svg=svgEl('svg',{viewBox:'0 0 24 24',width:16,height:16,fill:'none',stroke:'currentColor','stroke-width':1.65,'stroke-linecap':'round','stroke-linejoin':'round','aria-hidden':'true'});svg.append(svgEl('path',{d}));btn.prepend(svg)}
// Never hide an installation question in a long log. Continue polling if Settings is closed.
let promptKey='',taskSnapshot=null,answering=false;
let lastCompletion='';const oldApply=applyTask;applyTask=function(task){oldApply(task);if(task?.id&&['done','error'].includes(task.state)&&lastCompletion!==task.id){lastCompletion=task.id;refreshEngines().catch(console.error);document.dispatchEvent(new Event('cs-engines-changed'));toast(task.state==='done'?tr('Đã hoàn tất tác vụ engine.','Engine task complete.'):tr('Tác vụ engine lỗi — xem log trong Cài đặt.','Engine task failed — see Settings log.'));}if(!task)return;taskSnapshot=task;const running=task.state==='running',prompt=running&&task.prompt,p=task.progress,indicator=$('taskIndicator');show('taskIndicator',running);indicator.classList.toggle('pending',!!prompt);const phases={download:tr('Đang tải','Downloading'),cached:tr('Dùng cache','Using cache'),prepare:tr('Chuẩn bị','Preparing'),install:tr('Đang cài','Installing'),extract:tr('Giải nén','Extracting'),verify:tr('Kiểm tra model','Verifying model'),blocked:tr('Thiếu checkpoint','Missing checkpoints')};const phase=prompt?tr('Chờ xác nhận','Awaiting confirmation'):(phases[p?.phase]||tr('Đang xử lý','Working'));const pct=!prompt&&p?.phase==='download'&&p.total>0?Math.max(0,Math.min(100,100*p.done/p.total)):null;indicator.textContent=running?phase+(pct!==null?' '+Math.floor(pct)+'%':''):'';show('taskProgressBox',running);if(running){$('taskProgressFile').textContent=phase+' · '+(p?.file||task.action||'');$('taskProgressPct').textContent=pct!==null?Math.floor(pct)+'%':'';const meter=$('taskProgressMeter');meter.hidden=p?.phase!=='download'||!!prompt;if(pct!==null)meter.value=pct;else meter.removeAttribute('value');$('taskProgressText').textContent=p?.phase==='download'?(p.total?mb(p.done)+' / '+mb(p.total):p.done?mb(p.done):tr('Đang lấy kích thước file…','Getting file size…'))+(p.speed?' · '+mb(p.speed)+'/s':'')+tr(' · Theo từng file',' · Per file'):(p?.phase==='verify'?tr('Inference model, khong tai file.','Running inference, not downloading.')+(p.elapsed!=null?' '+p.elapsed+'s':''):tr('Xem log để biết chi tiết.','See log for details.'));}if(prompt){const key=task.id+':'+task.prompt+':'+(task.question||task.log?.slice(-180));if(promptKey!==key&&!answering){promptKey=key;$('promptQuestion').textContent=task.question||task.log?.trim().split('\n').at(-1)||tr('Xác nhận thao tác trong log.','Confirm the action in the log.');show('promptYes',prompt==='yesno');show('promptNo',prompt==='yesno');show('promptEnter',prompt==='enter');if(!$('taskPrompt').open)$('taskPrompt').showModal()}}else{promptKey='';if($('taskPrompt').open)$('taskPrompt').close()}};
async function answer(value){if(answering)return;answering=true;for(const id of ['promptYes','promptNo','promptEnter'])$(id).disabled=true;try{await japi('/api/desktop/input',{id:taskSnapshot.id,value});$('taskPrompt').close();toast(t('Đã gửi phản hồi.'))}catch(e){toast(e.message);$('promptQuestion').textContent=e.message}finally{answering=false;for(const id of ['promptYes','promptNo','promptEnter'])$(id).disabled=false}}
listen('promptYes',()=>answer('y'));listen('promptNo',()=>answer('n'));listen('promptEnter',()=>answer(''));$('taskPrompt').addEventListener('cancel',e=>e.preventDefault());listen('taskIndicator',async()=>{if(!$('manageDialog').open)$('manageDialog').showModal();await pollTask();if(typeof selectSettingsTab==='function')selectSettingsTab('engine');const log=$('taskLog').closest('details');if(log)log.open=true;$('manageDialog').scrollTop=0;});
// Override original polling, which used to stop when Settings closed. A single periodic loop.
clearTimeout(taskPoll);pollTask=async()=>{try{const task=await japi('/api/desktop/task');applyTask(task)}catch(e){if($('manageDialog').open)$('taskState').textContent=t('Mất kết nối')}};
let polling=false;setInterval(async()=>{if(polling||(!maintenanceBusy&&!$('manageDialog').open))return;polling=true;try{await pollTask()}finally{polling=false}},700);
pollTask();
const baseBegin=beginTask;beginTask=async function(action,engine){if(engine==='youtube'&&action==='install'){try{const task=await japi('/api/desktop/action',{action,engine});applyTask(task);await pollTask()}catch(e){toast(e.message)}return}return baseBegin(action,engine)};
// Add-song dialog: explain the selected engine and check availability before import.
let pendingImport=null;const baseUpload=upload;
function setImportOptions(){for(const [id,names]of [['importChord',CHORD_NAMES],['importRhythm',BEAT_NAMES]])for(const o of $(id).options)o.textContent=names[o.value]+(!['local','auto'].includes(o.value)&&engineCaps?.[o.value]!==true?' · '+t('Engine chưa cài'):'');$('importChord').value=nextSettings.engine;$('importDevice').value=nextSettings.device||'auto';$('importRhythm').value=nextSettings.rhythm_engine;renderImportGuide()}
function renderImportGuide(){let chord=$('importChord').value,rhythm=$('importRhythm').value;const [title,use,limit]=ENGINE_GUIDE[chord]||ENGINE_GUIDE.btc,r=$('importGuide');r.replaceChildren(el('b','',CHORD_NAMES[chord]+' · '+t(title)),el('p','',t(use)),el('small','',t(limit)),el('p','',rhythmGuideText(rhythm)));$('qualityImport').textContent=qualityMessage(engineCaps);$('importDevice').disabled=false;updateDeviceChoices('importDevice',chord);const missing=[chord,rhythm].some(k=>!['local','auto'].includes(k)&&engineCaps?.[k]!==true);$('importSetup').classList.toggle('hidden',!missing);const deviceMissing=['btc','chordnet'].includes(chord)&&$('importDevice').value!=='auto'&&!engineCaps?.devices?.[chord]?.includes($('importDevice').value);if(deviceMissing)r.append(el('small','',tr('Thiết bị này chưa được kiểm tra. Chọn Auto hoặc kiểm tra trong Settings.','This device is unverified. Select Auto or verify in Settings.')));$('startImport').disabled=(pendingImport?.kind==='youtube'&&!$('authorizedVideo').checked)||missing||deviceMissing}
async function openImport(item){if(busy)return;pendingImport=item;try{engineCaps=await japi('/api/capabilities')}catch{};$('importName').textContent=item.name;show('youtubeRights',item.kind==='youtube');$('authorizedVideo').checked=false;setImportOptions();if(!$('importDialog').open)$('importDialog').showModal()}
upload=async f=>{if(f&&!busy)await openImport({kind:'file',file:f,name:f.name})};
$('importDevice').onchange=$('importChord').onchange=$('importRhythm').onchange=$('authorizedVideo').onchange=renderImportGuide;
for(const b of document.querySelectorAll('[data-import-preset]'))b.onclick=()=>{const k=b.dataset.importPreset;$('importChord').value=engineCaps?.btc||!engineCaps?.chordnet?'btc':'chordnet';$('importDevice').value='auto';$('importRhythm').value=k==='remix'?'local':'auto';renderImportGuide()};
listen('importSetup',()=>{$('importDialog').close();openEngineSetup(false)});listen('cancelImport',()=>{$('importDialog').close();pendingImport=null});$('importDialog').addEventListener('cancel',()=>{pendingImport=null});
listen('startImport',async()=>{if(!pendingImport)return;let item=pendingImport,opts={...nextSettings,engine:$('importChord').value,device:$('importDevice').value,rhythm_engine:$('importRhythm').value};if(!await enginesUsable(opts))return;nextSettings=normalizeDefaults(opts);syncQuick(true);pendingImport=null;$('importDialog').close();if(item.kind==='file'){await baseUpload(item.file);return}if(!$('authorizedVideo').checked)return;setBusy(true);pause();show('empty',false);$('progressText').textContent=tr('Đang tải video…','Downloading video…');$('progressBar').style.width='0%';$('percent').textContent='0%';try{const r=await japi('/api/youtube/import',{id:item.id,options:nextSettings,authorized:true});await watchJob(r.jobId,r.songId)}catch(e){toast(e.message);setBusy(false);show('empty',!data)}});
// Local YouTube helper. Search never downloads; explicitly select an authorized video.
let ytLimit=20,ytLast='',ytToken=0;
function playlistInfo(text){try{const u=new URL(text.trim());if(!['http:','https:'].includes(u.protocol)||!['youtube.com','www.youtube.com','m.youtube.com','music.youtube.com','youtu.be'].includes(u.hostname))return null;if(u.pathname.replace(/\/$/,'')!=='/playlist'&&!u.searchParams.has('list'))return null;const v=u.hostname==='youtu.be'?u.pathname.slice(1):u.pathname==='/watch'?u.searchParams.get('v'):u.pathname.match(/^\/(?:shorts|live|embed)\/([^/]+)\/?$/)?.[1];return {video:/^[A-Za-z0-9_-]{11}$/.test(v||'')?v:null};}catch{return null}}
function renderPlaylistWarning(){const info=playlistInfo($('youtubeQuery').value),warning=$('playlistWarning');warning.hidden=!info;$('youtubeSearch').disabled=!!info;if(!info)return false;warning.querySelector('strong').textContent=tr('Cảnh báo playlist','Playlist warning');$('playlistSingle').textContent=tr('Chỉ phân tích video này','Analyze this video only');$('playlistMessage').textContent=info.video?tr('Link này thuộc một playlist YouTube. ChordStudio chỉ phân tích từng video, không tải toàn bộ playlist.','This video belongs to a YouTube playlist. ChordStudio analyzes individual videos only, not the entire playlist.'):tr('Bạn đã dán link playlist YouTube. Hãy mở một bài trong playlist và sao chép link video riêng. ChordStudio không tải cả playlist.','You pasted a YouTube playlist. Open one video and copy its individual link. ChordStudio does not download entire playlists.');$('playlistSingle').hidden=!info.video;$('youtubeStatus').textContent=tr('Chưa gửi yêu cầu tải.','No download requested.');return true}
$('playlistSingle').onclick=()=>{const info=playlistInfo($('youtubeQuery').value);if(!info?.video)return;$('youtubeQuery').value='https://www.youtube.com/watch?v='+info.video;resetRemoteSearch();renderLocalSearch();ytSearch()};
// Only submitted queries are saved, in the current browser profile.
const historyBox=el('section','ytHistory');
historyBox.id='ytHistory';
$('youtubeQuery').closest('.inlineField').after(historyBox);
let recent=[];
try{
 const stored=JSON.parse(pref('ytRecent','[]'));
 if(Array.isArray(stored))recent=stored.filter(q=>typeof q==='string'&&q.trim()).slice(0,12);
}catch{}
function saveHistory(items){
 recent=items.slice(0,12);
 savePref('ytRecent',JSON.stringify(recent));
 renderHistory();
}
function renderHistory(){
 historyBox.replaceChildren();
 historyBox.hidden=!recent.length;
 if(!recent.length)return;
 const top=el('div','historyTop'),list=el('div','historyList');
 const clear=el('button','historyClear',tr('Xóa tất cả','Clear all'));
 clear.onclick=()=>{saveHistory([]);$('youtubeQuery').focus()};
 top.append(el('strong','',tr('Tìm kiếm gần đây','Recent searches')),clear);
 recent.forEach(q=>{
   const chip=el('div','historyChip'),reuse=el('button','historyQuery',q),remove=el('button','historyRemove','×');
   reuse.title=q;
   reuse.onclick=()=>{
     $('youtubeQuery').value=q;
     resetRemoteSearch();renderLocalSearch();ytSearch();
   };
   remove.title=tr('Xóa khỏi lịch sử','Remove from history')+' · '+q;
   remove.setAttribute('aria-label',remove.title);
   remove.onclick=()=>{saveHistory(recent.filter(item=>item!==q));$('youtubeQuery').focus()};
   chip.append(reuse,remove);list.append(chip);
 });
 historyBox.append(top,list);
}
function videoDuration(seconds){
 if(seconds<3600)return fmt(seconds);
 const h=Math.floor(seconds/3600),m=Math.floor(seconds%3600/60),s=Math.floor(seconds%60);
 return h+'h'+(m?m+tr('p','m'):'')+(s?s+'s':'');
}
function videoResult(v,index){
 const row=el('div','youtubeResult'),img=el('img'),description=el('div'),buttons=el('div','ytButtons');
 const use=el('button','primary',tr('Phân tích','Analyze')),link=el('a','',tr('Xem','Watch'));
 row.style.setProperty('--row-delay',Math.min(index,9)*42+'ms');
 img.src=v.thumbnail;img.alt='';img.loading='lazy';
 description.append(el('b','',v.title),el('small','',[v.channel,v.duration?videoDuration(v.duration):'',v.live?'LIVE':''].filter(Boolean).join(' · ')));
 const reason=v.live?tr('Không hỗ trợ video trực tiếp hoặc sắp phát.','Live and upcoming videos are unsupported.'):
    v.duration>1800?tr('Video quá dài. Chỉ hỗ trợ tối đa 30 phút.','Video too long. Maximum length is 30 minutes.'):
    busy?tr('Vui lòng chờ phân tích hiện tại hoàn tất.','Wait for the current analysis to finish.'):'';
 use.disabled=!!reason;
 use.onclick=()=>{$('youtubeDialog').close();openImport({kind:'youtube',id:v.id,name:v.title})};
 link.href=v.url;link.target='_blank';link.rel='noopener noreferrer';
 buttons.append(link);
 if(reason){
   const wrap=el('span','ytUnavailable');
   wrap.tabIndex=0;wrap.title=use.title=reason;
   wrap.setAttribute('aria-label',reason);
   use.setAttribute('aria-label',use.textContent+' · '+reason);
   wrap.append(use);buttons.append(wrap);
   description.append(el('small','ytReason',reason));
 }else buttons.append(use);
 row.append(img,description,buttons);
 return row;
}
async function ytSearch(more=false){
 const query=$('youtubeQuery').value.trim();
 if(!query||renderPlaylistWarning()||$('youtubeStatus').getAttribute('aria-busy')==='true')return;
 if(!more||query!==ytLast){
   ytLimit=20;
   saveHistory([query,...recent.filter(q=>q.toLowerCase()!==query.toLowerCase())]);
 }else ytLimit=Math.min(60,ytLimit+20);
 ytLast=query;
 const token=++ytToken,status=$('youtubeStatus'),list=$('youtubeResults');
 status.setAttribute('aria-busy','true');
 if(!more)list.replaceChildren();
 status.textContent=tr('Đang tìm video…','Searching videos…');
 $('youtubeSearch').disabled=true;show('installYouTube',false);show('youtubeMore',false);
 try{
   const helper=await japi('/api/youtube/status');
   if(token!==ytToken)return;
   if(!helper.ready){
     status.textContent=tr('Cần cài YouTube helper một lần. Không cần cài model AI.','Install the YouTube helper once. No AI model is required.');
     show('installYouTube');return;
   }
   const r=await japi('/api/youtube/search',{query,limit:ytLimit});
   if(token!==ytToken)return;
   const results=r.results||[],old=more?list.childElementCount:0;
   list.replaceChildren(...results.map((v,i)=>{
     const row=videoResult(v,Math.max(0,i-old));
     if(i<old)row.classList.add('seen');
     return row;
   }));
   status.textContent=results.length?tr('Kết quả: ','Results: ')+results.length:tr('Không tìm thấy video.','No videos found.');
   show('youtubeMore',ytLimit<60&&results.length>=ytLimit);
 }catch(e){if(token===ytToken)status.textContent=e.message}
 finally{if(token===ytToken){$('youtubeSearch').disabled=false;status.removeAttribute('aria-busy')}}
}
function renderLocalSearch(){const box=$('localSearchResults'),matches=matchingSongs($('youtubeQuery').value);box.replaceChildren();for(const m of matches.slice(0,25)){const row=el('button','localSearchRow');if(m.cover||m.coverPending){
 const art=el('img','localCover');art.alt='';art.loading='lazy';art.src='/api/cover/'+m.id;art.onerror=()=>art.remove();row.append(art)
}row.append(el('b','',m.name),libraryKeyBadge(m),el('small','',`${Math.round(m.bpm)} BPM · ${fmt(m.duration)} · ${libraryEngine(m)}`));row.disabled=busy;row.onclick=()=>{$('youtubeDialog').close();loadSong(m.id).catch(e=>toast(e.message))};box.append(row)}if(!matches.length)box.append(el('p','muted',tr('Không có bài đã phân tích phù hợp.','No matching analyzed songs.')));else if(matches.length>25)box.append(el('small','muted',tr('Nhập thêm để thu hẹp kết quả.','Type more to narrow the results.')))}
function resetRemoteSearch(){ytToken++;$('youtubeStatus').removeAttribute('aria-busy');$('youtubeResults').replaceChildren();$('youtubeSearch').disabled=false;show('installYouTube',false);show('youtubeMore',false);$('youtubeStatus').textContent=tr('Nhập tên bài hoặc link rồi bấm Tìm trên YouTube.','Enter a title or link and select Search YouTube.');renderPlaylistWarning();}
function openYT(){renderHistory();if(!$('youtubeDialog').open){resetRemoteSearch();$('youtubeQuery').value=$('filter').value.trim();$('youtubeDialog').showModal();renderLocalSearch();renderPlaylistWarning()}$('youtubeQuery').focus();$('youtubeQuery').select()}
listen('youtubeOpen',openYT);$('youtubeQuery').addEventListener('input',()=>{resetRemoteSearch();renderLocalSearch()});$('youtubeQuery').addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();ytSearch()}});listen('youtubeSearch',()=>ytSearch());listen('youtubeMore',()=>ytSearch(true));listen('closeYouTube',()=>{$('youtubeDialog').close()});$('youtubeDialog').addEventListener('close',()=>{ytToken++;$('youtubeStatus').removeAttribute('aria-busy');$('youtubeSearch').disabled=false});listen('installYouTube',async()=>{$('youtubeDialog').close();if(!$('manageDialog').open)$('manageDialog').showModal();await beginTask('install','youtube')});
// Export and remove only managed copies. Outside-folder export never overwrites files.
let storageRows=[],exportTarget=null,libraryMenu=null,libraryAnchor=null;
let exportBusy=false,lastExport=null,exportDialogToken=0;
function exportButton(){const b=$('confirmAudioExport');b.removeAttribute('data-i18n');b.textContent=exportBusy?tr('Đang kiểm tra & lưu…','Verifying & saving…'):lastExport?tr('Lưu thêm bản sao','Save another copy'):tr('Lưu MP3','Save MP3');b.disabled=exportBusy;for(const id of ['audioExportPath','browseAudioExport','cancelAudioExport'])$(id).disabled=exportBusy;}
function clearExportReceipt(){lastExport=null;show('exportReceipt',false);$('exportReceiptPath').value='';exportButton()}
async function openAudioExport(m){if(!m?.ready||exportBusy||$('exportAudioDialog').open)return;const token=++exportDialogToken;exportTarget={id:m.id,name:m.name};$('exportAudioSong').textContent=m.name;$('audioExportPath').value=pref('mp3ExportFolder','');$('exportAudioStatus').textContent='';clearExportReceipt();$('exportAudioDialog').showModal();if(!$('audioExportPath').value){try{const r=await japi('/api/storage/export-default',{});if(token===exportDialogToken&&$('exportAudioDialog').open&&!$('audioExportPath').value&&r.path)$('audioExportPath').value=r.path}catch(e){if(token===exportDialogToken)$('exportAudioStatus').textContent=e.message}}}
listen('saveMP3',()=>openAudioExport(song));listen('cancelAudioExport',()=>{if(!exportBusy)$('exportAudioDialog').close()});$('exportAudioDialog').addEventListener('cancel',e=>{if(exportBusy)e.preventDefault()});$('exportAudioDialog').addEventListener('close',()=>{++exportDialogToken});$('audioExportPath').addEventListener('input',()=>{clearExportReceipt();$('exportAudioStatus').textContent=''});
listen('browseAudioExport',async()=>{if(exportBusy)return;const r=await chooseLocalPath($('audioExportPath').value,'folder',tr('Chọn nơi lưu MP3','Choose MP3 destination'),'mp3');if(r?.path){$('audioExportPath').value=r.path;clearExportReceipt();$('exportAudioStatus').textContent=''}});
listen('confirmAudioExport',async()=>{if(!exportTarget||exportBusy)return;const target=exportTarget,path=$('audioExportPath').value.trim();if(!path){$('exportAudioStatus').textContent=tr('Hãy chọn thư mục đích trước.','Choose a destination folder first.');return}if(lastExport&&!await askDialog(tr('MP3 đã được lưu. Bạn muốn tạo thêm một bản sao?','The MP3 is already saved. Create another copy?'),{ok:tr('Lưu bản sao','Save copy')}))return;if(exportBusy||!$('exportAudioDialog').open)return;exportBusy=true;exportButton();$('exportAudioStatus').textContent=tr('Đang xác minh audio và ghi MP3…','Verifying audio and writing MP3…');try{const r=await japi('/api/storage/export-mp3',{songId:target.id,path,confirmed:true});if(!r.path||r.verified!==true)throw Error(tr('Chưa xác minh được file đã lưu.','The saved file was not verified.'));lastExport=r;savePref('mp3ExportFolder',r.folder||path);$('audioExportPath').value=r.folder||path;$('exportReceiptPath').value=r.path;$('exportReceiptDetails').textContent=r.filename+' · MP3 · '+(r.bytes/1048576).toFixed(2)+' MB';$('revealExport').disabled=$('openExportFolder').disabled=r.openAvailable===false;show('exportReceipt');$('exportAudioStatus').textContent=tr('Đã lưu và kiểm tra file.','Saved and verified.');toast(tr('Đã lưu MP3 riêng.','MP3 exported.'))}catch(e){$('exportAudioStatus').textContent=e.message}finally{exportBusy=false;exportButton()}});
async function revealSaved(select){if(!lastExport)return;try{await japi('/api/storage/reveal-mp3',{path:lastExport.path,select,confirmed:true})}catch(e){$('exportAudioStatus').textContent=e.message}}
listen('revealExport',()=>revealSaved(true));listen('openExportFolder',()=>revealSaved(false));listen('copyExportPath',async()=>{if(!lastExport)return;try{await navigator.clipboard.writeText(lastExport.path);$('exportAudioStatus').textContent=tr('Đã sao chép đường dẫn.','Path copied.')}catch{$('exportReceiptPath').focus();$('exportReceiptPath').select();$('exportAudioStatus').textContent=tr('Nhấn Ctrl+C để sao chép.','Press Ctrl+C to copy.')}});
async function loadStorage(){try{const r=await japi('/api/storage/media');storageRows=r.songs||[];$('storageTotal').textContent=mb(r.total);$('storageSummary').textContent=tr('Dữ liệu nhạc đang quản lý: ','Managed music data: ')+mb(r.total);$('storageRows').replaceChildren();for(const m of storageRows){let row=el('label','storageRow'),ck=el('input'),info=el('div');ck.type='checkbox';ck.value=m.id;ck.onchange=storageSelection;info.append(el('b','',m.name),el('small','',`Source ${mb(m.source)} · MP3 ${mb(m.audio)} · MP4 ${mb(m.video)} · ${tr('khác','other')} ${mb(m.other)}`));row.append(ck,info,el('strong','',mb(m.total)));$('storageRows').append(row)}storageSelection()}catch(e){$('storageSummary').textContent=e.message}}
function selectedStorage(){return [...$('storageRows').querySelectorAll('input:checked')].map(x=>x.value)}
function storageSelection(){let ids=selectedStorage(),sel=storageRows.filter(x=>ids.includes(x.id));$('storageSelected').textContent=ids.length+' '+tr('bài','songs')+' · '+mb(sel.reduce((n,x)=>n+x.total,0));$('removeSongs').disabled=!ids.length||busy;$('removeVideoCache').disabled=busy||!sel.some(m=>m.video>0)}
listen('openStorage',async()=>{if(!$('storageDialog').open)$('storageDialog').showModal();await loadStorage()});listen('closeStorage',()=>{$('storageDialog').close()});listen('selectAllMedia',()=>{const checkboxes=[...$('storageRows').querySelectorAll('input')],on=!checkboxes.every(x=>x.checked);for(const c of checkboxes)c.checked=on;storageSelection()});
async function clean(mode,ids=selectedStorage(),targetName=''){if(!ids.length||busy)return;if(!await askDialog(mode==='all'?(targetName?tr('Xóa bài “','Delete “')+targetName+tr('” và dữ liệu phân tích khỏi ChordStudio? MP3 đã xuất riêng được giữ.','” and its analysis from ChordStudio? Exported MP3s are kept.'):tr('Xóa các bài đã chọn và dữ liệu phân tích trong ChordStudio? MP3 đã xuất riêng được giữ.','Delete selected songs and their analysis from ChordStudio? Exported MP3s are kept.')):tr('Xóa bản MP4 dùng để phát video; giữ source, MP3 và hợp âm?','Delete playback MP4 cache; keep source, MP3 and chords?'),{title:tr('Dọn dữ liệu','Clean up storage'),ok:tr('Xóa','Delete'),danger:true}))return;const selected=song&&ids.includes(song.id),sid=song?.id;if(selected){pause();audio.removeAttribute('src');audio.load()}try{await japi('/api/storage/cleanup',{ids,mode,confirmed:true});if(selected){if(mode==='all'){song=null;data=null;active=highlighted=-1;show('workspace',false);show('empty');$('songTitle').textContent=t('Không gian làm nhạc');$('songMeta').textContent=t('Thêm một bài hát để bắt đầu phân tích.');syncQuick()}else await loadSong(sid)}await refreshLibrary();if($('storageDialog').open)await loadStorage();toast(tr('Đã dọn dữ liệu.','Storage cleaned.'))}catch(e){toast(e.message);if(selected&&sid)loadSong(sid).catch(()=>{})}}
function closeMenu(restore=false){if(libraryAnchor){libraryAnchor.setAttribute('aria-expanded','false');if(restore&&libraryAnchor.isConnected)libraryAnchor.focus()}const menu=libraryMenu;
 libraryMenu=null;libraryAnchor=null;
 if(!menu)return;
 if(matchMedia('(prefers-reduced-motion: reduce)').matches){menu.remove();return}
 menu.inert=true;
 const exit=menu.animate([{opacity:1,translate:'0 0'},{opacity:0,translate:'0 -5px'}],{duration:135,easing:'ease-in',fill:'forwards'});
 exit.onfinish=exit.oncancel=()=>menu.remove();
}
window.closeLibraryMenu=closeMenu;
window.openLibraryMenu=function(m,anchor){
 if(libraryAnchor===anchor){closeMenu();return}closeMenu();
 document.querySelectorAll('.libraryActions[inert]').forEach(node=>node.remove());
 libraryAnchor=anchor;anchor.setAttribute('aria-expanded','true');const menu=el('div','libraryActions');menu.setAttribute('aria-label',tr('Thao tác bài hát','Song actions'));libraryMenu=menu;
 const header=el('div','libraryActionTitle',m.name);header.title=m.name;menu.append(header);
 function add(label,svgPath,handler,disabled=false,danger=false){const b=el('button','libraryAction'+(danger?' danger':''));b.type='button';b.disabled=disabled;const icon=svgEl('svg',{viewBox:'0 0 24 24',width:'17',height:'17',fill:'none',stroke:'currentColor','stroke-width':'1.8','stroke-linecap':'round','stroke-linejoin':'round','aria-hidden':'true'});for(const d of svgPath)icon.append(svgEl('path',{d}));b.append(icon,el('span','',label));b.onclick=()=>{closeMenu();handler()};menu.append(b)}
 add(tr('Lưu MP3…','Save MP3…'),['M12 3v12m-5-5 5 5 5-5','M4 16v4h16v-4'],()=>openAudioExport(m),busy||m.audio===false);
 if(m.video)add(tr('Xóa MP4 cache','Remove MP4 cache'),['M4 6h16M9 6V3h6v3M6 6l1 15h10l1-15'],()=>clean('video',[m.id]),busy);
 add(tr('Xóa bài hát','Delete song'),['M4 6h16M9 6V3h6v3M6 6l1 15h10l1-15','M10 10v7m4-7v7'],()=>clean('all',[m.id],m.name),busy,true);
 document.body.append(menu);const rect=anchor.getBoundingClientRect(),w=menu.offsetWidth,h=menu.offsetHeight;menu.style.left=Math.max(8,Math.min(innerWidth-w-8,rect.right-w))+'px';menu.style.top=Math.max(8,rect.bottom+h+8<=innerHeight?rect.bottom+4:rect.top-h-4)+'px';menu.querySelector('button:not(:disabled)')?.focus();
};
document.addEventListener('pointerdown',e=>{if(libraryMenu&&!libraryMenu.contains(e.target)&&!libraryAnchor?.contains(e.target))closeMenu()});document.addEventListener('keydown',e=>{if(!libraryMenu)return;if(e.key==='Escape'){e.preventDefault();closeMenu(true)}else if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();const buttons=[...libraryMenu.querySelectorAll('button:not(:disabled)')];if(buttons.length){const at=buttons.indexOf(document.activeElement);buttons[(at+(e.key==='ArrowDown'?1:-1)+buttons.length)%buttons.length].focus()}}});window.addEventListener('resize',()=>closeMenu());$('library').addEventListener('scroll',()=>closeMenu());
listen('removeSongs',()=>clean('all'));listen('removeVideoCache',()=>clean('video'));
$('desktopSettings').addEventListener('click',()=>japi('/api/storage/media').then(x=>$('storageTotal').textContent=mb(x.total)).catch(()=>{}));
// Catalog is independent of the song. Common triads, extensions, altered chords and inversions.
const catalogQ={...Q,'11':[0,4,7,10,14,17],m11:[0,3,7,10,14,17],'13':[0,4,7,10,14,17,21],maj13:[0,4,7,11,14,21],m13:[0,3,7,10,14,17,21],add11:[0,4,7,17],madd9:[0,3,7,14],'7b5':[0,4,6,10],'7#5':[0,4,8,10],'7b9':[0,4,7,10,13],'7#9':[0,4,7,10,15],'7#11':[0,4,7,10,18],'7b13':[0,4,7,10,20],'maj7#11':[0,4,7,11,18]};
let catalogSelected={root:0,q:''};
const rootSelect=$('catalogRoot'),qualitySelect=$('catalogQuality'),qualityOrder=['','m','5','sus2','sus4','dim','aug','6','m6','7','maj7','m7','m7b5','mMaj7','dim7','7sus4','add9','madd9','add11','9','maj9','m9','11','maj11','m11','13','maj13','m13','7b5','7#5','7b9','7#9','7#11','7b13','maj7#11'];
function chordTitle(root,q){return SHARP[root]+q}
function catalogNotes(root,q){return [...new Set(catalogQ[q].map(n=>(n+root)%12))]}
function qualityName(q){return t(QUALITY_NAMES[q]||q||'Trưởng')}
function buildCatalogFilters(){const oldRoot=rootSelect.value||'all',oldQuality=qualitySelect.options.length?qualitySelect.value:'basic';rootSelect.replaceChildren(new Option(tr('Tất cả','All'),'all'));for(let i=0;i<12;i++)rootSelect.append(new Option(SHARP[i],String(i)));rootSelect.value=oldRoot;qualitySelect.replaceChildren(new Option(tr('Trưởng / Thứ','Major / Minor'),'basic'),new Option(tr('Tất cả loại hợp âm','All chord types'),'all'));for(const q of qualityOrder)qualitySelect.append(new Option(q?`${q} — ${qualityName(q)}`:tr('Trưởng (Major)','Major'),q));qualitySelect.value=oldQuality;drawRootButtons()}
function drawRootButtons(){const box=$('catalogRoots');box.replaceChildren();for(const opt of rootSelect.options){const b=el('button','',opt.textContent);b.setAttribute('aria-pressed',String(rootSelect.value===opt.value));b.onclick=()=>{rootSelect.value=opt.value;$('catalogSearch').value='';renderCatalog()};box.append(b)}}
function catalogPreview(root,q){const c=getCtx(),now=c.currentTime,notes=catalogQ[q];for(const n of notes){const o=c.createOscillator(),g=c.createGain();o.type='triangle';o.frequency.value=440*2**((60+root+n-69)/12);g.gain.setValueAtTime(0,now);g.gain.linearRampToValueAtTime(.055/Math.sqrt(notes.length),now+.012);g.gain.exponentialRampToValueAtTime(.0001,now+.65);o.connect(g).connect(c.destination);o.start();o.stop(now+.7)}}
function catalogPiano(root,q){const pressed=catalogQ[q].map(n=>n+root),octaves=Math.max(2,Math.ceil((Math.max(...pressed)+1)/12)),white=[],black=[];for(let n=0;n<octaves*12;n++)(SHARP[n%12].includes('#')?black:white).push(n);const w=22,h=90,s=svgEl('svg',{viewBox:`0 0 ${white.length*w} ${h+1}`,role:'img','aria-label':pressed.map(n=>SHARP[n%12]).join(', '),class:'catalogPiano'});for(const [i,n] of white.entries()){const on=pressed.includes(n);s.append(svgEl('rect',{x:i*w+.5,y:1,width:w-1,height:h-2,rx:2,fill:on?'#76d5d0':'#e7ebea',stroke:'#29363a'}));if(on){const l=svgEl('text',{x:i*w+w/2,y:h-8,'text-anchor':'middle',fill:'#173b3b','font-size':'9','font-weight':'700'});l.textContent=SHARP[n%12];s.append(l)}}for(const n of black){const x=white.filter(v=>v<n).length*w-7,on=pressed.includes(n);s.append(svgEl('rect',{x,y:1,width:14,height:55,rx:2,fill:on?'#54b8b6':'#222a30',stroke:'#29363a'}));if(on){const l=svgEl('text',{x:x+7,y:49,'text-anchor':'middle',fill:'#102b2c','font-size':'7','font-weight':'700'});l.textContent=SHARP[n%12];s.append(l)}}return s}
function renderCatalogDetail(){const {root,q}=catalogSelected,box=$('catalogDetail');box.replaceChildren();if(!catalogQ[q])return;const p={root,q,bass:null,notes:catalogNotes(root,q)};box.append(el('h2','',chordTitle(root,q)),el('p','muted',qualityName(q)));const ins=$('catalogInstrument').value;if(ins==='Piano')box.append(catalogPiano(root,q));else{const v=findVoicing(p,ins==='Guitar'?[40,45,50,55,59,64]:[67,60,64,69]);if(v){box.append(fretSVG(v),el('p','muted',v.map(n=>n<0?'×':n).join(' · ')))}else box.append(el('p','muted',t('Không có thế bấm gọn')))}box.append(el('span','notesCaption',tr('Các nốt cần bấm','Notes to play')));const chips=el('div','noteChips');for(const n of catalogQ[q])chips.append(el('span','',SHARP[(root+n)%12]));const playBtn=el('button','primary',tr('Nghe hợp âm','Preview chord'));playBtn.onclick=()=>catalogPreview(root,q);box.append(chips,playBtn)}
function renderCatalog(){const grid=$('catalogGrid'),term=$('catalogSearch').value.trim().toLowerCase().replace('♯','#').replace('♭','b').replace(/\s+/g,''),root=rootSelect.value,qfilter=qualitySelect.value;drawRootButtons();grid.replaceChildren();const candidates=[];for(let r=0;r<12;r++)if(term||root==='all'||+root===r)for(const q of qualityOrder){if(!term&&qfilter!=='all'&&(qfilter==='basic'?q!==''&&q!=='m':q!==qfilter))continue;const aliases=[SHARP[r]+q,FLAT[r]+q,SHARP[r]+(q||'major'),FLAT[r]+(q||'major'),SHARP[r]+(q==='m'?'minor':q),FLAT[r]+(q==='m'?'minor':q)].map(v=>v.toLowerCase());if(term&&!aliases.some(v=>v.startsWith(term)))continue;candidates.push({root:r,q,exact:term&&aliases.includes(term)})}if(term)candidates.sort((a,b)=>Number(b.exact)-Number(a.exact));if(!candidates.some(v=>v.root===catalogSelected.root&&v.q===catalogSelected.q)||term&&candidates[0]?.exact)catalogSelected=candidates[0]||catalogSelected;
 for(const {root:r,q} of candidates){const name=chordTitle(r,q),b=el('button');b.dataset.chord=name;b.setAttribute('aria-pressed',String(r===catalogSelected.root&&q===catalogSelected.q));b.append(el('b','',name),el('small','',catalogQ[q].map(n=>SHARP[(r+n)%12]).join(' · ')));b.onclick=()=>{catalogSelected={root:r,q};grid.querySelector('[aria-pressed=true]')?.setAttribute('aria-pressed','false');b.setAttribute('aria-pressed','true');renderCatalogDetail()};grid.append(b)}if(!candidates.length){grid.append(el('p','catalogEmpty',tr('Không tìm thấy. Thử C#, Am hoặc G7.','No matching chord. Try C#, Am or G7.')));$('catalogDetail').replaceChildren(el('p','muted',tr('Chọn hợp âm để xem cách bấm.','Select a chord to see how to play it.')))}else renderCatalogDetail();$('catalogCount').textContent=`${candidates.length} / ${12*qualityOrder.length} `+tr('hợp âm · Chọn nốt gốc hoặc tìm tên hợp âm','chords · Choose a root or search by name')}
buildCatalogFilters();
function catalogOpen(open){document.body.classList.toggle('catalogOpen',open);show('chordCatalog',open);$('navChords').classList.toggle('navActive',open);if(open){document.body.classList.remove('toolsOpen');show('producerTools',false);$('navTools').classList.remove('navActive');$('navTools').setAttribute('aria-pressed','false');$('navAnalysis').classList.remove('navActive');renderCatalog()}else{$('navAnalysis').classList.add('navActive');if(data){requestAnimationFrame(()=>{layoutGrid();revealCursor()})}}}
listen('navChords',()=>catalogOpen(true));listen('catalogBack',()=>catalogOpen(false));listen('navAnalysis',()=>{catalogOpen(false);document.body.classList.remove('toolsOpen');show('producerTools',false);$('navTools').classList.remove('navActive');$('navTools').setAttribute('aria-pressed','false');if(data)setView('grid')});for(const id of ['navTools','navPractice']){const old=$(id).onclick;$(id).onclick=e=>{catalogOpen(false);old?.call($(id),e)}}
const oldLoad=loadSong;loadSong=async id=>{catalogOpen(false);return await oldLoad(id)};
$('catalogSearch').oninput=renderCatalog;$('catalogRoot').onchange=$('catalogQuality').onchange=()=>{$('catalogSearch').value='';renderCatalog()};$('catalogInstrument').onchange=renderCatalogDetail;
const oldRefresh=refreshLocalized;refreshLocalized=function(){oldRefresh();buildCatalogFilters();if($('youtubeDialog').open){renderHistory();renderLocalSearch();if(playlistInfo($('youtubeQuery').value))renderPlaylistWarning()}if(document.body.classList.contains('catalogOpen'))renderCatalog();if($('importDialog').open)renderImportGuide();if($('storageDialog').open)loadStorage();};
})();
