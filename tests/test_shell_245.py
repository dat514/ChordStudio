import sys, unittest
from pathlib import Path
from unittest.mock import patch, Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
import desktop,startup_ui
class TestStartupChoice(unittest.TestCase):
 def test_open_mode(self):
  for mode in ('native','app','browser','exit'):
   with patch.object(startup_ui,'choose',return_value=mode) as choose,patch.object(desktop,'launch_mode') as launch:
    desktop.reopen_existing();choose.assert_called_once_with(desktop.HOME)
    if mode=='exit':launch.assert_not_called()
    else:launch.assert_called_once_with(mode)
 def test_explicit_browser(self):
  with patch.object(startup_ui,'choose') as choose,patch.object(desktop,'launch_mode') as launch:
   desktop.reopen_existing(True);choose.assert_not_called();launch.assert_called_once_with('browser')
 def test_native_dialog_fallback(self):
  import ctypes
  for answers,expected in [([6],'native'),([7],'browser'),([2,6],'app'),([2,7],'exit')]:
   fake=Mock();fake.user32.MessageBoxW.side_effect=answers
   with patch.object(ctypes,'windll',fake,create=True):self.assertEqual(startup_ui.fallback_choose('en'),expected)
