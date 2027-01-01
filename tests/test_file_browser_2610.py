"""Explorer Quick Access normalization and filtered folder previews."""
import json,sys,tempfile,unittest,subprocess
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'app'))
import file_picker as fp

class ExplorerBrowser(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        (self.root/'Subfolder').mkdir()
        for name in ('Nhạc.MP3','Song (1).mp3','Demo.wav','A.FLAC','Clip.MP4','Notes.txt','Cover.gif','model.onnx','No extension'):(self.root/name).write_bytes(b'123')
    def names(self,mode='folder',kind=None):return [r['name'] for r in fp.list_folder(str(self.root),mode,kind)['entries']]
    def test_mp3_destination_preview(self):
        r=fp.list_folder(str(self.root),'folder','mp3')['entries'];self.assertEqual([x['name'] for x in r],['Subfolder','Nhạc.MP3','Song (1).mp3']);self.assertEqual([x['kind'] for x in r],['folder','file','file']);self.assertEqual(r[1]['bytes'],3);self.assertEqual(r[1]['extension'],'.mp3')
    def test_audio_video_types(self):
        self.assertEqual(self.names('media','wav'),['Subfolder','Demo.wav']);self.assertEqual(self.names('media','video'),['Subfolder','Clip.MP4']);self.assertEqual(set(self.names('media','audio')),{'Subfolder','Nhạc.MP3','Song (1).mp3','Demo.wav','A.FLAC'})
    def test_all_files_folder_only(self):
        self.assertIn('Cover.gif',self.names('folder','all'));self.assertIn('model.onnx',self.names('folder','all'));self.assertEqual(self.names(),['Subfolder']);self.assertNotIn('Cover.gif',self.names('media'))
    def test_filter_validation(self):
        for mode,kind in [('media','all'),('media','folders'),('media','*.exe'),('folder','../x'),('folder',[]),('unknown','mp3')]:
            with self.subTest(mode=mode,kind=kind),self.assertRaises(ValueError):self.names(mode,kind)
    def test_quick_access_unicode_and_order(self):
        rows=[{'path':r'D:\FL Studio - Project','name':'FL Studio - Project'},{'path':r'C:\Nhạc\Mới','name':'Nhạc Mới'},{'path':'d:\\fl studio - project\\','name':'Duplicate'},{'path':'E:\\','name':''}]
        got=fp.normalize_quick_access(rows);self.assertEqual([x['name'] for x in got],['FL Studio - Project','Nhạc Mới','E:\\']);self.assertEqual([x['key'] for x in got],['quick']*3)
    def test_quick_access_rejects_virtual_network_and_malformed(self):
        rows=[{'path':p,'name':'bad'} for p in [r'\\server\share',r'::{679F85CB-0220-4080-B29B-5540CC05AAB6}',r'\\?\C:\path',r'C:relative',r'D:\file:stream','../x','',None,42,'C:\\bad\0name']];self.assertEqual(fp.normalize_quick_access(rows),[])
    def test_quick_access_handles_single_or_empty(self):
        self.assertEqual(fp.normalize_quick_access([]),[]);self.assertEqual(fp.normalize_quick_access({'path':r'D:\Music','name':'Music'})[0]['path'],r'D:\Music');self.assertRaises(ValueError,fp.normalize_quick_access,'error')
    def test_non_windows_fallback(self):
        if sys.platform!='win32':self.assertEqual(fp.quick_access(),{'state':'unsupported','items':[]})
    def test_shell_query_decodes_unicode_and_no_shell_window(self):
        rows=[{'path':r'D:\Music','name':'Nhạc Việt'}]
        with patch.object(fp.subprocess,'run',return_value=subprocess.CompletedProcess([],0,json.dumps(rows,ensure_ascii=False).encode('utf-8'),b'')) as run:
            result=fp._read_quick_access('powershell.exe')
        self.assertEqual(result['state'],'ok');self.assertEqual(result['items'][0]['name'],'Nhạc Việt');self.assertEqual(run.call_args.kwargs['timeout'],6);self.assertEqual(run.call_args.kwargs['creationflags'],0x08000000);self.assertNotIn('shell',run.call_args.kwargs)
    def test_shell_query_timeout_and_invalid_json(self):
        for err in (subprocess.TimeoutExpired('powershell',6),FileNotFoundError('powershell.exe')):
            with patch.object(fp.subprocess,'run',side_effect=err):self.assertEqual(fp._read_quick_access('powershell.exe'),{'state':'unavailable','items':[]})
        with patch.object(fp.subprocess,'run',return_value=subprocess.CompletedProcess([],0,b'invalid json',b'')):
            self.assertEqual(fp._read_quick_access('powershell.exe'),{'state':'unavailable','items':[]})
    def test_powershell_is_read_only(self):
        script=fp._QUICK_ACCESS_SCRIPT.lower();self.assertIn('679f85cb-0220-4080-b29b-5540cc05aab6',script);self.assertIn('isfolder',script);self.assertNotIn('invokeverb',script);self.assertNotIn('remove-item',script)

if __name__=='__main__':unittest.main()
