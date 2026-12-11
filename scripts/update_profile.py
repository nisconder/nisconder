"""Render public GitHub snapshots into Emergence SVGs and bounded README sections.

No network calls: fetch_github_data.py supplies the validated public data first.
"""
from __future__ import annotations

import hashlib
import html
import json
from pathlib import Path
import re

from emergence_theme import (
    clean_text,
    load_profile_config,
    resolve_online_tools,
    resolve_sections,
    safe_https_url,
)
import generate_identity
import generate_projects

ROOT = Path(__file__).resolve().parents[1]
PROJECT_LIMIT = 6


def select_projects(profile, limit=PROJECT_LIMIT, featured=()):
    login = profile.get('user', {}).get('login', 'nisconder')
    eligible = {}
    for repo in profile['repositories']:
        if repo['isFork'] or repo['isArchived'] or repo['isProfile']:
            continue
        full_name = f'{login}/{repo["name"]}'
        eligible[full_name.casefold()] = dict(repo, fullName=full_name, owner=login, relationship='owner')
    for repo in profile.get('contributedRepositories', []):
        if repo['isArchived'] or repo.get('contribution', {}).get('mergedPullRequests', 0) < 1:
            continue
        eligible[repo['fullName'].casefold()] = repo.copy()
    selected = []
    for full_name in featured:
        key = full_name.casefold()
        if key in eligible and key not in selected:
            selected.append(key)
    for name in profile['pinnedRepositories']:
        key = f'{login}/{name}'.casefold()
        if key in eligible and key not in selected:
            selected.append(key)
    recent = sorted(eligible)
    recent.sort(key=lambda key: eligible[key]['pushedAt'] or '', reverse=True)
    selected.extend(key for key in recent if key not in selected)
    return [eligible[key].copy() for key in selected[:limit]]


def picture(asset, alt):
    alt = html.escape(alt, quote=True)
    return f'''<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/{asset}-mobile-light.svg">
  <source media="(max-width: 640px)" srcset="assets/{asset}-mobile-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/{asset}-light.svg">
  <img src="assets/{asset}-dark.svg" width="100%" alt="{alt}">
</picture>'''


def replace_region(readme, name, body):
    start, end = f'<!-- BEGIN:{name} -->', f'<!-- END:{name} -->'
    if readme.count(start) != 1 or readme.count(end) != 1:
        raise ValueError(f'README must contain one {name} marker pair')
    before, rest = readme.split(start)
    if end not in rest:
        raise ValueError(f'Invalid README marker order for {name}')
    _, after = rest.split(end)
    return before + start + '\n' + body.strip() + '\n' + end + after


def cache_asset_urls(readme, root=ROOT):
    def version(match):
        path = match.group('path')
        content = (root / path).read_bytes()
        digest = hashlib.sha256(content).hexdigest()[:10]
        return path + '?v=' + digest
    return re.sub(r'(?<![A-Za-z0-9_/:.-])(?P<path>assets/[A-Za-z0-9_./-]+\.svg)(?:\?v=[A-Za-z0-9]+)?', version, readme)


def _render_project_block(project):
    title, description = generate_projects.display_copy(project)
    full_name = project.get('fullName', project['name'])
    contributed = project.get('relationship') == 'contributor'
    label = title if title == full_name else f'{title}（{full_name}）'
    role = '贡献者' if contributed else '自有项目'
    if contributed:
        role += f' · 已核验 {project["contribution"]["mergedPullRequests"]} 个合并 PR'
    alt = f'{label}：{description} · {role} · {project["stars"]} Stars · {project["forks"]} Forks'
    items = [
        '<a href="' + html.escape(project['url'], quote=True) + '">\n'
        + picture('projects/' + generate_projects.asset_key(project), alt) + '\n</a>'
    ]
    if contributed:
        links = [
            '<a href="' + html.escape(pull['url'], quote=True) + '" title="'
            + html.escape(pull['title'], quote=True) + '">#' + str(pull['number']) + '</a>'
            for pull in project['contribution']['pullRequests']
        ]
        items.append('<p align="right">已核验的合并贡献：' + ' · '.join(links) + '</p>')
    return items


def select_more_repositories(profile, config=None):
    config = load_profile_config() if config is None else config
    login = profile.get('user', {}).get('login', 'nisconder')
    shown = {
        (p.get('fullName') or f'{login}/{p["name"]}').casefold()
        for p in profile.get('projects', [])
        if p.get('relationship') != 'contributor'
    }
    eligible = {}
    for repo in profile.get('repositories', []):
        if repo.get('isFork') or repo.get('isArchived') or repo.get('isProfile'):
            continue
        full_name = f'{login}/{repo["name"]}'.casefold()
        if full_name not in shown:
            eligible[repo['name'].casefold()] = repo
    more_cfg = config.get('moreProjects', {})
    limit = max(0, int(more_cfg.get('limit', 4)))
    if limit == 0 or not eligible:
        return []
    selected = []
    for entry in more_cfg.get('preferred', []):
        name = entry.split('/', 1)[-1] if '/' in entry else entry
        key = name.casefold()
        if key in eligible and key not in selected:
            selected.append(key)
    remaining = sorted(
        (k for k in eligible if k not in selected),
        key=lambda k: (eligible[k].get('stars', 0), eligible[k].get('pushedAt') or ''),
        reverse=True,
    )
    selected.extend(remaining)
    return [eligible[key] for key in selected[:limit]]


def summarize_languages(profile, limit=6):
    repos = [
        repo for repo in profile.get('repositories', [])
        if not repo.get('isFork') and not repo.get('isArchived') and not repo.get('isProfile')
    ]
    if not repos:
        repos = [
            repo for repo in profile.get('repositories', [])
            if not repo.get('isFork') and not repo.get('isArchived')
        ]
    stats = {}
    for repo in repos:
        lang = clean_text(repo.get('language'))
        if not lang:
            continue
        entry = stats.setdefault(lang, {'count': 0, 'stars': 0, 'pushedAt': ''})
        entry['count'] += 1
        entry['stars'] += int(repo.get('stars', 0))
        pushed = repo.get('pushedAt') or ''
        if pushed > entry['pushedAt']:
            entry['pushedAt'] = pushed
    ordered = sorted(
        stats,
        key=lambda lang: (-stats[lang]['count'], -stats[lang]['stars'], lang.casefold()),
    )
    return ordered[:max(0, int(limit))]


def _render_portal(profile, config):
    bio = clean_text(profile.get('user', {}).get('bio'))
    tagline = (bio if config.get('useGithubBio') and bio else '') or clean_text(config.get('tagline'))
    links = [
        '<a href="' + html.escape(safe_https_url(item['url']), quote=True) + '">'
        + html.escape(clean_text(item['label'])) + '</a>'
        for item in config.get('portalLinks', [])
        if clean_text(item.get('label')) and clean_text(item.get('url'))
    ]
    parts = ([html.escape(tagline)] if tagline else []) + links
    if not parts:
        return ''
    return '<p align="center">\n  ' + ' ·\n  '.join(parts) + '\n</p>'


def _render_online(profile, config, sections):
    sec = sections['online']
    blocks = [picture('band-online', f'{sec["index"]} {sec["title"]}：{sec["subtitle"]}')]
    for tool in resolve_online_tools(config, profile):
        alt = f'{tool["title"]}：{tool["summary"]}'
        blocks.append(
            '<a href="' + html.escape(tool['url'], quote=True) + '">\n'
            + picture('online-' + tool['id'], alt) + '\n</a>'
        )
    return '\n\n'.join(blocks)


def _render_more(profile, config):
    more = select_more_repositories(profile, config)
    if not more:
        return ''
    links = [
        '<a href="' + html.escape(safe_https_url(repo['url']), quote=True) + '">'
        + html.escape(clean_text(repo['name'])) + '</a>'
        for repo in more
    ]
    return '<p align="right">\n  更多开源：' + ' ·\n  '.join(links) + '\n</p>'


def _render_footer(profile, config):
    langs = summarize_languages(profile, limit=config.get('languageLimit', 6))
    note = clean_text(config.get('footerNote'))
    prefix = f'常用语言：{" · ".join(langs)}。' if langs else ''
    return f'<sub>{html.escape(prefix + note)}</sub>'


def update_readme(readme, profile, contributions, config=None, root=ROOT):
    config = load_profile_config() if config is None else config
    login = clean_text(profile.get('user', {}).get('login')) or 'nisconder'
    sections = resolve_sections(config, login)

    if '<!-- BEGIN:hero -->' in readme:
        readme = replace_region(readme, 'hero', picture('emergence', f'{login} — 显影'))
    if '<!-- BEGIN:portal -->' in readme:
        readme = replace_region(readme, 'portal', _render_portal(profile, config))
    if '<!-- BEGIN:online -->' in readme:
        readme = replace_region(readme, 'online', _render_online(profile, config, sections))

    stats = profile['stats']
    stats_alt = (
        f'GitHub 公开数据：{stats["publicRepositories"]} 个公开仓库；'
        f'自有非 Fork 仓库共 {stats["originalStars"]} Stars、{stats["originalForks"]} Forks；'
        f'{profile["user"]["followers"]} 位关注者。每六小时自动更新，数据日期 {profile["snapshotDate"]}。'
    )
    readme = replace_region(readme, 'stats', picture('stats', stats_alt))
    overview_url = f'https://github.com/{login}?tab=overview'
    calendar = (
        '<a href="' + html.escape(overview_url, quote=True) + '">\n'
        + picture(
            'activity',
            f'GitHub 贡献日历：近一年 {contributions["totalContributions"]} 次贡献；'
            f'手机显示近半年。每六小时自动更新，数据日期 {contributions["snapshotDate"]}。',
        )
        + '\n</a>'
    )
    readme = replace_region(readme, 'activity', calendar)

    owned = [p for p in profile['projects'] if p.get('relationship') != 'contributor']
    contributed = [p for p in profile['projects'] if p.get('relationship') == 'contributor']
    blocks = []
    if owned:
        sec_owned = sections['owned']
        blocks.append(picture('band-owned', f'{sec_owned["index"]} {sec_owned["title"]}：{sec_owned["subtitle"]}。'))
        for project in owned:
            blocks.extend(_render_project_block(project))
    if contributed:
        sec_contrib = sections['contrib']
        blocks.append(picture('band-contrib', f'{sec_contrib["index"]} {sec_contrib["title"]}：{sec_contrib["subtitle"]}。'))
        for project in contributed:
            blocks.extend(_render_project_block(project))
    readme = replace_region(readme, 'projects', '\n\n'.join(blocks) if blocks else '暂无项目')

    if '<!-- BEGIN:more -->' in readme:
        readme = replace_region(readme, 'more', _render_more(profile, config))
    if '<!-- BEGIN:colophon -->' in readme:
        sec_col = sections['colophon']
        readme = replace_region(
            readme,
            'colophon',
            picture('band-colophon', f'{sec_col["index"]} {sec_col["title"]}：{sec_col["subtitle"]}'),
        )
    if '<!-- BEGIN:footer -->' in readme:
        readme = replace_region(readme, 'footer', _render_footer(profile, config))

    return cache_asset_urls(readme) if root == ROOT else cache_asset_urls(readme, root=root)


def main():
    profile_path = ROOT / 'data/github-profile.json'
    profile = json.loads(profile_path.read_text(encoding='utf-8-sig'))
    contributions = json.loads((ROOT / 'data/contributions.json').read_text(encoding='utf-8-sig'))
    if profile['snapshotDate'] != contributions['snapshotDate']:
        raise ValueError('Profile and contributions must have the same data date')
    featured = json.loads((ROOT / 'data/featured-projects.json').read_text(encoding='utf-8'))['projects']
    config = load_profile_config(ROOT)
    profile['projects'] = select_projects(profile, featured=featured)
    profile_path.write_text(json.dumps(profile, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    generate_identity.main(profile=profile, contributions=contributions, config=config)
    generate_projects.main(profile)
    readme_path = ROOT / 'README.md'
    readme = update_readme(readme_path.read_text(encoding='utf-8'), profile, contributions, config=config)
    readme_path.write_text(readme, encoding='utf-8', newline='\n')
    print('Updated full-page Emergence SVGs, project strips, and content-based image versions.')


if __name__ == '__main__':
    main()
