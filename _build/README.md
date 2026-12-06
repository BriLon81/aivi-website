# Building the site

The committed HTML is what GitHub Pages serves. It is generated, not hand-written:

```
_src/pages/*.html        page bodies (converted from the design mockups)
_src/partials/*.html     the shared header and footer
_build/pages.json        one entry per page: source, output path, URL, title, description
_build/build.py          assembles head + header + body + footer -> committed pages
_build/convert_mockup.py turns a design-tool mockup export into a _src/pages body
assets/site.css          the shared stylesheet (brand tokens + component classes)
assets/site.js           the /study/ request form and the home-page findings signup
assets/report.css        report.html's two panels
```

Underscore-prefixed folders are not published by GitHub Pages.

## Everyday change

1. Edit the body in `_src/pages/`, a partial, or `pages.json`.
2. `python _build/build.py` (or `--check` to see what is stale without writing).
3. Preview: `python -m http.server 8787` from the repo root, open http://127.0.0.1:8787/.
4. Commit the sources **and** the generated pages together.

## A new or revised mockup from the design tool

Wording lives in the mockup, never here. When a page's copy changes, the new
mockup export arrives (one file per page) and is converted:

```
python _build/convert_mockup.py path/to/handoff/pages/CokePepsi.<mockup-extension>
python _build/build.py
```

The converter strips the tool's wrapper, rewrites links to the live URLs and
replaces the repeated inline styles with classes from `assets/site.css`. Any
style it does not recognise is left inline and listed at the end of the run;
add it to `STYLES` in the converter (and a class to `site.css`) only when it
repeats. The mockup drop folder stays outside the repo.

The home-page and /study/ forms carry a few attributes the mockups do not have
(`id`, `name`, the hidden `website` honeypot, the consent line, the error slot).
The converter re-applies them to the home page (`MainV3`, see `HOME_FORM`); after
re-converting `BrandStudy`, re-apply them by hand; `assets/site.js`
documents what it expects.

## An answer replay (30 Nov 2026)

A replay arrives as one finished HTML file with its styles, fonts, data and
script inside it. It is converted, not hand-edited:

```
python _build/convert_replay.py path/to/replay/index.html niagara-wineries
python _build/build.py
```

The converter reads only that one file and writes
`_src/partials/replay-<slug>-head.html` (the replay's styles, placed in the
page `<head>` through `head_partials`) and `_src/pages/replays-<slug>.html`.
It fences the replay's page-wide styles so the shared header and footer look
as they do everywhere else, adds the caveat line under each click-through
view and the two links under the replay, and stops if the replay's markup is
not what it expects. `convert_replay.py` lists every change it makes. The
replay's IBM Plex fonts stay embedded in the page (SIL Open Font License).

Before converting, the replay file is checked on the measurement side: only
approved names, nothing that loads from another server. That check is not in
this repo, on purpose: this repo is public, and a list of names to keep out
would publish them.

## Pieces the build adds (12 Nov 2026)

These are not in the mockups; the build puts them in, so a re-converted page
keeps them. Their wording was given in the brief of 12 Nov 2026; do not reword.

- **Footer** (`_src/partials/footer.html`): the founders-and-contact line under
  the company line. `report.html` keeps the earlier footer
  (`_src/partials/footer-report.html`) through the `footer` key.
- **Findings signup** (`_src/partials/findings-signup.html`): the one copy of
  the "New findings by email" section, form and consent line. The build places
  it (see `findings_signup` below). One per page: `site.js` finds the form by
  `id`.
- **/study/ contact line**: one line under the Send request button, in
  `_src/pages/study.html`. After re-converting `BrandStudy`, re-apply it by
  hand along with the form attributes; the build fails (`require`) until it is
  back.
- **Links to the answer replay** (1 Dec 2026), in two page bodies. After
  re-converting either mockup, re-apply them by hand; the build fails
  (`require`) until they are back. Their wording was given in the brief of
  1 Dec 2026; do not reword.
  - `_src/pages/studies-niagara-wineries.html`: the "Watch the answers" card
    between the green box and "What we found". Its picture is
    `assets/img/replay-niagara-wineries.webp`, a still of the finished replay
    ("Wineries named", coloured by AI) cropped to the stage. Retake it if the
    replay's data changes.
  - `_src/pages/index.html`: "Watch the replay →" beside "Read the study →" in
    the wineries tile. A link cannot contain a link, so the tile is a box
    (`.tile-link` in `site.css`) whose "Read the study" link still covers all
    of it.
- **Organisation details** (`_src/partials/org-jsonld.html`): JSON-LD in the
  home page's `<head>`. Its logo is `/assets/favicon.svg` (`brand/` is not
  published).
- **sitemap.xml** is written by the build from `pages.json`. `robots.txt` is a
  plain committed file.

New `pages.json` keys:

| Key | What it does |
|---|---|
| `findings_signup` | `"home"`: moves the signup to directly after the study tiles grid (the build takes the mockup's copy out, and fails if that copy and the partial differ). `"before-cta"`: puts it above the closing call-to-action band. The page also needs `/assets/site.js` in `scripts`. |
| `head_partials` | Partials added to the page's `<head>`. A JSON-LD block that does not parse fails the build. |
| `footer` | A footer partial to use instead of `footer.html`. |
| `require` | Text the page body must contain, or the build fails. |
| `sitemap` | `false` keeps the page out of `sitemap.xml`. |
| `sitemap_extra` (top level) | Hand-written pages to list in `sitemap.xml` (the legal pages). |

## report.html

`report.html` is built like the others, but its `<script id="aivi-coverage">`
island is owned by `build_coverage.py` in aivi-delivery-state, which rewrites
the committed file in place. `build.py` therefore copies the island from the
existing committed `report.html` on every build rather than from `_src`. Its
form script, field names, endpoints and city picker are unchanged from the
July 2026 site.

## Typefaces

IBM Plex Sans, Serif and Mono are self-hosted: the woff2 files are in
`assets/fonts/` (from the official `@ibm/plex-*` npm packages, SIL Open Font
License 1.1, licence file alongside) and declared in `assets/fonts.css`, which
`site.css` imports and the three legal pages link directly. Only the weights
the site uses are shipped (Sans 400/500/600/700, Serif 500/600, Mono 400/500).
No page on aivilabs.io may load fonts from Google: that sends every visitor's
IP address to Google, and the privacy policy says it does not happen.

## Tracker guard

`build.py` (in both modes) ends by scanning every served `.html` and `.js`
file, i.e. everything outside the underscore/dot directories and the ignored
`r/` and `reports/` folders, and exits 1 if any contains one of these markers:

| Marker | What it is |
|---|---|
| `connect.facebook.net`, `facebook.com/tr`, `fbq(` | Meta Pixel |
| `googletagmanager.com`, `google-analytics.com`, `gtag(` | Google Tag Manager / Analytics / Ads |
| `doubleclick.net`, `googleadservices.com` | Google ad tracking |
| `analytics.tiktok.com` | TikTok Pixel |
| `snap.licdn.com`, `px.ads.linkedin.com` | LinkedIn Insight Tag |
| `static.hotjar.com`, `clarity.ms` | Hotjar / Microsoft Clarity session recording |
| `cloudflareinsights.com` | Cloudflare Web Analytics beacon |
| `plausible.io`, `cdn.segment.com`, `mixpanel`, `heapanalytics` | other analytics |
| `fonts.googleapis.com`, `fonts.gstatic.com` | Google Fonts (every served page except `report-template.html`) |

It prints the file and the matched marker. Why: a tracking pixel on the site
is a legal risk, and the privacy policy promises there are none. If the guard
fires, remove the snippet; do not add an exemption. `report-template.html` is
exempt from the fonts check only because it is served from get.aivilabs.io and
reports.aivilabs.io, still uses Google Fonts, and the policy says so.

The guard only sees the repo. Cloudflare can inject scripts on the domains it
serves (Web Analytics beacon, Email Address Obfuscation, Rocket Loader); check
the live pages in a browser with network capture after a deploy.

## Redirects

GitHub Pages cannot redirect server-side. `methodology.html` is a small page
with `<meta http-equiv="refresh">`, a canonical link to the new URL and a plain
link. Keep it. `about.html` was removed on 12 Nov 2026: it sat beside the
`about/` folder, so automated readers asking for /about got the "has moved"
notice instead of the About page. Never add a top-level .html file with the
same name as a page folder.
## Never

- Delete `CNAME`, or the `r/` and `reports/` lines in `.gitignore`.
- Edit `report-template.html` or anything the report generators read.
- Change a word on `privacy/`, `terms/` or `refund/` (Dodo is Merchant of Record).
  They were re-skinned on 2026-10-27 by swapping only their colour and font
  variables.
- Commit a token, place_id or anything from `r/` or `reports/`.

## Home v3, one band per study (6 Dec 2026)

The home page now comes from the `MainV3` artboard (MainV2 is retired). The
three lead studies each get a full-width band in the study's own colour, and
every chart colours an AI the same way the answer replays do (ChatGPT
#0A9FB5, Claude #C98500, Gemini #6A4CE2, Perplexity #D6336C, Google's AI
answer #0B1220). A picture uploaded to the canvas is mapped to its file in
`assets/img/` through `IMAGES` in the converter; an unlisted upload stops the
conversion.
