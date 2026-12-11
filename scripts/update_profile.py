"""Render public GitHub snapshots into restrained Emergence SVGs and bounded README sections.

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


def picture(asset, alt, width='100%'):
    alt = html.escape(alt, quote=True)
    return f'''<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/{asset}-mobile-light.svg">
  <source media="(max-width: 640px)" srcset="assets/{asset}-mobile-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/{asset}-light.svg">
  <img src="assets/{asset}-dark.svg" width="{width}" alt="{alt}">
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


def _section_heading(sec):
    parts = [p for p in (sec.get('index'), sec.get('title')) if p]
    heading = ' · '.join(parts)
    sub = f' <sub>{html.escape(sec["subtitle"])}</sub>' if sec.get('subtitle') else ''
    return f'<h3>{html.escape(heading)}{sub}</h3>'


def _render_portal(profile, config):
    bio = clean_text(profile.get('user', {}).get('bio'))
    tagline = (bio if config.get('useGithubBio') and bio else '') or clean_text(config.get('tagline'))
    links = [
        '<a href="' + html.escape(safe_https_url(item['url']), quote=True) + '">'
        + html.escape(clean_text(item['label'])) + '</a>'
        for item in config.get('portalLinks', [])
        if clean_text(item.get('label')) and clean_text(item.get('url'))
    ]
    lines = []
    if tagline:
        lines.append(html.escape(tagline))
    if links:
        lines.append(' · '.join(links))
    if not lines:
        return ''
    return '<blockquote>\n  <p>' + '<br>\n  '.join(lines) + '</p>\n</blockquote>'


def _render_online(profile, config, sections):
    repos = {
        repo['name'].casefold(): repo
        for repo in profile.get('repositories', [])
        if isinstance(repo, dict) and repo.get('name')
    }
    rows = []
    for tool in resolve_online_tools(config, profile):
        title = html.escape(tool['title'])
        summary = html.escape(tool['summary'])
        url = html.escape(tool['url'], quote=True)
        cta = html.escape(tool.get('cta') or '试用')
        tail = [f'<a href="{url}">{cta}</a>']
        if tool.get('repo') and tool['repo'].casefold() in repos:
            repo_url = html.escape(safe_https_url(repos[tool['repo'].casefold()]['url']), quote=True)
            tail.append(f'<a href="{repo_url}">源码</a>')
        rows.append(
            '    <tr>\n'
            f'      <td><strong><a href="{url}">{title}</a></strong><br><sub>{" · ".join(tail)}</sub></td>\n'
            f'      <td>{summary}</td>\n'
            '    </tr>'
        )
    header = _section_heading(sections['online'])
    if not rows:
        return header
    return header + '\n\n<table>\n  <tbody>\n' + '\n'.join(rows) + '\n  </tbody>\n</table>'


def _format_meta(project):
    lang = clean_text(project.get('language')) or '未标注'
    stars = int(project.get('stars', 0))
    forks = int(project.get('forks', 0))
    parts = [html.escape(lang), f'{stars:,}★']
    if forks > 0:
        parts.append(f'{forks:,}\u00a0Fork')
    return ' · '.join(parts)


def _render_project_row(project):
    title, description = generate_projects.display_copy(project)
    full_name = clean_text(project.get('fullName', project['name']))
    contributed = project.get('relationship') == 'contributor'
    label = full_name if contributed else title
    url = html.escape(project['url'], quote=True)
    meta = _format_meta(project)

    if contributed:
        merged = project['contribution']['mergedPullRequests']
        owner, sep, repo_name = label.partition('/')
        display_label = (
            f'{html.escape(owner)}/<wbr>{html.escape(repo_name)}'
            if sep
            else html.escape(label)
        )
        links = ' '.join(
            '<a href="' + html.escape(pull['url'], quote=True) + '" title="'
            + html.escape(pull['title'], quote=True) + '">#' + str(pull['number']) + '</a>'
            for pull in project['contribution']['pullRequests']
        )
        return (
            '    <tr>\n'
            f'      <td><strong><a href="{url}">{display_label}</a></strong><br>'
            f'<sub>贡献者 · 已核验 {merged} 个合并 PR</sub></td>\n'
            f'      <td>{html.escape(description)} <sub>{meta} · PR\u00a0{links}</sub></td>\n'
            '    </tr>'
        )

    date_str = generate_projects.updated_date(project).replace('更新 ', '').replace('-', '&#8209;')
    return (
        '    <tr>\n'
        f'      <td><strong><a href="{url}">{html.escape(label)}</a></strong><br><sub>{meta}</sub></td>\n'
        f'      <td>{html.escape(description)} <sub>{date_str}</sub></td>\n'
        '    </tr>'
    )


def _render_more(profile, config):
    more = select_more_repositories(profile, config)
    if not more:
        return ''
    links = [
        '<a href="' + html.escape(safe_https_url(repo['url']), quote=True) + '">'
        + html.escape(clean_text(repo['name'])) + '</a>'
        for repo in more
    ]
    return '<p><sub>其余公开库：' + ' · '.join(links) + '</sub></p>'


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
        readme = replace_region(readme, 'hero', picture('emergence', login))
    if '<!-- BEGIN:portal -->' in readme:
        readme = replace_region(readme, 'portal', _render_portal(profile, config))
    if '<!-- BEGIN:online -->' in readme:
        readme = replace_region(readme, 'online', _render_online(profile, config, sections))

    stats = profile['stats']
    overview_url = f'https://github.com/{login}?tab=overview'
    snap_date = html.escape(profile['snapshotDate']).replace('-', '&#8209;')
    stats_line = (
        f'<p><sub>公开仓库 {stats["publicRepositories"]} · '
        f'自有非 Fork {stats["originalStars"]}★ / {stats["originalForks"]}\u00a0Fork · '
        f'关注者 {profile["user"]["followers"]} · '
        f'<a href="{html.escape(overview_url, quote=True)}">近一年 {contributions["totalContributions"]} 次贡献</a> · '
        f'{snap_date}</sub></p>'
    )
    readme = replace_region(readme, 'stats', stats_line)
    calendar = (
        f'<a href="{html.escape(overview_url, quote=True)}">\n'
        + picture(
            'activity',
            f'近一年 {contributions["totalContributions"]} 次贡献；数据日期 {contributions["snapshotDate"]}。',
        )
        + '\n</a>'
    )
    readme = replace_region(readme, 'activity', calendar)

    owned = [p for p in profile['projects'] if p.get('relationship') != 'contributor']
    contributed = [p for p in profile['projects'] if p.get('relationship') == 'contributor']
    blocks = []
    if owned:
        blocks.append(
            _section_heading(sections['owned']) + '\n\n<table>\n  <tbody>\n'
            + '\n'.join(_render_project_row(p) for p in owned)
            + '\n  </tbody>\n</table>'
        )
    if contributed:
        blocks.append(
            _section_heading(sections['contrib']) + '\n\n<table>\n  <tbody>\n'
            + '\n'.join(_render_project_row(p) for p in contributed)
            + '\n  </tbody>\n</table>'
        )
    readme = replace_region(readme, 'projects', '\n\n'.join(blocks) if blocks else '暂无项目')

    if '<!-- BEGIN:more -->' in readme:
        readme = replace_region(readme, 'more', _render_more(profile, config))
    if '<!-- BEGIN:colophon -->' in readme:
        readme = replace_region(readme, 'colophon', _section_heading(sections['colophon']))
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
    print('Updated archival Emergence SVGs, README sections, and asset hashes.')


if __name__ == '__main__':
    main()
