import io,json,os,subprocess,sys,tempfile,threading,unittest,urllib.request,urllib.error,wave,struct
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'app'))
import media_tools as mt, file_picker as fp
from analysis_engine import ffmpeg

class ExportTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.managed=self.root/'data';self.managed.mkdir();self.song=self.managed/'song';self.song.mkdir();self.out=self.root/'Nhac tieng Viet';self.out.mkdir();self.exe=ffmpeg()
        self.wav=self.root/'tone.wav'
        with wave.open(str(self.wav),'wb') as w:
            w.setparams((1,2,22050,0,'NONE','not compressed'))
            import math
            w.writeframes(struct.pack('<'+'h'*22050,*[int(5000*math.sin(2*math.pi*440*i/22050)) for i in range(22050)]))
    def encode(self,target,codec='libmp3lame',fmt='mp3'):
        subprocess.run([self.exe,'-nostdin','-v','error','-y','-i',str(self.wav),'-c:a',codec,'-f',fmt,str(target)],check=True,capture_output=True)
    def export(self,name='Bai hat #1'):
        p=Path(mt.export_audio(self.song,str(self.out),name,self.managed,self.exe));self.assertTrue(p.is_file());self.assertEqual(p.suffix,'.mp3');self.assertTrue(p.stat().st_size>100)
        subprocess.run([self.exe,'-nostdin','-v','error','-xerror','-f','mp3','-i',str(p),'-f','null','-'],check=True,capture_output=True)
        return p
    def test_real_mp3_and_duplicate_no_overwrite(self):
        self.encode(self.song/'audio.mp3');p=self.export('庭花记 – Tình yêu.mp3');old=p.read_bytes();q=self.export('庭花记 – Tình yêu.mp3');self.assertEqual(q.name,'庭花记 – Tình yêu (1).mp3');self.assertEqual(p.read_bytes(),old)
    def test_wav_named_mp3_reencoded(self):
        (self.song/'audio.mp3').write_bytes(self.wav.read_bytes());self.assertEqual(self.export('demo.gif').name,'demo.mp3')
    def test_gif_cache_fallback_to_original(self):
        (self.song/'audio.mp3').write_bytes(b'GIF89a'+b'\0'*100);(self.song/'source.wav').write_bytes(self.wav.read_bytes());self.export('bad cache')
        self.assertTrue((self.song/'audio.mp3').read_bytes().startswith(b'GIF'))
    def test_gif_only_no_phantom(self):
        (self.song/'audio.mp3').write_bytes(b'GIF89a'+b'\0'*100)
        with self.assertRaisesRegex(ValueError,'playable MP3'):self.export()
        self.assertEqual(list(self.out.iterdir()),[])
    def test_missing_cache_original_available(self):
        (self.song/'source.wav').write_bytes(self.wav.read_bytes());self.export()
    def test_invalid_path_and_managed_dir(self):
        self.encode(self.song/'audio.mp3')
        for p in ('', 'relative','missing/path',str(self.managed),str(self.song),str(self.out/'does-not-exist')):
            with self.subTest(p=p),self.assertRaises(ValueError):mt.export_audio(self.song,p,'x',self.managed,self.exe)
    def test_windows_reserved_name_and_extra_extension(self):
        self.encode(self.song/'audio.mp3');self.assertEqual(self.export('CON.mp3.gif').name,'Song_CON.mp3')
    def test_parallel_unique(self):
        self.encode(self.song/'audio.mp3')
        with ThreadPoolExecutor(max_workers=3) as pool:paths=list(pool.map(lambda _:self.export('same'),range(3)))
        self.assertEqual({p.name for p in paths},{'same.mp3','same (1).mp3','same (2).mp3'})
    def test_failed_visibility_does_not_leave_duplicate(self):
        self.encode(self.song/'audio.mp3');existing=self.out/'name.mp3';existing.write_bytes(b'KEEP')
        with patch.object(fp,'ensure_visible',side_effect=OSError('failure')),self.assertRaises(OSError):self.export('name')
        self.assertEqual(existing.read_bytes(),b'KEEP');self.assertEqual(list(self.out.iterdir()),[existing])
    def test_folder_list_navigation_creation_and_media_filter(self):
        (self.out/'sub').mkdir();(self.out/'music.wav').write_bytes(self.wav.read_bytes());(self.out/'not-a-song.gif').write_bytes(b'GIF89a');(self.out/'notes.txt').write_text('no')
        self.assertEqual([r['name'] for r in fp.list_folder(str(self.out))['entries']],['sub'])
        listing=fp.list_folder(str(self.out),'media');self.assertEqual([r['name'] for r in listing['entries']],['sub','music.wav']);self.assertEqual(listing['parent'],str(self.root.resolve()))
        p=Path(fp.new_folder(str(self.out),'Thu muc mới'));self.assertTrue(p.is_dir());self.assertEqual(fp.media_path(str(self.out/'music.wav')),self.out/'music.wav')
        for n in ('..','../escape','a/b','CON','bad.','bad:',''):
            with self.subTest(n=n),self.assertRaises(ValueError):fp.new_folder(str(self.out),n)
        with self.assertRaises(ValueError):fp.media_path(str(self.out/'not-a-song.gif'))
        with self.assertRaises(ValueError):fp.list_folder('relative')
    def test_api_real_export_receipt_and_local_security(self):
        import server
        self.encode(self.song/'audio.mp3');sid='a'*32;self.song.rename(self.managed/sid);d=self.managed/sid
        (d/'meta.json').write_text(json.dumps({'id':sid,'name':'Test song','ready':False}));(self.managed/'library').mkdir()
        with patch.object(server,'DATA',self.managed),patch.object(server,'LIBRARY',self.managed/'library'):
            httpd=server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler);thread=threading.Thread(target=httpd.serve_forever,daemon=True);thread.start()
            base='http://127.0.0.1:'+str(httpd.server_port)
            def post(path,obj,headers=None):
                req=urllib.request.Request(base+path,data=json.dumps(obj).encode(),headers={'Content-Type':'application/json','X-ChordStudio':'1',**(headers or {})});return urllib.request.urlopen(req,timeout=20)
            try:
                with post('/api/storage/export-mp3',{'songId':sid,'path':str(self.out),'confirmed':True}) as res:r=json.load(res)
                self.assertTrue(r['verified']);self.assertEqual(r['format'],'MP3');self.assertEqual(r['bytes'],Path(r['path']).stat().st_size);self.assertEqual(r['folder'],str(self.out.resolve()))
                with post('/api/desktop/files/list',{'path':str(self.out),'mode':'media'}) as res:self.assertEqual(json.load(res)['entries'][0]['name'],'Test song.mp3')
                with post('/api/desktop/files/media',{'path':r['path'],'confirmed':True}) as res:self.assertEqual(res.read(),Path(r['path']).read_bytes())
                for headers in ({'X-ChordStudio':'0'},{'Origin':'https://example.com'}):
                    with self.assertRaises(urllib.error.HTTPError) as e:post('/api/desktop/files/list',{'path':str(self.out)},headers)
                    self.assertEqual(e.exception.code,403)
                with self.assertRaises(urllib.error.HTTPError) as e:post('/api/desktop/files/new-folder',{'parent':str(self.out),'name':'unauthorized'})
                self.assertEqual(e.exception.code,400)
            finally:httpd.shutdown();httpd.server_close();thread.join()

if __name__=='__main__':unittest.main()
