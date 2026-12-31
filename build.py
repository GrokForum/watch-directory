#!/usr/bin/env python3
"""Render plain HTML from sites.json. No JavaScript is used on the site.

Edit sites.json, run this script, then commit the generated pages.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
SITE = "https://watch.grokforum.site"
CSP = "default-src 'none'; style-src 'self'; img-src 'self' https://grokforum.goatcounter.com; base-uri 'none'; form-action 'none'"
# grokforum.site/ returned HTTP 404 on 1 Dec 2026 (Africa/Johannesburg);
# keep the attribution as plain text until a live landing URL exists.
BANNER = (
    '<div class="draft" role="note"><p><strong>DRAFT.</strong> This site is an unfinished draft. '
    "Drafts are labelled. "
    "Part of grokforum.site</p></div>"
)
CONTACT_EMAIL = "privacy@grokforum.site"
INFO_REGULATOR_URL = "https://inforegulator.org.za/"
SHARED_PRIVACY_PATH = ROOT / "shared" / "watch-privacy-shared-section.html"


def gc_pixel(path: str) -> str:
    norm = "/404/" if path == "/404.html" else path
    if not norm.startswith("/"):
        norm = "/" + norm
    if not norm.endswith("/"):
        norm = norm + "/"
    return (
        f'<img src="https://grokforum.goatcounter.com/count?p=/watch{norm}" '
        'alt="" width="1" height="1">'
    )


# Topic picker on the home page. Topics follow each listed site's description.
# A topic is offered only when at least one listed site has it.
TOPICS = (
    ("money", "Money and tenders"),
    ("crime", "Crime and police"),
    ("politics", "Politics and government"),
    ("media", "Media"),
    ("foreign", "Foreign affairs"),
    ("law", "Law"),
)
SITE_TOPICS = {
    "crimewatch": ("crime",),
    "policewatch": ("crime",),
    "dircowatch": ("foreign",),
    "lawwatch": ("law",),
    "publicfunds": ("money",),
    "mediawatch": ("media",),
    "politicianwatch": ("politics",),
    "tenderwatch": ("money",),
}


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def methodology_entries(sites: list[dict]) -> list[tuple[str, str]]:
    """Return (name, url) for sites that have a checked methodology page."""
    out: list[tuple[str, str]] = []
    for site in sites:
        url = (site.get("methodology_url") or "").strip()
        if url:
            out.append((site["name"], url))
    return out


def footer(sites: list[dict], path: str = "/") -> str:
    methods = methodology_entries(sites)
    method_html = ""
    if methods:
        links = " · ".join(
            f'<a href="{esc(url)}">{esc(name)}</a>' for name, url in methods
        )
        method_html = f" Published methodology: {links}."
    notice = (
        '<p class="eoe-notice">'
        '<abbr title="Errors and omissions excepted">E&amp;OE</abbr>. '
        "Findings on the Watch sites are subject to the source data, "
        "and each site publishes its methodology. Report errors to "
        f'<a href="mailto:{esc(CONTACT_EMAIL)}">{esc(CONTACT_EMAIL)}</a>'
        "; confirmed errors will be retracted."
        f"{method_html}</p>"
    )
    counter_html = f"{gc_pixel(path)}\n"
    # The note goes on every page, because every page loads the counter image.
    gc_note = (
        '<p class="gc-note">No cookies. We count visits with '
        '<a href="/privacy/#visitor-counter">GoatCounter</a>.</p>\n'
    )
    return (
        "<footer>\n"
        '<p>GrokForum watch directory (draft) · '
        '<a href="/">Home</a> · '
        '<a href="/privacy/">Privacy</a> · '
        "Part of grokforum.site</p>\n"
        '<p>Software: AGPL-3.0. Data and text: CC BY-SA 4.0. Closed or proprietary use requires a written agreement (see <a href="/COMMERCIAL.md">COMMERCIAL.md</a>).</p>\n'
        f"{notice}\n"
        f"{gc_note}"
        f"{counter_html}</footer>"
    )


ANCHOR = re.compile(r"<a\b(?:[^>\"']|\"[^\"]*\"|'[^']*')*>", re.I)
HREF = re.compile(r"""\shref\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.I)


def link_external_new_tab(document: str) -> str:
    """Open links to other websites in a new tab; leave other links unchanged."""
    def replace(match: re.Match) -> str:
        tag = match.group(0)
        href = HREF.search(tag)
        if not href:
            return tag
        url = html.unescape(href.group(1) if href.group(1) is not None else href.group(2))
        parts = urlsplit(url.strip())
        scheme = parts.scheme.lower()
        if not (scheme in ("http", "https") or (not scheme and url.strip().startswith("//"))):
            return tag
        if (parts.hostname or "").lower() == "watch.grokforum.site":
            return re.sub(r"""\s(?:target|rel)\s*=\s*(?:"[^"]*"|'[^']*')""", "", tag, flags=re.I)
        tag = re.sub(r"""\s(?:target|rel)\s*=\s*(?:"[^"]*"|'[^']*')""", "", tag, flags=re.I)
        return tag[:-1] + ' target="_blank" rel="noopener noreferrer">'

    return ANCHOR.sub(replace, document)


def head(title: str, path: str, description: str) -> str:
    canon = SITE + path
    return f"""<!doctype html>
<html lang="en-ZA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{esc(description)}">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="referrer" content="no-referrer">
<meta name="robots" content="noindex, nofollow">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/site.css">
<title>DRAFT · {esc(title)}</title>
<link rel="canonical" href="{esc(canon)}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{BANNER}
"""


def page(
    title: str,
    path: str,
    description: str,
    body: str,
    sites: list[dict],
) -> str:
    return link_external_new_tab(
        head(title, path, description)
        + f'<main id="main">\n{body}\n</main>\n'
        + footer(sites, path=path)
        + "\n</body>\n</html>\n"
    )


def repo_links(repos: list[dict]) -> str:
    if not repos:
        return ""
    parts = []
    for r in repos:
        parts.append(
            f'<a href="{esc(r["url"])}">{esc(r["name"])}</a> '
            f'<span class="kind">{esc(r["kind"])}</span>'
        )
    return '<p class="repos">Repos: ' + " · ".join(parts) + "</p>\n"


def related_links(pages: list[dict]) -> str:
    if not pages:
        return ""
    parts = [f'<a href="{esc(r["url"])}">{esc(r["name"])}</a>' for r in pages]
    return '<p class="related">Also: ' + " · ".join(parts) + "</p>\n"


def method_link(site: dict) -> str:
    url = (site.get("methodology_url") or "").strip()
    if not url:
        return ""
    return f'<p class="method"><a href="{esc(url)}">Methodology</a></p>\n'


# One short line per tile, taken from each site's description. At most
# SUMMARY_MAX_WORDS words. The full description stays inside the tile's "More".
SUMMARY_MAX_WORDS = 12
SITE_SUMMARIES = {
    "crimewatch": "Daily crime-news editions and official SAPS crime statistics for South Africa.",
    "policewatch": "South African Police Service oversight, stations, resources and performance.",
    "dircowatch": "South Africa's Department of International Relations and Cooperation (DIRCO) as an institution.",
    "lawwatch": "South African statutes and the state powers they grant.",
    "publicfunds": "Official open data on South African public money.",
    "mediawatch": "Media bias for or against named public actors in South African publications.",
    "politicianwatch": "Elected municipal councillors in Johannesburg and Cape Town, and metropolitan coalitions.",
    "tenderwatch": "Public tender awards from National Treasury eTenders and municipal registers.",
    "watch-directory": "A directory of the eight watch sites and their public repositories.",
}


def tile_summary(site: dict) -> str:
    summary = SITE_SUMMARIES.get(site["id"], "").strip()
    if not summary:
        raise ValueError(f"no tile summary for {site['id']}")
    if len(summary.split()) > SUMMARY_MAX_WORDS:
        raise ValueError(f"tile summary for {site['id']} is longer than {SUMMARY_MAX_WORDS} words")
    return summary


def render_picker(sites: list[dict]) -> str:
    """Topic picker built from radio buttons and CSS only (no JavaScript).

    Without CSS support for :has(), or with styles off, every card stays visible.
    """
    listed = {s["id"] for s in sites}
    offered = [
        (key, label)
        for key, label in TOPICS
        if any(key in SITE_TOPICS.get(i, ()) for i in listed)
    ]
    if not offered:
        return ""
    lines = [
        '<fieldset class="picker">',
        '<legend class="picker-label">What do you want to watch?</legend>',
        '<div class="topics">',
        '<input type="radio" name="topic" id="topic-all" checked>',
        '<label for="topic-all">All sites</label>',
    ]
    for key, label in offered:
        lines.append(f'<input type="radio" name="topic" id="topic-{key}">')
        lines.append(f'<label for="topic-{key}">{esc(label)}</label>')
    lines += ["</div>", "</fieldset>"]
    return "\n".join(lines) + "\n"


def render_index(sites: list[dict], intro: str) -> str:
    items = []
    for s in sites:
        method = method_link(s)
        topics = SITE_TOPICS.get(s["id"], ())
        li_attr = f' class="{" ".join("t-" + t for t in topics)}"' if topics else ""
        more = (
            f'    <p class="site-url">{esc(s["url"])}</p>\n'
            f'    <p>{esc(s["description"])}</p>\n'
            f'    {repo_links(s.get("repos") or [])}'
            + (f'    {related_links(s.get("related_pages") or [])}' if s.get("related_pages") else "")
            + (f"    {method}" if method else "")
        )
        items.append(
            f"  <li{li_attr}>\n"
            f'    <h2><a href="{esc(s["url"])}">{esc(s["name"])}</a></h2>\n'
            f'    <p class="tile-status"><span class="badge">{esc(s["status"])}</span></p>\n'
            f'    <p class="tile-summary">{esc(tile_summary(s))}</p>\n'
            '    <details class="more">\n'
            f'    <summary>More<span class="vh"> about {esc(s["name"])}</span></summary>\n'
            f"{more}"
            "    </details>\n"
            "  </li>"
        )
    picker = render_picker(sites)
    body = f"""<!-- generated by build.py from sites.json; do not edit the list by hand -->
<h1>GrokForum watch directory</h1>
<p class="lede">{esc(intro)}</p>
{picker}
<ul class="sites tiles">
{chr(10).join(items)}
</ul>
"""
    return page(
        "Watch directory",
        "/",
        "This is to keep an eye on things affecting all South Africans.",
        body,
        sites,
    )


def render_404(sites: list[dict]) -> str:
    body = """<h1>Page not found</h1>
<p>There is no page at this address.</p>
<ul>
<li><a href="/">Go to the home page</a></li>
</ul>
"""
    return page(
        "Page not found",
        "/404.html",
        "This address has no watch directory page.",
        body,
        sites,
    )


def render_privacy(sites: list[dict]) -> str:
    shared_html = SHARED_PRIVACY_PATH.read_text(encoding="utf-8")
    per_site_html = """<section id="about-this-site">
<h2>About this site</h2>

<h3>What this site is</h3>
<p>This is the directory of the Watch network. It lists each Watch site with a short description, its status and a link to its methodology. Each register is sourced, and drafts are labelled.</p>

<h3>Methodology links</h3>
<p>The directory does not have a methodology page of its own. Each site publishes its methodology: <a href="https://crimewatch.grokforum.site/method/">CrimeWatch SA</a>, <a href="https://policewatch.grokforum.site/method/">PoliceWatch SA</a>, <a href="https://dircowatch.grokforum.site/method/">DIRCO Watch SA</a>, <a href="https://lawwatch.grokforum.site/method/">LawWatch SA</a>, <a href="https://publicfunds.grokforum.site/method/">PublicFunds SA</a>, <a href="https://mediawatch.grokforum.site/method/">MediaWatch SA</a>, <a href="https://politicianwatch.grokforum.site/method/">PoliticianWatch SA</a>, and <a href="https://tenderwatch.grokforum.site/method/">TenderWatch SA</a>.</p>

<h3>Sources</h3>
<p>The directory describes the Watch sites and links to them. It does not publish records of its own.</p>

<h3>What this site publishes and holds</h3>
<p>A list of the Watch sites, with links to each site, its public repositories and its methodology page.</p>

<h3>Names and masking on this site</h3>
<p>The shared privacy rules above apply. The directory lists sites, not people.</p>

<h3>Scores, ratings and replies</h3>
<p>This site does not publish scores or ratings.</p>

<h3>Visitor counter on this site</h3>
<p>This site uses the GoatCounter visitor counter on every page. No view count is shown on the pages.</p>
<h4 id="visitor-counter">In plain words</h4>

<p>This site doesn't use cookies, but it uses GoatCounter to count visits. When you open a page, your browser loads a tiny image from GoatCounter, and GoatCounter counts that visit. To tell a new visit from a repeat visit, GoatCounter keeps your IP address and browser details in memory for up to 8 hours and links them to a random UUID. Your IP address and full browser details are not saved. What is kept are daily or hourly totals: which pages were visited, which sites visitors came from, and which browsers, systems, countries, languages and screen widths were used. These totals are stored separately, so they can't be joined to follow one person, unless individual pageview collection is switched on, which is off by default. The image used on this site doesn't record the site you came from or your screen size. GoatCounter says it shares no information with third parties, and its data is stored on servers in Finland and Germany.</p>

<p>Showing a page's view count on the page itself needs a setting in the GoatCounter account, which is off unless it is turned on.</p>

<h3>How long information stays</h3>
<p>Each build replaces the published pages. Earlier versions stay in the site's public repository history. E-mail sent to <a href="mailto:privacy@grokforum.site">privacy@grokforum.site</a> is kept in that mailbox while the request is handled.</p>

<h3>Corrections on this site</h3>
<p>To ask us to correct or remove an entry on the directory or on any Watch site, write to <a href="mailto:privacy@grokforum.site">privacy@grokforum.site</a>.</p>
</section>
"""
    body = f"""<h1>Privacy notice</h1>
{shared_html}
{per_site_html}"""
    return page(
        "Privacy notice",
        "/privacy/",
        "Privacy notice for the Watch directory.",
        body,
        sites,
    )


LICENCE_LINE = "Software: AGPL-3.0. Data and text: CC BY-SA 4.0."
SITEMAP_PAGES = (
    ("/", "2026-12-31"),
    ("/privacy/", "2026-12-31"),
)

# Verified dataset / manifest endpoints per site (no transient counts or dates).
SITE_DATASETS = {
    "watch-directory": {
        "manifest_url": "https://watch.grokforum.site/data/v1/geo/manifest.json",
        "geo_key_status": "anchor",
        "datasets": [
            {
                "id": "sa_geo_municipalities",
                "title": "South Africa Municipalities Reference Table (MDB 2021 slice)",
                "json_url": "https://watch.grokforum.site/data/v1/geo/sa_geo_municipalities.json",
                "csv_url": "https://watch.grokforum.site/data/v1/geo/sa_geo_municipalities.csv",
                "schema_url": "https://watch.grokforum.site/data/v1/geo/sa_geo_municipalities.schema.json",
                "datapackage_url": "https://watch.grokforum.site/data/v1/geo/datapackage.json",
            },
            {
                "id": "sa_geo_saps_crosswalk_schema",
                "title": "SAPS Police Station to MDB Municipality Crosswalk Schema",
                "json_url": None,
                "csv_url": None,
                "schema_url": "https://watch.grokforum.site/data/v1/geo/sa_geo_saps_crosswalk.schema.json",
                "datapackage_url": None,
            },
        ],
    },
    "crimewatch": {
        "manifest_url": "https://crimewatch.grokforum.site/manifest.json",
        "geo_key_status": "adopted",
        "datasets": [],
    },
    "policewatch": {
        "manifest_url": "https://policewatch.grokforum.site/manifest.json",
        "geo_key_status": "adopted",
        "datasets": [],
    },
    "lawwatch": {
        "manifest_url": "https://lawwatch.grokforum.site/manifest.json",
        "geo_key_status": "exempt_optional",
        "datasets": [],
    },
    "publicfunds": {
        "manifest_url": "https://publicfunds.grokforum.site/public-data/v1/manifest.json",
        "geo_key_status": "planned",
        "datasets": [
            {
                "id": "publicfunds_public_data_v1",
                "title": "PublicFunds SA Public Data Export (v1)",
                "json_url": "https://publicfunds.grokforum.site/public-data/v1/manifest.json",
                "csv_url": None,
                "schema_url": None,
                "datapackage_url": None,
            }
        ],
    },
    "mediawatch": {
        "manifest_url": "https://mediawatch.grokforum.site/manifest.json",
        "geo_key_status": "exempt_optional",
        "datasets": [
            {
                "id": "mediawatch_manifest_v1",
                "title": "MediaWatch SA Manifest (v1)",
                "json_url": "https://mediawatch.grokforum.site/manifest.json",
                "csv_url": None,
                "schema_url": None,
                "datapackage_url": None,
            }
        ],
    },
    "politicianwatch": {
        "manifest_url": "https://politicianwatch.grokforum.site/manifest.json",
        "geo_key_status": "adopted",
        "datasets": [],
    },
    "dircowatch": {
        "manifest_url": "https://dircowatch.grokforum.site/manifest.json",
        "geo_key_status": "exempt_optional",
        "datasets": [],
    },
    "tenderwatch": {
        "manifest_url": "https://tenderwatch.grokforum.site/manifest.json",
        "geo_key_status": "adopted",
        "datasets": [
            {
                "id": "tenderwatch_register_csv",
                "title": "TenderWatch SA Award Register (CSV)",
                "json_url": None,
                "csv_url": "https://tenderwatch.grokforum.site/register.csv",
                "schema_url": None,
                "datapackage_url": None,
            }
        ],
    },
}


def render_sitemap() -> str:
    entries = []
    for path, lastmod in SITEMAP_PAGES:
        entries.append(
            "  <url>\n"
            f"    <loc>{SITE}{path}</loc>\n"
            f"    <lastmod>{lastmod}</lastmod>\n"
            "  </url>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(entries)
        + "\n</urlset>\n"
    )


def render_llms(sites: list[dict], intro: str) -> str:
    lines = [
        "# GrokForum Watch Directory",
        "",
        f"> {intro}",
        "",
        "- Status: DRAFT (not indexed; robots.txt Disallow: /; meta robots noindex, nofollow)",
        f"- Licence: {LICENCE_LINE} Closed or proprietary use requires a written agreement (see COMMERCIAL.md). Official and third-party source material remains under its own terms.",
        "- Static HTML with no JavaScript. Drafts are labelled. Findings are subject to the source data (E&OE).",
        f"- Contact: {CONTACT_EMAIL}",
        "",
        "## Hub resources",
        "",
        f"- Directory home: {SITE}/",
        f"- Privacy notice: {SITE}/privacy/",
        f"- Sitemap: {SITE}/sitemap.xml",
        f"- Dataset catalogue: {SITE}/data/index.json",
        f"- Shared SA geography key manifest (v1): {SITE}/data/v1/geo/manifest.json",
        f"- Shared SA geography key municipalities (CSV): {SITE}/data/v1/geo/sa_geo_municipalities.csv",
        f"- Shared SA geography key municipalities (JSON): {SITE}/data/v1/geo/sa_geo_municipalities.json",
        "",
        "## Watch sites",
        "",
    ]
    for s in sites:
        if s["id"] == "watch-directory":
            continue
        method = (s.get("methodology_url") or "").strip()
        method_part = f" | Methodology: {method}" if method else ""
        lines.append(
            f"- {s['name']} ({s['status']}): {s['url']} — {s['description']}{method_part}"
        )
    lines.append("")
    return "\n".join(lines)


def render_catalogue(sites: list[dict]) -> dict:
    entries = []
    for s in sites:
        meta = SITE_DATASETS.get(s["id"], {"manifest_url": None, "geo_key_status": "planned", "datasets": []})
        method = (s.get("methodology_url") or "").strip() or None
        entries.append(
            {
                "site_id": s["id"],
                "name": s["name"],
                "url": s["url"],
                "status": s["status"],
                "indexable": False,
                "methodology_url": method,
                "manifest_url": meta["manifest_url"],
                "geo_key_status": meta["geo_key_status"],
                "licence_code": "AGPL-3.0",
                "licence_data": "CC BY-SA 4.0",
                "commercial_terms": "COMMERCIAL.md",
                "repos": s.get("repos") or [],
                "datasets": meta["datasets"],
            }
        )
    return {
        "schema": "watch.dataset-catalogue/v1",
        "schema_url": f"{SITE}/data/index.schema.json",
        "version": "1.0.0",
        "status": "DRAFT",
        "indexable": False,
        "licence_code": "AGPL-3.0",
        "licence_data": "CC BY-SA 4.0",
        "commercial_terms": "COMMERCIAL.md",
        "contact": CONTACT_EMAIL,
        "geo_key_anchor": {
            "manifest_url": f"{SITE}/data/v1/geo/manifest.json",
            "municipalities_json": f"{SITE}/data/v1/geo/sa_geo_municipalities.json",
            "municipalities_csv": f"{SITE}/data/v1/geo/sa_geo_municipalities.csv",
            "saps_crosswalk_schema": f"{SITE}/data/v1/geo/sa_geo_saps_crosswalk.schema.json",
        },
        "sites": entries,
    }


def render_catalogue_schema() -> dict:
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": f"{SITE}/data/index.schema.json",
        "title": "GrokForum Watch Dataset Catalogue (v1)",
        "type": "object",
        "additionalProperties": False,
        "required": [
            "schema",
            "schema_url",
            "version",
            "status",
            "indexable",
            "licence_code",
            "licence_data",
            "commercial_terms",
            "contact",
            "geo_key_anchor",
            "sites",
        ],
        "properties": {
            "schema": {"const": "watch.dataset-catalogue/v1"},
            "schema_url": {"type": "string", "format": "uri"},
            "version": {"type": "string"},
            "status": {"const": "DRAFT"},
            "indexable": {"type": "boolean"},
            "licence_code": {"const": "AGPL-3.0"},
            "licence_data": {"const": "CC BY-SA 4.0"},
            "commercial_terms": {"const": "COMMERCIAL.md"},
            "contact": {"const": CONTACT_EMAIL},
            "geo_key_anchor": {"type": "object"},
            "sites": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": [
                        "site_id",
                        "name",
                        "url",
                        "status",
                        "indexable",
                        "methodology_url",
                        "manifest_url",
                        "geo_key_status",
                        "licence_code",
                        "licence_data",
                        "commercial_terms",
                        "repos",
                        "datasets",
                    ],
                    "properties": {
                        "site_id": {"type": "string", "minLength": 1},
                        "name": {"type": "string", "minLength": 1},
                        "url": {"type": "string", "format": "uri"},
                        "status": {"type": "string", "minLength": 1},
                        "indexable": {"type": "boolean"},
                        "methodology_url": {"type": ["string", "null"], "format": "uri"},
                        "manifest_url": {"type": ["string", "null"], "format": "uri"},
                        "geo_key_status": {
                            "type": "string",
                            "enum": ["anchor", "adopted", "planned", "exempt_optional"],
                        },
                        "licence_code": {"const": "AGPL-3.0"},
                        "licence_data": {"const": "CC BY-SA 4.0"},
                        "commercial_terms": {"const": "COMMERCIAL.md"},
                        "repos": {"type": "array"},
                        "datasets": {"type": "array"},
                    },
                },
            },
        },
    }


def main() -> None:
    data = json.loads((ROOT / "sites.json").read_text(encoding="utf-8"))
    sites = data["sites"]
    intro = data["intro"]
    (ROOT / "index.html").write_text(render_index(sites, intro), encoding="utf-8")
    (ROOT / "404.html").write_text(render_404(sites), encoding="utf-8")
    privacy_dir = ROOT / "privacy"
    privacy_dir.mkdir(exist_ok=True)
    (privacy_dir / "index.html").write_text(render_privacy(sites), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(render_sitemap(), encoding="utf-8")
    (ROOT / "llms.txt").write_text(render_llms(sites, intro), encoding="utf-8")
    data_dir = ROOT / "data"
    data_dir.mkdir(exist_ok=True)
    (data_dir / "index.json").write_text(
        json.dumps(render_catalogue(sites), indent=2) + "\n", encoding="utf-8"
    )
    (data_dir / "index.schema.json").write_text(
        json.dumps(render_catalogue_schema(), indent=2) + "\n", encoding="utf-8"
    )
    print(f"wrote index.html, 404.html, privacy/index.html, sitemap.xml, llms.txt, and data/index.json ({len(sites)} sites)")


if __name__ == "__main__":
    main()
