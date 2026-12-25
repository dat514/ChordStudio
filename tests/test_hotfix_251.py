import json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch,Mock,MagicMock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
import pip_compat,sound_ai,desktop_services,native_view

class HotfixTests(unittest.TestCase):
    def test_legacy_pip_uses_on(self):
        with patch.object(pip_compat.subprocess,'run',return_value=Mock(returncode=0,stdout='  --progress-bar <progress_bar>\n      [on, off] (default: on)\n  --other raw')) as run:
            cmd=pip_compat.install_command(r'D:\Language Tool\Python\python.exe')
            self.assertEqual(cmd[-2:],['--progress-bar','on']);self.assertEqual(run.call_args.kwargs['env']['PIP_PROGRESS_BAR'],'on')
            self.assertEqual(cmd[0],r'D:\Language Tool\Python\python.exe')
    def test_modern_pip_uses_raw(self):
        with patch.object(pip_compat.subprocess,'run',return_value=Mock(returncode=0,stdout='  --progress-bar <progress_bar>\n       [auto, on, off, raw]\n  --other')):
            self.assertEqual(pip_compat.install_command('python')[-1],'raw')
    def test_probe_failure_falls_back(self):
        with patch.object(pip_compat.subprocess,'run',side_effect=OSError('missing pip')):
            self.assertEqual(pip_compat.install_command('python')[-1],'on')
    def test_sound_reuses_partial_venv_and_no_raw(self):
        for name in sound_ai.NAMES:
            with self.subTest(name=name),tempfile.TemporaryDirectory() as td:
                root=Path(td);py=sound_ai.python_path(root,name);py.parent.mkdir(parents=True);py.touch()
                def cmd(python):return [str(python),'-m','pip','install','--progress-bar','on']
                with patch('builtins.input',return_value='y'),patch.object(sound_ai,'ready',return_value=False),patch.object(sound_ai,'install_command',side_effect=cmd),patch.object(sound_ai.subprocess,'run') as run,patch.object(sound_ai,'verify') as verify:
                    sound_ai.setup(root,name)
                    calls=[c.args[0] for c in run.call_args_list]
                    self.assertTrue(any('install' in c for c in calls));self.assertTrue(all('raw' not in c and 'venv' not in c for c in calls));verify.assert_called_once_with(root,name)
    def test_real_progress_parser(self):
        r=desktop_services.progress_line('Progress 10 of 100',{'file':'a.whl'})
        self.assertEqual((r['file'],r['done'],r['total']),('a.whl',10,100))
    def test_native_passes_icon_path(self):
        fake=MagicMock();fake.settings={};winforms=Mock(renderer='edgechromium')
        with tempfile.TemporaryDirectory() as td,patch.dict(sys.modules,{'webview':fake,'webview.platforms':Mock(winforms=winforms),'webview.platforms.winforms':winforms}),patch.object(sys,'argv',['native_view.py',str(Path(td)/'profile'),str(Path(td)/'ready')]):
            native_view.main()
            icon=Path(fake.start.call_args.kwargs['icon']);self.assertTrue(icon.is_file());self.assertEqual(icon.name,'favicon.ico');version=json.loads((Path(__file__).resolve().parents[1]/'app/version.json').read_text());self.assertIn(version['version'],fake.create_window.call_args.args[0]);self.assertEqual('TEST' in fake.create_window.call_args.args[0],version['channel']!='stable')

if __name__=='__main__':unittest.main()
