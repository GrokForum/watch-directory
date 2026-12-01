# RFC-WD-002 — Dead landing link, PublicFunds repo names, sync test

Environment: DEV (local branch `dev/wd-bau-404-and-sync-test`). Not published.

Pre-change SHA: `883c2bf681c1f327195bc0f1554f9b9d18d2a133` (`origin/main`).

## Goal

Three small BAU fixes on the Watch directory, without changing indexing or licence text.

## What changes

- `build.py`: the DRAFT banner and footer no longer link to `https://grokforum.site/`.
  A `curl -I` check on 1 December 2026 (Africa/Johannesburg) returned HTTP 404 for
  both `https://grokforum.site/` and `https://www.grokforum.site/`. No live landing
  URL exists, so the attribution is kept as plain text: "Part of grokforum.site".
- `index.html` and `404.html`: rebuilt from `build.py`.
- `docs/BUILD-HANDOFF.md`: the PublicFunds rows and work-queue item that still
  treated `publicfunds-sa` as the current/future cutover target now name
  `publicfunds-data` and `publicfunds-site`. The archived, private
  `publicfunds-sa` repo remains listed as do-not-use (unmasked history).
- `tests/test_site.py`: a lightweight test checks that `index.html` stays in
  sync with `sites.json` (names, URLs, statuses, descriptions, repo and
  methodology links), that the dead landing href is absent, and that
  `noindex, nofollow` plus `robots.txt` `Disallow: /` stay intact.
- `STATUS.md` and this RFC.

## What stays

- `LICENSE`, `LICENSE-DATA`, and `COMMERCIAL.md` are unchanged (they may still
  mention `https://grokforum.site` as licence attribution text).
- `robots.txt` remains `User-agent: *` / `Disallow: /`.
- Every page keeps `noindex, nofollow`, the visible DRAFT banner, the E&OE
  notice, and all five `/method/` links.
- `CNAME`, `sitemap.xml`, CSP, `sites.json` content, and the site list are
  unchanged.

## Success

- `python3 -m unittest discover -s tests -v` passes.
- `curl -I https://grokforum.site/` is HTTP 404, and no generated page has
  `href="https://grokforum.site/"`.
- A mutation that drifts `index.html` from `sites.json`, drops `noindex`, or
  drops `Disallow: /` makes the new test fail.

## Rollback

`git revert` of the RFC commit, or drop the branch. After a merge, revert the
squash or merge commit and republish the reverted tree. Git is the rollback.
Rollback base: `883c2bf681c1f327195bc0f1554f9b9d18d2a133`.
