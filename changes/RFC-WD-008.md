# RFC-WD-008 — Next shared reference sources for the watch hub: denominators, wards, aliases and a discovery index

**Status:** DRAFT (RFC only). Branch `rfc/WD-008-next-sources`. Draft pull request open for review. Not merged. Merge needs two plain PASS verdicts on the same head and the owner's GO. Where a source can expose a private person, the POPIA reviewer must also pass it.
**Environment:** DEV. Documentation only: this RFC file and one STATUS row. It adds no host, dataset, pin, collector or code, and it changes no built page, workflow, robots file, CNAME or setting. It does not point at a production host, database, mailbox or DNS.
**Pre-change SHA (rollback base):** `1f52822d89d016dd853354f14680cad1eebbf6b9` (`origin/main` when this revision was merged forward, 6 Dec 2026, Africa/Johannesburg).
**Date:** 5 Dec 2026 (Africa/Johannesburg)
**Repo:** https://github.com/GrokForum/watch-directory (PUBLIC).
**Owner ask:** owner GO `t1077u`, 5 Dec 2026, relayed by the orchestrator: draft the next data-source RFC for this portal. Standing mandate (2 Dec 2026): the portals keep growing, with new public sources and a complete record, until they cannot grow further. Owner decisions `t1119u`, 6 Dec 2026 (03:51, Africa/Johannesburg), applied in this revision: use the best source order; flag and mask UNODC data if its terms require permission; mark on the site why a source is not bot-available; show refusals; this is not a manual-intervention exercise.
**Numbering:** `RFC-WD-008` is the next free id on `origin/main` (the latest merged is `RFC-WD-007`; `RFC-WD-009` belongs to an open pull request). It is provisional if another open pull request takes `RFC-WD-008` first.
**Builds on:** RFC-WD-004 (shared SA geography key, MDB codes, SAPS crosswalk, data contract, static open-data downloads) and the five portals' own source registers. RFC-WD-004 already covers the MDB data portal, the DPME ArcGIS layer and the SAPS boundary page; this RFC does not repeat them. `RFC-WD-006` and `RFC-WD-007` are merged; `RFC-WD-009` belongs to an open pull request, so this file keeps 008.

Rollback is git: close the pull request, or check out the pre-change SHA. Nothing live changes.

## Goal

The hub is where "the same place" and "the same organ of state" are defined once for all portals. This RFC proposes the next six shared reference sources: two population denominators, the official ward and party universe, an alias source for renames, a discovery index to test that no official dataset was skipped, and a second municipal list. None publishes a person's data. Each makes every portal's completeness check stronger and more uniform.

## Scope rule: bots only, no manual steps

This is not a manual-intervention exercise. A source is in scope only if a bot can reach it publicly, with verified TLS, inside `robots.txt` and the published terms. This RFC proposes **no** data-sharing request, permission email, clean-copy request, manual export, manual drop, manual lookup or hand-typed value in the published data for any source (typed expected-value files named in this RFC are test fixtures only: the bot extracts the values and the fixture is compared with that extraction; no person types a published value). Where a bot cannot reach a source, the RFC does not try to fix that: it records the reason, shows it on the DRAFT site, and re-checks it on every run. Verified TLS is never relaxed, and no refusal, challenge or block is bypassed.

## Source order and why

The order is chosen by five tests, applied in this sequence: (1) a bot can reach the source today with verified TLS and inside `robots.txt`; (2) the publisher is official or an established research body; (3) the format is machine-readable (API or Excel or CSV before PDF before HTML); (4) it closes a stated completeness gap for this portal; (5) it carries the least personal-information exposure. A source that fails test 1 is placed last and is shown on the site as not bot-available; it is not worked around.

| Rank | ID | Why it is here |
|---|---|---|
| 1 | WD-N6 | Official Treasury JSON API, already registered, reachable; a second municipal list is the cheapest check on the shared key (crawl delay 120 s honoured). |
| 2 | WD-N2 | Reachable official PDF; one provincial series for every portal; shared with the CrimeWatch RFC. |
| 3 | WD-N3 | Reachable official IEC pages and files; an independent ward and party universe. Some files may show `no_file_links`. |
| 4 | WD-N1 | Reachable census site; the best municipal denominator, but file links are not yet known to a bot. |
| 5 | WD-N4 | Reachable dump host and CC0 data; community-edited, large, and used only as alias candidates. |
| 6 | WD-N5 | Fails TLS: shown as not bot-available; nothing proposed to get past it. |

## Bot-access notices on the DRAFT site

Each URL that this RFC uses gets a `bot_access` record in the portal's source register, rewritten on every scheduled run by the bot itself: `source_id`, `url`, `state`, `http_status` (or `null`), `detail`, `checked_at` (ISO 8601 with the +02:00 offset). A source may have more than one URL and more than one state: for Stats SA, the PDF release file is `reachable` and the HTML pages are `refused`, and those are separate records. `state` is one of `reachable`, `refused` (an HTTP 4xx or a script challenge), `tls_failed` (verified TLS could not be established), `server_error` (an HTTP 5xx), `robots_disallowed` (the host's `robots.txt` returns a 5xx, or a redirect that ends in a 5xx, and is treated as a full disallow under RFC 9309), `no_file_links` (page reachable, but it exposes no file link to a script) or `terms_restricted` (terms require permission). The DRAFT site renders a `Source availability` panel from these records. Notice and refusal texts on that panel are written by the bot from the current records on each run; they are not shipped as fixed copy in this RFC. The probe results quoted here were taken from one network on the dates given; a later run, or a run from another network, may differ, and the site shows the latest record. Any state other than `reachable` renders a visible note with the status code or failure, the date checked and the reason, and the data that URL would have supplied is shown as `not available to the bot`, never as zero. Failing gate: the build fails if a URL used by a proposed source has no `bot_access` record dated within 7 days, if a note is missing for a non-reachable URL, or if any published figure traces to a URL whose state is not `reachable`. A refused HTML page on the same host does not fail a figure taken from a reachable file at a different URL. A change of state is recorded automatically; going from `refused` to `reachable` does not connect the source, which still needs its own reviewed change.

| Source | State | Checked | Note shown on the DRAFT site |
|---|---|---|---|
| Stats SA PDF release files (WD-N2) | `reachable` | 5 Dec 2026 (Africa/Johannesburg) | The mid-year population PDF returned HTTP 200 and is the source used. A refused HTML page on the same host does not fail a figure taken from this file. |
| Stats SA HTML pages (WD-N1, WD-N2) | `refused` | 6 Dec 2026 03:57 (Africa/Johannesburg) | Stats SA's web pages refuse automated requests: the server returned a 212-byte script challenge page (HTTP 200) instead of the page. The terms page could not be read. |
| `data.gov.za` (WD-N5) | `tls_failed` | 6 Dec 2026 03:57 (Africa/Johannesburg) | data.gov.za could not be reached: the secure connection closed during the handshake (OpenSSL: unexpected eof while reading). We do not disable certificate checks. The comparison with the national dataset catalogue is therefore not available to the bot. |
| Census 2022 files (WD-N1), IEC files (WD-N3) | `no_file_links` where it applies | set per run | `<source>`: the page was reachable but exposes no file link to a script, so no figure from this file is shown. |

## What changes, what stays

- **Changes:** `changes/RFC-WD-008.md` (this file) and one row in `STATUS.md`.
- **Stays:** every build input, host list, pin, schema, workflow, licence file, `robots.txt` (Disallow all), `noindex`, DRAFT markers and the live site. No source below is wired by this RFC.
- **Gates unchanged:** a new host, dataset or pin each needs a dedicated reviewed change and a named owner GO (it-project: no change without a name).

## How to read the cards

Probe method for every card: HTTPS with TLS verification on, one request per URL, an identifying User-Agent (project name, site URL, privacy contact), `robots.txt` read for the host before any further request, no login, no paywall bypass, no header spoofing. Checked 5 Dec 2026, Africa/Johannesburg; the bot-access states in the notices table and every refusal were re-checked on 6 Dec 2026 (Africa/Johannesburg). All probes in this RFC were made from one network. Nothing was downloaded into this repository.

Status vocabulary: `Proposed` (reachable by a bot; nothing wired); `Not bot-available` (a bot cannot reach it today: the card gives the exact state and the site shows it; the card is kept only so the gap is visible, and no step is proposed to get past it); `Terms-restricted` (reachable, but its terms require permission, so data stays masked). A card never states a licence it did not read: where a terms page was not readable, the card says so and the bot fetches and stores the terms text itself in Phase 1 (URL, date, hash).

## Summary of proposals

| ID | Source | Adds | Access | Effort | Risk |
|---|---|---|---|---|---|
| WD-N1 | Stats SA, Census 2022 municipal results | One population denominator, by municipality, for every portal | Files and PDF | M | Medium |
| WD-N2 | Stats SA, Mid-year population estimates 2026 (P0302), national and provincial | Annual provincial population series; shared with CrimeWatch | PDF | S | Low |
| WD-N3 | IEC results portal: party registration, ward councillor and voters' roll statistics, and 2026 election results | Official ward and party universe (about 4,488 wards) for PoliticianWatch and the geography key | Files, HTML | M | Medium |
| WD-N4 | Wikidata, place names, aliases and renames (CC0) | Alias and rename table for places and organs of state | Bulk dump only | M | Medium |
| WD-N5 | data.gov.za open data catalogue (discovery index) | Index of national official datasets, used to test whether the portals missed a source | Catalogue API | S | Not bot-available today |
| WD-N6 | National Treasury, Municipal Money municipality list (cross-check only) | Treasury's own list of municipalities, to reconcile with the MDB code set | JSON API | S | Low |

## Source cards

#### WD-N1 — Stats SA, Census 2022 municipal results

| Field | Value |
|---|---|
| URL | https://census.statssa.gov.za/ (HTTP 200, 57,280 bytes) |
| What it adds | Municipal-level counts keyed to the shared MDB municipal code from RFC-WD-004: per-capita tender and spending views (TenderWatch, PublicFunds), rate denominators below province (CrimeWatch, where a police precinct maps to municipalities), and councillor-to-resident ratios (PoliticianWatch). It is the only official census-based denominator at municipal level. |
| Licence / terms of reuse | T-OFF (official). No reuse licence found on the landing page text. The bot fetches the census site's terms or disclaimer text in Phase 0 if a page is linked; the www.statssa.gov.za terms page is refused. Until stored: cite and link; publish derived ratios only after a terms text is stored. |
| Access method | Static downloads and PDFs listed on the census site, if the bot can list them with a plain GET. File URLs are not recorded here; if the pages expose none, the card shows `no_file_links` and nothing else is tried. No API was found. |
| robots.txt and terms checked (5 Dec 2026) | `census.statssa.gov.za/robots.txt` HTTP 404 (no restrictions published). The sister host `www.statssa.gov.za` publishes `User-agent: *` with no Disallow read, but its HTML is refused to a bot, so files only. |
| Bot access on the DRAFT site (6 Dec 2026) | `reachable` for `census.statssa.gov.za` (HTTP 200). File links not yet enumerated: the bot lists them by plain GET in Phase 1, and shows `no_file_links` if none is exposed. `refused` for www.statssa.gov.za HTML pages (script challenge, 6 Dec 2026 03:57 (Africa/Johannesburg)). |
| Refresh cadence | Decennial census; any official adjustment is a new file. Check quarterly. |
| POPIA exposure | No private person; municipal aggregates. Small-area cells are not requested. |
| Effort | M (key crosswalk and a typed check). |
| Risk | Medium. 2022 counts predate the 2026 municipal boundaries; the 2021 and 2026 MDB code sets must be reconciled first (RFC-WD-004 Phase 0, item 4) and the denominator must name its vintage. |
| Status | Proposed (RFC only; not ingested; needs source-reviewer approval and an owner GO per phase) |

#### WD-N2 — Stats SA, Mid-year population estimates 2026 (P0302), national and provincial

| Field | Value |
|---|---|
| URL | https://www.statssa.gov.za/publications/P0302/P03022026.pdf (HTTP 200, 3,895,233 bytes; embargoed until 30 Jul 2026) |
| What it adds | One provincial and national population series for the whole network, so portals stop using different denominators. CrimeWatch proposes the same file (RFC-018, CW-N5; RFC-016 on that repo is the health-line change); the hub holds it once in the shared data contract. |
| Licence / terms of reuse | T-OFF. Same Stats SA position as WD-N1: the terms page is refused to a bot; cite and link. |
| Access method | Direct PDF download; HTML pages are refused to a bot. |
| robots.txt and terms checked (5 Dec 2026) | `www.statssa.gov.za/robots.txt` HTTP 200, `User-agent: *`, no Disallow read. |
| Bot access on the DRAFT site (6 Dec 2026) | `reachable`: HTTP 200, TLS verified, `robots.txt` allows the path (checked 5 Dec 2026; the bot re-checks on every run and rewrites the record). The www.statssa.gov.za HTML pages are `refused` (script challenge, 6 Dec 2026 03:57 (Africa/Johannesburg)); only the PDF file is used. |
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
| Licence / terms of reuse | T-OFF. The portal footer links Copyright and Disclaimer pages; the text was not read in this round and are fetched by the bot in Phase 0 and quoted in the register. |
| Access method | HTML pages and downloadable PDF or Excel files listed on them. Where a file link is not stable or is only produced by a script, the site shows `no_file_links` for that file; nothing is driven through the script front end. No API found. |
| robots.txt and terms checked (5 Dec 2026) | `results.elections.org.za/robots.txt` and `www.elections.org.za/robots.txt` HTTP 200: `User-agent: *` is not disallowed; Disallow `/` applies only to named AI crawlers (Amazonbot, Applebot-Extended, Bytespider and others). We use our own identifying agent. |
| Bot access on the DRAFT site (6 Dec 2026) | `reachable` (HTTP 200) for the portal and statistics pages. The party-funding style selector is script driven: where the bot cannot list files with a plain GET the site shows `no_file_links` for that file. |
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
| Licence / terms of reuse | CC0 1.0 public-domain dedication for Wikidata structured data (Wikimedia project policy). The bot fetches the licence page text in Phase 0 and stores it with its date and hash. |
| Access method | Bulk dump only, not live crawling. The `robots.txt` as served disallows `/wiki/Special:EntityData/` and `/w/api.php` for generic agents, so those routes are not used. |
| robots.txt and terms checked (5 Dec 2026) | `www.wikidata.org/robots.txt` HTTP 200. Tested with the Python standard-library parser on 5 Dec 2026: `/wiki/Special:EntityData/Q258.json`, `/w/api.php?action=wbgetentities` and `/w/index.php` are all not allowed for a generic agent, so only the dump host is used. `dumps.wikimedia.org` returned HTTP 200 for the directory and HTTP 404 for `robots.txt` on 6 Dec 2026. |
| Bot access on the DRAFT site (6 Dec 2026) | `reachable`: the Wikimedia dumps host answered HTTP 200 (https://dumps.wikimedia.org/wikidatawiki/entities/, checked 6 Dec 2026) and publishes no `robots.txt` (HTTP 404). The `www.wikidata.org` API and `Special:EntityData` routes are disallowed by its `robots.txt` and are not used. |
| Refresh cadence | Dumps are weekly; use a pinned dump, refreshed quarterly. |
| POPIA exposure | Only places and organs of state are extracted. People entities are excluded by rule (no human-instance items) so no private person enters the repository. |
| Effort | M (filter a dump to South African administrative places). |
| Risk | Medium. Community-edited, so every alias used must be confirmed against an official release before it joins the key; an unconfirmed alias is a candidate only. The Wikimedia dumps directory (https://dumps.wikimedia.org/wikidatawiki/entities/, HTTP 200 on 6 Dec 2026 04:41, Africa/Johannesburg) lists `latest-all.json.bz2` at 104,191,333,713 bytes (2 Dec 2026 11:18 on that directory) and a narrower `latest-truthy.nt.bz2` at 868,053,274 bytes (4 Dec 2026 23:19). The implementing pull request pins one dump by file name, listing date and size. |
| Status | Proposed (RFC only; not ingested; needs source-reviewer approval and an owner GO per phase) |

#### WD-N5 — data.gov.za open data catalogue (discovery index)

| Field | Value |
|---|---|
| URL | https://data.gov.za/ (no TLS handshake from this network on 5 Dec 2026) |
| What it adds | A discovery index: a list of the national datasets government itself has published, to compare with each portal's source register. It is how the hub shows a reader that no listed official dataset in a portal's field was skipped. |
| Licence / terms of reuse | Per-dataset licences; the catalogue's own terms are `to verify`. Not read. |
| Access method | Catalogue listing, only if the host can be reached with verified TLS on a later run. No scraping of dataset content. |
| robots.txt and terms checked (5 Dec 2026) | Not read: the connection failed at the TLS handshake (`unexpected eof`), so neither `robots.txt` nor terms could be read. |
| Bot access on the DRAFT site (6 Dec 2026) | `tls_failed`: the TLS handshake ended with `unexpected eof while reading` (OpenSSL), checked 6 Dec 2026 03:57 (Africa/Johannesburg). Shown on the site; certificate checks are not disabled. |
| Refresh cadence | Monthly check of the catalogue index. |
| POPIA exposure | Catalogue metadata only. |
| Effort | S once reachable. |
| Risk | Not bot-available today. While it stays unreachable with verified TLS the site shows the notice and the discovery comparison for this portal is `not available to the bot`. TLS is never relaxed. |
| Status | Not bot-available today (`tls_failed`): shown on the site and re-checked on every run |

#### WD-N6 — National Treasury, Municipal Money municipality list (cross-check only)

| Field | Value |
|---|---|
| URL | https://municipalmoney.gov.za/ (HTTP 200); the API is already in the PublicFunds source register as `muni_api` |
| What it adds | An independent universe for municipalities (257 is the widely published figure, not read from a primary file in this RFC; `to reconcile` with the MDB 2026 file) so the hub's municipal key is checked against a second official list, not only the MDB. |
| Licence / terms of reuse | Registered in the PublicFunds register; terms recorded there. This card adds no new terms question. |
| Access method | Existing JSON API access. The hub reads the list file published by PublicFunds, not the API directly. |
| robots.txt and terms checked (5 Dec 2026) | `municipalmoney.gov.za/robots.txt` HTTP 200, `User-agent: *`, `Crawl-Delay: 120`. Any direct fetch must wait 120 seconds between requests. |
| Bot access on the DRAFT site (6 Dec 2026) | `reachable`: HTTP 200, TLS verified, `robots.txt` allows the path (checked 5 Dec 2026; the bot re-checks on every run and rewrites the record). |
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
| WD-N5 | The catalogue's South African datasets in each portal's field | Count of catalogue datasets per portal field, minus those in that portal's register; while the state is `tls_failed` the value is `not available to the bot` | The difference is listed in each portal's register under `seen, not used`, never silently dropped; an unreachable catalogue is never counted as zero |
| WD-N6 | Municipalities | Treasury list count against the MDB count | Both counts printed; mismatches listed by code |

Across the RFC: the hub's dataset cards (RFC-WD-004) must carry the source id, retrieval date, file hash and licence line for each of these sources before any file is published.

## POPIA

No private person in any card. WD-N3 names ward councillors only as public office-bearers (role, ward, party); no contact details, home addresses or ID numbers. WD-N4 excludes people entities by rule. The implementing pull request for WD-N3 ships a failing gate that published councillor records contain only role, ward and party, and no contact detail or ID number. **POPIA verdict for this RFC text: PASS (no personal information in the file).** A POPIA review is required before WD-N3 publishes any councillor-level file.
 New pages built from these sources inherit the existing site-wide POPIA footers (errors and omissions excepted, a link to the method page, the address `privacy@grokforum.site`, and the promise that confirmed errors will be retracted). An unmasking, or a name published in error, is a confirmed error and is retracted through that address. This RFC does not rely on section 7(2) of POPIA. An implementing pull request must state a lawful basis other than section 7(2) and must not rely on section 7(2). Public office-bearers and official aggregate statistics may be processed, with the masking and minimisation in the cards, on the basis that the source itself made the public-role information public.
## Considered, not proposed

- **OpenStreetMap extract (ODbL)** for police-station points: not proposed; SAPS boundary spatial data carries a state-copyright notice (RFC-WD-004) and mixing sources would blur provenance.
- **Commercial geodata and address databases**: out of scope (paid, and addresses are personal information).
- **Social-media geography tags**: not a source.

## Phases (each a separate reviewed pull request and a separate named owner GO)

| Phase | Content | New hosts or pins? |
|---|---|---|
| 0 | The bot fetches and stores the terms pages it can reach (URL, date, hash), writes a `bot_access` record and the DRAFT-site notice for every card, and ingests no data; reviewers approve or decline each card from those records | None |
| 1 | WD-N2 and WD-N6: typed expected values and the count gates | `www.statssa.gov.za` pin; Municipal Money list via the PublicFunds file |
| 2 | WD-N3: ward and party counts; POPIA review | `results.elections.org.za`, `www.elections.org.za` |
| 3 | WD-N1: census table keyed to MDB codes, after the RFC-WD-004 count reconciliation, only for files the bot can list | `census.statssa.gov.za` |
| 4 | WD-N4: pinned dump, alias candidates; WD-N5 only if it becomes reachable with verified TLS | Wikimedia dump host; `data.gov.za` |

## Success (for this RFC)

- Every card has a URL, terms line, access method, robots and terms result, cadence, POPIA line, effort and risk.
- Every figure and date quoted here was read from the named source on the probe date, or is marked `to verify`.
- Reviewers can reproduce each probe with one request per URL.
- The completeness section names a universe and a count for every proposed source.
- No file other than this RFC and one STATUS row changes.
- No step in any phase needs a person to send, ask, request, export, drop or type a value.
- Typed expected-value files are test fixtures only, compared with values the bot extracted; no person types a published value.

## Decisions applied and what is still open

Applied from the owner's decisions of 6 Dec 2026:

1. **Source order:** best approach, justified in the Source order section (WD-N6, WD-N2, WD-N3, WD-N1, WD-N4, WD-N5).
2. **data.gov.za:** shown on the site as not bot-available, with the TLS failure and the date; nothing is done to get past it.
3. **Stats SA:** the refusal is shown on the site.
4. **Aliases (WD-N4):** community-edited aliases are candidates only; an alias without an official-release citation is excluded from the key (this is the gate in the completeness table).

Still open: none that blocks approval.

## Seen, not touched

- `data.gov.za` and `web.archive.org` close the connection at the TLS handshake from this network (re-checked 6 Dec 2026 03:57, Africa/Johannesburg); nothing was done to get past it.
- The MDB data portal publishes `Crawl-delay: 60` and disallows `/sites/`, `/admin/`, `/sessions/`, `/groups/`; RFC-WD-004's loader must honour it.

## Approval

This RFC grants no push of code, merge, deploy or ingest. The owner's GO of 5 Dec 2026 and the decisions of 6 Dec 2026 cover drafting and revising this document only.

| Role | Name | Head approved | Date | Result |
|---|---|---|---|---|
| Author | author bot | | | |
| Reviewer A | reviewer | | | |
| Reviewer B | reviewer | | | |
| POPIA reviewer | reviewer | | | |
| Change authority | Owner | | | |
