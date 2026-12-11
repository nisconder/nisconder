"""Render public GitHub snapshots into compact Emergence SVGs and bounded README sections.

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


def picture(asset, alt, width='100%', height=None, align=None):
    alt = html.escape(alt, quote=True)
    attrs = [f'src="assets/{asset}-dark.svg"', f'width="{width}"']
    if height is not None:
        attrs.append(f'height="{height}"')
    if align:
        attrs.append(f'align="{align}"')
    attrs.append(f'alt="{alt}"')
    img_tag = '<img ' + ' '.join(attrs) + '>'
    return f'''<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/{asset}-mobile-light.svg">
  <source media="(max-width: 640px)" srcset="assets/{asset}-mobile-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/{asset}-light.svg">
  {img_tag}
</picture>'''


def inline_glyph(kind):
    return (
        f'<picture><source media="(prefers-color-scheme: light)" srcset="assets/glyph-{kind}-light.svg">'
        f'<img src="assets/glyph-{kind}-dark.svg" width="20" height="14" align="absmiddle" alt=""></picture>'
    )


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
    repos = {
        repo['name'].casefold(): repo
        for repo in profile.get('repositories', [])
        if isinstance(repo, dict) and repo.get('name')
    }
    items = []
    for tool in resolve_online_tools(config, profile):
        title = html.escape(tool['title'])
        summary = html.escape(tool['summary'])
        url = html.escape(tool['url'], quote=True)
        entry_links = [f'<a href="{url}">试用</a>']
        if tool.get('repo') and tool['repo'].casefold() in repos:
            repo_url = html.escape(safe_https_url(repos[tool['repo'].casefold()]['url']), quote=True)
            entry_links.append(f'<a href="{repo_url}">源码</a>')
        items.append(
            f'  <li>{inline_glyph("tool")} <a href="{url}"><strong>{title}</strong></a> — '
            f'{summary}（{" · ".join(entry_links)}）</li>'
        )
    header = (
        f'<h3>{html.escape(sec["index"])} · {html.escape(sec["title"])} '
        f'<sub>{html.escape(sec["subtitle"])}</sub></h3>\n'
        + picture('rule-online', '')
    )
    if not items:
        return header
    return header + '\n\n<ul>\n' + '\n'.join(items) + '\n</ul>'


def _format_badges(project):
    lang = clean_text(project.get('language')) or '未标注'
    stars = int(project.get('stars', 0))
    forks = int(project.get('forks', 0))
    parts = [f'<code>{html.escape(lang)}</code>', f'<code>{stars:,}★</code>']
    if forks > 0:
        parts.append(f'<code>{forks:,}\u00a0Fork</code>')
    return ' '.join(parts)


def _render_project_item(project):
    title, description = generate_projects.display_copy(project)
    full_name = clean_text(project.get('fullName', project['name']))
    contributed = project.get('relationship') == 'contributor'
    label = full_name if contributed else title
    url = html.escape(project['url'], quote=True)
    badges = _format_badges(project)

    if contributed:
        merged = project['contribution']['mergedPullRequests']
        links = ' '.join(
            '<a href="' + html.escape(pull['url'], quote=True) + '" title="'
            + html.escape(pull['title'], quote=True) + '"><code>#' + str(pull['number']) + '</code></a>'
            for pull in project['contribution']['pullRequests']
        )
        return (
            f'  <li>{inline_glyph("contrib")} <a href="{url}"><strong>{html.escape(label)}</strong></a> '
            f'{badges} <strong>贡献者 · 已核验 {merged} 个合并 PR</strong> — {html.escape(description)} · '
            f'合并 PR：{links}</li>'
        )

    date_str = generate_projects.updated_date(project).replace('更新 ', '').replace('-', '&#8209;')
    return (
        f'  <li>{inline_glyph("owned")} <a href="{url}"><strong>{html.escape(label)}</strong></a> '
        f'{badges} — {html.escape(description)} <sub>{date_str}</sub></li>'
    )


def _render_more(profile, config):
    more = select_more_repositories(profile, config)
    if not more:
        return ''
    links = [
        '<a href="' + html.escape(safe_https_url(repo['url']), quote=True) + '">'
        + html.escape(clean_text(repo['name'])) + '</a>'
        + (f' <sub>({int(repo.get("stars", 0))}★)</sub>' if repo.get('stars') else '')
        for repo in more
    ]
    return '<p>更多开源：' + ' · '.join(links) + '</p>'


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
    overview_url = f'https://github.com/{login}?tab=overview'
    snap_date = html.escape(profile['snapshotDate']).replace('-', '&#8209;')
    stats_line = (
        f'<p>公开仓库 <strong>{stats["publicRepositories"]}</strong> · '
        f'自有非 Fork <strong>{stats["originalStars"]}★</strong> / <strong>{stats["originalForks"]} Fork</strong> · '
        f'关注者 <strong>{profile["user"]["followers"]}</strong> · '
        f'<a href="{html.escape(overview_url, quote=True)}">近一年 <strong>{contributions["totalContributions"]}</strong> 次贡献</a> · '
        f'<sub>{snap_date}</sub></p>'
    )
    readme = replace_region(readme, 'stats', stats_line)
    calendar = (
        f'<a href="{html.escape(overview_url, quote=True)}">\n'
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
        blocks.append(
            f'<h3>{html.escape(sec_owned["index"])} · {html.escape(sec_owned["title"])} '
            f'<sub>{html.escape(sec_owned["subtitle"])}</sub></h3>\n'
            + picture('rule-owned', '') + '\n\n<ul>\n'
            + '\n'.join(_render_project_item(p) for p in owned)
            + '\n</ul>'
        )
    if contributed:
        sec_contrib = sections['contrib']
        blocks.append(
            f'<h3>{html.escape(sec_contrib["index"])} · {html.escape(sec_contrib["title"])} '
            f'<sub>{html.escape(sec_contrib["subtitle"])}</sub></h3>\n'
            + picture('rule-contrib', '') + '\n\n<ul>\n'
            + '\n'.join(_render_project_item(p) for p in contributed)
            + '\n</ul>'
        )
    readme = replace_region(readme, 'projects', '\n\n'.join(blocks) if blocks else '暂无项目')

    if '<!-- BEGIN:more -->' in readme:
        readme = replace_region(readme, 'more', _render_more(profile, config))
    if '<!-- BEGIN:colophon -->' in readme:
        sec_col = sections['colophon']
        readme = replace_region(
            readme,
            'colophon',
            f'<h3>{html.escape(sec_col["index"])} · {html.escape(sec_col["title"])} '
            f'<sub>{html.escape(sec_col["subtitle"])}</sub></h3>\n'
            + picture('rule-colophon', ''),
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
    readme_path = ROOT / 'README.md'
    readme = update_readme(readme_path.read_text(encoding='utf-8'), profile, contributions, config=config)
    readme_path.write_text(readme, encoding='utf-8', newline='\n')
    print('Updated compact Emergence SVGs, searchable README sections, and asset hashes.')


if __name__ == '__main__':
    main()
