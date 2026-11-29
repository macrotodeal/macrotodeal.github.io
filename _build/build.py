#!/usr/bin/env python3
"""Builds the Macro to Deal site pages from _build/content/videos.json into the repo root.
assets/ and downloads/ live at the repo root and are edited directly."""
import json, html, shutil, datetime
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT.parent
SITE = "Macro to Deal"
YOUTUBE = "https://www.youtube.com/@macrotodeal"
EMAIL = "macrotodeal@gmail.com"

REGIONS = {
    "global": "Global",
    "north-america": "North America",
    "latin-america": "Latin America",
    "europe": "Europe",
    "middle-east-africa": "Middle East & Africa",
    "asia": "Asia",
    "oceania": "Oceania",
}
TRACKS = {"macro": "Macro", "deals": "Deals"}
DEFAULT_CHAIN = ["Interest rates", "Cost of capital", "Valuations", "Deals"]

e = html.escape


def fmt_date(d):
    return datetime.date.fromisoformat(d).strftime("%-d %B %Y")


def load():
    vids = json.loads((ROOT / "content" / "videos.json").read_text())
    vids.sort(key=lambda v: v["date"], reverse=True)
    return vids


def page(title, body, depth=0, current=""):
    p = "../" * depth
    def nav(href, label, key):
        cur = ' aria-current="page"' if key == current else ""
        return f'<a href="{p}{href}"{cur}>{label}</a>'
    full_title = SITE if not title else f"{title} | {SITE}"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="Short explainers on global macro and private equity deals, from a practitioner. Free.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400;500;600;700;800&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{p}assets/style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="{p}index.html" aria-label="{SITE} home">
      <span class="brand-mark" aria-hidden="true"><i></i><i></i></span>
      <span>Macro to Deal</span>
    </a>
    <nav class="main-nav" aria-label="Main">
      {nav("macro.html", "Macro", "macro")}
      {nav("deals.html", "Deals", "deals")}
      {nav("regions.html", "Regions", "regions")}
      {nav("about.html", "About", "about")}
    </nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap footer-inner">
    <p>Personal views. Education only, not investment advice. Public sources only. <a href="{p}disclaimer.html">Full disclaimer</a></p>
    <p><a href="{YOUTUBE}">YouTube</a> <span aria-hidden="true">/</span> <a href="mailto:{EMAIL}">{EMAIL}</a> <span aria-hidden="true">/</span> © {datetime.date.today().year} Macro to Deal</p>
  </div>
</footer>
</body>
</html>
"""


def chain_html(chain, cls="chain"):
    items = "".join(f"<li>{e(s)}</li>" for s in chain)
    return f'<ol class="{cls}">{items}</ol>'


def tags(v, depth):
    p = "../" * depth
    out = [f'<a class="tag tag-{v["track"]}" href="{p}{v["track"]}.html">{TRACKS[v["track"]]}</a>']
    for r in v["regions"]:
        out.append(f'<a class="tag" href="{p}regions.html#{r}">{REGIONS[r]}</a>')
    return '<span class="tags">' + "".join(out) + "</span>"


def row(v, depth=0):
    p = "../" * depth
    when = ("Out " if v["status"] == "upcoming" else "") + fmt_date(v["date"])
    dur = f' <span class="dur">{e(v["duration"])}</span>' if v.get("duration") else ""
    return f"""<li class="row row-{v['track']}">
  <a class="row-title" href="{p}videos/{v['id']}.html">{e(v['title'])}</a>
  <p class="row-meta">{tags(v, depth)}<span class="date">{when}</span>{dur}</p>
</li>"""


def list_or_empty(vs, empty, depth=0):
    if not vs:
        return f'<p class="empty">{empty}</p>'
    return '<ul class="rows">' + "".join(row(v, depth) for v in vs) + "</ul>"


def build_home(vids):
    feat = vids[0] if vids else None
    if feat:
        label = "First video, out " + fmt_date(feat["date"]) if feat["status"] == "upcoming" else "Latest video, " + fmt_date(feat["date"])
        chain = feat.get("chain") or DEFAULT_CHAIN
        feature = f"""
<section class="feature wrap">
  <div class="feature-text">
    <p class="feature-label">{label}</p>
    <h2><a href="videos/{feat['id']}.html">{e(feat['title'])}</a></h2>
    <p class="lede">{e(feat['summary'])}</p>
    {tags(feat, 0)}
  </div>
  <figure class="feature-chain">
    <figcaption>How this one reaches the deal table</figcaption>
    {chain_html(chain)}
  </figure>
</section>"""
    else:
        feature = ""
    macro = [v for v in vids if v["track"] == "macro"][:5]
    deals = [v for v in vids if v["track"] == "deals"][:5]
    body = f"""
<section class="hero wrap">
  <h1>How the world's economy moves the deals.</h1>
  <p class="hero-sub">Short explainers on global macro and private equity. About five minutes each, made by someone who works on deals. Free, always.</p>
</section>
{feature}
<section class="tracks wrap">
  <div class="track track-macro">
    <h2><a href="macro.html">Macro</a></h2>
    <p class="track-desc">Rates, spreads, central banks and currencies, and why they matter.</p>
    {list_or_empty(macro, "Macro videos start on 10 December.")}
  </div>
  <div class="track track-deals">
    <h2><a href="deals.html">Deals</a></h2>
    <p class="track-desc">Private equity deals and ideas, with the industry and economy around them.</p>
    {list_or_empty(deals, "The first deals video is in the works.")}
  </div>
</section>
<section class="about-strip wrap">
  <p>Made by <a href="about.html">Jawahar Reddy</a>, a Chartered Accountant, CFA charterholder and private equity investor working on cross-border deals.</p>
</section>"""
    return page("", body)


def build_track(vids, key):
    vs = [v for v in vids if v["track"] == key]
    desc = {
        "macro": "Rates, spreads, central banks, currencies and growth: what's moving, and what it means for capital and deals.",
        "deals": "Private equity deals and ideas, explained with the industry and economy around them. Public deals only.",
    }[key]
    present = [r for r in REGIONS if any(r in v["regions"] for v in vs)]
    filters = ""
    if len(present) > 1:
        chips = "".join(f'<a href="regions.html#{r}">{REGIONS[r]}</a>' for r in present)
        filters = f'<nav class="filters" aria-label="Regions">{chips}</nav>'
    body = f"""
<section class="page-head wrap track-{key}">
  <h1>{TRACKS[key]}</h1>
  <p class="lede">{desc}</p>
  {filters}
</section>
<section class="wrap list-section">
  {list_or_empty(vs, "Nothing here yet. The first video lands on 10 December.")}
</section>"""
    return page(TRACKS[key], body, current=key)


def build_regions(vids):
    sections = []
    for r, name in REGIONS.items():
        vs = [v for v in vids if r in v["regions"]]
        if not vs:
            continue  # empty regions stay hidden
        sections.append(f'<section class="region wrap" id="{r}"><h2>{name}</h2>{list_or_empty(vs, "")}</section>')
    content = "".join(sections) or '<p class="wrap empty">Regions appear here as videos are published.</p>'
    body = f"""
<section class="page-head wrap">
  <h1>Regions</h1>
  <p class="lede">Every video, sorted by where in the world it happens. A region appears once it has its first video.</p>
</section>
{content}"""
    return page("Regions", body, current="regions")


def build_video(v):
    d = 1
    if v.get("youtube_id"):
        player = f'<div class="player"><iframe src="https://www.youtube-nocookie.com/embed/{e(v["youtube_id"])}" title="{e(v["title"])}" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture" allowfullscreen loading="lazy"></iframe></div>'
    else:
        player = f'<div class="player player-soon"><p>Out on {fmt_date(v["date"])}.<br><a href="{YOUTUBE}">Subscribe on YouTube</a> to catch it.</p></div>'
    points = ""
    if v.get("key_points"):
        points = "<h2>Key points</h2><ul class='points'>" + "".join(f"<li>{e(x)}</li>" for x in v["key_points"]) + "</ul>"
    pdf = ""
    if v.get("pdf"):
        pdf = f'<p class="download"><a class="button" href="../downloads/{e(v["pdf"])}" download>Download the one-page note (PDF)</a></p>'
    sources = ""
    if v.get("sources"):
        sources = "<h2>Sources</h2><ul class='sources'>" + "".join(f'<li><a href="{e(s["url"])}">{e(s["title"])}</a></li>' for s in v["sources"]) + "</ul>"
    chain = v.get("chain")
    chain_block = f'<figure class="feature-chain side"><figcaption>How this one reaches the deal table</figcaption>{chain_html(chain)}</figure>' if chain else ""
    body = f"""
<article class="video wrap">
  <header class="video-head">
    {tags(v, d)}
    <h1>{e(v['title'])}</h1>
    <p class="date">{("Out " if v["status"] == "upcoming" else "Published ") + fmt_date(v["date"])}{(" / " + e(v["duration"])) if v.get("duration") else ""}</p>
  </header>
  {player}
  <div class="video-body">
    <div class="notes">
      <p class="lede">{e(v['summary'])}</p>
      {points}
      {pdf}
      {sources}
    </div>
    {chain_block}
  </div>
</article>"""
    return page(v["title"], body, depth=d)


def build_about():
    body = """
<section class="about wrap">
  <div class="portrait" aria-hidden="true">JR</div>
  <div class="about-text">
    <h1>Jawahar Reddy</h1>
    <p class="lede">Chartered Accountant, CFA charterholder and CIMA. I work in private equity on cross-border deals across India, the Middle East, Europe and Asia, and I publish macroeconomic research on SSRN and ET Edge Insights.</p>
    <p>Macro to Deal is where I explain the economic forces that end up on a deal team's table: why a spread widens, why a central bank moves, and what that does to valuations and deals. Each video is short enough for a commute and built on public sources.</p>
    <p>It's free and will stay free. No courses, no paid groups, no stock tips.</p>
    <p>To get in touch, write to <a href="mailto:macrotodeal@gmail.com">macrotodeal@gmail.com</a>.</p>
  </div>
</section>"""
    return page("About", body, current="about")


def build_disclaimer():
    body = """
<section class="prose wrap">
  <h1>Disclaimer</h1>
  <p>Everything on Macro to Deal, including videos, notes and downloads, is personal opinion, made for education only. It isn't investment, legal or tax advice, and it isn't a recommendation to buy or sell any security.</p>
  <p>The content uses public sources only. It doesn't cover, and never draws on, any confidential, live or private transaction, or any information from the author's employer.</p>
  <p>Companies are mentioned only as examples of how markets and deals work. Figures are correct to the best of my knowledge on the date shown, and they go out of date. Check the original sources before relying on anything.</p>
  <p>Third-party documents are linked to their original publishers and remain their property.</p>
</section>"""
    return page("Disclaimer", body)


def main():
    vids = load()
    vdir = OUT / "videos"
    vdir.mkdir(exist_ok=True)
    for f in vdir.glob("*.html"):
        f.unlink()
    files = {
        "index.html": build_home(vids),
        "macro.html": build_track(vids, "macro"),
        "deals.html": build_track(vids, "deals"),
        "regions.html": build_regions(vids),
        "about.html": build_about(),
        "disclaimer.html": build_disclaimer(),
    }
    for v in vids:
        files[f"videos/{v['id']}.html"] = build_video(v)
    for name, content in files.items():
        (OUT / name).write_text(content)
    print(f"Built {len(files)} pages into {OUT}")


if __name__ == "__main__":
    main()
