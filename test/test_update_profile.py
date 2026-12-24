import copy
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from emergence_theme import load_profile_config
from update_profile import (
    cache_asset_urls,
    picture,
    replace_region,
    select_more_repositories,
    select_projects,
    summarize_languages,
    update_readme,
)


def repo(name, pushed='2026-11-01T00:00:00Z', **flags):
    return dict(name=name, pushedAt=pushed, isFork=False, isArchived=False, isProfile=False, **flags)


class UpdateProfileTests(unittest.TestCase):
    def test_preferred_repositories_are_unique_and_fall_back_to_eligible_projects(self):
        profile = dict(user={'login': 'Me'}, pinnedRepositories=['ONE', 'two'],
                       repositories=[repo('one', stars=1), repo('Two', stars=3),
                                     repo('three', stars=2), repo('four', stars=5)])
        selected = select_projects(profile, 3, featured=['ME/One', 'me/three', 'me/ONE'])
        self.assertEqual([r['name'] for r in selected], ['one', 'three', 'Two'])
        profile['projects'] = selected[:1]
        config = {'moreProjects': {'preferred': ['ONE', 'Me/TWO', 'two', 'gone'], 'limit': 2}}
        self.assertEqual([r['name'] for r in select_more_repositories(profile, config)], ['Two', 'four'])

    def test_repeated_asset_references_are_hashed_once_per_render(self):
        source = '<source srcset="assets/logo.svg"><img src="assets/logo.svg?v=old">'
        with patch.object(Path, 'read_bytes', side_effect=[b'one', b'two']) as read:
            first = cache_asset_urls(source)
            self.assertEqual(read.call_count, 1)
            self.assertEqual(first.count('?v=' + hashlib.sha256(b'one').hexdigest()[:10]), 2)
            self.assertNotEqual(cache_asset_urls(first), first)
            self.assertEqual(read.call_count, 2)

    def test_hero_selects_static_assets_before_animated_ones_for_reduced_motion(self):
        hero = picture("traces", "nisconder")
        self.assertEqual(hero.count("(prefers-reduced-motion: reduce)"), 4)
        for variant in ("mobile-light", "mobile-dark", "light", "dark"):
            still = hero.index(f"traces-still-{variant}.svg")
            self.assertLess(still, hero.index("traces-mobile-light.svg"))
            self.assertIn(f"traces-{variant}.svg", hero)
        self.assertNotIn("prefers-reduced-motion", picture("activity", "每周贡献"))

    def test_pins_are_preserved_and_new_projects_fill_the_remaining_slots(self):
        profile = dict(pinnedRepositories=['old-pin', 'fork', 'old-pin', 'archived', 'missing'], repositories=[
            repo('old-pin', '2020-01-01T00:00:00Z'), repo('new-project', '2026-11-08T00:00:00Z'),
            repo('older'), dict(repo('fork'), isFork=True), dict(repo('archived'), isArchived=True),
            dict(repo('profile'), isProfile=True), repo('third', '2026-11-02T00:00:00Z')])
        selected = select_projects(profile, 3)
        self.assertEqual([p['name'] for p in selected], ['old-pin', 'new-project', 'third'])
        selected[0]['name'] = 'changed copy'
        self.assertEqual(profile['repositories'][0]['name'], 'old-pin')

    def test_missing_or_removed_projects_do_not_produce_dead_links(self):
        profile = dict(pinnedRepositories=['gone'], repositories=[repo('b'), repo('a')])
        self.assertEqual([p['name'] for p in select_projects(profile)], ['a', 'b'])
        self.assertEqual(select_projects(dict(pinnedRepositories=[], repositories=[])), [])

    def test_featured_upstream_contributions_are_not_replaced_by_recent_own_projects(self):
        contribution = dict(repo('same'), fullName='Other/same', owner='Other', relationship='contributor',
                            contribution=dict(mergedPullRequests=2, pullRequests=[]))
        unverified = dict(contribution, fullName='NoProof/same', contribution=dict(mergedPullRequests=0))
        profile = dict(user=dict(login='nisconder'), pinnedRepositories=['recent'],
                       repositories=[repo('same'), repo('recent', '2099-01-01T00:00:00Z')],
                       contributedRepositories=[contribution, unverified])
        selected = select_projects(profile, 3, featured=['Other/same', 'nisconder/same', 'NoProof/same'])
        self.assertEqual([r['fullName'] for r in selected], ['Other/same', 'nisconder/same', 'nisconder/recent'])
        self.assertEqual(selected[0]['relationship'], 'contributor')
        self.assertEqual(selected[1]['relationship'], 'owner')

    def test_archived_upstreams_are_replaced_instead_of_displaying_stale_claims(self):
        archived = dict(repo('old'), isArchived=True, fullName='Other/old', owner='Other',
                        relationship='contributor', contribution=dict(mergedPullRequests=1))
        profile = dict(pinnedRepositories=[], repositories=[repo('active')], contributedRepositories=[archived])
        self.assertEqual([r['name'] for r in select_projects(profile, featured=['Other/old'])], ['active'])

    def test_contribution_evidence_links_to_upstream_and_keeps_personal_totals_separate(self):
        upstream = dict(repo('same'), fullName='Other/same', owner='Other', relationship='contributor',
                        url='https://github.com/Other/same', description='An upstream tool', stars=500, forks=30,
                        language='Rust', contribution=dict(mergedPullRequests=1, pullRequests=[
                            dict(number=9, title='Fix durable snapshots', url='https://github.com/Other/same/pull/9')]))
        profile = dict(snapshotDate='2026-11-08', user=dict(login='nisconder', followers=5),
                       stats=dict(publicRepositories=15, originalStars=43, originalForks=1), projects=[upstream])
        calendar = dict(snapshotDate='2026-11-08', totalContributions=10)
        source = 'manual intro\n' + '\n'.join('<!-- BEGIN:' + name + ' --><!-- END:' + name + ' -->' for name in ['stats', 'activity', 'projects']) + '\nmanual notes'
        with patch('update_profile.cache_asset_urls', side_effect=lambda value: value):
            rendered = update_readme(source, profile, calendar)
        self.assertIn('href="https://github.com/Other/same"', rendered)
        self.assertIn('href="https://github.com/Other/same/pull/9"', rendered)
        self.assertNotIn('github.com/nisconder/same', rendered)
        self.assertIn('贡献者 · 已核验 1 个合并 PR', rendered)
        stats = rendered.split('<!-- BEGIN:stats -->')[1].split('<!-- END:stats -->')[0]
        self.assertIn('43★', stats)
        self.assertNotIn('500★', stats)
        self.assertIn('Rust · 500★ · 30 Fork', rendered)
        self.assertIn('title="Fix durable snapshots">#9</a>', rendered)
        self.assertTrue(rendered.startswith('manual intro'))
        self.assertTrue(rendered.endswith('manual notes'))

    def test_owned_and_contributed_projects_render_separate_headings(self):
        owned = dict(repo('npm-safe'), fullName='nisconder/npm-safe', owner='nisconder',
                     url='https://github.com/nisconder/npm-safe', description='Check npm packages',
                     stars=10, forks=1, language='TypeScript', relationship='owner')
        upstream = dict(repo('VisualLaTeX'), fullName='Escap1ng/VisualLaTeX', owner='Escap1ng',
                        url='https://github.com/Escap1ng/VisualLaTeX', description='LaTeX studio',
                        stars=5, forks=2, language='JavaScript', relationship='contributor',
                        contribution=dict(mergedPullRequests=1, pullRequests=[
                            dict(number=1, title='Fix import', url='https://github.com/Escap1ng/VisualLaTeX/pull/1')]))
        profile = dict(snapshotDate='2026-12-11', user=dict(login='nisconder', followers=5),
                       stats=dict(publicRepositories=20, originalStars=47, originalForks=1),
                       projects=[owned, upstream])
        calendar = dict(snapshotDate='2026-12-11', totalContributions=808)
        source = '\n'.join('<!-- BEGIN:' + name + ' --><!-- END:' + name + ' -->' for name in ['stats', 'activity', 'projects'])
        config = {'sections': {
            'owned': {'title': '开发工具', 'subtitle': '最近推送 {date}'},
            'contrib': {'title': '上游贡献', 'subtitle': '{merged} 个已合并的 PR'},
        }}
        with patch('update_profile.cache_asset_urls', side_effect=lambda value: value):
            rendered = update_readme(source, profile, calendar, config=config)
        self.assertIn('alt="开发工具 · 最近推送 2026-11-01"', rendered)
        self.assertIn('alt="上游贡献 · 1 个已合并的 PR"', rendered)
        self.assertLess(rendered.index('section-owned'), rendered.index('section-contrib'))
        self.assertIn('href="https://github.com/nisconder/npm-safe"', rendered)
        self.assertIn('href="https://github.com/Escap1ng/VisualLaTeX"', rendered)

    def test_web_tools_are_not_used_again_as_fallback_repositories(self):
        profile = dict(pinnedRepositories=['demo'], repositories=[repo('demo'), repo('other')])
        selected = select_projects(profile, featured=['nisconder/demo'], excluded=['DEMO'])
        self.assertEqual([p['name'] for p in selected], ['other'])

    def test_generated_sections_preserve_manual_content(self):
        source = 'manual badges\n<!-- BEGIN:stats -->\nold\n<!-- END:stats -->\nmanual notes'
        updated = replace_region(source, 'stats', '<svg>new</svg>')
        self.assertEqual(updated, 'manual badges\n<!-- BEGIN:stats -->\n<svg>new</svg>\n<!-- END:stats -->\nmanual notes')
        self.assertEqual(replace_region(updated, 'stats', '<svg>new</svg>'), updated)
        for invalid in [source + '<!-- BEGIN:stats -->', source.replace('END:stats', 'END:other'),
                        '<!-- END:stats --><!-- BEGIN:stats -->']:
            with self.assertRaises(ValueError):
                replace_region(invalid, 'stats', 'new')

    def test_image_versions_follow_content_and_leave_external_badges_alone(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'assets').mkdir()
            path = root / 'assets/stats-dark.svg'
            path.write_bytes(b'one')
            source = '<img src="assets/stats-dark.svg?v=old"><img src="https://example.test/assets/remote.svg">'
            first = cache_asset_urls(source, root)
            digest = hashlib.sha256(b'one').hexdigest()[:10]
            self.assertIn('assets/stats-dark.svg?v=' + digest, first)
            self.assertIn('https://example.test/assets/remote.svg', first)
            prose = '<a href="https://example.test/" title="See assets/missing.svg">assets/other.svg</a>'
            self.assertEqual(cache_asset_urls(prose, root), prose)
            self.assertEqual(cache_asset_urls(first, root), first)
            path.write_bytes(b'two')
            self.assertNotEqual(cache_asset_urls(first, root), first)

    def test_full_readme_dynamic_add_modify_and_remove(self):
        config = copy.deepcopy(load_profile_config())
        config['tagline'] = '全页动态显影试验'
        config['portalLinks'] = [
            {'label': '博客索引', 'url': 'https://nisconder.pages.dev/articles/'},
            {'label': '新入口', 'url': 'https://nisconder.pages.dev/new-lab/'},
        ]
        config['onlineTools'].append({
            'id': 'dyn',
            'url': 'https://nisconder.pages.dev/dyn/',
            'title': 'Dynamic Signal',
            'summary': '离线测试新增工具。',
        })
        profile = {
            'snapshotDate': '2026-12-12',
            'user': {'login': 'nisconder', 'followers': 42, 'bio': ''},
            'pinnedRepositories': ['rust-probe'],
            'repositories': [
                dict(repo('rust-probe', '2026-12-12T00:00:00Z'), url='https://github.com/nisconder/rust-probe', stars=25, forks=3, language='Rust', description='Probe packets'),
                dict(repo('rust-helper', '2026-12-11T00:00:00Z'), url='https://github.com/nisconder/rust-helper', stars=8, forks=0, language='Rust', description='Helper'),
                dict(repo('8086-step-lab', '2026-12-10T00:00:00Z'), url='https://github.com/nisconder/8086-step-lab', stars=5, forks=0, language='JavaScript', description='Changed live 8086 desc'),
                dict(repo('paste-xray', '2026-12-10T00:00:00Z'), url='https://github.com/nisconder/paste-xray', stars=4, forks=0, language='JavaScript', isArchived=True),
                dict(repo('pack-receipt', '2026-12-10T00:00:00Z'), url='https://github.com/nisconder/pack-receipt', stars=3, forks=0, language='JavaScript', description='Compare tarballs'),
                dict(repo('removed-more', '2026-12-09T00:00:00Z'), url='https://github.com/nisconder/removed-more', stars=2, forks=0, language='Go', isArchived=True),
            ],
            'contributedRepositories': [
                dict(
                    repo('CoolRepo', '2026-12-11T00:00:00Z'),
                    fullName='Acme/CoolRepo',
                    owner='Acme',
                    relationship='contributor',
                    url='https://github.com/Acme/CoolRepo',
                    description='Upstream helper',
                    stars=88,
                    forks=9,
                    language='TypeScript',
                    contribution={'mergedPullRequests': 2, 'pullRequests': [
                        {'number': 12, 'title': 'Add feature', 'url': 'https://github.com/Acme/CoolRepo/pull/12'},
                    ]},
                ),
            ],
            'stats': {'publicRepositories': 6, 'originalStars': 45, 'originalForks': 3},
        }
        profile['projects'] = select_projects(profile, limit=2, featured=['Acme/CoolRepo'])
        calendar = {'snapshotDate': '2026-12-12', 'totalContributions': 999}
        template = '\n\n'.join(
            f'<!-- BEGIN:{name} -->\n<!-- END:{name} -->'
            for name in ['hero', 'portal', 'online', 'projects', 'more', 'stats', 'activity', 'footer']
        )
        with patch('update_profile.cache_asset_urls', side_effect=lambda value: value):
            rendered = update_readme(template, profile, calendar, config=config)

        # Additions & updates appear across every dynamic native block
        self.assertIn('全页动态显影试验', rendered)
        self.assertIn('https://nisconder.pages.dev/new-lab/', rendered)
        self.assertIn('href="https://nisconder.pages.dev/dyn/"', rendered)
        self.assertIn('Dynamic Signal', rendered)
        self.assertIn('Changed live 8086 desc', rendered)
        self.assertIn('href="https://github.com/nisconder/8086-step-lab"', rendered)
        self.assertIn('href="https://github.com/nisconder/rust-probe"', rendered)
        self.assertIn('href="https://github.com/Acme/CoolRepo/pull/12"', rendered)
        self.assertIn('关注者 42', rendered)
        self.assertIn('近一年 999 次贡献', rendered)
        self.assertIn('常用语言 Rust · JavaScript。', rendered)
        self.assertEqual([r['name'] for r in select_more_repositories(profile, config)], ['rust-helper'])
        self.assertEqual(rendered.count('href="https://github.com/nisconder/8086-step-lab"'), 1)
        self.assertIn('https://github.com/nisconder/rust-helper', rendered)
        # Archived/removed entries never appear as links
        self.assertNotIn('Paste X-Ray', rendered)
        self.assertNotIn('removed-more', rendered)
        self.assertNotIn('个人网站', rendered)
        self.assertEqual(summarize_languages(profile, limit=5), ['Rust', 'JavaScript'])


if __name__ == '__main__':
    unittest.main()
