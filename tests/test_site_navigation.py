"""Contracts for the accessible, responsive academic masthead."""
from pathlib import Path
import re
import unittest
ROOT = Path(__file__).resolve().parents[1]

class NavigationContracts(unittest.TestCase):
    def test_service_is_reachable_from_both_pages(self):
        data = (ROOT / '_data/navigation.yml').read_text()
        self.assertIn('title: "Professional Service"', data)
        self.assertIn('url: "/#-professional-service"', data)
        self.assertIn('# 💻 Professional Service', (ROOT / '_pages/includes/others.md').read_text())

    def test_brand_and_accessible_menu_replace_greedy_navigation(self):
        html = (ROOT / '_includes/masthead.html').read_text()
        for required in ['Fangwei Zhong', 'id="primary-nav"', 'aria-label="Main navigation"',
                         'aria-controls="site-nav-links"', 'aria-expanded="false"', 'hidden',
                         'data-nav-link', 'target="_self"']:
            self.assertIn(required, html)
        self.assertNotIn('greedy-nav', html)
        self.assertNotIn('id="site-nav"', html)
        self.assertNotIn('visible-links', html)
        self.assertNotIn('hidden-links', html)

    def test_legacy_greedy_navigation_has_missing_dom_guard(self):
        source = (ROOT / 'assets/js/plugins/jquery.greedy-navigation.js').read_text()
        bundle = (ROOT / 'assets/js/main.min.js').read_text()
        self.assertIn('if (!$nav.length || !$btn.length || !$vlinks.length || !$hlinks.length) return;', source)
        self.assertIn('if(!$nav.length||!$btn.length||!$vlinks.length||!$hlinks.length)return;', bundle)

    def test_script_supports_keyboard_state_and_progressive_enhancement(self):
        js = (ROOT / 'assets/js/site-navigation.js').read_text()
        for required in ['aria-expanded', 'aria-current', 'Escape', 'data-nav-ready',
                         'requestAnimationFrame', 'prefers-reduced-motion', 'stopImmediatePropagation']:
            self.assertIn(required, js)
        css = (ROOT / 'assets/css/site-navigation.css').read_text()
        for required in ['focus-visible', 'prefers-reduced-motion', '[aria-current]',
                         'data-nav-ready', 'backdrop-filter', 'site-brand']:
            self.assertIn(required, css)
        self.assertIn('if (!sections.length || open) return;', js)
        self.assertIn('max-width: 68rem', css)
        self.assertNotIn('display: none !important', css)

if __name__ == '__main__':
    unittest.main()
