"""Tests for Wave 1 shared groundwork: geo key, catalogue, llms.txt, sitemap.xml (RFC-WD-013)."""
from __future__ import annotations

import copy
import csv
import hashlib
import importlib.util
import json
import re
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


class DirectoryListsEveryLiveWatchSite(unittest.TestCase):
    """The listed watch sites, and catalogue endpoints matching the live sites."""

    WATCH_SITES = (
        "crimewatch",
        "policewatch",
        "dircowatch",
        "lawwatch",
        "publicfunds",
        "mediawatch",
        "politicianwatch",
        "tenderwatch",
    )

    @classmethod
    def setUpClass(cls) -> None:
        cls.data = json.loads((ROOT / "sites.json").read_text(encoding="utf-8"))
        cls.catalogue = json.loads((ROOT / "data" / "index.json").read_text(encoding="utf-8"))

    def test_policewatch_is_listed_beside_crimewatch(self) -> None:
        """PoliceWatch SA is listed next to CrimeWatch SA with its public links."""
        ids = [s["id"] for s in self.data["sites"]]
        self.assertEqual(ids.index("policewatch"), ids.index("crimewatch") + 1)
        site = next(s for s in self.data["sites"] if s["id"] == "policewatch")
        entry = next(e for e in self.catalogue["sites"] if e["site_id"] == "policewatch")
        self.assertEqual(entry["name"], "PoliceWatch SA")
        self.assertEqual(entry["url"], "https://policewatch.grokforum.site/")
        self.assertEqual(entry["methodology_url"], "https://policewatch.grokforum.site/method/")
        self.assertEqual(
            [(r["name"], r["url"], r["kind"]) for r in entry["repos"]],
            [
                ("policewatch-sa", "https://github.com/GrokForum/policewatch-sa", "code"),
                ("policewatch-site", "https://github.com/GrokForum/policewatch-site", "site"),
            ],
        )
        self.assertEqual(entry["repos"], site["repos"])
        self.assertIs(entry["indexable"], False)
        index = (ROOT / "index.html").read_text(encoding="utf-8")
        tiles = [
            tile for tile in re.findall(r'^  <li([^>]*)>\n([\s\S]*?)\n  </li>$', index, flags=re.M)
            if "<h2><a href="+'"https://policewatch.grokforum.site/"' in tile[1]
        ]
        self.assertEqual(len(tiles), 1)
        attrs, tile = tiles[0]
        self.assertEqual(attrs, ' class="t-crime"')
        for url in (
            entry["url"],
            entry["methodology_url"],
            *(r["url"] for r in entry["repos"]),
        ):
            with self.subTest(url=url):
                self.assertIn(
                    '<a href="' + url + '" target="_blank" rel="noopener noreferrer">',
                    tile,
                )

    def test_every_watch_site_is_on_index_llms_and_catalogue(self) -> None:
        index = (ROOT / "index.html").read_text(encoding="utf-8")
        llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        cat_ids = [e["site_id"] for e in self.catalogue["sites"]]
        for site_id in self.WATCH_SITES:
            with self.subTest(site=site_id):
                url = f"https://{site_id}.grokforum.site/"
                self.assertIn(f'href="{url}"', index)
                self.assertIn(url, llms)
                self.assertIn(site_id, cat_ids)

    def test_catalogue_manifest_urls_and_geo_status(self) -> None:
        expected = {
            "crimewatch": ("https://crimewatch.grokforum.site/manifest.json", "adopted"),
            "policewatch": ("https://policewatch.grokforum.site/manifest.json", "adopted"),
            "dircowatch": ("https://dircowatch.grokforum.site/manifest.json", "exempt_optional"),
            "lawwatch": ("https://lawwatch.grokforum.site/manifest.json", "exempt_optional"),
            "publicfunds": ("https://publicfunds.grokforum.site/public-data/v1/manifest.json", "planned"),
            "mediawatch": ("https://mediawatch.grokforum.site/manifest.json", "exempt_optional"),
            "politicianwatch": ("https://politicianwatch.grokforum.site/manifest.json", "adopted"),
            "tenderwatch": ("https://tenderwatch.grokforum.site/manifest.json", "adopted"),
        }
        by_id = {e["site_id"]: e for e in self.catalogue["sites"]}
        for site_id, (manifest, geo) in expected.items():
            with self.subTest(site=site_id):
                self.assertEqual(by_id[site_id]["manifest_url"], manifest)
                self.assertEqual(by_id[site_id]["geo_key_status"], geo)

    def test_directory_card_says_eight_watch_sites(self) -> None:
        card = next(s for s in self.data["sites"] if s["id"] == "watch-directory")
        self.assertIn("eight watch sites", card["description"])
        self.assertNotIn("five watch sites", card["description"])
        self.assertNotIn("six watch sites", card["description"])
        self.assertIn("eight watch sites", (ROOT / "index.html").read_text(encoding="utf-8"))
        self.assertNotIn("seven watch sites", card["description"])
        self.assertEqual(len([s for s in self.data["sites"] if s["id"] != "watch-directory"]), 8)

    def test_dircowatch_is_listed_and_card_says_eight_watch_sites(self) -> None:
        ids = [s["id"] for s in self.data["sites"]]
        self.assertIn("dircowatch", ids)
        card = next(s for s in self.data["sites"] if s["id"] == "watch-directory")
        self.assertIn("eight watch sites", card["description"])
        self.assertNotIn("six watch sites", card["description"])

    def test_lawwatch_is_listed_with_optional_geography_key(self) -> None:
        ids = [s["id"] for s in self.data["sites"]]
        self.assertIn("lawwatch", ids)
        entry = next(e for e in self.catalogue["sites"] if e["site_id"] == "lawwatch")
        self.assertEqual(entry["url"], "https://lawwatch.grokforum.site/")
        self.assertEqual(entry["geo_key_status"], "exempt_optional")
        self.assertIs(entry["indexable"], False)


if __name__ == "__main__":
    unittest.main()
