# RFC-WD-021: Topic picker on the watch directory and a visitor-counter note

- **Date:** 30 December 2026 (Africa/Johannesburg)
- **Environment:** DEV (branch `rfc/wd-021-directory-picker`)
- **Base:** `origin/main` `95fcb16bbde6edebfd3703e5e6da5b702dcbee42`
- **Change type:** normal change (page design). Merge and publishing need review and approval.

## Purpose

The directory lists every watch site in one long list. This change adds a "What do you want to watch?" picker above the list, so a visitor can show only the sites on one topic. It also adds a short footer note on the home page, "No cookies. We count visits with GoatCounter.", which links to a plain-words explanation on `/privacy/`.

## Files changed

- `build.py`: adds the topic list and the site-to-topic map, renders the picker and topic classes on the home page, adds the footer note on pages that load the counter image, gives the privacy "Traffic counter" heading the anchor `visitor-counter`, and adds an "In plain words" explanation under it.
- `index.html`, `privacy/index.html`, `404.html`: rebuilt with `python3 build.py`.
- `index.html`, `privacy/index.html`: rebuilt with `python3 build.py`. `404.html` is unchanged.
- `tests/test_site.py`: adds checks for the picker, the topic classes, the CSS-only filter, the footer note and the privacy anchor and text.
- `changes/RFC-WD-021.md`, `STATUS.md`: change record.

## Design

- The picker is a group of native radio buttons labelled "All sites", "Money and tenders", "Crime and police", "Politics and government", "Media", "Foreign affairs" and "Law". "All sites" is selected by default.
- Filtering uses CSS `:has()` only. No JavaScript is added, and the Content-Security-Policy is unchanged. With styles off, or in a browser without `:has()`, every card stays visible and the radio buttons appear as a plain list.
- The radio buttons are visually clipped, not removed, so they stay in the tab order. Arrow keys move between topics, and the focused chip shows a 3px outline. The group is exposed to assistive technology with the name "What do you want to watch?".
- Topics follow each listed site's description: Money and tenders: PublicFunds SA, TenderWatch SA. Crime and police: CrimeWatch SA. Politics and government: PoliticianWatch SA. Media: MediaWatch SA. Foreign affairs: DIRCO Watch SA. Law: LawWatch SA. No site is added or removed. The Watch directory card has no topic and shows only under "All sites".
- The footer note appears only on the home page, because on `main` only the home page loads the counter image.

## Shared footer and links to other websites

- Every generated page uses the shared Watch network footer: site context with a link to the privacy notice, the Watch network link, both software and content licences, and the E&OE notice with the contact address. The directory omits only the references to `/method/`, because it has no such page. Each listed site's methodology remains linked from its card on the home page.
- The visitor-counter note follows these four lines on pages that load the counter image.
- Every link to another website opens in a new tab with `target="_blank" rel="noopener noreferrer"`. Links within the directory and e-mail links are unchanged.
- `README.md` now describes the methodology link as appearing on the site's card.

## What stays

`sites.json`, `data/`, `llms.txt`, `sitemap.xml`, `CNAME`, `robots.txt`, `_config.yml`, the Content-Security-Policy, `noindex, nofollow`, the DRAFT banner, the E&OE notice, the licence line, the counter image and badge on the home page, and `privacy@grokforum.site` are unchanged.

## Rollback

Git revert of the squash commit on `main` restores `95fcb16bbde6edebfd3703e5e6da5b702dcbee42`.
