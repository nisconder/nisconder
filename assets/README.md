# Profile artwork

The generator draws all artwork with Python's standard library. The published
README uses native HTML links for the tools, repositories and pull requests.
Names, descriptions and link targets remain available when images fail to load.

- `traces` combines a custom lowercase wordmark with one line per week of the
  GitHub contribution calendar. Brighter lines and larger end contacts indicate
  more activity. Weeks tied for the highest positive count appear in copper.
- `pin-web`, `pin-repo` and `pin-up` are schematic symbols for individual items.
  Choose a symbol in `data/profile-config.json`. Unmapped projects use a bus.
  Wide layouts add the repository language and push date or latest verified
  PR merge date. Compact layouts leave the text links room to wrap.
- `section` labels show the same dates and verified merge counts as the README
  alternative text. The counts cover the displayed projects.
- `activity` plots the same weekly counts from left to right on a linear scale.
  Both layouts use the full reporting period, including partial weeks.

The SVGs are static and self-contained. The generator builds light and dark
versions for both layouts, checks the SVG structure and refreshes the content
hashes in the README. The two historical `profile-*.svg` files are unreferenced.

Run the following commands from the repository root to rebuild from the local
snapshots. See [the data guide](../data/) for live refreshes.

```sh
python scripts/update_profile.py
python -m unittest discover -s test
```
