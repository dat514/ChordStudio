import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'app'))
import artwork


class CoverCache(unittest.TestCase):
    def test_embedded_mp3_and_wave(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            mp3 = folder / 'source.mp3'
            wav = ROOT / 'tests/fixtures/player_test.wav'
            subprocess.run([artwork.ffmpeg(), '-loglevel','error','-i',str(wav),
                            '-i',str(ROOT/'app/web/favicon.png'),'-map','0:a','-map','1:v',
                            '-c:a','libmp3lame','-c:v','copy','-id3v2_version','3',
                            '-disposition:v','attached_pic',str(mp3)],check=True)
            data = mp3.read_bytes()
            size = sum(n << (7*i) for i,n in enumerate(reversed(data[6:10])))
            tag = data[:size+10]
            with patch.object(artwork,'get',side_effect=AssertionError('local files stay local')):
                artwork.cache_cover(folder,{'ready':True})
                target = folder/'cover.jpg'
                self.assertTrue(target.read_bytes().startswith(b'\xff\xd8'))
                self.assertEqual(data,mp3.read_bytes())
                mp3.unlink()
                target.unlink()
                riff = wav.read_bytes()+b'id3 '+struct.pack('<I',len(tag))+tag+b'\0'*(len(tag)%2)
                (folder/'source.wav').write_bytes(riff[:4]+struct.pack('<I',len(riff)-8)+riff[8:])
                artwork.cache_cover(folder,{'ready':True})
                self.assertTrue(target.read_bytes().startswith(b'\xff\xd8'))

    def test_youtube_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            meta = {'ready':True,'youtube':'abcdEFG1234'}
            with patch.object(artwork,'get',return_value=b'\xff\xd8\xffdemo') as fetch:
                artwork.cache_cover(d,meta)
                artwork.cache_cover(d,meta)
                fetch.assert_called_once()
                self.assertEqual(fetch.call_args.args[0],'https://i.ytimg.com/vi/abcdEFG1234/mqdefault.jpg')
                self.assertEqual((d/'cover.jpg').read_bytes(),b'\xff\xd8\xffdemo')

    def test_no_art_and_no_video_frames_for_local_import(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d/'source.wav').write_bytes((ROOT/'tests/fixtures/player_test.wav').read_bytes())
            artwork.cache_cover(d,{'ready':True})
            self.assertFalse((d/'cover.jpg').exists())
            self.assertFalse(artwork.cover_candidate(d,{'ready':True}))
            self.assertFalse(artwork.cover_candidate(d,{'ready':True,'youtube':'../bad-id'}))
