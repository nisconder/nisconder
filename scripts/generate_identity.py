"""Minimal, borderless identity, statistics, and dot-matrix contribution SVGs.

Standard library only. Reads normalized GitHub snapshot JSON without network calls.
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
        ink="#e6edf3",
        muted="#8b949e",
        rule="#30363d",
        accent="#f06a56",
        levels=["#21262d", "#4b2421", "#7e3730", "#b84b3e", "#f06a56"],
    ),
    "light": dict(
        ink="#1f2328",
        muted="#656d76",
        rule="#d0d7de",
        accent="#cf4a38",
        levels=["#ebedf0", "#f6d2cc", "#ee9e92", "#df6553", "#cf4a38"],
    ),
}


def esc(value):
    return html.escape(str(value), quote=True)


def text(x, y, value, size=16, fill="ink", *, p, anchor=None, weight=None, spacing=None, cls=""):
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


def wrap(width, height, name, description, content):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">\n'
        f'<title id="title">{esc(name)}</title><desc id="desc">{esc(description)}</desc>\n'
        f'<style>\n'
        f"text{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans CJK SC','Microsoft YaHei',sans-serif}}\n"
        f".mono{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}\n"
        f'</style>{content}</svg>'
    )


def masthead(p, mobile=False):
    if mobile:
        w, h = 420, 106
        content = (
            f'<rect x="1" y="14" width="32" height="32" rx="6" fill="none" stroke="{p["ink"]}" stroke-width="1.8"/>'
            f'<path d="M10 38V22l14 16V22" fill="none" stroke="{p["ink"]}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<rect x="25" y="17" width="4.5" height="4.5" rx="1" fill="{p["accent"]}"/>'
            + text(44, 41, "nisconder", 32, p=p, weight=700, spacing=-1)
            + text(2, 72, "local-first tools · systems notes", 14, "muted", p=p, cls="mono")
            + f'<path d="M0 96h{w}" stroke="{p["rule"]}" stroke-width="1"/>'
            + f'<path d="M0 96h34" stroke="{p["accent"]}" stroke-width="2.5"/>'
        )
    else:
        w, h = 960, 106
        content = (
            f'<rect x="2" y="22" width="42" height="42" rx="7" fill="none" stroke="{p["ink"]}" stroke-width="1.8"/>'
            f'<path d="M14 53V33l18 20V33" fill="none" stroke="{p["ink"]}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<rect x="34" y="26" width="5.5" height="5.5" rx="1" fill="{p["accent"]}"/>'
            + text(58, 57, "nisconder", 44, p=p, weight=700, spacing=-1.4)
            + text(w, 53, "local-first tools · systems notes", 14, "muted", p=p, anchor="end", cls="mono")
            + f'<path d="M0 94h{w}" stroke="{p["rule"]}" stroke-width="1"/>'
            + f'<path d="M0 94h44" stroke="{p["accent"]}" stroke-width="2.5"/>'
        )
    return wrap(
        w,
        h,
        "nisconder",
        "nisconder：本地优先开发工具与计算机系统实验。",
        content,
    )


def statistics(p, data, mobile=False):
    values = [
        (data["stats"]["publicRepositories"], "公开仓库"),
        (data["stats"]["originalStars"], "自有 Stars"),
        (data["stats"]["originalForks"], "自有 Forks"),
        (data["user"]["followers"], "关注者"),
    ]
    if mobile:
        w, h = 420, 128
        content = [
            f'<path d="M0 53h{w}" stroke="{p["rule"]}" stroke-width="1"/>',
            f'<path d="M198 6v38M198 60v36" stroke="{p["rule"]}" stroke-width="1"/>',
        ]
        for index, (value, label) in enumerate(values):
            x = 2 if index % 2 == 0 else 218
            y = 24 if index < 2 else 78
            content.append(text(x, y, f"{value:,}", 22, p=p, weight=650, cls="mono"))
            content.append(text(x, y + 19, label, 13, "muted", p=p))
        content.append(
            text(2, 113, f'非 Fork 自有统计 · 更新 {data["snapshotDate"]}', 12, "muted", p=p, cls="mono")
        )
        return wrap(
            w,
            h,
            "GitHub 公开数据",
            f'公开仓库 {values[0][0]}，自有非 Fork Stars {values[1][0]}、Forks {values[2][0]}，关注者 {values[3][0]}。更新 {data["snapshotDate"]}。',
            "".join(content),
        )

    w, h = 960, 84
    content = []
    for index, (value, label) in enumerate(values):
        x = index * 176
        if index > 0:
            content.append(f'<path d="M{x - 24} 12v42" stroke="{p["rule"]}" stroke-width="1"/>')
        content.append(text(x, 34, f"{value:,}", 26, p=p, weight=650, cls="mono"))
        content.append(text(x, 56, label, 14, "muted", p=p))
    content.append(text(w, 33, "非 Fork 自有仓库统计", 13, "muted", p=p, anchor="end"))
    content.append(text(w, 55, f'更新 {data["snapshotDate"]}', 13, "muted", p=p, anchor="end", cls="mono"))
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
        w, h = 420, 154
        pitch, radius, row_pitch = 15.6, 4.4, 14
        x0 = (w - (len(weeks) - 1) * pitch) / 2
        y0 = 42
        legend_x = w - 78
        content = [
            text(2, 18, "近半年贡献", 15, p=p, weight=600),
            f'<circle cx="88" cy="13" r="3" fill="{p["accent"]}"/>',
            text(97, 18, f"{count} 次", 15, "accent", p=p, weight=600, cls="mono"),
            text(legend_x - 8, 17, "少", 12, "muted", p=p, anchor="end"),
        ]
        for idx, color in enumerate(p["levels"]):
            content.append(f'<circle cx="{legend_x + idx * 12}" cy="13" r="3.6" fill="{color}"/>')
        content.append(text(legend_x + 4 * 12 + 8, 17, "多", 12, "muted", p=p))
        footer_size = 12
    else:
        w, h = 960, 164
        pitch, radius, row_pitch = 17.8, 4.7, 15
        x0 = (w - (len(weeks) - 1) * pitch) / 2
        y0 = 45
        legend_x = w - 78
        content = [
            text(2, 20, "近一年贡献", 15, p=p, weight=600),
            f'<circle cx="90" cy="15" r="3.2" fill="{p["accent"]}"/>',
            text(100, 20, f"{count} 次", 15, "accent", p=p, weight=600, cls="mono"),
            text(legend_x - 10, 19, "少", 13, "muted", p=p, anchor="end"),
        ]
        for idx, color in enumerate(p["levels"]):
            content.append(f'<circle cx="{legend_x + idx * 14}" cy="15" r="4" fill="{color}"/>')
        content.append(text(legend_x + 4 * 14 + 10, 19, "多", 13, "muted", p=p))
        footer_size = 13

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

    content.append(text(2, h - 5, f'自动更新 · {data["snapshotDate"]}', footer_size, "muted", p=p, cls="mono"))
    return wrap(
        w,
        h,
        "Nisconder 的贡献点阵",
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
                ("masthead", masthead(p, mobile)),
                ("stats", statistics(p, profile, mobile)),
                ("activity", activity(p, data, mobile)),
            ):
                ET.fromstring(svg)
                (ASSETS / f"{name}-{suffix}.svg").write_text(svg, encoding="utf-8", newline="\n")
    print("Generated 12 borderless SVGs (masthead, stats, activity); contribution counts reconcile.")


if __name__ == "__main__":
    main()
