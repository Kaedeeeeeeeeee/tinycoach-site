#!/usr/bin/env python3
"""Builds the Tiny Coach pages. Standard library only: python3 tools/build.py

Copy lives in tools/copy_text.py, course names and lengths in tools/courses.json (exported from the
app's catalog). Every page, its FAQ and its structured data come from the same strings.
"""
import html
import json
from pathlib import Path

from copy_text import COPY

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://tinycoach.zhangshifeng.dev/"
UPDATED = "2026-12-29"
# Japanese-only pages under /ja/guide/, written by hand: path -> last change. "" is the index.
GUIDES = {"": "2026-12-29", "apple-watch-strength/": "2026-12-29"}
EMAIL = "f.shera.09@gmail.com"
LANGS = {"ja": ("ja", "日本語"), "en": ("en", "English"), "zh-hans": ("zh-Hans", "简体中文")}
STORE = {"ja": "jp/app", "en": "app", "zh-hans": "cn/app"}
BADGE = {"ja": ("ja-jp", 163), "en": ("en-us", 180), "zh-hans": ("zh-cn", 163)}
DATA = json.loads((ROOT / "tools/courses.json").read_text())
FEATURED = {
    "stretch": ["morning-full-body-wakeup", "desk-reset", "bedtime-mat-stretch"],
    "core": ["deep-core-activation", "plank-foundations", "anti-rotation-stability"],
    "strength": ["beginner-restart", "glute-activation", "shadow-boxing-cardio"],
}
MOTIONS = ["squat", "bird-dog", "glute-bridge"]
e = html.escape


def store_url(lang):
    return f"https://apps.apple.com/{STORE[lang]}/id6803132119?pt=128653551&ct=website&mt=8"


def json_ld(lang, c):
    app = {
        "@type": "MobileApplication",
        "@id": f"{SITE}{lang}/#app",
        "name": "Tiny Coach",
        "url": f"{SITE}{lang}/",
        "description": c["definition"],
        "applicationCategory": "HealthApplication",
        "operatingSystem": c["os"],
        "inLanguage": ["ja", "en", "zh-Hans"],
        "image": f"{SITE}assets/icon-512.png",
        "screenshot": [f"{SITE}assets/screens/{lang}-{s}.webp" for s in ("courses", "workout", "history")],
        "installUrl": store_url(lang),
        "featureList": c["features"],
        "isAccessibleForFree": True,
        "offers": [
            {"@type": "Offer", "name": name, "price": price, "priceCurrency": "JPY", "url": store_url(lang)}
            for name, price in c["offers"]
        ],
        "author": {"@type": "Person", "name": "Shifeng Zhang"},
    }
    faq = {
        "@type": "FAQPage",
        "@id": f"{SITE}{lang}/#faq",
        "inLanguage": LANGS[lang][0],
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in c["faq"]
        ],
    }
    return json.dumps({"@context": "https://schema.org", "@graph": [app, faq]}, ensure_ascii=False, indent=1).replace("</", "<\\/")


def head(lang, c, base):
    alternates = "\n".join(
        f'<link rel="alternate" hreflang="{code}" href="{SITE}{path}/">' for path, (code, _) in LANGS.items()
    )
    others = "\n".join(
        f'<meta property="og:locale:alternate" content="{COPY[p]["og_locale"]}">' for p in LANGS if p != lang
    )
    return f"""<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(c["title"])}</title>
<meta name="description" content="{e(c["description"])}">
<link rel="canonical" href="{SITE}{lang}/">
{alternates}
<link rel="alternate" hreflang="x-default" href="{SITE}ja/">
<meta name="apple-itunes-app" content="app-id=6803132119, affiliate-data=pt=128653551&amp;ct=website">
<meta name="theme-color" content="#040606">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Tiny Coach">
<meta property="og:title" content="{e(c["title"])}">
<meta property="og:description" content="{e(c["description"])}">
<meta property="og:url" content="{SITE}{lang}/">
<meta property="og:locale" content="{c["og_locale"]}">
{others}
<meta property="og:image" content="{SITE}assets/og-{lang}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(c["og_alt"])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="{base}assets/favicon.png">
<link rel="apple-touch-icon" href="{base}assets/apple-touch-icon.png">
<link rel="stylesheet" href="{base}assets/site.css">"""


def page(lang, base, is_root=False):
    c = COPY[lang]
    code = LANGS[lang][0]
    a = base + "assets/"
    badge_file, badge_width = BADGE[lang]
    badge = (
        f'<a class="store" href="{e(store_url(lang))}"><img src="{a}badges/{badge_file}.svg" '
        f'width="{badge_width}" height="60" alt="{e(c["badge_alt"])}"></a>'
    )
    # The root page shows the Japanese page itself; old ?lang= links still open their language.
    script = (
        '\n<script>(function(){var l=new URLSearchParams(location.search).get("lang"),p={en:"en/",zh:"zh-hans/"}[l];'
        "if(p)location.replace(p+location.hash)})()</script>"
        if is_root
        else ""
    )
    langs = "".join(
        f'<a href="{base}{p}/" lang="{lc}" hreflang="{lc}"' + (' aria-current="page"' if p == lang else "") + f">{n}</a>"
        for p, (lc, n) in LANGS.items()
    )
    motions = "\n".join(
        f"""<figure class="move">
<video autoplay muted loop playsinline preload="metadata" width="540" height="540" poster="{a}motion/{m}.webp" aria-hidden="true"><source src="{a}motion/{m}.mp4" type="video/mp4"></video>
<img src="{a}motion/{m}.webp" width="540" height="540" alt="{e(DATA["moves"][m][lang])}" loading="lazy">
<figcaption><b>{e(label)}</b> {e(DATA["moves"][m][lang])}</figcaption>
</figure>"""
        for m, label in zip(MOTIONS, c["positions"])
    )
    rows = "\n".join(
        f'<tr><th scope="row">{e(r[0])}</th><td>{e(r[1])}</td><td>{e(r[2])}</td></tr>' for r in c["compare"]
    )
    steps = "\n".join(
        f"""<li>
<div class="phone"><img src="{a}screens/{lang}-{shot}.webp" width="640" height="1391" alt="{e(alt)}" loading="lazy"></div>
<h3>{e(h)}</h3>
<p>{e(p)}</p>
</li>"""
        for shot, alt, h, p in c["steps"]
    )

    def length(course):
        return c["minutes"].format(course["minutes"])

    groups = ""
    for group, name in c["groups"].items():
        items = [x for x in DATA["courses"] if x["group"] == group]
        featured = [next(x for x in items if x["id"] == i) for i in FEATURED[group]]
        rest = [x for x in items if x not in featured]
        cards = "".join(
            f'<li><img src="{a}poses/{x["hero"]}.webp" width="360" height="360" alt="" loading="lazy">'
            f'<b>{e(x["title"][lang])}</b><span>{length(x)}{c["sep"]}{e(c["levels"][x["level"]])}</span>'
            + (f'<em>{e(c["free_tag"])}</em>' if x["id"] == "beginner-restart" else "")
            + "</li>"
            for x in featured
        )
        more = "".join(f'<li><span>{e(x["title"][lang])}</span><span>{length(x)}</span></li>' for x in rest)
        groups += f"""<div class="group">
<h3>{e(name)} <span>{e(c["count"].format(len(items)))}</span></h3>
<ul class="cards">{cards}</ul>
<details><summary>{e(c["more"].format(len(rest)))}</summary><ul class="more">{more}</ul></details>
</div>
"""
    plans = "".join(
        f'<li><span>{e(n)}</span><b>{e(p)}</b><small>{e(d)}</small></li>' for n, p, d in c["plans"]
    )
    faq = "\n".join(f"<div><dt>{e(q)}</dt><dd>{e(t)}</dd></div>" for q, t in c["faq"])
    others = "".join(
        f'<a href="{base}{p}/#support" lang="{LANGS[p][0]}" hreflang="{LANGS[p][0]}">{e(COPY[p]["support_link"])}</a>'
        for p in LANGS
        if p != lang
    )
    guide = guide_index = ""
    if lang == "ja":
        guide = f'\n<p class="sub"><a href="{base}ja/guide/apple-watch-strength/">Apple Watchで筋トレを記録する方法</a></p>'
        guide_index = f'\n<a href="{base}ja/guide/">ガイド</a>'
    text = f"""<!doctype html>
<html lang="{code}">
<head>
{head(lang, c, base)}
<script type="application/ld+json">
{json_ld(lang, c)}
</script>{script}
</head>
<body>
<header class="top wrap">
<a class="brand" href="{base}{lang}/"><img src="{a}icon-512.png" width="36" height="36" alt="">Tiny Coach</a>
<nav aria-label="{e(c["lang_label"])}">{langs}</nav>
</header>
<main>
<section class="hero">
<div class="wrap">
<div class="copy">
<h1>{c["h1"]}</h1>
<p class="lead">{e(c["definition"])}</p>
{badge}
<p class="note">{e(c["requirements"])}</p>
</div>
<div class="stage">
<svg viewBox="0 0 600 600" aria-hidden="true"><defs><linearGradient id="r" x1="0" x2="1"><stop stop-color="#d6ff7a"/><stop offset="1" stop-color="#8fd616"/></linearGradient></defs><path d="M470 455A230 230 0 1 0 300 530C520 530 700 490 1500 545" fill="none" stroke="url(#r)" stroke-width="20" stroke-linecap="round"/></svg>
<img class="coach" src="{a}coach-cheer.webp" width="513" height="651" alt="{e(c["coach_alt"])}" fetchpriority="high">
<div class="watch"><img src="{a}screens/{lang}-watch-home.webp" width="422" height="514" alt="{e(c["watch_alt"])}"></div>
</div>
</div>
</section>

<section class="moves wrap">
<h2>{c["moves_title"]}</h2>
<p class="sub">{e(c["moves_text"])}</p>
<div class="row">
{motions}
</div>
</section>

<section class="devices wrap" id="devices">
<div class="copy">
<h2>{c["devices_title"]}</h2>
<p class="sub">{e(c["devices_text"])}</p>{guide}
<div class="watch"><img src="{a}screens/{lang}-watch-next.webp" width="416" height="496" alt="{e(c["next_alt"])}" loading="lazy"></div>
</div>
<table>
<thead><tr><td></td><th scope="col">{e(c["compare_head"][0])}</th><th scope="col">{e(c["compare_head"][1])}</th></tr></thead>
<tbody>
{rows}
</tbody>
</table>
</section>

<div class="light">
<section class="wrap">
<h2>{c["steps_title"]}</h2>
<ol class="steps">
{steps}
</ol>
</section>

<section class="wrap" id="courses">
<h2>{c["courses_title"]}</h2>
<p class="sub">{e(c["courses_text"])}</p>
<div class="groups">
{groups}</div>
</section>
</div>

<section class="wall">
<div class="wrap">
<h2>{c["wall_title"]}</h2>
<p class="sub">{e(c["wall_text"])}</p>
</div>
<div class="strip" tabindex="0" role="region" aria-label="{e(c["wall_label"])}"><img src="{a}poses/all-68.webp" width="2720" height="640" alt="{e(c["wall_label"])}" loading="lazy"></div>
</section>

<div class="light">
<section class="wrap" id="price">
<h2>{c["price_title"]}</h2>
<p class="sub">{e(c["price_text"])}</p>
<div class="pricing">
<div class="free"><h3>{e(c["free_name"])}</h3><p class="big">{e(c["free_price"])}</p><p>{e(c["free_text"])}</p></div>
<div class="full"><h3>{e(c["full_name"])}</h3><p>{e(c["full_text"])}</p><ul>{plans}</ul></div>
</div>
<p class="note">{e(c["price_note"])}</p>
</section>

<section class="wrap" id="faq">
<h2>{e(c["faq_title"])}</h2>
<dl class="faq">
{faq}
</dl>
</section>

<section class="wrap" id="support">
<div class="support">
<div>
<h2>{e(c["support_title"])}</h2>
<p>{e(c["support_text"])}</p>
</div>
<div class="contact">
<a class="mail" href="mailto:{EMAIL}?subject=Tiny%20Coach">{EMAIL}</a>
<p class="other">{others}</p>
</div>
</div>
<p class="note">{e(c["safety"])}</p>
</section>
</div>

<section class="wrap">
<div class="mat">
<div>
<h2>{c["cta_title"]}</h2>
<p>{e(c["cta_text"])}</p>
{badge}
</div>
<img src="{a}coach-wave.webp" width="353" height="663" alt="" loading="lazy">
</div>
</section>
</main>
<footer class="wrap">
<span>© 2026 Shifeng Zhang</span>
<nav aria-label="{e(c["footer_label"])}">{guide_index}
<a href="{base}privacy/#{"zh" if lang == "zh-hans" else lang}">{e(c["privacy"])}</a>
<a href="#support">{e(c["support_title"])}</a>
<a href="https://www.instagram.com/tinycoach_app/">Instagram</a>
<a href="https://www.youtube.com/@tinycoach_app">YouTube</a>
</nav>
</footer>
</body>
</html>
"""
    return text


def main():
    assert len(DATA["courses"]) == 38
    for lang in LANGS:
        (ROOT / lang).mkdir(exist_ok=True)
        (ROOT / lang / "index.html").write_text(page(lang, "../"))
    (ROOT / "index.html").write_text(page("ja", "", is_root=True))

    links = "".join(
        f'<xhtml:link rel="alternate" hreflang="{code}" href="{SITE}{p}/"/>' for p, (code, _) in LANGS.items()
    ) + f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE}ja/"/>'
    urls = "".join(f"  <url><loc>{SITE}{p}/</loc><lastmod>{UPDATED}</lastmod>{links}</url>\n" for p in LANGS)
    urls += "".join(f"  <url><loc>{SITE}ja/guide/{p}</loc><lastmod>{d}</lastmod></url>\n" for p, d in GUIDES.items())
    urls += f"  <url><loc>{SITE}privacy/</loc><lastmod>2026-11-15</lastmod></url>\n"
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        f'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n{urls}</urlset>\n'
    )


if __name__ == "__main__":
    main()
