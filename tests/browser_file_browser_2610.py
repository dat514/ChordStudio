"""Real local server + Chromium: folder modal, verified MP3 receipt, source picker.
Run CHROMIUM_PATH=/usr/bin/chromium python tests/browser_file_browser_2610.py
"""
import os,sys,tempfile,time,threading,shutil,subprocess,json,base64,urllib.request,urllib.error
from bs4 import BeautifulSoup
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'app'))
with tempfile.TemporaryDirectory(prefix='cs2610-') as tmp:
    root=Path(tmp);home=root/'home';os.environ.update(CHORDSTUDIO_HOME=str(home),CHORDSTUDIO_DATA=str(home/'data'),CHORDSTUDIO_ENGINE_DIR=str(home/'engines'))
    import server,file_picker as fp
    sid='a'*32;d=server.LIBRARY/sid;d.mkdir();out=root/'Music';out.mkdir();(out/'Other').mkdir()
    sample=root/'A3 test.wav';shutil.copyfile(ROOT/'tests'/'fixtures'/'pitch_demo.wav',sample);shutil.copyfile(sample,d/'source.wav');(d/'audio.mp3').write_bytes(b'GIF89a'+b'\0'*100)
    (d/'meta.json').write_text(json.dumps({'id':sid,'name':'Demo export – Tình yêu','filename':'Demo.wav','ready':True,'duration':4,'bpm':120,'key':'A minor','analysisEngine':'Local'}),encoding='utf-8')
    # Windows Shell enumeration and Explorer dispatch are mocked on Linux.
    # The API, filesystem, browser, FFmpeg and DSP are real.
    for name,size in [('Already exported.MP3',1234),('Piano loop.wav',352844),('Video.mp4',1024),('Cover.gif',128)]:
        (out/name).write_bytes(b'0'*size)
    pin=root/'FL Studio - Project';pin.mkdir();extra=root/'Game';extra.mkdir()
    pins=[{'key':'quick','name':'FL Studio - Project','path':str(pin)},{'key':'quick','name':'Music','path':str(out)}]
    def quick():return {'state':'ok','items':list(pins)}

    revealed=[]
    def reveal(path,select=True):
        assert Path(path).is_file() and Path(path).suffix=='.mp3';revealed.append((path,select));return {'ok':True,'path':path}
    with patch.object(fp,'default_folder',return_value=out),patch.object(fp,'reveal_export',side_effect=reveal),patch.object(fp,'quick_access',side_effect=quick):
        httpd=server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler);thread=threading.Thread(target=httpd.serve_forever,daemon=True);thread.start();base='http://127.0.0.1:'+str(httpd.server_port)
        try:
            with sync_playwright() as p:
                b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':1440,'height':900});pg.set_default_timeout(10000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
                # Some CI browsers prohibit localhost navigation. Inline the exact
                # HTML/CSS/JS and bridge fetch to real loopback HTTP using urllib.
                # The exporter, file chooser, media reader and DSP are not mocked.
                calls=[]
                def bridge(path,method,headers,body):
                    path=str(path)
                    if path=='/api/desktop/release':return {'status':200,'type':'application/json','body':base64.b64encode(json.dumps({'state':'ok','current':'2.6.10','latest':'2.6.10','available':False}).encode()).decode()}
                    if not path.startswith('/api/'):return {'status':404,'type':'application/json','body':'e30='}
                    req=urllib.request.Request(base+path,data=base64.b64decode(body) if body is not None else None,headers=headers,method=method)
                    try:res=urllib.request.urlopen(req,timeout=120)
                    except urllib.error.HTTPError as e:res=e
                    with res:raw=res.read();status=res.status;typ=res.headers.get('Content-Type','application/octet-stream')
                    calls.append((path,status,raw if typ.startswith('application/json') else b''));return {'status':status,'type':typ,'body':base64.b64encode(raw).decode()}
                pg.expose_function('localHttp',bridge)
                web=ROOT/'app'/'web';html=BeautifulSoup((web/'index.html').read_text(),'html.parser')
                html.select_one('.logo img')['src']='data:image/png;base64,'+base64.b64encode((web/'favicon.png').read_bytes()).decode()
                for script in html.find_all('script',src=True):script.string=(web/script['src'].split('?')[0]).read_text().replace('</script','<\\/script');del script['src']
                for link in html.find_all('link',rel='stylesheet'):
                    css=html.new_tag('style');css.string=(web/link['href'].split('?')[0]).read_text();link.replace_with(css)
                hook=html.new_tag('script');hook.string="""(()=>{const store=new Map();Object.defineProperty(window,'localStorage',{value:{getItem:k=>store.get(k)||null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}});window.fetch=async(u,o={})=>{let body=o.body??null;if(body instanceof Blob){const bytes=new Uint8Array(await body.arrayBuffer());let str='';for(let i=0;i<bytes.length;i+=8192)str+=String.fromCharCode(...bytes.subarray(i,i+8192));body=btoa(str)}else if(body!==null){const bytes=new TextEncoder().encode(body);let str='';for(const b of bytes)str+=String.fromCharCode(b);body=btoa(str)}const r=await localHttp(String(u),o.method||'GET',o.headers||{},body);const bytes=Uint8Array.from(atob(r.body),c=>c.charCodeAt(0));return new Response(bytes,{status:r.status,headers:{'Content-Type':r.type}})}})();""";html.head.insert(0,hook)
                pg.set_content(str(html));pg.wait_for_timeout(500);print('PAGE ERRORS',errors,flush=True);pg.wait_for_function('typeof document.getElementById("saveMP3").onclick === "function"',timeout=3000)
                pg.evaluate('m=>{song=m;document.getElementById("saveMP3").click()}',{'id':sid,'name':'Demo export – Tình yêu','ready':True});expect(pg.locator('#audioExportPath')).to_have_value(str(out));pg.locator('#browseAudioExport').click();expect(pg.locator('#localPicker')).to_be_visible();expect(pg.locator('#pickerPath')).to_have_value(str(out));expect(pg.locator('.pickerEntry').filter(has_text='Other')).to_be_visible()
                assert pg.evaluate("()=>document.querySelector('#localPicker').matches(':modal') && document.querySelector('#exportAudioDialog').matches(':modal')")
                # Quick Access comes from API, refreshes without closing the modal.
                expect(pg.locator('#pickerQuick .pickerPlace')).to_have_count(2)
                expect(pg.locator('#pickerFileType')).to_have_value('mp3')
                expect(pg.locator('.pickerEntry').filter(has_text='Already exported.MP3')).to_be_visible()
                expect(pg.locator('.pickerEntry').filter(has_text='Piano loop.wav')).to_have_count(0)
                pg.locator('#pickerFileType').select_option('wav');expect(pg.locator('.pickerEntry').filter(has_text='Piano loop.wav')).to_be_visible();expect(pg.locator('.pickerEntry').filter(has_text='Already exported.MP3')).to_have_count(0)
                pg.locator('#pickerFileType').select_option('all');expect(pg.locator('.pickerEntry').filter(has_text='Cover.gif')).to_be_visible()
                pg.locator('#pickerFileType').select_option('mp3');expect(pg.locator('.pickerEntry').filter(has_text='Already exported.MP3')).to_be_visible()
                pg.locator('.pickerEntry').filter(has_text='Already exported.MP3').click();expect(pg.locator('#pickerSelect')).to_be_enabled();expect(pg.locator('#pickerSelection')).to_have_text(str(out));assert pg.locator('#localPicker').is_visible()
                pg.locator('#pickerQuick .pickerPlace').filter(has_text='FL Studio - Project').click();expect(pg.locator('#pickerPath')).to_have_value(str(pin))
                pg.locator('#pickerBack').click();expect(pg.locator('#pickerPath')).to_have_value(str(out));pg.locator('#pickerForward').click();expect(pg.locator('#pickerPath')).to_have_value(str(pin))
                pins.append({'key':'quick','name':'Game','path':str(extra)});pg.locator('#pickerQuickRefresh').click();expect(pg.locator('#pickerQuick .pickerPlace')).to_have_count(3)
                pg.locator('#pickerQuick .pickerPlace').filter(has_text='Music').click();expect(pg.locator('#pickerPath')).to_have_value(str(out));(out/'Fresh.mp3').write_bytes(b'new');pg.locator('#pickerRefresh').click();expect(pg.locator('.pickerEntry').filter(has_text='Fresh.mp3')).to_be_visible()
                # Navigation, filtering, creation, keyboard cancellation and focus.

                pg.locator('#pickerFilter').fill('no match');expect(pg.locator('.pickerEntry')).to_have_count(0);pg.locator('#pickerFilter').fill('');pg.locator('.pickerEntry').filter(has_text='Other').click();expect(pg.locator('#pickerPath')).to_have_value(str(out/'Other'));pg.locator('#pickerUp').click();expect(pg.locator('#pickerPath')).to_have_value(str(out));pg.locator('#pickerNew').click();pg.locator('#pickerNewName').fill('Exports');pg.locator('#pickerMake').click();expect(pg.locator('#pickerPath')).to_have_value(str(out/'Exports'));assert (out/'Exports').is_dir();pg.locator('#pickerSelect').click();expect(pg.locator('#localPicker')).not_to_be_visible();expect(pg.locator('#audioExportPath')).to_have_value(str(out/'Exports'))
                pg.locator('#browseAudioExport').click();expect(pg.locator('#localPicker')).to_be_visible();pg.keyboard.press('Escape');expect(pg.locator('#localPicker')).not_to_be_visible();expect(pg.locator('#exportAudioDialog')).to_be_visible();expect(pg.locator('#audioExportPath')).to_have_value(str(out/'Exports'))
                pg.locator('#confirmAudioExport').click();expect(pg.locator('#exportReceipt')).to_be_visible(timeout=30000)
                _,status,raw=next(x for x in reversed(calls) if x[0]=='/api/storage/export-mp3');r=json.loads(raw);assert status==200 and r['verified'] and r['format']=='MP3',r;target=Path(r['path']);assert target.is_file();expect(pg.locator('#exportReceiptPath')).to_have_value(str(target));assert target.parent==out/'Exports';assert target.read_bytes()[:6]!=b'GIF89a';subprocess.run([server.ffmpeg(),'-v','error','-xerror','-f','mp3','-i',str(target),'-f','null','-'],check=True,capture_output=True)
                # Explorer controls use the exact path, even if OS dispatch is mocked.
                pg.evaluate("()=>{$('revealExport').disabled=$('openExportFolder').disabled=false}")
                for button,select in [('revealExport',True),('openExportFolder',False)]:
                    pg.locator('#'+button).click();
                    for _ in range(40):
                        pg.wait_for_timeout(50)
                        if revealed and revealed[-1]==(str(target),select):break
                    assert revealed[-1]==(str(target),select)
                pg.locator('#confirmAudioExport').click();expect(pg.locator('#appConfirm')).to_be_visible();pg.locator('#confirmCancel').click();assert len(list(target.parent.glob('*.mp3')))==1
                pg.locator('#confirmAudioExport').click();pg.locator('#confirmAccept').click();expect(pg.locator('#exportReceiptPath')).to_have_value(str(target.with_name(target.stem+' (1).mp3')),timeout=30000);assert len(list(target.parent.glob('*.mp3')))==2
                # Capture real UI with path anonymized for public documentation.
                pg.evaluate("()=>{$('exportReceiptPath').value='D:\\\\Music\\\\Exports\\\\Demo export – Tình yêu (1).mp3';$('audioExportPath').value='D:\\\\Music\\\\Exports'}")
                if os.environ.get('CS_CAPTURE'):pg.screenshot(path=str(ROOT/'docs'/'images'/'export-mp3-dark.png'))
                pg.locator('#audioExportPath').fill(str(out));pg.locator('#browseAudioExport').click();expect(pg.locator('#pickerPath')).to_have_value(str(out));pg.wait_for_timeout(250)
                if os.environ.get('CS_CAPTURE'):
                    # Example pinned folders, not the user's actual Explorer history.
                    pg.evaluate("""(sample)=>{const q=$('pickerQuick'),template=q.querySelector('.pickerPlace').cloneNode(true);q.replaceChildren(...sample.names.map(x=>{let b=template.cloneNode(true);b.querySelector('.pickerName').textContent=x;b.title=sample.drive+x;b.classList.toggle('current',x==='Music');return b}));$('pickerQuickStatus').textContent='Từ Explorer · dữ liệu demo';const common=$('pickerPlaces');common.replaceChildren(...sample.common.map(x=>{let b=template.cloneNode(true);b.querySelector('.pickerName').textContent=x;b.classList.remove('current');return b}));$('pickerPath').value=sample.path;$('pickerSelection').textContent=sample.path;}""",{'names':['Apps','Attachments','Desktop','Music','Pictures','Videos','Game','Git Clone Folder','FL Studio - Project','FL Studio Installer'],'drive':'D:'+chr(92),'common':['Desktop','Downloads','Documents','Pictures','Music','Videos','C:'+chr(92),'D:'+chr(92)],'path':'D:'+chr(92)+'Music'})
                    pg.screenshot(path=str(ROOT/'docs'/'images'/'file-picker-dark.png'))
                    pg.evaluate('(path)=>{$("pickerPath").value=path}',str(out))
                # Confirm modal geometry and theme on smaller widths.
                for width,height in [(1440,900),(1024,768),(768,900),(390,844)]:
                    pg.set_viewport_size({'width':width,'height':height});pg.wait_for_timeout(120);box=pg.locator('#localPicker').bounding_box();assert box['x']>=0 and box['x']+box['width']<=width+1 and box['y']>=0 and box['y']+box['height']<=height+1,(width,box)
                pg.keyboard.press('Escape');pg.locator('#cancelAudioExport').click();pg.set_viewport_size({'width':1440,'height':900});pg.evaluate("()=>savePref('mediaPickerFolder',"+json.dumps(str(root))+")");pg.locator('#navSound').click();pg.locator('#soundMode').select_option('mono');pg.locator('#soundQuality').select_option('dsp');pg.locator('#soundChoose').click();expect(pg.locator('#pickerPath')).to_have_value(str(root));pg.locator('#pickerFileType').select_option('mp3');expect(pg.locator('.pickerEntry').filter(has_text='A3 test.wav')).to_have_count(0);pg.locator('#pickerFileType').select_option('wav');expect(pg.locator('.pickerEntry').filter(has_text='A3 test.wav')).to_be_visible();pg.locator('.pickerEntry').filter(has_text='A3 test.wav').click();expect(pg.locator('#pickerSelect')).to_be_enabled();pg.locator('#pickerSelect').click();expect(pg.locator('#soundStatus')).to_have_attribute('data-state','done',timeout=40000);assert pg.locator('.soundNote').count()>0
                assert not errors,errors;print('PASS Quick Access loading and refresh + filtered MP3 preview + audio filters + back/forward/up/refresh + folder creation + real MP3 export + duplicate confirm + 4 viewports + actual Sound Analyzer selection');b.close()
        finally:httpd.shutdown();httpd.server_close();thread.join()
