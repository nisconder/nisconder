# Full-page Emergence SVG assets

The entire profile shares a single "Emergence" (显影) visual language across
cotton paper / obsidian void, carbon monolith, Klein cobalt (`#1b46e6` light /
`#2e5bff` dark), and vermilion (`#e63a2a` light / `#ff4a3a` dark):

- `emergence`: top abstract poster composition with modulated halftone field,
  overprint strata, and diagonal split-mask `nisconder` typography (portrait
  composition on mobile).
- `band-{online,owned,contrib,colophon}`: borderless index dividers (`01`–`04`).
- `online-{8086,xray,receipt}`: alternating left/right editorial triptych for
  browser-local tools, each with its own abstract Emergence graphic.
- `projects/*`: borderless progressive Emergence strips (`01`–`04`) for owned
  tools, and dual-plane interlocking overprint strips (`projects/upstream/*`) for
  verified upstream contributions.
- `stats` & `activity`: Swiss colophon telemetry and cobalt-to-vermilion dot
  matrix anchored by a closing overprint horizon.

All SVGs are self-contained (`<script>`/`<foreignObject>`/`<image>` forbidden)
with desktop (`1000px`) and mobile (`440px`) variants in light and dark themes.

Regenerate using Python's standard library:

```sh
python scripts/fetch_github_data.py
python scripts/update_profile.py
```

The earlier `profile-wide.svg` and `profile-compact.svg` remain as legacy assets.
