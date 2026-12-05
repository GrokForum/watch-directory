# RFC-WD-006 — Shared site kit and reusable CI gate (RFC-only)

**Status:** DRAFT — RFC text only. No kit is built, no workflow is added, no site is
changed, and nothing is implemented, merged or deployed.
**Environment:** DEV — branch `rfc/WD-006` in GrokForum/watch-directory, cut from
`origin/main` `2555166b0bbed4b3604a7b8ee1917e365ed814f6`. Does not point at a
production host, database, mailbox or DNS. Implementation, each consumer
adoption, merge and publish each need a later pull request and a quoted owner
GO on the exact head.
**Pre-change SHA (rollback base):** `2555166b0bbed4b3604a7b8ee1917e365ed814f6`
(`origin/main` when this RFC started, 5 Dec 2026, Africa/Johannesburg).
**Date:** 5 Dec 2026 (Africa/Johannesburg).
**Repo:** https://github.com/GrokForum/watch-directory (PUBLIC, repository and
site source). Live host (unchanged by this RFC): https://watch.grokforum.site/
**Owner GO for this RFC (draft and open the PR only):** t1066u (5 Dec 2026).
That GO does not authorise building the kit, merging, or any publish.

**Why RFC-WD-006:** `changes/RFC-WD-001` through `changes/RFC-WD-005` are on
`main`. `RFC-WD-006` is the next free id.

Rollback is git: leave this branch unmerged, or check out `2555166b`. The live
site is unchanged by this RFC.

The live site stays **DRAFT, not indexed**: `robots.txt` is `Disallow: /` and
every page carries `noindex, nofollow`. This RFC must not change that.

## Goal

Give every Watch site one shared way to render the common page chrome and one
shared way to check it, so the owner's notice cannot silently drop off, dates
are honest, and the same gates run on every repository.

This RFC specifies, for a later implementation:

1. **A shared site kit**, consumed by all six site builders at a pinned
   version, holding the t70u notice and footer, a document head with the CSP
   meta tag, a "data as of" banner fed from each site's manifest
   `data_as_of`, the Watch-network backlink, and the licence line
   "AGPL-3.0 code / CC BY-SA 4.0 data" (owner choice, 5 Dec 2026). The kit
   also generates `sitemap.xml` and `llms.txt`, both switched off until that
   site's indexing GO.
2. **A reusable GitHub Actions workflow** that runs a link check (with an
   allow-list for 403 bot-blocks), gitleaks, POPIA lint, notice lint, a
   freshness check, and a dependency audit.
3. **An adoption plan**: one pull request per consumer repository, each
   pinning a kit SHA.
4. **Rollback by git**, named DEV / TEST / PROD stages, and the risks below.

This pull request only adds the change record and a `STATUS.md` row. It does
not add `site-kit/` or any workflow file.

## Current state (checked 5 Dec 2026, Africa/Johannesburg)

Six sites are live on GitHub Pages. Each home page already carries some form
of the t70u notice (E&OE, a methodology link, `privacy@grokforum.site`, a
retraction promise), and all six are hidden from search (`Disallow: /` and
`noindex`). The chrome is copy-pasted, not shared:

- Notice and footer wording already drifts between builders. MediaWatch SA
  has no Watch-network backlink on its home page. Other sites use a common
  line, "Part of the Watch network — watch.grokforum.site", pointing at
  https://watch.grokforum.site/.
- A "data as of" date is not a single field. PublicFunds publishes `as_of`
  in `public-data/v1/manifest.json`. CrimeWatch splits a quarterly
  `figures_as_of` period from a "Last updated" build date. The hub has no
  per-watcher freshness and no `data_as_of` in `sites.json`.
- CSP is a meta tag, not an HTTP header (GitHub Pages cannot set security
  headers). The hub's policy is
  `default-src 'none'; style-src 'self'; img-src 'self' https://grokforum.goatcounter.com; base-uri 'none'; form-action 'none'`.
  Other sites may differ, including whether GoatCounter is present.
- `llms.txt` returns 404 on all six hosts. `sitemap.xml` returns 200 only
  on the hub (two URLs); the other five are 404.
- `watch-directory` has no `.github/workflows` directory. CrimeWatch already
  runs a nightly Actions workflow with `contents: read`,
  `persist-credentials: false`, and actions pinned to 40-hex SHAs, including
  a POPIA gate and a site hygiene gate. That pattern is the starting point
  for the reusable workflow, not a code import in this RFC.
- Live licence files in this repository (and the other watcher repos) are
  still PolyForm Noncommercial 1.0.0 for code and CC BY-NC-SA 4.0 for data
  and text. The owner chose AGPL-3.0 and CC BY-SA 4.0 on 5 Dec 2026. Switching
  the licence files is a **separate** change record. The kit's footer must
  not go live on a site whose `LICENSE` / `LICENSE-DATA` still name the older
  pair.

Pages stay static. "No JavaScript is used on the site" remains a rule for
every Watch page.

## What changes (this pull request)

- `changes/RFC-WD-006.md` (this file).
- `STATUS.md`: one row for this RFC-only DEV record.

## What stays

- Every site file: `build.py`, `index.html`, `404.html`, `privacy/`,
  `assets/`, `sites.json`, `sitemap.xml`, `_config.yml`, `CNAME`,
  `robots.txt`, CSP, the DRAFT banner, and `noindex, nofollow`.
- `robots.txt` remains `User-agent: *` / `Disallow: /`.
- No `site-kit/` tree, no GitHub Actions workflow, no tag, no consumer pin.
- Licence files (`LICENSE`, `LICENSE-DATA`, `COMMERCIAL.md`) and the README
  Licence section are not changed here.
- Indexing policy is unchanged. `sitemap.xml` and `llms.txt` generation is
  specified only, and is off by default.
- RFC-WD-004 (shared geography key) is unchanged and is not implemented
  by this RFC.

## Design (later implementation, not this pull request)

### A. Shared site kit

**Home:** a `site-kit/` tree in this repository (standard-library Python,
no runtime JavaScript). Versioned by annotated tags `site-kit-vMAJOR.MINOR.PATCH`
**and** the 40-hex commit SHA of that tag. Consumers pin the SHA. A tag is
a label only; a pin never follows a moving branch. A broken release is
replaced by a new patch version, never by moving a tag.

**Consumption:** each builder depends on the pinned kit (a vendored copy or
a SHA-pinned checkout recorded in that repo's change record). Updating the
kit on a consumer is its own pull request. A kit change must not reach a
live site except through that consumer's reviewed, SHA-pinned adoption or
bump.

The kit renders, for every HTML page a builder emits (including 404):

1. **Document head.** charset, viewport, description, canonical URL,
   `referrer` = `no-referrer`, favicon and stylesheet links as the site
   already uses them, and a CSP **meta** tag. Default CSP:
   `default-src 'none'; style-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'`.
   A site may add reviewed `img-src` hosts (for example
   `https://grokforum.goatcounter.com` where a no-JS count pixel is already
   approved). No `script-src`, no inline script, no `'unsafe-inline'` style.
   The robots meta stays `noindex, nofollow` until that site's indexing GO
   (see Indexing). A visible DRAFT marker stays in the page body until a
   later, separate GO removes it.
2. **t70u notice and footer**, one source of text:
   - E&OE (marked up with
     `<abbr title="Errors and omissions excepted">`),
   - findings are subject to the source data,
   - a methodology link (the site's own `/method/` where it exists),
   - report errors to `privacy@grokforum.site` (a `mailto:` link; this is
     the only contact address),
   - confirmed errors will be retracted.
   Site-specific method wording may be passed in; the four t70u elements
   are not optional and must appear in visible text, not only in comments
   or attributes.
3. **Watch-network backlink**, visible, pointing at
   https://watch.grokforum.site/, using the existing wording
   "Part of the Watch network — watch.grokforum.site" unless a later RFC
   changes it. The hub (this directory) is that destination, so it does
   not carry a backlink to itself; its footer already identifies it as
   the Watch directory.
4. **Licence line**, visible in the footer:
   "Code: AGPL-3.0. Data and text: CC BY-SA 4.0."
   Official and third-party source material stays under its own terms, as
   the README already says; the kit line is about this project's code and
   its own data and text. The line must not be published on a consumer
   until that repository's licence files have been switched to the same
   pair (separate change record and GO).
5. **"Data as of" banner**, visible, fed from that site's manifest field
   `data_as_of` (an ISO date, `YYYY-MM-DD`, in Africa/Johannesburg calendar
   terms as recorded by the builder). A page must not invent a date. If
   the manifest is missing or the field is empty or unparseable, the build
   fails. Existing fields are mapped at adoption, not silently aliased at
   runtime:
   - PublicFunds `as_of` → `data_as_of`.
   - CrimeWatch "Last updated" / build date → `data_as_of`. The quarterly
     `figures_as_of` period remains a separate, labelled figure and is not
     used as the freshness date.
   - Other sites introduce `data_as_of` in the adoption pull request.

**Manifest (minimum contract).** Each site publishes a machine-readable
manifest the kit and the CI freshness check both read. Suggested path:
`manifest.json` at a documented location per site (PublicFunds already has
`public-data/v1/manifest.json`; CrimeWatch already writes a site manifest).
Required keys:

| Key | Rule |
|---|---|
| `site_id` | Stable id: `watch-directory`, `crimewatch`, `publicfunds`, `mediawatch`, `politicianwatch`, `tenderwatch`. |
| `data_as_of` | ISO date, required. |
| `cadence_days` | Positive integer. The freshness check fails a scheduled run when `data_as_of` is older than this many days. |
| `indexable` | Boolean, default `false`. Must default off in the kit. |
| `methodology_url` | HTTPS URL of the published method page, or omitted only for the hub, which has no method page of its own. |

Optional reviewed keys may cover extra CSP `img-src` hosts and GoatCounter
paths. No secret and no personal information belongs in the manifest.

**Cadence at adoption** (recorded in the consumer change record, not assumed
here except where already stated):

- CrimeWatch daily sweeps and PublicFunds: 1 day.
- TenderWatch: the agreed refresh cadence, set in its adoption record.
  Its eTenders data is already stale relative to a daily or weekly cadence
  (retrieved 19 Oct 2026 as of the 5 Dec 2026 check), so its adoption must
  refresh the data or record a time-bounded, reviewed waiver. There is no
  permanent skip.
- MediaWatch, PoliticianWatch, and the hub: cadence set in each adoption
  record (the hub's `data_as_of` is the date the directory's own listed
  metadata was last verified, not a silent copy of another site's date).

**`sitemap.xml` and `llms.txt`.** The kit can generate both from the site's
page list and manifest (`llms.txt`: short description, licence line,
`data_as_of`, methodology URL, and that pages are static with no
JavaScript). Generation and publish are **off** while `indexable` is
`false`: the paths are not written, so they stay 404. Flipping `indexable`
and changing `robots.txt` / the robots meta is a later, per-site change
and needs that site's indexing GO. The two files ship together with the
robots change, never one without the other.

### B. Reusable GitHub Actions workflow

**Home:** `.github/workflows/watch-site-ci.yml` in this repository, with
`on: workflow_call` (and `workflow_dispatch` for a manual run here).
Consumers call
`GrokForum/watch-directory/.github/workflows/watch-site-ci.yml@<40-hex SHA>`
after the implementation commit is on `main`. A moving branch name is not
an acceptable pin.

**Hygiene (required):**

- Workflow-level `permissions: contents: read`. Write permission only if a
  later, separate RFC proves a job needs it. No `pull_request_target`, no
  `write-all`.
- `actions/checkout` (and every other action) pinned to a 40-hex SHA, with
  `persist-credentials: false`.
- No secrets are required. Missing inputs fail the run. No publish, deploy,
  Pages, or push step.
- Values from `${{ }}` are passed through `env:`, never interpolated into
  `run:` lines.
- No `upload-artifact` in a job that holds a persisted credential.

**Checks, all required unless noted:**

1. **Link check** of the built site. HTTP 404 and other unexpected errors
   fail the job. HTTP 403 from a reviewed allow-list of hosts that block
   bots is recorded and does not fail the job. The allow-list is reviewed
   config in the kit, not an open default. Time-outs and hosts unreachable
   from GitHub-hosted runners are labelled "as found" and do not silently
   pass; a later SA-path check may confirm them, but that is outside this
   workflow.
2. **gitleaks** on the consumer repository (commits in the pull request
   range, redacted output). A finding fails the job.
3. **POPIA lint** over the built site and tracked content. It fails on
   South African ID-number patterns, telephone patterns, personal email
   addresses other than `privacy@grokforum.site`, home-address words, and
   minors' ages. Public officials and public professional roles may be
   named. One-person business names follow each site's existing masking
   rule (notably TenderWatch). The lint prints masked locations, never a
   raw matched value. Rules are written with the security reviewer in the
   implementation pull request, taking lessons from the existing CrimeWatch
   site and data gates, without copying fixtures that contain personal
   information.
4. **Notice lint.** Every built HTML page must include, in visible text
   and in the document head as specified in section A: the t70u elements,
   the licence line, the Watch-network backlink (except the hub), the
   "data as of" banner, the CSP meta tag, and the effective robots meta.
   A mutation that drops any required element must fail a test.
5. **Freshness check.** Reads `data_as_of` and `cadence_days`. Fails if
   the field is missing or unparseable. On scheduled runs, fails when the
   date is older than the cadence, unless a time-bounded, reviewed waiver
   is present in the consumer's change record and is still in date. Pull
   requests that only change docs or CI may skip the age failure but must
   still have a valid `data_as_of`.
6. **Dependency audit** (pip-audit or OSV, pinned action or a pinned
   CLI). Fails on known vulnerabilities in declared dependencies. A
   standard-library-only repository with no dependency file is a clean
   skip, not a failure.

Each gate has a unit or integration test, and a mutation check (breaking
the gate in a clean export must fail the test or the build). The
implementation pull request names those tests.

### C. Adoption plan (one pull request per repository)

The kit is implemented and merged in this repository first (a later
change, with its own GO). Only then do consumers pin it. Suggested order,
one pull request each:

1. **watch-directory** (hub builder and site, this repo) — dogfood the
   kit and the reusable workflow.
2. **publicfunds-site** (and the PublicFunds builder that emits its HTML,
   in publicfunds-data, if that is a separate step in the same change or
   a tightly linked pair of pull requests recorded as one adoption).
3. **crimewatch-sa** (site builder). Rebuilt pages reach crimewatch-site
   only on the existing publish path, with that path's own GO.
4. **mediawatch-sa** (builder and site are the same repository).
5. **politicianwatch-sa** (builder); politicianwatch-site is updated on
   its publish path.
6. **tenderwatch-sa** (builder); tenderwatch-site is updated on its
   publish path.

Each adoption pull request:

- Pins the kit by 40-hex SHA and records the pin in its change record.
- Maps or adds `data_as_of` and `cadence_days`.
- Calls the reusable workflow at the same SHA.
- Lands the licence-file switch first, or in the same pull request, so
  the footer line matches the files.
- Keeps `indexable: false`, `noindex`, and `Disallow: /` unless a
  **separate** indexing GO for that site already exists (none does today).
- Does not change CNAME, and does not enable publish-by-default.
- Carries that repository's own change-record id (not RFC-WD-006).

A kit bump later is the same shape: one pin-bump pull request per
consumer, never a floating tag.

### D. Stages, rollback, and risks

**Stages.**

| Stage | What it is | Gate |
|---|---|---|
| DEV | This RFC branch, and later the implementation branch and local builds. DEV never points at a production host, database, mailbox or DNS. | Change record; tests in a clean export. |
| TEST | The implementation pull request, then each adoption pull request. | CI green; two plain PASS reviews on the same head. `PASS_WITH_CONCERNS` is not a pass. A new head is a new review. |
| PROD | Merge of the implementation to `main` (kit and workflow become pinnable). Merge and publish of each consumer, separately. Indexing of a site, separately. | Quoted owner GO on the exact head and environment. Hosted TEST or PROD also needs the CAB set required by the project rule. This RFC does not write a CAB and does not authorise PROD. |

TEST to PROD promotes the same bytes (same commit or tag). PROD may change
only named flags (`indexable`, robots) under a later GO.

**Rollback** is git.

- This RFC branch: drop it, or do not merge it. Rollback base
  `2555166b0bbed4b3604a7b8ee1917e365ed814f6`.
- After an implementation merge: `git revert` of the squash (or merge)
  commit on `main`, then a consumer pin-bump or revert so no site still
  pins the reverted SHA.
- After a consumer adoption merge: revert that consumer's squash commit
  (and the matching site-repo publish, if any) to restore the pre-adoption
  builder. Git is the rollback; no `.bkp` files.
- A bad kit release is not fixed by moving a tag. Cut `site-kit-v*.*.*`
  patch, or revert, and bump pins.

**Risks.**

| Risk | Handling |
|---|---|
| Footer licence line ships before licence files are switched. | Adoption must not publish the new line until that repo's `LICENSE` and `LICENSE-DATA` match. |
| A kit change breaks all six sites at once. | SHA pins; one bump pull request per consumer; no floating branch pin. |
| `indexable` or robots flipped by mistake, or `sitemap.xml` / `llms.txt` published while search is still closed (or the reverse). | Flag defaults off; notice lint and tests fail if the files, robots meta, and `robots.txt` disagree; each indexing GO is per site and comes after that site's POPIA gate. |
| Link check fails closed on 403 bot-blocks, or fails open on real 404s. | Reviewed 403 allow-list only; 404 always fails. |
| POPIA lint false positives or a missed pattern. | Security reviewer owns the rule set; findings print masked; mutation tests; lint does not replace human review of flags that name a private person or a supplier. |
| Freshness check fails TenderWatch (and any other stale series) on first adoption. | Refresh or a dated waiver in that adoption record; no permanent skip. |
| GitHub Pages still cannot set HTTP security headers. | CSP stays a meta tag unless a later RFC adds an approved proxy. |
| PublicFunds (and any box-run nightly) might not run Actions on a schedule. | The reusable workflow is still required on push and pull request; a missing schedule is recorded in the adoption record, not treated as a pass. |
| Notice text diverges again after adoption. | Notice lint is a failing gate; builders must call the kit, not paste a fork of the HTML. |
| Reusable workflow cannot be called until it exists on `main`. | Implementation merges before consumer calls; this RFC does not add the file. |

## Indexing (not enabled by this RFC)

Indexing stays off on every site. Owner-approved order, each after that
site's POPIA gate, and each with its own quoted GO:

1. the hub (watch.grokforum.site),
2. PublicFunds SA,
3. CrimeWatch SA.

MediaWatch SA, PoliticianWatch SA and TenderWatch SA are not in this
first wave. A site in the first wave still needs its POPIA gate and an
indexing GO before `indexable` may be true. When that GO is given, the
same change ships `sitemap.xml`, `llms.txt`, and the robots change
together.

## Success proof

**This RFC-only change:**

- Only `changes/RFC-WD-006.md` and the `STATUS.md` row are added.
- `python3 -m unittest discover -s tests -v` still passes.
- `robots.txt`, noindex, CSP, CNAME and every site file are byte-identical
  to `2555166b`.
- No absolute machine paths, agent names, secrets or private-person
  personal information in the diff.

**Later implementation (not this pull request):**

1. The kit renders the required chrome from a pin, and a mutation that
   drops the notice, CSP meta, `data_as_of` banner, backlink (non-hub),
   or licence line fails a test.
2. `indexable` defaults false; with it false, `sitemap.xml` and `llms.txt`
   are not written.
3. The reusable workflow runs the six checks; each gate has a mutation
   test; actions are SHA-pinned; permissions are read-only; no publish
   step.
4. Existing site tests still pass; the review kit is clean; noindex and
   `Disallow: /` are unchanged.

## Rollback

Git, as in section D. Pre-change commit:
`2555166b0bbed4b3604a7b8ee1917e365ed814f6`.

## POPIA / privacy

- The only contact address added or required is `privacy@grokforum.site`.
- No person's name, ID number, phone number, home address or private
  email is added by this RFC.
- The POPIA lint specified above is a build gate for later
  implementation. It does not replace human review where a page names a
  private person or a supplier.
- Licensing and footer text are about copyright terms. They do not
  collect personal information. Nothing here changes who is named on a
  live page.

## Seen, not touched

- Live site files, CSP, GoatCounter (RFC-WD-003), and indexing.
- `LICENSE`, `LICENSE-DATA`, `COMMERCIAL.md`, and the README Licence
  section (separate licence change).
- RFC-WD-004 (shared SA geography key) and any geography or open-data
  work.
- Status drift in other repositories, and the missing `STATUS.md` row
  for RFC-WD-005 in this repository (that RFC deferred the row to
  implementation).
- Host and DNS exposures, the apex site, stub-repository archival, and
  data-source expansion change records.
- MediaWatch's missing Watch-network backlink and any "DEV" banner
  wording: fixed at adoption, not in this pull request.
- CONVENTIONS.md, fact-label alignment, and weekday sweep changes named
  in the wider programme plan.

## Approval

This RFC is the shared-platform change record the owner authorised under
t1066u for drafting and opening a pull request. It needs two plain PASS
reviews on the same head before any merge GO. Implementation of the kit,
each consumer adoption, any publish, and any indexing change each need
their own quoted owner GO naming that change and the exact head. A GO
about something else, silence, or another reviewer's approval is not a
GO. This RFC does not write a CAB.

Outcome (to be filled by the implementation): SUCCEEDED / FAILED.
