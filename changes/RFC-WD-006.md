# RFC-WD-006 — Shared site kit and reusable CI gate (RFC-only)

**Status:** DRAFT — RFC text only. No kit is built, no workflow is added, no site
page is changed by this record, and the kit is not implemented, merged as an
implementation, or deployed.
**Environment:** DEV — branch `rfc/WD-006` in GrokForum/watch-directory. Does
not point at a production host, database, mailbox or DNS. Implementation, each
consumer adoption, merge and publish each need a later pull request and a
quoted owner GO on the exact head.
**Opened from:** `2555166b0bbed4b3604a7b8ee1917e365ed814f6` (`origin/main` when
this RFC started, 5 Dec 2026, Africa/Johannesburg). That commit is also tagged
`snapshot-2026-12-05-pre-wd8`.
**Current main (merged into this branch):**
`d4a25bd87bb9a744cf818a51b1750b31ddefd503` (RFC-WD-007, 5 Dec 2026).
**Date:** 5 Dec 2026 (Africa/Johannesburg).
**Repo:** https://github.com/GrokForum/watch-directory (PUBLIC, repository and
site source). Live host (unchanged by this RFC): https://watch.grokforum.site/
**Owner decision for this RFC (draft and open the pull request only):**
5 Dec 2026. That decision does not authorise building the kit, merging this
record, or any publish. A later owner rule the same day requires that the
`changes/` folder persist on every Watch repository and site, and that no
deploy or sync may remove it.

**Why RFC-WD-006:** `changes/RFC-WD-001` through `changes/RFC-WD-005` were on
`main` when this record was opened, so `RFC-WD-006` was the next free id.
RFC-WD-007 (the licence change) has since merged to `main`. This record keeps
the id RFC-WD-006.

**Rollback** is git: leave this branch unmerged, or `git revert` the squash
(or merge) of this pull request onto current `main`. Do **not** reset `main`
to `2555166b`: that would drop RFC-WD-007. The live site is unchanged by this
RFC's own files.

The live site stays **DRAFT, not indexed**: `robots.txt` is `Disallow: /` and
every page carries `noindex, nofollow`. This RFC must not change that.

**Canonical licence line** (one string, used everywhere the kit or the notice
lint refers to the licence, matching the RFC-WD-007 wording):

`Software: AGPL-3.0. Data and text: CC BY-SA 4.0.`

## Goal

Give every Watch site one shared way to render the common page chrome and one
shared way to check it, so the owner's notice cannot silently drop off, dates
are honest, and the same gates run on every repository.

This RFC specifies, for a later implementation:

1. **A shared site kit**, consumed by all six site builders at a pinned
   version, holding the standard notice and footer, a document head with the CSP
   meta tag, a "data as of" banner fed from each site's manifest
   `data_as_of`, the Watch-network backlink, and the canonical licence line
   `Software: AGPL-3.0. Data and text: CC BY-SA 4.0.` (owner choice, 5 Dec
   2026, now the live licences in this repository under RFC-WD-007). The kit
   also generates `sitemap.xml` and `llms.txt`, both switched off until that
   site's indexing GO. The kit's deploy and CI design must keep the `changes/`
   folder in every Watch repository and site; no deploy or sync may remove it.
2. **A reusable GitHub Actions workflow** that runs a link check (with an
   allow-list for 403 bot-blocks), gitleaks, POPIA lint, notice lint, a
   freshness check, and a dependency audit, under the implementation
   acceptance criteria below.
3. **An adoption plan**: one pull request per consumer repository, each
   pinning a kit SHA.
4. **Rollback by git**, named DEV / TEST / PROD stages, and the risks below.

This pull request only adds the change record and a `STATUS.md` row (and, on
this branch, a merge of current `main` so the file also carries the
RFC-WD-007 row). It does not add `site-kit/` or any workflow file.

## Current state (checked 5 Dec 2026, Africa/Johannesburg)

Six sites are live on GitHub Pages. Each home page already carries some form
of the standard notice (E&OE, findings subject to the source data, a
methodology link, `privacy@grokforum.site`, and a retraction promise), and
all six are hidden from search (`Disallow: /` and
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
- Licence files in **this** repository were PolyForm Noncommercial 1.0.0 for
  software and CC BY-NC-SA 4.0 for data and text until RFC-WD-007, which
  merged to `main` on 5 Dec 2026 as
  `d4a25bd87bb9a744cf818a51b1750b31ddefd503` and superseded that pair with
  AGPL-3.0 (software) and CC BY-SA 4.0 (data and text). This RFC does not
  repeat that change. Other watcher repositories may still carry the older
  pair until their own licence records land. The kit footer must not go live
  on a consumer whose `LICENSE` / `LICENSE-DATA` still name the older pair.
- A deploy or sync that uses a delete-during-copy can remove `changes/` from
  a site repository. The owner requires that `changes/` persist on every
  Watch repository and site, and that no deploy or sync may remove it.

Pages stay static. "No JavaScript is used on the site" remains a rule for
every Watch page.

## What changes (this pull request)

- `changes/RFC-WD-006.md` (this file).
- `STATUS.md`: a row for this RFC-only DEV record, kept alongside the
  RFC-WD-007 row after merging `main`.

## What stays

- Every site page and builder file: `build.py`, `index.html`, `404.html`,
  `privacy/`, `assets/`, `sites.json`, `sitemap.xml`, `_config.yml`, `CNAME`,
  `robots.txt`, CSP, the DRAFT banner, and `noindex, nofollow`.
- `robots.txt` remains `User-agent: *` / `Disallow: /`.
- No `site-kit/` tree, no GitHub Actions workflow, no tag, no consumer pin.
- Licence files (`LICENSE`, `LICENSE-DATA`, `COMMERCIAL.md`) and the README
  Licence section are not edited by this record; RFC-WD-007 already changed
  them on `main`.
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
2. **Standard notice and footer**, one source of text:
   - E&OE (marked up with
     `<abbr title="Errors and omissions excepted">`),
   - findings are subject to the source data,
   - a methodology link (the site's own `/method/` where it exists),
   - report errors to `privacy@grokforum.site` (a `mailto:` link; this is
     the only contact address),
   - confirmed errors will be retracted.
   Site-specific method wording may be passed in; the five standard-notice
   elements are not optional and must appear in visible text, not only in comments
   or attributes. How "visible" is decided, and the exact phrases the lint
   matches, are in the implementation acceptance criteria below.
3. **Watch-network backlink**, visible, pointing at
   https://watch.grokforum.site/, using the existing wording
   "Part of the Watch network — watch.grokforum.site" unless a later RFC
   changes it. The hub (this directory) is that destination, so it does
   not carry a backlink to itself; its footer already identifies it as
   the Watch directory.
4. **Licence line**, visible in the footer, exactly the canonical string:

   `Software: AGPL-3.0. Data and text: CC BY-SA 4.0.`

   Official and third-party source material stays under its own terms, as
   the README already says; the kit line is about this project's software
   and its own data and text. The line must not be published on a consumer
   until that repository's licence files have been switched to the same
   pair (this repository already has, under RFC-WD-007).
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

**`changes/` must persist.** The `changes/` folder is a permanent directory
in every Watch code repository and every Watch site repository. No deploy,
publish, rsync, or other sync step may delete, empty, or overwrite it.
Deploy tools must exclude `changes/` from any delete-during-copy (for
example `rsync --delete`) and from any clean-sync that would drop paths
not in the built artifact. This does not require serving the change
records at a public URL: a site may still keep `changes/` out of the
GitHub Pages artifact (as this repository's `_config.yml` already does),
as long as the git tree on that repository and on the site repository
keeps the folder. The kit's deploy helpers and the reusable CI must
enforce this: a check fails if `changes/` is missing from the repository
after a sync, or if a deploy script in the tree would remove it.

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
  `write-all`. The adoption caller must also set `permissions: contents: read`
  (a caller's permissions cap the callee).
- `actions/checkout` (and every other action) pinned to a 40-hex SHA, with
  `persist-credentials: false`.
- No secrets are required. Missing inputs fail the run. No publish, deploy,
  Pages, or push step.
- Values from `${{ }}` are passed through `env:`, never interpolated into
  `run:` lines.
- No `upload-artifact` in a job that holds a persisted credential.

**Caller template (required at adoption):** each consumer's workflow file
that calls this reusable workflow must use `on: pull_request` and
`on: push: branches: [main]`, with no `paths` or `paths-ignore` filter, no
`continue-on-error`, and no `if:` that can skip a lint job. The caller
job's result must be a required status check (branch protection or
ruleset). A skipped or unprotected run is not a pass.

**Fail closed:** every gate exits non-zero on error, on unreadable or
missing input, and on an empty scan set (zero files scanned is a failure).

**Checks, all required unless noted:**

1. **Link check** of the built site. HTTP 404 and other unexpected errors
   fail the job. A time-out or unexpected connection error fails the job.
   HTTP 403 from a reviewed allow-list of hosts that block bots is recorded
   and does not fail the job. The allow-list is reviewed config in the kit,
   not an open default. Hosts known to be unreachable from GitHub-hosted
   runners may be placed on a separate, dated, reviewed "unreachable from
   CI" list; those are recorded and do not fail, and they are never treated
   as a successful link. A host on neither list that time-outs or fails to
   connect fails the job.
2. **gitleaks** on the consumer repository, output redacted. A finding
   fails the job. Range: on a pull request, the pull-request commit range;
   on a push to `main`, the commits in that push; on first adoption, a
   one-time full-history scan.
3. **POPIA lint** over the built site and tracked content, under the
   acceptance criteria below. Findings print masked locations, never a raw
   matched value.
4. **Notice lint**, under the acceptance criteria below. A mutation that
   drops any required element must fail a test.
5. **Freshness check.** Reads `data_as_of` and `cadence_days`. Fails if
   the field is missing or unparseable. On scheduled runs, fails when the
   date is older than the cadence, unless a time-bounded, reviewed waiver
   is present in the consumer's change record and is still in date. Pull
   requests that only change docs or CI may skip the age failure but must
   still have a valid `data_as_of`. "Only docs or CI" is determined from
   the changed-files list of that pull request or push. If that list
   cannot be determined, or includes any path that is not docs or CI,
   the strict age check applies. There is no other path-based skip.
6. **Dependency audit** (pip-audit or OSV, pinned action or a pinned
   CLI). Fails on known vulnerabilities in declared dependencies. A
   standard-library-only repository with no dependency file is a clean
   skip, not a failure.
7. **`changes/` persistence check.** Fails if `changes/` is missing from
   the repository tree, or if a deploy or sync script in the tree would
   remove it.

Each gate has a unit or integration test, a test per evasion class where
the criteria below name one, and a mutation check (breaking the gate in a
clean export must fail the test or the build). The implementation pull
request names those tests.

### C. Adoption plan (one pull request per repository)

The kit is implemented and merged in this repository first (a later
change, with its own GO). Only then do consumers pin it. Suggested order,
one pull request each:

1. **watch-directory** (hub builder and site, this repo) — dogfood the
   kit and the reusable workflow. Licence files here already match the
   canonical line.
2. **publicfunds-site** (and the PublicFunds builder that emits its HTML,
   in publicfunds-data, if that is a separate step in the same change or
   a tightly linked pair of pull requests recorded as one adoption).
3. **crimewatch-sa** (site builder). Rebuilt pages reach crimewatch-site
   only on the existing publish path, with that path's own GO. The publish
   path must preserve `changes/` on crimewatch-site.
4. **mediawatch-sa** (builder and site are the same repository).
5. **politicianwatch-sa** (builder); politicianwatch-site is updated on
   its publish path, which must preserve `changes/`.
6. **tenderwatch-sa** (builder); tenderwatch-site is updated on its
   publish path, which must preserve `changes/`.

Each adoption pull request:

- Pins the kit by 40-hex SHA and records the pin in its change record.
- Maps or adds `data_as_of` and `cadence_days`.
- Calls the reusable workflow at the same SHA, using the caller template
  above, and makes the caller job a required status check.
- Lands the licence-file switch first, or in the same pull request, so
  the footer line matches the files (already done in this repository).
- Keeps `indexable: false`, `noindex`, and `Disallow: /` unless a
  **separate** indexing GO for that site already exists (none does today).
- Does not change CNAME, and does not enable publish-by-default.
- Preserves `changes/` in the repository and in any site-repository
  publish path.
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

- This RFC branch: drop it, or do not merge it. After RFC-WD-007, rollback
  of this record is a revert onto current `main`
  (`d4a25bd87bb9a744cf818a51b1750b31ddefd503` or its successor), not a
  reset to `2555166b`. The snapshot tag `snapshot-2026-12-05-pre-wd8`
  remains on `2555166b` as history.
- After an implementation merge: `git revert` of the squash (or merge)
  commit on `main`, then a consumer pin-bump or revert so no site still
  pins the reverted SHA.
- After a consumer adoption merge: revert that consumer's squash commit
  (and the matching site-repo publish, if any) to restore the pre-adoption
  builder. Git is the rollback; no `.bkp` files. Reverts and republishes
  must still leave `changes/` in place.
- A bad kit release is not fixed by moving a tag. Cut `site-kit-v*.*.*`
  patch, or revert, and bump pins.

**Risks.**

| Risk | Handling |
|---|---|
| Footer licence line ships before licence files are switched. | Adoption must not publish the canonical line until that repo's `LICENSE` and `LICENSE-DATA` match. This repository already matches, under RFC-WD-007. |
| A kit change breaks all six sites at once. | SHA pins; one bump pull request per consumer; no floating branch pin. |
| `indexable` or robots flipped by mistake, or `sitemap.xml` / `llms.txt` published while search is still closed (or the reverse). | Flag defaults off; notice lint and tests fail if the files, robots meta, and `robots.txt` disagree; each indexing GO is per site and comes after that site's POPIA gate. |
| Link check fails closed on 403 bot-blocks, or fails open on real 404s or time-outs. | Reviewed 403 allow-list only; 404 and time-outs fail, except a dated "unreachable from CI" list that is recorded and is never a successful link. |
| POPIA lint false positives or a missed evasion. | The acceptance criteria below (Luhn and date check, normalisation, narrow allowlist); findings print masked; mutation and evasion-class tests; lint does not replace human review of flags that name a private person or a supplier. |
| Freshness check fails TenderWatch (and any other stale series) on first adoption. | Refresh or a dated waiver in that adoption record; no permanent skip. |
| GitHub Pages still cannot set HTTP security headers. | CSP stays a meta tag unless a later RFC adds an approved proxy. |
| PublicFunds (and any box-run nightly) might not run Actions on a schedule. | The reusable workflow is still required on push and pull request; a missing schedule is recorded in the adoption record, not treated as a pass. |
| Notice text diverges again after adoption, or is hidden in a comment or a `hidden` element. | Notice lint walks the built directory and matches visible text only, as specified below. |
| Reusable workflow cannot be called until it exists on `main`. | Implementation merges before consumer calls; this RFC does not add the file. |
| A deploy or sync deletes `changes/` from a site repository. | Kit deploy helpers exclude it from delete-during-copy; CI fails if the folder is missing or a script would remove it. |

## Implementation acceptance criteria

These criteria are binding on the later implementation pull request. A
plain PASS of this RFC is not a PASS of the kit, the workflow, or the
lints. The implementation is blocked until each item below is met and
tested.

### POPIA lint

- **P1. South African ID numbers.** The lint is not a bare 13-digit match.
  A candidate must pass a Luhn (checksum) check and a YYMMDD date-sanity
  check on the first six digits. The citizenship / `A` digit is checked
  where the official format requires it. A 13-digit order or reference
  number that fails those checks is not a hit. A 13-digit number that
  fails the checksum but has a plausible date is flagged for human
  review, not passed silently. Reviewed exceptions use
  the allowlist in P8, not a blanket skip.
- **P2. Telephone numbers.** The lint names `+27` and `0xx` forms and
  treats space, dash, dot, NBSP, typographic dashes, parentheses
  (including `+27 (0)82`) and run-on digits as the same number, after
  the normalisation in P6.
- **P3. Email addresses.** Any address or `mailto:` other than
  `privacy@grokforum.site` is a hit, including entity, `%40`, `[at]`,
  and tag-split forms. A work or generic address of a private person is
  still personal information.
- **P4. Addresses.** A defined rule, not a loose "home-address words"
  list: a street number plus a street-type word, "erf", "unit" / "flat",
  or a postal-code line. The implementation states its false-positive
  plan, because SAPS station names and municipality names are legitimate
  and must not be mass-flagged.
- **P5. Children.** The lint covers named children and child markers, not
  only a bare age. Markers include "minor", "child", "aged 9", "Grade 4",
  "toddler", school names, and "the boy/girl, 12", as well as ages that
  indicate a minor. Any hit is a fail and is also a human-review flag.
- **P6. Normalisation and evasions.** Before matching, the lint applies
  Unicode NFKC, strips zero-width characters (U+200B–U+200D, U+2060,
  U+FEFF), maps U+2010–U+2015 and U+2212 to `-`, and decodes HTML
  entities. It scans both the raw source and the tag-stripped visible
  text. Variants that must be caught include zero-width characters
  inside an ID or phone, numbers split by an empty tag, spaced or
  dot-separated IDs and phones, en-dash and `+27.82` / `+27 (0)82`
  phones, and full-width digits.
- **P7. Scope.** The lint enumerates every shipped artefact: all `.html`,
  `.json` (including `data/`, the manifest, and `sites.json`), `.csv`,
  `.xml` (including `sitemap.xml`), `llms.txt`, `robots.txt`, served
  `.txt` and `.md`, and generated feeds. It fails closed if the built
  directory contains an extension the lint does not know.
- **P8. Allowlist.** A narrow, reviewed, in-repository file. Each entry
  is an exact `(file, rule, masked-hash)` with a reason and an expiry,
  and is changed only through a pull request that needs the security
  reviewer. No per-directory or per-rule wildcard skips. No inline
  `popia-ignore` comments.
- **P9. Output.** Findings print masked locations only. A test must show
  that CI logs never contain the raw match.

### Notice lint

- **N1.** The five standard-notice elements, the canonical licence line, the
  Watch-network backlink (except the hub), the "data as of" banner, the
  CSP meta tag, and the effective robots meta are required. A mutation
  that drops any required element fails a test.
- **N2. Visible text.** Visibility is decided by parsing the document and
  excluding comments, `script` / `style` / `template` / `noscript` /
  `textarea`, `hidden`, `aria-hidden`, inline styles
  `display:none` / `visibility:hidden` / `font-size:0`, and `<title>` /
  `<meta>`. The lint must also catch hiding through the site's own
  stylesheet, not only inline styles: `opacity:0`, `visibility:hidden`,
  `display:none` applied via a class, `height:0` or `max-height:0` with
  overflow hidden, off-screen positioning or a hiding `text-indent`, and
  `clip` or `clip-path`. Use computed-style evaluation or an equivalent
  approach that applies the site stylesheet when deciding whether text
  is visible. The retraction promise and E&OE are matched as specific
  phrases, not a bare word such as "retract" or "E&OE" alone.
- **N3. Methodology link.** The href must resolve to a built page or pass
  the link check, must not be `#` or empty, and a 404 fails (the link
  check already fails 404; the two are tied together). The hub has no
  method page and is an explicit, reviewed exemption in the lint, not an
  absent check.
- **N4.** The notice's visible text and the `mailto:` href must both be
  exactly `privacy@grokforum.site`.
- **N5. Page enumeration.** The lint walks the built directory, so
  `404.html`, `/privacy/` and any hand-added page are included. It does
  not trust the builder's own page list, which would let a hand-written
  page pass by omission.

### CI rules

- **C1.** The caller template in section B is required: `pull_request` and
  `push` to `main`, no path filters, no `continue-on-error`, no `if:` that
  can skip a lint job, required status check, caller
  `permissions: contents: read`.
- **C2.** Fail closed: non-zero exit on error, on unreadable or missing
  input, and on an empty scan set.
- **C3.** The freshness "docs or CI only" skip is limited to the age
  check, still requires a valid `data_as_of`, and uses the changed-files
  rule in section B. If unsure, apply the strict path.
- **C4.** Link-check time-outs fail the job, except a host on the dated
  "unreachable from CI" list, which is recorded and is never a
  successful link.
- **C5.** gitleaks ranges are as in section B (pull-request range, push
  to `main`, and a one-time full-history scan on first adoption).
- **C6.** Already required and sufficient as written in section B:
  workflow-level `contents: read`, no `pull_request_target`, no
  `write-all`, every action pinned to a 40-hex SHA,
  `persist-credentials: false`, no secrets, `${{ }}` via `env:`, no
  publish / deploy / push step, reusable workflow called at a 40-hex SHA.

### Tests

Each rule above has a test per evasion class named in P6 (and the phone,
email, address, child-marker, hidden-notice, path-filter, and
`continue-on-error` cases). Each gate has a mutation test: in a clean
export, breaking the gate must fail the test or the build. A test must
show that CI logs never contain a raw POPIA match (P9).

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

- Only `changes/RFC-WD-006.md` and the `STATUS.md` row are added by this
  record (plus the merge of `main` that already carries RFC-WD-007).
- `python3 -m unittest discover -s tests -v` still passes.
- This record does not edit `robots.txt`, noindex, CSP, CNAME, or site
  pages.
- No absolute machine paths, agent names, secrets or private-person
  personal information in the diff, and no internal message identifiers
  in the public text of this record.

**Later implementation (not this pull request):**

1. The kit renders the required chrome from a pin, and a mutation that
   drops the notice, CSP meta, `data_as_of` banner, backlink (non-hub),
   or canonical licence line fails a test.
2. `indexable` defaults false; with it false, `sitemap.xml` and `llms.txt`
   are not written.
3. The reusable workflow runs the checks; each gate meets the acceptance
   criteria, with evasion-class and mutation tests; actions are
   SHA-pinned; permissions are read-only; no publish step; `changes/` is
   preserved.
4. Existing site tests still pass; the review kit is clean; noindex and
   `Disallow: /` are unchanged.

## Rollback

Git, as in section D. After RFC-WD-007, revert onto current `main`, not
back to `2555166b`. Snapshot tag `snapshot-2026-12-05-pre-wd8` remains on
`2555166b` as history.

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

- Live site pages, CSP, GoatCounter (RFC-WD-003), and indexing.
- `LICENSE`, `LICENSE-DATA`, `COMMERCIAL.md`, and the README Licence
  section, already changed on `main` by RFC-WD-007. This record does not
  edit them.
- RFC-WD-004 (shared SA geography key) and any geography or open-data
  work.
- MediaWatch's missing Watch-network backlink and any "DEV" banner
  wording: fixed at adoption, not in this pull request.
- CONVENTIONS.md, fact-label alignment, and weekday sweep changes named
  in the wider programme plan.
- Host and DNS exposures, the apex site, stub-repository archival, and
  data-source expansion change records.

## Approval

The owner authorised drafting this RFC and opening its pull request on
5 Dec 2026. That decision is not a merge, implementation, publish or
indexing GO. Two plain PASS reviews on the same head are required before
any merge GO. Implementation of the kit is blocked until the acceptance
criteria above are met. Each consumer adoption, any publish, and any
indexing change each need their own quoted owner GO naming that change
and the exact head. A GO about something else, silence, or another
reviewer's approval is not a GO. This RFC does not write a CAB.

Outcome (to be filled by the implementation): SUCCEEDED / FAILED.
