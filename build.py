#!/usr/bin/env python3
"""Render plain HTML from sites.json. No JavaScript is used on the site.

Edit sites.json, run this script, then commit the generated pages.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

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


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def methodology_entries(sites: list[dict]) -> list[tuple[str, str]]:
    """Return (name, url) for sites that have a checked methodology page."""
    out: list[tuple[str, str]] = []
    for s in sites:
        url = (s.get("methodology_url") or "").strip()
        if url:
            out.append((s["name"], url))
    return out


def footer(sites: list[dict], path: str = "/") -> str:
    methods = methodology_entries(sites)
    method_html = ""
    if methods:
        links = " · ".join(
            f'<a href="{esc(url)}">{esc(name)}</a>' for name, url in methods
        )
        method_html = f' Published methodology: {links}.'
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
    return (
        "<footer><p>GrokForum watch directory (draft) · "
        '<a href="/">Home</a> · '
        '<a href="/privacy/">Privacy</a> · '
        "Part of grokforum.site</p>"
        "<p>Software: AGPL-3.0. Data and text: CC BY-SA 4.0.</p>"
        f"{notice}"
        f"{counter_html}</footer>"
    )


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
    return (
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


def render_index(sites: list[dict], intro: str) -> str:
    items = []
    for s in sites:
        method = method_link(s)
        items.append(
            "  <li>\n"
            f'    <h2><a href="{esc(s["url"])}">{esc(s["name"])}</a> '
            f'<span class="badge">{esc(s["status"])}</span></h2>\n'
            f'    <p class="site-url">{esc(s["url"])}</p>\n'
            f'    <p>{esc(s["description"])}</p>\n'
            f'    {repo_links(s.get("repos") or [])}'
            + (f'    {related_links(s.get("related_pages") or [])}' if s.get("related_pages") else "")
            + (f"    {method}" if method else "")
            + "  </li>"
        )
    body = f"""<!-- generated by build.py from sites.json; do not edit the list by hand -->
<h1>GrokForum watch directory</h1>
<p class="lede">{esc(intro)}</p>
<ul class="sites">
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
<p>The directory does not have a methodology page of its own. Each site publishes its methodology: <a href="https://crimewatch.grokforum.site/method/">CrimeWatch SA</a>, <a href="https://dircowatch.grokforum.site/method/">DIRCO Watch SA</a>, <a href="https://lawwatch.grokforum.site/method/">LawWatch SA</a>, <a href="https://publicfunds.grokforum.site/method/">PublicFunds SA</a>, <a href="https://mediawatch.grokforum.site/method/">MediaWatch SA</a>, <a href="https://politicianwatch.grokforum.site/method/">PoliticianWatch SA</a>, and <a href="https://tenderwatch.grokforum.site/method/">TenderWatch SA</a>.</p>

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
    ("/", "2026-12-28"),
    ("/privacy/", "2026-12-02"),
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
                "title": "MediaWatch SA Pilot Manifest (v1)",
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
