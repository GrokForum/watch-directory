# RFC-WD-008 — Next shared reference sources for the watch hub: denominators, wards, aliases and a discovery index

**Status:** DRAFT (RFC only). Branch `rfc/WD-008-next-sources`. Draft pull request open for review. Not merged. Merge needs two plain PASS verdicts on the same head and the owner's GO. Where a source can expose a private person, the POPIA reviewer must also pass it.
**Environment:** DEV. Documentation only: this RFC file and one STATUS row. It adds no host, dataset, pin, collector or code, and it changes no built page, workflow, robots file, CNAME or setting. It does not point at a production host, database, mailbox or DNS.
**Pre-change SHA (rollback base):** `2555166b0bbed4b3604a7b8ee1917e365ed814f6` (`origin/main` when this RFC started, 5 Dec 2026 (Africa/Johannesburg)).
**Date:** 5 Dec 2026 (Africa/Johannesburg)
**Repo:** https://github.com/GrokForum/watch-directory (PUBLIC).
**Owner ask:** owner GO `t1077u`, 5 Dec 2026, relayed by the orchestrator: draft the next data-source RFC for this portal. Standing mandate (2 Dec 2026): the portals keep growing, with new public sources and a complete record, until they cannot grow further.
**Numbering:** `RFC-WD-008` is the next free id on `origin/main` at the pre-change SHA. It is provisional if another open pull request takes the same id first.
**Builds on:** RFC-WD-004 (shared SA geography key, MDB codes, SAPS crosswalk, data contract, static open-data downloads) and the five portals' own source registers. RFC-WD-004 already covers the MDB data portal, the DPME ArcGIS layer and the SAPS boundary page; this RFC does not repeat them. Ids RFC-WD-006 and RFC-WD-007 belong to open pull requests, so this file uses 008.

Rollback is git: close the pull request, or check out the pre-change SHA. Nothing live changes.

## Goal

The hub is where "the same place" and "the same organ of state" are defined once for all portals. This RFC proposes the next six shared reference sources: two population denominators, the official ward and party universe, an alias source for renames, a discovery index to test that no official dataset was skipped, and a second municipal list. None publishes a person's data. Each makes every portal's completeness check stronger and more uniform.

## What changes, what stays

- **Changes:** `changes/RFC-WD-008.md` (this file) and one row in `STATUS.md`.
- **Stays:** every build input, host list, pin, schema, workflow, licence file, `robots.txt` (Disallow all), `noindex`, DRAFT markers and the live site. No source below is wired by this RFC.
- **Gates unchanged:** a new host, dataset or pin each needs a dedicated reviewed change and a named owner GO (it-project: no change without a name).

## How to read the cards

Probe method for every card: HTTPS with TLS verification on, one request per URL, an identifying User-Agent (project name, site URL, privacy contact), `robots.txt` read for the host before any further request, no login, no paywall bypass, no header spoofing. Checked 5 Dec 2026, Africa/Johannesburg. Nothing was downloaded into this repository.

Status vocabulary: `Proposed` (checked as far as the card says, nothing wired); `Blocked / needs access fix` (reachable only with a TLS or WAF problem; verified TLS is never relaxed and no scripted-access block is bypassed); `Unverified` (could not be reached from this network on the probe date; the card says what Phase 0 must do). A card never states a licence it did not read: where terms still have to be quoted, the card says so.

## Summary of proposals

| ID | Source | Adds | Access | Effort | Risk |
|---|---|---|---|---|---|
| WD-N1 | Stats SA, Census 2022 municipal results | One population denominator, by municipality, for every portal | Files and PDF | M | Medium |
| WD-N2 | Stats SA, Mid-year population estimates 2026 (P0302), national and provincial | Annual provincial population series; shared with CrimeWatch | PDF | S | Low |
| WD-N3 | IEC results portal: party registration, ward councillor and voters' roll statistics, and 2026 election results | Official ward and party universe (about 4,488 wards) for PoliticianWatch and the geography key | Files, HTML | M | Medium |
| WD-N4 | Wikidata, place names, aliases and renames (CC0) | Alias and rename table for places and organs of state | Bulk dump only | M | Medium |
| WD-N5 | data.gov.za open data catalogue (discovery index) | Index of national official datasets, used to test whether the portals missed a source | Catalogue API | S | Unverified |
| WD-N6 | National Treasury, Municipal Money municipality list (cross-check only) | Treasury's own list of municipalities, to reconcile with the MDB code set | JSON API | S | Low |

## Source cards

#### WD-N1 — Stats SA, Census 2022 municipal results

| Field | Value |
|---|---|
| URL | https://census.statssa.gov.za/ (HTTP 200, 57,280 bytes) |
| What it adds | Municipal-level counts keyed to the shared MDB municipal code from RFC-WD-004: per-capita tender and spending views (TenderWatch, PublicFunds), rate denominators below province (CrimeWatch, where a police precinct maps to municipalities), and councillor-to-resident ratios (PoliticianWatch). It is the only official census-based denominator at municipal level. |
| Licence / terms of reuse | T-OFF (official). No reuse licence found on the landing page text. Stats SA terms must be quoted in Phase 0. Until then: cite and link; publish derived ratios only after the terms are read. |
| Access method | Static downloads and PDFs listed on the census site. Exact file URLs are not recorded here and are `to verify` in Phase 0. No API was found. |
| robots.txt and terms checked (5 Dec 2026) | `census.statssa.gov.za/robots.txt` HTTP 404 (no restrictions published). The sister host `www.statssa.gov.za` publishes `User-agent: *` with no Disallow read, but its HTML is a scripted-access shell, so use files only. |
| Refresh cadence | Decennial census; any official adjustment is a new file. Check quarterly. |
| POPIA exposure | No private person; municipal aggregates. Small-area cells are not requested. |
| Effort | M (key crosswalk and a typed check). |
| Risk | Medium. 2022 counts predate the 2026 municipal boundaries; the 2021 and 2026 MDB code sets must be reconciled first (RFC-WD-004 Phase 0, item 4) and the denominator must name its vintage. |
| Status | Proposed (RFC only; not ingested; needs source-reviewer approval and an owner GO per phase) |

#### WD-N2 — Stats SA, Mid-year population estimates 2026 (P0302), national and provincial

| Field | Value |
|---|---|
| URL | https://www.statssa.gov.za/publications/P0302/P03022026.pdf (HTTP 200, 3,895,233 bytes; embargoed until 30 Jul 2026) |
| What it adds | One provincial and national population series for the whole network, so portals stop using different denominators. CrimeWatch proposes the same file (RFC-016, CW-N5); the hub holds it once in the shared data contract. |
| Licence / terms of reuse | T-OFF. Same Stats SA terms question as WD-N1. |
| Access method | Direct PDF download; HTML is a scripted-access shell. |
| robots.txt and terms checked (5 Dec 2026) | `www.statssa.gov.za/robots.txt` HTTP 200, `User-agent: *`, no Disallow read. |
| Refresh cadence | Annual (July). |
| POPIA exposure | No private person. |
| Effort | S |
| Risk | Low. Series changes between releases; each use names the release. |
| Status | Proposed (RFC only; not ingested; needs source-reviewer approval and an owner GO per phase) |

#### WD-N3 — IEC results portal: party registration, ward councillor and voters' roll statistics, and 2026 election results

| Field | Value |
|---|---|
| URL | https://results.elections.org.za/home/downloads/party-funding-reports (HTTP 200, shows the portal navigation); statistics pages: https://www.elections.org.za/pw/StatsData/Political-Parties-Statistics , https://www.elections.org.za/pw/StatsData/List-Of-Current-Ward-Councillors , https://www.elections.org.za/pw/StatsData/Voter-Registration-Statistics |
| What it adds | The official ward list and current ward councillor statistics give the hub an independent count of wards, a check on the MDB ward total of 4,488 recorded in RFC-WD-004, and the party registration list as the universe for party names used by PoliticianWatch. Results data by municipality ties election outcomes to the same municipal key. |
| Licence / terms of reuse | T-OFF. The portal footer links Copyright and Disclaimer pages; the text was not read in this round and must be quoted in Phase 0. |
| Access method | HTML pages and downloadable PDF or Excel files; the party-funding selector is script driven, so exact file URLs are `to verify`. No API found. Where a file link is not stable, manual drop. |
| robots.txt and terms checked (5 Dec 2026) | `results.elections.org.za/robots.txt` and `www.elections.org.za/robots.txt` HTTP 200: `User-agent: *` is not disallowed; Disallow `/` applies only to named AI crawlers (Amazonbot, Applebot-Extended, Bytespider and others). We use our own identifying agent. |
| Refresh cadence | Statistics pages change with registrations and by-elections; check weekly. Election results are event driven. |
| POPIA exposure | Ward councillor lists name public office-bearers in their public role (role, ward, party only). No candidate contact details, home ward addresses or ID numbers. Voters' roll statistics are aggregates; no individual voter data is requested. |
| Effort | M |
| Risk | Medium. Ward counts move with by-elections and with the 2026 boundary reconciliation; each count names its date. One Kopanong-type court stay can change the municipal count. |
| Status | Proposed (RFC only; not ingested; needs source-reviewer approval and an owner GO per phase) |

#### WD-N4 — Wikidata, place names, aliases and renames (CC0)

| Field | Value |
|---|---|
| URL | https://www.wikidata.org/ (HTTP 200); bulk dumps are published by the Wikimedia dumps service |
| What it adds | SAPS station renames and ambiguous names (RFC-WD-004 names Makhanda, Nxuba, KwaMaqoma and several duplicated town names) need an alias table. Wikidata holds multilingual labels, former names and cross-identifiers for most municipalities and towns. It supplements, and never replaces, the hand-reviewed alias table built from SAPS and MDB releases. |
| Licence / terms of reuse | CC0 1.0 public-domain dedication for Wikidata structured data (Wikimedia project policy). The licence page was not re-read in this round; quote it in Phase 0. |
| Access method | Bulk dump only, not live crawling. The `robots.txt` as served disallows `/wiki/Special:EntityData/` and `/w/api.php` for generic agents, so those routes are not used. |
| robots.txt and terms checked (5 Dec 2026) | `www.wikidata.org/robots.txt` HTTP 200. Tested with the Python standard-library parser on 5 Dec 2026: `/wiki/Special:EntityData/Q258.json`, `/w/api.php?action=wbgetentities` and `/w/index.php` are all not allowed for a generic agent. The dump host was not probed this round. |
| Refresh cadence | Dumps are weekly; use a pinned dump, refreshed quarterly. |
| POPIA exposure | Only places and organs of state are extracted. People entities are excluded by rule (no human-instance items) so no private person enters the repository. |
| Effort | M (filter a dump to South African administrative places). |
| Risk | Medium. Community-edited, so every alias used must be confirmed against an official release before it joins the key; an unconfirmed alias is a candidate only. Dump size is large. |
| Status | Proposed (RFC only; not ingested; needs source-reviewer approval and an owner GO per phase) |

#### WD-N5 — data.gov.za open data catalogue (discovery index)

| Field | Value |
|---|---|
| URL | https://data.gov.za/ (no TLS handshake from this network on 5 Dec 2026) |
| What it adds | A discovery index: a list of the national datasets government itself has published, to compare with each portal's source register. It is how the hub shows a reader that no listed official dataset in a portal's field was skipped. |
| Licence / terms of reuse | Per-dataset licences; the catalogue's own terms are `to verify`. Not read. |
| Access method | Catalogue listing, if the host can be reached with verified TLS. No scraping of dataset content. |
| robots.txt and terms checked (5 Dec 2026) | Not read: the connection failed at the TLS handshake (`unexpected eof`), so neither robots.txt nor terms could be checked. |
| Refresh cadence | Monthly check of the catalogue index. |
| POPIA exposure | Catalogue metadata only. |
| Effort | S once reachable. |
| Risk | Unverified. If it stays unreachable with verified TLS, drop the card. TLS is never relaxed. |
| Status | Unverified (could not be reached from this network on 5 Dec 2026; Phase 0 retries from a second network) |

#### WD-N6 — National Treasury, Municipal Money municipality list (cross-check only)

| Field | Value |
|---|---|
| URL | https://municipalmoney.gov.za/ (HTTP 200); the API is already in the PublicFunds source register as `muni_api` |
| What it adds | An independent universe for municipalities (257 is the widely published figure, not read from a primary file in this RFC; `to reconcile` with the MDB 2026 file) so the hub's municipal key is checked against a second official list, not only the MDB. |
| Licence / terms of reuse | Registered in the PublicFunds register; terms recorded there. This card adds no new terms question. |
| Access method | Existing JSON API access. The hub reads the list file published by PublicFunds, not the API directly. |
| robots.txt and terms checked (5 Dec 2026) | `municipalmoney.gov.za/robots.txt` HTTP 200, `User-agent: *`, `Crawl-Delay: 120`. Any direct fetch must wait 120 seconds between requests. |
| Refresh cadence | Weekly check, as `muni_api`. |
| POPIA exposure | None; municipalities only. |
| Effort | S |
| Risk | Low. A mismatch between the Treasury list and the MDB list is a finding, not an error. |
| Status | Proposed (RFC only; not ingested; needs source-reviewer approval and an owner GO per phase) |

## Completeness check (expected universe and row counts)

Per the 26 Nov 2026 lesson, a source is not done until its output is compared with the expected universe, any shortfall is reported rather than dropped, and every published figure carries a per-source citation. Each phase below must ship these checks as a failing gate, not a note.

| Source | Expected universe | Expected rows or counts | Check that must fail the build |
|---|---|---|---|
| WD-N1 | Every municipality in the reconciled MDB set | One census population per municipality code (257 is the widely published 2021 figure and is not read from a primary file in this RFC; the count is set from the MDB file in RFC-WD-004 Phase 0) | Missing code is `null`, never 0; the sum of municipal populations is compared with the national census total and the difference reported |
| WD-N2 | 9 provinces plus national | 10 values | Provincial sum equals the national value within the release's stated rounding |
| WD-N3 | Wards in the MDB 2026 file | The ward total (4,488 per RFC-WD-004) compared with the IEC ward councillor statistics and the MDB file; vacancies counted | Three-way count (MDB, IEC, gazette) printed with dates; any gap listed by ward code |
| WD-N4 | Every alias used by any portal | One row per alias with an official-release citation | An alias without an official citation is excluded from the key |
| WD-N5 | The catalogue's South African datasets in each portal's field | Count of catalogue datasets per portal field, minus those in that portal's register | The difference is listed in each portal's register under "seen, not used", never silently dropped |
| WD-N6 | Municipalities | Treasury list count against the MDB count | Both counts printed; mismatches listed by code |

Across the RFC: the hub's dataset cards (RFC-WD-004) must carry the source id, retrieval date, file hash and licence line for each of these sources before any file is published.

## POPIA

No private person in any card. WD-N3 names ward councillors only as public office-bearers (role, ward, party); no contact or residence details. WD-N4 excludes people entities by rule. **POPIA verdict for this RFC text: PASS (no personal information in the file).** A POPIA review is required before WD-N3 publishes any councillor-level file.

## Considered, not proposed

- **OpenStreetMap extract (ODbL)** for police-station points: not proposed; SAPS boundary spatial data carries a state-copyright notice (RFC-WD-004) and mixing sources would blur provenance.
- **Commercial geodata and address databases**: out of scope (paid, and addresses are personal information).
- **Social-media geography tags**: not a source.

## Phases (each a separate reviewed pull request and a separate named owner GO)

| Phase | Content | New hosts or pins? |
|---|---|---|
| 0 | Quote the Stats SA, IEC and Wikidata terms; retry WD-N5 from another network; confirm file URLs | None |
| 1 | WD-N2 and WD-N6: typed expected values and the count gates | `www.statssa.gov.za` pin; Municipal Money list via the PublicFunds file |
| 2 | WD-N1: census table keyed to MDB codes, after the RFC-WD-004 count reconciliation | `census.statssa.gov.za` |
| 3 | WD-N3: ward and party counts; POPIA review | `results.elections.org.za`, `www.elections.org.za` |
| 4 | WD-N4: pinned dump, alias candidates; WD-N5 only if reachable | Wikimedia dump host; `data.gov.za` |

## Success (for this RFC)

- Every card has a URL, terms line, access method, robots and terms result, cadence, POPIA line, effort and risk.
- Every figure and date quoted here was read from the named source on the probe date, or is marked `to verify`.
- Reviewers can reproduce each probe with one request per URL.
- The completeness section names a universe and a count for every proposed source.
- No file other than this RFC and one STATUS row changes.

## Open questions for the owner

1. Approve or decline each card, and the order (proposed: WD-N2, WD-N6, WD-N1, WD-N3, WD-N4, WD-N5).
2. WD-N4: may community-edited aliases be used as candidates, with official confirmation required before they enter the key?
3. WD-N5: if `data.gov.za` stays unreachable with verified TLS, drop it?

## Seen, not touched

- `data.gov.za` and `web.archive.org` closed the connection at the TLS handshake from this network on 5 Dec 2026; no workaround was attempted.
- The MDB data portal publishes `Crawl-delay: 60` and disallows `/sites/`, `/admin/`, `/sessions/`, `/groups/`; RFC-WD-004's loader must honour it.

## Approval

This RFC grants no push of code, merge, deploy or ingest. The owner's GO of 5 Dec 2026 covers drafting only.

| Role | Name | Head approved | Date | Result |
|---|---|---|---|---|
| Author | author bot | | | |
| Reviewer A | reviewer | | | |
| Reviewer B | reviewer | | | |
| POPIA reviewer | reviewer | | | |
| Change authority | Owner | | | |
