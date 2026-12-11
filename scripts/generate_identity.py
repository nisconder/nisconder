"""Abstract 'Emergence' (显影) artwork, colophon stats, and chromatic activity SVGs.

Standard library only. Reads normalized GitHub snapshot JSON without network calls.
"""
from __future__ import annotations

from datetime import date
import html
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
PALETTES = {
    "dark": dict(
        ground="#101521",
        monolith="#06080d",
        ink="#f4f0e8",
        muted="#8e98ab",
        rule="#273042",
        cobalt="#2e5bff",
        cobalt_hi="#6286ff",
        vermilion="#ff4a3a",
        overprint="#b62e6a",
        grain="#2b364d",
        levels=["#181e2c", "#223b8c", "#2e5bff", "#a33c7c", "#ff4a3a"],
    ),
    "light": dict(
        ground="#f6f3eb",
        monolith="#111318",
        ink="#111318",
        muted="#5b6270",
        rule="#d5d0c3",
        cobalt="#1b46e6",
        cobalt_hi="#4e74ff",
        vermilion="#e63a2a",
        overprint="#9e2458",
        grain="#cbc5b7",
        levels=["#e6e1d6", "#a7b9f8", "#2d55ee", "#9b336b", "#e63a2a"],
    ),
}


def esc(value):
    return html.escape(str(value), quote=True)


def text(x, y, value, size=14, fill="ink", *, p, anchor=None, weight=None, spacing=None, cls=""):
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
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">\n'
        f'<title id="title">{esc(name)}</title><desc id="desc">{esc(description)}</desc>\n'
        f'<style>\n'
        f"text{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans CJK SC','Microsoft YaHei',sans-serif}}\n"
        f".mono{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}\n"
        f"{css}\n"
        f"@media(prefers-reduced-motion:reduce){{.kinetic,.kinetic *{{animation:none!important}}}}\n"
        f'</style>{content}</svg>'
    )


def _halftone_field(w, h, p, *, cx, cy, max_r, cols, rows):
    """Generate a mathematically modulated halftone field representing latent-to-visible emergence."""
    dots = []
    dx = w / cols
    dy = h / rows
    for ix in range(cols):
        for iy in range(rows):
            x = (ix + 0.5) * dx
            y = (iy + 0.5) * dy
            dist = math.hypot((x - cx) * 0.85, y - cy)
            wave = 0.5 + 0.5 * math.cos(dist * 0.028 - ix * 0.14)
            falloff = max(0.0, 1.0 - dist / max_r)
            radius = 0.7 + 3.6 * (falloff ** 1.15) * (0.35 + 0.65 * wave)
            if radius < 0.85:
                continue
            use_cobalt = falloff > 0.45 and (ix + iy) % 3 == 0
            color = p["cobalt_hi"] if use_cobalt else p["grain"]
            opacity = 0.25 + 0.55 * falloff
            dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{radius:.2f}" fill="{color}" opacity="{opacity:.2f}"/>')
    return "".join(dots)


def _reg_mark(x, y, color):
    return f'<path d="M{x-6} {y}h12M{x} {y-6}v12" stroke="{color}" stroke-width="1" opacity="0.5"/>'


def emergence(p, mobile=False):
    """Original abstract artwork on the theme of Emergence (显影)."""
    if mobile:
        w, h = 440, 490
        field = _halftone_field(w, h, p, cx=275, cy=210, max_r=310, cols=18, rows=20)
        strata = "".join(
            f'<path d="M120 {138 + i * 11} L410 {108 + i * 11}" stroke="#f4f0e8" stroke-width="1.1" opacity="0.26"/>'
            for i in range(14)
        )
        # Mobile composition: towering diagonal monolith cut by a glowing cobalt disc and vermilion prism.
        monolith_path = "M204 20 H368 L308 490 H144 Z"
        outside_path = f"M0 0 H{w} V{h} H0 Z {monolith_path}"
        disc_cx, disc_cy, disc_r = 285, 190, 152
        slash_path = "M22 228 L440 164 L440 242 L22 306 Z"
        css = "@keyframes drift{0%,100%{transform:translate(0,0)}50%{transform:translate(4px,-5px)}} .drift{animation:drift 11s ease-in-out infinite}"
        content = f'''<defs>
<clipPath id="frame"><rect width="{w}" height="{h}" rx="16"/></clipPath>
<clipPath id="mono-clip"><path d="{monolith_path}"/></clipPath>
<clipPath id="out-clip"><path d="{outside_path}" clip-rule="evenodd"/></clipPath>
<clipPath id="slash-clip"><path d="{slash_path}"/></clipPath>
<radialGradient id="cobalt-glow" cx=".38" cy=".35" r=".7">
  <stop offset="0%" stop-color="{p['cobalt_hi']}"/><stop offset="100%" stop-color="{p['cobalt']}"/>
</radialGradient>
<linearGradient id="vermilion-grad" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0%" stop-color="{p['vermilion']}"/><stop offset="100%" stop-color="{p['overprint']}"/>
</linearGradient>
</defs>
<g clip-path="url(#frame)">
<rect width="{w}" height="{h}" fill="{p['ground']}"/>
{field}
<circle cx="155" cy="245" r="196" fill="none" stroke="{p['rule']}" stroke-width="1"/>
<g class="kinetic">
  <circle class="drift" cx="{disc_cx}" cy="{disc_cy}" r="{disc_r}" fill="url(#cobalt-glow)" opacity="0.92"/>
</g>
<path d="{monolith_path}" fill="{p['monolith']}"/>
<g clip-path="url(#mono-clip)">
  <circle cx="{disc_cx}" cy="{disc_cy}" r="{disc_r}" fill="{p['cobalt']}" opacity="0.34"/>
  {strata}
</g>
<path d="{slash_path}" fill="url(#vermilion-grad)" opacity="0.92"/>
<g clip-path="url(#slash-clip)">
  <g clip-path="url(#mono-clip)">
    <rect width="{w}" height="{h}" fill="{p['overprint']}" opacity="0.65"/>
    {strata}
  </g>
</g>
<path d="M44 342 H396" stroke="{p['ink']}" stroke-width="1" opacity="0.20"/>
<g clip-path="url(#out-clip)">
  <text x="34" y="424" font-size="58" font-weight="800" letter-spacing="-2.4" fill="{p['ink']}">nisconder</text>
</g>
<g clip-path="url(#mono-clip)">
  <text x="34" y="419" font-size="58" font-weight="800" letter-spacing="-2.4" fill="#f4f0e8">nisconder</text>
</g>
<circle cx="348" cy="406" r="5" fill="{p['vermilion']}"/>
{_reg_mark(24, 24, p['muted'])}{_reg_mark(w-24, h-24, p['muted'])}
</g>'''
        return wrap(w, h, "nisconder — 显影", "抽象构成作品：潜影点阵、群青圆面、黑石立面与朱红切片叠印交汇，在交界处完成显影。", content, css)

    w, h = 1000, 430
    field = _halftone_field(w, h, p, cx=600, cy=210, max_r=540, cols=36, rows=16)
    strata = "".join(
        f'<path d="M460 {70 + i * 16} L920 {18 + i * 16}" stroke="#f4f0e8" stroke-width="1.15" opacity="0.30"/>'
        for i in range(20)
    )
    monolith_path = "M510 0 H748 L648 430 H410 Z"
    outside_path = f"M0 0 H{w} V{h} H0 Z {monolith_path}"
    disc_cx, disc_cy, disc_r = 716, 205, 198
    slash_path = "M575 72 L960 22 L960 144 L540 194 Z"
    css = "@keyframes drift{0%,100%{transform:translate(0,0)}50%{transform:translate(-6px,5px)}} .drift{animation:drift 12s ease-in-out infinite}"
    content = f'''<defs>
<clipPath id="frame"><rect width="{w}" height="{h}" rx="18"/></clipPath>
<clipPath id="mono-clip"><path d="{monolith_path}"/></clipPath>
<clipPath id="out-clip"><path d="{outside_path}" clip-rule="evenodd"/></clipPath>
<clipPath id="slash-clip"><path d="{slash_path}"/></clipPath>
<radialGradient id="cobalt-glow" cx=".36" cy=".34" r=".72">
  <stop offset="0%" stop-color="{p['cobalt_hi']}"/><stop offset="100%" stop-color="{p['cobalt']}"/>
</radialGradient>
<linearGradient id="vermilion-grad" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0%" stop-color="{p['vermilion']}"/><stop offset="100%" stop-color="{p['overprint']}"/>
</linearGradient>
</defs>
<g clip-path="url(#frame)">
<rect width="{w}" height="{h}" fill="{p['ground']}"/>
{field}
<circle cx="380" cy="230" r="275" fill="none" stroke="{p['rule']}" stroke-width="1"/>
<path d="M88 345 A 420 420 0 0 1 830 58" fill="none" stroke="{p['cobalt_hi']}" stroke-width="1.2" opacity="0.4"/>
<g class="kinetic">
  <circle class="drift" cx="{disc_cx}" cy="{disc_cy}" r="{disc_r}" fill="url(#cobalt-glow)" opacity="0.94"/>
</g>
<path d="{monolith_path}" fill="{p['monolith']}"/>
<g clip-path="url(#mono-clip)">
  <circle cx="{disc_cx}" cy="{disc_cy}" r="{disc_r}" fill="{p['cobalt']}" opacity="0.38"/>
  {strata}
</g>
<path d="{slash_path}" fill="url(#vermilion-grad)" opacity="0.94"/>
<g clip-path="url(#slash-clip)">
  <g clip-path="url(#mono-clip)">
    <rect width="{w}" height="{h}" fill="{p['overprint']}" opacity="0.72"/>
    {strata}
  </g>
</g>
<rect x="64" y="218" width="42" height="5" fill="{p['vermilion']}"/>
<g clip-path="url(#out-clip)">
  <text x="62" y="330" font-size="94" font-weight="800" letter-spacing="-3.8" fill="{p['ink']}">nisconder</text>
</g>
<g clip-path="url(#mono-clip)">
  <text x="62" y="324" font-size="94" font-weight="800" letter-spacing="-3.8" fill="#f4f0e8">nisconder</text>
</g>
<circle cx="520" cy="306" r="7" fill="{p['vermilion']}"/>
{_reg_mark(28, 28, p['muted'])}{_reg_mark(w-28, h-28, p['muted'])}
</g>'''
    return wrap(
        w,
        h,
        "nisconder — 显影",
        "抽象构成作品：潜影点阵、群青圆面、黑石立面与朱红切片叠印交汇，在交界处完成显影。",
        content,
        css,
    )


def statistics(p, data, mobile=False):
    values = [
        (data["stats"]["publicRepositories"], "公开仓库", "cobalt"),
        (data["stats"]["originalStars"], "自有 Stars", "vermilion"),
        (data["stats"]["originalForks"], "自有 Forks", "cobalt"),
        (data["user"]["followers"], "关注者", "vermilion"),
    ]
    if mobile:
        w, h = 440, 138
        content = [
            f'<path d="M0 56h{w}" stroke="{p["rule"]}" stroke-width="1"/>',
            f'<path d="M214 6v42M214 64v40" stroke="{p["rule"]}" stroke-width="1"/>',
        ]
        for index, (value, label, accent) in enumerate(values):
            x = 2 if index % 2 == 0 else 230
            y = 26 if index < 2 else 84
            content.append(f'<circle cx="{x + 4}" cy="{y - 8}" r="3.5" fill="{p[accent]}"/>')
            content.append(text(x + 16, y, f"{value:,}", 24, p=p, weight=700, cls="mono"))
            content.append(text(x + 16, y + 19, label, 13, "muted", p=p))
        content.append(text(2, 120, f'非 Fork 自有仓库 · {data["snapshotDate"]}', 12, "muted", p=p, cls="mono"))
        return wrap(
            w,
            h,
            "GitHub 公开数据",
            f'公开仓库 {values[0][0]}，自有非 Fork Stars {values[1][0]}、Forks {values[2][0]}，关注者 {values[3][0]}。更新 {data["snapshotDate"]}。',
            "".join(content),
        )

    w, h = 1000, 78
    content = []
    for index, (value, label, accent) in enumerate(values):
        x = index * 184
        if index > 0:
            content.append(f'<path d="M{x - 24} 12v48" stroke="{p["rule"]}" stroke-width="1"/>')
        content.append(f'<rect x="{x}" y="12" width="16" height="3.5" fill="{p[accent]}"/>')
        content.append(text(x, 42, f"{value:,}", 28, p=p, weight=700, cls="mono"))
        content.append(text(x, 62, label, 14, "muted", p=p))
    content.append(text(w, 36, "自有非 Fork 仓库", 13, "muted", p=p, anchor="end"))
    content.append(text(w, 58, data["snapshotDate"], 13, "muted", p=p, anchor="end", cls="mono"))
    return wrap(
        w,
        h,
        "GitHub 公开数据",
        f'公开仓库 {values[0][0]}，自有非 Fork Stars {values[1][0]}、Forks {values[2][0]}，关注者 {values[3][0]}。更新 {data["snapshotDate"]}。',
        "".join(content),
    )


def activity(p, data, mobile=False):
    weeks = data["weeks"][-26:] if mobile else data["weeks"]
    count = sum(d["contributionCount"] for week in weeks for d in week["contributionDays"])
    level_keys = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]

    if mobile:
        w, h = 440, 152
        pitch, radius, row_pitch = 16.4, 4.7, 14
        x0 = (w - (len(weeks) - 1) * pitch) / 2
        y0 = 40
        legend_x = w - 78
        content = [
            text(2, 18, "近半年", 15, p=p, weight=650),
            f'<circle cx="58" cy="13" r="3.5" fill="{p["vermilion"]}"/>',
            text(68, 18, f"{count} 次", 15, "ink", p=p, weight=650, cls="mono"),
        ]
        for idx, color in enumerate(p["levels"]):
            content.append(f'<circle cx="{legend_x + idx * 14}" cy="13" r="4" fill="{color}"/>')
        footer_size = 12
    else:
        w, h = 1000, 166
        pitch, radius, row_pitch = 18.5, 5.0, 15
        x0 = (w - (len(weeks) - 1) * pitch) / 2
        y0 = 44
        legend_x = w - 92
        content = [
            text(2, 20, "近一年", 16, p=p, weight=650),
            f'<circle cx="62" cy="15" r="4" fill="{p["vermilion"]}"/>',
            text(74, 20, f"{count} 次贡献", 16, "ink", p=p, weight=650, cls="mono"),
        ]
        for idx, color in enumerate(p["levels"]):
            content.append(f'<circle cx="{legend_x + idx * 16}" cy="15" r="4.5" fill="{color}"/>')
        footer_size = 12

    for col, week in enumerate(weeks):
        for day in week["contributionDays"]:
            weekday = (date.fromisoformat(day["date"]).weekday() + 1) % 7
            level = level_keys.index(day["contributionLevel"])
            cx = x0 + col * pitch
            cy = y0 + weekday * row_pitch
            content.append(
                f'<circle cx="{cx:.1f}" cy="{cy}" r="{radius}" fill="{p["levels"][level]}">'
                f'<title>{day["date"]}: {day["contributionCount"]} contributions</title></circle>'
            )

    content.append(text(2, h - 5, data["snapshotDate"], footer_size, "muted", p=p, cls="mono"))
    return wrap(
        w,
        h,
        "Nisconder 的贡献显影",
        f'每六小时自动更新。数据日期 {data["snapshotDate"]}，图中显示 {count} 次贡献。',
        "".join(content),
    )


def main():
    data = json.loads((ROOT / "data/contributions.json").read_text(encoding="utf-8-sig"))
    profile = json.loads((ROOT / "data/github-profile.json").read_text(encoding="utf-8-sig"))
    assert sum(d["contributionCount"] for w in data["weeks"] for d in w["contributionDays"]) == data["totalContributions"]
    ASSETS.mkdir(exist_ok=True)
    for mode, p in PALETTES.items():
        for mobile in (False, True):
            suffix = ("mobile-" if mobile else "") + mode
            for name, svg in (
                ("emergence", emergence(p, mobile)),
                ("stats", statistics(p, profile, mobile)),
                ("activity", activity(p, data, mobile)),
            ):
                ET.fromstring(svg)
                (ASSETS / f"{name}-{suffix}.svg").write_text(svg, encoding="utf-8", newline="\n")
    print("Generated 12 Emergence SVGs (emergence, stats, activity); contribution counts reconcile.")


if __name__ == "__main__":
    main()
