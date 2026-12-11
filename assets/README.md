# Compact Emergence SVG assets

The entire profile shares a single "Emergence" (显影) visual system while keeping
all names, summaries, counts, and navigation links in native searchable Markdown/HTML:

- `emergence`: compact monograph masthead (`1000x184` desktop, `440x168` mobile)
  with modulated halftone field, Klein cobalt disc, carbon monolith cut,
  vermilion overprint slash, and split-mask typography.
- `rule-{online,owned,contrib,colophon}`: lightweight progressive Emergence
  horizon dividers (`1000x16` desktop, `440x12` mobile) carried beneath section
  headings below the fold.
- `glyph-{tool,owned,contrib}`: micro `20x14` reusable Emergence specimen marks
  inline with list entries (`alt=""`, browser-cached once per role).
- `activity`: compact cobalt-to-vermilion dot matrix anchored by a closing
  overprint horizon (paired with searchable native telemetry counts).

All SVGs are self-contained (`<script>`/`<foreignObject>`/`<image>` forbidden)
with desktop (`1000px`) and mobile (`440px`) variants in light and dark themes.

Regenerate using Python's standard library:

```sh
python scripts/fetch_github_data.py
python scripts/update_profile.py
```

The earlier `profile-wide.svg` and `profile-compact.svg` remain as legacy assets.
