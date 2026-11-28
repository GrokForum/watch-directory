# RFC-WD-001 — E&OE notice on the Watch directory

Environment: DEV (local branch `rfc/wd-eoe-notice`). Not published.

Pre-change SHA: `0549c45ca214fc7b37c5f71fdd4d4e783f31d90e` (`origin/main`).

## Goal

Put a short E&OE / corrections notice on every Watch directory page, and link
each listed site's methodology page where a live page already exists. The
owner's instruction (28 November 2026) is that findings on the watch sites
are E&OE, subject to the source data, that methodology is published, and that
confirmed errors reported to the role contact will be retracted. The notice
belongs on each watch site, including this portal.

## What changes

- `build.py`: every page footer, including the 404 page, carries the notice
  (visible text: "E&OE. Findings on the Watch sites are subject to the source
  data, and each site publishes its methodology. Report errors to
  privacy@grokforum.site; confirmed errors will be retracted."). E&OE is marked
  up with `<abbr title="Errors and omissions excepted">`. The role contact is
  a `mailto:` link. After the notice, the footer lists "Published
  methodology" links taken from `sites.json`.
- `sites.json`: a `methodology_url` field on CrimeWatch SA, MediaWatch SA and
  TenderWatch SA only, each checked live with curl on 28 November 2026
  (Africa/Johannesburg), HTTP 200, real methodology pages:
  - CrimeWatch SA: https://crimewatch.grokforum.site/method/
  - MediaWatch SA: https://mediawatch.grokforum.site/method/
  - TenderWatch SA: https://tenderwatch.grokforum.site/method/
  The index card for those three sites also gets a "Methodology" link.
- `index.html` and `404.html`: rebuilt from `build.py`.
- `assets/site.css`: modest styles for the notice and the card link.
- `tests/test_site.py`: every committed HTML page must contain the notice,
  the three checked methodology hrefs, `noindex, nofollow` and a visible
  DRAFT marker; `robots.txt` must still be `Disallow: /`; committed HTML must
  match `build.py`.
- `_config.yml`: exclude `changes/`, `tests/` and `STATUS.md` from the
  published Jekyll site.
- `README.md`: notes the notice and that a `methodology_url` may be added
  only after a live page has been checked.
- `STATUS.md` and this RFC (this repo had no change-record files yet).

## What stays

- `robots.txt` remains `User-agent: *` / `Disallow: /`.
- Every page keeps `noindex, nofollow` and the DRAFT banner.
- `CNAME`, `sitemap.xml`, CSP, and the existing site list (names, status
  badges, repo links, descriptions) are unchanged.
- No new site pages. No methodology page is invented for this directory.

## Live methodology check (curl, 28 November 2026, Africa/Johannesburg)

| Site | Methodology URL | Result |
|---|---|---|
| CrimeWatch SA | https://crimewatch.grokforum.site/method/ | 200, "Method and sources" |
| MediaWatch SA | https://mediawatch.grokforum.site/method/ | 200, "Method" |
| TenderWatch SA | https://tenderwatch.grokforum.site/method/ | 200, "Sources and method" |
| PublicFunds SA | none | Home, privacy and dashboard have no methodology page. The dashboard has a `#/sources` hash route, which is not a standalone methodology page and was not linked as one. |
| PoliticianWatch SA | none | Live site publishes home, privacy, 404 and profiles only. |
| Watch directory | none | This portal has no methodology page of its own. |

## Success

- `python3 -m unittest discover -s tests -v` passes.
- Every built `*.html` page contains the notice and the three checked hrefs.
- A mutation that drops the notice or a methodology href makes the test fail.
- `robots.txt` and the noindex meta are unchanged.

## Rollback

`git revert` of the RFC commit, or drop the branch. After a merge, revert the
merge (or squash) commit and republish the reverted tree. Git is the rollback.
Rollback base: `0549c45ca214fc7b37c5f71fdd4d4e783f31d90e`.

## Seen, not touched

- PublicFunds and PoliticianWatch have no live methodology page yet; no URL
  was invented for them. A later change can add a `methodology_url` once a
  page exists and has been checked live.
- Indexing policy, GoatCounter, and the Watch-network back-link on the other
  sites are out of scope.
