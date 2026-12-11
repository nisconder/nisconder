# Logic-probe SVG assets

The profile uses three borderless, transparent-background SVG modules rendered in
desktop (`960px` wide) and mobile (`420px` wide) layouts, for both light and dark
GitHub themes (`probe`, `stats`, `activity`).

- All SVGs are self-contained with zero `<script>`, `<foreignObject>`, remote
  fonts, or external images.
- `probe` renders a 4-channel logic-analyzer timing capture (`CH0..CH3`) of
  8086 `PUSH AX` (`AX=1234h`, `SP: FFFEh -> FFFCh`, `[FFFDh]=12h`, `[FFFCh]=34h`)
  using logic cyan (`#56d4dd` dark / `#0969da` light), phosphor green, and trigger
  amber (`#f0883e` dark / `#bc4c00` light), with `prefers-reduced-motion` support.
- `stats` displays channel-indexed telemetry (`CH0..CH3`: public repositories,
  owned non-Fork Stars/Forks, followers) and sync date.
- `activity` renders a 53-week (desktop) / 26-week (mobile) duty-cycle contribution
  matrix from saved GitHub GraphQL data.
- Project listings and verified upstream PR links are rendered directly as clean
  Markdown inside `<!-- BEGIN:projects -->` by `scripts/update_profile.py`.

Regenerate using Python's standard library:

```sh
python scripts/fetch_github_data.py
python scripts/update_profile.py
```

The earlier `profile-wide.svg` and `profile-compact.svg` remain as legacy assets.
