# Archival Emergence SVG assets

Restrained darkroom-inspired SVGs pairing uncoated paper / graphite tone, a
latent-to-developed exposure split, and a hairline registration mark:

- `emergence`: quiet monograph masthead (`1000x146` desktop, `440x126` mobile)
  where stippled latent grain develops into a matte carbon plate crossed by a
  single registration hairline.
- `activity`: matching contribution exposure matrix (`1000x160` desktop,
  `440x146` mobile) in the same stone, Prussian cobalt, and seal-vermilion
  scale.

All SVGs are self-contained (`<script>`/`<foreignObject>`/`<image>` forbidden)
with desktop (`1000px`) and mobile (`440px`) variants in light and dark themes.

Regenerate using Python's standard library:

```sh
python scripts/fetch_github_data.py
python scripts/update_profile.py
```

The earlier `profile-wide.svg` and `profile-compact.svg` remain as legacy assets.
