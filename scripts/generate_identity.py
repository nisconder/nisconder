"""Compact 'Emergence' (显影) masthead, progressive horizon rules, glyphs, stats, and activity SVGs.

Standard library only. Reads normalized GitHub snapshot JSON without network calls.
"""
from __future__ import annotations

from datetime import date
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from emergence_theme import (
    PALETTES,
    clean_text,
    esc,
    halftone_field,
    reg_mark,
    text,
    validate_svg,
    wrap_svg,
)

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"


def emergence(p, mobile=False, login="nisconder"):
    """Compact monograph masthead on the theme of Emergence (显影)."""
    safe_login = clean_text(login) or "nisconder"
    escaped_login = esc(safe_login)
    if mobile:
        w, h = 440, 168
        font_sz = min(44, max(24, round(44 * 9 / max(9, len(safe_login)))))
        field = halftone_field(w, h, p, cx=295, cy=84, max_r=260, cols=20, rows=7)
        strata = "".join(
            f'<path d="M188 {20 + i * 16} L416 {4 + i * 16}" stroke="#f4f0e8" stroke-width="1" opacity="0.28"/>'
            for i in range(9)
        )
        monolith_path = "M222 0 H352 L308 168 H178 Z"
        outside_path = f"M0 0 H{w} V{h} H0 Z {monolith_path}"
        disc_cx, disc_cy, disc_r = 324, 82, 92
        slash_path = "M232 24 L434 6 L434 48 L212 66 Z"
        css = "@keyframes drift{0%,100%{transform:translate(0,0)}50%{transform:translate(3px,-3px)}} .drift{animation:drift 11s ease-in-out infinite}"
        content = f'''<defs>
<clipPath id="frame"><rect width="{w}" height="{h}" rx="14"/></clipPath>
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
<circle cx="160" cy="88" r="118" fill="none" stroke="{p['rule']}" stroke-width="1"/>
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
    <rect width="{w}" height="{h}" fill="{p['overprint']}" opacity="0.68"/>
    {strata}
  </g>
</g>
<rect x="24" y="64" width="22" height="3.5" fill="{p['vermilion']}"/>
<g clip-path="url(#out-clip)">
  <text x="24" y="122" font-size="{font_sz}" font-weight="800" letter-spacing="-1.8" fill="{p['ink']}">{escaped_login}</text>
</g>
<g clip-path="url(#mono-clip)">
  <text x="24" y="119" font-size="{font_sz}" font-weight="800" letter-spacing="-1.8" fill="#f4f0e8">{escaped_login}</text>
</g>
<circle cx="242" cy="112" r="4" fill="{p['vermilion']}"/>
{reg_mark(16, 16, p['muted'])}{reg_mark(w-16, h-16, p['muted'])}
</g>'''
        return wrap_svg(w, h, f"{safe_login} — 显影", "抽象构成作品：潜影点阵、群青圆面、黑石立面与朱红切片叠印交汇，在交界处完成显影。", content, css)

    w, h = 1000, 184
    font_sz = min(70, max(36, round(70 * 9 / max(9, len(safe_login)))))
    field = halftone_field(w, h, p, cx=640, cy=92, max_r=490, cols=40, rows=8)
    strata = "".join(
        f'<path d="M475 {16 + i * 16} L920 {-12 + i * 16}" stroke="#f4f0e8" stroke-width="1.1" opacity="0.28"/>'
        for i in range(13)
    )
    monolith_path = "M530 0 H742 L682 184 H470 Z"
    outside_path = f"M0 0 H{w} V{h} H0 Z {monolith_path}"
    disc_cx, disc_cy, disc_r = 748, 88, 122
    slash_path = "M604 20 L962 0 L962 58 L574 78 Z"
    css = "@keyframes drift{0%,100%{transform:translate(0,0)}50%{transform:translate(-5px,3px)}} .drift{animation:drift 12s ease-in-out infinite}"
    content = f'''<defs>
<clipPath id="frame"><rect width="{w}" height="{h}" rx="14"/></clipPath>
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
<circle cx="390" cy="96" r="168" fill="none" stroke="{p['rule']}" stroke-width="1"/>
<path d="M96 154 A 340 340 0 0 1 820 18" fill="none" stroke="{p['cobalt_hi']}" stroke-width="1.1" opacity="0.42"/>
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
<rect x="48" y="62" width="34" height="4" fill="{p['vermilion']}"/>
<g clip-path="url(#out-clip)">
  <text x="48" y="132" font-size="{font_sz}" font-weight="800" letter-spacing="-2.8" fill="{p['ink']}">{escaped_login}</text>
</g>
<g clip-path="url(#mono-clip)">
  <text x="48" y="128" font-size="{font_sz}" font-weight="800" letter-spacing="-2.8" fill="#f4f0e8">{escaped_login}</text>
</g>
<circle cx="496" cy="116" r="5.5" fill="{p['vermilion']}"/>
{reg_mark(20, 20, p['muted'])}{reg_mark(w-20, h-20, p['muted'])}
</g>'''
    return wrap_svg(
        w,
        h,
        f"{safe_login} — 显影",
        "抽象构成作品：潜影点阵、群青圆面、黑石立面与朱红切片叠印交汇，在交界处完成显影。",
        content,
        css,
    )


def rule_band(p, stage, mobile=False):
    """Ultra-slim progressive Emergence horizon rule (12-16px) separating native README sections."""
    w, h = (440, 12) if mobile else (1000, 16)
    baseline = f'<path d="M0 {h - 2} H{w}" stroke="{p["rule"]}" stroke-width="1"/>'
    if stage == "online":
        dots = "".join(
            f'<circle cx="{12 + i * (18 if mobile else 26)}" cy="{h // 2}" r="{1.4 + (i % 3) * 0.6:.1f}" '
            f'fill="{p["cobalt_hi"] if i < 6 else p["grain"]}" opacity="{max(0.25, 0.9 - i * 0.05):.2f}"/>'
            for i in range(14 if mobile else 18)
        )
        content = (
            baseline
            + f'<rect x="0" y="{h - 4}" width="{44 if mobile else 76}" height="3" fill="{p["cobalt"]}"/>'
            + dots
        )
        return wrap_svg(w, h, "在线显影分隔线", "由稀疏点阵起步的潜影分隔线。", content)
    if stage == "owned":
        cut = (
            f'<path d="M0 {h - 4} H{w * 0.22:.0f} L{w * 0.24:.0f} 2 H{w * 0.36:.0f} L{w * 0.33:.0f} {h - 2} H0 Z" fill="{p["monolith"]}"/>'
            f'<path d="M{w * 0.31:.0f} {h - 2} L{w * 0.41:.0f} 2 H{w * 0.47:.0f} L{w * 0.37:.0f} {h - 2} Z" fill="{p["vermilion"]}" opacity="0.92"/>'
        )
        dots = "".join(
            f'<circle cx="{w * 0.52 + i * 22:.0f}" cy="{h // 2}" r="1.6" fill="{p["grain"]}" opacity="{0.65 - i * 0.06:.2f}"/>'
            for i in range(8)
        )
        return wrap_svg(w, h, "自有作品分隔线", "黑石切面与朱红斜切构成的分隔线。", baseline + cut + dots)
    if stage == "contrib":
        content = (
            baseline
            + f'<rect x="0" y="3" width="{w * 0.28:.0f}" height="{h - 5}" rx="2" fill="{p["cobalt"]}" opacity="0.88"/>'
            + f'<rect x="{w * 0.21:.0f}" y="3" width="{w * 0.24:.0f}" height="{h - 5}" rx="2" fill="{p["vermilion"]}" opacity="0.88"/>'
            + f'<rect x="{w * 0.21:.0f}" y="3" width="{w * 0.07:.0f}" height="{h - 5}" fill="{p["overprint"]}"/>'
            + f'<path d="M{w * 0.49:.0f} {h // 2} H{w}" stroke="{p["cobalt_hi"]}" stroke-width="1" opacity="0.38" stroke-dasharray="3 6"/>'
        )
        return wrap_svg(w, h, "上游贡献分隔线", "群青与朱红叠印交汇的分隔线。", content)
    content = (
        baseline
        + f'<path d="M0 {h - 2} H{w * 0.36:.0f}" stroke="{p["vermilion"]}" stroke-width="2.5"/>'
        + f'<path d="M{w * 0.72:.0f} {h - 2} L{w} 2 V{h - 2} Z" fill="{p["cobalt"]}" opacity="0.86"/>'
        + f'<path d="M{w * 0.84:.0f} {h - 2} L{w} 5 V{h - 2} Z" fill="{p["vermilion"]}" opacity="0.9"/>'
    )
    return wrap_svg(w, h, "数据矩阵分隔线", "完整显影地平线分隔线。", content)


def item_glyph(p, kind, mobile=False):
    """Micro 20x14 Emergence specimen badge reused inline across list items."""
    w, h = 20, 14
    if kind == "tool":
        content = (
            f'<rect width="{w}" height="{h}" rx="3" fill="{p["surface"]}"/>'
            f'<circle cx="8" cy="7" r="5" fill="{p["cobalt"]}" opacity="0.9"/>'
            f'<path d="M11 0 H18 L14 14 H7 Z" fill="{p["monolith"]}" opacity="0.88"/>'
            f'<path d="M14 2 L19 0 V5 L12 14 H10 Z" fill="{p["vermilion"]}" opacity="0.92"/>'
        )
        return wrap_svg(w, h, "在线工具标记", "群青圆面与黑石朱红斜切微缩标记。", content)
    if kind == "owned":
        content = (
            f'<rect width="{w}" height="{h}" rx="3" fill="{p["surface"]}"/>'
            f'<path d="M0 0 H14 L10 14 H0 Z" fill="{p["monolith"]}"/>'
            f'<path d="M11 0 H16 L12 14 H7 Z" fill="{p["vermilion"]}" opacity="0.94"/>'
            f'<circle cx="17" cy="4" r="2" fill="{p["cobalt"]}"/>'
        )
        return wrap_svg(w, h, "自有作品标记", "黑石斜切与朱红微缩标记。", content)
    content = (
        f'<rect width="{w}" height="{h}" rx="3" fill="{p["surface"]}"/>'
        f'<circle cx="7.5" cy="7" r="5" fill="{p["cobalt"]}" opacity="0.9"/>'
        f'<circle cx="12.5" cy="7" r="5" fill="{p["vermilion"]}" opacity="0.88"/>'
        f'<ellipse cx="10" cy="7" rx="1.8" ry="4.1" fill="{p["overprint"]}"/>'
    )
    return wrap_svg(w, h, "上游贡献标记", "双色叠印透镜像征上游协作。", content)


def statistics(p, data, mobile=False):
    values = [
        (data["stats"]["publicRepositories"], "公开仓库", "cobalt"),
        (data["stats"]["originalStars"], "自有 Stars", "vermilion"),
        (data["stats"]["originalForks"], "自有 Forks", "cobalt"),
        (data["user"]["followers"], "关注者", "vermilion"),
    ]
    if mobile:
        w, h = 440, 108
        content = [
            f'<path d="M0 46h{w}" stroke="{p["rule"]}" stroke-width="1"/>',
            f'<path d="M214 4v36M214 52v34" stroke="{p["rule"]}" stroke-width="1"/>',
        ]
        for index, (value, label, accent) in enumerate(values):
            x = 2 if index % 2 == 0 else 230
            y = 22 if index < 2 else 70
            content.append(f'<circle cx="{x + 4}" cy="{y - 7}" r="3" fill="{p[accent]}"/>')
            content.append(text(x + 14, y, f"{value:,}", 20, p=p, weight=700, cls="mono"))
            content.append(text(x + 14, y + 16, label, 12, "muted", p=p))
        content.append(text(2, 100, f'非 Fork 自有仓库 · {data["snapshotDate"]}', 11.5, "muted", p=p, cls="mono"))
        return wrap_svg(
            w,
            h,
            "GitHub 公开数据",
            f'公开仓库 {values[0][0]}，自有非 Fork Stars {values[1][0]}、Forks {values[2][0]}，关注者 {values[3][0]}。更新 {data["snapshotDate"]}。',
            "".join(content),
        )

    w, h = 1000, 64
    content = []
    for index, (value, label, accent) in enumerate(values):
        x = index * 184
        if index > 0:
            content.append(f'<path d="M{x - 24} 8v44" stroke="{p["rule"]}" stroke-width="1"/>')
        content.append(f'<rect x="{x}" y="8" width="14" height="3" fill="{p[accent]}"/>')
        content.append(text(x, 34, f"{value:,}", 23, p=p, weight=700, cls="mono"))
        content.append(text(x, 52, label, 13, "muted", p=p))
    content.append(text(w, 30, "自有非 Fork 仓库", 12.5, "muted", p=p, anchor="end"))
    content.append(text(w, 50, data["snapshotDate"], 12.5, "muted", p=p, anchor="end", cls="mono"))
    return wrap_svg(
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
        pitch, radius, row_pitch = 16.4, 4.4, 12.5
        x0 = (w - (len(weeks) - 1) * pitch) / 2
        y0 = 34
        legend_x = w - 76
        content = [
            text(2, 16, "近半年", 14, p=p, weight=650),
            f'<circle cx="54" cy="11" r="3" fill="{p["vermilion"]}"/>',
            text(64, 16, f"{count} 次", 14, "ink", p=p, weight=650, cls="mono"),
        ]
        for idx, color in enumerate(p["levels"]):
            content.append(f'<circle cx="{legend_x + idx * 14}" cy="11" r="3.8" fill="{color}"/>')
        closing = (
            f'<path d="M0 {h - 8} H{w}" stroke="{p["rule"]}" stroke-width="1"/>'
            f'<path d="M296 {h - 12} L440 {h - 24} V{h} H278 Z" fill="{p["cobalt"]}" opacity="0.85"/>'
            f'<path d="M354 {h - 14} L440 {h - 21} V{h} H338 Z" fill="{p["vermilion"]}" opacity="0.88"/>'
        )
        footer_y, footer_size = h - 14, 11.5
    else:
        w, h = 1000, 166
        pitch, radius, row_pitch = 18.5, 4.7, 13.5
        x0 = (w - (len(weeks) - 1) * pitch) / 2
        y0 = 36
        legend_x = w - 90
        content = [
            text(2, 18, "近一年", 15, p=p, weight=650),
            f'<circle cx="58" cy="13" r="3.5" fill="{p["vermilion"]}"/>',
            text(69, 18, f"{count} 次贡献", 15, "ink", p=p, weight=650, cls="mono"),
        ]
        for idx, color in enumerate(p["levels"]):
            content.append(f'<circle cx="{legend_x + idx * 16}" cy="13" r="4.2" fill="{color}"/>')
        closing = (
            f'<path d="M0 {h - 10} H{w}" stroke="{p["rule"]}" stroke-width="1"/>'
            f'<path d="M720 {h - 16} L1000 {h - 34} V{h} H690 Z" fill="{p["cobalt"]}" opacity="0.85"/>'
            f'<path d="M852 {h - 19} L1000 {h - 29} V{h} H824 Z" fill="{p["vermilion"]}" opacity="0.90"/>'
            f'<path d="M852 {h - 19} L932 {h - 24} V{h} H824 Z" fill="{p["overprint"]}" opacity="0.72"/>'
        )
        footer_y, footer_size = h - 18, 12

    for col, week in enumerate(weeks):
        for day in week["contributionDays"]:
            weekday = (date.fromisoformat(day["date"]).weekday() + 1) % 7
            level = level_keys.index(day["contributionLevel"])
            cx = x0 + col * pitch
            cy = y0 + weekday * row_pitch
            content.append(
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{radius}" fill="{p["levels"][level]}">'
                f'<title>{day["date"]}: {day["contributionCount"]} contributions</title></circle>'
            )

    content.append(text(2, footer_y, data["snapshotDate"], footer_size, "muted", p=p, cls="mono"))
    content.append(closing)
    return wrap_svg(
        w,
        h,
        "Nisconder 的贡献显影",
        f'每六小时自动更新。数据日期 {data["snapshotDate"]}，图中显示 {count} 次贡献。',
        "".join(content),
    )


def main(profile=None, contributions=None, config=None, assets_dir=None):
    data = (
        json.loads((ROOT / "data/contributions.json").read_text(encoding="utf-8-sig"))
        if contributions is None
        else contributions
    )
    profile = (
        json.loads((ROOT / "data/github-profile.json").read_text(encoding="utf-8-sig"))
        if profile is None
        else profile
    )
    target_dir = Path(assets_dir) if assets_dir is not None else ASSETS
    assert sum(d["contributionCount"] for w in data["weeks"] for d in w["contributionDays"]) == data["totalContributions"]
    target_dir.mkdir(parents=True, exist_ok=True)
    login = clean_text(profile.get("user", {}).get("login")) or "nisconder"

    written = set()
    total_written = 0
    for mode, p in PALETTES.items():
        for mobile in (False, True):
            suffix = ("mobile-" if mobile else "") + mode
            svgs = [
                ("emergence", emergence(p, mobile, login=login)),
                ("activity", activity(p, data, mobile)),
            ]
            for stage in ("online", "owned", "contrib", "colophon"):
                svgs.append((f"rule-{stage}", rule_band(p, stage, mobile)))
            for kind in ("tool", "owned", "contrib"):
                svgs.append((f"glyph-{kind}", item_glyph(p, kind, mobile)))
            for name, svg in svgs:
                validate_svg(svg)
                ET.fromstring(svg)
                dest = target_dir / f"{name}-{suffix}.svg"
                dest.write_text(svg, encoding="utf-8", newline="\n")
                written.add(dest.name)
                total_written += 1

    # Prune retired bulky or superseded SVG series so assets stay lean.
    for prefix in ("band-", "online-", "stats-"):
        for stale in target_dir.glob(f"{prefix}*.svg"):
            if stale.name not in written:
                stale.unlink()
    projects_dir = target_dir / "projects"
    if projects_dir.exists():
        for stale in sorted(projects_dir.rglob("*.svg")):
            stale.unlink()
        for directory in sorted((d for d in projects_dir.rglob("*") if d.is_dir()), reverse=True):
            if not any(directory.iterdir()):
                directory.rmdir()
        if not any(projects_dir.iterdir()):
            projects_dir.rmdir()
    print(f"Generated {total_written} compact Emergence masthead, rule, glyph, stats, and activity SVGs.")


if __name__ == "__main__":
    main()
