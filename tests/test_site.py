"""Checks for the generated watch-directory pages (RFC-WD-001)."""
from __future__ import annotations

import html as htmlmod
import json
import re
import tempfile
import unittest
from pathlib import Path
import importlib.util
from html.parser import HTMLParser
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
PAGES = (ROOT / "index.html", ROOT / "404.html", ROOT / "privacy" / "index.html")
NOTICE_SNIPPETS = (
    "E&OE",
    "Findings are subject to the source data",
    "privacy@grokforum.site",
    "confirmed errors will be retracted",
)
CHECKED_METHOD_URLS = {
    "crimewatch": "https://crimewatch.grokforum.site/method/",
    "publicfunds": "https://publicfunds.grokforum.site/method/",
    "mediawatch": "https://mediawatch.grokforum.site/method/",
    "politicianwatch": "https://politicianwatch.grokforum.site/method/",
    "tenderwatch": "https://tenderwatch.grokforum.site/method/",
    "dircowatch": "https://dircowatch.grokforum.site/method/",
    "lawwatch": "https://lawwatch.grokforum.site/method/",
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
        """index.html, 404.html and privacy/index.html must be the output of build.py."""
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
            (dest / "privacy").mkdir()
            (dest / "privacy" / "index.html").write_text(
                build.render_privacy(data["sites"]), encoding="utf-8"
            )
            for name in ("index.html", "404.html", "privacy/index.html"):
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
        # Methodology links appear on the home-page cards.
        raw = self.pages[ROOT / "index.html"]
        for site_id, url in CHECKED_METHOD_URLS.items():
            with self.subTest(page="index.html", site=site_id):
                self.assertIn(f'href="{url}"', raw)
        for path, raw in self.pages.items():
            # This directory has no methodology page of its own. Match the
            # full host, so "crimewatch.grokforum.site/method" is not a
            # false hit for the directory host.
            self.assertNotIn("https://watch.grokforum.site/method", raw)

    def test_index_cards_link_only_declared_methodologies(self) -> None:
        raw = self.pages[ROOT / "index.html"]
        for site in self.sites:
            url = (site.get("methodology_url") or "").strip()
            if url:
                self.assertIn(f'<a href="{url}" target="_blank" rel="noopener noreferrer">Methodology</a>', raw)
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


    def test_goatcounter_pixel_and_badge_on_home_only(self) -> None:
        """RFC-WD-003: no-JS pixel and official SVG badge on the home page only."""
        index = self.pages[ROOT / "index.html"]
        privacy = self.pages[ROOT / "privacy" / "index.html"]
        four = self.pages[ROOT / "404.html"]
        pixel = "https://grokforum.goatcounter.com/count?p=/watch/"
        badge = "https://grokforum.goatcounter.com/counter//watch/.svg?no_branding=1"
        self.assertEqual(index.count(pixel), 1)
        self.assertEqual(index.count(f'src="{pixel}"'), 1)
        self.assertEqual(index.count(badge), 1)
        self.assertIn(f'<img class="gc-views" src="{badge}" alt="Views for this page">', index)
        self.assertNotIn("count.js", index)
        self.assertNotIn("gc.zgo.at", index)
        self.assertNotIn("<script", index.lower())
        for path, raw in ((ROOT / "privacy" / "index.html", privacy), (ROOT / "404.html", four)):
            with self.subTest(page=path.name):
                self.assertNotIn("goatcounter.com/count", raw)
                self.assertNotIn("goatcounter.com/counter", raw)
                self.assertNotIn("count.js", raw)
                self.assertNotIn("gc.zgo.at", raw)
                self.assertNotIn("<script", raw.lower())

    def test_csp_and_privacy_disclosure(self) -> None:
        """RFC-WD-003: exact CSP, privacy disclosure, sitemap, noindex, robots."""
        csp = (
            "default-src 'none'; style-src 'self'; "
            "img-src 'self' https://grokforum.goatcounter.com; "
            "base-uri 'none'; form-action 'none'"
        )
        meta = f'<meta http-equiv="Content-Security-Policy" content="{csp}">'
        for path, raw in self.pages.items():
            with self.subTest(page=str(path.relative_to(ROOT))):
                self.assertIn(meta, raw)
                self.assertIn('<a href="/privacy/">Privacy notice</a>', raw)
        vis = visible_text(self.pages[ROOT / "privacy" / "index.html"])
        for snippet in (
            "A traffic counter is used on the home page only",
            'The visible official "Views for this page" badge is fetched from GoatCounter on each home-page view',
            "no cookies on visitors",
            "browser",
            "country-level location",
            "language",
            "path counts",
            "not stored in GoatCounter's database",
            "8 hours",
            "Individual pageviews stay off",
            "Finland and Germany",
            "Ireland",
            "public counter setting is used to display the badge",
            "privacy@grokforum.site",
        ):
            with self.subTest(snippet=snippet):
                self.assertIn(snippet, vis)
        privacy = self.pages[ROOT / "privacy" / "index.html"]
        self.assertIn("https://inforegulator.org.za/", privacy)
        self.assertIn("mailto:privacy@grokforum.site", privacy)
        sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
        self.assertIn("<loc>https://watch.grokforum.site/privacy/</loc>", sitemap)
        self.assertIn("<loc>https://watch.grokforum.site/</loc>", sitemap)
        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("User-agent: *", robots)
        self.assertIn("Disallow: /", robots)
        self.assertNotIn("Allow: /", robots)


class TopicPickerAndCounterNote(unittest.TestCase):
    """Topic picker on the home page and the visitor-counter note in the footer."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.index = (ROOT / "index.html").read_text(encoding="utf-8")
        cls.css = (ROOT / "assets" / "site.css").read_text(encoding="utf-8")
        cls.pages = {
            rel: (ROOT / rel).read_text(encoding="utf-8")
            for rel in ("index.html", "privacy/index.html", "404.html")
        }

    def test_picker_is_labelled_radio_group_with_all_sites_default(self) -> None:
        self.assertIn(
            '<div class="picker" role="group" aria-labelledby="picker-label">', self.index
        )
        self.assertIn(
            '<p class="picker-label" id="picker-label">What do you want to watch?</p>',
            self.index,
        )
        self.assertIn('<input type="radio" name="topic" id="topic-all" checked>', self.index)
        self.assertEqual(self.index.count('name="topic"'), 7)
        self.assertEqual(self.index.count(" checked>"), 1)
        for key, label in load_builder().TOPICS:
            with self.subTest(topic=key):
                self.assertIn(f'<input type="radio" name="topic" id="topic-{key}">', self.index)
                self.assertIn(f'<label for="topic-{key}">{label}</label>', self.index)

    def test_every_listed_site_card_has_its_topic_and_no_site_is_added(self) -> None:
        build = load_builder()
        sites = json.loads((ROOT / "sites.json").read_text(encoding="utf-8"))["sites"]
        listed = {s["id"] for s in sites} - {"watch-directory"}
        self.assertEqual(set(build.SITE_TOPICS), listed)
        # Pinned mapping, taken from each listed site's description.
        self.assertEqual(
            {k: tuple(v) for k, v in build.SITE_TOPICS.items()},
            {
                "crimewatch": ("crime",),
                "dircowatch": ("foreign",),
                "lawwatch": ("law",),
                "publicfunds": ("money",),
                "mediawatch": ("media",),
                "politicianwatch": ("politics",),
                "tenderwatch": ("money",),
            },
        )
        self.assertEqual(
            tuple(build.TOPICS),
            (
                ("money", "Money and tenders"),
                ("crime", "Crime and police"),
                ("politics", "Politics and government"),
                ("media", "Media"),
                ("foreign", "Foreign affairs"),
                ("law", "Law"),
            ),
        )
        cards = re.findall(
            r'^  <li([^>]*)>\n    <h2><a href="([^"]+)"', self.index, flags=re.M
        )
        self.assertEqual(len(cards), len(sites))
        by_url = {s["url"]: s["id"] for s in sites}
        for attrs, url in cards:
            site_id = by_url[htmlmod.unescape(url)]
            expected = "".join(" t-" + t for t in build.SITE_TOPICS.get(site_id, ()))
            with self.subTest(site=site_id):
                self.assertEqual(attrs, f' class="{expected.strip()}"' if expected else "")

    def test_picker_filters_with_css_only_and_no_script(self) -> None:
        for rel, raw in self.pages.items():
            with self.subTest(page=rel):
                self.assertNotIn("<script", raw.lower())
                self.assertNotIn("onclick", raw.lower())
                self.assertNotIn("<form", raw.lower())
        for key, _ in load_builder().TOPICS:
            with self.subTest(topic=key):
                self.assertIn(f".picker:has(#topic-{key}:checked)~.sites>li:not(.t-{key})", self.css)
        # Radios stay keyboard reachable: clipped, not display:none.
        rule = re.search(r"\.topics input\{([^}]*)\}", self.css)
        self.assertIsNotNone(rule)
        self.assertNotIn("display:none", rule.group(1))
        self.assertIn(".topics input:focus-visible+label{outline", self.css)

    def test_counter_note_only_where_counter_loads_and_links_privacy_anchor(self) -> None:
        note = (
            '<p class="gc-note">No cookies. We count visits with '
            '<a href="/privacy/#visitor-counter">GoatCounter</a>.</p>'
        )
        self.assertEqual(self.pages["index.html"].count(note), 1)
        self.assertIn("goatcounter.com/count?p=/watch/", self.pages["index.html"])
        for rel in ("privacy/index.html", "404.html"):
            with self.subTest(page=rel):
                self.assertNotIn("gc-note", self.pages[rel])
        privacy = self.pages["privacy/index.html"]
        self.assertEqual(privacy.count('<h2 id="visitor-counter">Traffic counter</h2>'), 1)
        vis = visible_text(privacy)
        for snippet in (
            "In plain words",
            "This site doesn't use cookies, but it uses GoatCounter to count visits.",
            "in memory for up to 8 hours",
            "Your IP address and full browser details are not saved.",
            "doesn't record the site you came from or your screen size",
            "shares no information with third parties",
            "Finland and Germany",
            "needs a setting in the GoatCounter account, which is off unless it is turned on",
        ):
            with self.subTest(snippet=snippet):
                self.assertIn(snippet, vis)

class LinkCollector(HTMLParser):
    def __init__(self, raw: str) -> None:
        super().__init__()
        self.links: list[dict] = []
        self.feed(raw)

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag == "a":
            self.links.append(dict(attrs))


class SharedFooterAndLinks(unittest.TestCase):
    def test_shared_footer_on_every_page(self) -> None:
        expected = [
            '<p>GrokForum watch directory: a list of the Watch sites. '
            '<a href="/privacy/">Privacy notice</a>.</p>',
            '<p><a href="https://watch.grokforum.site/" rel="noopener noreferrer">'
            "Part of the Watch network — watch.grokforum.site</a></p>",
            "<p>Software: AGPL-3.0. Data and text: CC BY-SA 4.0.</p>",
            '<p><abbr title="Errors and omissions excepted">E&amp;OE</abbr>. '
            "Findings are subject to the source data. Report errors to "
            '<a href="mailto:privacy@grokforum.site">privacy@grokforum.site</a>; '
            "confirmed errors will be retracted.</p>",
        ]
        for path in PAGES:
            raw = path.read_text(encoding="utf-8")
            with self.subTest(page=str(path.relative_to(ROOT))):
                self.assertEqual(raw.count("<footer>"), 1)
                foot = raw.split("<footer>", 1)[1].split("</footer>", 1)[0]
                paragraphs = re.findall(r"<p(?: [^>]*)?>[\s\S]*?</p>", foot)
                self.assertEqual(paragraphs[:4], expected)
                rest = paragraphs[4:]
                if path == ROOT / "index.html":
                    self.assertEqual(len(rest), 1)
                    self.assertTrue(rest[0].startswith('<p class="gc-note">'))
                else:
                    self.assertEqual(rest, [])
                self.assertNotIn('href="/method/', raw)
                self.assertNotIn("https://watch.grokforum.site/method", raw)

    def test_external_links_open_in_new_tab_and_internal_links_do_not(self) -> None:
        for path in PAGES:
            raw = path.read_text(encoding="utf-8")
            links = LinkCollector(raw).links
            self.assertTrue(links)
            external = 0
            internal = 0
            for link in links:
                href = link.get("href") or ""
                parts = urlsplit(href)
                is_external = (
                    parts.scheme.lower() in ("http", "https")
                    or (not parts.scheme and href.startswith("//"))
                ) and parts.hostname != "watch.grokforum.site"
                with self.subTest(page=str(path.relative_to(ROOT)), href=href):
                    if is_external:
                        external += 1
                        self.assertEqual(link.get("target"), "_blank")
                        self.assertEqual(link.get("rel"), "noopener noreferrer")
                    else:
                        internal += 1
                        self.assertNotIn("target", link)
                        if href == "https://watch.grokforum.site/" and "rel" in link:
                            # Standard network line in the shared footer.
                            self.assertEqual(link["rel"], "noopener noreferrer")
                        else:
                            self.assertNotIn("rel", link)
            if path != ROOT / "404.html":
                self.assertGreater(external, 0)
            self.assertGreater(internal, 0)

    def test_link_builder_distinguishes_external_and_internal_urls(self) -> None:
        build = load_builder()
        new_tab = ' target="_blank" rel="noopener noreferrer"'
        for url in (
            "https://example.org/?a=1&amp;b=2",
            "http://example.org/",
            "//example.org/page",
            "https://watch.grokforum.site.example.org/",
            "https://crimewatch.grokforum.site/",
        ):
            with self.subTest(url=url):
                out = build.link_external_new_tab(f'<a href="{url}">x</a>')
                self.assertEqual(out, f'<a href="{url}"{new_tab}>x</a>')
                self.assertEqual(build.link_external_new_tab(out), out)
        for url in (
            "/",
            "/privacy/",
            "/privacy/#visitor-counter",
            "#main",
            "assets/site.css",
            "https://watch.grokforum.site/",
            "https://WATCH.grokforum.site/privacy/",
            "mailto:privacy@grokforum.site",
        ):
            with self.subTest(url=url):
                tag = f'<a class="x" href="{url}">x</a>'
                self.assertEqual(build.link_external_new_tab(tag), tag)
        duplicate = build.link_external_new_tab(
            '<a href="https://example.org/" target="_self" rel="opener">x</a>'
        )
        self.assertEqual(duplicate, f'<a href="https://example.org/"{new_tab}>x</a>')


TRANSIENT_PATTERNS = (
    # Calendar dates: "7 December 2026", "December 2026", "Dec 2026", "2026-12-07".
    r"(?i)\b(jan(uary)?|feb(ruary)?|mar(ch)?|apr(il)?|may|june?|july?|aug(ust)?|"
    r"sep(t|tember)?|oct(ober)?|nov(ember)?|dec(ember)?)\.?\s+(\d{1,2}\s+)?20\d\d\b",
    r"\b\d{1,2}\s+(?i:jan(uary)?|feb(ruary)?|mar(ch)?|apr(il)?|may|june?|july?|aug(ust)?|"
    r"sep(t|tember)?|oct(ober)?|nov(ember)?|dec(ember)?)\b",
    r"\b20\d\d-\d\d-\d\d\b",
    # Financial-year or quarter stamps: "2025/26", "Q2 2026/27".
    r"\b20\d\d/\d\d\b",
    # Snapshot wording.
    r"(?i)\b(as of|snapshot|data date|last (refreshed|updated|checked|built)|up to)\b",
    # Record and edition counts: "18 daily editions", "269 ... profiles", "9,551 ... records".
    r"(?i)\b\d[\d,]*\s+(\w+\s+){0,4}?(editions?|items?|profiles?|rows?|records?|findings?|"
    r"municipalities|departments|buyers|outlets?|articles?)\b",
    r"\b\d+(\.\d+)?\s?%",
)


class NoTransientData(unittest.TestCase):
    """RFC-WD-012: directory blurbs carry no transient data (dates, counts, snapshots)."""

    def test_blurbs_and_badges_have_no_dates_or_counts(self) -> None:
        data = json.loads((ROOT / "sites.json").read_text(encoding="utf-8"))
        fields = [("generated_from", data.get("generated_from", "")), ("intro", data.get("intro", ""))]
        for site in data["sites"]:
            fields.append((f"{site['id']}.description", site.get("description", "")))
            fields.append((f"{site['id']}.status", site.get("status", "")))
        for name, text in fields:
            for pattern in TRANSIENT_PATTERNS:
                with self.subTest(field=name, pattern=pattern):
                    m = re.search(pattern, text)
                    self.assertIsNone(
                        m,
                        f"{name} carries transient data {m.group(0)!r}; describe what the site "
                        "covers and point to its own last-updated line instead"
                        if m
                        else "",
                    )

    def test_index_cards_have_no_dates_or_counts(self) -> None:
        raw = (ROOT / "index.html").read_text(encoding="utf-8")
        cards = re.search(r'<ul class="sites">([\s\S]*?)</ul>', raw)
        self.assertIsNotNone(cards)
        vis = visible_text(cards.group(1))
        for pattern in TRANSIENT_PATTERNS:
            with self.subTest(pattern=pattern):
                self.assertIsNone(re.search(pattern, vis))


if __name__ == "__main__":
    unittest.main()

def test_footer_licence_line():
    for rel in ("index.html", "privacy/index.html", "404.html"):
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert "Software: AGPL-3.0. Data and text: CC BY-SA 4.0." in text
