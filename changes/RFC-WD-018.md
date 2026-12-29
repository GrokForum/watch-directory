# RFC-WD-018: Add licence line to Watch Directory footer

- **Environment**: DEV (branch `style/footer-licence-lines`, draft pull request; merge gated)
- **Rollback SHA**: `d2f9221bfc8e4a3d25e5bab8a31f5730df7c7fbd`

## Goal
Align the Watch Directory footer with the shared Watch network style spec by adding `Software: AGPL-3.0. Data and text: CC BY-SA 4.0.` to every generated HTML page (`index.html`, `privacy/index.html`, `404.html`).

## Exact files changed
- `build.py`: emit `<p>Software: AGPL-3.0. Data and text: CC BY-SA 4.0.</p>` in `footer()`.
- `index.html`, `privacy/index.html`, `404.html`: rebuilt via `python3 build.py`.
- `tests/test_site.py`: assert the licence line is present on all three pages.
- `changes/RFC-WD-018.md`, `STATUS.md`: change record.

## What stays
- `CNAME`, `robots.txt` (`Disallow: /`), `_config.yml`, `sites.json`, `noindex, nofollow`, DRAFT banner, and E&OE retraction notice remain unchanged.

## Rollback
Git revert of the merge commit on `main` restores `d2f9221bfc8e4a3d25e5bab8a31f5730df7c7fbd`.
