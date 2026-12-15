"""convert_replay.py -- turn a self-contained answer-replay page into a site page.

    python _build/convert_replay.py path/to/replay/index.html niagara-wineries
    python _build/build.py

The replay arrives as ONE finished HTML file (its styles, its embedded IBM Plex
fonts, its data and its script are all inside it). Only that file is read.
Nothing is fetched and no other file from the place it came from is copied.

Writes two sources, which build.py assembles with the shared header and footer:

    _src/partials/replay-<slug>-head.html   the replay's <style>, for the page <head>
    _src/pages/replays-<slug>.html          the replay's body, plus the pieces below

The page needs an entry in _build/pages.json (out: replays/<slug>/index.html,
head_partials: ["replay-<slug>-head.html"]).

What the converter changes, and why. Every change is an exact replacement that
must match the expected number of times, or the run stops: a replay whose
markup has moved is looked at by a person, not guessed at.

  1. Three page-wide style rules are fenced in, so they style the replay and not
     the site's header and footer: `*`, `body` and `main`.
  2. The replay's own <main> becomes <div class="rp-main">: build.py already
     wraps every page body in <main>.
  3. Four class names mean something else in assets/site.css (.cols, .stat,
     .bar, .kicker). The few properties site.css would leak in are reset.
  4. The link to the study is made site-relative.
  5. A caveat line with a link to /study/ is added under the stage. It shows
     while a click-through (by-AI) view is open; two statements in the replay's
     open and close functions switch it on and off. On the wide layout the page
     scrolls just far enough to show the line when a view opens, but never so
     far that the top of the view (and its Back button) goes under the site's
     header, which sticks to the top of the window.
  6. Two links are added under the replay (the study, /study/).

The wording of the added lines was given in the brief of 30 Nov 2026; do not
reword. The replay's own wording lives in the replay file, never here.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "_src"

CAVEAT = ('  <div class="rp-caveat" id="caveat" hidden>\n'
          '    <p>These counts come from one set of 16 questions asked November 13–15, 2026. They are early counts, '
          'without the accuracy check a paid study gets, and AI answers change.</p>\n'
          '    <p class="rp-caveat__cta">Run a winery? Your own study shows how often AI names yours, and which pages it read. '
          '<a href="/study/">Get your own study →</a></p>\n'
          '  </div>\n')

AFTER = ('<section class="rp-after" aria-label="Next steps">\n'
         '<a class="btn btn--secondary" href="{study}">Read the study →</a>\n'
         '<a class="btn btn--primary" href="/study/">Get your own study →</a>\n'
         '</section>\n')

# Added after the replay's own rules. The variables (--line, --ink-3, --sans) are the replay's.
SITE_CSS = """
  /* ---- added by _build/convert_replay.py: living inside the site ---- */
  #view .cols{display:block}
  #view .stat{background:none;border-radius:0}
  #view .bar{height:auto;border-radius:0;background:none}
  .rp-caveat{display:flex;flex-wrap:wrap;gap:8px 32px;align-items:baseline;justify-content:space-between;margin:14px 0 0;padding:12px 0 0;border-top:1px solid var(--line);font:400 14px/1.5 var(--sans);color:var(--ink-2);position:relative;z-index:4;background:#fff}
  .rp-caveat[hidden]{display:none}
  .rp-caveat p{margin:0;max-width:640px}
  .rp-caveat .rp-caveat__cta{font-weight:500;color:var(--ink)}
  .rp-caveat a{font-weight:600;white-space:nowrap}
  .rp-after{box-sizing:border-box;max-width:1328px;margin:0 auto;padding:0 24px 56px;display:flex;flex-wrap:wrap;gap:12px 16px}
  @media (max-width:700px){
    .rp-after{padding:0 18px 44px}
    .rp-after .btn{flex:1 1 100%;justify-content:center}
    body.detailing .site-header{position:static}
  }
"""


class Doc:
    def __init__(self, text: str) -> None:
        self.text = text

    def sub(self, old: str, new: str, count: int) -> None:
        found = self.text.count(old)
        if found != count:
            raise SystemExit(f"convert_replay: expected {count} of {old[:70]!r}, found {found}. "
                             "The replay's markup has changed; read _build/convert_replay.py before going on.")
        self.text = self.text.replace(old, new)


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__)
        return 2
    page, slug = Path(argv[1]), argv[2]
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise SystemExit("convert_replay: the slug is lower-case words joined by hyphens")
    html = page.read_text(encoding="utf-8")
    m_style = re.findall(r"<style>(.*?)</style>", html, re.S)
    m_body = re.findall(r"<body>\n?(.*?)</body>", html, re.S)
    if len(m_style) != 1 or len(m_body) != 1:
        raise SystemExit("convert_replay: expected one <style> and one <body> in the replay file")
    outside = sorted(set(re.findall(r"https?://(?!aivilabs\.io/)[^\s\"'<)]+", "\n".join(
        line for line in html.splitlines() if "base64," not in line))))
    if outside or re.search(r"<link\b|<script[^>]*\bsrc=|@import", html):
        raise SystemExit(f"convert_replay: the replay file must load nothing from outside; found {outside or 'a link/script/import'}")

    css = Doc(m_style[0])
    css.sub("*{box-sizing:border-box;min-width:0}", ":where(#view),:where(#view) *{box-sizing:border-box;min-width:0}", 1)
    css.sub("body{margin:0;background:var(--surface);color:var(--ink-2);font:16px/1.55 var(--sans);overflow-x:clip;"
            "-webkit-font-smoothing:antialiased}",
            "#view{background:var(--surface);color:var(--ink-2);font:16px/1.55 var(--sans);overflow-x:clip}", 1)
    css.sub("  main{max-width:1328px;margin:0 auto;padding:18px 24px 48px}",
            "  .rp-main{max-width:1328px;margin:0 auto;padding:18px 24px 48px}", 1)
    css.sub("    main{padding:20px 18px 40px}", "    .rp-main{padding:20px 18px 40px}", 1)
    css.sub("body.detailing main{padding-top:0}", "body.detailing .rp-main{padding-top:0}", 1)
    if re.search(r"(?<![\w.#-])main\s*[{,]", css.text):
        raise SystemExit("convert_replay: a `main` style rule is left over")
    head = "<style>" + css.text.rstrip() + "\n" + SITE_CSS + "</style>\n"

    study = f"/studies/{slug}/"
    body = Doc(m_body[0])
    body.sub("<main>", '<div class="rp-main">', 2)
    body.sub("</main>", "</div>", 2)
    body.sub(f"https://aivilabs.io{study}", study, 2)
    body.sub('  <section class="notes">', CAVEAT + '  <section class="notes">', 2)
    body.sub("dcv.hidden = false; back.hidden = false;", 'dcv.hidden = false; back.hidden = false; $("caveat").hidden = false; '
             'if (!TALL){ const bar = document.querySelector(".site-header"), '
             'over = $("caveat").getBoundingClientRect().bottom - window.innerHeight, '
             'spare = stage.getBoundingClientRect().top - (bar ? bar.getBoundingClientRect().bottom : 0); '
             'if (over > 0 && spare > 0) window.scrollBy({top: Math.min(over, spare), behavior: "smooth"}); }', 2)
    body.sub("dcv.hidden = true; back.hidden = true;", 'dcv.hidden = true; back.hidden = true; $("caveat").hidden = true;', 2)
    body.sub('<div id="view"></div>\n', '<div id="view"></div>\n' + AFTER.format(study=study), 1)

    (SRC / "partials" / f"replay-{slug}-head.html").write_text(head, encoding="utf-8", newline="\n")
    (SRC / "pages" / f"replays-{slug}.html").write_text(body.text, encoding="utf-8", newline="\n")
    print(f"wrote _src/partials/replay-{slug}-head.html ({len(head):,} chars)")
    print(f"wrote _src/pages/replays-{slug}.html ({len(body.text):,} chars)")
    print("now add or check the entry in _build/pages.json, then: python _build/build.py")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
