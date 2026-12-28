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

- `sites.json`: adds DIRCO Watch SA directly after CrimeWatch SA. The entry names the two public repositories `dircowatch-sa` (code) and `dircowatch-site` (site), links the methodology page https://dircowatch.grokforum.site/method/, uses the status badge "Draft, not indexed", and reserves the path `/dircowatch/`. The description is a stable coverage line taken from the site's own summary and ends with the standard freshness pointer and E&OE. The directory card says "six watch sites" (PoliceWatch SA is no longer listed, RFC-WD-016).
- `build.py`: catalogue registry gains a DIRCO Watch SA entry (`manifest_url` https://dircowatch.grokforum.site/manifest.json, `geo_key_status` "exempt_optional", because DIRCO Watch SA holds national and foreign-affairs records with no South African province or municipality keys, as for MediaWatch SA). The sitemap `lastmod` for `/` moves to 2026-12-28.
- `index.html`, `404.html`, `privacy/index.html`, `llms.txt`, `sitemap.xml`, `data/index.json`: regenerated with `python3 build.py`. The footer methodology list on every page now includes DIRCO Watch SA.
- `tests/test_site.py`: DIRCO Watch SA added to the checked methodology URLs.
- `tests/test_groundwork.py`: DIRCO Watch SA added to the list of sites that must appear on the front page, in `llms.txt` and in the catalogue, and to the expected catalogue manifest URLs and geography-key statuses; a new check fails if DIRCO Watch SA is missing or the directory card does not say "six watch sites".
- `README.md`: the reserved-path example list includes `/dircowatch/`.
- `STATUS.md` and this record.

## Custom domain dependency

The first version of this record noted that public DNS for `dircowatch.grokforum.site` still resolved through the domain's default wildcard record to the registrar's default page. That is no longer the case. On 28 Dec 2026 `dircowatch.grokforum.site` is a CNAME to `grokforum.github.io`, like the other watch subdomains. Later on 28 Dec 2026 the GitHub Pages certificate for the custom domain was issued and HTTPS was enforced (`GrokForum/dircowatch-site` `6824ec37`).

Re-checked on 28 Dec 2026: https://dircowatch.grokforum.site/, https://dircowatch.grokforum.site/method/ and https://dircowatch.grokforum.site/manifest.json return 200 over HTTPS with a valid Let's Encrypt certificate for `dircowatch.grokforum.site` (through 2027-03-28), and `http://dircowatch.grokforum.site/` returns 301 to HTTPS. The DRAFT guards stay on: `robots.txt` `Disallow: /`, `noindex, nofollow` and the DRAFT banner.

**Merge-order dependency:** the DNS and HTTPS conditions above are met. Merge or publish still needs review and the owner's explicit GO. The pre-directory tidy-up of DIRCO Watch SA (RFC-003 in `GrokForum/dircowatch-sa` and `GrokForum/dircowatch-site`) is in separate draft pull requests.

## Refresh after RFC-WD-016

`main` removed PoliceWatch SA from the directory (RFC-WD-016) and was merged into this branch. The branch content lists six watch sites. This refresh updates the stale wording in this record and in the RFC-WD-015 row of `STATUS.md` ("directly after PoliceWatch SA", "seven watch sites", the old DNS text), and sets the DIRCO Watch SA catalogue `geo_key_status` to `exempt_optional`.

## What stays

- Existing entries, order and blurbs are unchanged.
- No transient data: no dates, counts or snapshot wording are added to any blurb or badge (RFC-WD-012 rule).
- Indexing stays off: every page keeps `noindex, nofollow`, `robots.txt` stays `Disallow: /`, and the DRAFT banner stays. `CNAME` is untouched.
- `changes/` stays in the repository and stays excluded from the published site by `_config.yml`.
- No merge and no deploy in this change.

## Rollback

Close the pull request, or revert the merge commit back to `0222ccf58c718fc3cfd965bed4eb7913f7721900`. Nothing live changes until a separate merge GO. No `.bkp` files.
