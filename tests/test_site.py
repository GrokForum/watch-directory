"""Checks for the generated watch-directory pages (RFC-WD-001)."""
from __future__ import annotations

import html as htmlmod
import json
import re
import tempfile
import unittest
from pathlib import Path
import importlib.util

ROOT = Path(__file__).resolve().parents[1]
PAGES = (ROOT / "index.html", ROOT / "404.html")
NOTICE_SNIPPETS = (
    "E&OE",
    "Findings on the Watch sites are subject to the source data",
    "each site publishes its methodology",
    "privacy@grokforum.site",
    "confirmed errors will be retracted",
)
CHECKED_METHOD_URLS = {
    "crimewatch": "https://crimewatch.grokforum.site/method/",
    "publicfunds": "https://publicfunds.grokforum.site/method/",
    "mediawatch": "https://mediawatch.grokforum.site/method/",
    "politicianwatch": "https://politicianwatch.grokforum.site/method/",
    "tenderwatch": "https://tenderwatch.grokforum.site/method/",
}


def load_builder():
    spec = importlib.util.spec_from_file_location("wd_build", ROOT / "build.py")
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def visible_text(raw: str) -> str:
    # Drop tags, unescape entities, collapse whitespace.
    no_tags = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", " ", raw, flags=re.I)
    no_tags = re.sub(r"<[^>]+>", " ", no_tags)
    return re.sub(r"\s+", " ", htmlmod.unescape(no_tags)).strip()


def robots_meta(raw: str) -> str | None:
    head = raw.split("<body", 1)[0]
    m = re.search(r'<meta\s+name="robots"\s+content="([^"]*)"', head, flags=re.I)
    return m.group(1) if m else None


class SitePages(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.sites = json.loads((ROOT / "sites.json").read_text(encoding="utf-8"))["sites"]
        cls.pages = {p: p.read_text(encoding="utf-8") for p in PAGES}

    def test_committed_pages_match_builder(self) -> None:
        """index.html and 404.html must be the output of build.py."""
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            (dest / "sites.json").write_text(
                (ROOT / "sites.json").read_text(encoding="utf-8"), encoding="utf-8"
            )
            build = load_builder()
            data = json.loads((dest / "sites.json").read_text(encoding="utf-8"))
            (dest / "index.html").write_text(
                build.render_index(data["sites"], data["intro"]), encoding="utf-8"
            )
            (dest / "404.html").write_text(build.render_404(data["sites"]), encoding="utf-8")
            for name in ("index.html", "404.html"):
                self.assertEqual(
                    (dest / name).read_text(encoding="utf-8"),
                    (ROOT / name).read_text(encoding="utf-8"),
                    f"{name} is not the current build.py output; run python3 build.py",
                )

    def test_every_page_has_eoe_notice(self) -> None:
        for path, raw in self.pages.items():
            vis = visible_text(raw)
            for snippet in NOTICE_SNIPPETS:
                with self.subTest(page=path.name, snippet=snippet):
                    self.assertIn(snippet, vis)
            self.assertIn('mailto:privacy@grokforum.site', raw)
            self.assertIn('<abbr title="Errors and omissions excepted">E&amp;OE</abbr>', raw)

    def test_every_page_has_checked_methodology_links(self) -> None:
        for path, raw in self.pages.items():
            for site_id, url in CHECKED_METHOD_URLS.items():
                with self.subTest(page=path.name, site=site_id):
                    self.assertIn(f'href="{url}"', raw)
            # This directory has no methodology page of its own. Match the
            # full host, so "crimewatch.grokforum.site/method" is not a
            # false hit for the directory host.
            self.assertNotIn("https://watch.grokforum.site/method", raw)

    def test_index_cards_link_only_declared_methodologies(self) -> None:
        raw = self.pages[ROOT / "index.html"]
        for site in self.sites:
            url = (site.get("methodology_url") or "").strip()
            if url:
                self.assertIn(f'<a href="{url}">Methodology</a>', raw)
            else:
                # The site card should not grow a methodology href of its own.
                # Footer links for other sites are fine; this asserts the data file
                # only lists URLs we also expect in CHECKED_METHOD_URLS.
                self.assertNotIn(url, CHECKED_METHOD_URLS.values())
        declared = {
            s["id"]: s["methodology_url"]
            for s in self.sites
            if (s.get("methodology_url") or "").strip()
        }
        self.assertEqual(declared, CHECKED_METHOD_URLS)

    def test_noindex_and_draft_on_every_page(self) -> None:
        for path, raw in self.pages.items():
            with self.subTest(page=path.name):
                content = robots_meta(raw)
                self.assertIsNotNone(content)
                self.assertIn("noindex", content.lower())
                self.assertIn("nofollow", content.lower())
                vis = visible_text(raw)
                self.assertRegex(vis, r"(?i)\bdraft\b")

    def test_robots_txt_disallow_all(self) -> None:
        text = (ROOT / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("User-agent: *", text)
        self.assertIn("Disallow: /", text)
        self.assertNotIn("Allow: /", text)

    def test_index_syncs_with_sites_json_and_indexing_gates_hold(self) -> None:
        """index.html stays in sync with sites.json; noindex and robots Disallow: / stay intact."""
        data = json.loads((ROOT / "sites.json").read_text(encoding="utf-8"))
        index = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn(htmlmod.escape(data["intro"]), index)
        for site in data["sites"]:
            with self.subTest(site=site["id"]):
                self.assertIn(htmlmod.escape(site["name"]), index)
                self.assertIn(htmlmod.escape(site["url"]), index)
                self.assertIn(htmlmod.escape(site["status"]), index)
                self.assertIn(htmlmod.escape(site["description"], quote=True), index)
                for repo in site.get("repos") or []:
                    self.assertIn(htmlmod.escape(repo["url"]), index)
                    self.assertIn(htmlmod.escape(repo["name"]), index)
                method = (site.get("methodology_url") or "").strip()
                if method:
                    self.assertIn(f'href="{htmlmod.escape(method, quote=True)}"', index)
        # Landing attribution stays as plain text: https://grokforum.site/ returns 404.
        self.assertIn("Part of grokforum.site", index)
        self.assertNotIn('href="https://grokforum.site/"', index)
        self.assertNotIn('href="https://grokforum.site/"', (ROOT / "404.html").read_text(encoding="utf-8"))
        for path, raw in self.pages.items():
            with self.subTest(gate="noindex", page=path.name):
                content = robots_meta(raw)
                self.assertIsNotNone(content)
                self.assertIn("noindex", content.lower())
                self.assertIn("nofollow", content.lower())
        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("User-agent: *", robots)
        self.assertIn("Disallow: /", robots)


if __name__ == "__main__":
    unittest.main()
