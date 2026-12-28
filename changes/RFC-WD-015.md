# RFC-WD-015 — List DIRCO Watch SA

**Status:** DRAFT — DEV implementation on branch `rfc/WD-015-dircowatch`. Merge and publish remain gated on two reviews and the owner's explicit GO.
**Environment:** DEV.
**Pre-change SHA (rollback base):** `0222ccf58c718fc3cfd965bed4eb7913f7721900` (`origin/main`, RFC-WD-014).
**Date:** 28 Dec 2026 (Africa/Johannesburg).
**Repo:** https://github.com/GrokForum/watch-directory (PUBLIC).
**Request:** owner GO DW-ALL (28 Dec 2026), decision DW-6: list DIRCO Watch SA on `watch.grokforum.site` after Wave 1 passes review. Wave 1 passed both reviews and was merged to `GrokForum/dircowatch-sa` `main` as `89b737d5c738ab4b5988d68b0e12df9217c7f773`.

## Why

DIRCO Watch SA Wave 1 is published as a DRAFT on GitHub Pages from `GrokForum/dircowatch-site` `main` (`a016a142c9b72ddf646db1e8f488cc9a95f95c93`). The directory did not list it on the front page, in `llms.txt` or in the dataset catalogue `data/index.json`, and its own card said "a directory of the six watch sites".

## What changes

- `sites.json`: adds DIRCO Watch SA directly after PoliceWatch SA. The entry names the two public repositories `dircowatch-sa` (code) and `dircowatch-site` (site), links the methodology page https://dircowatch.grokforum.site/method/, uses the status badge "Draft, not indexed", and reserves the path `/dircowatch/`. The description is a stable coverage line taken from the site's own summary and ends with the standard freshness pointer and E&OE. The directory card says "seven watch sites".
- `build.py`: catalogue registry gains a DIRCO Watch SA entry (`manifest_url` https://dircowatch.grokforum.site/manifest.json, `geo_key_status` "planned", because the DIRCO Watch manifest does not pin the shared geography key). The sitemap `lastmod` for `/` moves to 2026-12-28.
- `index.html`, `404.html`, `privacy/index.html`, `llms.txt`, `sitemap.xml`, `data/index.json`: regenerated with `python3 build.py`. The footer methodology list on every page now includes DIRCO Watch SA.
- `tests/test_site.py`: DIRCO Watch SA added to the checked methodology URLs.
- `tests/test_groundwork.py`: DIRCO Watch SA added to the list of sites that must appear on the front page, in `llms.txt` and in the catalogue, and to the expected catalogue manifest URLs and geography-key statuses; a new check fails if DIRCO Watch SA is missing or the directory card does not say "seven watch sites".
- `README.md`: the reserved-path example list includes `/dircowatch/`.
- `STATUS.md` and this record.

## Custom domain dependency

On 28 Dec 2026 public DNS for `dircowatch.grokforum.site` is a CNAME to `grokforum.site` (the domain's default wildcard record, address 169.239.218.69), which serves the registrar's default page, not GitHub Pages. The other watch subdomains, for example `policewatch.grokforum.site`, are CNAMEs to `grokforum.github.io`. Requested directly from the GitHub Pages servers, the DIRCO Watch SA pages return HTTP 200 with the DRAFT guards.

**Merge-order dependency:** merge or publish this change only after `dircowatch.grokforum.site` has its own DNS record pointing to `grokforum.github.io`, and https://dircowatch.grokforum.site/, https://dircowatch.grokforum.site/method/ and https://dircowatch.grokforum.site/manifest.json return 200 from GitHub Pages over HTTPS. The DNS record is outside this repository.

## What stays

- Existing entries, order and blurbs are unchanged.
- No transient data: no dates, counts or snapshot wording are added to any blurb or badge (RFC-WD-012 rule).
- Indexing stays off: every page keeps `noindex, nofollow`, `robots.txt` stays `Disallow: /`, and the DRAFT banner stays. `CNAME` is untouched.
- `changes/` stays in the repository and stays excluded from the published site by `_config.yml`.
- No merge and no deploy in this change.

## Rollback

Close the pull request, or revert the merge commit back to `0222ccf58c718fc3cfd965bed4eb7913f7721900`. Nothing live changes until a separate merge GO. No `.bkp` files.
