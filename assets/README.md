# Abstract Emergence SVG assets

The profile uses three coordinated SVG modules rendered in desktop (`1000px` wide)
and mobile (`440px` wide) layouts, for both light and dark GitHub themes
(`emergence`, `stats`, `activity`).

- All SVGs are self-contained with zero `<script>`, `<foreignObject>`, remote
  fonts, or external images, and respect `prefers-reduced-motion: reduce`.
- `emergence` renders an abstract composition in cotton paper / obsidian void,
  carbon monolith, Klein cobalt (`#1b46e6` light / `#2e5bff` dark), and
  vermilion (`#e63a2a` light / `#ff4a3a` dark) with overprint strata and
  split-register typography (`nisconder`). Mobile uses a portrait composition.
- `stats` displays public repositories, owned non-Fork Stars/Forks, followers,
  and the snapshot date.
- `activity` renders a 53-week (desktop) / 26-week (mobile) dot matrix in the
  same cobalt-to-vermilion chromatic scale from saved GitHub GraphQL data.
- Curated project listings and verified upstream PR links are rendered directly
  as Markdown inside `<!-- BEGIN:projects -->` by `scripts/update_profile.py`.

Regenerate using Python's standard library:

```sh
python scripts/fetch_github_data.py
python scripts/update_profile.py
```

The earlier `profile-wide.svg` and `profile-compact.svg` remain as legacy assets.
