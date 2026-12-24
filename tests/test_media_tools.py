import tempfile, unittest
from pathlib import Path
import media_tools as mt

class MediaStorageTests(unittest.TestCase):
    def test_export_is_protected_and_does_not_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            parent=Path(temp); root=parent/'managed'; root.mkdir(); sid='a'*32; d=root/sid;d.mkdir();out=parent/'export';out.mkdir();(d/'audio.mp3').write_bytes(b'test audio');(d/'source.mp4').write_bytes(b'video');(d/'video.mp4').write_bytes(b'video cache')
            with self.assertRaises(ValueError):mt.export_audio(d,str(root),'My Song',root)
            first=Path(mt.export_audio(d,str(out),'My Song',root));second=Path(mt.export_audio(d,str(out),'My Song',root));self.assertNotEqual(first,second)
            self.assertEqual(mt.sizes(d)['audio'],10)
            mt.remove_song(root,sid,'video');self.assertFalse((d/'video.mp4').exists());self.assertTrue((d/'source.mp4').exists());self.assertTrue((d/'audio.mp3').exists())
            mt.remove_song(root,sid,'all');self.assertFalse(d.exists());self.assertEqual(first.read_bytes(),b'test audio');self.assertTrue(second.exists())
    def test_id_allowlist(self):
        self.assertEqual(mt.video_id('https://www.youtube.com/watch?v=dQw4w9WgXcQ'),'dQw4w9WgXcQ')
        self.assertIsNone(mt.video_id('https://youtube.com.evil.example/watch?v=dQw4w9WgXcQ'))
        self.assertIsNone(mt.video_id('https://evil.example/dQw4w9WgXcQ'))
