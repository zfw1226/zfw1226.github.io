"""Contracts for promotional homepage cards and standalone publications."""
from pathlib import Path
import re
import json
import unittest
ROOT = Path(__file__).resolve().parents[1]
SELECTED = ['rescuebench', 'edumirror', 'unrealzoo', 'comet', 'd2a', 'unrealcv']

class PublicationPageContracts(unittest.TestCase):
    def test_home_contains_only_promotional_selection(self):
        source = (ROOT / '_pages/about.md').read_text()
        self.assertIn('{% include selected-works.html %}', source)
        self.assertNotIn('includes/pub.md', source)
        self.assertIn('includes/news.md', source)
        self.assertIn('includes/honers.md', source)

    def test_selected_ids_and_original_images(self):
        data = (ROOT / '_data/selected_works.yml').read_text()
        self.assertEqual(re.findall(r'^- id: (\S+)', data, re.M), SELECTED)
        images = re.findall(r'^  image: (\S+)', data, re.M)
        self.assertEqual(len(images), len(SELECTED))
        full = (ROOT / '_pages/includes/pub.md').read_text()
        for image in images:
            self.assertTrue((ROOT / image).is_file())
            self.assertIn("src='" + image + "'", full)
        years = [int(y) for y in re.findall(r'^  year: (\d+)', data, re.M)]
        self.assertEqual(years, [2026, 2026, 2025, 2025, 2025, 2017])
        self.assertEqual(years, sorted(years, reverse=True))
        self.assertIn('label: Live Demo', data)
        self.assertIn('https://gest.bnu.edu.cn/edumirror/', data)
        self.assertIn('label: Gym', data)
        self.assertIn('https://www.modelscope.cn/organization/UnrealZoo', data)
        self.assertIn('https://huggingface.co/datasets/WuKui-buaa/RescueBench/tree/main', data)
        self.assertIn('image_static: images/publication/unrealcv-still.webp', data)
        self.assertTrue((ROOT / 'images/publication/unrealcv-still.webp').is_file())
        self.assertNotIn('GFPose', data)
        self.assertNotIn('Richelieu', data)

    def test_card_template_and_responsive_presentation(self):
        template = (ROOT / '_includes/selected-works.html').read_text()
        for required in ['site.data.selected_works', 'selected-work-card', 'work.description', 'work.links', 'work.venue', 'work.distinction', 'loading="lazy"', 'id="-publications"']:
            self.assertIn(required, template)
        self.assertIn('Research Highlights', template)
        self.assertNotIn('Selected Works', template)
        self.assertEqual(template.count("'/publications/' | relative_url"), 1)
        self.assertIn('class="selected-works-all"', template)
        self.assertIn('target="_self"', template)
        self.assertIn('role="group"', template)
        self.assertIn('source type="image/webp" media="(prefers-reduced-motion: reduce)"', template)
        css = (ROOT / 'assets/css/selected-works.css').read_text()
        self.assertRegex(css, r'grid-template-columns:\s*repeat\(3,\s*minmax\(0,\s*1fr\)\)')
        self.assertIn('@media (max-width: 68rem)', css)
        self.assertIn('repeat(2, minmax(0, 1fr))', css)
        self.assertIn('object-fit: contain', css)
        self.assertIn('prefers-reduced-motion', css)
        self.assertRegex(css, r'@media[^}]*grid-template-columns:\s*minmax\(0,\s*1fr\)')
        self.assertIn('focus-visible', css)
        self.assertRegex(css, r'\.selected-works-all\s*\{[^}]*background:\s*#[0-9a-fA-F]+')
        self.assertIn('min-height: 3rem', css)

    def test_full_page_route_reuses_complete_list(self):
        page = (ROOT / '_pages/publications.md').read_text()
        for required in ['permalink: /publications/', 'title: "Publications"', 'include_relative includes/pub.md', "'/images/' | relative_url", 'replace:', 'author_profile: true']:
            self.assertIn(required, page)
        self.assertIn("replace: 'src=\"images/'", page)
        navigation = (ROOT / '_data/navigation.yml').read_text()
        self.assertIn('url: "/publications/"', navigation)
        self.assertIn('url: "/#selected-works"', navigation)
        self.assertIn('title: "Highlights"', navigation)
        self.assertNotIn('url: "/#-publications"', navigation)

    def test_impact_channels_are_buttons_in_the_existing_link_group(self):
        data = (ROOT / '_data/selected_works.yml').read_text()
        media = json.loads((ROOT / 'tests/fixtures/highlights_impact_links.json').read_text())
        self.assertEqual(len({(row['work'], row['url']) for row in media}), len(media))
        for row in media:
            block = re.search(r'^- id: ' + re.escape(row['work']) + r'\n(.*?)(?=^- id:|\Z)', data, re.M | re.S)
            self.assertIsNotNone(block)
            assert block is not None
            self.assertIn('    - label: ' + row['label'] + '\n      url: ' + row['url'] + '\n      kind: ' + row.get('kind', 'media'), block.group())
            self.assertTrue(row['title'] and row['evidence'] and row['publisher'])
        template = (ROOT / '_includes/selected-works.html').read_text()
        self.assertNotIn('Media Coverage', template)
        self.assertIn('for link in work.links', template)

    def test_shared_assets_resolve_from_nested_route(self):
        for name in ['head.html', 'head/custom.html', 'scripts.html']:
            source = (ROOT / '_includes' / name).read_text()
            self.assertNotRegex(source, r"""(?:src|href|content)=["'](?:assets|images)/""", name)
        author = (ROOT / '_includes/author-profile.html').read_text()
        self.assertIn('author.avatar | relative_url', author)

if __name__ == '__main__':
    unittest.main()
