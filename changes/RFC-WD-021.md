# RFC-WD-021: Topic picker and tile grid on the watch directory, with a visitor-counter note

- **Date:** 30 December 2026 (Africa/Johannesburg)
- **Environment:** DEV (branch `rfc/wd-021-directory-picker`)
- **Base:** `origin/main` `efeacd685075154119396c9c90bfad0b56218869`, which includes the shared privacy notice and the visitor counter on every page.
- **Earlier base:** `95fcb16bbde6edebfd3703e5e6da5b702dcbee42`, before that change reached `main`.
- **Change type:** normal change (page design). Merge and publishing need review and approval.

## Purpose

The directory lists every watch site in one long list, and each entry shows a full description, the site address, repository links and a methodology link. This change adds a "What do you want to watch?" picker above the list, so a visitor can show only the sites on one topic, and shows the sites as a grid of short tiles, so the front page gives an at-a-glance view. It also adds a short footer note, "No cookies. We count visits with GoatCounter.", which links to a plain-words explanation on `/privacy/`.

## Files changed

- `build.py`: adds the topic list, the site-to-topic map and the tile summaries; renders the picker and the tiles on the home page; restores the directory footer; adds the footer note on every page, because every page loads the counter image; adds the plain-words explanation, with the anchor `visitor-counter`, to the "About this site" section of `/privacy/`; opens links to other websites in a new tab, including the four external links in the shared privacy section; names the MediaWatch dataset catalogue entry "MediaWatch SA Manifest (v1)".
- `index.html`, `privacy/index.html`, `404.html`: rebuilt with `python3 build.py`. All three change: the home page gains the picker and tiles, and all three get the directory footer, the footer note and new-tab links.
- `assets/site.css`: styles the picker and the tiles, sets a dark-mode focus outline and topic-button borders with at least 3:1 contrast in light and dark modes, and drops the unused style for the removed view-count badge.
- `data/v1/geo/sa_geo_municipalities.schema.json`, `data/v1/geo/sa_geo_saps_crosswalk.schema.json`: drop a change identifier from the schema titles. `data/v1/geo/manifest.json` and `data/v1/geo/checksums.sha256` record the new sizes and checksums. `geo-src/build_geo.py`, which writes these files, matches.
- `tests/test_site.py`: checks for the picker, the topic classes, the CSS-only filter, the tiles, the footer, the footer note, the privacy anchor and text, and guards listed below.
- `data/index.json`: rebuilt catalogue with the MediaWatch dataset title "MediaWatch SA Manifest (v1)".
- `README.md`, `changes/RFC-WD-021.md`, `STATUS.md`: description and change record.

## Topic picker

- The picker is a `fieldset` with the `legend` "What do you want to watch?", holding native radio buttons labelled "All sites", "Money and tenders", "Crime and police", "Politics and government", "Media", "Foreign affairs" and "Law". "All sites" is selected by default. A fieldset and legend give the group its name in assistive technology without extra ARIA, and the styling resets the fieldset border, padding and legend float so the chips look as before.
- Filtering uses CSS `:has()` only. No JavaScript is added, and the Content-Security-Policy is unchanged. With styles off, or in a browser without `:has()`, every tile stays visible and the radio buttons appear as a plain list.
- The radio buttons are visually clipped, not removed, so they stay in the tab order. Arrow keys move between topics, and the focused chip shows a 3px outline.
- Topics follow each listed site's description: Money and tenders: PublicFunds SA, TenderWatch SA. Crime and police: CrimeWatch SA. Politics and government: PoliticianWatch SA. Media: MediaWatch SA. Foreign affairs: DIRCO Watch SA. Law: LawWatch SA. No site is added or removed. The Watch directory tile has no topic and shows only under "All sites".

## Tile grid

- The list stays a `ul` of `li` tiles, laid out with CSS grid: `repeat(auto-fill, minmax(min(100%, 240px), 1fr))`. This gives three tiles across on a desktop, two or three on a tablet and one on a phone, and the tiles get narrower as more sites are added.
- Each tile shows only the site name, which links to the site and opens in a new tab, the site's draft badge, one short line of at most 12 words, and a "More" disclosure. The short lines are taken from each site's existing description:
  - CrimeWatch SA: Daily crime-news editions and official SAPS crime statistics for South Africa.
  - DIRCO Watch SA: South Africa's Department of International Relations and Cooperation (DIRCO) as an institution.
  - LawWatch SA: South African statutes and the state powers they grant.
  - PublicFunds SA: Official open data on South African public money.
  - MediaWatch SA: Media bias for or against named public actors in South African publications.
  - PoliticianWatch SA: Elected municipal councillors in Johannesburg and Cape Town, and metropolitan coalitions.
  - TenderWatch SA: Public tender awards from National Treasury eTenders and municipal registers.
  - Watch directory: A directory of the seven watch sites and their public repositories.
- The build stops if a listed site has no short line or its short line is longer than 12 words.
- **Why a "More" disclosure:** the full description, the site address, the repository links, related pages and the methodology link move off the front of the tile into a native `details` element labelled "More". This keeps that information one click or key press away on the same page, with no JavaScript, and keeps it available to visitors who do not want to open each site. Linking the whole tile to the site instead would remove the repository and methodology links from the directory, and a methodology link inside a tile-wide link is not possible. Closed by default, the disclosures keep every tile in a row the same height; the "More" line sits at the bottom of each tile. The summary also carries the site name in visually hidden text, so a screen reader announces "More about" the site.
- Look and feel: the existing palette, system fonts, soft chip colours, DRAFT banner, and light and dark modes are kept. Tiles use a light panel with a soft border; in dark mode the panel is a slightly lighter shade of the page.
- Focus: the focus outline is 3px. In light mode it is `#1b5fd1`. In dark mode it is `#ffd166`, because `#1b5fd1` reached only 2.83:1 against the dark page panel.
- Motion: the page has no animation or transition; a reduced-motion rule turns off any that might be added. No information appears only on hover.
- The directory's own tile links to the directory itself in the same tab.

## Footer and links

- Every page uses the directory footer: "GrokForum watch directory (draft) · Home · Privacy · Part of grokforum.site", the licence line, and the E&OE notice "Findings on the Watch sites are subject to the source data, and each site publishes its methodology", followed by the methodology link of each listed site. Compared with the shared footer, the only omission is the directory's own `/method/` page, because the directory has none.
- The visitor-counter note follows the footer lines on every page.
- Links to other websites open in a new tab with `target="_blank" rel="noopener noreferrer"`. Links within the directory, including absolute links to `watch.grokforum.site`, carry no `target` and no `rel`. E-mail links are unchanged.
- The stored shared privacy file is kept byte for byte. When `/privacy/` is rendered, its four external links gain `target="_blank"` and keep `rel="noopener noreferrer"`; no other part of that section changes.

## Plain-words visitor counter text

- The plain-words text is placed in "About this site", under "Visitor counter on this site". It says "When you open a page", because every page loads the counter.
- It says GoatCounter links the in-memory details to a random UUID, and that the stored totals can't be joined to follow one person unless individual pageview collection is switched on, which is off by default. It makes no statement about the current account setting.

## Checks

- The tests fail if the view-count badge returns, if tiles are hidden by default, if the "All sites" label is removed, if an inline event handler or script is added, if the tile grid is missing, or if a tile's short line is longer than 12 words.
- Further tests check that every tile is shown when no topic is selected, that topic buttons have sufficient contrast in light and dark modes, and that published data contains no change identifier or the former wording.
- Other checks cover the shared privacy section hash and single appearance, one counter pixel per page, the footer, internal and external links, draft and noindex settings, and the schema titles.

## What stays

`sites.json`, `llms.txt`, `sitemap.xml`, `CNAME`, `robots.txt`, `_config.yml`, the Content-Security-Policy, `noindex, nofollow`, the DRAFT banner, the stored shared privacy file and its text, the counter pixel on every page, and `privacy@grokforum.site` are unchanged.

## Rollback

Git revert of the squash commit on `main` restores `efeacd685075154119396c9c90bfad0b56218869`.
