from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from generate_identity import PALETTES, activity, probe, statistics


class IdentityDataTests(unittest.TestCase):
    def test_probe_renders_8086_stack_observation_in_all_variants(self):
        for palette in PALETTES.values():
            for mobile in (False, True):
                raw = probe(palette, mobile)
                root = ET.fromstring(raw)
                self.assertIn('0 0 420 ' if mobile else '0 0 960 ', root.attrib['viewBox'])
                self.assertIn('prefers-reduced-motion:reduce', raw)
                texts = ' '.join(node.text or '' for node in root.iter('{http://www.w3.org/2000/svg}text'))
                for token in ('nisconder', 'PUSH AX', 'FFFEh', '34h', '12h'):
                    self.assertIn(token, texts)

    def test_stats_values_and_the_metric_scope_are_visible_in_all_variants(self):
        data = dict(snapshotDate='2026-11-08', user=dict(followers=321),
                    stats=dict(publicRepositories=15, originalStars=1234, originalForks=12))
        for palette in PALETTES.values():
            for mobile in (False, True):
                root = ET.fromstring(statistics(palette, data, mobile))
                texts = [node.text for node in root.iter('{http://www.w3.org/2000/svg}text')]
                for value in ['15', '1,234', '12', '321']:
                    self.assertIn(value, texts)
                self.assertTrue(any('OWN NON-FORK' in value for value in texts))
                self.assertTrue(any('2026-11-08' in value for value in texts))

    def test_mobile_calendar_total_matches_only_the_displayed_weeks(self):
        weeks = [dict(contributionDays=[dict(date=f'2026-01-{i+1:02}', contributionCount=1,
                                          contributionLevel='FIRST_QUARTILE')]) for i in range(27)]
        data = dict(snapshotDate='2026-11-08', weeks=weeks)
        mobile = activity(PALETTES['light'], data, True)
        desktop = activity(PALETTES['light'], data, False)
        self.assertIn('26 次', mobile)
        self.assertIn('27 次贡献', desktop)
        self.assertIn('AUTO-SYNC · 2026-11-08', mobile)


if __name__ == '__main__':
    unittest.main()
