"""Abstract 'Emergence' (显影) artwork, section bands, online triptych, stats, and activity SVGs.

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
    halftone_field,
    load_profile_config,
    reg_mark,
    resolve_online_tools,
    resolve_sections,
    text,
    validate_svg,
    wrap_svg,
    wrap_text,
)

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"


def emergence(p, mobile=False, login="nisconder"):
    """Original hero artwork on the theme of Emergence (显影)."""
    safe_login = clean_text(login) or "nisconder"
    escaped_login = esc(safe_login)
    if mobile:
        w, h = 440, 490
        font_sz = min(58, max(30, round(58 * 9 / max(9, len(safe_login)))))
        field = halftone_field(w, h, p, cx=275, cy=210, max_r=310, cols=18, rows=20)
        strata = "".join(
            f'<path d="M120 {138 + i * 11} L410 {108 + i * 11}" stroke="#f4f0e8" stroke-width="1.1" opacity="0.26"/>'
            for i in range(14)
        )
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
  <text x="34" y="424" font-size="{font_sz}" font-weight="800" letter-spacing="-2.4" fill="{p['ink']}">{escaped_login}</text>
</g>
<g clip-path="url(#mono-clip)">
  <text x="34" y="419" font-size="{font_sz}" font-weight="800" letter-spacing="-2.4" fill="#f4f0e8">{escaped_login}</text>
</g>
<circle cx="348" cy="406" r="5" fill="{p['vermilion']}"/>
{reg_mark(24, 24, p['muted'])}{reg_mark(w-24, h-24, p['muted'])}
</g>'''
        return wrap_svg(w, h, f"{safe_login} — 显影", "抽象构成作品：潜影点阵、群青圆面、黑石立面与朱红切片叠印交汇，在交界处完成显影。", content, css)

    w, h = 1000, 430
    font_sz = min(94, max(42, round(94 * 9 / max(9, len(safe_login)))))
    field = halftone_field(w, h, p, cx=600, cy=210, max_r=540, cols=36, rows=16)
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
  <text x="62" y="330" font-size="{font_sz}" font-weight="800" letter-spacing="-3.8" fill="{p['ink']}">{escaped_login}</text>
</g>
<g clip-path="url(#mono-clip)">
  <text x="62" y="324" font-size="{font_sz}" font-weight="800" letter-spacing="-3.8" fill="#f4f0e8">{escaped_login}</text>
</g>
<circle cx="520" cy="306" r="7" fill="{p['vermilion']}"/>
{reg_mark(28, 28, p['muted'])}{reg_mark(w-28, h-28, p['muted'])}
</g>'''
    return wrap_svg(
        w,
        h,
        f"{safe_login} — 显影",
        "抽象构成作品：潜影点阵、群青圆面、黑石立面与朱红切片叠印交汇，在交界处完成显影。",
        content,
        css,
    )


def section_band(p, mobile, index_label, title, subtitle, accent="cobalt"):
    """Borderless Swiss-editorial section header continuing the Emergence overprint motif."""
    w, h = (440, 56) if mobile else (1000, 64)
    if mobile:
        content = (
            f'<path d="M0 10 H48 L38 42 H0 Z" fill="{p[accent]}"/>'
            + text(10, 32, fit_text(index_label, 16, 30), 16, "#f4f0e8", p=p, weight=700, cls="mono")
            + text(62, 34, fit_text(title, 23, 370), 23, "ink", p=p, weight=700)
            + f'<path d="M0 {h - 3}h{w}" stroke="{p["rule"]}" stroke-width="1"/>'
            + f'<path d="M0 {h - 3}h56" stroke="{p[accent]}" stroke-width="2.5"/>'
        )
    else:
        content = (
            f'<path d="M0 12 H64 L50 48 H0 Z" fill="{p[accent]}"/>'
            + text(14, 37, fit_text(index_label, 18, 36), 18, "#f4f0e8", p=p, weight=700, cls="mono")
            + text(82, 40, fit_text(title, 26, 360), 26, "ink", p=p, weight=700)
            + text(w, 38, fit_text(subtitle, 15, 530), 15, "muted", p=p, anchor="end")
            + f'<path d="M0 {h - 3}h{w}" stroke="{p["rule"]}" stroke-width="1"/>'
            + f'<path d="M0 {h - 3}h76" stroke="{p[accent]}" stroke-width="2.5"/>'
        )
    return wrap_svg(w, h, title, f"{title}：{subtitle}", content)


ONLINE_PLATES = [
    (tool["id"], tool["title"], tool["summary"], tool["cta"], tool["flip"])
    for tool in resolve_online_tools(load_profile_config())
]


def _online_artwork(p, motif, w, h, *, mobile=False, uid=None):
    """Render distinct abstract Emergence compositions for each browser tool plate."""
    cid = uid or motif
    if motif in {"strata", "8086"}:
        # Stepped cobalt & bone strata emerging through a diagonal monolith cut.
        cx, cy, r = (w * 0.66, h * 0.52, h * 0.58)
        mono = f"M{w * 0.16:.0f} 0 H{w * 0.86:.0f} L{w * 0.68:.0f} {h} H{w * 0.04:.0f} Z"
        bars = "".join(
            f'<rect x="{w * 0.24 + i * 10:.0f}" y="{18 + i * (14 if mobile else 21)}" '
            f'width="{w * (0.42 - i * 0.04):.0f}" height="{6 if mobile else 8}" rx="1.5" '
            f'fill="{p["cobalt_hi"] if i % 2 == 0 else "#f4f0e8"}" opacity="{0.35 + i * 0.11:.2f}"/>'
            for i in range(6)
        )
        return (
            f'<defs><clipPath id="oa-{cid}"><rect width="{w}" height="{h}" rx="12"/></clipPath>'
            f'<clipPath id="om-{cid}"><path d="{mono}"/></clipPath></defs>'
            f'<g clip-path="url(#oa-{cid})">'
            f'<rect width="{w}" height="{h}" fill="{p["surface"]}"/>'
            f'{halftone_field(w, h, p, cx=w * 0.5, cy=h * 0.5, max_r=w * 0.8, cols=14, rows=7)}'
            f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r:.0f}" fill="{p["cobalt"]}" opacity="0.9"/>'
            f'<path d="{mono}" fill="{p["monolith"]}"/>'
            f'<g clip-path="url(#om-{cid})"><circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r:.0f}" fill="{p["cobalt"]}" opacity="0.32"/>{bars}</g>'
            f'<path d="M0 {h * 0.72:.0f} L{w} {h * 0.54:.0f}" stroke="{p["vermilion"]}" stroke-width="3"/>'
            f'</g>'
        )
    if motif in {"slit", "xray"}:
        # Calm field pierced by a glowing vermilion slit revealing dense hidden matrix.
        slit = f"M{w * 0.44:.0f} 0 H{w * 0.64:.0f} L{w * 0.56:.0f} {h} H{w * 0.36:.0f} Z"
        dense = halftone_field(w, h, p, cx=w * 0.5, cy=h * 0.5, max_r=w * 0.65, cols=20, rows=10)
        veil = "".join(
            f'<path d="M{w * 0.15:.0f} {14 + i * (15 if mobile else 22)} H{w * 0.85:.0f}" stroke="#f4f0e8" stroke-width="1.2" opacity="0.45"/>'
            for i in range(7)
        )
        return (
            f'<defs><clipPath id="oa-{cid}"><rect width="{w}" height="{h}" rx="12"/></clipPath>'
            f'<clipPath id="os-{cid}"><path d="{slit}"/></clipPath></defs>'
            f'<g clip-path="url(#oa-{cid})">'
            f'<rect width="{w}" height="{h}" fill="{p["ground"]}"/>'
            f'<circle cx="{w * 0.32:.0f}" cy="{h * 0.5:.0f}" r="{h * 0.62:.0f}" fill="none" stroke="{p["rule"]}" stroke-width="1"/>'
            f'<path d="{slit}" fill="{p["vermilion"]}" opacity="0.92"/>'
            f'<g clip-path="url(#os-{cid})">{dense}{veil}</g>'
            f'<circle cx="{w * 0.72:.0f}" cy="{h * 0.32:.0f}" r="{10 if mobile else 14}" fill="{p["cobalt"]}"/>'
            f'</g>'
        )
    if motif in {"delta", "receipt"}:
        # receipt: two misregistered cobalt & carbon planes with a vivid vermilion delta seam.
        seam_x = w * 0.48
        ticks = "".join(
            f'<path d="M{seam_x - 14:.0f} {16 + i * (14 if mobile else 20)} H{seam_x + 18:.0f}" '
            f'stroke="{p["vermilion"] if i % 2 == 0 else "#f4f0e8"}" stroke-width="2.2"/>'
            for i in range(6)
        )
        return (
            f'<defs><clipPath id="oa-{cid}"><rect width="{w}" height="{h}" rx="12"/></clipPath></defs>'
            f'<g clip-path="url(#oa-{cid})">'
            f'<rect width="{w}" height="{h}" fill="{p["surface"]}"/>'
            f'<rect x="{w * 0.08:.0f}" y="{h * 0.14:.0f}" width="{w * 0.48:.0f}" height="{h * 0.72:.0f}" rx="4" fill="{p["cobalt"]}" opacity="0.9"/>'
            f'<rect x="{w * 0.40:.0f}" y="{h * 0.22:.0f}" width="{w * 0.50:.0f}" height="{h * 0.68:.0f}" rx="4" fill="{p["monolith"]}" opacity="0.92"/>'
            f'<rect x="{w * 0.40:.0f}" y="{h * 0.22:.0f}" width="{w * 0.16:.0f}" height="{h * 0.64:.0f}" fill="{p["overprint"]}" opacity="0.58"/>'
            f'{ticks}'
            f'</g>'
        )
    # Default Emergence prism composition for any newly configured online tool.
    wedge = f"M{w * 0.52:.0f} 0 H{w * 0.92:.0f} L{w * 0.72:.0f} {h} H{w * 0.34:.0f} Z"
    return (
        f'<defs><clipPath id="oa-{cid}"><rect width="{w}" height="{h}" rx="12"/></clipPath></defs>'
        f'<g clip-path="url(#oa-{cid})">'
        f'<rect width="{w}" height="{h}" fill="{p["surface"]}"/>'
        f'{halftone_field(w, h, p, cx=w * 0.42, cy=h * 0.48, max_r=w * 0.78, cols=16, rows=8)}'
        f'<circle cx="{w * 0.36:.0f}" cy="{h * 0.54:.0f}" r="{h * 0.44:.0f}" fill="{p["cobalt"]}" opacity="0.88"/>'
        f'<path d="{wedge}" fill="{p["monolith"]}" opacity="0.92"/>'
        f'<path d="M0 {h * 0.68:.0f} L{w} {h * 0.34:.0f} V{h * 0.44:.0f} L0 {h * 0.78:.0f} Z" fill="{p["vermilion"]}" opacity="0.88"/>'
        f'</g>'
    )


def online_plate(p, mobile, kind, title, summary, cta, *, flip=False, uid=None):
    """Alternating editorial plate for browser tools."""
    is_accent_vermilion = kind in {"slit", "xray"}
    cta_color = "vermilion" if is_accent_vermilion else ("cobalt_hi" if p["ground"].startswith("#1") else "cobalt")
    if mobile:
        w, h = 440, 256
        art = _online_artwork(p, kind, w, 114, mobile=True, uid=uid)
        lines = wrap_text(summary, 18, 424, max_lines=2)
        safe_cta = fit_text(cta, 16, 110)
        body = [
            art,
            text(4, 152, fit_text(title, 25, 312), 25, "ink", p=p, weight=750),
            text(w - 4, 150, safe_cta, 16, cta_color, p=p, anchor="end", weight=600),
        ]
        for idx, line in enumerate(lines):
            body.append(text(4, 186 + idx * 27, line, 18, "muted", p=p))
        body.append(f'<path d="M0 {h - 1}h{w}" stroke="{p["rule"]}" stroke-width="1"/>')
        return wrap_svg(w, h, title, summary, "".join(body))

    w, h = 1000, 178
    art_w, art_h = 340, 154
    art_x = w - art_w if flip else 0
    txt_x = 8 if flip else 376
    txt_max = 588
    art = f'<g transform="translate({art_x} 12)">{_online_artwork(p, kind, art_w, art_h, mobile=False, uid=uid)}</g>'
    lines = wrap_text(summary, 19, txt_max, max_lines=2)
    safe_cta = fit_text(cta, 16, 148)
    body = [
        art,
        text(txt_x, 54, fit_text(title, 28, 430), 28, "ink", p=p, weight=750),
        text(txt_x + txt_max, 52, safe_cta, 16, cta_color, p=p, anchor="end", weight=600),
    ]
    for idx, line in enumerate(lines):
        body.append(text(txt_x, 94 + idx * 30, line, 19, "muted", p=p))
    body.append(f'<path d="M0 {h - 1}h{w}" stroke="{p["rule"]}" stroke-width="1"/>')
    return wrap_svg(w, h, title, summary, "".join(body))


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
        content.append(text(2, 124, f'非 Fork 自有仓库 · {data["snapshotDate"]}', 12, "muted", p=p, cls="mono"))
        return wrap_svg(
            w,
            h,
            "GitHub 公开数据",
            f'公开仓库 {values[0][0]}，自有非 Fork Stars {values[1][0]}、Forks {values[2][0]}，关注者 {values[3][0]}。更新 {data["snapshotDate"]}。',
            "".join(content),
        )

    w, h = 1000, 82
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
        w, h = 440, 174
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
        closing = (
            f'<path d="M0 {h - 10} H{w}" stroke="{p["rule"]}" stroke-width="1"/>'
            f'<path d="M290 {h - 14} L440 {h - 28} V{h} H270 Z" fill="{p["cobalt"]}" opacity="0.85"/>'
            f'<path d="M350 {h - 16} L440 {h - 24} V{h} H332 Z" fill="{p["vermilion"]}" opacity="0.88"/>'
        )
        footer_y, footer_size = h - 18, 12
    else:
        w, h = 1000, 192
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
        closing = (
            f'<path d="M0 {h - 12} H{w}" stroke="{p["rule"]}" stroke-width="1"/>'
            f'<path d="M710 {h - 18} L1000 {h - 40} V{h} H680 Z" fill="{p["cobalt"]}" opacity="0.85"/>'
            f'<path d="M845 {h - 22} L1000 {h - 34} V{h} H815 Z" fill="{p["vermilion"]}" opacity="0.90"/>'
            f'<path d="M845 {h - 22} L930 {h - 28} V{h} H815 Z" fill="{p["overprint"]}" opacity="0.72"/>'
        )
        footer_y, footer_size = h - 22, 12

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
    config = load_profile_config() if config is None else config
    target_dir = Path(assets_dir) if assets_dir is not None else ASSETS
    assert sum(d["contributionCount"] for w in data["weeks"] for d in w["contributionDays"]) == data["totalContributions"]
    target_dir.mkdir(parents=True, exist_ok=True)
    login = clean_text(profile.get("user", {}).get("login")) or "nisconder"
    sections = resolve_sections(config, login)
    online_tools = resolve_online_tools(config, profile)
    written_online = set()
    total_written = 0
    for mode, p in PALETTES.items():
        for mobile in (False, True):
            suffix = ("mobile-" if mobile else "") + mode
            svgs = [
                ("emergence", emergence(p, mobile, login=login)),
                ("stats", statistics(p, profile, mobile)),
                ("activity", activity(p, data, mobile)),
            ]
            for slug in ("online", "owned", "contrib", "colophon"):
                sec = sections[slug]
                svgs.append((f"band-{slug}", section_band(p, mobile, sec["index"], sec["title"], sec["subtitle"], sec["accent"])))
            for tool in online_tools:
                asset_name = f"online-{tool['id']}"
                written_online.add(f"{asset_name}-{suffix}.svg")
                svgs.append((
                    asset_name,
                    online_plate(p, mobile, tool["motif"], tool["title"], tool["summary"], tool["cta"], flip=tool["flip"], uid=tool["id"]),
                ))
            for name, svg in svgs:
                validate_svg(svg)
                ET.fromstring(svg)
                (target_dir / f"{name}-{suffix}.svg").write_text(svg, encoding="utf-8", newline="\n")
                total_written += 1
    for stale in target_dir.glob("online-*.svg"):
        if stale.name not in written_online:
            stale.unlink()
    print(f"Generated {total_written} Emergence identity, band, online-triptych, stats, and activity SVGs.")


if __name__ == "__main__":
    main()
