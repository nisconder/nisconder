"""Shared palette, typography, text-wrapping, halftone, and config helpers for Emergence SVGs."""
from __future__ import annotations

import hashlib
import html
import json
import math
from pathlib import Path
import re
import unicodedata
from urllib.parse import urlparse
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]

PALETTES = {
    "dark": dict(
        ground="#0d1117",
        panel="#161b22",
        monolith="#090d13",
        surface="#121720",
        ink="#e6edf3",
        muted="#7d8590",
        rule="#30363d",
        cobalt="#58a6ff",
        cobalt_hi="#79c0ff",
        vermilion="#e05d44",
        overprint="#8c476b",
        grain="#2a323e",
        levels=["#161b22", "#1c3354", "#274f8a", "#4478c4", "#e05d44"],
    ),
    "light": dict(
        ground="#ffffff",
        panel="#f6f8fa",
        monolith="#181c22",
        surface="#f2f4f7",
        ink="#1f2328",
        muted="#656d76",
        rule="#d0d7de",
        cobalt="#0969da",
        cobalt_hi="#218bff",
        vermilion="#c23b2b",
        overprint="#6e3456",
        grain="#cfd6df",
        levels=["#ebedf0", "#b6d0f2", "#689ce0", "#0969da", "#c23b2b"],
    ),
}


def esc(value):
    return html.escape(str(value), quote=True)


def clean_text(value):
    """Collapse metadata whitespace and strip XML-invalid control characters."""
    value = "" if value is None else str(value)
    value = "".join(
        char for char in value
        if (ord(char) >= 32 and ord(char) not in (0xFFFE, 0xFFFF) and not 0xD800 <= ord(char) <= 0xDFFF)
        or char in "\t\r\n"
    )
    return " ".join(value.split())


def text_width(value, size):
    """Conservative width estimator requiring no font metrics or rasterizer."""
    return sum(
        0 if unicodedata.combining(char) else size * (1.05 if ord(char) > 0x2FFF else 0.64)
        for char in value
    )


def fit_text(value, size, max_width):
    value = clean_text(value)
    if text_width(value, size) <= max_width:
        return value
    while value and text_width(value.rstrip() + "…", size) > max_width:
        value = value[:-1]
    return value.rstrip() + "…"


def wrap_text(value, size, max_width, max_lines=2):
    remaining, lines = clean_text(value), []
    while remaining and len(lines) < max_lines:
        if text_width(remaining, size) <= max_width:
            lines.append(remaining)
            break
        if len(lines) == max_lines - 1:
            lines.append(fit_text(remaining, size, max_width))
            break
        length = 0
        while length < len(remaining) and text_width(remaining[: length + 1], size) <= max_width:
            length += 1
        space = remaining.rfind(" ", 0, length + 1)
        if space >= max(1, length // 2):
            length = space
        lines.append(remaining[:length].rstrip())
        remaining = remaining[length:].lstrip()
    return lines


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
    return f"<text {attrs}>{esc(value)}</text>"


def wrap_svg(width, height, name, description, content, css=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">\n'
        f'<title id="title">{esc(name)}</title><desc id="desc">{esc(description)}</desc>\n'
        f"<style>\n"
        f"text{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans CJK SC','Microsoft YaHei',sans-serif}}\n"
        f".mono{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}\n"
        f"{css}\n"
        f"@media(prefers-reduced-motion:reduce){{.kinetic,.kinetic *{{animation:none!important}}}}\n"
        f"</style>{content}</svg>"
    )


def halftone_field(w, h, p, *, cx, cy, max_r, cols, rows, x_offset=0.0, y_offset=0.0):
    """Modulated halftone dots visualizing latent-to-visible emergence."""
    dots = []
    dx = w / cols
    dy = h / rows
    for ix in range(cols):
        for iy in range(rows):
            x = x_offset + (ix + 0.5) * dx
            y = y_offset + (iy + 0.5) * dy
            dist = math.hypot((x - cx) * 0.85, y - cy)
            wave = 0.5 + 0.5 * math.cos(dist * 0.028 - ix * 0.14)
            falloff = max(0.0, 1.0 - dist / max_r)
            radius = 0.7 + 3.5 * (falloff ** 1.15) * (0.35 + 0.65 * wave)
            if radius < 0.85:
                continue
            use_cobalt = falloff > 0.45 and (ix + iy) % 3 == 0
            color = p["cobalt_hi"] if use_cobalt else p["grain"]
            opacity = 0.24 + 0.52 * falloff
            dots.append(
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{radius:.2f}" fill="{color}" opacity="{opacity:.2f}"/>'
            )
    return "".join(dots)


def reg_mark(x, y, color):
    return f'<path d="M{x-6} {y}h12M{x} {y-6}v12" stroke="{color}" stroke-width="1" opacity="0.5"/>'


def validate_svg(source):
    root = ET.fromstring(source)
    width, height = map(float, root.attrib["viewBox"].split()[2:])
    assert "prefers-reduced-motion:reduce" in source

    def visit(node, tx=0.0, ty=0.0):
        tag = node.tag.rsplit("}", 1)[-1]
        assert tag.lower() not in {"script", "foreignobject", "image"}
        assert not any(
            key.rsplit("}", 1)[-1].lower() == "href" or key.lower().startswith("on")
            for key in node.attrib
        )
        if tag == "style":
            assert "url(" not in (node.text or "")
        transform = node.attrib.get("transform", "")
        match = re.fullmatch(r"translate\(([-\d.]+)[ ,]+([-\d.]+)\)", transform)
        if match:
            tx += float(match[1])
            ty += float(match[2])
        if tag == "text":
            x = float(node.attrib.get("x", 0)) + tx
            y = float(node.attrib.get("y", 0)) + ty
            size = float(node.attrib["font-size"])
            extent = text_width("".join(node.itertext()), size)
            anchor = node.attrib.get("text-anchor")
            left = x - extent if anchor == "end" else x - extent / 2 if anchor == "middle" else x
            assert left >= -2 and left + extent <= width + 2, (node.text, left, extent, width)
            assert y - size >= -2 and y + size * 0.35 <= height + 2, (node.text, y, height)
        for child in node:
            visit(child, tx, ty)

    visit(root)


def validate_slug(value):
    slug = clean_text(value)
    if not slug or not re.fullmatch(r"[A-Za-z0-9_-]+", slug):
        raise ValueError(f"Invalid asset identifier: {value!r}")
    return slug


def safe_https_url(value):
    parsed = urlparse(clean_text(value))
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError(f"Configured URL must use https: {value!r}")
    return clean_text(value)


def load_profile_config(root=ROOT):
    return json.loads((Path(root) / "data/profile-config.json").read_text(encoding="utf-8-sig"))


def resolve_sections(config, login="nisconder"):
    safe_login = clean_text(login) or "nisconder"
    raw = config.get("sections", {})
    defaults = {
        "online": ("browser/", "网页工具（全在浏览器本地运行）", "", "cobalt"),
        "owned": ("local/", "本机工具与项目", "", "vermilion"),
        "contrib": ("upstream/", "上游修复与协作", "", "cobalt"),
        "colophon": ("telemetry/", "公开统计与近一年活动", "", "vermilion"),
    }
    resolved = {}
    for slug, (idx, title, subtitle, accent) in defaults.items():
        entry = raw.get(slug, {})
        resolved[slug] = {
            "index": clean_text(entry.get("index", idx)),
            "title": clean_text(entry.get("title", title)),
            "subtitle": clean_text(entry.get("subtitle", subtitle).replace("{login}", safe_login)),
            "accent": entry.get("accent", accent) if entry.get("accent") in {"cobalt", "vermilion"} else accent,
        }
    return resolved


def resolve_online_tools(config, profile=None):
    repos = {
        repo["name"].casefold(): repo
        for repo in (profile or {}).get("repositories", [])
        if isinstance(repo, dict) and repo.get("name")
    }
    has_repo_inventory = profile is not None and "repositories" in profile
    tools = []
    seen_ids = set()
    for entry in config.get("onlineTools", []):
        tool_id = validate_slug(entry["id"])
        if tool_id.casefold() in seen_ids:
            raise ValueError(f"Duplicate online tool id: {tool_id!r}")
        seen_ids.add(tool_id.casefold())
        repo_name = clean_text(entry.get("repo"))
        summary = clean_text(entry.get("summary"))
        if repo_name and has_repo_inventory:
            repo = repos.get(repo_name.casefold())
            if not repo or repo.get("isArchived"):
                continue
            original = clean_text(repo.get("description"))
            reviewed = entry.get("descriptionSha256")
            if reviewed and reviewed != hashlib.sha256(original.encode()).hexdigest():
                summary = original or summary
        url = safe_https_url(entry["url"])
        tools.append({
            "id": tool_id,
            "repo": repo_name or None,
            "url": url,
            "title": clean_text(entry.get("title")) or tool_id,
            "summary": summary or "浏览器本地运行工具。",
            "cta": clean_text(entry.get("cta")) or "浏览器打开 ↗",
            "motif": clean_text(entry.get("motif")) or tool_id,
            "flip": bool(entry["flip"]) if "flip" in entry else (len(tools) % 2 == 1),
        })
    return tools
