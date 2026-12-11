"""Quiet archival 'Emergence' (显影) masthead and matching contribution matrix SVGs.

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
    reg_mark,
    text,
    validate_svg,
    wrap_svg,
)

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"


def _latent_grain(w, h, p, cols, rows, split_x):
    """Understated stippled exposure gradient resolving toward the right darkroom plate."""
    dots = []
    dx = split_x / cols
    dy = h / rows
    for ix in range(cols):
        progress = (ix + 0.5) / cols
        if progress < 0.14:
            continue
        for iy in range(rows):
            if (ix + iy) % 2 == 1 and progress < 0.55:
                continue
            x = (ix + 0.5) * dx
            y = (iy + 0.5) * dy
            r = 0.75 + 1.15 * (progress ** 1.4)
            use_cobalt = progress > 0.62 and (ix * 3 + iy) % 5 == 0
            color = p["cobalt_hi"] if use_cobalt else p["grain"]
            opacity = 0.18 + 0.42 * progress
            dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{color}" opacity="{opacity:.2f}"/>')
    return "".join(dots)


def emergence(p, mobile=False, login="nisconder"):
    """Serene darkroom contact-sheet plate on the theme of Emergence (显影)."""
    safe_login = clean_text(login) or "nisconder"
    escaped_login = esc(safe_login)
    if mobile:
        w, h = 440, 126
        font_sz = min(30, max(20, round(30 * 9 / max(9, len(safe_login)))))
        plate = f"M264 0 H{w} V{h} H242 Z"
        strata = "".join(
            f'<path d="M254 {18 + i * 18} H{w - 18}" stroke="#ebe7df" stroke-width="0.9" opacity="0.14"/>'
            for i in range(6)
        )
        content = f'''<defs>
<clipPath id="frame"><rect width="{w}" height="{h}" rx="10"/></clipPath>
<clipPath id="plate-clip"><path d="{plate}"/></clipPath>
</defs>
<g clip-path="url(#frame)">
<rect width="{w}" height="{h}" fill="{p['ground']}"/>
{_latent_grain(w, h, p, cols=16, rows=7, split_x=252)}
<path d="{plate}" fill="{p['monolith']}"/>
<g clip-path="url(#plate-clip)">
  <circle cx="352" cy="56" r="76" fill="{p['cobalt']}" opacity="0.22"/>
  {strata}
</g>
<path d="M24 88 H{w - 24}" stroke="{p['vermilion']}" stroke-width="1.2" opacity="0.72"/>
<circle cx="249" cy="88" r="2.8" fill="{p['vermilion']}"/>
<text x="24" y="72" font-size="{font_sz}" font-weight="700" letter-spacing="-1.1" fill="{p['ink']}">{escaped_login}</text>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="none" stroke="{p['rule']}" stroke-width="1"/>
{reg_mark(16, 16, p['muted'])}{reg_mark(w - 16, h - 16, p['muted'])}
</g>'''
        return wrap_svg(w, h, f"{safe_login} — 显影", "由潜影渐进显影为实像的平版印样题图。", content)

    w, h = 1000, 146
    font_sz = min(44, max(28, round(44 * 9 / max(9, len(safe_login)))))
    plate = f"M612 0 H{w} V{h} H568 Z"
    strata = "".join(
        f'<path d="M582 {16 + i * 19} H{w - 28}" stroke="#ebe7df" stroke-width="0.95" opacity="0.14"/>'
        for i in range(7)
    )
    content = f'''<defs>
<clipPath id="frame"><rect width="{w}" height="{h}" rx="10"/></clipPath>
<clipPath id="plate-clip"><path d="{plate}"/></clipPath>
</defs>
<g clip-path="url(#frame)">
<rect width="{w}" height="{h}" fill="{p['ground']}"/>
{_latent_grain(w, h, p, cols=30, rows=8, split_x=580)}
<path d="{plate}" fill="{p['monolith']}"/>
<g clip-path="url(#plate-clip)">
  <circle cx="808" cy="64" r="98" fill="{p['cobalt']}" opacity="0.22"/>
  <path d="M708 0 H836 L792 {h} H664 Z" fill="{p['cobalt_hi']}" opacity="0.08"/>
  {strata}
</g>
<path d="M44 102 H{w - 44}" stroke="{p['vermilion']}" stroke-width="1.3" opacity="0.72"/>
<circle cx="581" cy="102" r="3.2" fill="{p['vermilion']}"/>
<text x="44" y="84" font-size="{font_sz}" font-weight="700" letter-spacing="-1.6" fill="{p['ink']}">{escaped_login}</text>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="none" stroke="{p['rule']}" stroke-width="1"/>
{reg_mark(20, 20, p['muted'])}{reg_mark(w - 20, h - 20, p['muted'])}
</g>'''
    return wrap_svg(w, h, f"{safe_login} — 显影", "由潜影渐进显影为实像的平版印样题图。", content)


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
        w, h = 440, 146
        pitch, radius, row_pitch = 15.6, 4.1, 12.0
        x0 = (w - (len(weeks) - 1) * pitch) / 2
        y0 = 36
        legend_x = w - 82
        content = [
            f'<rect width="{w}" height="{h}" rx="10" fill="{p["ground"]}"/>',
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="none" stroke="{p["rule"]}" stroke-width="1"/>',
            text(16, 20, "近半年", 12.5, "muted", p=p),
            text(60, 20, f"{count} 次", 12.5, "ink", p=p, weight=600, cls="mono"),
        ]
        for idx, color in enumerate(p["levels"]):
            content.append(f'<circle cx="{legend_x + idx * 14}" cy="16" r="3.4" fill="{color}"/>')
        closing = (
            f'<path d="M16 {h - 18} H{w - 16}" stroke="{p["rule"]}" stroke-width="1"/>'
            f'<path d="M{w - 78} {h - 18} H{w - 16}" stroke="{p["vermilion"]}" stroke-width="1.2" opacity="0.72"/>'
        )
        footer_y, footer_x, footer_size = h - 7, w - 16, 10.5
    else:
        w, h = 1000, 160
        pitch, radius, row_pitch = 18.0, 4.4, 13.0
        x0 = (w - (len(weeks) - 1) * pitch) / 2
        y0 = 40
        legend_x = w - 100
        content = [
            f'<rect width="{w}" height="{h}" rx="10" fill="{p["ground"]}"/>',
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="none" stroke="{p["rule"]}" stroke-width="1"/>',
            text(24, 23, "近一年", 13.5, "muted", p=p),
            text(72, 23, f"{count} 次贡献", 13.5, "ink", p=p, weight=600, cls="mono"),
        ]
        for idx, color in enumerate(p["levels"]):
            content.append(f'<circle cx="{legend_x + idx * 15}" cy="19" r="3.8" fill="{color}"/>')
        closing = (
            f'<path d="M24 {h - 20} H{w - 24}" stroke="{p["rule"]}" stroke-width="1"/>'
            f'<path d="M{w - 140} {h - 20} H{w - 24}" stroke="{p["vermilion"]}" stroke-width="1.3" opacity="0.72"/>'
            f'<circle cx="{w - 140}" cy="{h - 20}" r="2.2" fill="{p["cobalt"]}"/>'
        )
        footer_y, footer_x, footer_size = h - 7, w - 24, 11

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

    content.append(closing)
    content.append(text(footer_x, footer_y, data["snapshotDate"], footer_size, "muted", p=p, anchor="end", cls="mono"))
    return wrap_svg(
        w,
        h,
        "年度贡献记录",
        f'数据日期 {data["snapshotDate"]}，图中显示 {count} 次贡献。',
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
            for name, svg in svgs:
                validate_svg(svg)
                ET.fromstring(svg)
                dest = target_dir / f"{name}-{suffix}.svg"
                dest.write_text(svg, encoding="utf-8", newline="\n")
                written.add(dest.name)
                total_written += 1

    # Prune retired SVG series from earlier layouts so assets stay quiet and lean.
    for prefix in ("band-", "online-", "stats-", "rule-", "glyph-"):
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
    print(f"Generated {total_written} archival Emergence masthead and activity SVGs.")


if __name__ == "__main__":
    main()
