# RFC-WD-009 — Server-side health-line heartbeat (RFC only)

**Status:** DRAFT (branch `rfc/WD-009-health-line-heartbeat`; RFC text only; merge and any later implementation are gated)
**Environment:** DEV — public repository, branch `rfc/WD-009-health-line-heartbeat`, cut from `origin/main` at `d4a25bd87bb9a744cf818a51b1750b31ddefd503`. Does not point at a production host, database, mailbox or DNS. This RFC adds no workflow, no site files, and no JavaScript. Merging and any later implementation stay gated until a named owner GO on a reviewed head.
**Pre-change SHA:** `d4a25bd87bb9a744cf818a51b1750b31ddefd503`.
**Date:** 6 Dec 2026 (Africa/Johannesburg)
**Owner ruling (X1, verified 6 Dec 2026, 02:23 SAST):** leave `.js` for now; if use is limited maybe it can fly. Consider alternatives to migrate to.

Rollback is git: leave this branch unmerged, or check out `d4a25bd87bb9a744cf818a51b1750b31ddefd503`. The live directory is unchanged.

This pull request is not RFC-WD-006 and does not change the RFC-WD-006 branch or its head `5711a0d1900f5e475d30ae11e2cadf1a966e1e70`.

## Goal

Describe a migration off `health-line.js` on the Watch sites, without implementing it here.

Each watcher site currently ships one limited, self-hosted script so a missed data refresh can turn the health line amber after the last deploy. The owner has allowed that limited use for now. The alternative to migrate to is a **daily heartbeat workflow, independent of each site's data pipeline**, that re-renders only the health line at build time (green or amber decided server-side). Once that ships, `health-line.js` can be removed.

## What the heartbeat would do (later implementation, not this PR)

- A scheduled daily job, decoupled from CrimeWatch weekday sweeps, the PoliticianWatch nightly, the TenderWatch register refresh, and MediaWatch event watches.
- It reads the already-published data-refresh stamp and the site's expected cadence, decides green or amber in SAST (Africa/Johannesburg, UTC+2), and rewrites only the health-line markup (and any needed CSS class) in the published tree.
- It does not rebuild data, does not bump the data-refresh stamp, and does not set indexing on.
- Any copy into a site repository must leave `changes/` in place: no rsync `--delete` may remove it, and `--delete-excluded` must not be used.
- After the heartbeat is live and reviewed, the self-hosted `health-line.js` file and its `<script>` tags are removed.

## RFC-WD-006 wording

RFC-WD-006 (shared site kit, separate PR, head `5711a0d1900f5e475d30ae11e2cadf1a966e1e70`) says "No JavaScript is used on the site" remains a rule for every Watch page. That line needs the same limited-JS amendment as the owner ruling: until the heartbeat ships, a site may use one self-hosted script that only shows how fresh the page is; it makes no network calls and sets no cookies or storage; the date shows without it. This RFC records that need. It does not edit RFC-WD-006, which already has three PASSes on that head.

## Exact files (this PR)

- `changes/RFC-WD-009.md` (this file)
- `STATUS.md` (one row)

## What stays

- No merge, no deploy, no workflow, no change to `index.html`, CNAME, robots, or any site page. Indexing stays off.
- RFC-WD-006's branch and head are not touched.
- `changes/` on this repository and on every Watch site must persist.

## Success

- Reviewers can read this RFC and see the intended heartbeat, its decoupling from the data pipelines, and the RFC-WD-006 wording follow-up.
- No site bytes change.

## Rollback

Git. Leave the branch unmerged, or revert the merge, or check out `d4a25bd87bb9a744cf818a51b1750b31ddefd503`.

## Sign-off

Merge, and any later implementation of the heartbeat, each require a named owner GO on a reviewed head.
