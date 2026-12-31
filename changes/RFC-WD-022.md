# RFC-WD-022: List PoliceWatch SA on the watch directory

- **Date:** 31 December 2026 (Africa/Johannesburg)
- **Environment:** DEV (branch `chg/wd-restore-policewatch`)
- **Base:** `5a296eebe2fb92f00decc9d6347c68d5a180509e`
- **Change type:** normal change. Merging and publishing require review and approval.

## Purpose

PoliceWatch SA was removed from the directory on 28 December 2026 (RFC-WD-016) because listing it made its institutional police records easier to discover, and those records were considered possibly too revealing. The PoliceWatch SA site remained online. PoliceWatch SA returns to the directory as one of eight listed watch sites.

## Changes

- `sites.json` and `build.py`: restore the PoliceWatch SA entry after CrimeWatch SA, with its public code and site repositories, methodology page and manifest. The tile appears under "All sites" and "Crime and police". The directory count changes from seven to eight watch sites.
- Footer in `build.py`: add a link to the commercial-use terms in COMMERCIAL.md on every page.
- `index.html`, `404.html`, `privacy/index.html`, `llms.txt`, `sitemap.xml` and `data/index.json`: regenerated with `python3 build.py`.
- `README.md`: restore `/policewatch/` to the reserved-path examples.
- `tests/test_groundwork.py` and `tests/test_site.py`: check the listing, count and commercial footer, and check light-mode focus contrast of at least 3:1.
- `STATUS.md` and this record.

## Unchanged

Existing directory entries and their order; the shared privacy section, including its four rendered new-tab links; visitor counters; draft and indexing safeguards; CSS; geographic data and its checksums; other websites. The geographic crosswalk schema keeps its current general description.

## Verification and rollback

Run `python3 build.py`, the full test suite and the geographic checksum check.

Rollback base: `5a296eebe2fb92f00decc9d6347c68d5a180509e`. Close the pull request before merging, or revert the merged commit afterwards with a new commit.
