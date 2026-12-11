"""Render public GitHub snapshots into borderless SVGs and bounded README sections.

No network calls: fetch_github_data.py supplies the validated public data first.
"""
from __future__ import annotations

import hashlib
import html
import json
from pathlib import Path
import re

import generate_identity

ROOT = Path(__file__).resolve().parents[1]
PROJECT_LIMIT = 6
PROJECT_DISPLAY = json.loads((ROOT / 'data/project-display.json').read_text(encoding='utf-8'))


def clean_text(value):
    """Collapse metadata whitespace and strip XML-invalid control characters."""
    value = '' if value is None else str(value)
    value = ''.join(
        char for char in value
        if (ord(char) >= 32 and ord(char) not in (0xFFFE, 0xFFFF) and not 0xD800 <= ord(char) <= 0xDFFF)
        or char in '\t\r\n'
    )
    return ' '.join(value.split())


def display_copy(project):
    full_name = project.get('fullName', project['name'])
    fallback = {} if project.get('relationship') == 'contributor' else PROJECT_DISPLAY.get(project['name'], {})
    entry = PROJECT_DISPLAY.get(full_name, fallback)
    original = clean_text(project.get('description'))
    reviewed = entry.get('descriptionSha256') == hashlib.sha256(original.encode()).hexdigest()
    name = entry.get('title') or clean_text(project['name'])
    description = entry.get('summary') if reviewed else original
    return clean_text(name), clean_text(description) or '仓库暂无描述'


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


def _format_project_line(project):
    title, description = display_copy(project)
    full_name = project.get('fullName', project['name'])
    contributed = project.get('relationship') == 'contributor'
    display_label = full_name if contributed else title
    url = html.escape(project['url'], quote=True)
    language = clean_text(project.get('language')) or '未标注语言'
    stars = project.get('stars', 0)
    forks = project.get('forks', 0)
    counts = f'{stars:,}★' if forks == 0 else f'{stars:,}★ · {forks:,} Fork'
    safe_title = html.escape(display_label, quote=False)
    safe_desc = html.escape(description.rstrip('。'), quote=False)
    safe_lang = html.escape(language, quote=False)

    if contributed:
        merged = project['contribution']['mergedPullRequests']
        pr_links = ' · '.join(
            f'<a href="{html.escape(pull["url"], quote=True)}" title="{html.escape(clean_text(pull["title"]), quote=True)}">#{pull["number"]}</a>'
            for pull in project['contribution']['pullRequests']
        )
        return (
            f'- <a href="{url}"><strong>{safe_title}</strong></a>'
            f' · <code>{safe_lang}</code> · <code>{counts}</code>'
            f' — {safe_desc}（贡献者 · 已核验 {merged} 个合并 PR：{pr_links}）'
        )
    return f'- <a href="{url}"><strong>{safe_title}</strong></a> · <code>{safe_lang}</code> · <code>{counts}</code> — {safe_desc}'


def update_readme(readme, profile, contributions):
    stats = profile['stats']
    stats_alt = (
        f'GitHub 公开数据：{stats["publicRepositories"]} 个公开仓库；'
        f'自有非 Fork 仓库共 {stats["originalStars"]} Stars、{stats["originalForks"]} Forks；'
        f'{profile["user"]["followers"]} 位关注者。每六小时自动更新，数据日期 {profile["snapshotDate"]}。'
    )
    readme = replace_region(readme, 'stats', picture('stats', stats_alt))
    calendar = (
        '<a href="https://github.com/' + profile['user']['login'] + '?tab=overview">\n'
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
    sections = []
    if owned:
        sections.append('### 自有工具\n\n' + '\n'.join(_format_project_line(p) for p in owned))
    if contributed:
        sections.append('### 上游贡献\n\n' + '\n'.join(_format_project_line(p) for p in contributed))
    readme = replace_region(readme, 'projects', '\n\n'.join(sections) if sections else '暂无项目')
    return cache_asset_urls(readme)


def main():
    profile_path = ROOT / 'data/github-profile.json'
    profile = json.loads(profile_path.read_text(encoding='utf-8-sig'))
    contributions = json.loads((ROOT / 'data/contributions.json').read_text(encoding='utf-8-sig'))
    if profile['snapshotDate'] != contributions['snapshotDate']:
        raise ValueError('Profile and contributions must have the same data date')
    featured = json.loads((ROOT / 'data/featured-projects.json').read_text(encoding='utf-8'))['projects']
    profile['projects'] = select_projects(profile, featured=featured)
    profile_path.write_text(json.dumps(profile, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    generate_identity.main()
    readme_path = ROOT / 'README.md'
    readme = update_readme(readme_path.read_text(encoding='utf-8'), profile, contributions)
    readme_path.write_text(readme, encoding='utf-8', newline='\n')
    print('Updated borderless SVGs, curated project list, and content-based image versions.')


if __name__ == '__main__':
    main()
