# Inspector Workspace SVG assets

The `emergence` masthead and `activity` matrix share an engineering inspector
frame matching GitHub's light (`#ffffff` / `#f6f8fa` / `#d0d7de`) and dark
(`#0d1117` / `#161b22` / `#30363d`) surfaces:

- `emergence`: split-pane inspector frame (`1000x212` desktop, `440x206`
  mobile) combining a latent-to-exposed grain plate on one side with dynamic
  profile telemetry on the other.
- `activity`: matching `activity.log` matrix (`1000x168` desktop, `440x154`
  mobile) using the same slate, cobalt, and vermilion peak scale.

All SVGs are self-contained (`<script>`/`<foreignObject>`/`<image>` forbidden)
with desktop (`1000px`) and mobile (`440px`) variants in light and dark themes.

Regenerate using Python's standard library:

```sh
python scripts/fetch_github_data.py
python scripts/update_profile.py
```

The earlier `profile-wide.svg` and `profile-compact.svg` remain as legacy assets.
