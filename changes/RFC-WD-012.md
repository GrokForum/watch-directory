# RFC-WD-012 — Directory blurbs carry no transient data

Environment: DEV (branch `chg/WD-012-no-transient-data`). Draft pull request.
Not merged. Not published.

Pre-change SHA: `ba25a6d` (`origin/main`, RFC-WD-011).

## Goal

The watch.grokforum.site directory should either carry no transient data or be
updated whenever a watch site updates. This change takes the first route: the
directory lists each site with a stable one-line description of what it covers
and its link, and leaves freshness to each site's own last-updated line. The
directory then cannot go stale when a watch site is refreshed.

## What changes

- `sites.json`:
  - `generated_from` no longer names a check date; it states the stable-list rule.
  - All six `description` fields become stable descriptions with no dates,
    edition counts, record counts, "as of" or snapshot wording. Each watch-site
    blurb ends with "See the last-updated line on the site for freshness. E&OE."
  - PoliticianWatch SA: the status badge drops its profile count ("Draft, not
    indexed"). A new optional `related_pages` entry links CoalitionWatch at
    https://politicianwatch.grokforum.site/coalitions/.
- `build.py`: renders the optional `related_pages` list as an "Also:" line on
  the card. Cards without it are unchanged.
- `index.html`: rebuilt with `python3 build.py`.
- `README.md`: the description guidance now says a description is a short,
  stable line with no dates, counts or snapshot.
- `tests/test_site.py`: new `NoTransientData` checks fail when a calendar date,
  ISO date, financial-year stamp, percentage, snapshot wording ("as of",
  "snapshot", "data date", "last refreshed/updated/checked/built", "up to") or a
  record/edition count appears in `generated_from`, the intro, any description
  or any status badge, or in the visible text of the index cards. Checked
  against the pre-change `sites.json`: the checks fail there, as intended.
- `STATUS.md` and this RFC.

## What stays

- All six entries stay listed: CrimeWatch SA, PublicFunds SA, MediaWatch SA,
  PoliticianWatch SA (with CoalitionWatch), TenderWatch SA and the Watch
  directory itself. URLs, methodology links and repo lists are unchanged.
- Indexing stays off: every page keeps `noindex, nofollow`; `robots.txt` remains
  `User-agent: *` / `Disallow: /`. `CNAME` is untouched.
- Licences, CSP, the GoatCounter home-page pixel and badge, the E&OE footer,
  `404.html` and `privacy/index.html` are unchanged (rebuilt, byte-identical).
- `changes/` stays in the repository and stays excluded from the published
  Jekyll tree by `_config.yml`.
- Earlier change records, including RFC-WD-011, are kept as history.
- No merge and no deploy in this change.

## Rollback

Revert this change with a forward commit, or restore the pre-change SHA above.
Nothing live changes until a separate merge and deploy GO.
