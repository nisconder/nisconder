"""Logic-probe identity, telemetry strip, and duty-cycle contribution SVGs.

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
        grid="#21262d",
        sig_a="#56d4dd",
        sig_b="#3fb950",
        trig="#f0883e",
        bus_fill="#131e26",
        trig_fill="#261910",
        levels=["#161b22", "#123e4a", "#16687a", "#269ab0", "#56d4dd"],
    ),
    "light": dict(
        ink="#1f2328",
        muted="#57606a",
        rule="#d0d7de",
        grid="#eaeef2",
        sig_a="#0969da",
        sig_b="#1a7f37",
        trig="#bc4c00",
        bus_fill="#f0f6fc",
        trig_fill="#fff5eb",
        levels=["#ebedf0", "#bce3ec", "#75c3d6", "#2995b3", "#0969da"],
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


def wrap(width, height, name, description, content):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">\n'
        f'<title id="title">{esc(name)}</title><desc id="desc">{esc(description)}</desc>\n'
        f'<style>\n'
        f"text{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans CJK SC','Microsoft YaHei',sans-serif}}\n"
        f".mono{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}\n"
        f"@media(prefers-reduced-motion:reduce){{.moving-mark{{display:none}}}}\n"
        f'</style>{content}</svg>'
    )


def _bus_segment(x1, x2, y, h, stroke, fill, *, cut_left=False, cut_right=False):
    """Draw an authentic logic-analyzer bus waveform segment with angled transitions."""
    r = 6
    yc = y + h / 2
    yb = y + h
    left = f"M{x1} {yc} L{x1 + r} {y}" if cut_left else f"M{x1} {y}"
    top = f"H{x2 - r}" if cut_right else f"H{x2}"
    right = f"L{x2} {yc} L{x2 - r} {yb}" if cut_right else f"V{yb}"
    bottom = f"H{x1 + r} L{x1} {yc} Z" if cut_left else f"H{x1} Z"
    return f'<path d="{left} {top} {right} {bottom}" fill="{fill}" stroke="{stroke}" stroke-width="1.35" stroke-linejoin="round"/>'


def probe(p, mobile=False):
    """Render an 8086 PUSH AX logic-analyzer capture showing little-endian stack writes."""
    if mobile:
        w, h = 420, 294
        x_lbl, x_mid, x_end = 104, 246, 418
        rows = [
            ("CH0 INSTR", "MOV AX,1234h", "PUSH AX", "sig_a", "sig_a", "bus_fill", "bus_fill"),
            ("CH1 SP", "FFFEh", "FFFCh  (-2)", "sig_b", "sig_b", "bus_fill", "bus_fill"),
            ("CH2 [FFFDh]", "--", "12h  (AH)", "muted", "trig", "bus_fill", "trig_fill"),
            ("CH3 [FFFCh]", "--", "34h  (AL)", "muted", "trig", "bus_fill", "trig_fill"),
        ]
        parts = [
            f'<path d="M2 22h8l4-10 5 18 4-8h8" fill="none" stroke="{p["trig"]}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>',
            text(38, 28, "nisconder", 26, p=p, weight=700, spacing=-0.8),
            text(172, 27, "// LOGIC PROBE", 12, "trig", p=p, weight=600, cls="mono"),
            text(2, 49, "8086 PUSH AX (AX=1234h) · 小端序压栈采样", 12, "muted", p=p, cls="mono"),
            f'<path d="M0 60h{w}" stroke="{p["rule"]}" stroke-width="1"/>',
            text(2, 78, "CHANNEL", 11, "muted", p=p, cls="mono"),
            text(x_lbl + 6, 78, "T1..T2", 11, "muted", p=p, cls="mono"),
            text(x_mid + 8, 78, "T3..T4 (TRIG)", 11, "trig", p=p, weight=600, cls="mono"),
            f'<path d="M{x_lbl} 82v170M{x_end} 82v170" stroke="{p["grid"]}" stroke-dasharray="3 3"/>',
        ]
        for idx, (ch, v1, v2, c1, c2, f1, f2) in enumerate(rows):
            y = 90 + idx * 41
            rh = 28
            parts.append(text(2, y + 19, ch, 12, "muted" if idx < 2 else "ink", p=p, weight=600 if idx >= 2 else 400, cls="mono"))
            parts.append(_bus_segment(x_lbl, x_mid, y, rh, p[c1], p[f1], cut_right=True))
            parts.append(_bus_segment(x_mid, x_end, y, rh, p[c2], p[f2], cut_left=True))
            parts.append(text(x_lbl + 10, y + 19, v1, 12, c1, p=p, cls="mono"))
            parts.append(text(x_mid + 12, y + 19, v2, 12, c2, p=p, weight=600, cls="mono"))
        parts.append(f'<path d="M{x_mid} 80v174" stroke="{p["trig"]}" stroke-width="1.4" stroke-dasharray="3 2"/>')
        parts.append(f'<polygon points="{x_mid-4},79 {x_mid+4},79 {x_mid},85" fill="{p["trig"]}"/>')
        parts.append(f'<circle class="moving-mark" cx="{x_mid}" cy="88" r="3" fill="{p["trig"]}"><animate attributeName="cy" values="92;246;92" dur="6s" repeatCount="indefinite"/></circle>')
        parts.append(text(2, 278, "观察：低字节 34h 落入低地址 FFFCh，机器状态变为可读", 12, "muted", p=p))
        return wrap(
            w,
            h,
            "nisconder — Logic Probe Capture",
            "8086 PUSH AX 逻辑分析仪采样：AX=1234h，SP 由 FFFEh 降至 FFFCh，SS:FFFCh 写入低字节 34h，SS:FFFDh 写入高字节 12h。",
            "".join(parts),
        )

    w, h = 960, 266
    x0, x1, x2, x3, x4 = 188, 380, 572, 764, 958
    rows = [
        ("CH0  INSTR", [(x0, x2, "MOV AX, 1234h", "sig_a", "bus_fill", False, True),
                        (x2, x4, "PUSH AX", "sig_a", "bus_fill", True, False)]),
        ("CH1  SP", [(x0, x2, "FFFEh", "sig_b", "bus_fill", False, True),
                     (x2, x4, "FFFCh  (SP - 2)", "sig_b", "bus_fill", True, False)]),
        ("CH2  [FFFDh]", [(x0, x2, "--", "muted", "bus_fill", False, True),
                          (x2, x4, "12h  (AH · high byte)", "trig", "trig_fill", True, False)]),
        ("CH3  [FFFCh]", [(x0, x3, "--", "muted", "bus_fill", False, True),
                          (x3, x4, "34h  (AL · low)", "trig", "trig_fill", True, False)]),
    ]
    parts = [
        f'<path d="M2 24h9l5-12 6 22 5-10h9" fill="none" stroke="{p["trig"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
        text(46, 32, "nisconder", 32, p=p, weight=700, spacing=-1),
        text(226, 30, "// LOGIC ANALYZER PROBE", 13, "trig", p=p, weight=600, cls="mono"),
        text(w, 30, "8086-step-lab · PUSH AX (AX=1234h)", 13, "muted", p=p, anchor="end", cls="mono"),
        f'<path d="M0 46h{w}" stroke="{p["rule"]}" stroke-width="1"/>',
        text(2, 66, "CHANNEL / SIGNAL", 11, "muted", p=p, cls="mono"),
        text(x0 + 8, 66, "T1", 11, "muted", p=p, cls="mono"),
        text(x1 + 8, 66, "T2", 11, "muted", p=p, cls="mono"),
        text(x2 + 8, 66, "T3  SP-=2", 11, "muted", p=p, cls="mono"),
        text(x3 + 8, 66, "T4  TRIG (LATCH)", 11, "trig", p=p, weight=600, cls="mono"),
        "".join(f'<path d="M{xt} 70v168" stroke="{p["grid"]}" stroke-dasharray="3 3"/>' for xt in (x0, x1, x2, x4)),
    ]
    for idx, (ch, segs) in enumerate(rows):
        y = 78 + idx * 40
        rh = 29
        parts.append(text(2, y + 19, ch, 13, "muted" if idx < 2 else "ink", p=p, weight=600 if idx >= 2 else 400, cls="mono"))
        for sx1, sx2, label, stroke_k, fill_k, cl, cr in segs:
            parts.append(_bus_segment(sx1, sx2, y, rh, p[stroke_k], p[fill_k], cut_left=cl, cut_right=cr))
            parts.append(text(sx1 + 12, y + 19, label, 13, stroke_k, p=p, weight=600 if stroke_k == "trig" else 500, cls="mono"))
    parts.append(f'<path d="M{x3} 68v172" stroke="{p["trig"]}" stroke-width="1.5" stroke-dasharray="3 2"/>')
    parts.append(f'<polygon points="{x3-4.5},67 {x3+4.5},67 {x3},74" fill="{p["trig"]}"/>')
    parts.append(f'<circle class="moving-mark" cx="{x3}" cy="84" r="3.2" fill="{p["trig"]}"><animate attributeName="cy" values="80;234;80" dur="6s" repeatCount="indefinite"/></circle>')
    parts.append(text(2, 258, "OBSERVATION: 执行 PUSH AX 时低字节 34h 写入低地址 FFFCh — 把不可见的机器状态变成可读读数", 12, "muted", p=p))
    parts.append(text(w, 258, "CLK: SINGLE-STEP", 12, "muted", p=p, anchor="end", cls="mono"))
    return wrap(
        w,
        h,
        "nisconder — Logic Analyzer Probe",
        "8086 PUSH AX 逻辑分析仪时序采样：AX=1234h，SP 由 FFFEh 降至 FFFCh，SS:FFFCh 写入低字节 34h，SS:FFFDh 写入高字节 12h。",
        "".join(parts),
    )


def statistics(p, data, mobile=False):
    values = [
        ("CH0", data["stats"]["publicRepositories"], "公开仓库"),
        ("CH1", data["stats"]["originalStars"], "自有 Stars"),
        ("CH2", data["stats"]["originalForks"], "自有 Forks"),
        ("CH3", data["user"]["followers"], "关注者"),
    ]
    if mobile:
        w, h = 420, 132
        content = [
            f'<path d="M0 58h{w}" stroke="{p["rule"]}" stroke-width="1"/>',
            f'<path d="M204 6v44M204 66v42" stroke="{p["rule"]}" stroke-width="1"/>',
        ]
        for index, (ch, value, label) in enumerate(values):
            x = 2 if index % 2 == 0 else 218
            y = 14 if index < 2 else 74
            content.append(text(x, y, f"{ch} · {label}", 12, "muted", p=p, cls="mono"))
            content.append(text(x, y + 28, f"{value:,}", 22, p=p, weight=650, cls="mono"))
        content.append(
            text(2, 126, f'SCOPE: OWN NON-FORK · SYNC {data["snapshotDate"]}', 11, "muted", p=p, cls="mono")
        )
        return wrap(
            w,
            h,
            "GitHub 公开遥测",
            f'公开仓库 {values[0][1]}，自有非 Fork Stars {values[1][1]}、Forks {values[2][1]}，关注者 {values[3][1]}。更新 {data["snapshotDate"]}。',
            "".join(content),
        )

    w, h = 960, 82
    content = []
    for index, (ch, value, label) in enumerate(values):
        x = index * 172
        if index > 0:
            content.append(f'<path d="M{x - 22} 10v52" stroke="{p["rule"]}" stroke-width="1"/>')
        content.append(text(x, 18, f"{ch} · {label}", 12, "muted", p=p, cls="mono"))
        content.append(text(x, 52, f"{value:,}", 26, p=p, weight=650, cls="mono"))
    content.append(text(w, 30, "SCOPE: OWN NON-FORK", 12, "muted", p=p, anchor="end", cls="mono"))
    content.append(text(w, 52, f'SYNC {data["snapshotDate"]}', 12, "sig_a", p=p, anchor="end", cls="mono"))
    return wrap(
        w,
        h,
        "GitHub 公开遥测",
        f'公开仓库 {values[0][1]}，自有非 Fork Stars {values[1][1]}、Forks {values[2][1]}，关注者 {values[3][1]}。更新 {data["snapshotDate"]}。',
        "".join(content),
    )


def activity(p, data, mobile=False):
    weeks = data["weeks"][-26:] if mobile else data["weeks"]
    count = sum(d["contributionCount"] for week in weeks for d in week["contributionDays"])
    level_keys = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]

    if mobile:
        w, h = 420, 152
        pitch, size, row_pitch = 15.6, 10, 14
        x0 = (w - (len(weeks) - 1) * pitch - size) / 2
        y0 = 36
        legend_x = w - 82
        content = [
            text(2, 18, "DUTY // 26W", 13, "ink", p=p, weight=600, cls="mono"),
            f'<circle cx="100" cy="14" r="3" fill="{p["trig"]}"/>',
            text(109, 18, f"{count} 次", 14, "sig_a", p=p, weight=600, cls="mono"),
            text(legend_x - 6, 17, "LO", 11, "muted", p=p, anchor="end", cls="mono"),
        ]
        for idx, color in enumerate(p["levels"]):
            content.append(f'<rect x="{legend_x + idx * 12}" y="9" width="8" height="8" rx="1.5" fill="{color}"/>')
        content.append(text(legend_x + 5 * 12 + 4, 17, "HI", 11, "muted", p=p, cls="mono"))
        footer_size = 11
    else:
        w, h = 960, 162
        pitch, size, row_pitch = 17.8, 11, 15
        x0 = (w - (len(weeks) - 1) * pitch - size) / 2
        y0 = 38
        legend_x = w - 96
        content = [
            text(2, 20, "DUTY // 53W CAPTURE", 13, "ink", p=p, weight=600, cls="mono"),
            f'<circle cx="164" cy="15" r="3.2" fill="{p["trig"]}"/>',
            text(174, 20, f"{count} 次贡献", 14, "sig_a", p=p, weight=600, cls="mono"),
            text(legend_x - 8, 19, "LO", 12, "muted", p=p, anchor="end", cls="mono"),
        ]
        for idx, color in enumerate(p["levels"]):
            content.append(f'<rect x="{legend_x + idx * 14}" y="9" width="10" height="10" rx="2" fill="{color}"/>')
        content.append(text(legend_x + 5 * 14 + 4, 19, "HI", 12, "muted", p=p, cls="mono"))
        footer_size = 12

    for col, week in enumerate(weeks):
        for day in week["contributionDays"]:
            weekday = (date.fromisoformat(day["date"]).weekday() + 1) % 7
            level = level_keys.index(day["contributionLevel"])
            x = x0 + col * pitch
            y = y0 + weekday * row_pitch
            content.append(
                f'<rect x="{x:.1f}" y="{y}" width="{size}" height="{size}" rx="2" fill="{p["levels"][level]}">'
                f'<title>{day["date"]}: {day["contributionCount"]} contributions</title></rect>'
            )

    content.append(text(2, h - 5, f'AUTO-SYNC · {data["snapshotDate"]}', footer_size, "muted", p=p, cls="mono"))
    return wrap(
        w,
        h,
        "Nisconder 的贡献信号矩阵",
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
                ("probe", probe(p, mobile)),
                ("stats", statistics(p, profile, mobile)),
                ("activity", activity(p, data, mobile)),
            ):
                ET.fromstring(svg)
                (ASSETS / f"{name}-{suffix}.svg").write_text(svg, encoding="utf-8", newline="\n")
    print("Generated 12 logic-probe SVGs (probe, stats, activity); contribution counts reconcile.")


if __name__ == "__main__":
    main()
