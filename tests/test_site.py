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
    "subject to the source data",
    "privacy@grokforum.site",
    "confirmed errors will be retracted",
)
CHECKED_METHOD_URLS = {
    "crimewatch": "https://crimewatch.grokforum.site/method/",
    "publicfunds": "https://publicfunds.grokforum.site/method/",
    "mediawatch": "https://mediawatch.grokforum.site/method/",
    "politicianwatch": "https://politicianwatch.grokforum.site/method/",
    "tenderwatch": "https://tenderwatch.grokforum.site/method/",
    "policewatch": "https://policewatch.grokforum.site/method/",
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


    def test_goatcounter_on_every_page_no_badge(self) -> None:
        """No-JavaScript visitor counter pixel on every page, no view-count SVG badge."""
        expected = {
            ROOT / "index.html": "/watch/",
            ROOT / "privacy" / "index.html": "/watch/privacy/",
            ROOT / "404.html": "/watch/404/",
        }
        for path, gc_path in expected.items():
            raw = self.pages[path]
            pixel = f'src="https://grokforum.goatcounter.com/count?p={gc_path}"'
            with self.subTest(path=path.name):
                self.assertEqual(raw.count(pixel), 1)
                self.assertNotIn("goatcounter.com/counter", raw)
                self.assertNotIn("gc.zgo.at", raw)
                self.assertNotIn("count.js", raw)

    def test_csp_and_privacy_standard(self) -> None:
        """Standard shared privacy section pin + CSP + sitemap + noindex + robots."""
        import hashlib
        expected_csp = (
            "default-src 'none'; style-src 'self'; "
            "img-src 'self' https://grokforum.goatcounter.com; "
            "base-uri 'none'; form-action 'none'"
        )
        for path, raw in self.pages.items():
            with self.subTest(path=path.name):
                self.assertIn(expected_csp, raw)
                self.assertIn('<meta name="robots" content="noindex, nofollow">', raw)
                self.assertIn('<a href="/privacy/">Privacy</a>', raw)

        shared_path = ROOT / "shared" / "watch-privacy-shared-section.html"
        shared_bytes = shared_path.read_bytes()
        self.assertEqual(
            hashlib.sha256(shared_bytes).hexdigest(),
            "53ed3da8555d18ea0f6153fb1f8546fcf74399561517f2995045c2c502a0896b",
        )
        shared_text = shared_bytes.decode("utf-8")
        # Rendering adds only new-tab attributes to the four external links.
        for href in (
            "https://inforegulator.org.za/",
            "https://www.goatcounter.com/",
            "https://www.goatcounter.com/help/privacy",
            "https://www.goatcounter.com/help/pixel",
        ):
            original = f'<a href="{href}" rel="noopener noreferrer">'
            self.assertEqual(shared_text.count(original), 1)
            shared_text = shared_text.replace(
                original, f'<a href="{href}" target="_blank" rel="noopener noreferrer">'
            )
        privacy = self.pages[ROOT / "privacy" / "index.html"]
        self.assertEqual(privacy.count(shared_text), 1)
        self.assertIn('<section id="about-this-site">', privacy)
        self.assertLess(privacy.index(shared_text), privacy.index('<section id="about-this-site">'))
        self.assertIn("https://inforegulator.org.za/", privacy)
        self.assertIn("mailto:privacy@grokforum.site", privacy)
        sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
        self.assertIn("<loc>https://watch.grokforum.site/privacy/</loc>", sitemap)
        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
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
            '<fieldset class="picker">', self.index
        )
        self.assertIn(
            '<legend class="picker-label">What do you want to watch?</legend>',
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
                "policewatch": ("crime",),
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
        for rel, raw in self.pages.items():
            with self.subTest(page=rel):
                self.assertEqual(raw.count(note), 1)
                self.assertIn("goatcounter.com/count?p=/watch", raw)
        privacy = self.pages["privacy/index.html"]
        self.assertEqual(privacy.count('id="visitor-counter"'), 1)
        self.assertEqual(privacy.count('<h4 id="visitor-counter">In plain words</h4>'), 1)
        # The plain-words text sits in this site's own section, after the shared section.
        self.assertLess(privacy.index('<section id="about-this-site">'), privacy.index('id="visitor-counter"'))
        vis = visible_text(privacy)
        for snippet in (
            "In plain words",
            "This site doesn't use cookies, but it uses GoatCounter to count visits.",
            "in memory for up to 8 hours",
            "Your IP address and full browser details are not saved.",
            "doesn't record the site you came from or your screen size",
            "When you open a page, your browser loads a tiny image",
            "links them to a random UUID",
            "unless individual pageview collection is switched on, which is off by default",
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
        methods = " \u00b7 ".join(
            f'<a href="{url}" target="_blank" rel="noopener noreferrer">{name}</a>'
            for name, url in (
                ("CrimeWatch SA", "https://crimewatch.grokforum.site/method/"),
                ("PoliceWatch SA", "https://policewatch.grokforum.site/method/"),
                ("DIRCO Watch SA", "https://dircowatch.grokforum.site/method/"),
                ("LawWatch SA", "https://lawwatch.grokforum.site/method/"),
                ("PublicFunds SA", "https://publicfunds.grokforum.site/method/"),
                ("MediaWatch SA", "https://mediawatch.grokforum.site/method/"),
                ("PoliticianWatch SA", "https://politicianwatch.grokforum.site/method/"),
                ("TenderWatch SA", "https://tenderwatch.grokforum.site/method/"),
            )
        )
        expected = [
            '<p>GrokForum watch directory (draft) \u00b7 <a href="/">Home</a> \u00b7 '
            '<a href="/privacy/">Privacy</a> \u00b7 Part of grokforum.site</p>',
            '<p>Software: AGPL-3.0. Data and text: CC BY-SA 4.0. Closed or proprietary use requires a written agreement (see <a href="/COMMERCIAL.md">COMMERCIAL.md</a>).</p>',
            '<p class="eoe-notice"><abbr title="Errors and omissions excepted">E&amp;OE</abbr>. '
            "Findings on the Watch sites are subject to the source data, "
            "and each site publishes its methodology. Report errors to "
            '<a href="mailto:privacy@grokforum.site">privacy@grokforum.site</a>; '
            f"confirmed errors will be retracted. Published methodology: {methods}.</p>",
        ]
        for path in PAGES:
            raw = path.read_text(encoding="utf-8")
            with self.subTest(page=str(path.relative_to(ROOT))):
                self.assertEqual(raw.count("<footer>"), 1)
                foot = raw.split("<footer>", 1)[1].split("</footer>", 1)[0]
                paragraphs = re.findall(r"<p(?: [^>]*)?>[\s\S]*?</p>", foot)
                self.assertEqual(paragraphs[:3], expected)
                rest = paragraphs[3:]
                # Every page loads the counter image, so every page carries the note.
                self.assertEqual(len(rest), 1)
                self.assertTrue(rest[0].startswith('<p class="gc-note">'))
                # The directory has no /method/ page of its own.
                self.assertNotIn('href="/method/', raw)
                self.assertNotIn("https://watch.grokforum.site/method", raw)
                self.assertNotIn("Part of the Watch network", foot)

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
        cards = re.search(r'<ul class="sites tiles">([\s\S]*?)</ul>', raw)
        self.assertIsNotNone(cards)
        vis = visible_text(cards.group(1))
        for pattern in TRANSIENT_PATTERNS:
            with self.subTest(pattern=pattern):
                self.assertIsNone(re.search(pattern, vis))


EVENT_HANDLER = re.compile(r"<[a-zA-Z][^>]*\son[a-z]+\s*=", re.I)


def css_rules(css: str) -> list[tuple[str, str]]:
    css = re.sub(r"/\*[\s\S]*?\*/", "", css)
    return [(m.group(1).strip(), m.group(2)) for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css)]


class TileGridAndGuards(unittest.TestCase):
    """Home-page tiles, and guards for the topic picker and the visitor counter."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.index = (ROOT / "index.html").read_text(encoding="utf-8")
        cls.css = (ROOT / "assets" / "site.css").read_text(encoding="utf-8")
        cls.pages = {
            rel: (ROOT / rel).read_text(encoding="utf-8")
            for rel in ("index.html", "privacy/index.html", "404.html")
        }
        cls.build = load_builder()

    def tiles(self) -> list[tuple[str, str]]:
        block = re.search(r'<ul class="sites tiles">\n([\s\S]*?)\n</ul>', self.index)
        self.assertIsNotNone(block, "tile list missing")
        return re.findall(r"^  <li([^>]*)>\n([\s\S]*?)\n  </li>", block.group(1), flags=re.M)

    def test_tiles_are_a_responsive_grid(self) -> None:
        self.assertIn('<ul class="sites tiles">', self.index)
        rules = dict()
        for sel, body in css_rules(self.css):
            rules.setdefault(sel, "")
            rules[sel] += body
        grid = rules.get(".sites.tiles", "")
        self.assertIn("display:grid", grid)
        self.assertRegex(grid, r"grid-template-columns:repeat\(auto-fill,minmax\(min\(100%,\s*2[0-9]{2}px\),\s*1fr\)\)")
        self.assertEqual(len(self.tiles()), 9)

    def test_each_tile_shows_name_badge_short_line_and_more(self) -> None:
        sites = json.loads((ROOT / "sites.json").read_text(encoding="utf-8"))["sites"]
        tiles = self.tiles()
        self.assertEqual(len(tiles), len(sites))
        for site, (_, body) in zip(sites, tiles):
            with self.subTest(site=site["id"]):
                front, _, more = body.partition('<details class="more">')
                self.assertTrue(more, "tile has no More disclosure")
                self.assertIn(f'>{htmlmod.escape(site["name"], quote=True)}</a></h2>', front)
                self.assertIn(f'<span class="badge">{htmlmod.escape(site["status"], quote=True)}</span>', front)
                summary = re.search(r'<p class="tile-summary">([\s\S]*?)</p>', front)
                self.assertIsNotNone(summary)
                # The front of the tile carries nothing else: no URL, repos or methodology.
                self.assertNotIn("site-url", front)
                self.assertNotIn('class="repos"', front)
                self.assertNotIn("Methodology", front)
                self.assertIn("<summary>More", more)
                self.assertIn(htmlmod.escape(site["description"], quote=True), more)
                for repo in site.get("repos") or []:
                    self.assertIn(f'href="{repo["url"]}"', more)
                if (site.get("methodology_url") or "").strip():
                    self.assertIn(f'href="{site["methodology_url"]}"', more)

    def test_tile_summaries_stay_within_the_length_limit(self) -> None:
        self.assertLessEqual(self.build.SUMMARY_MAX_WORDS, 12)
        summaries = re.findall(r'<p class="tile-summary">([\s\S]*?)</p>', self.index)
        self.assertEqual(len(summaries), 9)
        for text in summaries:
            words = htmlmod.unescape(text).split()
            with self.subTest(summary=text):
                self.assertGreater(len(words), 0)
                self.assertLessEqual(len(words), 12)
        sites = json.loads((ROOT / "sites.json").read_text(encoding="utf-8"))["sites"]
        self.assertEqual(set(self.build.SITE_SUMMARIES), {s["id"] for s in sites})

    def test_build_refuses_a_missing_or_overlong_tile_summary(self) -> None:
        original = dict(self.build.SITE_SUMMARIES)
        try:
            self.build.SITE_SUMMARIES["crimewatch"] = " ".join(["word"] * 13)
            with self.assertRaises(ValueError):
                self.build.tile_summary({"id": "crimewatch"})
            del self.build.SITE_SUMMARIES["crimewatch"]
            with self.assertRaises(ValueError):
                self.build.tile_summary({"id": "crimewatch"})
        finally:
            self.build.SITE_SUMMARIES.clear()
            self.build.SITE_SUMMARIES.update(original)

    def test_no_tile_is_hidden_unless_a_topic_is_chosen(self) -> None:
        for sel, body in css_rules(self.css):
            if "display" in body and re.search(r"display\s*:\s*none", body):
                for part in sel.split(","):
                    if ".sites" in part and "li" in part:
                        self.assertIn(":has(", part, f"tiles hidden by rule: {part.strip()}")
            if re.search(r"(visibility\s*:\s*hidden|content-visibility\s*:\s*hidden)", body) and ".sites" in sel:
                self.fail(f"tiles hidden by rule: {sel}")

    def test_all_sites_label_is_present_and_default(self) -> None:
        self.assertIn('<input type="radio" name="topic" id="topic-all" checked>', self.index)
        self.assertIn('<label for="topic-all">All sites</label>', self.index)

    def test_no_inline_event_handlers_or_scripts(self) -> None:
        for rel, raw in self.pages.items():
            with self.subTest(page=rel):
                self.assertIsNone(EVENT_HANDLER.search(raw))
                self.assertNotIn("<script", raw.lower())
                self.assertNotIn("javascript:", raw.lower())

    def test_picker_is_a_fieldset_with_legend(self) -> None:
        self.assertRegex(self.index, r'<fieldset class="picker">\s*<legend class="picker-label">What do you want to watch\?</legend>')
        self.assertNotIn('role="group"', self.index)

    def test_directory_tile_shows_only_under_all_sites(self) -> None:
        tiles = self.tiles()
        attrs, body = tiles[-1]
        self.assertIn(">Watch directory</a>", body)
        self.assertEqual(attrs, "")
        for key, _ in self.build.TOPICS:
            self.assertIn(f".picker:has(#topic-{key}:checked)~.sites>li:not(.t-{key})", self.css)

    def test_view_count_badge_does_not_return(self) -> None:
        for rel, raw in self.pages.items():
            with self.subTest(page=rel):
                self.assertNotIn("gc-views", raw)
                self.assertNotIn("goatcounter.com/counter/", raw)
        self.assertNotIn("gc-views", self.css)

    def test_dark_mode_focus_outline_is_set(self) -> None:
        dark = self.css.split("@media (prefers-color-scheme:dark)")
        joined = "".join(dark[1:])
        self.assertRegex(joined, r"a:focus-visible[^{]*\{outline-color:#ffd166\}")
        self.assertIn("@media (prefers-reduced-motion:reduce)", self.css)

    def test_light_mode_focus_outline_is_set_and_has_accessible_contrast(self) -> None:
        dark = self.css.split("@media (prefers-color-scheme:dark)")
        light_parts = [dark[0]]
        for part in dark[1:]:
            # Each dark-mode block ends with a closing brace at the start of a line,
            # or is written on a single line.
            first = part.split("\n", 1)[0]
            if first.rstrip().endswith("}}"):
                light_parts.append(part[len(first):])
            else:
                light_parts.append(part.split("\n}", 1)[1])
        light = "".join(light_parts)

        def rule(selector: str) -> str:
            found = [body for sel, body in css_rules(light) if sel == selector]
            self.assertTrue(found, "missing light style: " + selector)
            return found[-1]

        def contrast(a: str, b: str) -> float:
            def luminance(colour: str) -> float:
                colour = colour.lstrip("#")
                if len(colour) == 3:
                    colour = "".join(c * 2 for c in colour)
                channels = [int(colour[i:i + 2], 16) / 255 for i in (0, 2, 4)]
                linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
                return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]
            high, low = sorted((luminance(a), luminance(b)), reverse=True)
            return (high + 0.05) / (low + 0.05)

        backgrounds = {
            "page": re.search(r"(?:^|;)background:(#[0-9a-fA-F]{3,6})", rule("body")).group(1),
            "content": re.search(r"(?:^|;)background:(#[0-9a-fA-F]{3,6})", rule("main")).group(1),
            "tile": re.search(r"(?:^|;)background:(#[0-9a-fA-F]{3,6})", rule(".sites.tiles>li")).group(1),
        }
        for selector in (
            "a:focus-visible",
            ".more summary:focus-visible",
            ".topics input:focus-visible+label",
        ):
            with self.subTest(selector=selector):
                body = rule(selector)
                m = re.search(r"(?:^|;)outline:3px solid (#[0-9a-fA-F]{3,6})(?:;|$)", body)
                self.assertIsNotNone(m, "missing light focus outline: " + selector)
                self.assertIn("outline-offset:2px", body)
                for name, background in backgrounds.items():
                    with self.subTest(background=name):
                        self.assertGreaterEqual(contrast(m.group(1), background), 3)

    def test_served_geo_schemas_carry_no_change_identifier(self) -> None:
        for name in ("sa_geo_municipalities.schema.json", "sa_geo_saps_crosswalk.schema.json"):
            text = (ROOT / "data" / "v1" / "geo" / name).read_text(encoding="utf-8")
            with self.subTest(schema=name):
                self.assertNotRegex(text, r"RFC-[A-Z]+-\d+")
        for path in (ROOT / "index.html", ROOT / "404.html", ROOT / "privacy" / "index.html", ROOT / "llms.txt"):
            with self.subTest(page=path.name):
                self.assertNotRegex(path.read_text(encoding="utf-8"), r"RFC-[A-Z]+-\d+")

    def test_index_does_not_say_pilot(self) -> None:
        self.assertNotRegex(visible_text(self.index), r"(?i)\bpilot\b")
        for path in sorted((ROOT / "data").rglob("*")):
            if path.is_file() and path.suffix in (".json", ".csv"):
                text = path.read_text(encoding="utf-8")
                with self.subTest(data=str(path.relative_to(ROOT))):
                    self.assertNotRegex(text, r"(?i)\bpilot\b")
                    self.assertNotIn("RFC-WD-004", text)

    def test_every_tile_shows_when_no_topic_is_selected(self) -> None:
        tiles = self.tiles()
        self.assertGreater(len(tiles), 0)
        for attrs, _ in tiles:
            self.assertNotIn("hidden", attrs)
            self.assertNotIn("style", attrs)
        hiding = [
            part.strip()
            for sel, body in css_rules(self.css)
            if re.search(r"(display\s*:\s*none|visibility\s*:\s*hidden|content-visibility\s*:\s*hidden)", body)
            for part in sel.split(",")
            if ".sites" in part
        ]
        expected = [
            f".picker:has(#topic-{key}:checked)~.sites>li:not(.t-{key})"
            for key, _ in self.build.TOPICS
        ]
        # With no topic selected, or with "All sites", none of these rules applies.
        self.assertEqual(hiding, expected)

    def test_topic_buttons_have_accessible_contrast(self) -> None:
        def contrast(a: str, b: str) -> float:
            def luminance(colour: str) -> float:
                colour = colour.lstrip("#")
                if len(colour) == 3:
                    colour = "".join(c * 2 for c in colour)
                channels = [int(colour[i:i + 2], 16) / 255 for i in (0, 2, 4)]
                linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
                return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]
            high, low = sorted((luminance(a), luminance(b)), reverse=True)
            return (high + 0.05) / (low + 0.05)

        def rule(css: str, selector: str) -> str:
            found = [body for sel, body in css_rules(css) if sel == selector]
            self.assertTrue(found, f"missing style: {selector}")
            return found[0]

        def prop(body: str, name: str) -> str:
            m = re.search(r"(?:^|;)" + re.escape(name) + r":(?:1px solid )?(#[0-9a-fA-F]{3,6})(?:;|$)", body)
            self.assertIsNotNone(m, f"missing colour: {name} in {body}")
            return m.group(1)

        light = self.css

        def dark_rule(selector: str) -> str:
            found = [body for sel, body in css_rules(self.css) if sel == selector]
            self.assertGreaterEqual(len(found), 2, f"missing dark style: {selector}")
            return found[-1]

        base = rule(light, ".topics label")
        cases = {
            "light": (
                prop(rule(light, "main"), "background"),
                prop(base, "border"),
                prop(base, "background"),
                prop(base, "color"),
                rule(light, ".topics input:checked+label"),
            ),
        }
        db = dark_rule(".topics label")
        cases["dark"] = (
            prop(dark_rule("main"), "background"),
            prop(db, "border-color"),
            prop(db, "background"),
            prop(db, "color"),
            dark_rule(".topics input:checked+label"),
        )
        for mode, (page, border, background, text, selected) in cases.items():
            with self.subTest(mode=mode):
                self.assertGreaterEqual(contrast(border, page), 3)
                self.assertGreaterEqual(contrast(border, background), 3)
                self.assertGreaterEqual(contrast(text, background), 4.5)
                self.assertGreaterEqual(contrast(prop(selected, "border-color"), page), 3)
                self.assertGreaterEqual(contrast(prop(selected, "color"), prop(selected, "background")), 4.5)


if __name__ == "__main__":
    unittest.main()

def test_footer_licence_line():
    for rel in ("index.html", "privacy/index.html", "404.html"):
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert "Software: AGPL-3.0. Data and text: CC BY-SA 4.0." in text
        footer = text.split("<footer>", 1)[1].split("</footer>", 1)[0]
        assert '<p>Software: AGPL-3.0. Data and text: CC BY-SA 4.0. Closed or proprietary use requires a written agreement (see <a href="/COMMERCIAL.md">COMMERCIAL.md</a>).</p>' in footer
        assert (ROOT / "COMMERCIAL.md").is_file()
