#![cfg_attr(all(windows, not(debug_assertions)), windows_subsystem = "windows")]
mod backend;
mod timeline;
use backend::{Backend, Message};
use gpui::{*, prelude::*};
use serde_json::Value;
use std::{ffi::OsString, fs::File, io::BufReader, path::PathBuf, sync::mpsc::{self, Receiver, Sender}, time::Duration};
use rodio::{Decoder, OutputStream, Sink};

const MEDIA: &[&str] = &["wav","mp3","flac","ogg","m4a","aac","mp4","webm","opus","aiff","wma","mov","mkv"];
#[derive(Clone, Copy)] struct Colors { bg: u32, panel: u32, border: u32, ink: u32, muted: u32, accent: u32, soft: u32 }
fn colors(dark: bool) -> Colors { if dark { Colors { bg:0x111b20,panel:0x19282e,border:0x30454a,ink:0xe5efee,muted:0x9db5b8,accent:0x168d92,soft:0x24474b } } else { Colors { bg:0xf1f4f3,panel:0xffffff,border:0xd5dfdd,ink:0x253b3c,muted:0x657b7d,accent:0x087e83,soft:0xdcefee } } }
struct Audio { sink: Sink, _stream: OutputStream }
impl Audio {
    fn load(path: &PathBuf) -> Result<Self,String> {
        let f=File::open(path).map_err(|e|e.to_string())?;
        let decoder=Decoder::new(BufReader::new(f)).map_err(|e|e.to_string())?;
        let (stream,handle)=OutputStream::try_default().map_err(|e|e.to_string())?;
        let sink=Sink::try_new(&handle).map_err(|e|e.to_string())?;
        sink.pause(); sink.append(decoder);
        Ok(Self { sink, _stream:stream })
    }
}
struct Studio {
    backend: Result<Backend,String>, tx:Sender<Message>, rx:Receiver<Message>,
    songs:Vec<Value>, capabilities:Value, result:Value, beats:Vec<timeline::Beat>,
    busy:bool, progress:u64, status:String, dark:bool, vi:bool, engine:&'static str, device:&'static str,
    sound_tab:bool, poly:bool, fl:bool, audio:Option<Audio>, audio_path:Option<PathBuf>, time:f64, page:usize, hover:String,
    session:Option<tempfile::TempDir>, pending_audio:Option<PathBuf>,
}
impl Studio {
    fn new(cx:&mut Context<Self>)->Self {
        let (tx,rx)=mpsc::channel();
        let backend=Backend::discover();
        let mut s=Self{backend,tx,rx,songs:vec![],capabilities:Value::Null,result:Value::Null,beats:vec![],busy:false,progress:0,status:"Native preview · 0.1".into(),dark:true,vi:true,engine:"low",device:"auto",sound_tab:false,poly:false,fl:true,audio:None,audio_path:None,time:0.0,page:0,hover:String::new(),session:tempfile::tempdir().ok(),pending_audio:None};
        s.start(vec!["library".into()]);
        let executor=cx.background_executor().clone();
        cx.spawn(async move |this,cx| { loop {
            executor.timer(Duration::from_millis(50)).await;
            if this.update(cx,|s,cx| { if s.tick(){cx.notify();} }).is_err(){break;}
        }}).detach();
        s
    }
    fn tr<'a>(&self,vi:&'a str,en:&'a str)->&'a str{if self.vi{vi}else{en}}
    fn start(&mut self,args:Vec<OsString>){
        if self.busy{return;}
        match &self.backend { Ok(b)=>{if let Some(a)=&self.audio{a.sink.pause();}self.busy=true;self.progress=0;self.status="Working…".into();b.run(args,self.tx.clone());},Err(e)=>self.status=e.clone() }
    }
    fn tick(&mut self)->bool{
        let mut changed=false;
        while let Ok(m)=self.rx.try_recv(){changed=true;match m {
            Message::Progress(p,s)=>{self.progress=p.min(100);self.status=s;},
            Message::Finished(r)=>{self.busy=false;match r {
                Err(e)=>{self.status=e;if let Some(p)=self.pending_audio.take(){let _=std::fs::remove_file(p);}},
                Ok(v)=>match v["kind"].as_str().unwrap_or("") {
                    "library"=>{self.songs=v["songs"].as_array().cloned().unwrap_or_default();self.capabilities=v["capabilities"].clone();self.status="Ready".into();},
                    "song"|"sound"=>{self.audio=None; if self.result["kind"]=="sound" {if let Some(p)=self.audio_path.take(){let _=std::fs::remove_file(p);}}
                        self.pending_audio=None; self.audio_path=v["audio"].as_str().map(PathBuf::from);self.time=0.;self.page=0;self.hover.clear();self.sound_tab=v["kind"]=="sound";self.beats=timeline::groups(&v["analysis"]);self.status="Ready".into();
                        if !self.sound_tab {let m=v["meta"].clone();self.songs.retain(|r|r["id"]!=m["id"]);self.songs.insert(0,m);}
                        self.result=v;self.load_audio();},
                    "export"=>self.status=format!("Saved {}",v["path"].as_str().unwrap_or("")),
                    _=>self.status="Ready".into(),
                }
            }}
        }}
        if let Some(a)=&self.audio {if !a.sink.is_paused() {let now=if a.sink.empty(){self.duration()}else{a.sink.get_pos().as_secs_f64()};if (now-self.time).abs()>0.015{self.time=now; self.follow();changed=true;}}}
        changed
    }
    fn load_audio(&mut self){if let Some(p)=&self.audio_path{match Audio::load(p){Ok(a)=>self.audio=Some(a),Err(e)=>self.status=format!("Audio output unavailable: {e}")}}}
    fn duration(&self)->f64{self.result["analysis"]["duration"].as_f64().unwrap_or(0.).max(0.)}
    fn follow(&mut self){if self.result["kind"]=="sound"{self.page=(self.time/12.).floor() as usize;}else if let Some(i)=timeline::active(&self.beats,self.time){self.page=i/96;}}
    fn toggle_play(&mut self){
        if self.busy{return;}
        if self.audio.as_ref().is_some_and(|a|a.sink.empty()){self.audio=None;self.load_audio();self.time=0.;self.page=0;}
        if let Some(a)=&self.audio{if a.sink.is_paused(){a.sink.play()}else{a.sink.pause()}}
    }
    fn seek(&mut self,t:f64){let t=t.clamp(0.,(self.duration()-0.001).max(0.));if let Some(a)=&self.audio {match a.sink.try_seek(Duration::from_secs_f64(t)){Ok(())=>{self.time=t;self.follow();},Err(e)=>self.status=format!("Seek unavailable: {e}")}}}
    fn choose(&mut self){
        if self.busy{return;}
        if !self.sound_tab && self.engine!="low" && self.capabilities[self.engine]!=true {self.status=self.tr("Model chưa xác minh. Mở Classic > Settings để cài/kiểm tra.","Model not verified. Open Classic > Settings to install/verify.").into();return;}
        let Some(p)=rfd::FileDialog::new().add_filter("Audio / video",MEDIA).pick_file() else{return};
        if self.sound_tab{let Some(dir)=&self.session else{self.status="Temporary folder unavailable".into();return};let out=dir.path().join(format!("sample-{}.wav",std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).unwrap_or_default().as_nanos()));self.pending_audio=Some(out.clone());self.start(vec!["sound".into(),"--path".into(),p.into_os_string(),"--mode".into(),if self.poly{"poly"}else{"mono"}.into(),"--output".into(),out.into_os_string()]);}
        else{self.start(vec!["import".into(),"--path".into(),p.into_os_string(),"--engine".into(),self.engine.into(),"--device".into(),self.device.into()]);}
    }
    fn open_song(&mut self,id:String){self.start(vec!["song".into(),"--id".into(),id.into()]);}
    fn export(&mut self){if self.busy||self.result["kind"]!="song"{return;}if let Some(p)=rfd::FileDialog::new().add_filter("MIDI",&["mid"]).set_file_name("chords.mid").save_file(){let id=self.result["meta"]["id"].as_str().unwrap_or("").to_owned();self.start(vec!["export-midi".into(),"--id".into(),id.into(),"--output".into(),p.into_os_string()]);}}
    fn button(&self,id:impl Into<SharedString>,text:impl Into<SharedString>,selected:bool,cx:&Context<Self>,f:impl Fn(&mut Self,&mut Context<Self>)+'static)->AnyElement{
        let c=colors(self.dark);let id:SharedString=id.into();let text:SharedString=text.into();div().id(id).cursor_pointer().px_3().py_2().rounded_md().bg(rgb(if selected{c.accent}else{c.soft})).text_color(rgb(if selected{0xffffff}else{c.ink})).hover(|s|s.opacity(0.85)).child(text).on_click(cx.listener(move|s,_,_,cx|{f(s,cx);cx.notify()})).into_any_element()
    }
    fn tab(&mut self,sound:bool){if self.busy||self.sound_tab==sound{return;}self.sound_tab=sound;if let Some(a)=&self.audio{a.sink.pause();}self.page=0;self.hover.clear();}
    fn classic(&mut self,cx:&mut Context<Self>){if self.busy{return;}if let Some(a)=&self.audio{a.sink.pause();}let Some(exe)=std::env::current_exe().ok() else{return};match std::process::Command::new(exe).arg("--web").spawn(){Ok(_)=>cx.quit(),Err(e)=>self.status=e.to_string()}}
    fn header(&self,cx:&Context<Self>)->impl IntoElement{let c=colors(self.dark);div().flex().items_center().gap_3().px_4().py_3().bg(rgb(c.panel)).border_b_1().border_color(rgb(c.border))
        .child(div().text_xl().text_color(rgb(c.accent)).child("ChordStudio"))
        .child(self.button("analysis",self.tr("Phân tích","Analysis"),!self.sound_tab,cx,|s,_|s.tab(false)))
        .child(self.button("sound","Sound Analyzer",self.sound_tab,cx,|s,_|s.tab(true)))
        .child(div().flex_1())
        .child(self.button("classic",self.tr("Classic / Cài đặt","Classic / Settings"),false,cx,|s,cx|s.classic(cx)))
        .child(self.button("language",if self.vi{"VI / EN"}else{"EN / VI"},false,cx,|s,_|s.vi=!s.vi))
        .child(self.button("theme",if self.dark{self.tr("Sáng","Light")}else{self.tr("Tối","Dark")},false,cx,|s,_|s.dark=!s.dark))}
    fn sidebar(&self,cx:&Context<Self>)->impl IntoElement {let c=colors(self.dark);let mut list=div().flex().flex_col().gap_1();for (i,song) in self.songs.iter().enumerate(){let id=song["id"].as_str().unwrap_or("").to_owned();let selected=self.result["meta"]["id"]==song["id"];list=list.child(self.button(format!("song-{i}"),song["name"].as_str().unwrap_or("Song").to_owned(),selected,cx,move|s,_|s.open_song(id.clone())));}
        div().w(px(220.)).flex_shrink_0().bg(rgb(c.panel)).border_r_1().border_color(rgb(c.border)).p_3().flex().flex_col().gap_3().child(self.button("add",self.tr("+ Thêm audio / video","+ Add audio / video"),true,cx,|s,_|s.choose())).child(div().text_sm().text_color(rgb(c.muted)).child(self.tr("THƯ VIỆN","LIBRARY"))).child(div().id("song-scroll").flex_1().min_h(px(0.)).overflow_y_scroll().child(list)).child(self.button("reload",self.tr("Làm mới","Refresh"),false,cx,|s,_|s.start(vec!["library".into()]))) }
    fn options(&self,cx:&Context<Self>)->impl IntoElement{let c=colors(self.dark);let mut row=div().flex().items_center().gap_2();if self.sound_tab {row=row.child(self.button("mono","Mono / YIN",!self.poly,cx,|s,_|s.poly=false)).child(self.button("poly","Poly",self.poly,cx,|s,_|s.poly=true)).child(self.button("octave",if self.fl{"FL C5"}else{"C4"},true,cx,|s,_|s.fl=!s.fl));}else{for (id,label) in [("low","Low"),("mid","Mid"),("ultra","Ultra")]{let ready=self.capabilities[id]==true;row=row.child(self.button(format!("quality-{id}"),format!("{label}{}",if ready{""}else{" · setup"}),self.engine==id,cx,move|s,_|s.engine=id));}for dev in ["auto","cpu","gpu"]{row=row.child(self.button(format!("device-{dev}"),dev.to_uppercase(),self.device==dev,cx,move|s,_|s.device=dev));}}
        row.child(div().flex_1()).child(div().text_sm().text_color(rgb(c.muted)).child(self.tr("Native preview","Native preview"))) }
    fn player(&self,cx:&Context<Self>)->impl IntoElement{let c=colors(self.dark);let a=&self.result["analysis"];let duration=self.duration();let playing=self.audio.as_ref().is_some_and(|a|!a.sink.is_paused()&&!a.sink.empty());let mut wave=div().flex().items_center().gap(px(1.)).h(px(70.)).w_full();let peaks=a["waveform"].as_array().cloned().unwrap_or_default();let count=120usize.min(peaks.len());for i in 0..count{let l=i*peaks.len()/count;let r=((i+1)*peaks.len()/count).max(l+1);let v=peaks[l..r].iter().filter_map(Value::as_f64).fold(0.,f64::max);let t=duration*i as f64/count as f64;wave=wave.child(div().id(SharedString::from(format!("wave-{i}"))).flex_1().h(px((v.clamp(0.,1.).sqrt()*62.+2.) as f32)).rounded_sm().bg(rgb(if t<=self.time{c.accent}else{c.muted})).cursor_pointer().on_click(cx.listener(move|s,_,_,cx|{s.seek(t);cx.notify()})));}
        div().bg(rgb(c.panel)).rounded_md().border_1().border_color(rgb(c.border)).p_3().flex().flex_col().gap_2().child(wave).child(div().flex().items_center().gap_2().child(self.button("play",if playing{"Pause"}else{"Play"},true,cx,|s,_|s.toggle_play())).child(self.button("back5","−5s",false,cx,|s,_|s.seek(s.time-5.))).child(self.button("next5","+5s",false,cx,|s,_|s.seek(s.time+5.))).child(format!("{:05.1} / {:.1}s",self.time,duration)).child(div().flex_1()).when(!self.sound_tab,|row|row.child(self.button("midi","Export MIDI",false,cx,|s,_|s.export())))) }
    fn grid(&self,cx:&Context<Self>)->AnyElement{let c=colors(self.dark);let active=timeline::active(&self.beats,self.time);let start=(self.page*96).min(self.beats.len());let end=(start+96).min(self.beats.len());let mut grid=div().flex().flex_col().gap_1();for row in (start..end).collect::<Vec<_>>().chunks(12){let mut line=div().flex().gap_1();for &i in row{let beat=&self.beats[i];let t=beat.start;let selected=active==Some(i);let changed=i==0||self.beats[i-1].chord!=beat.chord||beat.downbeat;let label=if changed{beat.chord.as_str()}else{"·"};let label=if label=="N"{"—"}else{label};line=line.child(div().id(SharedString::from(format!("beat-{i}"))).flex_1().min_w(px(34.)).h(px(42.)).bg(rgb(if selected{c.accent}else{c.panel})).border_1().border_color(rgb(if beat.downbeat{c.accent}else{c.border})).rounded_sm().cursor_pointer().flex().items_center().justify_center().text_color(rgb(if selected{0xffffff}else{c.ink})).child(label.to_owned()).on_click(cx.listener(move|s,_,_,cx|{s.seek(t);cx.notify()})));}grid=grid.child(line);}
        div().flex().flex_col().gap_2().child(div().flex().items_center().gap_2().child(self.button("prev-beats","‹",false,cx,|s,_|s.page=s.page.saturating_sub(1))).child(format!("{} / {}",self.page+1,self.beats.len().div_ceil(96).max(1))).child(self.button("next-beats","›",false,cx,|s,_|{if (s.page+1)*96<s.beats.len(){s.page+=1;}})).child(div().flex_1()).child(self.tr("Theo phách · không đổi tốc độ nhạc","Beat display · original audio timing"))).child(grid).into_any_element() }
    fn roll(&self,cx:&Context<Self>)->AnyElement{let c=colors(self.dark);let events=self.result["analysis"]["events"].as_array();let min=events.into_iter().flatten().filter_map(|e|e["midi"].as_i64()).min().unwrap_or(60);let max=events.into_iter().flatten().filter_map(|e|e["midi"].as_i64()).max().unwrap_or(72);let lo=(min-2).max(0);let hi=(max+2).min(127).max(lo+6);let row_h=24.0f32;let height=(hi-lo+1) as f32*row_h;let page_start=self.page as f64*12.;let width=720.0f32;let scale=width/12.;let mut piano=div().relative().w(px(width+58.)).h(px(height)).bg(rgb(c.panel));for midi in (lo..=hi).rev(){let y=(hi-midi) as f32*row_h;let black=[1,3,6,8,10].contains(&midi.rem_euclid(12));piano=piano.child(div().absolute().top(px(y)).left_0().w(px(width+58.)).h(px(row_h)).bg(rgb(if black{c.soft}else{c.panel})).border_b_1().border_color(rgb(c.border)).child(div().w(px(58.)).px_2().text_sm().child(timeline::note_name(midi,self.fl))));}
        for sec in 0..=12{let x=58.+sec as f32*scale;piano=piano.child(div().absolute().top_0().left(px(x)).w(px(1.)).h(px(height)).bg(rgb(c.border)));}
        for (i,e) in events.into_iter().flatten().enumerate(){let s=e["start"].as_f64().unwrap_or(0.);let end=e["end"].as_f64().unwrap_or(s);if end<=page_start||s>=page_start+12.{continue;}let m=e["midi"].as_i64().unwrap_or(60);let x=58.+((s-page_start).max(0.) as f32)*scale;let w=((end.min(page_start+12.)-s.max(page_start)) as f32*scale).max(3.);let y=(hi-m) as f32*row_h;let name=timeline::note_name(m,self.fl);let detail=format!("{} · {:.2} Hz · {} cents · {:.2}–{:.2}s",name,e["hz"].as_f64().unwrap_or(0.),e["cents"].as_f64().map(|v|format!("{v:+.1}")).unwrap_or("—".into()),s,end);let mut note=div().id(SharedString::from(format!("note-{i}"))).absolute().left(px(x)).top(px(y+3.)).w(px(w)).h(px(row_h-6.)).rounded_md().bg(rgb(if s<=self.time&&self.time<end{0xffc36d}else{0xe5944a})).text_color(rgb(0x412b15)).text_xs().cursor_pointer().overflow_hidden().child(name).on_click(cx.listener(move|s0,_,_,cx|{s0.seek(s);cx.notify()})).on_hover(cx.listener(move|s,over,_,cx|{if *over{s.hover=detail.clone();cx.notify()}}));for p in e["contour"].as_array().into_iter().flatten().step_by(3){let time=s+p[0].as_f64().unwrap_or(0.);let dx=(time-s.max(page_start)) as f32*scale;let dy=(row_h-6.)/2.-p[1].as_f64().unwrap_or(0.) as f32/100.*row_h;if dx>=0.&&dx<w{note=note.child(div().absolute().left(px(dx)).top(px(dy.clamp(1.,row_h-8.))).size(px(2.)).bg(rgb(0x8a4221)));}}piano=piano.child(note);}
        if self.time>=page_start&&self.time<page_start+12.{piano=piano.child(div().absolute().left(px(58.+(self.time-page_start) as f32*scale)).top_0().w(px(2.)).h(px(height)).bg(rgb(c.accent)));}
        div().flex().flex_col().gap_2().child(div().flex().gap_2().items_center().child(self.button("prev-roll","‹",false,cx,|s,_|s.page=s.page.saturating_sub(1))).child(format!("{page_start:.0}–{:.0}s",page_start+12.)).child(self.button("next-roll","›",false,cx,|s,_|{if ((s.page+1) as f64)*12.<s.duration(){s.page+=1;}})).child(div().flex_1()).child(self.tr("Chỉ đọc · rê chuột để xem nốt","Read only · hover a note"))).child(div().text_sm().text_color(rgb(c.muted)).child(if self.hover.is_empty(){self.tr("Bấm nốt để tua tới vị trí đó","Click a note to seek").to_owned()}else{self.hover.clone()})).child(div().id("roll-scroll").h(px(height.min(400.))).overflow_scroll().child(piano)).into_any_element()
    }
}
impl Render for Studio{fn render(&mut self,_:&mut Window,cx:&mut Context<Self>)->impl IntoElement{let c=colors(self.dark);let valid=if self.sound_tab{self.result["kind"]=="sound"}else{self.result["kind"]=="song"};let a=&self.result["analysis"];let title=if valid{if self.sound_tab{self.result["name"].as_str().unwrap_or("Sample")}else{self.result["meta"]["name"].as_str().unwrap_or("Song")}}else if self.sound_tab{"Sound Analyzer"}else{"Chord Analysis"};let mut main=div().id("workspace").flex_1().min_w(px(0.)).overflow_y_scroll().p_4().flex().flex_col().gap_3().child(self.options(cx)).child(div().text_2xl().child(title.to_owned()));if valid {let key=if self.sound_tab{a["key"].as_str().or_else(||a["root"].as_str()).unwrap_or("Undetermined")}else{a["key"]["name"].as_str().unwrap_or("—")};main=main.child(div().flex().gap_3().text_color(rgb(c.muted)).child(format!("{}: {key}",if self.sound_tab&&a["key"].is_null(){"Root / candidate"}else{"Key"})).child(if self.sound_tab{format!("{} notes",a["events"].as_array().map_or(0,Vec::len))}else{format!("{:.2} BPM · {}",a["bpm"].as_f64().unwrap_or(0.),a["engine"].as_str().unwrap_or(""))})).child(self.player(cx)).child(if self.sound_tab{self.roll(cx)}else{self.grid(cx)});}else{main=main.child(div().p_6().rounded_lg().bg(rgb(c.panel)).border_1().border_color(rgb(c.border)).flex().flex_col().gap_3().child(self.tr("Chọn file để bắt đầu. Không cần tải model để dùng Sound Analyzer hoặc Low.","Choose a file. Sound Analyzer and Low do not require additional model weights.")).child(self.button("main-add",self.tr("Chọn file","Choose file"),true,cx,|s,_|s.choose())));}let mut footer=div().bg(rgb(c.panel)).border_t_1().border_color(rgb(c.border)).px_4().py_2().text_sm().flex().items_center().gap_2().child(self.status.clone());if self.busy{footer=footer.child(div().flex_1()).child(format!("{}%",self.progress));}
        div().size_full().bg(rgb(c.bg)).text_color(rgb(c.ink)).flex().flex_col().child(self.header(cx)).child(div().flex().flex_1().min_h(px(0.)).child(self.sidebar(cx)).child(main)).child(footer)}}
fn main(){
    let args:Vec<_>=std::env::args_os().collect();
    if args.iter().any(|a|a=="--self-test"||a=="--web"){
        let result=Backend::discover().and_then(|b|if args.iter().any(|a|a=="--self-test"){b.smoke()}else{b.classic()});
        if let Err(e)=result{eprintln!("{e}");std::process::exit(1);}return;
    }
    gpui_platform::application().run(|cx:&mut App|{let bounds=Bounds::centered(None,size(px(1250.),px(850.)),cx);cx.open_window(WindowOptions{window_bounds:Some(WindowBounds::Windowed(bounds)),..Default::default()},|_,cx|cx.new(Studio::new)).detach_and_log_err(cx);cx.activate(true);});
}
