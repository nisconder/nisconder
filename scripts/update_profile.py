"""Render a GitHub profile with native links and locally generated traces.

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
    safe_https_url,
)
import generate_identity
import generate_projects

ROOT = Path(__file__).resolve().parents[1]
PROJECT_LIMIT = 6


def select_projects(profile, limit=PROJECT_LIMIT, featured=(), excluded=()):
    login = profile.get('user', {}).get('login', 'nisconder')
    excluded = {name.casefold() for name in excluded}
    eligible = {}
    for repo in profile['repositories']:
        if repo['isFork'] or repo['isArchived'] or repo['isProfile'] or repo['name'].casefold() in excluded:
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
    online = {tool['repo'].casefold() for tool in resolve_online_tools(config, profile) if tool['repo']}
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
        if full_name not in shown and repo['name'].casefold() not in online:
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


def picture(asset, alt, *, inline=False):
    width = ' align="right"' if inline else ' width="100%"'
    breakpoint = 1099 if inline else 875
    alt = html.escape(alt, quote=True)
    small, light = f'(max-width: {breakpoint}px)', '(prefers-color-scheme: light)'
    variants = [(f'{small} and {light}', 'mobile-light'), (small, 'mobile-dark'),
                (light, 'light'), ('', 'dark')]
    sources = ['<picture>']
    # An embedded SVG may not inherit the page's motion preference. Let the
    # outer picture select an entirely static file before the usual sources.
    if asset == 'traces':
        for query, variant in variants:
            media = '(prefers-reduced-motion: reduce)' + (f' and {query}' if query else '')
            sources.append(f'  <source media="{media}" srcset="assets/{asset}-still-{variant}.svg">')
    for media, variant in variants:
        url = f'assets/{asset}-{variant}.svg'
        if media:
            sources.append(f'  <source media="{media}" srcset="{url}">')
        else:
            sources.append(f'  <img src="{url}"{width} alt="{alt}">')
    return '\n'.join([*sources, '</picture>'])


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
    # Hash only generated image attributes. A repository description can
    # legitimately mention a different project's assets directory.
    return re.sub(r'(?:(?<=src=")|(?<=srcset="))(?P<path>assets/[A-Za-z0-9_.-]+\.svg)'
                  r'(?:\?v=[A-Za-z0-9]+)?(?=")', version, readme)


def link(url, label, title=''):
    url = html.escape(safe_https_url(url), quote=True)
    tip = f' title="{html.escape(clean_text(title), quote=True)}"' if title else ''
    return f'<a href="{url}"{tip}>{html.escape(clean_text(label))}</a>'


def symbol(name):
    return ''.join(line.strip() for line in picture('pin-' + name, '', inline=True).splitlines())


def field(value, label, width=15):
    # Use a monospace run for the link column. Long names retain a wrap point.
    spaces = max(1, width - len(label))
    return '<samp><strong>' + value + '</strong>' + '&nbsp;' * spaces + '</samp>'


def group(key, section, entries):
    if not entries:
        return ''
    label = ' · '.join(filter(None, (section['title'], section['subtitle'])))
    head = picture('section-' + key, label)
    return head + '\n' + '\n'.join('<p>' + entry + '</p>' for entry in entries)


def _render_portal(config):
    links = [
        link(item['url'], item['label'])
        for item in config.get('portalLinks', [])
        if clean_text(item.get('label')) and clean_text(item.get('url'))
    ]
    return '<p>' + '&ensp; / &ensp;'.join(links) + '</p>' if links else ''


def _render_online(profile, config, sections):
    repos = {r['name'].casefold(): r for r in profile.get('repositories', [])}
    entries = []
    for tool in resolve_online_tools(config, profile):
        name = tool['title']
        repo = repos.get((tool['repo'] or '').casefold())
        parts = symbol('web-' + tool['id']) + field(link(tool['url'], name, tool['summary']), name)
        if repo:
            parts += '<samp>' + link(repo['url'], '源码', name + ' · ' + _format_meta(repo)) + '</samp>&ensp;'
        entries.append(parts + html.escape(tool['summary']))
    return group('online', sections['online'], entries)


def _format_meta(project):
    lang = clean_text(project.get('language')) or '未标注'
    stars = int(project.get('stars', 0))
    forks = int(project.get('forks', 0))
    kind = '最近合并' if project.get('relationship') == 'contributor' else '最近推送'
    metrics = f'{lang} · {stars:,}★ · {forks:,} Fork · {kind} {generate_identity.event_date(project)}'
    return ' · '.join(filter(None, [clean_text(project.get('description')), metrics]))


def _render_project_entry(project):
    title, description = generate_projects.display_copy(project)
    meta = _format_meta(project)
    if project.get('relationship') == 'contributor':
        label = project['fullName']
        merged = project['contribution']['mergedPullRequests']
        tip = f'贡献者 · 已核验 {merged} 个合并 PR · {meta}'
        pulls = ' &nbsp;'.join(
            link(pr['url'], '#' + str(pr['number']), pr['title'])
            for pr in project['contribution']['pullRequests']
        )
        return (symbol(generate_identity.project_pin(project))
                + field(link(project['url'], title, label + ' · ' + tip), title, 22)
                + '<samp>' + pulls + '</samp><br>'
                + html.escape(description))

    count = f'{int(project.get("stars", 0)):>2,}'.replace(' ', '&nbsp;')
    return (symbol(generate_identity.project_pin(project))
            + field(link(project['url'], title, meta), title, 11)
            + f'<samp>☆&nbsp;{count}</samp>&ensp;'
            + html.escape(description))


def _render_more(profile, config, sections):
    more = select_more_repositories(profile, config)
    if not more:
        return ''
    links = [link(r['url'], r['name'], _format_meta(r)) for r in more]
    return ('<p><strong>' + html.escape(sections['more']['title'])
            + '</strong>&ensp;<samp>' + '&ensp;·&ensp;'.join(links) + '</samp></p>')


def _render_footer(profile, config):
    langs = summarize_languages(profile, limit=config.get('languageLimit', 6))
    note = clean_text(config.get('footerNote'))
    prefix = f'常用语言 {" · ".join(langs)}。' if langs else ''
    return '<sub>' + html.escape(prefix + note) + '</sub>'


def update_readme(readme, profile, contributions, config=None, root=ROOT):
    config = load_profile_config() if config is None else config
    login = clean_text(profile.get('user', {}).get('login')) or 'nisconder'
    sections = generate_identity.resolve_sections(config, profile)
    owned = [p for p in profile['projects'] if p.get('relationship') != 'contributor']
    contributed = [p for p in profile['projects'] if p.get('relationship') == 'contributor']
    projects = [
        group(key, sections[key], [_render_project_entry(p) for p in items])
        for key, items in [('owned', owned), ('contrib', contributed)] if items
    ]
    stats = profile['stats']
    overview = f'https://github.com/{login}?tab=overview'
    repositories = f'https://github.com/{login}?tab=repositories'
    total = f'近一年 {contributions["totalContributions"]:,} 次贡献'
    date = html.escape(profile['snapshotDate']).replace('-', '&#8209;')
    count = str(stats["publicRepositories"]) + ' 个公开仓库'
    stats_line = (f'<p><samp>{link(repositories, count)} &ensp; {stats["originalStars"]}★ &ensp; '
                  f'{stats["originalForks"]} Fork &ensp; 关注者 {profile["user"]["followers"]}</samp></p>')
    legend = ('页首每条线代表一周，端点越大，贡献越多。铜色线标出贡献最多的一周。'
              '青色光点沿最近有贡献的周线移动，两周重合时只显示铜色光点。'
              f'数据更新于 {date}。')
    source = link(f'https://github.com/{login}/{login}/blob/main/scripts/generate_identity.py', '绘图源码')
    workflow = link(f'https://github.com/{login}/{login}/actions/workflows/update-profile.yml', '更新记录')
    chart = picture('activity', total + '，按周排列。')
    line = generate_identity.tagline(profile, config)
    content = {
        'hero': picture('traces', (login + ' — ' + line) if line else login),
        'portal': _render_portal(config),
        'online': _render_online(profile, config, sections),
        'projects': '\n\n'.join(projects),
        'more': _render_more(profile, config, sections),
        'stats': stats_line,
        'activity': f'<a href="{overview}">\n{chart}\n</a>',
        'footer': ('<details>\n<summary>图例与数据来源</summary>\n'
                   f'<p><sub>{legend} {source} · {workflow}</sub><br>{_render_footer(profile, config)}</p>\n</details>'),
    }
    for name, body in content.items():
        if f'<!-- BEGIN:{name} -->' in readme:
            readme = replace_region(readme, name, body)
    return cache_asset_urls(readme) if root == ROOT else cache_asset_urls(readme, root=root)


def main():
    profile_path = ROOT / 'data/github-profile.json'
    profile = json.loads(profile_path.read_text(encoding='utf-8-sig'))
    contributions = json.loads((ROOT / 'data/contributions.json').read_text(encoding='utf-8-sig'))
    if profile['snapshotDate'] != contributions['snapshotDate']:
        raise ValueError('Profile and contributions must have the same data date')
    featured = json.loads((ROOT / 'data/featured-projects.json').read_text(encoding='utf-8'))['projects']
    config = load_profile_config(ROOT)
    online = [tool['repo'] for tool in resolve_online_tools(config, profile) if tool['repo']]
    profile['projects'] = select_projects(profile, featured=featured, excluded=online)
    profile_path.write_text(json.dumps(profile, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    generate_identity.main(profile=profile, contributions=contributions, config=config)
    readme_path = ROOT / 'README.md'
    readme = update_readme(readme_path.read_text(encoding='utf-8'), profile, contributions, config=config)
    readme_path.write_text(readme, encoding='utf-8', newline='\n')
    print('Updated profile traces, README sections, and asset hashes.')


if __name__ == '__main__':
    main()
