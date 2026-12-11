"""Original identity, statistics, and contribution SVGs from saved GitHub data.

Standard library only. The contribution data is a saved GitHub GraphQL response;
running this generator does not make network calls or execute project code.
"""
from __future__ import annotations

from datetime import date
import html
import json
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
PALETTES = {
    "dark": dict(
        bg="#11171f",
        surface="#161d26",
        well="#0c1016",
        line="#2a3441",
        ink="#f1eee8",
        muted="#9aa6b5",
        ice="#5eead4",
        gold="#f5a65b",
        zero="#1b232e",
        levels=["#1b232e", "#194442", "#206b67", "#2e9f97", "#5eead4"],
    ),
    "light": dict(
        bg="#f9f7f2",
        surface="#ffffff",
        well="#f2efe8",
        line="#d8d2c5",
        ink="#181c22",
        muted="#57606a",
        ice="#0f766e",
        gold="#b45309",
        zero="#eae5da",
        levels=["#eae5da", "#b8dfd9", "#6ebcb3", "#268f86", "#0f766e"],
    ),
}


def esc(value):
    return html.escape(str(value), quote=True)


def text(x, y, value, size=22, fill="ink", *, p, anchor=None, weight=None, spacing=None, cls=""):
    attrs = f'x="{x}" y="{y}" font-size="{size}" fill="{p.get(fill, fill)}"'
    if anchor:
        attrs += f' text-anchor="{anchor}"'
    if weight:
        attrs += f' font-weight="{weight}"'
    if spacing is not None:
        attrs += f' letter-spacing="{spacing}"'
    if cls:
        attrs += f' class="{cls}"'
    return f'<text {attrs}>{esc(value)}</text>'


def wrap(width, height, name, description, content, css=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">
<title id="title">{esc(name)}</title><desc id="desc">{esc(description)}</desc>
<style>
text{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans CJK SC','Microsoft YaHei',sans-serif}} .mono{{font-family:Consolas,'Cascadia Code','SFMono-Regular',monospace}}
{css}
@media(prefers-reduced-motion:reduce){{.motion,.motion *{{animation:none!important}} .moving-mark{{display:none}}}}
</style>{content}</svg>'''


def _drafting_dots(w, h, p, step=36):
    dots = []
    for x in range(28, w - 16, step):
        for y in range(24, h - 16, step):
            dots.append(f'<circle cx="{x}" cy="{y}" r="1" fill="{p["line"]}" opacity=".55"/>')
    return "".join(dots)


def hero(p, mobile=False):
    w, h = (480, 232) if mobile else (1100, 238)
    grid = _drafting_dots(w, h, p, 34 if mobile else 40)
    if mobile:
        trace = f"M24 {h-18} H456"
        content = f'''<defs>
<linearGradient id="top-edge" x1="0" y1="0" x2="1" y2="0"><stop stop-color="{p['ice']}"/><stop offset=".55" stop-color="{p['gold']}"/><stop offset="1" stop-color="{p['ice']}" stop-opacity=".2"/></linearGradient>
<clipPath id="crop"><rect width="{w}" height="{h}" rx="14"/></clipPath></defs>
<g clip-path="url(#crop)">
<rect width="{w}" height="{h}" fill="{p['bg']}"/>
{grid}
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="14" fill="none" stroke="{p['line']}"/>
<path d="M16 1h{w-32}" stroke="url(#top-edge)" stroke-width="2.5"/>
<circle cx="30" cy="36" r="4" fill="{p['ice']}"/>
{text(42, 41, 'NISCONDER // WORKBENCH', 14, 'ice', p=p, weight=600, spacing=1.2, cls='mono')}
<text x="26" y="102" font-size="48" font-weight="700" letter-spacing="-1.5" fill="{p['ink']}">Nisconder<tspan fill="{p['gold']}">.</tspan></text>
{text(26, 138, '本地优先开发工具 · 安全审计 · 系统实验', 18, 'muted', p=p)}
<g>
  <rect x="26" y="160" width="112" height="32" rx="7" fill="{p['surface']}" stroke="{p['line']}"/>
  {text(82, 182, '供应链检查', 15, 'ink', p=p, anchor='middle')}
  <rect x="148" y="160" width="100" height="32" rx="7" fill="{p['surface']}" stroke="{p['line']}"/>
  {text(198, 182, '本机诊断', 15, 'ink', p=p, anchor='middle')}
  <rect x="258" y="160" width="108" height="32" rx="7" fill="{p['surface']}" stroke="{p['line']}"/>
  {text(312, 182, '8086 实验', 15, 'ink', p=p, anchor='middle')}
</g>
<path d="{trace}" stroke="{p['line']}" stroke-width="1.2"/>
<circle class="moving-mark" r="2.5" fill="{p['gold']}"><animateMotion dur="9s" repeatCount="indefinite" path="{trace}"/></circle>
</g>'''
    else:
        trace = "M748 78 V170 M748 96 H1034 M748 142 H1034"
        signal = "M748 78 V170"
        content = f'''<defs>
<linearGradient id="top-edge" x1="0" y1="0" x2="1" y2="0"><stop stop-color="{p['ice']}"/><stop offset=".5" stop-color="{p['gold']}"/><stop offset="1" stop-color="{p['ice']}" stop-opacity=".15"/></linearGradient>
<radialGradient id="glow" cx=".22" cy=".35" r=".6"><stop stop-color="{p['ice']}" stop-opacity=".10"/><stop offset="1" stop-color="{p['bg']}" stop-opacity="0"/></radialGradient>
<clipPath id="crop"><rect width="{w}" height="{h}" rx="16"/></clipPath></defs>
<g clip-path="url(#crop)">
<rect width="{w}" height="{h}" fill="{p['bg']}"/>
<rect width="{w}" height="{h}" fill="url(#glow)"/>
{grid}
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="16" fill="none" stroke="{p['line']}"/>
<path d="M20 1h{w-40}" stroke="url(#top-edge)" stroke-width="2.5"/>
<circle cx="48" cy="44" r="4.5" fill="{p['ice']}"/>
{text(63, 49, 'NISCONDER // LOCAL-FIRST DEVELOPER WORKBENCH', 15, 'ice', p=p, weight=600, spacing=1.3, cls='mono')}
<text x="44" y="122" font-size="68" font-weight="700" letter-spacing="-2" fill="{p['ink']}">Nisconder<tspan fill="{p['gold']}">.</tspan></text>
{text(46, 160, '本地优先的开发工具、供应链检查与计算机系统实验', 22, 'muted', p=p)}
<g>
  <rect x="46" y="180" width="126" height="34" rx="8" fill="{p['surface']}" stroke="{p['line']}"/>
  <circle cx="62" cy="197" r="3" fill="{p['gold']}"/>
  {text(73, 203, '安装前审计', 16, 'ink', p=p)}
  <rect x="184" y="180" width="126" height="34" rx="8" fill="{p['surface']}" stroke="{p['line']}"/>
  <circle cx="200" cy="197" r="3" fill="{p['ice']}"/>
  {text(211, 203, 'WSL / 端口', 16, 'ink', p=p)}
  <rect x="322" y="180" width="138" height="34" rx="8" fill="{p['surface']}" stroke="{p['line']}"/>
  <circle cx="338" cy="197" r="3" fill="{p['gold']}"/>
  {text(349, 203, '16 位汇编实验', 16, 'ink', p=p)}
</g>
<g>
  <rect x="708" y="28" width="356" height="182" rx="12" fill="{p['surface']}" stroke="{p['line']}"/>
  <rect x="724" y="44" width="324" height="150" rx="8" fill="{p['well']}" stroke="{p['line']}"/>
  <path d="{trace}" stroke="{p['line']}" stroke-width="1" opacity=".8"/>
  <circle cx="748" cy="78" r="4" fill="{p['gold']}"/>
  {text(762, 83, '01  npm-safe', 16, 'ink', p=p, weight=600, cls='mono')}
  {text(1034, 83, '静态审计', 15, 'muted', p=p, anchor='end')}
  <circle cx="748" cy="124" r="4" fill="{p['ice']}"/>
  {text(762, 129, '02  portdoc', 16, 'ink', p=p, weight=600, cls='mono')}
  {text(1034, 129, 'IPv4 / v6', 15, 'muted', p=p, anchor='end')}
  <circle cx="748" cy="170" r="4" fill="{p['gold']}"/>
  {text(762, 175, '03  8086-lab', 16, 'ink', p=p, weight=600, cls='mono')}
  {text(1034, 175, 'AX: 1234h', 15, 'ice', p=p, anchor='end', cls='mono')}
  <circle class="moving-mark" r="3" fill="{p['gold']}" opacity=".9"><animateMotion dur="8s" repeatCount="indefinite" path="{signal}"/></circle>
</g>
</g>'''
    return wrap(
        w,
        h,
        "Nisconder",
        "Nisconder 的个人主页工作台。本地优先开发工具、安全审计与计算机系统实验；静态时全部文字清晰可读。",
        content,
    )


def statistics(p, data, mobile=False):
    w, h = (480, 286) if mobile else (1100, 194)
    values = [
        (data['stats']['publicRepositories'], '公开仓库', 'ice'),
        (data['stats']['originalStars'], 'Stars', 'gold'),
        (data['stats']['originalForks'], 'Forks', 'ice'),
        (data['user']['followers'], '关注者', 'gold'),
    ]
    pad = 20 if mobile else 32
    content = f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="{p["bg"]}" stroke="{p["line"]}"/>'
    content += f'<circle cx="{pad+5}" cy="29" r="4" fill="{p["ice"]}"/>'
    content += text(pad + 17, 35, 'GitHub 公开数据', 20 if mobile else 22, p=p, weight=600)
    content += text(w - pad, 35, f'更新 {data["snapshotDate"]}', 16 if mobile else 18, p=p, anchor='end', fill='muted', cls='mono')
    for index, (value, label, accent) in enumerate(values):
        if mobile:
            cw, ch = 212, 86
            cx = 20 + (index % 2) * 228
            cy = 56 + (index // 2) * 98
        else:
            cw, ch = 244, 92
            cx = 32 + index * 264
            cy = 56
        content += f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="9" fill="{p["surface"]}" stroke="{p["line"]}"/>'
        content += f'<rect x="{cx+12}" y="{cy+12}" width="22" height="3" rx="1.5" fill="{p[accent]}"/>'
        content += text(cx + 14, cy + (51 if mobile else 54), f'{value:,}', 30 if mobile else 36, p=p, weight=650, cls='mono')
        content += text(cx + 14, cy + (76 if mobile else 79), label, 18 if mobile else 19, p=p, fill='muted')
    content += text(pad, h - 14, 'Stars / Forks 统计自有非 Fork 公开仓库', 17 if mobile else 18, p=p, fill='muted')
    return wrap(
        w,
        h,
        'GitHub 公开数据',
        f'每六小时自动更新的公开仓库、获星、Fork 和关注者统计。数据日期 {data["snapshotDate"]}。',
        content,
    )


def activity(p, data, mobile=False):
    weeks = data['weeks'][-26:] if mobile else data['weeks']
    w, h = (480, 208) if mobile else (1100, 234)
    pitch, size = (16, 10) if mobile else (18.3, 12)
    x0 = (w - ((len(weeks) - 1) * pitch + size)) / 2
    y0 = 64 if mobile else 70
    count = sum(d['contributionCount'] for week in weeks for d in week['contributionDays'])
    title = '近半年贡献日历' if mobile else '近一年贡献日历'
    pad = 20 if mobile else 32
    content = [
        f'<defs><clipPath id="activity-crop"><rect x="{x0}" y="{y0}" width="{w-2*x0}" height="108"/></clipPath>'
        f'<linearGradient id="sweep"><stop stop-color="{p["ice"]}" stop-opacity="0"/><stop offset=".5" stop-color="{p["ice"]}" stop-opacity=".16"/><stop offset="1" stop-color="{p["ice"]}" stop-opacity="0"/></linearGradient></defs>',
        f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="{p["bg"]}" stroke="{p["line"]}"/>',
        f'<rect x="{pad}" y="50" width="{w-2*pad}" height="{h-88}" rx="8" fill="{p["surface"]}" stroke="{p["line"]}"/>',
        f'<circle cx="{pad+5}" cy="29" r="4" fill="{p["gold"]}"/>',
        text(pad + 17, 35, title, 20 if mobile else 22, p=p, weight=600),
        text(w - pad, 35, f'{count} 次贡献', 17 if mobile else 19, p=p, anchor='end', fill='ice', weight=600, cls='mono'),
    ]
    level_keys = ['NONE', 'FIRST_QUARTILE', 'SECOND_QUARTILE', 'THIRD_QUARTILE', 'FOURTH_QUARTILE']
    for col, week in enumerate(weeks):
        for day in week['contributionDays']:
            weekday = (date.fromisoformat(day['date']).weekday() + 1) % 7
            level = level_keys.index(day['contributionLevel'])
            content.append(
                f'<rect x="{x0+col*pitch:.1f}" y="{y0+weekday*14}" width="{size}" height="{size}" rx="2.5" fill="{p["levels"][level]}">'
                f'<title>{day["date"]}: {day["contributionCount"]} contributions</title></rect>'
            )
    # A slow wash passes above the real grid. It never changes the underlying values.
    content.append(
        f'<g clip-path="url(#activity-crop)"><rect class="moving-mark" x="{x0}" y="{y0}" width="100" height="100" fill="url(#sweep)">'
        f'<animateTransform attributeName="transform" type="translate" from="-110 0" to="{w} 0" dur="16s" repeatCount="indefinite"/></rect></g>'
    )
    content.append(text(pad, h - 14, f'自动更新 · {data["snapshotDate"]}', 17 if mobile else 18, p=p, fill='muted'))
    # Compact legend on right
    legend_x = w - pad - (5 * 14 + 44)
    content.append(text(legend_x - 8, h - 14, '少', 15, p=p, anchor='end', fill='muted'))
    for idx, color in enumerate(p['levels']):
        content.append(f'<rect x="{legend_x + idx * 14}" y="{h-25}" width="11" height="11" rx="2.5" fill="{color}"/>')
    content.append(text(legend_x + 5 * 14 + 4, h - 14, '多', 15, p=p, fill='muted'))
    return wrap(
        w,
        h,
        'Nisconder 的贡献日历',
        f'每六小时自动更新。数据日期 {data["snapshotDate"]}，图中显示 {count} 次贡献。',
        ''.join(content),
    )


def section(p, mobile=False, *, title='精选项目', subtitle='自有工具与上游核验贡献', accent='gold'):
    w, h = (480, 58) if mobile else (1100, 66)
    content = f'<rect x="0" y="14" width="5" height="{28 if mobile else 30}" rx="2.5" fill="{p[accent]}"/>'
    content += text(16, 36 if mobile else 38, title, 23 if mobile else 27, p=p, weight=650)
    if not mobile:
        content += text(w, 37, subtitle, 18, p=p, anchor='end', fill='muted')
    content += f'<path d="M0 {h-4}h{w}" stroke="{p["line"]}" stroke-width="1"/>'
    return wrap(w, h, title, f'{title}：{subtitle}', content)


def section_owned(p, mobile=False):
    return section(
        p,
        mobile,
        title='自有开源项目',
        subtitle='由 nisconder 原创开发与维护',
        accent='gold',
    )


def section_contrib(p, mobile=False):
    return section(
        p,
        mobile,
        title='上游开源贡献',
        subtitle='经 PR API 逐条核验的外部合并提交',
        accent='ice',
    )


def notes(p, mobile=False):
    w, h = (480, 152) if mobile else (1100, 134)
    content = f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="{p["bg"]}" stroke="{p["line"]}"/>'
    content += f'<rect x="1" y="16" width="4" height="{h-32}" rx="2" fill="{p["gold"]}"/>'
    if mobile:
        content += text(24, 44, '技术笔记与系统记录', 24, p=p, weight=650)
        content += text(24, 80, '计算机系统、工具开发与排障笔记', 18, p=p, fill='muted')
        content += f'<rect x="24" y="100" width="140" height="34" rx="8" fill="{p["surface"]}" stroke="{p["ice"]}"/>'
        content += text(94, 123, '文章列表 ↗', 17, 'ice', p=p, anchor='middle', weight=600)
    else:
        # Left notebook glyph
        content += f'<g transform="translate(30 34)" fill="none" stroke="{p["line"]}" stroke-width="1.6">'
        content += f'<rect width="58" height="66" rx="8" fill="{p["surface"]}"/>'
        content += f'<path d="M14 20h30M14 33h24M14 46h28" stroke="{p["ice"]}" stroke-linecap="round"/>'
        content += f'<circle cx="48" cy="14" r="4" fill="{p["gold"]}" stroke="none"/></g>'
        content += text(110, 56, '技术笔记与系统记录', 28, p=p, weight=650)
        content += text(110, 93, '计算机系统（ICS / 8086）、工具工程化与日常排障记录', 20, p=p, fill='muted')
        content += f'<rect x="910" y="45" width="156" height="44" rx="10" fill="{p["surface"]}" stroke="{p["ice"]}"/>'
        content += text(988, 74, '阅读文章 ↗', 19, 'ice', p=p, anchor='middle', weight=600)
    return wrap(w, h, '技术笔记', '计算机系统、工具开发与使用记录。', content)


def main():
    data = json.loads((ROOT / 'data/contributions.json').read_text(encoding='utf-8-sig'))
    profile = json.loads((ROOT / 'data/github-profile.json').read_text(encoding='utf-8-sig'))
    assert sum(d['contributionCount'] for w in data['weeks'] for d in w['contributionDays']) == data['totalContributions']
    ASSETS.mkdir(exist_ok=True)
    renderers = [
        ('hero', hero),
        ('section', section),
        ('section-owned', section_owned),
        ('section-contrib', section_contrib),
        ('notes', notes),
    ]
    for mode, p in PALETTES.items():
        for mobile in [False, True]:
            suffix = ('mobile-' if mobile else '') + mode
            for name, renderer in renderers:
                svg = renderer(p, mobile)
                ET.fromstring(svg)
                (ASSETS / f'{name}-{suffix}.svg').write_text(svg, encoding='utf-8', newline='\n')
            svg = activity(p, data, mobile)
            ET.fromstring(svg)
            (ASSETS / f'activity-{suffix}.svg').write_text(svg, encoding='utf-8', newline='\n')
            svg = statistics(p, profile, mobile)
            ET.fromstring(svg)
            (ASSETS / f'stats-{suffix}.svg').write_text(svg, encoding='utf-8', newline='\n')
    print('Generated 28 identity and data SVGs; contribution counts reconcile with the saved GitHub snapshot.')


if __name__ == '__main__':
    main()
