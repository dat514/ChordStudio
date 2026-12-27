import base64
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'app'))
import startup_ui


class SoftChooserTests(unittest.TestCase):
    def test_card_markup_and_command_size(self):
        for language in ('vi', 'en'):
            ps = startup_ui.soft_chooser(language)
            self.assertLess(len(base64.b64encode(ps.encode('utf-16-le'))), 31000)
            window = ET.fromstring(ps.split("@'\n", 1)[1].split("\n'@", 1)[0])
            self.assertEqual([n.get('Name') for n in window.iter()
                              if n.tag.endswith('}RadioButton')], ['app','native','browser'])
            self.assertIn("$script:lang='" + language + "'", ps)
