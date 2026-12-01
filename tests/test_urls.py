"""Check URL validation without installing Home Assistant."""
import importlib.util
import pathlib
import unittest

path = pathlib.Path(__file__).resolve().parents[1] / 'custom_components/xibo_player/urls.py'
spec = importlib.util.spec_from_file_location('xibo_urls', path)
urls = importlib.util.module_from_spec(spec)
spec.loader.exec_module(urls)

class URLsTest(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(urls.normalize_url(' https://EXAMPLE.org:8088/ '), 'https://example.org:8088')
        self.assertEqual(urls.default_player_url('http://localhost:8088/'), 'http://localhost:8088/player/pwa/')
        self.assertEqual(urls.player_url('https://x/player/'), 'https://x/player/')
    def test_reject(self):
        for value in ('', 'file:///etc/passwd', 'javascript:alert(1)', 'http://user:pass@x/', 'https://x/?token=a', 'https://x/#foo', 'https://x/\nHost:bad', 'http://x:0'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                urls.normalize_url(value)

if __name__ == '__main__':
    unittest.main()
