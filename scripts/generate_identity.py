"""Quiet engineering Inspector Workspace SVGs (header buffer + activity log).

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
    fit_text,
    load_profile_config,
    resolve_online_tools,
    text,
    validate_svg,
    wrap_svg,
)

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"


def _latent_grain(x0, y0, w, h, p, cols, rows, split_x):
    """Quiet stippled exposure field resolving toward the dark inspector threshold."""
    dots = []
    dx = split_x / cols
    dy = h / rows
    for ix in range(cols):
        progress = (ix + 0.5) / cols
        if progress < 0.16:
            continue
        for iy in range(rows):
            if (ix + iy) % 2 == 1 and progress < 0.58:
                continue
            x = x0 + (ix + 0.5) * dx
            y = y0 + (iy + 0.5) * dy
            r = 0.75 + 1.05 * (progress ** 1.35)
            use_cobalt = progress > 0.62 and (ix * 3 + iy) % 5 == 0
            color = p["cobalt"] if use_cobalt else p["grain"]
            opacity = 0.18 + 0.42 * progress
            dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{color}" opacity="{opacity:.2f}"/>')
    return "".join(dots)


def _compute_inspector_rows(profile, contributions, config):
    online_count = len(resolve_online_tools(config, profile))
    owned_active = [
        r for r in (profile or {}).get("repositories", [])
        if not r.get("isFork") and not r.get("isArchived") and not r.get("isProfile")
    ]
    contributed = [
        r for r in (profile or {}).get("contributedRepositories", [])
        if not r.get("isArchived") and r.get("contribution", {}).get("mergedPullRequests", 0) >= 1
    ]
    merged_prs = sum(r.get("contribution", {}).get("mergedPullRequests", 0) for r in contributed)
    stats = (profile or {}).get("stats", {})
    orig_stars = stats.get("originalStars", 0)
    pub_repos = stats.get("publicRepositories", len(owned_active))
    followers = (profile or {}).get("user", {}).get("followers", 0)
    total_contrib = (contributions or {}).get("totalContributions", 0)

    lang_counts = {}
    for repo in owned_active:
        lang = clean_text(repo.get("language"))
        if lang:
            lang_counts[lang] = lang_counts.get(lang, 0) + 1
    top_langs = " · ".join(sorted(lang_counts, key=lambda k: (-lang_counts[k], k.casefold()))[:4]) or "—"

    return [
        ("browser", f"{online_count} local web labs"),
        ("owned", f"{len(owned_active)} own repos / {pub_repos} public · {orig_stars}★"),
        ("upstream", f"{len(contributed)} repos · {merged_prs} merged PRs"),
        ("stack", top_langs),
        ("activity", f"{total_contrib} / 365d · {followers} followers"),
    ]


def emergence(p, mobile=False, login="nisconder", profile=None, contributions=None, config=None):
    """Restrained split-pane Inspector header blending Emergence grain with real telemetry."""
    safe_login = clean_text(login) or "nisconder"
    escaped_login = esc(safe_login)
    snap = clean_text((profile or {}).get("snapshotDate")) or "live"
    rows = _compute_inspector_rows(profile, contributions, config or {})

    if mobile:
        w, h = 440, 206
        font_sz = min(28, max(20, round(28 * 9 / max(9, len(safe_login)))))
        bar_h, split_y = 30, 112
        plate = f"M264 {bar_h} H{w} V{split_y} H242 Z"
        strata = "".join(
            f'<path d="M254 {44 + i * 16} H{w - 14}" stroke="#e6edf3" stroke-width="0.85" opacity="0.14"/>'
            for i in range(4)
        )
        kv = []
        mobile_rows = [rows[0], rows[1], rows[2], rows[4]]
        for idx, (key, val) in enumerate(mobile_rows):
            y = 132 + idx * 19
            kv.append(text(16, y, key, 11.5, "cobalt", p=p, cls="mono"))
            kv.append(text(92, y, fit_text(val, 11.5, 330), 11.5, "ink", p=p, cls="mono"))
        content = f'''<defs>
<clipPath id="frame"><rect width="{w}" height="{h}" rx="8"/></clipPath>
<clipPath id="plate-clip"><path d="{plate}"/></clipPath>
</defs>
<g clip-path="url(#frame)">
<rect width="{w}" height="{h}" fill="{p['ground']}"/>
<rect width="{w}" height="{bar_h}" fill="{p['panel']}"/>
<path d="M0 {bar_h} H{w} M0 {split_y} H{w}" stroke="{p['rule']}" stroke-width="1"/>
{text(14, 20, f"{safe_login} / inspector", 11.5, "muted", p=p, cls="mono")}
{text(w - 14, 20, snap, 11, "muted", p=p, anchor="end", cls="mono")}
{_latent_grain(0, bar_h, w, split_y - bar_h, p, cols=16, rows=5, split_x=252)}
<path d="{plate}" fill="{p['monolith']}"/>
<g clip-path="url(#plate-clip)">
  <circle cx="352" cy="70" r="56" fill="{p['cobalt']}" opacity="0.18"/>
  {strata}
</g>
<path d="M16 92 H{w - 16}" stroke="{p['vermilion']}" stroke-width="1.1" opacity="0.72"/>
<circle cx="249" cy="92" r="2.6" fill="{p['vermilion']}"/>
<text x="16" y="78" font-size="{font_sz}" font-weight="700" letter-spacing="-1.0" fill="{p['ink']}">{escaped_login}</text>
{"".join(kv)}
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="8" fill="none" stroke="{p['rule']}" stroke-width="1"/>
</g>'''
        return wrap_svg(w, h, f"{safe_login} — inspector", "系统检视面板与潜影曝光图。", content)

    w, h = 1000, 212
    font_sz = min(38, max(24, round(38 * 9 / max(9, len(safe_login)))))
    bar_h, col_x = 34, 466
    plate = f"M264 {bar_h} H{col_x} V{h} H234 Z"
    strata = "".join(
        f'<path d="M248 {52 + i * 24} H{col_x - 18}" stroke="#e6edf3" stroke-width="0.9" opacity="0.14"/>'
        for i in range(7)
    )
    gutter = "".join(
        text(16, 62 + i * 32, f"{i * 2:02d}", 10, "muted", p=p, cls="mono")
        for i in range(5)
    )
    kv = []
    for idx, (key, val) in enumerate(rows):
        y = 70 + idx * 26
        kv.append(text(col_x + 28, y, key, 12.5, "cobalt", p=p, cls="mono"))
        kv.append(text(col_x + 114, y, fit_text(val, 12.5, 396), 12.5, "ink", p=p, cls="mono"))
    swatches = "".join(
        f'<rect x="{col_x + 28 + i * 18}" y="190" width="14" height="4" rx="1" fill="{c}"/>'
        for i, c in enumerate(p["levels"])
    )
    content = f'''<defs>
<clipPath id="frame"><rect width="{w}" height="{h}" rx="8"/></clipPath>
<clipPath id="plate-clip"><path d="{plate}"/></clipPath>
</defs>
<g clip-path="url(#frame)">
<rect width="{w}" height="{h}" fill="{p['ground']}"/>
<rect width="{w}" height="{bar_h}" fill="{p['panel']}"/>
<path d="M0 {bar_h} H{w} M{col_x} {bar_h} V{h}" stroke="{p['rule']}" stroke-width="1"/>
{text(18, 22, f"{safe_login} / inspector", 12, "muted", p=p, cls="mono")}
{text(w - 18, 22, f"local-first · {snap}", 11.5, "muted", p=p, anchor="end", cls="mono")}
<g opacity="0.45">{gutter}</g>
{_latent_grain(38, bar_h, col_x - 38, h - bar_h, p, cols=16, rows=7, split_x=214)}
<path d="{plate}" fill="{p['monolith']}"/>
<g clip-path="url(#plate-clip)">
  <circle cx="366" cy="120" r="82" fill="{p['cobalt']}" opacity="0.18"/>
  {strata}
</g>
<path d="M44 152 H{col_x - 18}" stroke="{p['vermilion']}" stroke-width="1.2" opacity="0.72"/>
<circle cx="247" cy="152" r="3" fill="{p['vermilion']}"/>
<text x="44" y="132" font-size="{font_sz}" font-weight="700" letter-spacing="-1.4" fill="{p['ink']}">{escaped_login}</text>
{"".join(kv)}
{swatches}
{text(w - 22, 194, "expose hidden state", 11, "muted", p=p, anchor="end", cls="mono")}
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="8" fill="none" stroke="{p['rule']}" stroke-width="1"/>
</g>'''
    return wrap_svg(w, h, f"{safe_login} — inspector", "系统检视面板与潜影曝光图。", content)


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
        w, h = 440, 154
        bar_h = 28
        pitch, radius, row_pitch = 15.6, 4.0, 12.0
        x0 = (w - (len(weeks) - 1) * pitch) / 2
        y0 = 46
        legend_x = w - 78
        content = [
            f'<rect width="{w}" height="{h}" rx="8" fill="{p["ground"]}"/>',
            f'<rect width="{w}" height="{bar_h}" fill="{p["panel"]}"/>',
            f'<path d="M0 {bar_h} H{w}" stroke="{p["rule"]}" stroke-width="1"/>',
            text(14, 19, f"activity.log · 26w · {count} 次", 11.5, "muted", p=p, cls="mono"),
        ]
        for idx, color in enumerate(p["levels"]):
            content.append(f'<circle cx="{legend_x + idx * 14}" cy="14" r="3.4" fill="{color}"/>')
        closing = (
            f'<path d="M14 {h - 14} H{w - 14}" stroke="{p["rule"]}" stroke-width="1"/>'
            f'<path d="M{w - 72} {h - 14} H{w - 14}" stroke="{p["vermilion"]}" stroke-width="1.2" opacity="0.72"/>'
        )
        footer_y, footer_x, footer_size = h - 4, w - 14, 10
    else:
        w, h = 1000, 168
        bar_h = 30
        pitch, radius, row_pitch = 18.0, 4.3, 13.0
        x0 = (w - (len(weeks) - 1) * pitch) / 2
        y0 = 50
        legend_x = w - 96
        content = [
            f'<rect width="{w}" height="{h}" rx="8" fill="{p["ground"]}"/>',
            f'<rect width="{w}" height="{bar_h}" fill="{p["panel"]}"/>',
            f'<path d="M0 {bar_h} H{w}" stroke="{p["rule"]}" stroke-width="1"/>',
            text(18, 20, f"activity.log · 52w · {count} 次贡献", 12, "muted", p=p, cls="mono"),
        ]
        for idx, color in enumerate(p["levels"]):
            content.append(f'<circle cx="{legend_x + idx * 15}" cy="15" r="3.6" fill="{color}"/>')
        closing = (
            f'<path d="M18 {h - 16} H{w - 18}" stroke="{p["rule"]}" stroke-width="1"/>'
            f'<path d="M{w - 132} {h - 16} H{w - 18}" stroke="{p["vermilion"]}" stroke-width="1.2" opacity="0.72"/>'
            f'<circle cx="{w - 132}" cy="{h - 16}" r="2.2" fill="{p["cobalt"]}"/>'
        )
        footer_y, footer_x, footer_size = h - 5, w - 18, 10.5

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
    content.append(f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="8" fill="none" stroke="{p["rule"]}" stroke-width="1"/>')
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
    config = load_profile_config() if config is None else config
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
                ("emergence", emergence(p, mobile, login=login, profile=profile, contributions=data, config=config)),
                ("activity", activity(p, data, mobile)),
            ]
            for name, svg in svgs:
                validate_svg(svg)
                ET.fromstring(svg)
                dest = target_dir / f"{name}-{suffix}.svg"
                dest.write_text(svg, encoding="utf-8", newline="\n")
                written.add(dest.name)
                total_written += 1

    # Prune retired SVG series from earlier layouts.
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
    print(f"Generated {total_written} inspector Emergence SVGs.")


if __name__ == "__main__":
    main()
