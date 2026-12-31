# Automatic profile data

The [update workflow](https://github.com/nisconder/nisconder/actions/workflows/update-profile.yml)
reads public GitHub data every six hours, at 02:17, 08:17, 14:17 and 20:17 in
Asia/Shanghai. GitHub may delay scheduled jobs. It also supports **Run workflow**
and runs when its scripts or tests change.

- `github-profile.json`: public owner repositories, descriptions, primary
  languages, Stars, Forks, push dates, pinned repositories and follower counts.
  The profile repository's own push date is omitted from comparisons so generated
  commits do not cause a new update by themselves.
- `contributedRepositories` contains public upstream repositories with verified
  merged PRs authored by this user. Search only discovers candidates: every PR is
  checked again through the PR API for its author, merged state and target repo.
  Bot-authored PRs, private targets, unmerged PRs and duplicate PRs are excluded.
  The scan checks at most 300 recent search candidates and 20 valid upstream
  repositories; `contributionSearch` records these limits and any truncation.
  The contribution heading counts verified merges for the displayed projects.
  Each PR number links directly to the checked upstream record.
- `contributions.json`: GitHub's daily contribution counts and levels for a
  rolling year, with the API's actual `periodStart` and `periodEnd`. Calendar days
  follow GitHub's API; the refresh date uses Asia/Shanghai. No repository names
  or private contribution details are stored in this calendar.
- `projects[]` follows `featured-projects.json`: a curated mix of useful owned
  tools and verified upstream work.
  Every selection must still pass eligibility checks on each refresh. If an
  entry is removed or archived, or no longer has public contribution evidence,
  it is replaced using eligible pinned/recent repositories. Owned Forks and the
  profile repository are excluded, as are tools already listed with a demo.
  Dates use Asia/Shanghai. Personal projects show the most recent push.
  Upstream projects show the latest verified merge by the profile owner.

The public repository count includes Forks. Aggregate Stars and Forks count the
user's own **non-Fork public repositories**, including archived repositories
and this profile repository. Individual repository links have their own counts
in the title attribute.

The workflow uses its built-in, short-lived `GITHUB_TOKEN`, without a personal
access token or external rendering service. Invalid or failed API responses
stop the job; previously published data and images remain available. Generated
commits only include data, SVG assets and the bounded README sections. Unchanged
results produce no commit, and the workflow never force-pushes.

Run the same pipeline locally with Python 3.13+ and an authenticated GitHub CLI.

```sh
python scripts/fetch_github_data.py --user nisconder
python scripts/update_profile.py
python -m unittest discover -s test
```

Only edit README prose outside `BEGIN` / `END` markers. Marked sections and local
SVG image versions are generated. The version is a content hash so changed
images get a new URL without changing URLs for unchanged assets.

Run `python -m unittest discover -s test -p test_generated_profile.py` for an
offline lint check. It renders a temporary copy from local snapshots, then
compares README, project selection and SVGs without changing the checkout.
Run `python scripts/update_profile.py` and review the diff to refresh them.
The full test suite includes this check. The refresh workflow runs it **after**
rendering, so run it locally before committing to catch manual edits.

`project-display.json` holds reviewed Chinese titles and summaries for known
projects. A summary is used only while its `descriptionSha256` matches the
current normalized GitHub description. A changed description automatically
falls back to that new text; new repositories require no configuration. Editing
this presentation file also triggers a regeneration.

`featured-projects.json` uses canonical `owner/repository` identities. Editing
the featured list triggers regeneration too. A contributed repository never
becomes eligible merely because its name was added to that list.

`profile-config.json` holds the tagline, site links, section captions, browser
tools, circuit symbols, additional repository preferences and footer copy.
The placeholders `{date}` and `{merged}` use the selected projects. Browser tools
linked to missing or archived repositories disappear automatically. A changed
description takes precedence over the reviewed summary. The generator computes
language frequency from active repositories and excludes demos and featured
projects when selecting further links. Changes to this file trigger a refresh.
