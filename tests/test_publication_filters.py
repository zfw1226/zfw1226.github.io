"""Static contracts for the progressive publication browser (stdlib only)."""
import hashlib
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOPICS = {'embodied', 'vision', 'self-improving', 'social', 'tools'}


def cards(source):
    result = []
    for start in re.finditer(r"<div class='paper-box'(?:\s[^>]*)?>", source):
        depth = 0
        for tag in re.finditer(r'</?div\b[^>]*>', source[start.start():]):
            depth += -1 if tag.group().startswith('</') else 1
            if depth == 0:
                result.append(source[start.start():start.start() + tag.end()])
                break
    return result


def normalized_card(card):
    return re.sub(r"^<div class='paper-box'[^>]*>", "<div class='paper-box'>", card)


class PublicationContracts(unittest.TestCase):
    def setUp(self):
        self.source = (ROOT / '_pages/includes/pub.md').read_text()
        self.cards = cards(self.source)
        self.baseline = json.loads((ROOT / 'tests/fixtures/publication_baseline.json').read_text())

    def test_all_cards_preserved_without_duplicate_content(self):
        self.assertEqual(len(self.cards), len(self.baseline))
        observed = {}
        for card in self.cards:
            image_match = re.search(r"<img src='([^']+)'", card)
            self.assertIsNotNone(image_match)
            assert image_match is not None
            image = image_match.group(1)
            self.assertNotIn(image, observed)
            observed[image] = hashlib.sha256(normalized_card(card).encode()).hexdigest()
        self.assertEqual(observed, {r['image']: r['sha256'] for r in self.baseline})

    def test_published_cards_have_explicit_valid_year_and_topics(self):
        published = [c for c in self.cards if 'data-publication-year=' in c.split('>', 1)[0]]
        self.assertEqual(len(published), len(self.cards) - 1)
        for card in published:
            opening = card.split('>', 1)[0]
            year_match = re.search(r'data-publication-year="(\d+)"', opening)
            assert year_match is not None, opening
            year = int(year_match.group(1))
            self.assertGreaterEqual(year, 2017)
            self.assertLessEqual(year, 2027)
            topic_match = re.search(r'data-publication-topics="([^"]*)"', opening)
            assert topic_match is not None, opening
            topics = topic_match.group(1).split()
            self.assertTrue(set(topics) <= TOPICS)
            self.assertEqual(len(set(topics)), len(topics))

    def test_edumirror_is_also_a_platform(self):
        card = next(c for c in self.cards if "images/publication/edumirror.jpg" in c)
        opening = card.split('>', 1)[0]
        topic_match = re.search(r'data-publication-topics="([^"]*)"', opening)
        assert topic_match is not None
        self.assertTrue({'social', 'tools'} <= set(topic_match.group(1).split()))

    def test_bidexhands_retains_supported_domains(self):
        card = next(c for c in self.cards if "images/publication/bi-dexhands.jpg" in c)
        opening = card.split('>', 1)[0]
        topic_match = re.search(r'data-publication-topics="([^"]*)"', opening)
        assert topic_match is not None
        self.assertTrue({'embodied', 'social', 'tools'} <= set(topic_match.group(1).split()))

    def test_every_reviewed_membership_is_retained(self):
        reviewed = json.loads((ROOT / 'tests/fixtures/publication_topics.json').read_text())
        expected = {row['image']: set(row['topics']) for row in reviewed}
        actual = {}
        for card in self.cards[1:]:
            image_match = re.search(r"<img src='([^']+)'", card)
            topic_match = re.search(r'data-publication-topics="([^"]*)"', card.split('>', 1)[0])
            assert image_match is not None and topic_match is not None
            actual[image_match.group(1)] = set(topic_match.group(1).split())
        self.assertEqual(actual, expected)
        self.assertEqual(len(reviewed), len(expected))
        for row in reviewed:
            self.assertEqual(set(row['category_checks']), TOPICS)
            supported = {topic for topic, check in row['category_checks'].items() if check['matches']}
            self.assertEqual(set(row['topics']), supported)

    def test_preprint_is_retained_only_in_liquid_comment(self):
        archive = re.search(r'{%\s*comment\s*%}(.*?){%\s*endcomment\s*%}', self.source, re.S)
        self.assertIsNotNone(archive)
        assert archive is not None
        self.assertIn('# 📝 Preprints', archive.group(1))
        self.assertIn('Grasparl: Dynamic Grasping via Adversarial Reinforcement Learning', archive.group(1))
        live = re.sub(r'{%\s*comment\s*%}.*?{%\s*endcomment\s*%}', '', self.source, flags=re.S)
        self.assertNotIn('Preprints', live)
        self.assertNotIn('adv_grasp.jpg', live)
        self.assertNotIn('Grasparl', live)
        self.assertEqual(len(cards(live)), 40)
        self.assertTrue(all('data-publication-year=' in c.split('>', 1)[0] for c in cards(live)))

    def test_year_groups_are_descending_and_match_their_cards(self):
        groups = re.findall(r'<section class="publication-year-group" data-year="(\d+)"[^>]*>(.*?)</section>', self.source, re.S)
        self.assertTrue(groups)
        years = [int(y) for y, _ in groups]
        self.assertEqual(years, sorted(set(years), reverse=True))
        total = 0
        for year, body in groups:
            group_cards = cards(body)
            self.assertTrue(group_cards)
            total += len(group_cards)
            for card in group_cards:
                self.assertIn('data-publication-year="' + year + '"', card.split('>', 1)[0])
        self.assertEqual(total, len(self.cards) - 1)

    def test_native_controls_are_labelled_and_progressive(self):
        controls = (ROOT / '_includes/publication-filters.html').read_text()
        self.assertRegex(controls, r'id="publication-filters"[^>]*\bhidden')
        for end in ['from', 'to']:
            self.assertIn('for="publication-year-' + end + '"', controls)
            self.assertIn('id="publication-year-' + end + '"', controls)
        self.assertIn('type="button"', controls)
        self.assertIn('aria-live="polite"', controls)
        self.assertIn('{% include publication-filters.html %}', self.source)

    def test_topic_labels_fit_mobile_grid_and_desktop_row(self):
        controls = (ROOT / '_includes/publication-filters.html').read_text()
        labels = re.findall(r'<button[^>]+data-publication-topic="([^"]+)"[^>]*>([^<]+)</button>', controls)
        self.assertEqual(labels, [('all', 'All'), ('embodied', 'Embodied AI'),
                                  ('vision', 'Computer Vision'), ('self-improving', 'Self-Improving Agents'),
                                  ('social', 'Social Intelligence'), ('tools', 'Tools &amp; Benchmarks')])
        css = (ROOT / 'assets/css/publication-filters.css').read_text()
        self.assertRegex(css, r'\.publication-topic-buttons\s*\{[^}]*flex-wrap:\s*nowrap;')
        self.assertRegex(css, r'\.publication-topic-buttons\s*\{[^}]*overflow-x:\s*auto;')
        self.assertIn('@media (max-width: 767px)', css)
        self.assertIn('grid-template-columns: repeat(2, minmax(0, 1fr))', css)
        self.assertIn('grid-template-columns: repeat(3, minmax(0, 1fr))', css)
        self.assertIn('white-space: normal', css)
        self.assertIn('min-height: 44px', css)

    def test_cached_runtime_assets_are_versioned_by_content(self):
        for file, include in [('assets/css/publication-filters.css', '_includes/head/custom.html'),
                              ('assets/js/publication-filters.js', '_includes/scripts.html'),
                              ('assets/css/selected-works.css', '_includes/head/custom.html'),
                              ('assets/css/site-navigation.css', '_includes/head/custom.html'),
                              ('assets/js/site-navigation.js', '_includes/scripts.html'),
                              ('assets/js/main.min.js', '_includes/scripts.html'),
                              ('assets/js/main.min.js', '_includes/head/custom.html'),
                              ('assets/js/publication-filters.js', '_includes/head/custom.html'),
                              ('assets/js/site-navigation.js', '_includes/head/custom.html'),
                              ('assets/css/publication-images.css', '_includes/head/custom.html')]:
            digest = hashlib.sha256((ROOT / file).read_bytes()).hexdigest()[:12]
            expected = "'/" + file + "' | relative_url }}?v=" + digest
            self.assertIn(expected, (ROOT / include).read_text())

    def test_tail_does_not_leak_duplicate_text_or_closing_divs(self):
        self.assertNotIn('</div>UE4).', self.source)
        self.assertEqual(len(re.findall(r'<div\b', self.source)), self.source.count('</div>'))


if __name__ == '__main__':
    unittest.main()
