"""Render borderless progressive Emergence strips for owned and upstream projects.

Reads normalized snapshot JSON only; no network calls.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re

from emergence_theme import (
    PALETTES,
    clean_text,
    esc,
    fit_text,
    halftone_field,
    text,
    text_width,
    validate_svg,
    wrap_svg,
    wrap_text,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "projects"
PROJECT_DISPLAY = json.loads((ROOT / "data/project-display.json").read_text(encoding="utf-8"))


def asset_key(project):
    name = project["name"]
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", name) or name in (".", ".."):
        raise ValueError("A project asset requires a valid GitHub repository name")
    if project.get("relationship") == "contributor":
        owner, separator, repo_name = project.get("fullName", "").partition("/")
        if not separator or repo_name != name or not re.fullmatch(r"[A-Za-z0-9-]+", owner):
            raise ValueError("Contributed assets require a canonical owner/repository identity")
        return "upstream/" + owner + "/" + name
    return "8086-lab" if name == "8086-step-lab" else name


def updated_date(project):
    value = project.get("pushedAt")
    if not value:
        return "暂无更新"
    timestamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if timestamp.tzinfo is None:
        raise ValueError("pushedAt must contain a timezone")
    return "更新 " + timestamp.astimezone(timezone(timedelta(hours=8))).date().isoformat()


def display_copy(project):
    full_name = project.get("fullName", project["name"])
    fallback = {} if project.get("relationship") == "contributor" else PROJECT_DISPLAY.get(project["name"], {})
    entry = PROJECT_DISPLAY.get(full_name, fallback)
    original = clean_text(project.get("description"))
    reviewed = entry.get("descriptionSha256") == hashlib.sha256(original.encode()).hexdigest()
    name = entry.get("title") or clean_text(project["name"])
    description = entry.get("summary") if reviewed else original
    return clean_text(name), clean_text(description) or "仓库暂无描述"


def _validate_counts(project):
    counts = [project.get("stars", 0), project.get("forks", 0)]
    if any(not isinstance(value, int) or isinstance(value, bool) or value < 0 for value in counts):
        raise ValueError("Project stars and forks must be non-negative integers")
    return counts[0], counts[1]


def _owned_emblem(p, index, w, h, *, mobile=False):
    """Progressive Emergence motif (stage 1..4+) paired with split-mask index numeral."""
    stage = ((index - 1) % 4) + 1
    label = f"{index:02d}"
    font_sz = 32 if mobile else 48
    ty = 39 if mobile else 68
    tx = 12 if mobile else 18

    if stage == 1:
        cut_poly = f"M{w * 0.56:.0f} 0 H{w} V{h} H{w * 0.44:.0f} Z"
        bg = (
            f'<rect width="{w}" height="{h}" rx="8" fill="{p["surface"]}"/>'
            + halftone_field(w, h, p, cx=w * 0.68, cy=h * 0.5, max_r=w * 0.8, cols=10, rows=5)
            + f'<circle cx="{w * 0.72:.0f}" cy="{h * 0.52:.0f}" r="{h * 0.42:.0f}" fill="{p["cobalt"]}" opacity="0.88"/>'
        )
    elif stage == 2:
        cut_poly = f"M{w * 0.46:.0f} 0 H{w * 0.88:.0f} L{w * 0.72:.0f} {h} H{w * 0.34:.0f} Z"
        bg = (
            f'<rect width="{w}" height="{h}" rx="8" fill="{p["surface"]}"/>'
            + halftone_field(w, h, p, cx=w * 0.45, cy=h * 0.5, max_r=w * 0.75, cols=10, rows=5)
            + f'<circle cx="{w * 0.74:.0f}" cy="{h * 0.46:.0f}" r="{h * 0.44:.0f}" fill="{p["cobalt"]}" opacity="0.82"/>'
            + f'<path d="{cut_poly}" fill="{p["monolith"]}"/>'
        )
    elif stage == 3:
        cut_poly = f"M{w * 0.42:.0f} 0 H{w} V{h} H{w * 0.30:.0f} Z"
        bg = (
            f'<rect width="{w}" height="{h}" rx="8" fill="{p["surface"]}"/>'
            + f'<path d="{cut_poly}" fill="{p["monolith"]}"/>'
            + f'<path d="M0 {h * 0.72:.0f} L{w} {h * 0.38:.0f} V{h * 0.62:.0f} L0 {h * 0.94:.0f} Z" fill="{p["vermilion"]}" opacity="0.90"/>'
        )
    else:
        cut_poly = f"M{w * 0.34:.0f} 0 H{w} V{h} H{w * 0.24:.0f} Z"
        strata = "".join(
            f'<path d="M{w * 0.30:.0f} {10 + i * (10 if mobile else 14)} L{w * 0.96:.0f} {4 + i * (10 if mobile else 14)}" stroke="#f4f0e8" stroke-width="1" opacity="0.34"/>'
            for i in range(5)
        )
        bg = (
            f'<rect width="{w}" height="{h}" rx="8" fill="{p["surface"]}"/>'
            + f'<circle cx="{w * 0.68:.0f}" cy="{h * 0.5:.0f}" r="{h * 0.46:.0f}" fill="{p["cobalt"]}"/>'
            + f'<path d="{cut_poly}" fill="{p["monolith"]}" opacity="0.92"/>'
            + f'<path d="M{w * 0.48:.0f} 0 H{w * 0.78:.0f} L{w * 0.66:.0f} {h} H{w * 0.36:.0f} Z" fill="{p["vermilion"]}" opacity="0.88"/>'
            + strata
        )

    uid = f"oe-{index}-{'m' if mobile else 'd'}"
    out_poly = f"M0 0 H{w} V{h} H0 Z {cut_poly}"
    return (
        f'<defs><clipPath id="{uid}-f"><rect width="{w}" height="{h}" rx="8"/></clipPath>'
        f'<clipPath id="{uid}-in"><path d="{cut_poly}"/></clipPath>'
        f'<clipPath id="{uid}-out"><path d="{out_poly}" clip-rule="evenodd"/></clipPath></defs>'
        f'<g clip-path="url(#{uid}-f)">{bg}'
        f'<g clip-path="url(#{uid}-out)">'
        f'<text x="{tx}" y="{ty}" font-size="{font_sz}" font-weight="800" letter-spacing="-1.5" fill="{p["ink"]}" class="mono">{label}</text></g>'
        f'<g clip-path="url(#{uid}-in)">'
        f'<text x="{tx}" y="{ty - 3}" font-size="{font_sz}" font-weight="800" letter-spacing="-1.5" fill="#f4f0e8" class="mono">{label}</text></g>'
        f"</g>"
    )


def _upstream_emblem(p, uid, w, h):
    """Interlocking cobalt & vermilion overprint lens representing upstream collaboration."""
    r = h * 0.40
    cy = h * 0.50
    c1x = w * 0.36
    c2x = w * 0.64
    strata = "".join(
        f'<path d="M{w * 0.36:.0f} {10 + i * (h * 0.14):.0f} H{w * 0.64:.0f}" stroke="#f4f0e8" stroke-width="1.2" opacity="0.45"/>'
        for i in range(6)
    )
    return (
        f'<defs><clipPath id="{uid}-f"><rect width="{w}" height="{h}" rx="8"/></clipPath>'
        f'<clipPath id="{uid}-c1"><circle cx="{c1x:.1f}" cy="{cy:.1f}" r="{r:.1f}"/></clipPath>'
        f'<clipPath id="{uid}-c2"><circle cx="{c2x:.1f}" cy="{cy:.1f}" r="{r:.1f}"/></clipPath></defs>'
        f'<g clip-path="url(#{uid}-f)">'
        f'<rect width="{w}" height="{h}" rx="8" fill="{p["surface"]}"/>'
        f'<circle cx="{c1x:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{p["cobalt"]}" opacity="0.88"/>'
        f'<circle cx="{c2x:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{p["vermilion"]}" opacity="0.88"/>'
        f'<g clip-path="url(#{uid}-c1)"><g clip-path="url(#{uid}-c2)">'
        f'<rect width="{w}" height="{h}" fill="{p["overprint"]}"/>{strata}'
        f"</g></g></g>"
    )


def render_project(project, theme, mobile, index=1):
    p = PALETTES[theme]
    stars, forks = _validate_counts(project)
    title, description = display_copy(project)
    full_name = clean_text(project.get("fullName", project["name"]))
    contributed = project.get("relationship") == "contributor"
    language = fit_text(clean_text(project.get("language")) or "未标注", 16, 130)
    lang_color = "cobalt_hi" if theme == "dark" else "cobalt"
    updated = updated_date(project)
    count_str = f"{stars:,}★" if forks == 0 else f"{stars:,}★ · {forks:,} Fork"

    if contributed:
        merged = project["contribution"]["mergedPullRequests"]
        contrib_badge = f"贡献者 · 已核验 {merged} 个合并 PR"
        owner, _, repo_name = full_name.partition("/")
        label = full_name if owner and repo_name else title

        if mobile:
            w, h = 440, 204
            emblem = f'<g transform="translate(0 12)">{_upstream_emblem(p, f"up-{index}-m", 108, 52)}</g>'
            lines = wrap_text(description, 18, 430, max_lines=2)
            owner_line = (owner + " /") if owner and repo_name else ""
            main_name = repo_name if owner and repo_name else title
            body = [
                emblem,
                text(122, 24, fit_text(owner_line, 13, 314), 13, "muted", p=p, cls="mono") if owner_line else "",
                text(122, 46, fit_text(main_name, 22, 314), 22, "ink", p=p, weight=750),
                text(122, 68, fit_text(contrib_badge, 14.5, 314), 14.5, "vermilion", p=p, weight=650),
            ]
            for idx, line in enumerate(lines):
                body.append(text(2, 108 + idx * 27, line, 18, "muted", p=p))
            body.append(text(2, 180, f"{language} · {count_str}", 15, lang_color, p=p, cls="mono"))
            body.append(text(w - 4, 180, "↗", 18, "vermilion", p=p, anchor="end", weight=700))
            body.append(f'<path d="M0 {h - 1}h{w}" stroke="{p["rule"]}" stroke-width="1"/>')
            return wrap_svg(w, h, label, f"{label}：{description}。{contrib_badge}。", "".join(body))

        w, h = 1000, 144
        emblem = f'<g transform="translate(0 16)">{_upstream_emblem(p, f"up-{index}-d", 176, 102)}</g>'
        lines = wrap_text(description, 18.5, 560, max_lines=2)
        body = [
            emblem,
            text(204, 46, fit_text(label, 23, 550), 23, "ink", p=p, weight=750),
            text(w - 4, 42, fit_text(contrib_badge, 16, 260), 16, "vermilion", p=p, anchor="end", weight=650),
            text(w - 4, 70, f"{language} · {count_str}  ↗", 15, "muted", p=p, anchor="end", cls="mono"),
        ]
        for idx, line in enumerate(lines):
            body.append(text(204, 82 + idx * 28, line, 18.5, "muted", p=p))
        body.append(f'<path d="M0 {h - 1}h{w}" stroke="{p["rule"]}" stroke-width="1"/>')
        return wrap_svg(w, h, label, f"{label}：{description}。{contrib_badge}。", "".join(body))

    # Owned project strip
    if mobile:
        w, h = 440, 184
        emblem = f'<g transform="translate(0 12)">{_owned_emblem(p, index, 108, 52, mobile=True)}</g>'
        lines = wrap_text(description, 18, 430, max_lines=2)
        body = [
            emblem,
            text(122, 36, fit_text(title, 24, 314), 24, "ink", p=p, weight=750),
            text(122, 60, f"{language} · {count_str}", 15, lang_color, p=p, cls="mono"),
        ]
        for idx, line in enumerate(lines):
            body.append(text(2, 98 + idx * 27, line, 18, "muted", p=p))
        body.append(text(2, 164, updated, 14, "muted", p=p, cls="mono"))
        body.append(text(w - 4, 164, "↗", 18, "vermilion", p=p, anchor="end", weight=700))
        body.append(f'<path d="M0 {h - 1}h{w}" stroke="{p["rule"]}" stroke-width="1"/>')
        return wrap_svg(w, h, title, f"{full_name}：{description}。", "".join(body))

    w, h = 1000, 134
    emblem = f'<g transform="translate(0 14)">{_owned_emblem(p, index, 176, 98, mobile=False)}</g>'
    safe_title = fit_text(title, 26, 400)
    lang_x = 204 + round(text_width(safe_title, 26)) + 16
    lines = wrap_text(description, 18.5, 576, max_lines=2)
    body = [
        emblem,
        text(204, 46, safe_title, 26, "ink", p=p, weight=750),
        text(lang_x, 45, language, 15, lang_color, p=p, cls="mono"),
        text(w - 4, 45, f"{count_str}  ↗", 17, "ink", p=p, anchor="end", weight=650, cls="mono"),
        text(w - 4, 72, updated, 14, "muted", p=p, anchor="end", cls="mono"),
    ]
    for idx, line in enumerate(lines):
        body.append(text(204, 80 + idx * 28, line, 18.5, "muted", p=p))
    body.append(f'<path d="M0 {h - 1}h{w}" stroke="{p["rule"]}" stroke-width="1"/>')
    return wrap_svg(w, h, title, f"{full_name}：{description}。", "".join(body))


def main(profile=None, out_dir=None):
    if profile is None:
        profile = json.loads((ROOT / "data/github-profile.json").read_text(encoding="utf-8-sig"))
    target_out = Path(out_dir) if out_dir is not None else OUT
    target_out.mkdir(parents=True, exist_ok=True)
    paths = []
    written = set()
    owned_idx = 0
    contrib_idx = 0
    for project in profile["projects"]:
        if project.get("relationship") == "contributor":
            contrib_idx += 1
            idx = contrib_idx
        else:
            owned_idx += 1
            idx = owned_idx
        for mobile in (False, True):
            for theme in PALETTES:
                source = render_project(project, theme, mobile, index=idx)
                validate_svg(source)
                suffix = ("mobile-" if mobile else "") + theme
                path = target_out / f"{asset_key(project)}-{suffix}.svg"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(source, encoding="utf-8", newline="\n")
                written.add(path.resolve())
                paths.append(path)
    for stale in sorted(target_out.rglob("*.svg")):
        if stale.resolve() not in written:
            stale.unlink()
    for directory in sorted((d for d in target_out.rglob("*") if d.is_dir()), reverse=True):
        if not any(directory.iterdir()):
            directory.rmdir()
    print(f"Generated and validated {len(paths)} project Emergence strips.")
    return paths


if __name__ == "__main__":
    main()
