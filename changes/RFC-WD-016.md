# RFC-WD-016 — Remove PoliceWatch SA from the watch directory

**Status:** DRAFT — DEV implementation on branch `rfc/WD-016-remove-policewatch`. Merge and publish remain gated on review and the owner's explicit GO.
**Environment:** DEV.
**Pre-change SHA (rollback base):** `0222ccf58c718fc3cfd965bed4eb7913f7721900` (`origin/main`, RFC-WD-014).
**Date:** 28 Dec 2026 (Africa/Johannesburg).
**Repo:** https://github.com/GrokForum/watch-directory (PUBLIC).
**Request:** owner request of 28 Dec 2026 to remove PoliceWatch SA from watch.grokforum.site.

## Why

The owner asked for PoliceWatch SA to be removed from the watch directory at watch.grokforum.site. This change removes its listing only. The PoliceWatch SA repositories and the PoliceWatch SA site itself are not changed by this record.

## What changes

- `sites.json`: removes the PoliceWatch SA entry. The directory card now says "a directory of the five watch sites".
- `build.py`: removes the PoliceWatch SA entry from the catalogue registry `SITE_DATASETS`. The sitemap `lastmod` for `/` moves to 2026-12-28.
- `index.html`, `404.html`, `privacy/index.html`, `llms.txt`, `sitemap.xml`, `data/index.json`: regenerated with `python3 build.py`. The PoliceWatch SA card, its `llms.txt` line, its catalogue entry, and its link in the footer methodology list on every page are gone.
- `data/v1/geo/sa_geo_saps_crosswalk.schema.json`: this published file described the schema as "shared by CrimeWatch SA and PoliceWatch SA". The description now reads "Canonical schema contract for mapping SAPS police stations to (mdb_code, mdb_vintage). ..." The generator `geo-src/build_geo.py` is updated to match, and the schema's byte count and SHA-256 in `data/v1/geo/manifest.json` and `data/v1/geo/checksums.sha256` (plus the manifest's own checksum) are refreshed.
- `tests/test_site.py`: PoliceWatch SA removed from the checked methodology URLs.
- `tests/test_groundwork.py`: PoliceWatch SA removed from the listed watch sites and from the expected catalogue endpoints. The check that PoliceWatch SA sat beside CrimeWatch SA is replaced by a check that the removed site is not named in any published file (the pages, `llms.txt`, `sitemap.xml`, `robots.txt`, `data/index.json` and `data/v1/`). The card check now requires "five watch sites" and rejects "six watch sites".
- `README.md`: `/policewatch/` removed from the reserved-path example list.
- `STATUS.md` and this record.

## What stays

- Earlier change records in `changes/` and earlier `STATUS.md` rows are kept as history, including RFC-WD-014, which recorded the listing.
- The PoliceWatch SA repositories and site are untouched.
- The other five listed entries (CrimeWatch SA, PublicFunds SA, MediaWatch SA, PoliticianWatch SA, TenderWatch SA) and the directory card are otherwise unchanged. No transient data is added to any blurb or badge (RFC-WD-012 rule).
- Indexing stays off: every page keeps `noindex, nofollow`, `robots.txt` stays `Disallow: /`, and the DRAFT banner stays. `CNAME` is untouched.
- `changes/` stays in the repository and stays excluded from the published site by `_config.yml`.
- Open draft pull request for RFC-WD-015 (DIRCO Watch SA listing) is based on the current listing and will need to be rebased on this change if both are merged; its card wording ("seven watch sites") would also need revisiting.
- No merge and no deploy in this change.

## Rollback

Close the pull request, or revert the merge commit back to `0222ccf58c718fc3cfd965bed4eb7913f7721900`. Nothing live changes until a separate merge GO. No `.bkp` files.
