# Minimal profile SVG assets

The profile uses three borderless, transparent-background SVG modules rendered in
desktop (`960px` wide) and mobile (`420px` wide) layouts, for both light and dark
GitHub themes (`masthead`, `stats`, `activity`).

- All SVGs are self-contained with zero `<script>`, `<foreignObject>`, remote
  fonts, or external images.
- `masthead` sets the typographic header with a small geometric seal and single
  vermilion accent (`#cf4a38` light / `#f06a56` dark).
- `stats` displays public repository count, owned non-Fork Stars/Forks, and
  follower count with update date.
- `activity` renders a circular dot-matrix contribution calendar from saved
  GitHub GraphQL data (`53` weeks on desktop, `26` weeks on mobile).
- Project listings and verified upstream PR links are rendered directly as clean
  Markdown inside `<!-- BEGIN:projects -->` by `scripts/update_profile.py`.

Regenerate using Python's standard library:

```sh
python scripts/fetch_github_data.py
python scripts/update_profile.py
```

The earlier `profile-wide.svg` and `profile-compact.svg` remain as legacy assets.
