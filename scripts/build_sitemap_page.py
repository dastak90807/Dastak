#!/usr/bin/env python3
"""Build the visitor-facing HTML sitemap pages: /en/sitemap/ and /ur/sitemap/.

The lists are generated, never typed by hand:
  * page list and order  <- sitemap.xml
  * page titles          <- each page's own <title>
  * service categories   <- the Services hub page of each language (/en/services/, /ur/services/)
  * names of main pages  <- the shared footer files (assets/footer.html, assets/footer-ur.html)

Run after adding a page or guide, then commit the two generated files:
    python3 scripts/build_sitemap_page.py
The script is safe to run again (output is identical when nothing changed).
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.dastak90807.com"
MODIFIED = "2026-12-24"

TEXT = {
    "en": {
        "title": "Sitemap | Dastak 90807",
        "desc": "All pages of Dastak 90807 in one place: driving license, police, vehicle and civil document services, fee calculators, guides and policies for Punjab.",
        "h1": "Sitemap",
        "intro": "Find every page of this website in one place. Dastak 90807 is a Registered Citizen Facilitator (Code 90807) under the Maryam Ki Dastak program of the Government of Punjab. It is not a government department or an official portal.",
        "home": "Home",
        "main": "Main pages",
        "services": "Services",
        "calcs": "Fee calculators",
        "guides": "Guides and updates",
        "areas": "Areas we serve",
        "policies": "Policies",
    },
    "ur": {
        "title": "سائٹ میپ | دستک 90807",
        "desc": "دستک 90807 کے تمام صفحات ایک جگہ: ڈرائیونگ لائسنس، پولیس، گاڑی اور سول دستاویزات کی خدمات، فیس کیلکولیٹرز، گائیڈز اور پالیسیاں۔",
        "h1": "سائٹ میپ",
        "intro": "اس ویب سائٹ کے تمام صفحات ایک ہی جگہ دیکھیں۔ دستک 90807 ایک رجسٹرڈ سٹیزن فیسیلیٹیٹر (کوڈ 90807) ہے جو حکومتِ پنجاب کے مریم کی دستک پروگرام کے تحت کام کرتا ہے۔ یہ کوئی سرکاری محکمہ یا سرکاری پورٹل نہیں۔",
        "home": "ہوم",
        "main": "اہم صفحات",
        "services": "خدمات",
        "calcs": "فیس کیلکولیٹرز",
        "guides": "رہنمائی اور تازہ ترین معلومات",
        "areas": "ہمارے علاقے",
        "policies": "پالیسیاں",
    },
}

MAIN = ["services", "how-it-works", "document-checklist", "citizen-tools", "citizen-tools/driving-license-form-b", "citizen-tools/vehicle-registration-form-f", "downloads", "about", "reviews", "faqs", "contact"]
AREAS = ["gujar-khan", "rawalpindi"]
POLICIES = ["privacy", "terms", "disclaimer"]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def strip_tags(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def page_title(lang, url_path):
    """First part of the page's own <title> (before ' | ')."""
    rel = url_path.strip("/")
    f = ROOT / rel / "index.html"
    if not f.exists():
        f = ROOT / (rel + ".html")
    t = re.search(r"<title>(.*?)</title>", f.read_text(encoding="utf-8"), re.S).group(1)
    return html.unescape(t).split(" | ")[0].strip()


def footer_names(lang):
    """href -> link text taken from the shared footer file."""
    src = read("assets/footer.html" if lang == "en" else "assets/footer-ur.html")
    names = {}
    for href, text in re.findall(r'<a href="(/%s/[^"]*)">([^<]*)</a>' % lang, src):
        names.setdefault(href, html.unescape(text).strip())
    return names


def service_groups(lang):
    """[(category, [(href, name)])] in the order of the Services hub page."""
    src = read("%s/services/index.html" % lang)
    groups = []
    for chunk in src.split('<div class="sv-hdt">')[1:]:
        h2 = re.search(r"<h2>(.*?)</h2>", chunk, re.S)
        if not h2:
            continue
        body = chunk.split('<div class="sv-grid sv-list">', 1)
        if len(body) < 2:
            continue
        body = body[1].split("</section>", 1)[0]
        items, seen = [], set()
        for href, inner in re.findall(r'<a class="sv-card" href="(/%s/services/[^"]+)"[^>]*>(.*?)</a>' % lang, body, re.S):
            b = re.search(r"<b>(.*?)</b>", inner, re.S)
            if href in seen or not b:
                continue
            seen.add(href)
            items.append((href, strip_tags(b.group(1))))
        if items:
            groups.append((strip_tags(h2.group(1)), items))
    return groups


def ul(items):
    lis = "".join('<li><a href="%s">%s</a></li>' % (h, html.escape(n, quote=False)) for h, n in items)
    return '<ul class="sitemap-list">%s</ul>' % lis


def build(lang):
    t = TEXT[lang]
    locs = re.findall(r"<loc>%s(/%s/[^<]*)</loc>" % (re.escape(SITE), lang), read("sitemap.xml"))
    names = footer_names(lang)
    sections = []

    def name_for(slug):
        url = "/%s/%s/" % (lang, slug)
        return names[url] if url in names else page_title(lang, url)

    sections.append((t["main"], [("/%s/" % lang, t["home"])] + [("/%s/%s/" % (lang, s), name_for(s)) for s in MAIN]))

    covered = set()
    for cat, items in service_groups(lang):
        sections.append((t["services"] + ": " + cat, items))
        covered.update(h for h, _ in items)
    # service pages that exist in sitemap.xml but not on the hub (never lose a page)
    extra = [(u, page_title(lang, u)) for u in locs if u.startswith("/%s/services/" % lang) and u != "/%s/services/" % lang and u not in covered]
    if extra:
        sections.append((t["services"], extra))

    calcs = [("/%s/calculators/" % lang, name_for("calculators"))]
    calcs += [(u, page_title(lang, u)) for u in locs if "/calculators/tools/" in u]
    sections.append((t["calcs"], calcs))

    guides = [(u, page_title(lang, u)) for u in locs if u.startswith("/%s/guides/" % lang) and u != "/%s/guides/" % lang]
    sections.append((t["guides"], [("/%s/guides/" % lang, name_for("guides"))] + guides))

    sections.append((t["areas"], [("/%s/%s/" % (lang, s), name_for(s)) for s in AREAS]))
    sections.append((t["policies"], [("/%s/%s/" % (lang, s), name_for(s)) for s in POLICIES]))

    # every page listed in sitemap.xml (except this one) must appear on the page
    listed = {h for _, items in sections for h, _ in items}
    me = "/%s/sitemap/" % lang
    missing = [u for u in locs if u not in listed and u != me]
    if missing:
        sys.exit("Pages in sitemap.xml missing from the HTML sitemap (%s): %s" % (lang, missing))

    body = "".join('<h2>%s</h2>%s' % (html.escape(title, quote=False), ul(items)) for title, items in sections)
    main_class = " page-shell page-sitemap" + (" ur-hub" if lang == "ur" else "")
    main = ('<main id="main" class="%s"><section class="wrap"><header class="page-intro"><h1>%s</h1><p>%s</p></header>'
            '<nav class="page-panel reading-panel sitemap-panel" aria-label="%s">%s</nav></section></main>'
            % (main_class, t["h1"], t["intro"], t["h1"], body))

    # shell: the Privacy page of the same language (same header, footer, scripts, styles)
    shell = read("%s/privacy/index.html" % lang)
    old_title = re.search(r"<title>(.*?)</title>", shell, re.S).group(1)
    old_desc = re.search(r'<meta name="description" content="(.*?)">', shell).group(1)
    head, rest = shell.split("</head>", 1)
    head = head.replace(old_title, t["title"]).replace(old_desc, t["desc"])
    old_h1 = old_title.split(" | ")[0]
    head = head.replace(old_h1, t["h1"])
    head = head.replace("/%s/privacy/" % lang, "/%s/sitemap/" % lang).replace("/%s/privacy/" % ("ur" if lang == "en" else "en"), "/%s/sitemap/" % ("ur" if lang == "en" else "en"))
    head = re.sub(r'"dateModified": "[^"]*"', '"dateModified": "%sT00:00:00+05:00"' % MODIFIED, head)
    head = re.sub(r'(<link rel="stylesheet" href="[^"]*page-design\.css[^"]*">)', r'\1<link rel="stylesheet" href="/assets/sitemap-page.css?v=1">', head, count=1)
    assert "sitemap-page.css" in head and "privacy" not in head.replace("privacy-", ""), "head replacement failed"

    # body: swap <main>, and use the current shared footer (adds the Sitemap link) like every page gets at runtime
    rest = re.sub(r"<main\b.*?</main>", lambda m: main, rest, count=1, flags=re.S)
    footer_src = read("assets/footer.html" if lang == "en" else "assets/footer-ur.html")
    footer_el = re.search(r"<footer class=\"ft clean-footer\"[^>]*>.*?</footer>", footer_src, re.S).group(0)
    footer_el = re.sub(r"<link\b[^>]*>", "", footer_el)
    rest = re.sub(r"<footer class=\"ft clean-footer\"[^>]*>.*?</footer>", lambda m: footer_el, rest, count=1, flags=re.S)
    # noscript language-switch link in the shell points to the Privacy page; point it to this page's other language
    rest = re.sub(r'href="/(en|ur)/privacy/"( lang=)', r'href="/\1/sitemap/"\2', rest)
    out = head + "</head>" + rest
    # noscript nav lists /en/ links on both languages in the shell; keep as in the shell
    dest = ROOT / lang / "sitemap" / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(out, encoding="utf-8")
    count = sum(len(i) for _, i in sections)
    print("%s: %d links in %d sections -> %s" % (lang, count, len(sections), dest.relative_to(ROOT)))


if __name__ == "__main__":
    for l in ("en", "ur"):
        build(l)
