"""Integrity/performance contracts for responsive homepage image derivatives."""
from pathlib import Path
import hashlib
import json
import re
import unittest
ROOT = Path(__file__).resolve().parents[1]

class HomepageImageContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((ROOT / 'tests/fixtures/homepage_image_assets.json').read_text())

    def test_originals_are_unchanged_and_variants_are_smaller(self):
        for item in self.manifest['sources']:
            source = ROOT / item['path']
            self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(), item['sha256'])
            self.assertEqual(source.stat().st_size, item['bytes'])
        for item in self.manifest['variants']:
            asset = ROOT / item['path']
            self.assertEqual(hashlib.sha256(asset.read_bytes()).hexdigest(), item['sha256'])
            self.assertEqual(asset.stat().st_size, item['bytes'])
            self.assertEqual((ROOT / item['source']).stat().st_size, item['source_bytes'])
            self.assertLess(asset.stat().st_size, item['source_bytes'])
            self.assertLessEqual(item['width'], item['source_width'])
            self.assertGreater(item['width'], 0)
            self.assertGreater(item['height'], 0)

    def test_configured_candidates_match_the_manifest(self):
        data = (ROOT / '_data/selected_works.yml').read_text()
        configured = re.findall(r'^    - path: (\S+)\n      width: (\d+)', data, re.M)
        expected = {item['path']: item['width'] for item in self.manifest['variants'] if item['name'] != 'avatar'}
        self.assertEqual(len(configured), len(expected))
        self.assertEqual({path: int(width) for path, width in configured}, expected)
        author = (ROOT / '_includes/author-profile.html').read_text()
        for item in self.manifest['variants']:
            if item['name'] == 'avatar':
                self.assertIn(item['path'], author)

    def test_picture_keeps_fallback_and_mobile_sizes(self):
        html = (ROOT / '_includes/selected-works.html').read_text()
        for token in ['image_sources', 'image_width', 'image_height', 'srcset=', 'sizes=', 'type="image/webp"', 'loading="lazy"', 'decoding="async"', 'prefers-reduced-motion']:
            self.assertIn(token, html)
        self.assertIn('src="{{ work.image | relative_url }}"', html)
        author = (ROOT / '_includes/author-profile.html').read_text()
        self.assertIn('fetchpriority="high"', author)
        self.assertIn('homepage-avatar-128.webp', author)
        self.assertIn('homepage-avatar-512.webp', author)
        self.assertIn('author.avatar | relative_url', author)

    def test_interaction_scripts_are_discovered_before_image_markup(self):
        head = (ROOT / '_includes/head/custom.html').read_text()
        for name in ['main.min.js', 'publication-filters.js', 'site-navigation.js']:
            self.assertRegex(head, r'<link rel="preload" as="script" href="[^\n]*' + re.escape(name) + r'[^\n]*fetchpriority="high">')

    def test_real_decoding_and_animation_timeline(self):
        from PIL import Image, ImageOps
        original_timelines = {}
        for item in self.manifest['variants']:
            with Image.open(ROOT / item['path']) as im:
                self.assertEqual(im.size, (item['width'], item['height']))
                self.assertEqual(getattr(im, 'n_frames', 1), item['frames'])
                if item['frames'] > 1:
                    durations = []
                    for frame in range(item['frames']):
                        im.seek(frame)
                        im.load()
                        durations.append(im.info['duration'])
                    self.assertEqual(durations, item['durations_ms'])
                    self.assertEqual(im.info['loop'], item['loop'])
                    if item['source'] not in original_timelines:
                        with Image.open(ROOT / item['source']) as original:
                            actual = []
                            for frame in range(getattr(original, 'n_frames', 1)):
                                original.seek(frame)
                                original.load()
                                actual.append(original.info['duration'])
                            original_timelines[item['source']] = (actual, original.info['loop'])
                    self.assertEqual((durations, im.info['loop']), original_timelines[item['source']])
                else:
                    im.load()
                    if item['encoding'] == 'lossless-resized':
                        with Image.open(ROOT / item['source']) as original:
                            ref = ImageOps.exif_transpose(original).convert('RGB').resize(im.size, Image.Resampling.LANCZOS)
                            self.assertEqual(im.convert('RGB').tobytes(), ref.tobytes())
                    elif item['encoding'] == 'quality90-alpha-preserved':
                        with Image.open(ROOT / item['source']) as original:
                            ref = ImageOps.exif_transpose(original).convert('RGBA').resize(im.size, Image.Resampling.LANCZOS)
                            self.assertEqual(im.convert('RGBA').getchannel('A').tobytes(), ref.getchannel('A').tobytes())

if __name__ == '__main__':
    unittest.main()
