"""Tests for Wave 1 shared groundwork: geo key, catalogue, llms.txt, sitemap.xml (RFC-WD-013)."""
from __future__ import annotations

import copy
import csv
import hashlib
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GEO_DIR = ROOT / "data" / "v1" / "geo"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


class SharedGeographyKey(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.geo_mod = load_module("wd_build_geo", ROOT / "geo-src" / "build_geo.py")
        cls.rows = json.loads((GEO_DIR / "sa_geo_municipalities.json").read_text(encoding="utf-8"))
        cls.manifest = json.loads((GEO_DIR / "manifest.json").read_text(encoding="utf-8"))

    def test_counts_and_validation(self) -> None:
        self.geo_mod.validate_municipalities(self.rows)
        self.assertEqual(len(self.rows), 257)
        self.assertEqual(sum(1 for r in self.rows if r["category"] == "A"), 8)
        self.assertEqual(sum(1 for r in self.rows if r["category"] == "C"), 44)
        self.assertEqual(sum(1 for r in self.rows if r["category"] == "B"), 205)
        self.assertEqual(self.manifest["counts"]["municipalities_total"], 257)

    def test_json_csv_parity(self) -> None:
        with (GEO_DIR / "sa_geo_municipalities.csv").open(encoding="utf-8", newline="") as fh:
            csv_rows = list(csv.DictReader(fh))
        self.assertEqual(len(csv_rows), len(self.rows))
        for jrow, crow in zip(self.rows, csv_rows):
            for col in self.geo_mod.CSV_COLUMNS:
                expected = "" if jrow[col] is None else str(jrow[col])
                self.assertEqual(crow[col], expected, f"Mismatch on {jrow['mdb_code']}.{col}")

    def test_checksums_match_disk(self) -> None:
        lines = (GEO_DIR / "checksums.sha256").read_text(encoding="utf-8").strip().splitlines()
        self.assertGreaterEqual(len(lines), 6)
        for line in lines:
            digest, filename = line.split("  ", 1)
            actual = hashlib.sha256((GEO_DIR / filename).read_bytes()).hexdigest()
            self.assertEqual(actual, digest, f"Checksum mismatch for {filename}")

    def test_mutation_invalid_province_fails(self) -> None:
        bad = copy.deepcopy(self.rows)
        bad[0]["province_code"] = "XX"
        with self.assertRaises(ValueError):
            self.geo_mod.validate_municipalities(bad)

    def test_mutation_empty_string_or_zero_area_fails(self) -> None:
        bad_empty = copy.deepcopy(self.rows)
        bad_empty[0]["name_short"] = ""
        with self.assertRaises(ValueError):
            self.geo_mod.validate_municipalities(bad_empty)

        bad_zero = copy.deepcopy(self.rows)
        bad_zero[0]["area_km2"] = 0
        with self.assertRaises(ValueError):
            self.geo_mod.validate_municipalities(bad_zero)

    def test_saps_crosswalk_schema_present(self) -> None:
        schema = json.loads((GEO_DIR / "sa_geo_saps_crosswalk.schema.json").read_text(encoding="utf-8"))
        req = set(schema["items"]["required"])
        self.assertTrue({"saps_station_code", "primary_mdb_code", "mdb_vintage", "province_code"}.issubset(req))


class GroundworkArtifacts(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.build = load_module("wd_build_gw", ROOT / "build.py")
        cls.data = json.loads((ROOT / "sites.json").read_text(encoding="utf-8"))

    def test_sitemap_matches_builder_and_excludes_data_and_404(self) -> None:
        actual = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
        self.assertEqual(actual, self.build.render_sitemap())
        self.assertIn("<loc>https://watch.grokforum.site/</loc>", actual)
        self.assertIn("<loc>https://watch.grokforum.site/privacy/</loc>", actual)
        self.assertNotIn("404.html", actual)
        self.assertNotIn("/data/", actual)
        self.assertNotIn("/changes/", actual)

    def test_llms_txt_matches_builder_and_states_noindex_draft(self) -> None:
        actual = (ROOT / "llms.txt").read_text(encoding="utf-8")
        self.assertEqual(actual, self.build.render_llms(self.data["sites"], self.data["intro"]))
        self.assertIn("Status: DRAFT", actual)
        self.assertIn("Disallow: /", actual)
        self.assertIn("noindex, nofollow", actual)
        self.assertIn("Software: AGPL-3.0. Data and text: CC BY-SA 4.0.", actual)
        self.assertIn("privacy@grokforum.site", actual)
        self.assertIn("https://watch.grokforum.site/data/index.json", actual)

    def test_catalogue_matches_builder_and_keeps_indexable_false(self) -> None:
        actual = json.loads((ROOT / "data" / "index.json").read_text(encoding="utf-8"))
        expected = self.build.render_catalogue(self.data["sites"])
        self.assertEqual(actual, expected)
        self.assertFalse(actual["indexable"])
        self.assertEqual(actual["licence_code"], "AGPL-3.0")
        self.assertEqual(actual["licence_data"], "CC BY-SA 4.0")
        self.assertEqual(len(actual["sites"]), len(self.data["sites"]))
        for entry in actual["sites"]:
            self.assertFalse(entry["indexable"])
            self.assertEqual(entry["licence_code"], "AGPL-3.0")
            self.assertEqual(entry["licence_data"], "CC BY-SA 4.0")

    def test_catalogue_schema_matches_builder(self) -> None:
        actual = json.loads((ROOT / "data" / "index.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(actual, self.build.render_catalogue_schema())


if __name__ == "__main__":
    unittest.main()
