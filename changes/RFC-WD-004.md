# RFC-WD-004 — Shared SA geography key and versioned static open-data downloads (DEV)

**Status:** DRAFT — not implemented, not reviewed, not merged, not deployed.
**Environment:** DEV — branch `rfc/wd-geo-key-and-open-data`. This RFC describes work for later DEV branches. Publishing any file on a live site (watch.grokforum.site or a portal host) is PROD and needs CAB plus a quoted owner GO later. This RFC does not write a CAB and does not ask for a GO.
**Pre-change SHA (rollback base):** `79b6946da76fcffeb5c571b7686b0765bce0a154` (`main` of GrokForum/watch-directory as of 3 Dec 2026, Africa/Johannesburg; RFC-WD-003 GoatCounter badge, PR #6).
**Date:** 3 Dec 2026 (Africa/Johannesburg).
**Repo:** https://github.com/GrokForum/watch-directory (PUBLIC). Live host (unchanged by this RFC): https://watch.grokforum.site/
**Numbering:** `RFC-WD-004` follows `RFC-WD-003`, the highest id in `changes/` on `main`. The number is provisional until the project lead confirms it is the next free one (docs/BUILD-HANDOFF.md, rule 3).

The live site stays **DRAFT, not indexed**: `robots.txt` is `Disallow: /` and every page carries `noindex, nofollow`. This RFC must not change that, and no portal's DRAFT banner, noindex or `robots.txt` changes under it.

## Goal

The five watch portals (CrimeWatch SA, PublicFunds SA, MediaWatch SA, PoliticianWatch SA, TenderWatch SA) must be able to say "the same place" and "the same organ of state" in the same way, so that a municipality, a police precinct, a councillor, a tender or a budget line links cleanly across portals, and so that each portal's published data is a complete, checkable record rather than a best-effort scrape. Three pieces:

1. **A shared SA geography key**: Municipal Demarcation Board (MDB) municipal codes as the primary key, plus a reviewed SAPS police-station crosswalk to those codes.
2. **A data contract with generated source manifests and dataset cards**, enforced by a failing gate: missing is `null` (never `0` or `""`), the completeness universe is reviewed config (never inferred), and schemas are validated in the build.
3. **Versioned static open-data downloads** (`/data/v1/...` JSON and CSV with schemas and licences) and static TopoJSON map layers, published only behind each portal's own POPIA/privacy gate, with no live API.

Everything is static files and a standard-library-plus-pinned-tools build. No server, no database, no JavaScript on any watch page ("No JavaScript is used on the site" stays true on every portal).

## Design lessons adopted (checked 3 Dec 2026)

Andrej Karpathy's `usaciv` (MIT; https://karpathy.ai/usaciv/ and the community fork https://github.com/poro/usaciv, whose README documents the pipeline) is a static site built from public downloads by a small Python pipeline. The properties this RFC copies, as the README states them:

- Static output, built by a stdlib-only pipeline from public downloads that need no API keys; the data is committed so the site runs with no backend.
- Download caching, source tracing ("every number traces back to a public source") and incremental builds.
- "Missing data stays missing: it is null, never 0"; suppressed figures are marked, not filled.
- "Selections are rules, not opinions": the rules are published inside the data files.
- Unit tests over the pipeline and a final check step in the same command as the build.

This RFC does not import any `usaciv` code. The licence of that project covers its code only, not our data, and the same split already holds here (PolyForm Noncommercial for code, CC BY-NC-SA for data and text; commercial use by written deal, see `COMMERCIAL.md`).

## Sources verified (3 Dec 2026, Africa/Johannesburg)

Sources opened, not from memory. Items marked **OPEN** are verified in Phase 0 below, before any file is published.

| Need | Source | What was confirmed | Open |
|---|---|---|---|
| Municipal boundaries and codes | MDB data portal https://dataportal-mdb-sa.opendata.arcgis.com/ ("MDB Local Municipalities 2021", "MDB District Municipalities 2021", "MDB Local Municipalities 2026") | The 2026 dataset is described as coming into effect on 4 November 2026 (local government elections); the 2021 datasets are still listed. Datasets are revised every five years with the election cycle. | MDB licence and redistribution terms for the data and for derived, simplified geometry. |
| 2021 attribute names | MDB 2021 layer on the DPME ArcGIS service https://dpmegis.dpme.gov.za/arcgis/rest/services/Adminboundaries/MapServer/2 | Fields: `PROVINCE`, `CATEGORY`, `CAT2`, `CAT_B`, `MUNICNAME`, `NAMECODE`, `MAP_TITLE`, `DISTRICT`, `DISTRICT_N`, `DATE_`. Query formats: JSON, geoJSON, PBF. | Field names in the 2026 files may differ; the loader reads them through a reviewed field map (below) and fails on any unknown field set. |
| 2026 municipal count and outer boundaries | SAnews, "Ward boundaries finalised ahead of local elections" (11 Dec 2025); gov.za ministerial speech of 10 Dec 2025; Electoral Commission news item on the 2026 timetable | The MDB resolved not to re-determine municipal outer boundaries before the 2026 elections (wards rose from 4 468 to 4 488). The Electoral Commission reports that the High Court stayed the MDB's split of Kopanong Local Municipality (Free State) until the 2031 cycle, so Kopanong stays one municipality. | Published counts disagree (one MDB experience page speaks of 214 municipalities, a mirror of the 2026 file of 213: 8 metropolitan plus 205 local). The reviewed universe file decides, after reconciling to the MDB file and the determination notices. No count in this RFC is a contract; `universe` config is. |
| Police stations | SAPS station boundaries page https://www.saps.gov.za/services/boundary.php (shapefile, WGS84, page dated 22 Jan 2026); SAPS quarterly crime statistics, Q4 2024/25: https://www.saps.gov.za/services/downloads/2024/2024-2025_Q4_crime_stats.pdf | The crime report covers **1 163** police stations "including satellite stations and stations at ports of entry". The boundaries page carries a Spatial Data Infrastructure Act 54 of 2003 notice: copyright stays with the State and the information "shall not be made available to any other person" without SAPS permission. Station boundaries are also mirrored in an ArcGIS layer (`COMPNT_NM`, `VERSION`, March 2025). | (a) Written SAPS permission to publish derived crosswalk rows and station centroids; (b) whether SAPS crime statistics carry an official station code column, or only names; (c) the exact station count for the pinned release. |
| Station renames | Public example of cleaning renamed stations in a third-party SAPS dataset: https://github.com/afrith/crime-stats (for example Grahamstown to Makhanda, Cradock to Nxuba, Fort Beaufort to KwaMaqoma) | Renames and ambiguous names (for example more than one "Heidelberg", "Middelburg", "Richmond", "Balfour") happen inside the series and need an explicit alias table. | Our alias table is built from SAPS's own releases, not from that repository. |

## Phase 0 — verification gates before anything is published (no code)

Each item is a written finding in `STATUS.md` or the Phase 1 PR body, with the URL and the date opened:

1. **MDB terms.** Quote the MDB terms of use for the 2021 and 2026 downloads and state whether (a) the code and name tables, and (b) simplified boundary geometry, may be republished with attribution under our CC BY-NC-SA data licence. If terms are silent, ask MDB in writing and record the reply. Until answered, only the code and name table (facts) ships, not geometry.
2. **SAPS permission.** SAPS's notice restricts onward distribution of boundary spatial information. Until SAPS permission is recorded, the repo publishes **no SAPS polygon and no SAPS point**. The crosswalk (station name, our key, MDB codes, method, shares) is a derived table; whether it needs permission is part of the same written question. If permission is refused, the crosswalk ships as a hand-reviewed name-to-municipality table with no polygon-derived shares, and the centroid layer is dropped from Phase 3.
3. **SAPS station codes.** Check the latest SAPS crime-statistics workbook and the boundary file for an official station code. If one exists it is stored as `saps_official_code`; if not, that column is `null` for every row and the key is the Watch-assigned code below.
4. **2026 count reconciliation.** Reconcile the number of metros, districts and locals in the MDB 2026 file to the gazetted determination and to the Kopanong court outcome. Record the reconciled counts in `universe` config (reviewed), with the reason for every difference between the 2021 and 2026 code sets.
5. **Owner decisions** are listed under "Decisions needed", not assumed.

## Shared SA geography key

### Primary municipal key: MDB codes, vintage-pinned

- **Key:** `mdb_code`, the MDB municipality code exactly as the pinned MDB file gives it (for example the short metro codes for Category A, and the province-prefixed numeric codes for Category B). Category C (district) rows use the MDB district code. The key is a string, never an integer, never case-folded away from the MDB spelling, and never built from a name.
- **Vintage:** every row carries `mdb_vintage`. v1 of the reference tables pins **MDB 2026** (boundary date 4 Nov 2026, per the MDB dataset description) and also publishes the **2021** codes as a `mdb_vintage = "2021"` slice so that data collected under the 2021 demarcation (for example SAPS quarters through 2025/26 and MFMA 2024/25 data) joins correctly. A code that changed between vintages has `successor_code` (new `mdb_code`) or `successor_code = null` with a reviewed `change_note`. A code that did not change maps to itself. Consumers join on `(mdb_code, mdb_vintage)`; a portal that does not state its vintage fails its contract gate.
- **Province:** `province_code` in `{EC, FS, GP, KZN, LP, MP, NC, NW, WC}`, derived by a reviewed map from the MDB `PROVINCE` value. Any province string outside the nine fails the build.
- **Hierarchy columns:** `category` (`A` metropolitan, `B` local, `C` district) plus the denormalised join helpers `cat_a_code`, `cat_b_code`, `cat_c_code`: a Category A row sets only `cat_a_code` (equal to `mdb_code`); a Category B row sets `cat_b_code` (equal to `mdb_code`) and `cat_c_code` (its district); a Category C row sets only `cat_c_code`. All other helper cells are `null`. The checker checks these against `mdb_code` and `category`; they exist so a portal can group by district without a second join.
- **Names:** `name_official`, `name_short` and `name_map_title` as the MDB file gives them. Names are display only and are never join keys.
- **Wards are out of scope for v1.** The MDB handed 4 488 new ward boundaries to the Electoral Commission (Dec 2025). A ward key (`ward_code`) is a separate later RFC, because wards changed in 2026 even where outer boundaries did not.

### Reference table 1: `sa_geo_municipalities`

Files: `data/v1/geo/sa_geo_municipalities.json` and `.csv`, with `sa_geo_municipalities.schema.json` (JSON Schema 2020-12) and a Frictionless Table Schema inside `data/v1/geo/datapackage.json`.

| Column | Type | Null? | Rule |
|---|---|---|---|
| `mdb_code` | string | no | Primary key with `mdb_vintage`. Pattern comes from reviewed config, not a guess. |
| `mdb_vintage` | enum `2021` \| `2026` | no | Pinned vintage of the source row. |
| `category` | enum `A` \| `B` \| `C` | no | |
| `province_code` | enum of nine | no | Districts and municipalities each in exactly one province. |
| `cat_a_code`, `cat_b_code`, `cat_c_code` | string | yes | As above; `null` means "not applicable", never `""`. |
| `name_official` | string | no | Display only. |
| `name_short` | string | yes | |
| `successor_code` | string | yes | Only on rows whose code changed between vintages. |
| `change_note` | string | yes | Required when `successor_code` is set or a code is retired. |
| `boundary_date` | date | yes | Boundary date attribute from the MDB file. |
| `area_km2` | number | yes | Geodesic area recomputed in the build from the pinned geometry; `null` if no geometry. Never `0`. |
| `source_id` | string | no | Id of the manifest source entry that supplied the row. |

### SAPS police-precinct crosswalk

SAPS crime statistics are published per **police station** (precinct) and name stations as text. The crosswalk gives each station one stable key and one reviewed link to MDB codes.

- **Key:** `saps_station_code`. If Phase 0 finds an official SAPS station code it is carried as `saps_official_code`. Either way the join key is a **Watch-assigned, never-reused** `saps_station_code` of the form `SAPS-` plus four digits, assigned once in the reviewed registry `geo-src/config/saps_station_registry.json`. A station keeps its code through renames and relocations; a closed station keeps its row with `status = "retired"`. This keeps the key stable when SAPS renames a station and avoids using a name as a key (there is more than one station called Heidelberg, Middelburg, Richmond and Balfour).
- **Names and aliases:** every spelling that appears in any pinned SAPS release maps to a `saps_station_code` through `sa_geo_saps_aliases`. A name in a portal's source data that is in neither the registry nor the alias table is not guessed. It fails the join gate (below), or is listed in the reviewed exclusion list with a reason.
- **Mapping method (build time, reviewed):** each station is assigned to MDB municipalities by overlaying the station's boundary on the pinned MDB geometry, then reviewed by a person. The build records the **area share** of the station in each municipality it touches. The SAPS geometry is a build input only; it is not committed or published unless Phase 0 item 2 allows it.
- **Cross-boundary precincts:** `primary_mdb_code` is the municipality with the largest share. Every other municipality with a share at or above the reviewed threshold (default 5 %, set in config) is listed in `secondary_mdb_codes`, and `cross_boundary` is `true`. Nothing is split, weighted or apportioned in v1: a portal that reports a municipal figure from precincts labels it "assigned by primary municipality" and lists the cross-boundary precincts it used. Apportioned (population-weighted) figures are a separate later RFC.
- **Unmapped and legacy stations:** a station with no reliable mapping stays in the table with `primary_mdb_code = null`, `mapping_method = "unmapped"` and a coded `unmapped_reason` (`new_station_no_boundary`, `satellite_or_port_of_entry`, `name_ambiguous`, `boundary_missing`, `retired_no_successor`). It is **never dropped, never mapped to a default municipality, never given a zero**. Newly opened stations (SAPS station lists change as stations open, rename and close) are expected to appear here first.
- **Province:** `province_code` of the station from the SAPS release, checked against `primary_mdb_code`'s province; a mismatch is a failing finding, not a silent fix.

### Reference table 2: `sa_geo_saps_crosswalk`

Files: `data/v1/geo/sa_geo_saps_crosswalk.json` and `.csv` plus schemas.

| Column | Type | Null? | Rule |
|---|---|---|---|
| `saps_station_code` | string `SAPS-NNNN` | no | Primary key. Watch-assigned, never reused. |
| `saps_official_code` | string | yes | `null` for every row unless Phase 0 finds an official code. |
| `saps_station_name` | string | no | As in the pinned SAPS release. |
| `saps_district_name` | string | yes | SAPS district as published; display only. |
| `province_code` | enum of nine | no | |
| `station_kind` | enum `station` \| `satellite` \| `port_of_entry` \| `unknown` | no | `unknown` is allowed and counted. |
| `status` | enum `active` \| `retired` | no | |
| `primary_mdb_code` | string | yes | Null only with `mapping_method = "unmapped"`. |
| `primary_mdb_vintage` | enum | yes | Null exactly when `primary_mdb_code` is null. |
| `primary_share` | number 0 to 1 | yes | Area share of the station in `primary_mdb_code`. `null` (not `0`) when no geometry was used. |
| `secondary_mdb_codes` | array of string (JSON); `;`-joined (CSV) | no | Empty array when none; never `null`. CSV uses a documented empty cell and the schema's `missingValues` rule. |
| `cross_boundary` | boolean | no | |
| `mapping_method` | enum `polygon_single` \| `polygon_primary` \| `manual_reviewed` \| `unmapped` | no | |
| `unmapped_reason` | enum (above) | yes | Required exactly when `mapping_method = "unmapped"`. |
| `first_seen_release`, `last_seen_release` | string | yes | SAPS release ids from the manifest. |
| `source_id` | string | no | |

`sa_geo_saps_aliases` has `alias_name`, `saps_station_code`, `valid_from_release`, `valid_to_release` (nullable), `source_id`.

### Where the tables live

The reference tables are built and published from **this repository** and consumed by the portals as a **pinned, hash-checked artifact**:

- Source (reviewed, never inferred): `geo-src/config/` (`field_map.json`, `province_map.json`, `universe.json`, `saps_station_registry.json`, `saps_overrides.json`, `thresholds.json`).
- Builder and checker: `geo-src/build_geo.py` and `geo-src/check_geo.py` (standard library; geometry tools only where listed in `geo-src/requirements.lock` with pinned versions and hashes).
- Output: `data/v1/geo/`.
- Releases: an annotated git tag `geo-v1.N.M` per published change. Portals pin the tag and the SHA-256 of each table in a committed `geo-ref.lock.json`. A portal build fetches the artifact by tag, verifies SHA-256 and fails on mismatch. No portal fetches "latest" at build time.
- Hosting detail: files under `data/` publish on the watch host and are covered by `robots.txt` `Disallow: /`. Static hosting cannot set `X-Robots-Tag` on JSON or CSV, so no indexing claim is made for these files. `_config.yml` already excludes `changes/`, `docs/`, `tests/` and `STATUS.md`; Phase 1 adds `geo-src` to that list so no builder source or reviewed config is emitted by Pages.

## Data contract and source manifests

### Manifest and dataset card per portal

Each portal's build writes, for every published dataset, a generated `manifest.json` and a generated `dataset-card.md` next to the data. The card is built from the manifest plus a short reviewed `card-static.md` (what the dataset is, caveats, licence), so numbers on the card cannot drift from the manifest.

`manifest.json` (JSON Schema `manifest.schema.json`, kept in this repo and validated in every portal build) contains:

| Block | Fields |
|---|---|
| Identity | `manifest_version`, `portal`, `dataset_id`, `dataset_version` (SemVer), `generator_commit`. |
| Time | `generated_at_utc` (RFC 3339 `Z`) **and** `generated_at_sast` (`+02:00`), the same instant written both ways. Every fetch time below is written both ways too. |
| Geography pin | `geo_ref`: `tag`, and `sha256` of each reference table used, plus `mdb_vintage`. |
| Sources | One entry per source: `id`, `publisher`, `title`, exact `url` fetched (not a landing page), `fetched_at_utc`, `fetched_at_sast`, `http_status`, `content_sha256`, `bytes`, `terms_url` (or `terms_unknown: true`, which blocks publication), `rows_in`, `rows_parsed`, `rows_rejected` (with a reason code each). Paywalled or login-gated sources are not allowed (owner rule: free, public sources only). |
| Files | One entry per published file: `path`, `sha256`, `bytes`, `rows`, `schema`, `format`. |
| Coverage | `universe_id`, `universe_sha256`, `expected_count`, `present_count`, `missing_ids` (must be empty or fully explained), and `excluded`: a list of `{id, reason_code, reason, reviewed_in}` where `reviewed_in` is the commit that added the exclusion. |
| Nulls | Per field: `null_count`, `total`, and `null_reasons` counts where the schema defines reason codes. |
| Gate results | `contract_gate`, `privacy_gate`: `name`, `result`, `config_sha256`, `run_at_utc`, `run_at_sast`. A manifest without a passing privacy gate result cannot be published. |
| Licence | `code_licence`, `data_licence`, `attribution`, `commercial_contact` (as in `COMMERCIAL.md`). |

### The failing data-contract gate (`contract_gate`)

One shared checker, `geo-src/check_contract.py` in this repo (standard library plus `jsonschema`, pinned), is run in each portal's build and CI and **exits non-zero** on any of:

1. **Schema:** a file does not validate against its JSON Schema or Frictionless Table Schema (type, enum, pattern, required, unique key, foreign key to the geo tables).
2. **Null policy:** missing values are JSON `null`. In CSV they are an empty cell declared by `missingValues: [""]`, and a string field's schema forbids a real empty string (`minLength: 1`). The gate rejects `""`, `"NA"`, `"N/A"`, `"n/a"`, `"-"`, `"null"`, `"none"`, `"unknown"` and `-1` or `9999`-style sentinels in typed fields, and rejects a numeric `0` unless the field is declared `zero_is_observed: true` in config and the source row carries a reported `0`. A field that is all `0` where its source column is empty or absent is a failure.
3. **Completeness universe:** the universe is a reviewed file in the portal repo (`universe/<name>.json` with an id, a source citation and a SHA-256). The gate checks `present ∪ excluded == universe` exactly, that every exclusion has a reason and a reviewing commit, and that there are no ids outside the universe. **The generator may not derive or extend the universe from fetched data, and may not write the exclusion list**; both change only through a reviewed commit. A source that returns fewer rows than a reviewed floor (`min_rows` in config) fails rather than publishing a partial record.
4. **Join integrity:** every `mdb_code` and `saps_station_code` in portal data exists in the pinned geo tables for the stated vintage, or the field is `null` with a reason code; the counts `matched`, `null_by_reason` and `excluded` must sum to the input row count.
5. **Hash and pin:** every `sha256` in the manifest matches the file on disk; the geo pin matches `geo-ref.lock.json`.
6. **Determinism:** two builds from the same cached inputs produce byte-identical data files (the manifest's two generated-at timestamps are the only fields excluded from the comparison).
7. **Privacy and licence presence:** `privacy_gate.result == "PASS"`, data licence files present, no email other than `privacy@grokforum.site` in any published file.

### Static maps: TopoJSON layers

- `data/v1/geo/sa_geo_municipalities.topo.json`: municipalities (Category A and B) as a quantised TopoJSON topology (shared arcs, WGS84), properties `mdb_code`, `mdb_vintage`, `category`, `province_code`, `name_short`. A second object holds provinces. A district (Category C) object is added if a portal needs it.
- `data/v1/geo/sa_geo_saps_centroids.topo.json` (Phase 3, **only if Phase 0 item 2 permits**): one point per active station with `saps_station_code`, `primary_mdb_code`, `cross_boundary`. Stations with no reliable point are omitted from the layer and **listed in the manifest as null-geometry**, not placed at 0,0.
- **Simplification rules (reviewed config, checked by the build):** topology-preserving simplification; every `mdb_code` in the table appears exactly once; no polygon collapses to zero area; each municipality's simplified geodesic area is within a reviewed tolerance (default 2 %) of the source area; file size budget (default 1.5 MB raw and 400 KB gzip for the municipality layer) is a failing check.
- **Rendering stays JavaScript-free.** Portals render maps to inline SVG at build time from the TopoJSON, so "No JavaScript is used" stays true. The TopoJSON is also offered as a download. A portal that later wants client-side maps needs its own RFC and an owner GO, because that changes its CSP and its "no JavaScript" statement.

## Versioned static open-data downloads

- **Layout** (per portal host, and `data/v1/geo/` here): `/data/v1/<dataset>.json`, `/data/v1/<dataset>.csv`, `/data/v1/<dataset>.schema.json`, `/data/v1/datapackage.json` (Frictionless Data Package: resources, Table Schemas with `missingValues`, `foreignKeys` to the geo tables, `licenses`), `/data/v1/manifest.json`, `/data/v1/dataset-card.md`, `/data/v1/checksums.sha256`, `/data/v1/CHANGELOG.md`.
- **Versioning:** `v1` is a compatibility promise. Adding a nullable column or a new dataset is allowed within `v1` (`dataset_version` minor bump). Renaming, removing, retyping or changing the meaning of a column is a `v2` path. `v1` stays published for at least 12 months after `v2` appears, with `deprecated_after` in its manifest. Immutable copies are the git tags `data-v1.YYYYMMDD` on each portal's site repo; the hosted path always holds the current release.
- **Licences:** each bundle links the repo licence files already on every portal (data and text under CC BY-NC-SA with attribution to grokforum.site; commercial use by written deal, with the revenue share as in `COMMERCIAL.md`). The bundle states third-party licence or terms per source from the manifest, and does not relicense third-party text. A source with unknown terms blocks that dataset, per the manifest rule above.
- **Published only behind the portal's POPIA/privacy gate:** bundles are a projection of data that already passed the portal's publish gate. The bundle builder takes its input from the gated publish model, never from raw ingest, and uses **field allowlists** per dataset in reviewed config (an unlisted field cannot ship). The portal's existing privacy scan (for example CrimeWatch's `popia_gate.py`, PublicFunds's export checks, TenderWatch's SA-ID scan) is extended to run over every file in `/data/v1/` and its result is written into the manifest. Private-person personal information, ID numbers, phone numbers, personal emails, home addresses and minors' details never ship; officials, police, media accounts and public figures appear only in their public role, as on the portal's pages. Full third-party article text is never shipped without that portal's own licence review.
- **No live API.** Static files only. A query service is considered only when a named outside user needs queries that static files cannot serve, in its own RFC with its own privacy review and an owner GO.

## Scope — files that change

Draft in this branch (RFC only):

| Path | Change |
|---|---|
| `changes/RFC-WD-004.md` | This RFC. |
| `STATUS.md` | One RFC row (DRAFT, no code change, rollback SHA = pre-change SHA). The repo keeps its RFC index in `STATUS.md` (one row per RFC); there is no separate index file. |

Later phases (each its own DEV branch and PR with a change record):

| Phase | Where | Change |
|---|---|---|
| 1 | `watch-directory` | `geo-src/` (config, builder, checker, tests), `data/v1/geo/` (municipality and SAPS tables, aliases, schemas, `datapackage.json`), `_config.yml` `exclude` additions (`geo-src`), `STATUS.md` row, first tag `geo-v1.0.0`. No portal changes. No TopoJSON yet. |
| 2 | each portal's code repo (`crimewatch-sa`, `publicfunds-data`, `mediawatch-sa`, `politicianwatch-sa`, `tenderwatch-sa`) | One adoption PR per portal: `geo-ref.lock.json`, join columns, manifest and dataset-card generator, the contract gate wired into build and CI, a reviewed `universe/` file, and the portal's own change record. No data bundle is published yet. |
| 3 | geo here; bundle builders in each portal | `data/v1/` bundles with schemas and licences behind each portal's privacy gate; TopoJSON layers and build-time SVG maps. One PR per portal. Publishing any of it is PROD. |

## Per-portal adoption notes (verified in each Phase 2 PR, not assumed here)

- **CrimeWatch SA:** station names in SAPS data to `saps_station_code`, municipality figures labelled "assigned by primary municipality", cross-boundary list shown. Unmapped stations stay visible in counts.
- **PublicFunds SA:** municipal budget and audit rows carry `mdb_code` and `mdb_vintage`. National Treasury municipal codes are expected to match the MDB demarcation codes, but the adoption PR must show the unmatched list, not assume equality.
- **TenderWatch SA:** buyer organ of state to `mdb_code` where the buyer is a municipality or metro; provincial and national buyers are `null` with reason `not_municipal`, not forced onto a municipality.
- **PoliticianWatch SA:** council or party seat to `mdb_code`; office-bearers appear only in their public role under the portal's existing masking rules.
- **MediaWatch SA:** geography is optional. The adoption PR may record an explicit reviewed exemption ("no municipal dimension") but must still adopt manifests and the contract gate.

## Tests (for the implementing PRs)

- Phase 1: unit tests for the field map (unknown field set fails), province map (tenth province value fails), hierarchy-helper consistency, unique `(mdb_code, mdb_vintage)`, alias resolution including a duplicated name such as Heidelberg or Middelburg, a cross-boundary precinct, an unmapped station staying in the table with `null`, and a deliberately injected `0` or `""` failing the null gate. Fixtures use invented station and municipality ids, not live data.
- Phase 2/3: contract-gate tests per portal (missing universe id, extra id, exclusion without reviewer commit, hash mismatch, geo pin mismatch, nondeterministic build, privacy gate absent).
- Existing `tests/test_site.py` keeps passing unchanged: pages, noindex, `robots.txt`, CSP and the GoatCounter rules from RFC-WD-003 are not touched.
- Each PR body records the full test count and the base SHA (BUILD-HANDOFF, rule 10), and a gitleaks run.

## POPIA / privacy

- The reference tables contain **no personal information**: municipality codes and names, station names and codes, province codes, areas and shares. SAPS station names are public organisation names. No contact names, no commanders, no addresses of private persons.
- Portal bundles add personal information risk and are therefore **gated**: field allowlists, the portal's privacy scan over every published file, the passing result recorded in the manifest, and the publish step failing without it.
- The only email in any file is `privacy@grokforum.site`, the published contact on every watch site. No keys, tokens, account ids or personal mailboxes. No private-person names in fixtures, commit messages or logs.
- Take-down: a data subject or source owner who asks for removal of a published row writes to `privacy@grokforum.site`; removal is a forward commit that drops the row and republishes; a `CHANGELOG.md` line records that a withdrawal happened (not who).
- Run the privacy review (popia-review) on the built files before any publish; PASS only if the sole email is `privacy@grokforum.site` and no private-person data appears.

## robots / noindex

Unchanged on every host. `robots.txt` `Disallow: /` and `noindex, nofollow` stay. The static data files are not a reason to change indexing, and no sitemap entry is added for them.

## Success proof (this RFC, DEV)

- `git diff origin/main..HEAD` shows only `changes/RFC-WD-004.md` and `STATUS.md`.
- `python3 -m unittest discover -s tests` on the branch gives the same result as on `origin/main` (the RFC adds no code).
- The review scan (`review_kit.py`) is clean: no secrets, no emails other than `privacy@grokforum.site`, no box paths, noreply publisher identity.

## Rollback

Rollback is git. Do not make `.bkp` files.

- Before merge: close the branch or pull request; `main` is unchanged.
- After merge of this RFC: revert the squash commit; nothing else depends on it.
- Phase 1 onward: revert the implementing commit. Portals pinned to a `geo-v1.N.M` tag are unaffected by later changes here until they bump the pin; a bad table is fixed by a new tag (`geo-v1.N.M+1`), never by moving a tag.
- Bundles after a PROD publish (only with CAB and a quoted owner GO): revert the publish commit on that portal's site repo to its pre-change SHA and republish. Withdrawn files are removed in a forward commit with a `CHANGELOG.md` note.

## Seen, not touched

RFC-WD-001, RFC-WD-002 and RFC-WD-003 work, the directory list in `sites.json`, DRAFT banners, the GoatCounter pixel and badge, licence texts, `robots.txt`, and indexing. This RFC changes none of them. Licence-text rollout across repos is a separate RFC.

## Decisions needed (owner, later; none asked here)

1. Approve Phase 0 enquiries to MDB and SAPS (written permission and terms) and decide what ships if SAPS declines (crosswalk without polygon-derived shares; no centroid layer).
2. Confirm the Watch-assigned `saps_station_code` as the join key if SAPS has no official code.
3. Confirm the 12-month `v1` retention promise and the default thresholds (5 % secondary share; 2 % area tolerance; map size budget).
4. Confirm that bundles are published only after each portal's own CAB and GO, one portal at a time.

## Approval

| Role | Name | Commit approved | Date | Result |
|---|---|---|---|---|
| Author | (DEV implementation, later) | | | |
| Reviewer | | | | |
| Second reviewer | | | | |
