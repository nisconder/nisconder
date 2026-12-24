"""Draw the profile's signal paths from the public contribution calendar.

The artwork is generated locally with the standard library. No embedded fonts,
external content or per-visitor requests are needed.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from emergence_theme import (
    clean_text, fit_text, load_profile_config, resolve_online_tools,
    text, text_width, validate_svg, wrap_svg,
)
from generate_projects import asset_key, updated_date

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
INKS = {
    "dark": dict(ink="#e8f2fa", dim="#a2b7c8", guide="#273a4c", cold="#899dff",
                 trace="#63e4d1", peak="#ffb575", base="#0d1117"),
    "light": dict(ink="#112944", dim="#475e72", guide="#d9e3eb", cold="#405acc",
                  trace="#007a77", peak="#c25312", base="#ffffff"),
}


def weekly_totals(calendar):
    return [sum(day["contributionCount"] for day in week["contributionDays"])
            for week in calendar["weeks"]]


# Custom lettering on a 30-unit em. The i shares the contact pad of the traces.
LETTERS = {
    "n": (22, "M2 28V8M2 16Q2 8 11 8Q20 8 20 16V28"),
    "i": (6,  "M3 8V28"),
    "s": (21, "M19 10Q17 8 11 8H8Q2 8 2 13Q2 17 8 17.6L13 18.3Q19 19 19 23Q19 28 13 28H9Q4 28 2 26"),
    "c": (21, "M19 11Q17 8 12 8H10Q2 8 2 17V19Q2 28 10 28H12Q17 28 19 25"),
    "o": (23, "M11.5 8Q2 8 2 17V19Q2 28 11.5 28Q21 28 21 19V17Q21 8 11.5 8Z"),
    "d": (23, "M21 0V28M21 17Q21 8 12 8H11Q2 8 2 17V19Q2 28 11 28H12Q21 28 21 19"),
    "e": (22, "M3 18H20V16Q20 8 11 8Q2 8 2 17V19Q2 28 11 28H13Q17 28 19.5 25.5"),
    "r": (16, "M2 28V8M2 17Q2 8 12 8H14"),
}


def wordmark(p, login, x, baseline, width):
    if login != "nisconder":
        return text(x, baseline, fit_text(login, 38, width), 38, p=p, weight=700, cls="mono")
    advance = sum(LETTERS[c][0] + 6 for c in login) - 6
    scale = width / advance
    parts = [f'<g transform="translate({x} {baseline - scale * 28:.2f}) scale({scale:.5f})" '
             f'fill="none" stroke="{p["ink"]}" stroke-width="5.2" stroke-linecap="square">']
    pos = 0
    for c in login:
        size, path = LETTERS[c]
        parts.append(f'<path transform="translate({pos} 0)" d="{path}"/>')
        if c == "i":
            parts.append(f'<circle cx="{pos + 3}" cy="-1" r="3.4" fill="{p["peak"]}" stroke="none"/>')
        pos += size + 6
    return "".join(parts) + "</g>"


def spectrum(p):
    colors = [(0, "guide"), (20, "cold"), (39, "ink"), (55, "trace"),
              (72, "cold"), (88, "trace"), (100, "guide")]
    stops = "".join(f'<stop offset="{t}%" stop-color="{p[key]}"/>' for t, key in colors)
    return ('<defs><linearGradient id="wire" gradientUnits="userSpaceOnUse" '
            f'x1="0" x2="588">{stops}</linearGradient></defs>')


# All strokes share a 100-unit path and reach the contact at 60% of a cycle.
# Hide the overlay in the markup so static renderers keep the original drawing.
SIGNAL_CSS = """
@media (prefers-reduced-motion:no-preference) {
  .signal path, .signal circle {animation:travel 6s linear infinite; animation-delay:var(--phase)}
  .signal circle {animation-name:arrival}
  .recent {--phase:-.6s}
  .peak {--phase:-3.6s}
  .trail {--start:8px; --end:-92px; stroke-dasharray:8 120}
  @keyframes travel {
    0% {stroke-dashoffset:var(--start,0px); opacity:0}
    4% {opacity:1}
    60% {stroke-dashoffset:var(--end,-100px); opacity:1}
    63%,100% {stroke-dashoffset:var(--end,-100px); opacity:0}
  }
  @keyframes arrival {
    0%,59% {r:3px; opacity:0}
    61% {r:4px; opacity:1}
    75%,100% {r:var(--rim); opacity:0}
  }
}
""".strip()


def signal(p, d, end, y, top):
    """A short dash and a round leading contact follow the exact weekly path."""
    role, color = ("peak", p["peak"]) if top else ("recent", p["trace"])
    # Both layouts have room for 580 units before the right edge.
    rim = min(12, 580 - end)
    line = f'<path d="{d}" pathLength="100" opacity="0"'
    return (
        f'<g class="kinetic signal {role}" aria-hidden="true" fill="none" '
        f'stroke="{color}" stroke-linecap="round" stroke-dasharray="0 120">'
        f'{line} class="trail" stroke="{p["base"]}" stroke-width="5.5"/>'
        f'{line} class="trail" stroke-width="3"/>'
        f'{line} stroke-width="8"/>'
        f'{line} stroke="{p["base"]}" stroke-width="3.5"/>'
        f'<circle cx="{end}" cy="{y:.1f}" r="3" style="--rim:{rim}px" stroke-width="1.6" '
        f'stroke-dasharray="none" opacity="0"/></g>'
    )


def harness(p, totals, *, motion=True):
    """One path per calendar week. Brightness and the end pad encode activity."""
    paths = [spectrum(p)]
    highlights = []
    signals = []
    peak = max(totals, default=0)
    # If several weeks tie, animate only the newest peak. Never double a pulse.
    recent = next((i for i in reversed(range(len(totals))) if totals[i]), None)
    peak_week = max((i for i, count in enumerate(totals) if count == peak), default=None)
    for i, count in enumerate(totals):
        t = i / max(1, len(totals) - 1)
        a = t * 2 - 1
        level = math.sqrt(count / max(peak, 1))
        start = 12 + (i * 13 % 7) * 8
        end = 573 - (i * 5 % 8) * 8
        y0 = 144 + 58 * a
        y1 = 78 - 58 * a
        # Reflect the two bends about the crossover. The control handles are
        # collinear at every join, even where the strands change their order.
        x, y = 155 + 31*a, 91 + 28*a
        bend, crest = 216 + 2*a, 44 + 30*a
        dx, dy = 36 - 6*a, 62 - 29*a
        d = (f'M{start} {y0:.1f} H{85+16*a:.1f} '
             f'C{x-21:.1f} {y0:.1f} {x-10:.1f} {y+30:.1f} {x:.1f} {y:.1f} '
             f'S{bend-35:.1f} {crest:.1f} {bend:.1f} {crest:.1f} '
             f'C{bend+41:.1f} {crest:.1f} {295-dx:.1f} {111-dy:.1f} 295 111 '
             f'S{590-bend-41:.1f} {222-crest:.1f} {590-bend:.1f} {222-crest:.1f} '
             f'C{590-bend+35:.1f} {222-crest:.1f} {590-x-10:.1f} {222-y+30:.1f} {590-x:.1f} {222-y:.1f} '
             f'S{590-x+21:.1f} {y1:.1f} {505-16*a:.1f} {y1:.1f} H{end}')
        top = count > 0 and count == peak
        color = p["peak"] if top else 'url(#wire)'
        weight = 1.55 if top else 0.89 + level * 0.47
        alpha = 1 if top else 0.53 + level * 0.46
        layer = highlights if top else paths
        layer.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{weight:.2f}" opacity="{alpha:.2f}"/>')
        if count:
            pad = p["peak"] if top else p["trace"]
            layer.append(f'<circle cx="{end}" cy="{y1:.1f}" r="{1+level*1.45:.2f}" fill="{pad}"/>')
            if motion and i in (recent, peak_week):
                signals.append(signal(p, d, end, y1, top))
    return "\n".join(paths + highlights + signals)


def tagline(profile, config):
    bio = clean_text(profile["user"].get("bio"))
    return (bio if config.get("useGithubBio") and bio else "") or clean_text(config.get("tagline"))


def banner(p, profile, calendar, config, mobile=False, *, motion=True):
    login = clean_text(profile["user"]["login"])
    line = tagline(profile, config)
    totals = weekly_totals(calendar)
    if mobile:
        width, height, margin = 440, 135, 3
        word_w, baseline, size, line_y = 188, 61, 16, 96
        origin, scale_x, scale_y = 205, 0.405, 0.59
    else:
        width, height, margin = 1000, 222, 3
        word_w, baseline, size, line_y = 310, 111, 20, 162
        origin, scale_x, scale_y = 372, 1.08, 1
    graphic = (f'<g transform="translate({origin} 0) scale({scale_x} {scale_y})">'
               + harness(p, totals, motion=motion) + '</g>')
    label = wordmark(p, login, margin, baseline, word_w)
    label += text(margin, line_y, fit_text(line, size, origin-margin-2), size, "dim", p=p)
    alt = f'{line} {len(totals)} 周贡献记录，每周一条线，峰值为 {max(totals, default=0)} 次。'
    css = SIGNAL_CSS if motion and any(totals) else ""
    return wrap_svg(width, height, login, alt, graphic + label, css=css)


def history(p, calendar, mobile=False):
    """Give the decorative bundle a quantitative, chronological key."""
    totals = weekly_totals(calendar)
    width, height = (440, 85) if mobile else (1000, 93)
    peak = max(totals, default=0)
    step = (width - 10) / max(len(totals), 1)
    label = f'近一年 {sum(totals):,} 次贡献'
    detail = f'单周最高 {peak:,} 次' if peak else '每周贡献'
    size = 15 if mobile else 17
    body = [text(1, 19, label, size, "ink", p=p, weight=600),
            text(width-2, 19, detail, size-1, "peak", p=p, anchor="end")]
    for i, count in enumerate(totals):
        x = 5 + (i + 0.5) * step
        y = height - 6 - count / max(1, peak) * (height - 38)
        color = p["peak"] if peak and count == peak else p["trace"] if count else p["guide"]
        body.append(f'<path d="M{x:.2f} {height-6}V{y:.2f}" stroke="{color}" stroke-width="1.5"/>'
                    f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2.3" fill="{color}"/>')
    start, end = calendar.get("periodStart"), calendar.get("periodEnd")
    if start and end:
        height += 21
        body += [text(1, height-5, start, 13, "dim", p=p, cls="mono"),
                 text(width-1, height-5, end, 13, "dim", p=p, cls="mono", anchor="end")]
    return wrap_svg(width, height, "每周贡献", f'{calendar["snapshotDate"]} · {label}', "".join(body))


# Each miniature diagram has the same two terminals. Geometry represents the
# operation (step, reveal a gap, compare, gate, cross, fan out, choose, merge).
SYMBOLS = {
    "step": ("M2 12H15V8H27V4H40V12H54", "M15 14H40"),
    "gap": ("M2 9H20M36 9H54M28 3V15", "M22 5H19V13H22M34 5H37V13H34"),
    "diff": ("M2 9H12L18 3H38L44 9H54", "M12 9L18 15H38L44 9M25 9H31"),
    "gate": ("M2 9H17M17 3V15H30L36 9L30 3H17M36 9H54", "M22 9L25 12L31 6"),
    "bridge": ("M2 9H10C20 9 19 15 28 15S36 9 46 9H54", "M2 9H10C20 9 19 3 28 3S36 9 46 9H54M15 9H41"),
    "port": ("M2 9H54", "M12 9L18 3H42M12 9L18 15H42M36 6V12"),
    "branch": ("M2 9H13L19 3H34L40 9H54", "M13 9L19 15H29M29 12V17"),
    "merge": ("M2 9H54", "M10 3H25L31 9M10 15H25L31 9"),
    "bus": ("M2 9H54", "M12 4H44M12 14H44"),
}


def project_pin(project):
    # asset_key validates both parts. A GitHub owner cannot contain a dot.
    key = asset_key(project)
    if project.get("relationship") == "contributor":
        _, owner, name = key.split("/")
        return "up-" + owner + "." + name
    return "repo-" + project["name"]


def event_date(project):
    if project.get("relationship") == "contributor":
        dates = [pr.get("mergedAt") for pr in project["contribution"]["pullRequests"]]
        project = {"pushedAt": max(filter(None, dates), default=None)}
    return updated_date(project).removeprefix("更新 ")


def symbol(p, key, project, mobile):
    primary, secondary = SYMBOLS[key]
    size = 23 if mobile else 78
    height = 21
    y = 12 if key == "step" else 9
    body = (f'<g transform="translate({1 if mobile else 55} {4 if mobile else 2}) scale({(size-2)/56:.3f} {0.74 if mobile else 1})">'
            f'<g fill="none" stroke-width="{2 if mobile else 1.4}" stroke-linejoin="round">'
            f'<path stroke="{p["cold"]}" d="{secondary}"/>'
            f'<path stroke="{p["trace"]}" d="{primary}"/></g>'
            f'<circle cx="2" cy="{y}" r="1.8" fill="{p["cold"]}"/>'
            f'<circle cx="54" cy="{y}" r="2" fill="{p["peak"]}"/></g>')
    label = ""
    width = size
    if not mobile:
        width = 386
        lang = clean_text(project.get("language")) or "—"
        stamp = event_date(project)
        label = f"{lang} · {stamp}"
        leads = (f'<path d="M2 5H26L32 {y+2}H58M10 17H26L32 {y+2}'
                 f'M128 {y+2}H154L160 5H180M154 {y+2}L160 17H172" '
                 f'fill="none" stroke="{p["guide"]}" stroke-width="1.2"/>')
        body = leads + body
        body += text(203, 15, fit_text(lang, 13, 94), 13, "dim", p=p, cls="mono")
        body += text(width-1, 15, stamp, 13, "dim", p=p, cls="mono", anchor="end")
    return wrap_svg(width, height, label or key, "", body)


def resolve_sections(config, profile):
    projects = profile.get("projects", [])
    latest = max((event_date(item) for item in projects
                  if item.get("relationship") != "contributor" and item.get("pushedAt")), default="—")
    merged = sum(item["contribution"]["mergedPullRequests"] for item in projects
                 if item.get("relationship") == "contributor")
    defaults = {"online": "在线工具", "owned": "开发工具", "contrib": "上游贡献", "more": "更多"}
    sections = {}
    for key, title in defaults.items():
        info = config.get("sections", {}).get(key, {})
        detail = clean_text(info.get("subtitle")).replace("{date}", latest).replace("{merged}", str(merged))
        sections[key] = {"title": clean_text(info.get("title")) or title, "subtitle": detail}
    return sections


def section(p, info, mobile):
    width, height = (440, 36) if mobile else (1000, 40)
    size = 18 if mobile else 20
    secondary = 14 if mobile else 16
    heading = fit_text(info["title"], size, width * 0.4)
    detail = fit_text(info["subtitle"], secondary, width * 0.4)
    start = int(text_width(heading, size)) + 20
    end = width - int(text_width(detail, secondary)) - 20
    mid = height // 2
    line = (f'<path d="M{start} {mid}H{end}" stroke="{p["guide"]}" stroke-width="1.3"/>'
            f'<circle cx="{start}" cy="{mid}" r="2.5" fill="{p["trace"]}"/>'
            f'<circle cx="{end}" cy="{mid}" r="2.5" fill="{p["guide"]}"/>')
    return wrap_svg(width, height, heading, detail,
                    text(0, mid+7, heading, size, "ink", p=p, weight=650)
                    + line + text(width-1, mid+6, detail, secondary, "dim", anchor="end", p=p))


def item_pins(profile, config):
    repos = {r["name"].casefold(): r for r in profile.get("repositories", [])}
    for tool in resolve_online_tools(config, profile):
        repo = repos.get((tool["repo"] or "").casefold(), {})
        yield "web-" + tool["id"], config.get("symbols", {}).get(tool["repo"], "bus"), repo
    for item in profile.get("projects", []):
        key = "merge" if item.get("relationship") == "contributor" else config.get("symbols", {}).get(item["name"], "bus")
        yield project_pin(item), key, item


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

    written = set()
    total_written = 0
    pins = {name: (key, repo) for name, key, repo in item_pins(profile, config)}
    sections = resolve_sections(config, profile)
    for mode, p in INKS.items():
        for mobile in (False, True):
            suffix = ("mobile-" if mobile else "") + mode
            svgs = [
                ("traces", banner(p, profile, data, config, mobile)),
                ("traces-still", banner(p, profile, data, config, mobile, motion=False)),
                ("activity", history(p, data, mobile)),
            ]
            svgs.extend((f"section-{key}", section(p, sections[key], mobile))
                        for key in ("online", "owned", "contrib"))
            svgs.extend((f"pin-{name}", symbol(p, key, repo, mobile))
                        for name, (key, repo) in pins.items())
            for name, svg in svgs:
                validate_svg(svg)
                dest = target_dir / f"{name}-{suffix}.svg"
                dest.write_text(svg, encoding="utf-8", newline="\n")
                written.add(dest.name)
                total_written += 1

    # Prune retired SVG series from earlier layouts.
    for prefix in ("emergence-", "section-", "pin-", "band-", "online-", "stats-", "rule-", "glyph-"):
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
    print(f"Generated {total_written} profile SVGs.")


if __name__ == "__main__":
    main()
