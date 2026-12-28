# RFC-WD-017: list LawWatch SA on the watch directory

- **Status:** DRAFT. DEV implementation on branch `rfc/WD-017-lawwatch`. Merge and publish remain gated on review and the owner's explicit GO.
- **Environment:** DEV.
- **Pre-change SHA (rollback base):** `b3b1d9d10765c13d53f153c9ee0b22f4777659a1` (`origin/main`, RFC-WD-016).
- **Date:** 28 Dec 2026 (Africa/Johannesburg).
- **Repo:** https://github.com/GrokForum/watch-directory (PUBLIC).
- **Request:** owner direction of 28 Dec 2026 to continue with the roadmap, including listing LawWatch SA on watch.grokforum.site after its pre-directory tidy-up.

## Goal

Add LawWatch SA (`lawwatch.grokforum.site`) to the watch directory, the `llms.txt` list, the footer methodology list and the dataset catalogue.

## What changes

- `sites.json`: adds the LawWatch SA entry after CrimeWatch SA, with its code and site repositories (`lawwatch-sa`, `lawwatch-site`), methodology URL, status badge "Draft, not indexed" and reserved path `/lawwatch/`. The blurb is stable and ends with the freshness pointer and "E&OE". The directory card changes from "a directory of the five watch sites" to "a directory of the six watch sites".
- `build.py`: the catalogue registry `SITE_DATASETS` gains a LawWatch SA entry (`manifest_url` https://lawwatch.grokforum.site/manifest.json, `geo_key_status` "exempt_optional", because LawWatch SA records national statutes only and the geography key does not apply).
- `index.html`, `404.html`, `privacy/index.html`, `llms.txt`, `data/index.json`: regenerated with `python3 build.py`. The footer methodology list on every page now includes LawWatch SA.
- `tests/test_site.py`: LawWatch SA added to the checked methodology URLs.
- `tests/test_groundwork.py`: LawWatch SA added to the list of sites that must appear on the front page, in `llms.txt` and in the catalogue, and to the expected catalogue manifest URLs and geography-key statuses. The card check now requires "six watch sites" and rejects "five watch sites" and "seven watch sites". A new check confirms the LawWatch SA catalogue entry, its URL, `geo_key_status` "exempt_optional" and `indexable` false.
- `README.md`: the reserved-path example list includes `/lawwatch/`.
- `STATUS.md` and this record.

## Dependencies

- The LawWatch SA pre-directory tidy-up is in draft pull requests on `GrokForum/lawwatch-sa` (branch `rfc/003-pre-directory-tidy-up`) and `GrokForum/lawwatch-site` (branch `rfc/003-site-tidy-up`). On 28 Dec 2026, https://lawwatch.grokforum.site/, https://lawwatch.grokforum.site/method/ and https://lawwatch.grokforum.site/manifest.json return HTTP 200 over HTTPS.
- This branch starts from `main` and is independent of the open draft pull request for RFC-WD-015 (DIRCO Watch SA listing). If one of the two merges first, the other needs a forward-only merge of `main` that keeps both listings and sets the card count to the number of listed watch sites (seven if both are listed).

## What stays

- Existing entries, order and blurbs are unchanged. The removed watch site stays unlisted.
- No transient data: no dates, counts or snapshot wording are added to any blurb or badge (RFC-WD-012 rule).
- Indexing stays off: every page keeps `noindex, nofollow`, `robots.txt` stays `Disallow: /`, and the DRAFT banner stays. `CNAME` is untouched.
- `data/v1/geo/` and its checksums are unchanged.
- `changes/` stays in the repository and stays excluded from the published site by `_config.yml`.
- No merge and no deploy in this change.

## Success

`python3 build.py` regenerates the pages without further change, `python3 -m pytest -q` passes, and review_kit and gitleaks are clean.

## Rollback

Close the pull request, or revert the merge commit back to `b3b1d9d10765c13d53f153c9ee0b22f4777659a1`. Nothing live changes until a separate merge GO. No `.bkp` files.
