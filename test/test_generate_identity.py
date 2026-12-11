from pathlib import Path
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from emergence_theme import PALETTES, validate_svg
from generate_identity import activity, emergence, item_glyph, main as generate_identity_main, rule_band, statistics


class IdentityDataTests(unittest.TestCase):
    def test_emergence_rules_glyphs_render_valid_variants(self):
        for palette in PALETTES.values():
            for mobile in (False, True):
                raw = emergence(palette, mobile, login='dynamic-user')
                validate_svg(raw)
                root = ET.fromstring(raw)
                self.assertIn('0 0 440 ' if mobile else '0 0 1000 ', root.attrib['viewBox'])
                texts = ' '.join(node.text or '' for node in root.iter('{http://www.w3.org/2000/svg}text'))
                self.assertIn('dynamic-user', texts)

                for stage in ('online', 'owned', 'contrib', 'colophon'):
                    validate_svg(rule_band(palette, stage, mobile))
                for kind in ('tool', 'owned', 'contrib'):
                    validate_svg(item_glyph(palette, kind, mobile))

    def test_stats_values_and_the_metric_scope_are_visible_in_all_variants(self):
        data = dict(snapshotDate='2026-11-08', user=dict(followers=321),
                    stats=dict(publicRepositories=15, originalStars=1234, originalForks=12))
        for palette in PALETTES.values():
            for mobile in (False, True):
                svg = statistics(palette, data, mobile)
                validate_svg(svg)
                root = ET.fromstring(svg)
                texts = [node.text for node in root.iter('{http://www.w3.org/2000/svg}text')]
                for value in ['15', '1,234', '12', '321']:
                    self.assertIn(value, texts)
                self.assertTrue(any('非 Fork' in value for value in texts))
                self.assertTrue(any('2026-11-08' in value for value in texts))

    def test_mobile_calendar_total_matches_only_the_displayed_weeks(self):
        weeks = [dict(contributionDays=[dict(date=f'2026-01-{i+1:02}', contributionCount=1,
                                          contributionLevel='FIRST_QUARTILE')]) for i in range(27)]
        data = dict(snapshotDate='2026-11-08', weeks=weeks)
        mobile = activity(PALETTES['light'], data, True)
        desktop = activity(PALETTES['light'], data, False)
        validate_svg(mobile)
        validate_svg(desktop)
        self.assertIn('26 次', mobile)
        self.assertIn('27 次贡献', desktop)
        self.assertIn('2026-11-08', mobile)

    def test_main_generates_compact_set_and_prunes_retired_bulky_svgs(self):
        profile = {
            'snapshotDate': '2026-12-12',
            'user': {'login': 'nisconder', 'followers': 9},
            'stats': {'publicRepositories': 22, 'originalStars': 60, 'originalForks': 3},
        }
        contributions = {
            'snapshotDate': '2026-12-12',
            'totalContributions': 2,
            'weeks': [{'contributionDays': [{'date': '2026-12-12', 'contributionCount': 2, 'contributionLevel': 'FIRST_QUARTILE'}]}],
        }
        with tempfile.TemporaryDirectory() as directory:
            assets_dir = Path(directory)
            (assets_dir / 'band-online-dark.svg').write_text('<svg/>', encoding='utf-8')
            (assets_dir / 'online-8086-dark.svg').write_text('<svg/>', encoding='utf-8')
            (assets_dir / 'projects' / 'upstream' / 'Foo').mkdir(parents=True)
            (assets_dir / 'projects' / 'upstream' / 'Foo' / 'Bar-dark.svg').write_text('<svg/>', encoding='utf-8')

            generate_identity_main(profile=profile, contributions=contributions, assets_dir=assets_dir)

            self.assertTrue((assets_dir / 'emergence-dark.svg').exists())
            self.assertTrue((assets_dir / 'rule-online-dark.svg').exists())
            self.assertTrue((assets_dir / 'glyph-tool-dark.svg').exists())
            self.assertFalse((assets_dir / 'band-online-dark.svg').exists())
            self.assertFalse((assets_dir / 'online-8086-dark.svg').exists())
            self.assertFalse((assets_dir / 'projects').exists())


if __name__ == '__main__':
    unittest.main()
