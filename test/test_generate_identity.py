import copy
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from emergence_theme import PALETTES, load_profile_config, validate_svg
from generate_identity import ONLINE_PLATES, activity, emergence, main as generate_identity_main, online_plate, section_band, statistics


class IdentityDataTests(unittest.TestCase):
    def test_emergence_bands_and_online_plates_render_valid_variants(self):
        for palette in PALETTES.values():
            for mobile in (False, True):
                raw = emergence(palette, mobile, login='dynamic-user')
                validate_svg(raw)
                root = ET.fromstring(raw)
                self.assertIn('0 0 440 ' if mobile else '0 0 1000 ', root.attrib['viewBox'])
                texts = ' '.join(node.text or '' for node in root.iter('{http://www.w3.org/2000/svg}text'))
                self.assertIn('dynamic-user', texts)

                band_svg = section_band(palette, mobile, '02', '自有作品', '由 nisconder 原创开发与维护', 'vermilion')
                validate_svg(band_svg)

                for kind, title, summary, cta, flip in ONLINE_PLATES:
                    plate = online_plate(palette, mobile, kind, title, summary, cta, flip=flip)
                    validate_svg(plate)
                    self.assertIn(title, plate)

                custom = online_plate(palette, mobile, 'prism', 'Custom Tool', '动态新增的浏览器工具。', '打开 ↗', flip=True, uid='custom-tool')
                validate_svg(custom)
                self.assertIn('Custom Tool', custom)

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

    def test_online_tools_and_sections_support_add_modify_and_remove_without_stale_svgs(self):
        base_config = copy.deepcopy(load_profile_config())
        profile = {
            'snapshotDate': '2026-12-12',
            'user': {'login': 'nisconder', 'followers': 9},
            'stats': {'publicRepositories': 22, 'originalStars': 60, 'originalForks': 3},
            'repositories': [
                {'name': '8086-step-lab', 'description': 'Updated 8086 lab live description.', 'isArchived': False},
                {'name': 'paste-xray', 'description': 'stale', 'isArchived': True},
                {'name': 'pack-receipt', 'description': 'Inspect and compare npm tarballs locally. A browser-only release receipt with file diffs and a thermal-printer UI.', 'isArchived': False},
            ],
        }
        contributions = {
            'snapshotDate': '2026-12-12',
            'totalContributions': 2,
            'weeks': [{'contributionDays': [{'date': '2026-12-12', 'contributionCount': 2, 'contributionLevel': 'FIRST_QUARTILE'}]}],
        }
        config = copy.deepcopy(base_config)
        config['sections']['online']['title'] = '在线工坊'
        config['onlineTools'].append({
            'id': 'lab-extra',
            'url': 'https://nisconder.pages.dev/lab-extra/',
            'title': 'Extra Signal Lab',
            'summary': '动态配置新增的纯网页入口。',
            'cta': '立即打开 ↗',
            'motif': 'prism',
        })
        with tempfile.TemporaryDirectory() as directory:
            assets_dir = Path(directory)
            generate_identity_main(profile=profile, contributions=contributions, config=config, assets_dir=assets_dir)
            self.assertTrue((assets_dir / 'online-lab-extra-dark.svg').exists())
            self.assertFalse((assets_dir / 'online-xray-dark.svg').exists())
            self.assertIn('Updated 8086 lab live description.', (assets_dir / 'online-8086-dark.svg').read_text(encoding='utf-8'))
            self.assertIn('在线工坊', (assets_dir / 'band-online-dark.svg').read_text(encoding='utf-8'))

            # Remove the added tool and verify stale SVGs are cleaned up
            config['onlineTools'] = [t for t in config['onlineTools'] if t['id'] != 'lab-extra']
            generate_identity_main(profile=profile, contributions=contributions, config=config, assets_dir=assets_dir)
            self.assertFalse((assets_dir / 'online-lab-extra-dark.svg').exists())


if __name__ == '__main__':
    unittest.main()
