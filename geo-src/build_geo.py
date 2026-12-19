#!/usr/bin/env python3
"""Build and validate the shared South African geography key tables (RFC-WD-004).

Stdlib-only Python. Fetches National Treasury Municipal Money municipalities cube
(or reads a local JSON snapshot passed with --input) and writes deterministic
versioned artifacts under data/v1/geo/.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GEO_SRC = ROOT / "geo-src"
OUT_DIR = ROOT / "data" / "v1" / "geo"

SOURCE_ID = "nt_municipal_money_municipalities_2021"
SOURCE_URL = "https://municipaldata.treasury.gov.za/api/cubes/municipalities/facts?pagesize=500"
RETRIEVED_DATE = "2026-12-19"
MDB_VINTAGE = "2021"

PROVINCE_ENUM = ("EC", "FS", "GP", "KZN", "LP", "MP", "NC", "NW", "WC")
PROVINCE_MAP = {
    "EC": "EC",
    "FS": "FS",
    "GP": "GP",
    "GT": "GP",
    "KZ": "KZN",
    "KZN": "KZN",
    "LIM": "LP",
    "LP": "LP",
    "MP": "MP",
    "NC": "NC",
    "NW": "NW",
    "WC": "WC",
}
CSV_COLUMNS = [
    "mdb_code",
    "mdb_vintage",
    "category",
    "province_code",
    "cat_a_code",
    "cat_b_code",
    "cat_c_code",
    "name_official",
    "name_short",
    "successor_code",
    "change_note",
    "boundary_date",
    "area_km2",
    "source_id",
]


def normalize_province(raw: str) -> str:
    code = PROVINCE_MAP.get((raw or "").strip().upper())
    if code not in PROVINCE_ENUM:
        raise ValueError(f"Unknown province code: {raw!r}")
    return code


def transform_rows(raw_rows: list[dict], ceased_codes: set[str]) -> list[dict]:
    out: list[dict] = []
    for r in raw_rows:
        mdb_code = (r.get("municipality.demarcation_code") or "").strip()
        if not mdb_code:
            raise ValueError("Missing demarcation_code")
        if mdb_code in ceased_codes:
            continue
        category = (r.get("municipality.category") or "").strip()
        if category not in ("A", "B", "C"):
            raise ValueError(f"Invalid category {category!r} for {mdb_code}")
        prov = normalize_province(r.get("municipality.province_code") or "")
        parent = (r.get("municipality.parent_code") or "").strip()
        name_short = (r.get("municipality.name") or "").strip() or None
        name_official = (r.get("municipality.long_name") or "").strip() or name_short
        if not name_official:
            raise ValueError(f"Missing name for {mdb_code}")

        cat_a = mdb_code if category == "A" else None
        cat_b = mdb_code if category == "B" else None
        cat_c = mdb_code if category == "C" else (parent if category == "B" else None)

        out.append(
            {
                "mdb_code": mdb_code,
                "mdb_vintage": MDB_VINTAGE,
                "category": category,
                "province_code": prov,
                "cat_a_code": cat_a,
                "cat_b_code": cat_b,
                "cat_c_code": cat_c,
                "name_official": name_official,
                "name_short": name_short,
                "successor_code": None,
                "change_note": None,
                "boundary_date": None,
                "area_km2": None,
                "source_id": SOURCE_ID,
            }
        )
    out.sort(key=lambda x: (x["mdb_vintage"], x["mdb_code"]))
    return out


def validate_municipalities(rows: list[dict]) -> None:
    if not rows:
        raise ValueError("Empty municipality table")
    seen_keys: set[tuple[str, str]] = set()
    cat_c_codes = {r["mdb_code"] for r in rows if r["category"] == "C"}

    for r in rows:
        if list(r.keys()) != CSV_COLUMNS:
            raise ValueError(f"Unexpected columns for {r.get('mdb_code')}: {list(r.keys())}")
        key = (r["mdb_code"], r["mdb_vintage"])
        if key in seen_keys:
            raise ValueError(f"Duplicate primary key: {key}")
        seen_keys.add(key)

        if r["mdb_vintage"] not in ("2021", "2026"):
            raise ValueError(f"Invalid mdb_vintage: {r['mdb_vintage']!r}")
        if r["category"] not in ("A", "B", "C"):
            raise ValueError(f"Invalid category: {r['category']!r}")
        if r["province_code"] not in PROVINCE_ENUM:
            raise ValueError(f"Invalid province_code: {r['province_code']!r}")

        # Null policy: no empty strings anywhere, and area_km2 must never be 0.
        for col, val in r.items():
            if isinstance(val, str) and val == "":
                raise ValueError(f"Empty string forbidden in {col} for {r['mdb_code']}")
        if r["area_km2"] is not None and r["area_km2"] <= 0:
            raise ValueError(f"area_km2 must be null or > 0 for {r['mdb_code']}")

        # Hierarchy consistency (RFC-WD-004).
        cat = r["category"]
        if cat == "A":
            if r["cat_a_code"] != r["mdb_code"] or r["cat_b_code"] is not None or r["cat_c_code"] is not None:
                raise ValueError(f"Invalid Category A hierarchy for {r['mdb_code']}")
        elif cat == "B":
            if r["cat_a_code"] is not None or r["cat_b_code"] != r["mdb_code"] or r["cat_c_code"] not in cat_c_codes:
                raise ValueError(f"Invalid Category B hierarchy for {r['mdb_code']}")
        elif cat == "C":
            if r["cat_a_code"] is not None or r["cat_b_code"] is not None or r["cat_c_code"] != r["mdb_code"]:
                raise ValueError(f"Invalid Category C hierarchy for {r['mdb_code']}")

        if r["successor_code"] is not None and not r["change_note"]:
            raise ValueError(f"change_note required when successor_code is set for {r['mdb_code']}")


def build_municipalities_schema() -> dict:
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "https://watch.grokforum.site/data/v1/geo/sa_geo_municipalities.schema.json",
        "title": "South Africa Municipalities Reference Table (RFC-WD-004)",
        "type": "array",
        "minItems": 1,
        "items": {
            "type": "object",
            "additionalProperties": False,
            "required": CSV_COLUMNS,
            "properties": {
                "mdb_code": {"type": "string", "minLength": 2, "pattern": "^[A-Z0-9]+$"},
                "mdb_vintage": {"type": "string", "enum": ["2021", "2026"]},
                "category": {"type": "string", "enum": ["A", "B", "C"]},
                "province_code": {"type": "string", "enum": list(PROVINCE_ENUM)},
                "cat_a_code": {"type": ["string", "null"], "minLength": 2},
                "cat_b_code": {"type": ["string", "null"], "minLength": 2},
                "cat_c_code": {"type": ["string", "null"], "minLength": 2},
                "name_official": {"type": "string", "minLength": 1},
                "name_short": {"type": ["string", "null"], "minLength": 1},
                "successor_code": {"type": ["string", "null"], "minLength": 2},
                "change_note": {"type": ["string", "null"], "minLength": 1},
                "boundary_date": {"type": ["string", "null"], "format": "date"},
                "area_km2": {"type": ["number", "null"], "exclusiveMinimum": 0},
                "source_id": {"type": "string", "minLength": 1},
            },
        },
    }


def build_saps_crosswalk_schema() -> dict:
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "https://watch.grokforum.site/data/v1/geo/sa_geo_saps_crosswalk.schema.json",
        "title": "SAPS Police Station to MDB Municipality Crosswalk Schema (RFC-WD-004)",
        "description": "Canonical schema contract shared by CrimeWatch SA and PoliceWatch SA for mapping SAPS police stations to (mdb_code, mdb_vintage). Unmapped stations stay in the table with primary_mdb_code = null.",
        "type": "array",
        "items": {
            "type": "object",
            "additionalProperties": False,
            "required": [
                "saps_station_code",
                "saps_station_name",
                "province_code",
                "mdb_vintage",
                "primary_mdb_code",
                "primary_share",
                "secondary_mdb_codes",
                "cross_boundary",
                "mapping_method",
                "source_id",
            ],
            "properties": {
                "saps_station_code": {"type": "string", "minLength": 1},
                "saps_station_name": {"type": "string", "minLength": 1},
                "province_code": {"type": "string", "enum": list(PROVINCE_ENUM)},
                "mdb_vintage": {"type": "string", "enum": ["2021", "2026"]},
                "primary_mdb_code": {"type": ["string", "null"], "minLength": 2},
                "primary_share": {"type": ["number", "null"], "minimum": 0, "maximum": 1},
                "secondary_mdb_codes": {
                    "type": "array",
                    "items": {"type": "string", "minLength": 2},
                },
                "cross_boundary": {"type": "boolean"},
                "mapping_method": {
                    "type": "string",
                    "enum": ["polygon_overlap", "reviewed_name_match", "unmapped"],
                },
                "source_id": {"type": "string", "minLength": 1},
            },
        },
    }


def build_datapackage() -> dict:
    return {
        "profile": "tabular-data-package",
        "name": "sa-geo-reference-v1",
        "title": "South Africa Shared Geography Key (v1)",
        "version": "1.0.0",
        "licenses": [
            {
                "name": "CC-BY-SA-4.0",
                "path": "https://creativecommons.org/licenses/by-sa/4.0/",
                "title": "Creative Commons Attribution-ShareAlike 4.0 International (project arrangement and schemas; official source data stays under its own terms)",
            }
        ],
        "resources": [
            {
                "name": "sa_geo_municipalities",
                "path": "sa_geo_municipalities.csv",
                "format": "csv",
                "mediatype": "text/csv",
                "encoding": "utf-8",
                "schema": {
                    "missingValues": [""],
                    "primaryKey": ["mdb_code", "mdb_vintage"],
                    "fields": [
                        {"name": "mdb_code", "type": "string", "constraints": {"required": True}},
                        {"name": "mdb_vintage", "type": "string", "constraints": {"required": True, "enum": ["2021", "2026"]}},
                        {"name": "category", "type": "string", "constraints": {"required": True, "enum": ["A", "B", "C"]}},
                        {"name": "province_code", "type": "string", "constraints": {"required": True, "enum": list(PROVINCE_ENUM)}},
                        {"name": "cat_a_code", "type": "string"},
                        {"name": "cat_b_code", "type": "string"},
                        {"name": "cat_c_code", "type": "string"},
                        {"name": "name_official", "type": "string", "constraints": {"required": True}},
                        {"name": "name_short", "type": "string"},
                        {"name": "successor_code", "type": "string"},
                        {"name": "change_note", "type": "string"},
                        {"name": "boundary_date", "type": "date"},
                        {"name": "area_km2", "type": "number"},
                        {"name": "source_id", "type": "string", "constraints": {"required": True}},
                    ],
                },
            }
        ],
    }


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_outputs(rows: list[dict], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    validate_municipalities(rows)

    json_path = out_dir / "sa_geo_municipalities.json"
    json_path.write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    csv_path = out_dir / "sa_geo_municipalities.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_COLUMNS, lineterminator="\n")
        writer.writeheader()
        for r in rows:
            writer.writerow({k: ("" if v is None else v) for k, v in r.items()})

    muni_schema_path = out_dir / "sa_geo_municipalities.schema.json"
    muni_schema_path.write_text(json.dumps(build_municipalities_schema(), indent=2) + "\n", encoding="utf-8")

    saps_schema_path = out_dir / "sa_geo_saps_crosswalk.schema.json"
    saps_schema_path.write_text(json.dumps(build_saps_crosswalk_schema(), indent=2) + "\n", encoding="utf-8")

    dp_path = out_dir / "datapackage.json"
    dp_path.write_text(json.dumps(build_datapackage(), indent=2) + "\n", encoding="utf-8")

    cat_counts = {c: sum(1 for r in rows if r["category"] == c) for c in ("A", "B", "C")}
    artifact_names = [
        "sa_geo_municipalities.json",
        "sa_geo_municipalities.csv",
        "sa_geo_municipalities.schema.json",
        "sa_geo_saps_crosswalk.schema.json",
        "datapackage.json",
    ]
    manifest = {
        "schema": "watch.geo-manifest/v1",
        "version": "1.0.0",
        "mdb_vintages_present": [MDB_VINTAGE],
        "mdb_vintages_planned": ["2026"],
        "data_as_of": RETRIEVED_DATE,
        "licence_code": "AGPL-3.0",
        "licence_data": "CC BY-SA 4.0",
        "commercial_terms": "COMMERCIAL.md",
        "contact": "privacy@grokforum.site",
        "counts": {
            "municipalities_total": len(rows),
            "category_a_metros": cat_counts["A"],
            "category_b_locals": cat_counts["B"],
            "category_c_districts": cat_counts["C"],
        },
        "sources": [
            {
                "id": SOURCE_ID,
                "name": "National Treasury Municipal Money API — municipalities cube",
                "url": SOURCE_URL,
                "retrieved_date": RETRIEVED_DATE,
                "terms": "Official government open data (National Treasury Municipal Money); cite and link, not relicensed.",
            }
        ],
        "files": [
            {
                "name": name,
                "bytes": (out_dir / name).stat().st_size,
                "sha256": sha256_file(out_dir / name),
            }
            for name in artifact_names
        ],
    }
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    checksum_files = artifact_names + ["manifest.json"]
    checksums = "\n".join(f"{sha256_file(out_dir / name)}  {name}" for name in checksum_files) + "\n"
    (out_dir / "checksums.sha256").write_text(checksums, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build SA shared geography reference tables.")
    parser.add_argument("--input", type=Path, help="Local JSON snapshot from Municipal Money API")
    parser.add_argument("--fetch", action="store_true", help="Fetch live from National Treasury Municipal Money API")
    args = parser.parse_args()

    ceased = set(json.loads((GEO_SRC / "ceased_2016.json").read_text(encoding="utf-8"))["codes"])
    if args.input:
        raw = json.loads(args.input.read_text(encoding="utf-8"))
    elif args.fetch:
        req = urllib.request.Request(SOURCE_URL, headers={"User-Agent": "watch-directory-geo-builder/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
    else:
        raise SystemExit("Pass --input <file> or --fetch")

    rows = transform_rows(raw["data"], ceased)
    write_outputs(rows, OUT_DIR)
    print(f"wrote {len(rows)} municipalities to {OUT_DIR}")


if __name__ == "__main__":
    main()
