# RFC-WD-003 — GoatCounter no-JS traffic pixel and official no-JS SVG badge (DEV)

**Status:** DRAFT — not implemented, not reviewed, not merged, not deployed.
**Environment:** DEV — branch `rfc/WD-003`. This RFC is for later DEV work. Placing the pixel or the visible counter on the live site (watch.grokforum.site) is PROD and will need CAB plus a quoted owner GO later. This RFC does not write a CAB and does not ask the owner for a GO.
**Pre-change SHA (rollback base):** `2dad67ffd4831f6208dc0d2cdc6e90744a1d4f9f` (`main` of GrokForum/watch-directory as of 2 Dec 2026, Africa/Johannesburg; RFC-WD-002 remove 404 href / BUILD-HANDOFF / sync-noindex test, squash of PR #4).
**Date:** 24 Nov 2026 (Africa/Johannesburg); refreshed 29 Nov 2026, again later that day (t873), 30 Nov 2026, and 2 Dec 2026.
**Repo:** https://github.com/GrokForum/watch-directory (PUBLIC). Live host (unchanged by this RFC): https://watch.grokforum.site/

**Why RFC-WD-003:** the 24/27 Nov draft used RFC-001 on branch `rfc/001`. By 29 Nov 2026 the then-unmerged E&OE change used **RFC-WD-001** (now on `main`, squash of PR #3). The 29/30 Nov GoatCounter draft then used **RFC-WD-002** on local branch `rfc/WD-002`. By 2 Dec 2026 `main` already has a different change as **RFC-WD-002** (remove 404 href / BUILD-HANDOFF / sync-noindex test, squash of PR #4, `2dad67ff`). This draft is renumbered to the next free id, **RFC-WD-003**, on a fresh branch from current `main`.

The live site is **DRAFT, not indexed**: `robots.txt` is `Disallow: /` and every page carries `noindex, nofollow` (owner instruction 27 Nov 2026; still in force on current `main`). This RFC must not change that. (The 24/27 Nov draft still described the earlier indexable exception; that is no longer the live state.)

**Revised 27 Nov 2026 (Africa/Johannesburg), local only, not pushed:** the owner named site code `grokforum` (pixel only).

**Revised 29 Nov 2026 (Africa/Johannesburg), local only, not pushed:** rebased onto current `main` `0549c45c`; renumbered off the RFC-WD-001 clash; recorded that the account is verified and was tested (test path `/cavus-test`, to be purged before go-live); pixel and visible counter go on the **index page only**, with path `p=/watch/`; visible line is `visits nnn` from the public counter (t870u, t871u). This is not a CAB and not a live-pixel GO. DEV builds must not point at the production GoatCounter site until that is explicitly agreed. Reviews, CAB and a quoted PROD GO are still required before any live pixel or visible counter. Turning on "Allow adding visitor counts on your website" is an owner GO step at go-live.

**Revised 29 Nov 2026, later the same day (Africa/Johannesburg), local only, not pushed (t873; reviewer follow-up):** the visible counter is GoatCounter's official no-JS `.svg` badge via a plain `<img>`, with GoatCounter's own wording ("Views for this page"); t871u's `visits nnn` line and any JSON fetch are dropped. "No JavaScript is used" stays true. Exact CSP is `img-src` plus `https://grokforum.goatcounter.com` only (no `script-src`, `connect-src`, or `frame-src`). Purging `/cavus-test` is an owner GO step at go-live, like the public-counter setting. The privacy or method page must say the visible badge is fetched from GoatCounter on each home-page view. The badge must not be published until the public-counter setting is on (the image cannot hide a 403). Jekyll/Pages exposure is recorded below, and is fixed in this branch where a `_config.yml` exclude is the safe fix.

**Revised 30 Nov 2026 (Africa/Johannesburg), local only, not pushed:** the owner confirmed that `privacy@grokforum.site` may be published as the contact on every watch site, so a privacy or method page (and the footer) may name it. Rollback must remove the visible badge if GoatCounter's "Allow adding visitor counts on your website" setting is ever turned off.

**Revised 2 Dec 2026 (Africa/Johannesburg), local only, not pushed:** cut a fresh branch `rfc/WD-003` from current `main` `2dad67ff`; renumbered off the RFC-WD-002 clash (PR #4). `_config.yml` on `main` already excludes `changes/` and `STATUS.md` (PR #4), so this branch does not change `_config.yml`. Privacy contact remains `privacy@grokforum.site`. This is still not a CAB and not a live-pixel GO.

## Goal

Add a cookie-free, JavaScript-free GoatCounter traffic pixel to the watch directory **home page only**, widen the existing CSP so `img-src` allows the count pixel and the official SVG badge, show that discreet official "Views for this page" badge in or next to the footer on that same page, and tell visitors on a short privacy note what is collected (including that the visible badge is fetched from GoatCounter on each home-page view). Use the shared `grokforum` account and endpoint `https://grokforum.goatcounter.com/count`. No `count.js`, no JSON fetch, and no JavaScript. "No JavaScript is used on the site" stays true.

## Official GoatCounter docs verified (24 Nov 2026, rechecked 29 Nov 2026)

Sources opened, not from memory:

- Pixel (no JavaScript): https://www.goatcounter.com/help/pixel
- Visitor counter (public count, SVG/HTML/PNG/JSON): https://www.goatcounter.com/help/visitor-counter
- Getting started (default is JavaScript): https://www.goatcounter.com/help
- Product / pricing: https://www.goatcounter.com/
- Privacy policy (8 June 2025): https://www.goatcounter.com/privacy
- GDPR notes: https://www.goatcounter.com/help/gdpr
- API sites (one account, many sites): https://www.goatcounter.com/help/api

### Markup (owner constraint: pixel only, no `count.js`)

Official no-JS tracker: a 1×1 GIF from `GET https://MYCODE.goatcounter.com/count`, for example:

```html
<img src="https://grokforum.goatcounter.com/count?p=/SITE-SLUG/" alt="">
```

The `p` query is the page path and must be set in the HTML source (the official pixel page says this explicitly). This RFC sets one path per site, `p=/<site-slug>/`, so the six sites can be told apart in the single `grokforum` GoatCounter account (owner decision 29 Nov 2026, t870u). Optional documented query keys (`t` title, `r` referrer, `s` screen size, `q` campaign, `e` event, `b` bot flag, `rnd` cache buster) are **not** required: the sites send `Referrer-Policy: no-referrer`, and screen size would need script. The distinguishing site slug is in the path.

If a Content-Security-Policy exists, it must allow both the count pixel and the official SVG badge as images from the GoatCounter origin. **Exact CSP rule:** add `https://grokforum.goatcounter.com` to `img-src` only. Do **not** add `script-src`, `connect-src`, or `frame-src` for GoatCounter. The full existing CSP string for this site, with that origin added to `img-src`, is given in Scope.

### Discrepancy with "image pixel, no script"

Official getting-started documents a JavaScript snippet (`count.js` from `gc.zgo.at`) as the default integration, and shows the pixel inside `<noscript>` only as a fallback when the script is also present. Official docs also fully document a standalone no-JS image pixel and a no-JS visitor-counter SVG, PNG, or HTML widget. This RFC follows the owner decision of 29 Nov 2026 (t873): **no GoatCounter script, no `gc.zgo.at`, no `count.js`, no JSON fetch, and no JavaScript at all for this feature.** "No JavaScript is used" (or the site's equivalent wording) stays true.

### One account, several sites

One GoatCounter.com account covers all six watch sites, with the owner-named site code `grokforum` and endpoint `https://grokforum.goatcounter.com/count`. Separate per-site codes, if wanted later, need their own named change. Because the six sites share one code, each site's pixel uses `p=/<site-slug>/` rather than a bare `p=/`.

### Account status (29 Nov 2026)

The `grokforum` account exists, is verified, and was tested on 29 Nov 2026 (Africa/Johannesburg) with a test hit to path `/cavus-test`. Purging that test path from the GoatCounter site, so it does not pollute the public counts, is an **owner GO step at go-live**, like turning on "Allow adding visitor counts on your website". This RFC does not take that step. This is not a CAB and not a GO to put the pixel or the visible badge on a live host. DEV builds must not point at the production GoatCounter site until that is explicitly agreed.

### Free plan

GoatCounter.com "is currently offered for free for reasonable public usage" (personal sites and small-to-medium use; not millions of pageviews a day). Donations are optional. Paying is **out of scope** and needs a later owner GO. The only contact named in the account and in these pages is `privacy@grokforum.site`. Never put the owner's personal mailbox in an RFC, the repo, or the GoatCounter account form.

### What the pixel causes GoatCounter to store (privacy / POPIA)

From the official privacy policy:

- No cookies, localStorage, or other storage in the visitor's browser.
- No IP address or full User-Agent stored in the database; those headers are used to derive aggregates (browser name/version, OS, country-level location, language).
- Counts are stored in separate aggregate tables per day or hour, not as a joinable person profile.
- To count repeat visits, site name + IP + User-Agent is held **in memory for up to 8 hours** and mapped to a random id; that mapping is not written to the database unless "collect individual pageviews" is on.
- "Collect individual pageviews" is **disabled by default** and must stay off.
- Hosted data is on Hetzner servers in Finland and Germany; the service is operated from Ireland. That is a cross-border transfer and must be disclosed on the privacy note.
- Sites may disable collecting some aggregates (for example screen size, which this pixel will not send anyway).

Account-side cookies (login / flash messages) apply only to people who sign in to GoatCounter.com, not to watch-site visitors.

### Visible official SVG badge (owner decision 29 Nov 2026, t873, which replaces the `visits nnn` wording in t871u)

On the same main page only, show GoatCounter's official no-JS counter **SVG badge**, with GoatCounter's own wording ("Views for this page"). Place it small and low-contrast, in the footer or next to it. `no_branding=1` and the documented `style=` query may be used to keep it discreet (official default size is 200×80, or 200×60 with `no_branding`). Do not pass `start` or `end` (those would make a per-period count).

Use a plain `<img>` pointing at the `.svg` URL. Do **not** use the official HTML widget (typically an iframe, which would need `frame-src`), and do not use `.png` or `.json`. There is no JSON fetch and no JavaScript.

Example markup (the path must be exactly the pixel `p=` value, including the leading `/`):

```html
<img src="https://grokforum.goatcounter.com/counter//watch/.svg?no_branding=1" alt="Views for this page">
```

So `p=/watch/` becomes `/counter//watch/.svg`. A trailing-slash mismatch can 404. Official docs: https://www.goatcounter.com/help/visitor-counter (rechecked 29 Nov 2026). Official responses may be cached for up to four hours.

The setting **"Allow adding visitor counts on your website"** defaults to off, to prevent unintentional leaking of data.

**Go-live ordering** (owner GO steps; this RFC does not take them):

1. Owner GO to turn on "Allow adding visitor counts on your website". The SVG badge is an `<img>` and cannot hide a 403; **do not publish the visible badge until this setting is on**.
2. Owner GO to purge the `/cavus-test` test path from the GoatCounter site, so it does not pollute the public counts.
3. CAB plus a quoted PROD GO to place the pixel and the visible badge on the live host.

The home page ships the pixel and the badge together, so neither is published until steps 1 and 3 are done.

**CSP (exact):** `img-src` adds `https://grokforum.goatcounter.com`, which covers both `/count` (pixel) and `/counter/…` (SVG badge). No `script-src`, `connect-src`, or `frame-src` is added for GoatCounter.

The privacy page (or, where the site has no privacy page, the method page) must say that the visible badge is fetched from GoatCounter on each home-page view.

Per-page counters on sub-pages are out of scope. Add them later only if the counts show a sub-page is popular, under a new RFC (t870u).


## GoatCounter site code and path

Owner-named site code (27 Nov 2026, Africa/Johannesburg): `grokforum`. Endpoint: `https://grokforum.goatcounter.com/count`.

This site's slug is `watch`. The only tracking path is:

`https://grokforum.goatcounter.com/count?p=/watch/`

The matching public-counter URL (path must be exact) is:

`https://grokforum.goatcounter.com/counter//watch/.svg?no_branding=1`


Do **not** put a pixel or a visible badge on `404.html`, `/privacy/`, or any other page.

## Scope — files that change (DEV)

The pages are generated. Edit the generator, then regenerate the committed HTML.

| Path | Change |
|---|---|
| `build.py` | Set `CSP` to exactly `default-src 'none'; style-src 'self'; img-src 'self' https://grokforum.goatcounter.com; base-uri 'none'; form-action 'none'` (today it is the same string with `img-src 'self'` only). Do not add `script-src`, `connect-src`, or `frame-src`. In the home `page()` / footer, add the no-JS pixel with `p=/watch/` and the official SVG badge as a plain `<img src="https://grokforum.goatcounter.com/counter//watch/.svg?no_branding=1" alt="Views for this page">` (optional discreet `style=`). Do not add the pixel or the badge to `404.html` or the privacy page. Add a short `/privacy/` page (generated) that states: a traffic counter is used on the home page only; the visible official "Views for this page" badge is fetched from GoatCounter on each home-page view; no cookies on visitors; aggregates only (browser, OS, country-level location, language, path counts); IP and User-Agent are not stored in GoatCounter's database; in-memory session hash for up to 8 hours; individual pageviews stay off; hosted data is in Finland and Germany, operator in Ireland; the public counter setting is used to display the badge; contact `privacy@grokforum.site` (the published contact on every watch site; it may be named here and in the footer); link to the Information Regulator. Add a footer link to `/privacy/` on every page. The existing "No JavaScript is used on the site" wording stays true. |
| `index.html` | Regenerated from `build.py` (do not hand-edit the list; the file already says it is generated from `sites.json`). This is the only page that receives the pixel and the visible SVG badge. |
| `404.html` | Regenerated from `build.py`. CSP may be widened with the rest of the shell; **no** pixel and **no** visible badge. |
| `privacy/index.html` | New generated privacy page. Disclosure only; **no** pixel and **no** visible badge. |
| `sitemap.xml` | This host is noindex and `robots.txt` no longer references the sitemap, but the file is kept. If `/privacy/` is added, include it in the sitemap the same way other kept URLs are, without changing robots or indexing. `build.py` does not currently write the sitemap; either generate it from the script or update this file in the same change and say so in the commit. |
| `STATUS.md` | Create this file if still absent on this branch (the unmerged RFC-WD-001 branch already adds one; do not take that id or merge that work here), and add the implementation row (date, RFC-WD-003, DEV, result, rollback SHA) when the code change is made. |
| `_config.yml` | Unchanged in this branch. Current `main` already excludes `changes/` and `STATUS.md` (RFC-WD-002 / PR #4), together with `README.md`, `build.py`, `sites.json`, `docs`, `tests`, and the explicit Jekyll 3 defaults. There is no `.nojekyll`. Do not revert those excludes. |

## What stays

- `sites.json` content, the directory list, DRAFT banner, intro copy, CNAME, `robots.txt` (`Disallow: /`), favicon, CSS, and the noindex status (`noindex, nofollow` on every page). Do not restore the old indexable exception. `_config.yml` already excludes `changes/` and `STATUS.md` on `main` (RFC-WD-002 / PR #4); this branch does not change it.
- `Referrer-Policy: no-referrer`.
- No GoatCounter `count.js`, no `gc.zgo.at`.
- No account ids, tokens, or personal mailboxes in the repo. The only email named is `privacy@grokforum.site`, which may be published as the contact on this site and the other watch sites.

## Out of scope

Implementing the pixel or badge in this draft; review or merge; paying for GoatCounter; the go-live owner GOs in the ordering section above (public-counter setting, `/cavus-test` purge, CAB + PROD GO); DNS; live HTML edits; any other watch site; changing robots or indexing; per-page counters on sub-pages (new RFC later, only if a sub-page is popular); revisiting RFC-WD-001 (E&OE, now on `main`) or RFC-WD-002 (PR #4 site fixes, now on `main`).

## POPIA / privacy

The pixel will cause a third party (GoatCounter.com) to process visitor IP and User-Agent in memory for up to 8 hours and to store country-level location and other aggregates in the EU. The public counter, once enabled, exposes the cumulative visit total for `p=/watch/` (not a personal list of visitors). That is personal information under POPIA while IP/User-Agent is in memory, even though official docs say the database stores aggregates without IP. The privacy page and footer contact are required for transparency. The live tree does not yet name `privacy@grokforum.site`; adding it on the new privacy page and in the footer is allowed. Leave "collect individual pageviews" off. Run popia-review on the built pages before any publish: PASS only if the sole email is `privacy@grokforum.site` and no keys, tokens, or account ids appear.

Owner decision, 30 Nov 2026 (Africa/Johannesburg): `privacy@grokforum.site` may be published as the contact on every watch site. Naming it on a privacy page, a method page, or in the footer is intended and allowed. It remains the only email these pages may name. Never publish the owner's personal mailbox, or any key, token, or account id.

## robots / noindex

Unchanged. This host stays noindex with `Disallow: /`. The pixel is independent of robots and will also be requested by some crawlers; official docs warn the pixel may inflate bot counts. Do not use the counter as a reason to change indexing.

## Success proof (DEV)

- `python3 build.py` writes `index.html`, `404.html`, and `privacy/index.html`.
- `index.html` contains exactly one GoatCounter count `<img>` with `p=/watch/` and one official SVG badge `<img>` (`/counter//watch/.svg`, optional `no_branding=1` / discreet `style=`), no `count.js`, and no other script. CSP is exactly `default-src 'none'; style-src 'self'; img-src 'self' https://grokforum.goatcounter.com; base-uri 'none'; form-action 'none'`.
- `404.html` and `privacy/index.html` have **no** count pixel and **no** visible badge. Their CSP may share the widened `img-src` from the shell.
- Privacy page names the home-page counter and states that the visible badge is fetched from GoatCounter on each home-page view; it also names the aggregates, the 8-hour in-memory use of IP/User-Agent, the EU hosting, and `privacy@grokforum.site` as the published contact.
- `_config.yml` already excludes `changes/` and `STATUS.md` on `main`; this branch leaves that list unchanged.
- `robots.txt` remains `Disallow: /`; `noindex, nofollow` metas are unchanged.
- The tree may name the public site code `grokforum` and the public GoatCounter URLs; it must contain no personal mailbox, API token, or account password.
- popia-review: PASS.

## Rollback

Rollback is git. Do not make `.bkp` files.

- Before merge: close the branch or pull request; `main` is unchanged.
- After merge, before publish: revert the merge commit on the code repo.
- After a PROD publish (only once CAB and a quoted owner GO exist): revert the publish commit to the pre-change SHA recorded above, or to the revert of the implementation commit, and republish that tree.

- If the GoatCounter setting "Allow adding visitor counts on your website" is ever turned off after the badge is live, rollback must remove the visible badge from the published home page and republish. Git remains the mechanism (revert to the pre-change SHA, or a forward commit that drops the badge `<img>`). The badge is an `<img>` and cannot hide a 403. A full rollback of this RFC also removes the count pixel, which this change ships together with the badge.

Success of a later rollback drill belongs in a CAB, which this RFC does not write.

## Seen, not touched

Unrelated dead code, already-merged RFC-WD-001 and RFC-WD-002 work, content, DRAFT banners, and the directory list are left alone. This RFC does not change robots.txt or `noindex` / `index` metas. It does not turn on the public-counter setting, and it does not put keys, tokens, account ids, or any personal mailbox in the tree.

The sitemap is hand-maintained today; include `/privacy/` if that page is added, and do not retitle or rearrange directory entries.


## Pages / Jekyll exposure (checked 2 Dec 2026)

This repo is the GitHub Pages source for watch.grokforum.site. `_config.yml` has a custom `exclude` list and there is no `.nojekyll`. On Jekyll 3 (GitHub Pages) a custom list replaces the defaults, which this file already restates. Current `main` already excludes `changes/` and `STATUS.md` (RFC-WD-002 / PR #4), so a Pages publish will not emit this RFC unshelled. This branch does not change `_config.yml`.

## Approval

| Role | Name | Commit approved | Date | Result |
|---|---|---|---|---|
| Author | (DEV implementation, later) | | | |
| Reviewer | | | | |
| Second reviewer | | | | |
