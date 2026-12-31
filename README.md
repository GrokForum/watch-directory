# GrokForum watch directory

Public draft directory of GrokForum watch sites, published at
<https://watch.grokforum.site/>.

This is a static site: plain HTML and CSS, no JavaScript, no trackers.

## Adding or changing a watcher

The list is driven by a single data file, `sites.json`. The published page is
plain HTML, generated at build time, so the site has no JavaScript dependency.

1. Edit `sites.json`. Add or change one object in the `sites` array, with
   `id`, `name`, `url`, `path`, `description` (a short, stable, E&OE line saying what the site covers, with no dates, counts or snapshot; freshness is on the last-updated line on the site itself), `status`, and a
   `repos` array of public GitHub links (`name`, `url`, `kind`). Use `kind`
   `code`, `site`, or `new repo`. Never add a private repository.
   The landing intro is the `intro` field at the top of `sites.json`.
2. Run `python3 build.py` from this directory. That rewrites `index.html`
   (and `404.html`) from the data file.
3. Commit both `sites.json` and the generated HTML.

Do not edit the site list in `index.html` by hand. A generated comment at the
top of the main area marks that file as built from `sites.json`.

## Draft and indexing

Every page carries a DRAFT banner, in the same style as the other draft watch
sites, and a short E&OE notice with the role contact privacy@grokforum.site.
A `methodology_url` in `sites.json` is shown under "More" on that site's tile
and in the footer notice; add one only after a live page has been checked, and never invent a
path. PublicFunds and PoliticianWatch are a recorded exception: their
`/method/` pages were linked before those URLs were live, so merge or
publish only after https://publicfunds.grokforum.site/method/ and
https://politicianwatch.grokforum.site/method/ both return 200 with a
real method page live (see RFC-WD-001). Search indexing is off until the
owner clears it: `robots.txt` is `Disallow: /` and every page carries
`noindex, nofollow`. `sitemap.xml` is kept but no longer referenced from
`robots.txt`.

## Custom domain

The repository `CNAME` file is `watch.grokforum.site`. DNS for that name is
set separately and is not managed from this repo.

## Later: serving the projects from this host

This site is currently a directory of links. The planned end state is that
`watch.grokforum.site` serves the projects themselves, from fresh, clean
public repositories, once each project has passed its gate.

The reserved path for each project is the `path` field in `sites.json`, for
example `/crimewatch/`, `/policewatch/`, `/dircowatch/`, `/lawwatch/`, `/publicfunds/`, `/mediawatch/`, `/politicianwatch/`
and `/tenderwatch/`. The landing page stays at `/`. Those project folders
are not built yet. When a project is ready, point it at its reserved path
rather than only linking out to a separate host.


## Licence

Copyright (c) 2026 grokforum.site

This is a not-for-profit project.

- **Software** (source, scripts, templates, HTML/CSS/JS and other code) is licensed under the [GNU Affero General Public License v3.0](LICENSE) (AGPL-3.0). You may use, fork, modify and redistribute it, including commercially, on the AGPL-3.0 terms; if you run a modified version as a network service you must offer its source to the users of that service. Credit: grokforum.site (https://grokforum.site). Code paths are listed under “Code paths under AGPL-3.0” below.
- **Project editorial material** — only this project's editorial text, methodology, scores and commentary, and the arrangement and presentation of the site — is licensed under [CC BY-SA 4.0](LICENSE-DATA). Attribution: Credit: grokforum.site (https://grokforum.site). Adaptations must be shared under CC BY-SA 4.0 or a compatible licence. Paths are listed under “Scope by path” in `LICENSE-DATA`.
- Official and third-party source material remains under its own terms and is not relicensed by this repository. Official-source figures, including derived aggregates and extracts, stay under the source's terms. That includes, where present, government datasets and workbooks (including from SAPS, National Treasury and AGSA), Official Gazette instruments, Electoral Commission (IEC) data, eTenders / OCDS releases, municipal award registers, audit publications, news-outlet quotations and extracts, and public-domain basemaps such as Natural Earth.
- These are open licences: they allow use, forking and redistribution, including commercial use, on their terms. Anyone who wants closed or proprietary use outside the AGPL-3.0 and CC BY-SA terms can ask for a separate written licence. See [COMMERCIAL.md](COMMERCIAL.md). Contact: privacy@grokforum.site.
- **Earlier versions:** copies published before the change to these licences, under the PolyForm Noncommercial License 1.0.0 and CC BY-NC-SA 4.0, stay under the terms they were published under. The AGPL-3.0 and CC BY-SA 4.0 apply to material published from the change onward. This is not legal advice.

### Code paths under AGPL-3.0

These paths are software under the AGPL-3.0 (`LICENSE`), except for the official and third-party material named above:

- `build.py`
- `tests/`
- `assets/`
- `_config.yml`
- `robots.txt`
- the markup of the HTML pages, as software
