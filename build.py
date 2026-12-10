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
GC_PIXEL = (
    '<img src="https://grokforum.goatcounter.com/count?p=/watch/" alt="">'
)
GC_BADGE = (
    '<img class="gc-views" '
    'src="https://grokforum.goatcounter.com/counter//watch/.svg?no_branding=1" '
    'alt="Views for this page">'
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


def footer(sites: list[dict], *, counter: bool = False) -> str:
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
    counter_html = f"{GC_PIXEL}\n{GC_BADGE}\n" if counter else ""
    return (
        "<footer><p>GrokForum watch directory (draft) · "
        '<a href="/">Home</a> · '
        '<a href="/privacy/">Privacy</a> · '
        "Part of grokforum.site</p>"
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
    *,
    counter: bool = False,
) -> str:
    return (
        head(title, path, description)
        + f'<main id="main">\n{body}\n</main>\n'
        + footer(sites, counter=counter)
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
        counter=True,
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
    contact = f'<a href="mailto:{esc(CONTACT_EMAIL)}">{esc(CONTACT_EMAIL)}</a>'
    regulator = (
        f'<a href="{esc(INFO_REGULATOR_URL)}">Information Regulator '
        "(South Africa)</a>"
    )
    body = f"""<h1>Privacy</h1>
<p>This page says how the Watch directory treats visitors and how to contact us.</p>
<h2>Traffic counter</h2>
<p>A traffic counter is used on the home page only. The site uses GoatCounter's cookie-free, JavaScript-free image pixel, together with GoatCounter's official &quot;Views for this page&quot; badge.</p>
<p>The visible official &quot;Views for this page&quot; badge is fetched from GoatCounter on each home-page view.</p>
<p>There are no cookies on visitors. GoatCounter stores aggregates only: browser, operating system, country-level location, language, and path counts. IP addresses and User-Agent strings are not stored in GoatCounter's database. GoatCounter keeps an in-memory session hash for up to 8 hours. Individual pageviews stay off. Hosted data is in Finland and Germany; the operator is in Ireland. The public counter setting is used to display the badge.</p>
<p>No JavaScript is used on the site.</p>
<h2>Contact</h2>
<p>Contact {contact}.</p>
<p>You can also complain to the {regulator}.</p>
"""
    return page(
        "Privacy",
        "/privacy/",
        "How the Watch directory treats visitors, and how to contact us.",
        body,
        sites,
    )


def main() -> None:
    data = json.loads((ROOT / "sites.json").read_text(encoding="utf-8"))
    sites = data["sites"]
    intro = data["intro"]
    (ROOT / "index.html").write_text(render_index(sites, intro), encoding="utf-8")
    (ROOT / "404.html").write_text(render_404(sites), encoding="utf-8")
    privacy_dir = ROOT / "privacy"
    privacy_dir.mkdir(exist_ok=True)
    (privacy_dir / "index.html").write_text(render_privacy(sites), encoding="utf-8")
    print(f"wrote index.html, 404.html, and privacy/index.html ({len(sites)} sites)")


if __name__ == "__main__":
    main()
