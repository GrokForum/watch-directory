# RFC-WD-011 — Directory blurbs: data available per site, 7 December 2026

Environment: DEV (branch `rfc/WD-011-directory-blurbs-7-dec`). Draft pull request.
Not merged. Not published.

Pre-change SHA: `c4568603e9ea0ba3eae850e11d7500caf80153d7` (`origin/main`).

## Goal

Update the watch.grokforum.site hub so each site's blurb states, accurately and
in short, what data that live site holds today (7 December 2026,
Africa/Johannesburg): record counts and kinds, date range or last update, and
what is not covered yet. Facts only, from the live sites or their published
manifests. Each blurb is dated and marked E&OE.

## What changes

- `sites.json`: `generated_from` is reset to the 7 December 2026 check.
  The six `description` fields become short dated snapshots (see "Blurbs and
  sources" below). Status badges, URLs, methodology links, repo lists, intro
  and reserved paths are unchanged.
- `index.html`: rebuilt with `python3 build.py` so the published cards match
  `sites.json`.
- `README.md`: the add-or-change instruction now says a description is a short,
  dated, E&OE snapshot of what the live site holds, not only "one neutral line".
- `STATUS.md` and this RFC.

## What stays

- Indexing stays as it is now: every page keeps `noindex, nofollow`;
  `robots.txt` remains `User-agent: *` / `Disallow: /`. `CNAME` is untouched.
- Licences, CSP, the GoatCounter home-page pixel and badge, the E&OE footer,
  and all five live `/method/` links (CrimeWatch, PublicFunds, MediaWatch,
  PoliticianWatch, TenderWatch) are unchanged.
- `404.html` and `privacy/index.html` are unchanged (rebuilt, byte-identical).
- `_config.yml` still excludes `changes/`, `sites.json`, `tests/`, `STATUS.md`
  and similar repo files from the published Jekyll tree. `changes/` remains in
  the repository.
- No merge and no deploy in this change.

## Blurbs and sources

Checked on 7 December 2026 (Africa/Johannesburg). Times below are as published
by each site (SAST / Africa/Johannesburg).

- **CrimeWatch SA.** Official SAPS Q2 2026/27 (Jul-Sep 2026) figures, last
  checked 3 December 2026, with civil-society counts shown separately;
  18 daily editions, 20 November to 7 December 2026 (44 items); last refreshed
  7 December 2026, 06:00 SAST; expected every weekday.
  Sources: https://crimewatch.grokforum.site/ (home banner and official-quarter
  copy), https://crimewatch.grokforum.site/manifest.json
  (`figures_as_of`, `last_updated`, `data_refreshed_sast`, `data_cadence`),
  https://crimewatch.grokforum.site/daily-sweeps/ and
  https://crimewatch.grokforum.site/assets/sweeps-data.js (`days` length 18,
  item total 44).
- **PublicFunds SA.** 257 current municipalities (plus 35 ceased) and
  49 national departments; FY 2019/20-2025/26, 64.9% of applicable coverage
  complete, with 2024/25 and 2025/26 not yet complete; 9,551 eTenders award
  records from 488 buyers; the Vulekamali / ENE / EPRE / s32 national-budget
  feed (`nt_budget`) failed on 7 December 2026 and last had new data on
  19 October 2026; department payment records (`ppd_payments`,
  awaiting_manual_drop) and Census 2022 population counts are not loaded;
  no confirmed flags published (`flags_confirmed` 0).
  Sources: https://publicfunds.grokforum.site/ (redirects to the dashboard),
  https://publicfunds.grokforum.site/public-data/v1/manifest.json
  (`generated_at_sast` 2026-12-07T03:27:25+02:00, `build.as_of` 2026-12-07,
  `counts`, `coverage`, `sources`, `known_gaps` KE-003, KE-006, KE-009).
- **MediaWatch SA.** Pilot; data date 20 November 2026; site last built
  6 December 2026, 11:03 SAST; scored sample of three outlets (News24,
  Daily Investor, Newsday), 1 May to 20 November 2026; 90 findings shown
  in the scored sample (20 paywalled excluded); 94 shown on the site in
  total; Daily Maverick, GroundUp and The Citizen have a
  locked phase-2 sample (findings shown, scores not); no published refresh
  cadence.
  Sources: https://mediawatch.grokforum.site/ and
  https://mediawatch.grokforum.site/manifest.json (`data_date`,
  `built_at_sast`, `data_window`, `data_cadence` unset, `counts`).
- **PoliticianWatch SA (including the coalitions page).** 269 draft City of
  Johannesburg councillor profiles, seats as in Government Gazette 55741
  (13 November 2026); coalitions and mayoral teams for the eight metros after
  the 4 November 2026 elections, drafted as of 3 December 2026; other
  municipalities and national representatives are not yet profiled; last
  refreshed 5 December 2026, 11:19 SAST; expected weekly on Mondays.
  Sources: https://politicianwatch.grokforum.site/ (home banner: 269 profiles),
  https://politicianwatch.grokforum.site/coalitions/ ("As of 2026-12-03",
  eight metros), https://politicianwatch.grokforum.site/manifest.json
  (`profiles` 269, `data_refreshed_sast` 2026-12-05T11:19:42+02:00,
  `data_cadence` weekly, `coalitions.metros` 8). The blurbs describe the live
  site. A later code merge that has not been deployed is not counted as live.
- **TenderWatch SA.** 291 City of Cape Town award rows from National Treasury
  eTenders, retrieved 19 October 2026; award dates in the live table run from
  20 August 2021 to 7 November 2025; 285 shown, 6 withheld pending a name
  check; City award-register PDFs also retrieved 17 November 2026; data last
  refreshed 19 October 2026, 00:00 SAST; expected weekly on Fridays; other
  buyers are not covered.
  Sources: https://tenderwatch.grokforum.site/ (health line, "Every row
  accounted for" table, awards table) and
  https://tenderwatch.grokforum.site/manifest.json (`rows_total` 291,
  `group_counts`, `retrieved` dates on the register).
- **Watch directory.** A directory of the five watch sites and their public
  repositories, with this 7 December 2026 snapshot; this directory has no
  methodology page of its own (RFC-WD-001).
  Source: this repository and https://watch.grokforum.site/.

## Success

- `python3 -m unittest discover -s tests -v` passes.
- `index.html` matches a fresh `python3 build.py` run and stays in sync with
  `sites.json`.
- `noindex, nofollow` and `robots.txt` `Disallow: /` still hold.
- Each published blurb matches the live-site facts listed above.

## Rollback

`git revert` of the RFC commit, or drop the branch. After a merge, revert the
squash or merge commit and republish the reverted tree. Git is the rollback.
Rollback base: `c4568603e9ea0ba3eae850e11d7500caf80153d7`.

## Seen, not touched

- https://watch.grokforum.site/method/ returns HTTP 404 (confirmed 7 December
  2026). This directory has no methodology page of its own. The hub page does
  not link to `/method/`; each card's Methodology link, and the E&OE footer's
  "Published methodology" links, point at the five live site method pages,
  which returned HTTP 200. Not fixed in this change.
- `sites.json` itself is excluded from the published Jekyll site by
  `_config.yml`, so https://watch.grokforum.site/sites.json also returns 404.
  Existing behaviour.
- Open draft pull requests for RFC-WD-009 and RFC-WD-010 are left alone. This
  change is numbered RFC-WD-011 because those numbers are already taken.
- The STATUS row for RFC-WD-008 still says PENDING REVIEW after that RFC was
  merged. Not corrected here.
- Site status badges, repo lists (including PublicFunds listing only
  publicfunds-site) and reserved paths are unchanged.
- No health-line, source-feed or coverage defects on the watch sites are
  fixed here. The PublicFunds `nt_budget` failure and TenderWatch's
  19 October 2026 refresh are described only because they are part of what
  those live sites hold today.

## Result

PENDING REVIEW. Not a merge or publish GO.
