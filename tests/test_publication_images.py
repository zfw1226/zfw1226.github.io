"""Coverage, preservation and real decode checks for all publication thumbnails."""
from pathlib import Path
import hashlib
import json
import re
import unittest
import yaml
from PIL import Image, ImageOps
ROOT = Path(__file__).resolve().parents[1]

class PublicationImageContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = yaml.safe_load((ROOT / '_data/publication_images.yml').read_text())
        cls.manifest = json.loads((ROOT / 'tests/fixtures/publication_image_assets.json').read_text())

    def test_complete_unique_coverage_without_editing_cards(self):
        source = (ROOT / '_pages/includes/pub.md').read_text()
        live = re.sub(r'{%\s*comment\s*%}.*?{%\s*endcomment\s*%}', '', source, flags=re.S)
        tags = re.findall(r"<img\b[^>]*src='(images/publication/[^']+)'[^>]*>", live)
        self.assertEqual(len(self.data), len(tags))
        self.assertEqual(len({r['source'] for r in self.data}), len(tags))
        self.assertEqual({r['source'] for r in self.data}, set(tags))
        self.assertEqual({r['path'] for r in self.manifest['sources']}, set(tags))
        for entry in self.data:
            self.assertEqual(live.count(entry['original_tag']), 1)
            self.assertGreater(entry['width'], 0)
            self.assertGreater(entry['height'], 0)

    def test_asset_bytes_and_configuration_are_consistent(self):
        originals = {r['path']: r for r in self.manifest['sources']}
        variants = {r['path']: r for r in self.manifest['variants']}
        self.assertEqual(len(variants), len(self.manifest['variants']))
        for row in list(originals.values()) + list(variants.values()):
            path = ROOT / row['path']
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), row['sha256'])
            self.assertEqual(path.stat().st_size, row['bytes'])
        configured = set()
        for entry in self.data:
            widths = [r['width'] for r in entry['sources']]
            self.assertEqual(widths, sorted(set(widths)))
            if widths:
                self.assertGreaterEqual(max(widths), min(400, entry['width']))
            for candidate in entry['sources']:
                row = variants[candidate['path']]
                self.assertEqual(row['source'], entry['source'])
                self.assertEqual(row['width'], candidate['width'])
                self.assertLess(row['bytes'], originals[entry['source']]['bytes'])
                configured.add(candidate['path'])
            if entry.get('still'):
                self.assertIn(entry['still'], variants)
                configured.add(entry['still'])
        self.assertEqual(configured, set(variants))

    def test_decoded_dimensions_and_source_animation_timeline(self):
        sources = {r['path']: r for r in self.manifest['sources']}
        timelines = {}
        for row in self.manifest['variants']:
            with Image.open(ROOT / row['path']) as im:
                self.assertEqual(im.size, (row['width'], row['height']))
                self.assertEqual(getattr(im, 'n_frames', 1), row['frames'])
                if row['frames'] > 1:
                    actual = []
                    for index in range(row['frames']):
                        im.seek(index)
                        im.load()
                        actual.append(im.info['duration'])
                    source = row['source']
                    if source not in timelines:
                        with Image.open(ROOT / source) as original:
                            durations = []
                            for frame in range(getattr(original, 'n_frames', 1)):
                                original.seek(frame)
                                original.load()
                                durations.append(original.info['duration'])
                            timelines[source] = (durations, original.info.get('loop'))
                    self.assertEqual((actual, im.info['loop']), timelines[source])
                    self.assertEqual(actual, row['durations_ms'])
                    self.assertEqual(sum(actual), sources[source]['duration_ms'])
                else:
                    im.load()
                    if row['encoding'] == 'lossless-resized':
                        with Image.open(ROOT / row['source']) as raw:
                            ref = ImageOps.exif_transpose(raw)
                            alpha = 'A' in ref.getbands() or 'transparency' in ref.info
                            ref = ref.convert('RGBA' if alpha else 'RGB').resize(im.size, Image.Resampling.LANCZOS)
                            self.assertEqual(im.convert(ref.mode).tobytes(), ref.tobytes())

    def test_render_only_substitution_and_progressive_markup(self):
        page = (ROOT / '_pages/publications.md').read_text()
        self.assertIn('site.data.publication_images', page)
        self.assertIn('include publication-image.html image=image', page)
        self.assertIn('alternate_tag', page)
        template = (ROOT / '_includes/publication-image.html').read_text()
        for token in ['loading="lazy"', 'decoding="async"', 'data-publication-source',
                      'width="{{ include.image.width }}"', 'height="{{ include.image.height }}"',
                      'prefers-reduced-motion', 'srcset=', 'sizes=', 'aspect-ratio:', 'include.image.source | relative_url']:
            self.assertIn(token, template)
        css = (ROOT / 'assets/css/publication-images.css').read_text()
        self.assertIn('object-fit: contain', css)
        self.assertIn('width: 100%', css)
        self.assertNotIn('object-fit: cover', css)

if __name__ == '__main__':
    unittest.main()
