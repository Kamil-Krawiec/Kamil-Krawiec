from pathlib import Path
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

import refresh


class Profile(unittest.TestCase):
    def test_feed(self):
        html = """<a href="/yt/one">AI &amp; data</a>
        <a href="/yt/two"><small>date</small><h3>Episode 2</h3><p>Description</p></a>
        <a href="/yt/two">duplicate</a><a href="/yt/media/a.mp3">media</a>
        <a href="https://example.com">ignore</a>"""
        with patch('refresh.fetch', return_value=html):
            self.assertEqual(list(refresh.latest('yt')), [
                '- [AI &#38; data](https://kodzero.dev/yt/one)',
                '- [Episode 2](https://kodzero.dev/yt/two)'])

    def test_empty_feed(self):
        with patch('refresh.fetch', return_value='<html></html>'):
            with self.assertRaises(ValueError):
                refresh.update_readme(Path('README.md').read_text())

    def test_public_originals(self):
        with patch('refresh.fetch', return_value='[{"private":true},{"private":false,"fork":true}]'):
            with self.assertRaises(ValueError):
                refresh.repositories()

    def test_assets(self):
        source = Path('README.md').read_text()
        for marker in (refresh.START, refresh.END):
            self.assertEqual(source.count(marker), 1)
        for name in ('cover', 'github', 'wilga', 'piper', 'data', 'schedule'):
            path = Path(f'profile/{name}.svg')
            self.assertIn(str(path), source)
            self.assertEqual(ET.parse(path).getroot().tag, '{http://www.w3.org/2000/svg}svg')
