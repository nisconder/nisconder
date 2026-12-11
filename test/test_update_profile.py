import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from update_profile import cache_asset_urls, display_copy, replace_region, select_projects, update_readme


def repo(name, pushed='2026-11-01T00:00:00Z', **flags):
    return dict(name=name, pushedAt=pushed, isFork=False, isArchived=False, isProfile=False, **flags)


class UpdateProfileTests(unittest.TestCase):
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
                        url='https://github.com/Other/same', description='An upstream tool <script>', stars=500, forks=30,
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
        self.assertNotIn('<script>', rendered)
        self.assertIn('贡献者 · 已核验 1 个合并 PR', rendered)
        self.assertIn('自有非 Fork 仓库共 43 Stars', rendered)
        self.assertIn('500★ · 30 Fork', rendered)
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
        with patch('update_profile.cache_asset_urls', side_effect=lambda value: value):
            rendered = update_readme(source, profile, calendar)
        self.assertIn('### 自有工具', rendered)
        self.assertIn('### 上游贡献', rendered)
        self.assertLess(rendered.index('### 自有工具'), rendered.index('### 上游贡献'))

    def test_reviewed_summaries_yield_to_new_repository_descriptions(self):
        changed = dict(name='npm-safe', description='New description after redesign.')
        self.assertEqual(display_copy(changed)[1], changed['description'])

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
            self.assertEqual(cache_asset_urls(first, root), first)
            path.write_bytes(b'two')
            self.assertNotEqual(cache_asset_urls(first, root), first)


if __name__ == '__main__':
    unittest.main()
