# RFC-WD-014 — List PoliceWatch SA and bring the dataset catalogue up to date

**Status:** DRAFT — DEV implementation on branch `rfc/WD-014-policewatch-and-catalogue`. Merge and publish remain gated on two reviews and the owner's explicit GO.
**Environment:** DEV.
**Pre-change SHA (rollback base):** `5174759ec5e18638d671f523521a4ebffddc5503` (`origin/main`, RFC-WD-013).
**Date:** 20 Dec 2026 (Africa/Johannesburg).
**Repo:** https://github.com/GrokForum/watch-directory (PUBLIC).
**Request:** owner request of 20 Dec 2026 to make sure the watch front page is current.

## Why

PoliceWatch SA is live at https://policewatch.grokforum.site/ (custom domain, HTTPS enforced, DRAFT, not indexed), with `/sitemap.xml`, `/llms.txt`, `/manifest.json` and `/method/` all returning 200. The directory did not list it on the front page, in `llms.txt` or in the dataset catalogue `data/index.json`, and its own card still said "a directory of the five watch sites".

The catalogue from RFC-WD-013 still recorded `manifest_url: null` and `geo_key_status: "planned"` for CrimeWatch SA, PoliticianWatch SA and TenderWatch SA, although each of those sites now serves `/manifest.json` and pins the shared geography key `geo-v1.0.0` (commit `5174759e`, `mdb_vintage` 2021) in its manifest.

The PoliticianWatch SA blurb said "starting with the City of Johannesburg", although the live site now covers the councillors of both the City of Johannesburg and the City of Cape Town.

## What changes

- `sites.json`: adds PoliceWatch SA directly after CrimeWatch SA, following the owner's 19 Dec 2026 direction to put PoliceWatch alongside CrimeWatch. The entry names the two public repositories `policewatch-sa` (code) and `policewatch-site` (site), links the checked methodology page https://policewatch.grokforum.site/method/ (HTTP 200), and uses the status badge "Draft, not indexed". The description is a stable coverage line taken from the site's own summary and ends with the standard freshness pointer and E&OE. The PoliticianWatch SA blurb now names both metros. The directory card says "six watch sites".
- `build.py`: catalogue registry gains a PoliceWatch SA entry (`manifest_url` https://policewatch.grokforum.site/manifest.json, `geo_key_status` "adopted"). CrimeWatch SA, PoliticianWatch SA and TenderWatch SA get their live root `manifest.json` URLs and `geo_key_status` "adopted". The sitemap `lastmod` for `/` moves to 2026-12-20.
- `index.html`, `404.html`, `privacy/index.html`, `llms.txt`, `sitemap.xml`, `data/index.json`: regenerated with `python3 build.py`. The footer methodology list on every page now includes PoliceWatch SA.
- `tests/test_site.py`: PoliceWatch SA added to the checked methodology URLs.
- `tests/test_groundwork.py`: new checks that PoliceWatch SA sits directly after CrimeWatch SA, that every live watch site appears on the front page, in `llms.txt` and in the catalogue, that the catalogue manifest URLs and geography-key statuses match the values verified on 20 Dec 2026, and that no card says "five watch sites".
- `README.md`: the reserved-path example list includes `/policewatch/`.
- `STATUS.md` and this record.

## What stays

- PublicFunds SA stays `geo_key_status: "planned"`: its live public-data manifest does not yet carry the geography-key pin, and the pin is expected with a later nightly export.
- MediaWatch SA stays "Draft (pilot), not indexed" with `geo_key_status: "exempt_optional"`. It serves `/manifest.json` but not `/sitemap.xml` or `/llms.txt`; that is a MediaWatch matter.
- TenderWatch SA keeps "starting with the City of Cape Town": the live register still covers one buyer, the City of Cape Town. The national eTenders pipeline is not published on the live site.
- No transient data: no dates, counts or snapshot wording are added to any blurb or badge (RFC-WD-012 rule).
- Indexing stays off: every page keeps `noindex, nofollow`, `robots.txt` stays `Disallow: /`, and the DRAFT banner stays. `CNAME` is untouched.
- `changes/` stays in the repository and stays excluded from the published site by `_config.yml`.
- No merge and no deploy in this change.

## Rollback

Close the pull request, or revert the merge commit back to `5174759ec5e18638d671f523521a4ebffddc5503`. Nothing live changes until a separate merge GO. No `.bkp` files.
