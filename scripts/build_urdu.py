#!/usr/bin/env python3
"""Build the Urdu (/ur/) pages of www.dastak90807.com.

Run from the repository root:   python3 scripts/build_urdu.py
It writes ur/**/index.html. Edit the page content below, then run it again.

Rules followed on every page:
- Fees come only from the official Dastak training manual (V-5, 26 June 2025) or the
  official Dastak portal/app, as confirmed by the facilitator. The PSID shows the final amount.
- Independent-facilitator disclaimer (Code 90807), no government emblems. The helpline 1202 stays,
  labelled as the official Dastak helpline for verifying the facilitator, never as our own number.
- Canonical, hreflang (en/ur/x-default), Open Graph, JSON-LD (WebPage, BreadcrumbList,
  Service or Article, FAQPage) with inLanguage "ur".
"""
import html
import json
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sync_schema import apply as sync_schema  # noqa: E402
from form_b_link import strip as form_b_strip  # noqa: E402
from form_f_link import pair as form_f_pair  # noqa: E402

SITE = "https://www.dastak90807.com"
UPDATED = "2026-11-25"


def _iso(d):
    """Schema.org dates carry a time zone (Pakistan, +05:00) so Google does not flag them."""
    return d + "T00:00:00+05:00" if len(d) == 10 else d

UPDATED_UR = "25 نومبر 2026"

_UR_MONTHS = ["جنوری", "فروری", "مارچ", "اپریل", "مئی", "جون", "جولائی", "اگست", "ستمبر", "اکتوبر", "نومبر", "دسمبر"]


def ur_date(iso):
    """'2026-12-17' -> '17 دسمبر 2026' (the form used in the 'last updated' line)."""
    y, m, d = iso.split("-")
    return f"{int(d)} {_UR_MONTHS[int(m) - 1]} {y}"


# One place for page dates that differ from the defaults in the page definitions below.
# scripts/ur_dates.json maps page path -> last-updated date (YYYY-MM-DD). When you change
# a page's Urdu, change its date here; the 'last updated' line and dateModified follow.
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ur_dates.json"), encoding="utf-8") as _f:
    UR_DATES = {k: v for k, v in json.load(_f).items() if not k.startswith("_")}
WA = "https://wa.me/923455583530"
PHONE = '<span class="ltr">+92-345-5583530</span>'
CODE = '<span class="ltr">90807</span>'
APP_ANDROID = "https://play.google.com/store/apps/details?id=pk.pitb.gov.dastakHomeDelivery"
APP_IOS = "https://apps.apple.com/us/app/dastak-doorstep-services/id6479348922"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CLARITY_SNIPPET = '<!-- Clarity tracking code for https://dastak90807.com/ -->\n<script>\n    (function(c,l,a,r,i,t,y){\n        c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};\n        t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i+"?ref=bwt";\n        y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);\n    })(window, document, "clarity", "script", "zk4xin7ucw");\n</script>\n'

SAME_AS = ["https://www.facebook.com/dastak90807", "https://www.instagram.com/dastak90807",
           "https://www.tiktok.com/@dastak90807", "https://x.com/dastak90807",
           "https://www.linkedin.com/in/dastak90807", "https://www.youtube.com/@Dastak90807",
           "https://www.snapchat.com/@dastak90807", "https://www.pinterest.com/dastak90807/",
           "https://share.google/nmpsQYND7NTAnZzqI",
           "https://whatsapp.com/channel/0029VbEdgGRAu3aLblsW5g0Y"]

DISCLAIMER = ("دستک آن لائن ڈاکومنٹ فیسیلیٹیشن محمد عثمان چلاتے ہیں، جو حکومتِ پنجاب کے مریم کی دستک پروگرام کے تحت "
              f"رجسٹرڈ فیسیلیٹیٹر ہیں (فیسیلیٹیٹر کوڈ {CODE})۔ یہ ویب سائٹ ایک آزاد فیسیلیٹیشن سروس ہے، کوئی سرکاری ویب سائٹ یا محکمہ نہیں۔ "
              "فیس سرکاری سسٹم خود بناتا ہے اور حتمی رقم آپ کے PSID پر لکھی ہوتی ہے۔ تفصیلات ہمیشہ سرکاری دستک پورٹل یا ایپ سے تصدیق کریں۔")

FEE_SOURCE = ("فیس کی معلومات کا ذریعہ: سرکاری دستک تربیتی مینول (ورژن 5، اپ ڈیٹ 26 جون 2025) اور سرکاری دستک پورٹل۔ "
              "سرکاری فیس کبھی بھی بدل سکتی ہے، اس لیے ادائیگی سے پہلے PSID پر لکھی رقم ضرور دیکھیں۔")

PAYMENT = ("فیس سرکاری سسٹم خود بناتا ہے۔ دستک ایپ میں ادائیگی کے طریقے: PSID (کسی بھی بینکنگ ایپ یا موبائل والٹ سے)، "
           "IBFT، جاز کیش اور ایزی پیسہ۔ ہر سروس میں طریقے مختلف ہو سکتے ہیں۔")

VERIFY = (f"میرا فیسیلیٹیٹر کوڈ {CODE} سرکاری <a href=\"https://dastak.punjab.gov.pk\" rel=\"noopener\">دستک پورٹل</a> یا سرکاری دستک ایپ میں چیک کریں، "
          "یا سرکاری دستک ہیلپ لائن <a href=\"tel:1202\" class=\"ltr\">1202</a> پر کال کر کے تصدیق کریں۔ "
          "نوٹ: 1202 حکومتِ پنجاب کے دستک پروگرام کی سرکاری ہیلپ لائن ہے، یہ ہمارا نمبر نہیں۔ ہم سے رابطے کے لیے صرف " + PHONE + " استعمال کریں۔")

AREAS = "گوجرخان، راولپنڈی، کلر سیداں، کہوٹہ، مندرہ، بیول، جبار، دولتالہ، جاتلی، سکھو اور قاضیاں"


def wa_link(service):
    from urllib.parse import quote
    return WA + "?text=" + quote(f"السلام علیکم۔ مجھے اس سروس میں مدد چاہیے: {service}")


def strip_tags(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


def esc(s):
    return html.escape(s, quote=True)


# ---------------------------------------------------------------- shared blocks
BOOK_STEPS_SERVICES = {"ڈرائیونگ لائسنس کی تجدید"}
BOOK_CSS = '<link rel="stylesheet" href="/assets/book-steps.css?v=3">\n'
BOOK_FIG = ('<figure class="book-steps"><picture><source media="(max-width:640px)" srcset="/assets/how-to-book-doorstep-delivery-punjab-dastak-90807-640w.webp?v=2">'
            '<img src="/assets/how-to-book-doorstep-delivery-punjab-dastak-90807.webp?v=2" width="1200" height="670" loading="lazy" decoding="async" '
            'alt="دستک سروس 3 مراحل میں بک کریں: Doorstep Delivery منتخب کریں، Self یا On Behalf چنیں، Facilitator Code 90807 لکھیں"></picture></figure>')


def booking_block(service, answer=None):
    if service in BOOK_STEPS_SERVICES:
        return booking_block_steps(service, answer)
    _ans = f'<p class="answer">{answer}</p>' if answer else ""
    return f'''<div class="card book" id="book"><h2>{esc(service)} کی بکنگ کیسے کریں؟</h2>{_ans}<ol>
<li>سرکاری دستک سٹیزن ایپ کھولیں اور <b>Doorstep Delivery</b> منتخب کریں۔</li>
<li><b>Self</b> یا <b>On Behalf</b> منتخب کریں اور Facilitator Code کے خانے میں <b>{CODE}</b> لکھیں۔</li>
<li>یا براہِ راست واٹس ایپ یا کال کریں: {PHONE}</li></ol>
<p class="sd-tip"><b>اہم:</b> ہمارے فیسیلیٹیٹر کوڈ کے ساتھ بکنگ کے لیے <b>Doorstep Delivery</b> ہی منتخب کریں۔ Self Service میں فیسیلیٹیٹر کوڈ کا خانہ نہیں ہوتا۔</p>
<div class="row"><a class="btn y" data-ga-event="service_whatsapp_click" href="{wa_link(service)}">اس سروس کے بارے میں واٹس ایپ کریں</a><a class="btn g" data-ga-event="service_call_click" href="tel:+923455583530">کال کریں {PHONE}</a><a class="btn o" href="{APP_ANDROID}" rel="noopener">دستک ایپ (گوگل پلے)</a><a class="btn o" href="{APP_IOS}" rel="noopener">دستک ایپ (ایپ اسٹور)</a></div>
<p class="note">{PAYMENT}</p><p class="note ur-verify" id="verify"><b>فیسیلیٹیٹر کی تصدیق:</b> {VERIFY}</p></div>'''


def booking_block_steps(service, answer):
    _ans = f'<p class="answer">{answer}</p>' if answer else ""
    return f'''<div class="card book" id="book"><h2>{esc(service)} کی بکنگ کیسے کریں؟</h2>{_ans}{BOOK_FIG}<ol>
<li>سرکاری دستک سٹیزن ایپ کھولیں اور اوپر تصویر کے 3 مراحل پر عمل کریں۔</li>
<li>یا مجھے واٹس ایپ پر میسج کریں۔</li>
<li>یا کال کریں: {PHONE}</li></ol>
<div class="row"><a class="btn y" data-ga-event="service_whatsapp_click" href="{wa_link(service)}">اس سروس کے بارے میں واٹس ایپ کریں</a><a class="btn g" data-ga-event="service_call_click" href="tel:+923455583530">کال کریں {PHONE}</a><a class="btn o" href="{APP_ANDROID}" rel="noopener">دستک ایپ (گوگل پلے)</a><a class="btn o" href="{APP_IOS}" rel="noopener">دستک ایپ (ایپ اسٹور)</a></div>
<p class="note ur-verify" id="verify"><b>فیسیلیٹیٹر کی تصدیق:</b> {VERIFY}</p></div>'''


def fee_table(rows):
    body = "".join(f"<tr><th scope=\"row\">{k}</th><td>{v}</td></tr>" for k, v in rows)
    return f'<table class="ur-fee"><caption class="sr-only">فیس اور وقت</caption><tbody>{body}</tbody></table>'


def faq_html(faqs):
    return "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in faqs)


def home_faq(faqs):
    items = "".join(f'<details data-ga-event="home_faq_expand" data-faq-title="{html.escape(q)}"><summary>{q}</summary><p>{a}</p></details>' for q, a in faqs)
    return ('<section class="wrap home-faqs" id="faqs" aria-labelledby="home-faq-title"><h2 id="home-faq-title">پنجاب کی سرکاری خدمات سے متعلق آپ کے سوالات</h2>'
            f'<div class="faq-list">{items}</div><p><a class="btn o" href="/ur/faqs/">تمام سوالات دیکھیں ←</a></p></section>')


def cards(items):
    return '<ul class="ur-cards">' + "".join(
        f'<li><a href="{href}">{title}</a><p>{desc}</p></li>' for href, title, desc in items) + "</ul>"


# ---------------------------------------------------------------- page shell
FOOTER = open(os.path.join(ROOT, "assets", "footer-ur.html"), encoding="utf-8").read().strip()


def local_business(org):
    """Full LocalBusiness node for the Urdu home and contact pages.
    Single source: the #org node in en/index.html (address, geo, hours, map),
    with the Urdu description, names and contact point kept."""
    import re as _re
    html = open(os.path.join(ROOT, "en", "index.html"), encoding="utf-8").read()
    raw = _re.search(r'<script type="application/ld\+json">(.*?)</script>', html, _re.S).group(1)
    base = next(n for n in json.loads(raw)["@graph"] if str(n.get("@id", "")).endswith("/#org"))
    node = json.loads(json.dumps(base))
    for k in ("description", "alternateName", "url", "contactPoint"):
        node[k] = org[k]
    node.pop("hasOfferCatalog", None)
    node["founder"] = {"@id": SITE + "/#person"}
    return node


def en_node(rel, typ):
    """Copy of a JSON-LD node from an English page (single source for Urdu parity)."""
    import re as _re
    html = open(os.path.join(ROOT, *rel.split("/")), encoding="utf-8").read()
    for raw in _re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, _re.S):
        for n in json.loads(raw).get("@graph", []):
            if n.get("@type") == typ:
                return json.loads(json.dumps(n))
    raise KeyError(rel + " " + typ)


def page(p):
    path = p["path"]                       # e.g. /services/token-tax/
    ur_url = SITE + "/ur" + path
    en_url = SITE + "/en" + path
    title, desc = p["title"], p["desc"]
    og_img = SITE + p.get("og", "/assets/og/default.jpg")
    og_alt = p.get("og_alt", f"{strip_tags(p['h1'])}، دستک آن لائن ڈاکومنٹ فیسیلیٹیشن (رجسٹرڈ فیسیلیٹیٹر کوڈ 90807)، گوجرخان، راولپنڈی، پنجاب")
    crumbs = [("ہوم", "/ur/")] + p.get("crumbs", [])
    graph = [
        {"@type": "Organization", "@id": SITE + "/#org", "name": "Dastak Online Document Facilitation",
         "alternateName": ["Dastak 90807", "دستک آن لائن ڈاکومنٹ فیسیلیٹیشن"], "url": SITE + "/",
         "logo": SITE + "/assets/dastak-90807-transparent.png",
         "description": "مریم کی دستک کے رجسٹرڈ فیسیلیٹیٹر (کوڈ 90807) کی آزاد ڈاکومنٹ فیسیلیٹیشن سروس، گوجرخان، راولپنڈی اور پنجاب۔",
         "contactPoint": {"@type": "ContactPoint", "telephone": "+92-345-5583530", "contactType": "customer support",
                          "areaServed": "PK", "availableLanguage": ["Urdu", "English", "Punjabi"]},
         "areaServed": [{"@type": "AdministrativeArea", "name": n} for n in ("Gujar Khan", "Rawalpindi", "Punjab")],
         "sameAs": SAME_AS},
        {"@type": "WebPage", "@id": ur_url + "#webpage", "url": ur_url, "name": title, "description": desc,
         "inLanguage": "ur", "isPartOf": {"@id": SITE + "/#website"}, "dateModified": _iso(p.get("date", UPDATED))},
    ]
    if len(crumbs) >= 2:  # Google needs two or more items for a breadcrumb trail
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(crumbs)]})
    if path in ("/", "/contact/"):
        graph[0] = local_business(graph[0])
    if path == "/":
        person = en_node("en/index.html", "Person")
        person["alternateName"] = "محمد عثمان"
        graph.insert(1, person)
        graph.insert(2, en_node("en/index.html", "WebSite"))
    if path == "/about/":
        person = en_node("en/about/index.html", "Person")
        person["alternateName"] = "محمد عثمان"
        person["url"] = ur_url
        person["description"] = "مریم کی دستک کے رجسٹرڈ فیسیلیٹیٹر (کوڈ 90807)، گوجرخان میں مقیم، پورے پنجاب میں آن لائن ڈرائیونگ لائسنس، پولیس اور گاڑی کی منتقلی میں، اور گوجرخان و قریبی علاقوں میں ڈومیسائل، گاڑی کی رجسٹریشن اور سول سرٹیفیکیٹس میں شہریوں کی مدد کرتے ہیں۔"
        graph.insert(1, person)
    if path == "/contact/":
        graph.insert(1, {"@type": "ContactPage", "@id": ur_url + "#page", "name": "محمد عثمان، رجسٹرڈ فیسیلیٹیٹر 90807 سے رابطہ کریں",
                         "url": ur_url, "inLanguage": "ur", "about": {"@id": SITE + "/#org"}})
    if p.get("kind") == "service":
        graph.append({"@type": "Service", "@id": ur_url + "#service", "name": strip_tags(p["h1"]),
                      "serviceType": "Document facilitation", "description": desc, "inLanguage": "ur",
                      "provider": {"@id": SITE + "/#org"}, "url": ur_url,
                      "areaServed": [{"@type": "AdministrativeArea", "name": n} for n in p.get("areas", ("Gujar Khan", "Rawalpindi", "Punjab"))]})
    if p.get("kind") == "guide":
        graph.append({"@type": "Article", "@id": ur_url + "#article", "headline": strip_tags(p["h1"]),
                      "description": desc, "inLanguage": "ur", "dateModified": _iso(p.get("date", UPDATED)), "datePublished": _iso(p.get("published", p.get("date", UPDATED))),
                      "author": {"@type": "Person", "@id": SITE + "/#person", "name": "Muhammad Usman",
                                 "alternateName": "محمد عثمان", "jobTitle": "Registered Dastak Facilitator (Code 90807)"},
                      "publisher": {"@id": SITE + "/#org"}, "image": og_img, "mainEntityOfPage": ur_url})
    if p.get("faqs"):
        graph.append({"@type": "FAQPage", "inLanguage": "ur", "mainEntity": [
            {"@type": "Question", "name": strip_tags(q), "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}}
            for q, a in p["faqs"]]})
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")

    crumb_html = " › ".join(f'<a href="{u}">{n}</a>' for n, u in crumbs[:-1]) + (" › " if len(crumbs) > 1 else "") + crumbs[-1][0]
    faq_h2 = p.get("faq_h2", "عام سوالات")
    faq_block = (f'<section class="service-module questions-module"{' id="faqs"' if "<!--GFAQ-->" in p["body"] else ""}><h2>{faq_h2}</h2>{p.get("faq_intro", "")}{faq_html(p["faqs"])}</section>'
                 if p.get("faqs") else "")
    if "<!--GFAQ-->" in p["body"]:  # guides: FAQ sits before related/sources, and the TOC links to it
        p = dict(p, body=p["body"].replace("<!--GFAQ-TOC-->", f'<li><a href="#faqs">{faq_h2}</a></li>' if p.get("faqs") else "").replace("<!--GFAQ-->", faq_block))
        faq_block = ""
    main_class = p.get("main_class", "service-detail")
    en_note = f'<p class="ur-en-link">یہ صفحہ انگریزی میں پڑھیں: <a href="/en{path}" hreflang="en">انگریزی ورژن ←</a></p>'

    return f'''<!doctype html><html lang="ur" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{ur_url}"><link rel="alternate" hreflang="ur" href="{ur_url}"><link rel="alternate" hreflang="en" href="{en_url}"><link rel="alternate" hreflang="x-default" href="{en_url}"><meta name="robots" content="index,follow,max-image-preview:large"><meta property="og:type" content="{"article" if p.get("kind") == "guide" else "website"}"><meta property="og:site_name" content="Dastak 90807"><meta property="og:locale" content="ur_PK"><meta property="og:locale:alternate" content="en_PK"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{ur_url}"><meta property="og:image" content="{og_img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{esc(og_alt)}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}"><meta name="twitter:image" content="{og_img}"><meta name="twitter:image:alt" content="{esc(og_alt)}"><meta name="theme-color" content="#0A3F35"><link rel="icon" href="/favicon.ico?v=20261204" sizes="16x16 32x32 48x48 96x96"><link rel="icon" href="/assets/dastak-90807-favicon-16.png" type="image/png" sizes="16x16"><link rel="icon" href="/assets/favicon-32.png?v=20261204" type="image/png" sizes="32x32"><link rel="icon" href="/assets/dastak-90807-favicon-48.png" type="image/png" sizes="48x48"><link rel="icon" href="/assets/dastak-90807-favicon-96.png" type="image/png" sizes="96x96"><link rel="apple-touch-icon" href="/assets/apple-touch-icon.png?v=20261204" sizes="180x180"><link rel="manifest" href="/site.webmanifest"><link rel="preload" href="/assets/fonts/noto-sans-arabic-arabic-400-normal.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/assets/loader.css?v=1"><link rel="stylesheet" href="/assets/style.css"><link rel="stylesheet" href="/assets/site-update.css?v=20261122-ui"><link rel="stylesheet" href="/assets/site-polish.css?v=6"><link rel="stylesheet" href="/assets/services-design.css?v=4"><link rel="stylesheet" href="/assets/page-design.css?v=20261125a"><link rel="stylesheet" href="/assets/service-detail-v2.css?v=20261125a">{'<link rel="stylesheet" href="/assets/guide-hero.css?v=1">' if 'class="guide-hero"' in p["body"] and "/assets/guide-hero.css?v=1" not in p.get("css", []) else ""}{"".join(f'<link rel="stylesheet" href="{c}">' for c in p.get("css", []))}{BOOK_CSS if "book-steps" in p["body"] else ""}<link rel="stylesheet" href="/assets/urdu-rtl.css?v=28"><script type="application/ld+json">{ld}</script>{CLARITY_SNIPPET}</head><body id="top"><div id="dastak-loader" role="status" aria-live="polite" aria-label="صفحہ لوڈ ہو رہا ہے" aria-hidden="true"><div class="dastak-loader-wrap"><span class="dastak-pulse-ring" aria-hidden="true"></span><span class="dastak-pulse-ring" aria-hidden="true"></span><span class="dastak-pulse-ring" aria-hidden="true"></span><img src="/assets/dastak-90807-transparent.png" alt="دستک 90807، گھر کی دہلیز پر سرکاری خدمات" class="dastak-loader-logo" width="175" height="61"></div></div><script src="/assets/loader.js?v=2"></script><a class="skip" href="#main">مواد پر جائیں</a>
<aside class="top" aria-label="سرکاری پورٹل اور رجسٹریشن"><p class="ur-top">مریم کی دستک (حکومتِ پنجاب کا اقدام) کے <b>رجسٹرڈ فیسیلیٹیٹر</b> · <b class="gold">کوڈ {CODE}</b> · سرکاری پورٹل: <a href="https://dastak.punjab.gov.pk" rel="noopener" class="ltr">dastak.punjab.gov.pk</a> · سرکاری دستک ہیلپ لائن: <span class="ltr">1202</span></p></aside>
<script src="/assets/shared-header.js?v=14"></script><noscript><nav aria-label="مرکزی مینو"><a href="/ur/">ہوم</a> <a href="/ur/services/">خدمات</a> <a href="/ur/calculators/">فیس کیلکولیٹر</a> <a href="/ur/document-checklist/">دستاویزات کی چیک لسٹ</a> <a href="/ur/citizen-tools/">شہری سہولیات</a> <a href="/ur/downloads/">فارمز اور ڈاؤن لوڈز</a> <a href="/ur/guides/">رہنمائی اور تازہ ترین معلومات</a> <a href="/ur/about/">ہمارے بارے میں</a> <a href="/ur/contact/">رابطہ کریں</a> <a href="/en{path}" lang="en">English</a></nav></noscript>
{(lambda _b, _i: f'<main id="main" class="{main_class}">{_b[:_i]}{en_note}{_b[_i:]}</main>')(p["body"], max(p["body"].rfind("</div>"), p["body"].rfind("</section>"))) if p.get("hub_en") else (f'<main id="main" class="{main_class}">{p["body"].replace("<!--FAQ-->", home_faq(p["faqs"]))}<section class="wrap ur-page-end">{en_note}<p class="disc">{DISCLAIMER}</p></section></main>' if "<!--FAQ-->" in p["body"] else f'<main id="main" class="{main_class}">{p["body"]}<section class="wrap home-faqs">{faq_block}{en_note}<p class="disc">{DISCLAIMER}</p></section></main>') if p.get("raw") else f'''<main id="main" class="{main_class}"><section class="wrap"><header class="service-intro"><p class="crumb">{crumb_html}</p>{p.get("eyebrow", "")}<h1>{p["h1"]}</h1><p class="meta">{p.get("meta", f"آخری اپ ڈیٹ: {UPDATED_UR} · تحریر: محمد عثمان، رجسٹرڈ فیسیلیٹیٹر")}</p></header>
{p["body"]}
{faq_block}
{en_note}
<p class="disc">{DISCLAIMER}</p></section></main>'''}
{FOOTER}
<aside aria-label="فوری رابطہ"><a class="wafloat btn g" href="{WA}">واٹس ایپ</a><div class="bar"><a class="btn g" href="{WA}">واٹس ایپ</a><a class="btn y" href="tel:+923455583530">کال کریں</a></div></aside>
<script src="/assets/app.js?v=4" defer></script><a class="back-to-top" href="#top" aria-label="اوپر جائیں" title="اوپر جائیں">↑</a><script src="/assets/site-update.js?v=20261229" defer></script><script src="/assets/site-polish.js?v=4" defer></script><script src="/assets/chatbot.js?v=6" defer></script>{"".join(f'<script src="{j}" defer></script>' for j in p.get("js", []))}</body></html>
'''


# Parity with the English service pages: "Estimate the fee" box (sd-calc) linking to the Urdu calculators
_CALC = {"dl": ("/ur/calculators/tools/punjab-driving-license-fee-calculator", "Driving License Fee Calculator", "ڈرائیونگ لائسنس فیس کیلکولیٹر"),
         "car": ("/ur/calculators/tools/punjab-car-token-tax-transfer-fee-calculator", "Car Token Tax &amp; Transfer Fee Calculator", "کار ٹوکن ٹیکس اور ملکیت کی منتقلی کیلکولیٹر"),
         "bike": ("/ur/calculators/tools/punjab-bike-registration-transfer-fee-calculator", "Motorcycle Registration &amp; Transfer Fee Calculator", "موٹر سائیکل رجسٹریشن اور ملکیت کی منتقلی کیلکولیٹر")}
CALC_FOR = {"ٹوکن ٹیکس": ("car", "bike"), "گاڑی کی ملکیت کی منتقلی": ("car", "bike"), "ڈرائیونگ لائسنس کی تجدید": ("dl",), "لرنر پرمٹ": ("dl",)}
_ARR = '<svg class="btn-arrow" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg>'


# Renewal: the calculator replaces the old 1-year category table, so its button sits inside the fee section
CALC_IN_FEE = {"ڈرائیونگ لائسنس کی تجدید"}


def calc_box(name, in_fee=False):
    if name not in CALC_FOR:
        return ""
    if in_fee:
        btns = "".join(f'<a class="btn y" href="{_CALC[k][0]}" data-ga-event="service_calculator_click" data-tool-name="{_CALC[k][1]}">{_CALC[k][2]} کھولیں {_ARR}</a>' for k in CALC_FOR[name])
        return (f'<div class="card sd-calc"><p><strong>اپنی کیٹیگری اور مدت (1 سے 5 سال) کے مطابق درست اندازہ کیلکولیٹر سے لگائیں۔</strong> '
                f'کیلکولیٹر تجدید فیس، تاخیر کا جرمانہ، کوریئر فیس اور فیسیلیٹیٹر چارجز ایک ساتھ دکھاتا ہے اور آپ اندازہ PDF میں ڈاؤن لوڈ کر سکتے ہیں۔ یہ صرف اندازہ ہے، حتمی رقم PSID پر لکھی ہوتی ہے۔</p>'
                f'<div class="row">{btns}</div></div>')
    btns = "".join(f'<a class="btn y" href="{_CALC[k][0]}" data-ga-event="service_calculator_click" data-tool-name="{_CALC[k][1]}">{_CALC[k][2]} {_ARR}</a>' for k in CALC_FOR[name])
    return (f'<div class="card sd-calc"><h2>{esc(name)} کی فیس کا اندازہ لگائیں</h2><p>ہمارے مفت کیلکولیٹر سے فوری اندازہ لگائیں اور PDF میں ڈاؤن لوڈ کریں۔ '
            f'یہ صرف اندازہ ہے۔ سرکاری فیس پنجاب کا سرکاری سسٹم بناتا ہے۔</p><div class="row">{btns}</div></div>\n')


def service_body(name, quick, glance, docs, steps, fees, extra="", related=(), ans=None, fee_h2=None, more=""):
    glance_html = "".join(f"<div><small>{k}</small><b>{v}</b></div>" for k, v in glance)
    docs_html = "".join(f"<li>{d}</li>" for d in docs)
    steps_html = "".join(f"<li>{s}</li>" for s in steps)
    rel = ("<section class=\"service-module related-module\"><h2>متعلقہ صفحات</h2>" + cards(related) + "</section>") if related else ""
    _a = lambda k: (f'<p class="answer">{ans[k]}</p>' if ans and k in ans else "")
    if ans and "fee" in ans:
        _btns = "".join(f'<a class="btn y" href="{_CALC[k][0]}" data-ga-event="service_calculator_click" data-tool-name="{_CALC[k][1]}">{_CALC[k][2]} {_ARR}</a>' for k in CALC_FOR.get(name, ()))
        fee_mod = (f'<section class="service-module fee-module"><h2>{fee_h2 or esc(name) + " کی فیس کتنی ہے؟"}</h2>{_a("fee")}'
                   + (f'<div class="row">{_btns}</div>' if _btns else "") + f'<p class="ur-note">{FEE_SOURCE}</p></section>')
        calc_after = ""
    else:
        fee_mod = f'<section class="service-module fee-module"><h2>{esc(name)} کی فیس کتنی ہے؟</h2>{fee_table(fees)}{calc_box(name, True) if name in CALC_IN_FEE else ""}<p class="ur-note">{FEE_SOURCE}</p></section>'
        calc_after = "" if name in CALC_IN_FEE else calc_box(name)
    return f'''<div class="sd-glance" aria-label="سروس ایک نظر میں">{glance_html}</div>
<div class="sd-actions"><a class="btn g" data-ga-event="service_whatsapp_click" href="{wa_link(name)}">واٹس ایپ: {PHONE}</a><a class="btn y" href="#book">بکنگ کا طریقہ</a><a class="btn o" data-ga-event="service_call_click" href="tel:+923455583530">کال کریں</a></div>
<p class="sd-trust">رجسٹرڈ فیسیلیٹیٹر کوڈ {CODE} · آزاد سروس، سرکاری دفتر نہیں · <a href="#verify">تصدیق کیسے کریں؟</a></p>
<div class="card quick"><b>مختصر جواب</b><p>{quick}</p></div>
<section class="service-module documents-module"><h2>{esc(name)} کے لیے کون سی دستاویزات چاہئیں؟</h2>{_a("docs")}<ul class="docs">{docs_html}</ul></section>
{fee_mod}
<section class="service-module steps-module"><h2>{esc(name)} کا طریقہ، قدم بہ قدم</h2>{_a("steps")}<ol>{steps_html}</ol>{more}</section>
{calc_after}{extra}
{booking_block(name, ans.get("book") if ans else None)}
{rel}'''


# Parity with English guides: closing "Ask about a doorstep visit" box
DOORSTEP = ('<aside class="card quick"><h2>گھر پر وزٹ کے بارے میں پوچھیں</h2><p>اپنی سروس اور علاقہ بتائیں تاکہ ہم اگلے مراحل کی تصدیق کر سکیں۔</p>'
            f'<a class="btn g" data-ga-event="guide_whatsapp_click" href="{WA}">محمد عثمان کو واٹس ایپ کریں</a></aside>')


# Hero images resized to 1200 px wide (Screaming Frog image audit, Dec 2026).
# Any hero not listed here is still 1600x893.
_HERO_DIMS = {
    "duplicate-driving-license-punjab-online-dastak-90807.webp": (1200, 675),
    "international-driving-permit-renewal-duplicate-punjab-dastak-90807.webp": (1200, 675),
    "domicile-certificate-gujar-khan-dastak-90807.webp": (1200, 670),
    "maryam-ki-dastak-facilitator-code-punjab-dastak-90807-v2.webp": (1200, 670),
    "punjab-driving-license-renewal-from-abroad-overseas-pakistanis-dastak-90807-v2.webp": (1200, 670),
    "punjab-driving-license-renewal-guide-dastak-90807-v2.webp": (1200, 670),
    "punjab-tenant-registration-documents-dastak-90807.webp": (1200, 670),
    "verify-police-character-certificate-punjab-dastak-90807.webp": (1200, 675),
    "vehicle-ownership-transfer-online-punjab-dastak-90807.webp": (1200, 670),
}


def guide_body(quick, sections, hero=None, related=(), sources=(), doorstep=True, update=None):
    toc = "".join(f'<li><a href="#s{i+1}">{h}</a></li>' for i, (h, _) in enumerate(sections)) + "<!--GFAQ-TOC-->"
    secs = "".join(f'<section class="service-module" id="s{i+1}"><h2>{h}</h2>{b}</section>' for i, (h, b) in enumerate(sections))
    hero_w, hero_h = _HERO_DIMS.get(hero[0].split("?")[0].rsplit("/", 1)[-1], (1600, 893)) if hero else (1600, 893)
    hero_html = (f'<figure class="guide-hero"><img src="{hero[0]}" width="{hero_w}" height="{hero_h}" alt="{esc(hero[1])}" fetchpriority="high"></figure>' if hero else "")
    rel = ("<section class=\"service-module related-module\"><h2>یہ بھی پڑھیں</h2>" + cards(related) + "</section>") if related else ""
    rel += ("<section class=\"service-module guide-sources\"><h2>ذرائع اور مزید معلومات</h2><ul>" + "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{t}</a></li>' for u, t in sources) + "</ul><p class=\"sub\">ضروری دستاویزات، فیس اور طریقہ بدل سکتے ہیں۔ درخواست سے پہلے متعلقہ سرکاری سروس ضرور چیک کریں۔ تصدیق اور منظوری کا فیصلہ متعلقہ سرکاری محکمہ کرتا ہے۔</p></section>") if sources else ""
    update_html = f'<div class="card update-note">{update}</div>' if update else ""
    return f'''{hero_html}<div class="card quick answer-summary"><b>مختصر جواب</b><p>{quick}</p></div>{update_html}
<nav class="guide-contents card" aria-label="اس صفحے میں"><strong>اس گائیڈ میں</strong><ul>{toc}</ul></nav>
{secs}
<div class="card book"><h2>مدد چاہیے؟</h2><p>پورے پنجاب میں واٹس ایپ پر رہنمائی اور دستاویزات کی جانچ۔ {AREAS} میں گھر پر وزٹ پہلے سے وقت طے کر کے۔</p><div class="row"><a class="btn y" data-ga-event="guide_whatsapp_click" href="{WA}">واٹس ایپ {PHONE}</a><a class="btn g" href="tel:+923455583530">کال کریں</a><a class="btn o" href="/ur/calculators/">فیس کیلکولیٹر</a></div></div>
<!--GFAQ-->{rel}{DOORSTEP if doorstep else ''}'''


# ---------------------------------------------------------------- related link sets
R = {
    "renew": ("/ur/services/renewal-of-regular-license/", "ڈرائیونگ لائسنس کی تجدید", "پنجاب میں لائسنس کی تجدید، دستاویزات اور فیس"),
    "learner": ("/ur/services/learner-driving-license/", "لرنر پرمٹ", "لرنر پرمٹ کیسے بنوائیں، دستاویزات اور آن لائن بکنگ"),
    "track": ("/ur/guides/how-to-track-driving-license-in-punjab/", "لائسنس ٹریک کرنے کا طریقہ", "DLIMS اور پاکستان پوسٹ سے اسٹیٹس دیکھیں"),
    "abroad_guide": ("/ur/guides/punjab-driving-license-renewal-from-abroad/", "بیرون ملک سے لائسنس کی تجدید", "اوورسیز پاکستانیوں کے لیے مکمل طریقہ"),
    "juvenile_guide": ("/ur/guides/juvenile-driving-permit-punjab/", "جووینائل ڈرائیونگ پرمٹ پنجاب", "16 سے 18 سال کے لیے طریقہ، ٹیسٹ اور دستاویزات"),
    "learner_guide": ("/ur/guides/learner-license-punjab-online/", "لرنر لائسنس پنجاب گائیڈ", "آن لائن طریقہ، 42 دن کا اصول اور ٹیسٹ کی تیاری"),
    "elicense_guide": ("/ur/guides/punjab-e-license-download/", "پنجاب ای لائسنس ڈاؤن لوڈ", "DLIMS سے ای ڈرائیونگ لائسنس کا طریقہ"),
    "renew_guide": ("/ur/guides/punjab-driving-license-renewal-online/", "لائسنس کی تجدید آن لائن گائیڈ", "مکمل طریقہ، تیاری اور عام غلطیاں"),
    "character": ("/ur/services/character-certificate/", "پولیس کریکٹر سرٹیفیکیٹ", "بیرون ملک سفر اور نوکری کے لیے"),
    "character_guide": ("/ur/guides/punjab-police-character-certificate-online/", "کریکٹر سرٹیفیکیٹ گائیڈ", "دستاویزات، طریقہ اور تصدیق"),
    "transfer": ("/ur/services/transfer-of-motor-vehicle/", "گاڑی / موٹر سائیکل کی ملکیت کی منتقلی", "ملکیت اپنے نام کروانے کا طریقہ"),
    "token": ("/ur/services/token-tax/", "ٹوکن ٹیکس", "گھر بیٹھے سالانہ ٹوکن ٹیکس جمع کروائیں"),
    "vehicle_guide": ("/ur/guides/vehicle-transfer-token-tax-punjab/", "گاڑی اور بائیک ٹرانسفر گائیڈ", "دستاویزات، پاک آئی ڈی بائیومیٹرک اور PSID"),
    "domicile": ("/ur/services/domicile-certificate/", "ڈومیسائل سرٹیفیکیٹ", "دستاویزات اور طریقہ، گوجرخان اور راولپنڈی"),
    "traffic": ("/ur/services/traffic-challan/", "ٹریفک چالان", "چالان کی تفصیل اور PSID سے ادائیگی"),
    "safecity": ("/ur/services/safe-city-challan/", "سیف سٹی چالان", "سیف سٹی کیمرے کے چالان کی تفصیل اور PSID سے ادائیگی"),
    "calc": ("/ur/calculators/", "فیس کیلکولیٹر", "لائسنس، گاڑی اور موٹر سائیکل فیس کا اندازہ"),
    "dup_guide": ("/ur/guides/duplicate-driving-license-punjab-online/", "ڈپلیکیٹ ڈرائیونگ لائسنس پنجاب گائیڈ", "گم، چوری یا خراب لائسنس: دستاویزات اور طریقہ"),
    "valid_guide": ("/ur/guides/pakistan-international-driving-license-valid-countries/", "پاکستان انٹرنیشنل ڈرائیونگ لائسنس: کن ممالک میں درست ہے؟", "ممالک کی فہرست اور سفر سے پہلے کی تیاری"),
    "faq": ("/ur/faqs/", "پنجاب دستاویزی خدمات کے سوالات", "بکنگ، فیس اور دستاویزات کے جواب"),
    "gk": ("/ur/gujar-khan/", "گوجرخان میں دستک سروس", "گھر پر دستاویزات کی سہولت"),
    "contact": ("/ur/contact/", "رابطہ", f"واٹس ایپ، کال اور دفتر کا پتہ"),
}


# Official renewal fee table, copied from the official Dastak portal "فیس کی تفصیلات" page
# (https://dastak.punjab.gov.pk/citizen/fee/stucture), checked 25 Nov 2026. Fee is for 1 year.
RENEW_ROWS = [("موٹر سائیکل", "450", "225", "450", "1,125", "930"), ("رکشہ", "400", "200", "400", "1,000", "880"),
              ("کار / جیپ", "1,350", "675", "1,350", "3,375", "1,830"), ("موٹر سائیکل + کار", "1,350", "675", "1,350", "3,375", "1,830"),
              ("ایل ٹی وی (LTV)", "1,850", "925", "1,850", "4,625", "2,330"), ("ایچ ٹی وی (HTV)", "1,850", "925", "1,850", "4,625", "2,330"),
              ("ٹریکٹر کمرشل", "1,400", "700", "1,400", "3,500", "1,880")]
RENEW_FEE_TABLE = ('<div class="ur-table-wrap"><table class="ur-fee ur-fee-grid"><caption>سرکاری تجدید فیس (1 سال)، سرکاری دستک پورٹل کے مطابق</caption>'
    '<thead><tr><th scope="col">کیٹیگری</th><th scope="col">تجدید فیس</th><th scope="col">جرمانہ 1 سے 3 ماہ</th><th scope="col">جرمانہ 3 ماہ سے 1 سال</th><th scope="col">جرمانہ 1 سال سے زیادہ</th><th scope="col">کل (کوریئر Rs 480 سمیت، جرمانے کے بغیر)</th></tr></thead><tbody>'
    + "".join(f'<tr><th scope="row">{c}</th>' + "".join(f'<td class="ltr">Rs {v}</td>' for v in vals) + "</tr>" for c, *vals in RENEW_ROWS)
    + '</tbody></table></div><ul><li>یہ فیس 1 سال کی ہے۔ لائسنس 1 سے 5 سال تک کے لیے بن سکتا ہے، اس لیے سرکاری فیس سالوں کے حساب سے بڑھتی ہے۔</li>'
    '<li>ایک سے زیادہ کیٹیگری ہوں تو سب سے زیادہ فیس والی کیٹیگری کی فیس لگتی ہے۔</li>'
    '<li>اصل لائسنس موجود نہ ہو تو ڈپلیکیٹ فیس بھی شامل ہوتی ہے۔</li>'
    '<li>اس کے علاوہ دستک فیسیلیٹیٹر چارجز Rs 950 اور پلیٹ فارم چارجز Rs 19 ہیں۔ حتمی رقم PSID پر لکھی ہوتی ہے۔</li></ul>'
    '<p class="ur-note">ذریعہ: سرکاری دستک پورٹل، فیس کی تفصیلات (25 نومبر 2026 کو چیک کیا گیا)۔</p>')

PAGES = []

# ================================================================ SERVICES
def overseas_box(body, box):
    mark = re.search(r'<section class="service-module[^"]*"', body)
    if not mark:
        raise SystemExit("[build_urdu] overseas_box: no service section found")
    return body[:mark.start()] + box + body[mark.start():]


# Trust answers shared by service pages (same wording as the character certificate page).
TRUST_FAQS = [
    ("ادائیگی کیسے کروں؟", "فیس سرکاری سسٹم خود بناتا ہے۔ دستک ایپ میں ادائیگی کے طریقوں میں PSID (کسی بھی بینکنگ ایپ یا موبائل والٹ سے)، IBFT، JazzCash اور Easypaisa شامل ہیں۔ دستیاب طریقے سروس کے لحاظ سے مختلف ہو سکتے ہیں۔"),
    ("کیا یہ سرکاری ویب سائٹ ہے؟", "نہیں۔ یہ ایک رجسٹرڈ فیسیلیٹیٹر کی آزاد فیسیلیٹیشن سروس ہے۔ آپ ہمارے بارے میں صفحے پر میری تصدیق کر سکتے ہیں۔"),
    ("میری دستاویزات کا کیا ہوتا ہے؟", "آپ کے کاغذات کی کاپیاں کام مکمل ہونے کے بعد حذف کر دی جاتی ہیں۔ میں کبھی پاس ورڈ یا بینک کی تفصیلات نہیں مانگتا۔ OTP صرف آپ کی اپنی فعال درخواست کے دوران لیتا ہوں۔"),
]

PAGES.append(dict(
    path="/services/renewal-of-regular-license/", kind="service", en_title="Renewal of Regular License",
    title="ڈرائیونگ لائسنس رینیول پنجاب: گھر بیٹھے درخواست | دستک 90807",
    desc="پنجاب میں ڈرائیونگ لائسنس رینیول کی درخواست رجسٹرڈ فیسیلیٹیٹر کے ذریعے دیں۔ درخواست آن لائن جمع ہوتی ہے، گوجرخان اور راولپنڈی میں گھر پر مدد۔ کوڈ 90807۔",
    h1="ڈرائیونگ لائسنس کی تجدید (رینیول) پنجاب: آن لائن درخواست", og="/assets/driving-license-services-online-punjab-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("ڈرائیونگ لائسنس کی تجدید", "/ur/services/renewal-of-regular-license/")],
    body=overseas_box(service_body(
        "ڈرائیونگ لائسنس کی تجدید",
        "پنجاب میں ریگولر ڈرائیونگ لائسنس کی تجدید (رینیول) دستک سروس کے ذریعے گھر بیٹھے ہو جاتی ہے۔ آپ کو اصل شناختی کارڈ، پرانا لائسنس اور سفید بیک گراؤنڈ والی تازہ تصویر چاہیے۔ لائسنس 1، 2، 3، 4 یا 5 سال کے لیے بن سکتا ہے اور کوریئر سے گھر پہنچتا ہے۔ وقت مقرر نہیں، یہ محکمے پر منحصر ہے۔ سرکاری فیس کیٹیگری اور مدت کے حساب سے بنتی ہے اور PSID پر لکھی ہوتی ہے۔",
        [("محکمہ", "ٹریفک پولیس پنجاب"), ("علاقہ", "پورا پنجاب (گھر پر وزٹ: گوجرخان اور راولپنڈی)"), ("وقت", "مقرر نہیں، محکمے پر منحصر"), ("ڈیلیوری", "کوریئر کے ذریعے گھر پر")],
        ["اصل شناختی کارڈ (CNIC)", "سفید بیک گراؤنڈ کے ساتھ لائیو تصویر (کندھوں تک)", "پرانا ڈرائیونگ لائسنس (اصل)",
         "میڈیکل سرٹیفیکیٹ، اگر عمر 50 سال یا اس سے زیادہ ہو یا لائسنس کمرشل ہو", "اصل ایف آئی آر یا گمشدگی رپورٹ، اگر اصل لائسنس گم ہو گیا ہو"],
        ["پہلے واٹس ایپ پر پیغام کریں۔ سروس کی تصدیق کے بعد اپنا شناختی کارڈ اور پرانا لائسنس بھیجیں تاکہ کیٹیگری اور اہلیت چیک ہو جائے۔",
         "طے کریں کہ لائسنس کتنے سال (1 سے 5) کے لیے بنوانا ہے۔ فیس کا اندازہ <a href=\"/ur/calculators/tools/punjab-driving-license-fee-calculator\">ڈرائیونگ لائسنس فیس کیلکولیٹر</a> سے لگائیں۔",
         "دستک ایپ میں بکنگ کریں (Doorstep Delivery) یا ہمیں کال کریں۔",
         "فیسیلیٹیٹر آپ کی لائیو تصویر لے کر درخواست جمع کرواتا ہے اور PSID بنتا ہے۔",
         "PSID کی ادائیگی بینکنگ ایپ، جاز کیش یا ایزی پیسہ سے کریں۔",
         "نیا لائسنس کوریئر سے آپ کے پتے پر آتا ہے؛ وقت محکمے پر منحصر ہے۔ اسٹیٹس <a href=\"/ur/guides/how-to-track-driving-license-in-punjab/\">یہاں سے ٹریک کریں</a>۔"],
        [("سرکاری فیس", "لائسنس کی کیٹیگری اور مدت (1 سے 5 سال) کے مطابق مختلف"), ("دستک فیسیلیٹیٹر چارجز", "Rs 950"),
         ("پلیٹ فارم چارجز", "Rs 19 (تربیتی مینول کے مطابق)"), ("ادائیگی", "PSID کے ذریعے"), ("حتمی رقم", "آپ کے PSID پر لکھی ہوتی ہے")],
        related=(R["renew_guide"], R["track"], R["learner"], R["calc"]),
        ans=dict(docs="پنجاب میں ڈرائیونگ لائسنس رینیو کرنے کے لیے آپ کا شناختی کارڈ، پرانا ڈرائیونگ لائسنس اور سفید بیک گراؤنڈ کے ساتھ تازہ لائیو تصویر چاہیے۔ میڈیکل سرٹیفیکیٹ 50 سال یا اس سے زیادہ عمر اور کمرشل لائسنس پر لازمی ہے، اور FIR صرف اس صورت میں چاہیے جب اصل لائسنس گم ہو گیا ہو۔ میں واٹس ایپ پر انہیں چیک کرتا ہوں۔", steps="پنجاب میں ڈرائیونگ لائسنس رینیو کرنے کے لیے دستاویزات تیار رکھیں، فیس کا اندازہ لگائیں، نیچے دیے بکنگ باکس کے مطابق بک کریں اور سرکاری سسٹم کی بنائی ہوئی فیس ادا کریں۔ میں واٹس ایپ پر اسٹیٹس بتاتا رہتا ہوں۔", fee="ہمارا مفت ڈرائیونگ لائسنس فیس کیلکولیٹر استعمال کر کے رینیول کی فیس کا فوری تخمینہ لیں اور PDF ڈاؤن لوڈ کریں۔ یہ صرف تخمینہ ہے۔ سرکاری فیس پنجاب کا سسٹم بناتا ہے اور ادائیگی سے پہلے آپ کے PSID چالان پر نظر آتی ہے، اس لیے ایپ میں تصدیق کر لیں۔", book="ڈرائیونگ لائسنس رینیول کی بکنگ سرکاری دستک سٹیزن ایپ میں نیچے دیے 3 مراحل سے کریں، یا مجھے واٹس ایپ پر میسج یا کال کریں۔ Self Service میں Facilitator Code کا خانہ نہیں ہوتا، اس لیے ہمیشہ Doorstep Delivery چنیں۔"),
        fee_h2="ڈرائیونگ لائسنس کی تجدید کی فیس کا اندازہ لگائیں",
        extra='<section class="service-module"><h2>تجدید یا ڈپلیکیٹ: آپ کو کون سی سروس چاہیے؟</h2><p>پنجاب میں ڈرائیونگ لائسنس کی تجدید اس وقت ہوتی ہے جب لائسنس کی مدت ختم ہونے والی ہو یا ختم ہو چکی ہو۔ گم، چوری یا خراب لائسنس کی میعاد باقی ہو تو عام طور پر ڈپلیکیٹ ڈرائیونگ لائسنس بنتا ہے۔</p><ul><li><b>لائسنس پاس ہے اور ختم ہو رہا ہے یا ہو چکا ہے:</b> تجدید کروائیں۔</li><li><b>لائسنس گم یا خراب ہے اور میعاد باقی ہے:</b> <a href="/ur/services/duplicate-driving-license/">ڈپلیکیٹ ڈرائیونگ لائسنس</a> بنوائیں۔</li><li><b>لائسنس میعاد کے آخری سال میں گم ہوا، یا گم بھی ہے اور ختم بھی:</b> گمشدگی رپورٹ کے ساتھ تجدید کروائیں۔</li><li><b>ختم ہوئے 5 سال یا اس سے زیادہ ہو چکے ہیں:</b> آن لائن تجدید نہیں ہوتی، لائسنسنگ سینٹر جانا ہوگا۔</li></ul></section><section class="service-module"><h2>تجدید کی درخواست میں تاخیر یا مسترد ہونے کی وجوہات</h2><p>پنجاب میں ڈرائیونگ لائسنس کی تجدید کا وقت مقرر نہیں، اس کا انحصار محکمے کی منظوری پر ہے۔ نامکمل یا غیر واضح دستاویزات کی وجہ سے درخواست میں تاخیر ہو سکتی ہے یا درخواست مسترد ہو سکتی ہے۔</p><ul><li>شناختی کارڈ کارآمد ہو اور اس کی کاپی صاف ہو۔</li><li>تصویر لائیو ہو، سفید بیک گراؤنڈ کے ساتھ (کندھوں تک)۔</li><li>عمر 50 سال یا زیادہ ہو، یا لائسنس کمرشل ہو، تو میڈیکل سرٹیفیکیٹ لازمی ہے۔</li><li>لائسنس گم ہو گیا ہو تو گمشدگی رپورٹ یا ایف آئی آر ساتھ لگائیں۔</li></ul></section>',
        more='<p>مزید پڑھیں: <a href="/ur/guides/punjab-e-license-download/">پنجاب ای لائسنس ڈاؤن لوڈ گائیڈ</a>۔</p>'),
        '<div class="card quick"><b>بیرون ملک رہتے ہیں؟</b><p>اوورسیز پاکستانی بیرون ملک سے بھی پنجاب کے ڈرائیونگ لائسنس کی تجدید کروا سکتے ہیں۔ جس لائسنس کو ختم ہوئے 5 سال یا اس سے زیادہ ہو چکے ہوں، اس کی تجدید اس طریقے سے نہیں ہوتی۔ دیکھیں: <a href="/ur/guides/punjab-driving-license-renewal-from-abroad/">بیرون ملک سے لائسنس کی تجدید کی گائیڈ</a>۔</p></div>'),
    faqs=[
        ("لائسنس رینیو کیسے کریں؟ (License renew kaise karein)", "دستک ایپ میں Doorstep Delivery منتخب کر کے بکنگ کریں، یا ہماری واٹس ایپ ٹیم سے رابطہ کریں۔ فیسیلیٹیٹر گھر آ کر تصویر لیتا ہے، درخواست جمع کرواتا ہے اور لائسنس کوریئر سے آپ کو مل جاتا ہے۔"),
        ("ڈرائیونگ لائسنس کی تجدید کی فیس کتنی ہے؟", "سرکاری فیس لائسنس کی کیٹیگری اور مدت کے حساب سے بنتی ہے اور ادائیگی سے پہلے آپ کے PSID چالان پر لکھی ہوتی ہے۔ اندازے کے لیے ہمارا ڈرائیونگ لائسنس فیس کیلکولیٹر استعمال کریں۔"),
        ("لائسنس کتنے سال کے لیے رینیو ہو سکتا ہے؟", "تربیتی مینول کے مطابق 1، 2، 3، 4 یا 5 سال کے لیے۔ اگر آپ کے لائسنس کی مدت ختم ہوئے 5 سال یا اس سے زیادہ ہو چکے ہیں تو آن لائن تجدید نہیں ہوتی۔ ٹریفک آفس، پولیس خدمت مرکز یا ای خدمت مرکز جائیں، وہاں بائیومیٹرک تصدیق ضروری ہے۔ اپنا اصل ڈرائیونگ لائسنس اور شناختی کارڈ ساتھ لے جائیں۔"),
        ("50 سال یا اس سے زیادہ عمر میں کیا چاہیے؟", "50 سال یا اس سے زیادہ عمر ہو یا لائسنس کمرشل ہو تو میڈیکل سرٹیفیکیٹ بھی لازمی ہے۔"),
        ("لائسنس گم ہو گیا ہو تو کیا کریں؟", "اصل ایف آئی آر یا لاسٹ رپورٹ ساتھ لگائیں۔ ہم لاسٹ رپورٹ بنوانے میں بھی مدد کرتے ہیں۔"),
        ("Kya Gujar Khan se bahar bhi madad milti hai?", "جی ہاں۔ پورے پنجاب کے لیے واٹس ایپ پر رہنمائی اور دستاویزات کی جانچ ہوتی ہے۔ گھر پر وزٹ گوجرخان، راولپنڈی اور قریبی علاقوں میں ہوتا ہے۔"),
        *TRUST_FAQS,
    ]))

PAGES.append(dict(
    path="/services/learner-driving-license/", kind="service", en_title="Learner Driving License",
    title="لرنر پرمٹ پنجاب: آن لائن درخواست میں مدد | دستک 90807",
    desc="پنجاب میں لرنر پرمٹ کی درخواست رجسٹرڈ فیسیلیٹیٹر کے ذریعے دیں۔ دستاویزات، طریقہ اور بکنگ میں مدد، پورے پنجاب میں آن لائن اور گوجرخان میں گھر پر۔ کوڈ 90807۔",
    h1="لرنر پرمٹ (لرنر لائسنس) پنجاب: آن لائن درخواست", og="/assets/driving-license-services-online-punjab-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("لرنر پرمٹ", "/ur/services/learner-driving-license/")],
    body=service_body(
        "لرنر پرمٹ",
        "گاڑی یا موٹر سائیکل چلانا سیکھنے والے ہر شخص کے لیے لرنر پرمٹ ضروری ہے۔ پنجاب میں یہ دستک سروس کے ذریعے گھر بیٹھے بن جاتا ہے: صرف اصل شناختی کارڈ اور سفید بیک گراؤنڈ والی لائیو تصویر چاہیے۔ پرمٹ کی PDF موقع پر مل جاتی ہے اور یہ 180 دن کارآمد رہتا ہے۔ سرکاری فیس آپ کے PSID چالان پر لکھی ہوتی ہے۔",
        [("محکمہ", "ٹریفک پولیس پنجاب"), ("علاقہ", "پورا پنجاب (گھر پر وزٹ: گوجرخان اور راولپنڈی)"), ("وقت", "موقع پر"), ("ملتا کیسے ہے", "PDF موقع پر")],
        ["اصل شناختی کارڈ (CNIC)", "سفید بیک گراؤنڈ کے ساتھ لائیو تصویر (کندھوں تک)", "میڈیکل سرٹیفیکیٹ، اگر عمر 50 سال یا اس سے زیادہ ہو یا لائسنس کمرشل ہو"],
        ["طے کریں کہ کون سی کیٹیگری چاہیے، مثلاً موٹر سائیکل، کار یا دونوں۔",
         "دستک ایپ میں بکنگ کریں (Doorstep Delivery) یا واٹس ایپ کریں۔",
         "فیسیلیٹیٹر آپ کی لائیو تصویر لے کر درخواست جمع کرواتا ہے۔",
         "PSID پر لکھی فیس ادا کریں۔",
         "لرنر پرمٹ کی PDF موقع پر مل جاتی ہے۔ اسے سنبھال کر رکھیں اور 180 دن کے اندر پکا لائسنس بنوانے کی تیاری کریں۔"],
        [("سرکاری فیس", "Rs 500 فی کیٹیگری"), ("دستک فیسیلیٹیٹر چارجز", "Rs 950"), ("پلیٹ فارم چارجز", "Rs 19 (تربیتی مینول کے مطابق)"),
         ("کارآمد مدت", "180 دن"), ("حتمی رقم", "آپ کے PSID پر لکھی ہوتی ہے")],
        ans=dict(docs="پنجاب میں لرنر پرمٹ کے لیے آپ کا شناختی کارڈ اور سفید بیک گراؤنڈ کے ساتھ تازہ لائیو تصویر چاہیے۔ 50 سال یا اس سے زیادہ عمر اور کمرشل لائسنس (LTV، HTV، PSV) پر میڈیکل سرٹیفیکیٹ لازمی ہے۔ ڈیجیٹل دستاویز موقع پر بن جاتی ہے۔ میں پہلے واٹس ایپ پر آپ کی دستاویزات دیکھ لیتا ہوں۔", steps="پنجاب میں لرنر پرمٹ کی درخواست دینے کے لیے سرکاری دستک سٹیزن ایپ کھولیں، یہ سروس منتخب کریں اور Doorstep Delivery چنیں۔ پھر Self یا On Behalf منتخب کریں، ہمارا فیسیلیٹیٹر کوڈ لکھیں، دستاویزات تیار رکھیں اور سرکاری سسٹم کی بنائی ہوئی فیس ادا کریں۔ میں واٹس ایپ پر اسٹیٹس بتاتا رہتا ہوں۔", fee="ہمارا مفت ڈرائیونگ لائسنس فیس کیلکولیٹر استعمال کر کے لرنر پرمٹ کی فیس کا فوری تخمینہ لیں اور PDF ڈاؤن لوڈ کریں۔ یہ صرف تخمینہ ہے۔ حتمی سرکاری فیس دستک سسٹم کے PSID چالان پر ادائیگی سے پہلے نظر آتی ہے۔", book="لرنر پرمٹ کی سرکاری دستک سٹیزن ایپ میں Doorstep Delivery منتخب کر کے، Self یا On Behalf چن کر اور ہمارا Facilitator Code لکھ کر بک کریں۔ آپ مجھے واٹس ایپ پر میسج یا کال بھی کر سکتے ہیں۔ Self Service میں Facilitator Code کا خانہ نہیں ہوتا، اس لیے ہمیشہ Doorstep Delivery چنیں۔"),
        fee_h2="لرنر پرمٹ کی فیس کا اندازہ لگائیں",
        more='<p>مزید پڑھیں: <a href="/ur/guides/how-to-track-driving-license-in-punjab/">لائسنس ٹریک کرنے کا طریقہ</a>۔</p>',
        extra='<section class="service-module"><h2>اہم شرائط</h2><ul><li>کمرشل لائسنس کے لیے عمر 21 سال سے زیادہ ہونی چاہیے۔</li><li>لرنر پرمٹ 180 دن کے لیے کارآمد ہوتا ہے۔ مدت ختم ہو جائے تو لرنر پرمٹ کی تجدید بھی دستک کے ذریعے ہو جاتا ہے۔</li><li>شناختی کارڈ کارآمد ہو اور اس کی تفصیلات درخواست سے میل کھاتی ہوں۔</li></ul></section>',
        related=(R["learner_guide"], R["renew"], R["calc"], R["track"])),
    faqs=[
        ("لرنر پرمٹ کیسے بنوائیں؟ (Learner license kaise banaye)", "دستک ایپ میں Doorstep Delivery کے ساتھ بکنگ کریں یا ہماری واٹس ایپ ٹیم سے رابطہ کریں۔ صرف شناختی کارڈ اور لائیو تصویر چاہیے۔"),
        ("لرنر پرمٹ کی فیس کتنی ہے؟", "سرکاری فیس دستک سسٹم بناتا ہے اور ادائیگی سے پہلے آپ کے PSID چالان پر نظر آتی ہے۔ اندازے کے لیے ہمارا ڈرائیونگ لائسنس فیس کیلکولیٹر دیکھیں۔"),
        ("لرنر پرمٹ کتنے دن چلتا ہے؟", "180 دن۔"),
        ("لرنر پرمٹ کتنی دیر میں ملتا ہے؟", "عام طور پر PDF موقع پر بن جاتی ہے۔"),
        ("کیا ٹیسٹ دینا پڑتا ہے؟", "لرنر پرمٹ کے لیے ٹیسٹ نہیں ہوتا۔ پکے لائسنس کے لیے ٹریفک پولیس کے طریقہ کار کے مطابق ٹیسٹ ہوتا ہے۔"),
        *TRUST_FAQS,
    ]))

PAGES.append(dict(
    path="/services/character-certificate/", kind="service", en_title="Police Character Certificate",
    title="پولیس کریکٹر سرٹیفیکیٹ پنجاب: آن لائن درخواست | دستک 90807",
    desc="پنجاب پولیس کریکٹر سرٹیفیکیٹ کی درخواست پاکستان یا بیرون ملک سے رجسٹرڈ فیسیلیٹیٹر کے ذریعے آن لائن دیں۔ دستاویزات، طریقہ اور واٹس ایپ بکنگ میں مدد۔ کوڈ 90807۔",
    h1="پولیس کریکٹر سرٹیفیکیٹ پنجاب (آن لائن درخواست)", og="/assets/punjab-police-character-certificate-guide-dastak-90807-v2-og.jpg?v=2",
    crumbs=[("خدمات", "/ur/services/"), ("پولیس کریکٹر سرٹیفیکیٹ", "/ur/services/character-certificate/")],
    body=service_body(
        "پولیس کریکٹر سرٹیفیکیٹ",
        "پولیس کریکٹر سرٹیفیکیٹ بیرون ملک سفر، تعلیم، نوکری، ویزا، امیگریشن، شہریت، کاروبار اور کانفرنس کے لیے ضروری ہوتا ہے۔ دستک سروس کے ذریعے پنجاب پولیس کا کریکٹر سرٹیفیکیٹ گھر بیٹھے اپلائی ہو جاتا ہے۔ اصل شناختی کارڈ، پاسپورٹ اور لائیو تصویر چاہیے۔ سرٹیفیکیٹ کوریئر سے آتا ہے اور سرکاری فیس آپ کے PSID چالان پر لکھی ہوتی ہے۔ عموماً جمع ہونے کے بعد 3 سے 5 ورکنگ دن، اور بعض اوقات 24 گھنٹوں میں۔ حتمی وقت محکمے پر منحصر ہے۔",
        [("محکمہ", "پنجاب پولیس"), ("علاقہ", "پورا پنجاب (گھر پر وزٹ: گوجرخان اور راولپنڈی)"), ("وقت", "عموماً 3 سے 5 ورکنگ دن"), ("ڈیلیوری", "کوریئر کے ذریعے")],
        ["اصل شناختی کارڈ (CNIC)", "اصل پاسپورٹ", "سفید بیک گراؤنڈ کے ساتھ لائیو تصویر (کندھوں تک)",
         "اتھارٹی لیٹر، اگر درخواست گزار بیرون ملک ہو۔ اس پر متعلقہ ایمبیسی کی مہر ہو، ورنہ دو معزز افراد کی تصدیق ہو جو درخواست گزار کو جانتے ہوں۔ لیٹر میں بیرون ملک قیام کی مدت بھی لکھی ہو۔"],
        ["پہلے معلوم کریں کہ آپ کو کریکٹر سرٹیفیکیٹ چاہیے یا جنرل پولیس ویریفکیشن۔ دونوں الگ خدمات ہیں۔",
         "اپلائی کرنے کے لیے پاسپورٹ پر ویزا اسٹیمپ ضروری نہیں۔ سفارت خانے ویزا لگانے سے پہلے کریکٹر سرٹیفیکیٹ مانگتے ہیں۔",
         "دستک ایپ میں بکنگ کریں (Doorstep Delivery) یا واٹس ایپ کریں۔",
         "فیسیلیٹیٹر آپ کی دستاویزات چیک کر کے لائیو تصویر لیتا ہے اور درخواست جمع کرواتا ہے۔",
         "PSID پر لکھی رقم ادا کریں۔",
         "پنجاب پولیس کی منظوری کے بعد سرٹیفیکیٹ کوریئر سے آتا ہے۔"],
        [("سرکاری فیس", "Rs 1,000"), ("دستک فیسیلیٹیٹر چارجز", "Rs 950"), ("پلیٹ فارم چارجز", "Rs 19 (تربیتی مینول کے مطابق)"),
         ("ادائیگی", "PSID کے ذریعے"), ("حتمی رقم", "آپ کے PSID پر لکھی ہوتی ہے")],
        ans=dict(docs="پولیس کریکٹر سرٹیفیکیٹ کے لیے آپ کا شناختی کارڈ، پاسپورٹ اور سفید بیک گراؤنڈ کے ساتھ تازہ لائیو تصویر چاہیے۔ اگر درخواست گزار بیرون ملک ہو تو اتھارٹی لیٹر بھی چاہیے، جس پر ایمبیسی کی مہر ہو یا دو معزز افراد کی تصدیق، اور اس میں قیام کی مدت لکھی ہو۔", steps="پولیس کریکٹر سرٹیفیکیٹ کی درخواست دینے کے لیے سرکاری دستک سٹیزن ایپ کھولیں، یہ سروس منتخب کریں اور Doorstep Delivery چنیں۔ پھر Self یا On Behalf منتخب کریں، ہمارا فیسیلیٹیٹر کوڈ لکھیں، دستاویزات تیار رکھیں اور سرکاری سسٹم کی بنائی ہوئی فیس ادا کریں۔ میں واٹس ایپ پر اسٹیٹس بتاتا رہتا ہوں۔", fee="پولیس کریکٹر سرٹیفیکیٹ کی حتمی سرکاری فیس حکومتی دستک سسٹم بناتا ہے اور ادائیگی سے پہلے آپ کے PSID چالان پر نظر آتی ہے۔ اس صفحے پر مقررہ فیس درج نہیں کیونکہ رقم بدل سکتی ہے۔ ایپ میں PSID کی رقم دیکھیں، اور شک ہو تو مجھ سے واٹس ایپ پر پوچھ لیں۔", book="پولیس کریکٹر سرٹیفیکیٹ کی سرکاری دستک سٹیزن ایپ میں Doorstep Delivery منتخب کر کے، Self یا On Behalf چن کر اور ہمارا Facilitator Code لکھ کر بک کریں۔ آپ مجھے واٹس ایپ پر میسج یا کال بھی کر سکتے ہیں۔ Self Service میں Facilitator Code کا خانہ نہیں ہوتا، اس لیے ہمیشہ Doorstep Delivery چنیں۔"),
        more='<p>مزید پڑھیں: <a href="/ur/guides/punjab-police-character-certificate-online/">پنجاب پولیس کریکٹر سرٹیفیکیٹ گائیڈ</a>۔</p>',
        extra='<section class="service-module"><h2>بیرون ملک موجود افراد کے لیے</h2><p>اگر درخواست گزار بیرون ملک ہے تو اس کا کوئی خونی رشتہ دار اتھارٹی لیٹر کے ساتھ درخواست جمع کروا سکتا ہے۔ اتھارٹی لیٹر پر ایمبیسی کی مہر ہو یا دو معزز افراد کی تصدیق۔ لیٹر بھیجنے سے پہلے واٹس ایپ پر چیک کروا لیں تاکہ درخواست مسترد نہ ہو۔ تفصیل کے لیے دیکھیں: <a href="/ur/guides/punjab-police-character-certificate-online/">پنجاب پولیس کریکٹر سرٹیفیکیٹ گائیڈ</a>۔</p></section>',
        related=(R["character_guide"], R["gk"], R["contact"])),
    faqs=[
        ("کریکٹر سرٹیفیکیٹ کیسے بنوائیں؟ (Character certificate kaise banwaye)", "دستک ایپ میں Doorstep Delivery کے ساتھ بکنگ کریں یا ہماری واٹس ایپ ٹیم سے رابطہ کریں۔ شناختی کارڈ، پاسپورٹ اور لائیو تصویر چاہیے۔"),
        ("پولیس کریکٹر سرٹیفیکیٹ کی فیس کتنی ہے؟", "سرکاری فیس دستک سسٹم بناتا ہے اور ادائیگی سے پہلے آپ کے PSID چالان پر نظر آتی ہے۔ اس صفحے پر مقررہ فیس درج نہیں کیونکہ رقم بدل سکتی ہے۔"),
        ("کریکٹر سرٹیفیکیٹ کتنے دن میں ملتا ہے؟", "عموماً جمع ہونے کے بعد 3 سے 5 ورکنگ دن، اور بعض اوقات 24 گھنٹوں میں۔ حتمی وقت محکمے پر منحصر ہے۔ ہماری واٹس ایپ ٹیم اسٹیٹس اپ ڈیٹس دیتی رہتی ہے۔"),
        ("کیا اپلائی کرنے کے لیے ویزا اسٹیمپ ضروری ہے؟", "جی نہیں۔ اپلائی کرنے کے لیے پاسپورٹ پر ویزا اسٹیمپ ضروری نہیں۔ سفارت خانے ویزا لگانے سے پہلے کریکٹر سرٹیفیکیٹ مانگتے ہیں۔"),
        ("کریکٹر سرٹیفیکیٹ کتنے دن کارآمد رہتا ہے؟", "جاری ہونے کی تاریخ سے 180 دن، جیسا کہ سرٹیفیکیٹ پر لکھا ہوتا ہے۔ اس پر QR کوڈ بھی ہوتا ہے جسے پولیس خدمت مرکز کے سرکاری تصدیقی صفحے پر چیک کیا جا سکتا ہے۔ سفارت خانہ یا آجر طے کرتا ہے کہ وہ کتنا تازہ ہو۔"),
        ("کریکٹر سرٹیفیکیٹ اور جنرل پولیس ویریفکیشن میں کیا فرق ہے؟", "کریکٹر سرٹیفیکیٹ پاکستان سے باہر استعمال کے لیے ہے اور جنرل پولیس ویریفکیشن صرف پاکستان کے اندر۔ جس ادارے کو دستاویز چاہیے اس سے پوچھ لیں کہ اسے کون سی چاہیے۔"),
        ("کیا فیسیلیٹیٹر سرٹیفیکیٹ منظور کرتا ہے؟", "نہیں۔ فیسیلیٹیٹر صرف درخواست تیار اور جمع کرواتا ہے۔ تصدیق اور منظوری پنجاب پولیس کرتی ہے۔"),
        ("ادائیگی کیسے کروں؟", "فیس سرکاری سسٹم خود بناتا ہے۔ دستک ایپ میں ادائیگی کے طریقوں میں PSID (کسی بھی بینکنگ ایپ یا موبائل والٹ سے)، IBFT، JazzCash اور Easypaisa شامل ہیں۔ دستیاب طریقے سروس کے لحاظ سے مختلف ہو سکتے ہیں۔"),
        ("کیا بیانِ حلفی ضروری ہے؟", "نہیں۔ دستک ایپ پولیس کریکٹر سرٹیفیکیٹ کے لیے بیانِ حلفی نہیں مانگتی۔ ہمیشہ ایپ میں نظر آنے والی دستاویزات کی فہرست پر عمل کریں۔"),
        ("کیا یہ سرکاری ویب سائٹ ہے؟", "نہیں۔ یہ ایک رجسٹرڈ فیسیلیٹیٹر کی آزاد فیسیلیٹیشن سروس ہے۔ آپ ہمارے بارے میں صفحے پر میری تصدیق کر سکتے ہیں۔"),
        ("میری دستاویزات کا کیا ہوتا ہے؟", "آپ کے کاغذات کی کاپیاں کام مکمل ہونے کے بعد حذف کر دی جاتی ہیں۔ میں کبھی پاس ورڈ یا بینک کی تفصیلات نہیں مانگتا۔ OTP صرف آپ کی اپنی فعال درخواست کے دوران لیتا ہوں۔"),
    ]))

PAGES.append(dict(
    path="/services/transfer-of-motor-vehicle/", kind="service", en_title="Transfer of Motor Vehicle",
    title="گاڑی اور بائیک ٹرانسفر پنجاب: ملکیت کی منتقلی | دستک 90807",
    desc="پنجاب میں گاڑی یا موٹر سائیکل اپنے نام کروائیں۔ دستاویزات، طریقہ اور فیس کا اندازہ۔ نادرا بائیومیٹرک آپ خود مکمل کرتے ہیں۔ رجسٹرڈ فیسیلیٹیٹر، کوڈ 90807۔",
    h1="گاڑی اور موٹر سائیکل کی ملکیت کی منتقلی (ٹرانسفر)، پنجاب", og="/assets/vehicle-services-online-punjab-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("گاڑی کی ملکیت کی منتقلی", "/ur/services/transfer-of-motor-vehicle/")],
    body=service_body(
        "گاڑی کی ملکیت کی منتقلی",
        "پنجاب میں رجسٹرڈ گاڑی یا موٹر سائیکل کی ملکیت نئے مالک کے نام کروانے کے لیے گاڑی کا نمبر، خریدار کا اصل شناختی کارڈ اور گاڑی کی اصل فائل اور بُک یا کارڈ چاہیے۔ نادرا بائیومیٹرک تصدیق آپ خود Pak ID ایپ یا نادرا ای سہولت سے کرتے ہیں، کیونکہ دستک کے پاس بائیومیٹرک کی سہولت نہیں۔ سرکاری فیس گاڑی کی قسم کے مطابق PSID پر بنتی ہے، اور نیا رجسٹریشن کارڈ کوریئر سے آتا ہے۔ عموماً جمع ہونے کے بعد 3 سے 5 ورکنگ دن، اور بعض اوقات 24 گھنٹوں میں۔ حتمی وقت محکمے پر منحصر ہے۔",
        [("محکمہ", "ایکسائز، ٹیکسیشن اینڈ نارکوٹکس کنٹرول، پنجاب"), ("علاقہ", "پورا پنجاب (گھر پر وزٹ: گوجرخان اور راولپنڈی)"), ("وقت", "عموماً 3 سے 5 ورکنگ دن"), ("ڈیلیوری", "کوریئر کے ذریعے کارڈ")],
        ["گاڑی یا موٹر سائیکل کا رجسٹریشن نمبر", "خریدار کا اصل شناختی کارڈ (CNIC)", "گاڑی کی اصل فائل اور رجسٹریشن بُک یا اسمارٹ کارڈ",
         "نادرا بائیومیٹرک تصدیق، جو آپ خود کرتے ہیں (Pak ID ایپ یا نادرا ای سہولت)"],
        ["گاڑی کا نمبر اور کارڈ یا بُک کی تصویر واٹس ایپ پر بھیجیں تاکہ واجب الادا ٹوکن ٹیکس اور دیگر تفصیلات چیک ہو جائیں۔",
         "دستک ایپ میں بکنگ کریں (Doorstep Delivery) یا کال کریں۔",
         "فیسیلیٹیٹر درخواست جمع کرواتا ہے اور سرکاری PSID بنتا ہے۔",
         "PSID پر لکھی سرکاری فیس بینکنگ ایپ، جاز کیش یا ایزی پیسہ سے ادا کریں۔",
         "خریدار اور بیچنے والا نادرا بائیومیٹرک تصدیق خود کرتے ہیں (Pak ID ایپ یا ای سہولت)۔ یہ دفتر کوئی بائیومیٹرک سروس فراہم نہیں کرتا۔",
         "نیا رجسٹریشن کارڈ کوریئر سے آتا ہے؛ عموماً 3 سے 5 ورکنگ دن، حتمی وقت محکمے پر منحصر ہے۔"],
        [("سرکاری فیس", "گاڑی کی قسم اور انجن (سی سی) کے مطابق، PSID پر لکھی ہوتی ہے"), ("دستک فیسیلیٹیٹر چارجز", "Rs 950"),
         ("پلیٹ فارم چارجز", "Rs 19 (تربیتی مینول کے مطابق)"), ("فیس کا اندازہ", '<a href="/ur/calculators/">کار اور موٹر سائیکل فیس کیلکولیٹر</a> (صرف اندازہ)'),
         ("حتمی رقم", "آپ کے PSID پر لکھی ہوتی ہے")],
        ans=dict(docs="گاڑی یا موٹر سائیکل کی ملکیت کی منتقلی کے لیے گاڑی کا نمبر، خریدار کا شناختی کارڈ اور فائل کے ساتھ بُک یا کارڈ چاہیے۔ نادرا بائیومیٹرک آپ خود Pak ID ایپ یا نادرا ای سہولت سے کرتے ہیں، کیونکہ دستک کے پاس بائیومیٹرک کی سہولت نہیں۔ نیا کارڈ کوریئر سے آتا ہے۔", steps="پنجاب میں گاڑی یا بائیک کی ملکیت منتقل کروانے کے لیے سرکاری دستک سٹیزن ایپ کھولیں، یہ سروس منتخب کریں اور Doorstep Delivery چنیں۔ پھر Self یا On Behalf منتخب کریں، ہمارا فیسیلیٹیٹر کوڈ لکھیں، دستاویزات تیار رکھیں اور سرکاری سسٹم کی بنائی ہوئی فیس ادا کریں۔ میں واٹس ایپ پر اسٹیٹس بتاتا رہتا ہوں۔", fee="دستک گھر پر سہولت کے لیے 950 روپے کا بجٹ رکھیں، اس کے ساتھ سرکاری ایکسائز چالان بھی ادا ہوتا ہے۔ کل رقم گاڑی اور بقایا جات کے مطابق بدلتی ہے۔ اندازے کے لیے کار یا بائیک کیلکولیٹر دیکھیں، اور حتمی رقم ادائیگی سے پہلے دستک ایپ میں تصدیق کریں۔", book="گاڑی یا بائیک ٹرانسفر کی سرکاری دستک سٹیزن ایپ میں Doorstep Delivery منتخب کر کے، Self یا On Behalf چن کر اور ہمارا Facilitator Code لکھ کر بک کریں۔ آپ مجھے واٹس ایپ پر میسج یا کال بھی کر سکتے ہیں۔ Self Service میں Facilitator Code کا خانہ نہیں ہوتا، اس لیے ہمیشہ Doorstep Delivery چنیں۔"),
        fee_h2="گاڑی اور بائیک ٹرانسفر کی فیس کا اندازہ لگائیں",
        more='<p>مزید پڑھیں: <a href="/ur/guides/vehicle-transfer-token-tax-punjab/">گاڑی کی ملکیت کی منتقلی کی گائیڈ</a>۔</p>',
        extra='<section class="service-module"><h2>درخواست مسترد ہونے سے کیسے بچیں؟</h2><ul><li>گاڑی کا نمبر رجسٹریشن کے کاغذات سے بالکل ملتا ہو۔</li><li>خریدار کا شناختی کارڈ کارآمد اور واضح ہو۔</li><li>خریدار اور بیچنے والا دونوں بائیومیٹرک کے لیے دستیاب ہوں۔</li><li>پچھلا ٹوکن ٹیکس پہلے سے چیک کر لیں۔</li></ul></section>',
        related=(R["vehicle_guide"], R["token"], R["calc"], R["traffic"], R["safecity"])),
    faqs=[
        ("گاڑی کی ملکیت کی منتقلی کیسے کروائیں؟ (Gari transfer kaise karwayen)", "دستک ایپ میں Doorstep Delivery کے ساتھ بکنگ کریں یا ہماری واٹس ایپ ٹیم سے رابطہ کریں۔ گاڑی کا نمبر، خریدار کا شناختی کارڈ اور فائل اور بُک یا کارڈ تیار رکھیں۔"),
        ("پنجاب میں گاڑی کی ملکیت کی منتقلی کی فیس کتنی ہے؟", "سرکاری فیس گاڑی کی قسم کے مطابق مختلف ہوتی ہے اور PSID پر لکھی ہوتی ہے۔ اس کے ساتھ دستک فیسیلیٹیٹر چارجز 950 روپے ہیں۔ اندازے کے لیے فیس کیلکولیٹر دیکھیں۔"),
        ("موٹر سائیکل کی ملکیت کی منتقلی کیسے ہوتی ہے؟ (Bike transfer kaise karein)", "طریقہ گاڑی جیسا ہی ہے: بائیک کا نمبر، خریدار کا شناختی کارڈ، اصل فائل اور کارڈ، اور دونوں فریقوں کی بائیومیٹرک۔"),
        ("کیا بیچنے والے کی بائیومیٹرک ضروری ہے؟", "جی ہاں، خریدار اور بیچنے والے دونوں کی بائیومیٹرک تصدیق لازمی ہے۔ خریدار اور بیچنے والا نادرا بائیومیٹرک تصدیق خود کرتے ہیں (Pak ID ایپ یا ای سہولت)۔ یہ دفتر کوئی بائیومیٹرک سروس فراہم نہیں کرتا۔"),
        ("نیا کارڈ کتنے دن میں آتا ہے؟", "عموماً جمع ہونے کے بعد 3 سے 5 ورکنگ دن، اور بعض اوقات 24 گھنٹوں میں۔ حتمی وقت محکمے پر منحصر ہے۔ ہماری واٹس ایپ ٹیم اسٹیٹس اپ ڈیٹس دیتی رہتی ہے۔"),
        *TRUST_FAQS,
    ]))

PAGES.append(dict(
    path="/services/token-tax/", kind="service", en_title="Token Tax",
    title="ٹوکن ٹیکس پنجاب: آن لائن ادائیگی میں مدد | دستک 90807",
    desc="پنجاب میں ٹوکن ٹیکس رجسٹرڈ فیسیلیٹیٹر کے ذریعے آن لائن جمع کروائیں۔ صرف گاڑی کا نمبر چاہیے، PSID سے ادائیگی، کام موقع پر مکمل۔ کوڈ 90807۔",
    h1="ٹوکن ٹیکس، پنجاب: فیسیلیٹیٹر کے ساتھ آن لائن ادائیگی", og="/assets/vehicle-services-online-punjab-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("ٹوکن ٹیکس", "/ur/services/token-tax/")],
    body=service_body(
        "ٹوکن ٹیکس",
        "ٹوکن ٹیکس گاڑی کا سالانہ سرکاری ٹیکس ہے جو سڑک پر قانونی طور پر گاڑی چلانے کے لیے ضروری ہے۔ دستک سروس سے صرف گاڑی کے نمبر کے ساتھ ٹوکن ٹیکس جمع ہو جاتا ہے۔ رقم گاڑی کے ماڈل، سال اور سرکاری پالیسی کے مطابق PSID پر بنتی ہے، اور کام عام طور پر موقع پر مکمل ہو جاتا ہے۔",
        [("محکمہ", "ایکسائز، ٹیکسیشن اینڈ نارکوٹکس کنٹرول، پنجاب"), ("علاقہ", "پورا پنجاب"), ("وقت", "موقع پر"), ("ضرورت", "صرف گاڑی کا نمبر")],
        ["گاڑی یا موٹر سائیکل کا رجسٹریشن نمبر"],
        ["واٹس ایپ پر گاڑی کا نمبر بھیجیں یا دستک ایپ میں بکنگ کریں (Doorstep Delivery)۔",
         "فیسیلیٹیٹر سرکاری سسٹم سے واجب الادا ٹوکن ٹیکس چیک کر کے PSID بناتا ہے۔",
         "کمرشل گاڑیوں کے لیے 3، 6، 9 ماہ یا 1 سال کی مدت منتخب کریں۔",
         "PSID پر لکھی رقم بینکنگ ایپ، جاز کیش یا ایزی پیسہ سے ادا کریں۔",
         "ادائیگی کے بعد سروس موقع پر مکمل ہو جاتی ہے۔ رسید سنبھال کر رکھیں۔"],
        [],
        ans=dict(docs="ٹوکن ٹیکس کے لیے صرف گاڑی یا موٹر سائیکل کا رجسٹریشن نمبر چاہیے۔ سروس آپ کے لیے بنے PSID سے ادائیگی کے بعد اسی وقت مکمل ہو جاتی ہے۔ میں واٹس ایپ پر پہلے آپ کا گاڑی نمبر چیک کرتا ہوں۔ بکنگ کے وقت دستک ایپ میں موجودہ ضروریات دیکھ لیں۔", steps="پنجاب میں ٹوکن ٹیکس جمع کروانے کے لیے سرکاری دستک سٹیزن ایپ کھولیں، یہ سروس منتخب کریں اور Doorstep Delivery چنیں۔ پھر Self یا On Behalf منتخب کریں، ہمارا فیسیلیٹیٹر کوڈ لکھیں، دستاویزات تیار رکھیں اور سرکاری سسٹم کی بنائی ہوئی فیس ادا کریں۔ میں واٹس ایپ پر اسٹیٹس بتاتا رہتا ہوں۔", fee="ہمارا مفت کار اور موٹر سائیکل کیلکولیٹر استعمال کر کے ٹوکن ٹیکس کا فوری تخمینہ لیں اور PDF ڈاؤن لوڈ کریں۔ یہ صرف تخمینہ ہے۔ حتمی سرکاری فیس ادائیگی سے پہلے دستک سسٹم کے بنائے سرکاری PSID چالان پر نظر آتی ہے۔", book="ٹوکن ٹیکس ادائیگی کی بکنگ سرکاری دستک سٹیزن ایپ میں Doorstep Delivery منتخب کر کے، Self یا On Behalf چن کر اور ہمارا Facilitator Code لکھ کر کریں۔ آپ مجھے واٹس ایپ پر میسج یا کال بھی کر سکتے ہیں۔ Self Service میں Facilitator Code کا خانہ نہیں ہوتا، اس لیے ہمیشہ Doorstep Delivery چنیں۔"),
        fee_h2="ٹوکن ٹیکس کی فیس کا اندازہ لگائیں",
        more='<p>مزید پڑھیں: <a href="/ur/guides/punjab-token-tax-payment-and-penalty/">ٹوکن ٹیکس گائیڈ</a>۔</p>',
        related=(R["vehicle_guide"], R["transfer"], R["calc"], R["traffic"])),
    faqs=[
        ("ٹوکن ٹیکس آن لائن کیسے جمع کروائیں؟ (Token tax online kaise jama karein)", "ہماری واٹس ایپ ٹیم کو گاڑی کا نمبر بھیجیں یا دستک ایپ میں بکنگ کریں۔ PSID بنتا ہے اور آپ موبائل سے ادائیگی کر دیتے ہیں۔"),
        ("ٹوکن ٹیکس کتنا ہے؟", "رقم گاڑی کے ماڈل، سال اور سرکاری پالیسی کے مطابق ہوتی ہے اور PSID پر لکھی ہوتی ہے۔ حتمی رقم ہمیشہ آپ کے PSID چالان پر نظر آتی ہے، اور اندازے کے لیے ہمارا کار اور موٹر سائیکل کیلکولیٹر استعمال کریں۔"),
        ("ٹوکن ٹیکس کے لیے کیا چاہیے؟", "صرف گاڑی یا موٹر سائیکل کا رجسٹریشن نمبر۔"),
        ("کمرشل گاڑی کا ٹوکن ٹیکس کیسے ہوتا ہے؟", "کمرشل گاڑیوں کے لیے 3، 6، 9 ماہ یا 1 سال کی مدت منتخب کی جا سکتی ہے۔"),
        ("کیا گاڑی کی ملکیت کی منتقلی سے پہلے ٹوکن ٹیکس ضروری ہے؟", "منتقلی سے پہلے واجب الادا ٹوکن ٹیکس چیک کر لیں۔ ہم دونوں کام ساتھ کروا دیتے ہیں۔"),
        *TRUST_FAQS,
    ]))

PAGES.append(dict(
    path="/services/domicile-certificate/", kind="service", en_title="Domicile Certificate", areas=("Gujar Khan", "Rawalpindi"),
    title="ڈومیسائل سرٹیفیکیٹ گوجرخان اور راولپنڈی | دستک 90807",
    desc="گوجرخان اور راولپنڈی میں ڈومیسائل سرٹیفیکیٹ کی درخواست میں مدد لیں۔ دستاویزات، طریقہ اور گھر پر سہولت، رجسٹرڈ فیسیلیٹیٹر کے ذریعے۔ کوڈ 90807۔",
    h1="ڈومیسائل سرٹیفیکیٹ، گوجرخان اور راولپنڈی", og="/assets/domicile-civil-certificates-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("ڈومیسائل سرٹیفیکیٹ", "/ur/services/domicile-certificate/")],
    body=service_body(
        "ڈومیسائل سرٹیفیکیٹ",
        "گوجرخان یا راولپنڈی میں ڈومیسائل سرٹیفیکیٹ کے لیے دستک ایپ میں (ڈور اسٹیپ ڈیلیوری) فیسیلیٹیٹر کوڈ 90807 کے ساتھ بکنگ کریں یا Dastak 90807 کو واٹس ایپ کریں۔ فیسیلیٹیٹر آپ کی دستاویزات لیتا، درخواست جمع کرواتا اور تیار سرٹیفیکیٹ اسسٹنٹ کمشنر دفتر سے لا کر آپ تک پہنچاتا ہے۔",
        [("محکمہ", "بورڈ آف ریونیو، پنجاب"), ("علاقہ", "گوجرخان، راولپنڈی اور قریبی علاقے"), ("وقت", "عام طور پر 3 سے 5 کام کے دن"), ("ملتا کیسے ہے", "اسسٹنٹ کمشنر دفتر سے لے کر گھر پر")],
        ["درخواست فارم P-1 (تصدیق شدہ)", "درخواست گزار کی تازہ تصویر (تصدیق شدہ)", "درخواست گزار کا شناختی کارڈ یا ب فارم (اصل، کاپی اور تصدیق)",
         "والد، والدہ یا شوہر کا شناختی کارڈ (اصل، کاپی اور تصدیق)", "بیان حلفی (مقررہ اسٹامپ پیپر پر)", "تازہ ترین تعلیمی سرٹیفیکیٹ (تصدیق شدہ)",
         "یوٹیلیٹی بل (اصل، کاپی اور تصدیق)"],
        ["سروس اور علاقے کی تصدیق کے بعد واٹس ایپ پر اپنی دستاویزات کی تصاویر بھیجیں تاکہ کمی پہلے ہی پوری ہو جائے۔",
         "یقینی بنائیں کہ آپ کا موجودہ اور مستقل پتہ ایک ہی ضلع کا ہو۔ اگر کوئی پتہ دوسرے ضلع کا ہو تو اس ضلع کا این او سی ساتھ لگائیں۔",
         "مقررہ اسٹامپ پیپر پر بیان حلفی تیار کریں، یا یہ بھی دستک کے ذریعے بنوائیں۔",
         "دستک ایپ میں بکنگ کریں (Doorstep Delivery) یا کال کریں۔",
         "PSID چالان پر لکھی سرکاری فیس ادا کریں۔",
         "فیسیلیٹیٹر دستاویزات اسسٹنٹ کمشنر (تحصیل) دفتر میں جمع کرواتا ہے اور منظوری کے بعد ڈومیسائل آپ تک پہنچاتا ہے۔"],
        [("ڈومیسائل (دستک سروس)", "<b>کل Rs 1,200</b>، PSID کے ذریعے"), ("بیان حلفی (ای اسٹامپ)", "Rs 300 کا ای اسٹامپ الگ سے درکار ہے"),
         ("ای اسٹامپ دستک کے ذریعے", "کل Rs 1,250 (Rs 300 ای اسٹامپ + Rs 950 فیسیلیٹیٹر چارجز)"), ("وقت", "عموماً 3 سے 5 ورکنگ دن")],
        ans=dict(docs="ڈومیسائل سرٹیفیکیٹ کے لیے درخواست فارم P-1، تازہ تصویر، آپ کا شناختی کارڈ یا ب فارم، والد، والدہ یا شوہر کا شناختی کارڈ، مقررہ اسٹامپ پیپر پر بیان حلفی، تازہ تعلیمی سرٹیفیکیٹ اور یوٹیلیٹی بل چاہیے۔ تیار ڈومیسائل اسسٹنٹ کمشنر (تحصیل) دفتر سے لے کر آپ تک پہنچایا جاتا ہے۔", steps="گوجرخان میں ڈومیسائل سرٹیفیکیٹ کی درخواست دینے کے لیے سرکاری دستک سٹیزن ایپ کھولیں، یہ سروس منتخب کریں اور Doorstep Delivery چنیں۔ پھر Self یا On Behalf منتخب کریں، ہمارا فیسیلیٹیٹر کوڈ لکھیں، دستاویزات تیار رکھیں اور سرکاری سسٹم کی بنائی ہوئی فیس ادا کریں۔ میں واٹس ایپ پر اسٹیٹس بتاتا رہتا ہوں۔", fee="ڈومیسائل سرٹیفیکیٹ کی حتمی سرکاری فیس حکومتی دستک سسٹم بناتا ہے اور ادائیگی سے پہلے آپ کے PSID چالان پر نظر آتی ہے۔ اس صفحے پر مقررہ فیس درج نہیں کیونکہ رقم بدل سکتی ہے۔ ایپ میں PSID کی رقم دیکھیں، اور شک ہو تو مجھ سے واٹس ایپ پر پوچھ لیں۔", book="ڈومیسائل سرٹیفیکیٹ کی سرکاری دستک سٹیزن ایپ میں Doorstep Delivery منتخب کر کے، Self یا On Behalf چن کر اور ہمارا Facilitator Code لکھ کر بک کریں۔ آپ مجھے واٹس ایپ پر میسج یا کال بھی کر سکتے ہیں۔ Self Service میں Facilitator Code کا خانہ نہیں ہوتا، اس لیے ہمیشہ Doorstep Delivery چنیں۔"),
        more='<p>مزید پڑھیں: <a href="/ur/guides/domicile-stamp-paper-gujar-khan-rawalpindi/">ڈومیسائل کے لیے اسٹامپ پیپر کی گائیڈ</a>۔</p>',
        extra='<section class="service-module"><h2>ڈومیسائل میں تاخیر کن وجوہات سے ہو سکتی ہے؟</h2><p>ڈومیسائل سرٹیفکیٹ کی درخواست محکمے کی منظوری سے مکمل ہوتی ہے، اس لیے حتمی وقت محکمے پر منحصر ہے۔ یہ وجوہات بھی تاخیر کا سبب بن سکتی ہیں:</p><ul class="docs"><li>فارم پی ون یا بیانِ حلفی نامکمل ہو۔</li><li>شناختی کارڈ یا ب فارم کی میعاد ختم ہو چکی ہو۔</li><li>تعلیمی سند یا یوٹیلٹی بل کا تعلق درخواست گزار سے ثابت نہ ہو۔</li><li>شناختی کارڈ پر عارضی (موجودہ) اور مستقل پتہ الگ الگ اضلاع کے ہوں اور دوسرے ضلع کا این او سی ساتھ نہ لگا ہو۔</li></ul></section><section class="service-module"><h2>ڈومیسائل کی دیگر خدمات</h2><p>ہم ڈومیسائل سے متعلق یہ کام بھی کرواتے ہیں:</p><ul><li><a href="/ur/services/duplicate-domicile/">ڈپلیکیٹ ڈومیسائل</a>: ڈومیسائل گم یا خراب ہو جائے تو نیا ڈپلیکیٹ</li><li><a href="/ur/services/modification-domicile/">ڈومیسائل میں ترمیم</a>: ڈومیسائل میں غلطی کی درستی</li><li><a href="/ur/services/noc-for-domicile-transfer/">ڈومیسائل منتقلی کا این او سی</a>: ڈومیسائل دوسرے ضلع منتقل کرنے کے لیے</li></ul></section>',
        related=(R["gk"], R["contact"])),
    faqs=[
        ("ڈومیسائل کیسے بنوائیں؟ (Domicile kaise banaye)", "دستک ایپ میں Doorstep Delivery کے ساتھ بکنگ کریں یا ہماری واٹس ایپ ٹیم سے رابطہ کریں۔ اوپر دی گئی دستاویزات تیار رکھیں۔ فیسیلیٹیٹر انہیں تحصیل دفتر میں جمع کرواتا ہے۔"),
        ("ڈومیسائل کی فیس کتنی ہے؟", "سرکاری فیس دستک سسٹم بناتا ہے اور ادائیگی سے پہلے آپ کے PSID چالان پر نظر آتی ہے۔ بیان حلفی مقررہ اسٹامپ پیپر پر چاہیے۔ اس صفحے پر مقررہ فیس درج نہیں کیونکہ رقم بدل سکتی ہے۔"),
        ("کیا ای اسٹامپ بھی آپ بنوا دیتے ہیں؟", "جی ہاں۔ ای اسٹامپ دستک کی الگ سروس ہے اور اس کی حتمی رقم ادائیگی سے پہلے بتا دی جاتی ہے۔"),
        ("ڈومیسائل کتنے دن میں بنتا ہے؟", "عموماً جمع ہونے کے بعد 3 سے 5 ورکنگ دن، اور بعض اوقات 24 گھنٹوں میں۔ حتمی وقت محکمے پر منحصر ہے۔ ہماری واٹس ایپ ٹیم اسٹیٹس اپ ڈیٹس دیتی رہتی ہے۔"),
        ("کیا دوسرے ضلع کا پتہ چل سکتا ہے؟", "جی ہاں، اگر دوسرے ضلع کا این او سی ساتھ لگایا جائے۔ درخواست گزار، والد یا سرپرست کا عارضی یا مستقل پتہ دوسرے ضلع کا ہو تو اس ضلع سے این او سی لے کر دیں۔"),
        ("Domicile kahan jama hota hai?", "دستاویزات متعلقہ تحصیل یعنی اسسٹنٹ کمشنر دفتر میں جمع ہوتی ہیں۔ یہ کام فیسیلیٹیٹر خود کرتا ہے۔"),
        *TRUST_FAQS,
    ]))

# ================================================================ GUIDES
_RN = "/ur/guides/punjab-driving-license-renewal-online/"
_RN_X = 'target="_blank" rel="noopener noreferrer"'
_RN_CALC = "/ur/calculators/tools/punjab-driving-license-fee-calculator"
_RN_WA = "https://wa.me/923455583530?text=Assalam%20o%20Alaikum.%20Mujhe%20Facilitator%20Code%2090807%20ke%20sath%20Punjab%20driving%20license%20renew%20karwana%20hai."
_RN_HERO_ALT = "پنجاب ڈرائیونگ لائسنس کی آن لائن تجدید کی گائیڈ کا بینر، دستک آن لائن ڈاکومنٹ فیسیلیٹیشن (رجسٹرڈ فیسیلیٹیٹر کوڈ 90807)، پنجاب، پاکستان"
_RN_CTA_TOP = (f'<div class="card quick guide-cta"><b>لائسنس کی تجدید کی درخواست چیک کروا کر جمع کروانا چاہتے ہیں؟</b><p>رجسٹرڈ فیسیلیٹیٹر کوڈ {CODE} کے ساتھ بک کریں: واٹس ایپ پر دستاویزات کی مفت جانچ، یا پہلے تجدید کی فیس کا اندازہ لگائیں۔</p>'
               f'<div class="row"><a class="btn g" data-ga-event="guide_whatsapp_click" href="{_RN_WA}">واٹس ایپ {PHONE}</a><a class="btn o" data-ga-event="guide_calculator_click" href="{_RN_CALC}">ڈرائیونگ لائسنس فیس کیلکولیٹر</a></div></div>')
_RN_CTA_MID = (f'<div class="card quick guide-cta"><b>درخواست واپس نہ آئے: جمع کروانے سے پہلے رجسٹرڈ فیسیلیٹیٹر سے فائل چیک کروائیں</b><p>مریم کی دستک کے رجسٹرڈ فیسیلیٹیٹر <b>محمد عثمان (کوڈ {CODE})</b> جمع کروانے سے پہلے آپ کا شناختی کارڈ، تصویر، پرانا لائسنس اور میڈیکل سرٹیفیکیٹ چیک کرتے ہیں، تاکہ چھوٹی سی غلطی پر تجدید کی درخواست واپس نہ آئے۔</p>'
               f'<div class="row"><a class="btn g" data-ga-event="guide_whatsapp_click" href="{_RN_WA}">واٹس ایپ پر پوچھیں</a><a class="btn o" data-ga-event="guide_calculator_click" href="{_RN_CALC}">تجدید کی فیس کا اندازہ لگائیں</a></div></div>')
_RN_IMG_DOCS = ('<figure class="guide-figure"><img src="/assets/driving-license-renewal-documents-punjab-dastak-90807.webp" width="1200" height="670" loading="lazy" decoding="async" '
                'alt="پنجاب ڈرائیونگ لائسنس کی تجدید کی دستاویزات میز پر: شناختی کارڈ، پرانا لائسنس، سفید بیک گراؤنڈ والی تصویر اور میڈیکل سرٹیفیکیٹ"></figure>')
_RN_IMG_STEPS = ('<figure class="guide-figure"><img src="/assets/punjab-driving-license-renewal-steps-dastak-90807.webp" width="1600" height="893" loading="lazy" decoding="async" '
                 'alt="دستک ایپ میں پنجاب ڈرائیونگ لائسنس آن لائن رینیو کرنے کے مراحل: تجدید چنیں، ڈور اسٹیپ ڈیلیوری منتخب کریں، فیسیلیٹیٹر کوڈ لکھیں، دستاویزات اپ لوڈ کر کے PSID ادا کریں"></figure>')


def _rn_top(b):
    k = '</div>\n<nav class="guide-contents'
    assert b.count(k) == 1
    return b.replace(k, '</div>' + _RN_CTA_TOP + '\n<nav class="guide-contents', 1)


PAGES.append(dict(
    path="/guides/punjab-driving-license-renewal-online/", kind="guide", main_class="service-detail page-shell", en_title="Punjab Driving License Renewal Online",
    faq_h2="پنجاب ڈرائیونگ لائسنس کی تجدید: اکثر پوچھے جانے والے سوالات", date="2026-11-30", css=["/assets/guide-extras.css?v=4"],
    meta="اپ ڈیٹ: 26 دسمبر 2026 · تحریر: محمد عثمان، رجسٹرڈ فیسیلیٹیٹر",
    title="پنجاب ڈرائیونگ لائسنس کی آن لائن تجدید: دستاویزات اور طریقہ",
    desc="پنجاب میں ڈرائیونگ لائسنس آن لائن رینیو کرنے کا طریقہ: درکار دستاویزات، میڈیکل سرٹیفیکیٹ کب چاہیے، 1 سے 5 سال کی مدت، ختم شدہ اور گمشدہ لائسنس، اور ٹریکنگ۔",
    h1="پنجاب ڈرائیونگ لائسنس کی آن لائن تجدید: طریقہ اور دستاویزات", eyebrow='<p class="eyebrow">پنجاب ڈرائیونگ لائسنس گائیڈ</p>',
    og="/assets/punjab-driving-license-renewal-guide-dastak-90807-v2-og.jpg?v=2", og_alt=_RN_HERO_ALT,
    crumbs=[("گائیڈز", "/ur/guides/"), ("لائسنس کی تجدید گائیڈ", _RN)],
    body=_rn_top(guide_body(
        "پنجاب کا ڈرائیونگ لائسنس سرکاری دستک ایپ سے آن لائن رینیو ہوتا ہے: ڈرائیونگ لائسنس کی تجدید چنیں، ڈور اسٹیپ ڈیلیوری یا سیلف سروس منتخب کریں، "
        "اصل شناختی کارڈ، سفید بیک گراؤنڈ والی لائیو تصویر اور پرانا لائسنس اپ لوڈ کریں۔ عمر 50 سال یا اس سے زیادہ ہو یا کمرشل لائسنس ہو تو میڈیکل سرٹیفیکیٹ بھی لگائیں۔ "
        "1 سے 5 سال کی مدت چنیں، PSID ادا کریں، اور نیا کارڈ کوریئر سے گھر آ جاتا ہے۔ عام تجدید کے لیے لائسنسنگ سینٹر جانے کی ضرورت نہیں۔",
        [
            ("پنجاب میں ڈرائیونگ لائسنس آن لائن کون رینیو کروا سکتا ہے؟",
             "<p class=\"answer-block\">پنجاب سے جاری ہونے والا ڈرائیونگ لائسنس رکھنے والا ہر شہری سرکاری دستک ایپ سے <b>پنجاب ڈرائیونگ لائسنس کی آن لائن تجدید</b> کروا سکتا ہے، چاہے لائسنس کی مدت ختم ہونے والی ہو یا ختم ہو چکی ہو۔ پنجاب کے کسی بھی ضلع کا کار، موٹر سائیکل یا کمرشل لائسنس سینٹر جائے بغیر رینیو ہوتا ہے۔</p>"
             f"<p>یہ سروس حکومتِ پنجاب کے <b>مریم کی دستک</b> پروگرام کا حصہ ہے اور سرکاری <a href=\"https://dastak.punjab.gov.pk/\" {_RN_X}>دستک پورٹل</a> اور <a href=\"https://dlims.punjab.gov.pk/\" {_RN_X}>پنجاب DLIMS</a> کے ذریعے چلتی ہے۔ درخواست فون سے دی جاتی ہے، سرکاری فیس PSID سے ادا ہوتی ہے اور نیا کارڈ کوریئر سے آپ کے پتے پر آتا ہے۔</p>"
             f"<p>لرنر پرمٹ اس طریقے سے رینیو نہیں ہوتا، اس کا الگ طریقہ ہماری <a href=\"{R['learner_guide'][0]}\">لرنر لائسنس گائیڈ</a> میں ہے۔ پنجاب سے باہر جاری ہونے والے لائسنس پنجاب کے سسٹم سے رینیو نہیں ہوتے۔</p>"
             "<p>بہت سے شہری ہم سے تب رابطہ کرتے ہیں جب لائسنس کی مدت ختم ہو چکی ہوتی ہے۔ مدت ختم ہونے سے چند ہفتے پہلے تجدید کروانے سے لیٹ جرمانہ بھی بچتا ہے اور ختم شدہ لائسنس پر گاڑی چلانے کا خطرہ بھی نہیں رہتا۔</p>"),
            ("پنجاب میں ڈرائیونگ لائسنس کی تجدید کے لیے دستاویزات",
             "<p class=\"answer-block\">پنجاب میں ڈرائیونگ لائسنس کی تجدید کے لیے اصل شناختی کارڈ، سفید بیک گراؤنڈ والی لائیو تصویر اور پرانا ڈرائیونگ لائسنس چاہیے۔ عمر 50 سال یا اس سے زیادہ ہو یا کمرشل لائسنس ہو تو میڈیکل سرٹیفیکیٹ بھی لازمی ہے۔ لائسنس گم ہو گیا ہو تو اصل ایف آئی آر یا گمشدگی رپورٹ لگائیں۔</p>"
             "<h3>تجدید کی دستاویزات کی فہرست</h3><ul class=\"checklist\">"
             "<li><b>اصل شناختی کارڈ:</b> دونوں طرف کی صاف اسکین، فوٹو کاپی کی فوٹو کاپی نہیں۔</li>"
             "<li><b>لائیو تصویر:</b> سادہ سفید بیک گراؤنڈ پر، چہرہ صاف نظر آئے، ٹوپی یا کالا چشمہ نہ ہو۔</li>"
             "<li><b>پرانا ڈرائیونگ لائسنس:</b> دونوں طرف، تاکہ لائسنس نمبر اور کیٹیگریز پڑھی جا سکیں۔</li>"
             "<li><b>میڈیکل سرٹیفیکیٹ:</b> اگر عمر <b>50 سال یا اس سے زیادہ</b> ہو یا <b>کمرشل لائسنس</b> (LTV، HTV، PSV) رینیو کروانا ہو۔</li>"
             "<li><b>اصل <a href=\"/ur/services/copy-of-fir/\">ایف آئی آر</a> یا <a href=\"/ur/services/loss-report/\">گمشدگی رپورٹ</a>:</b> صرف اس صورت میں جب اصل لائسنس گم یا چوری ہو گیا ہو۔</li></ul>"
             + _RN_IMG_DOCS +
             "<p>درخواست واپس آنے کی ایک عام وجہ تصویر ہوتی ہے۔ اندھیرے کمرے یا رنگین دیوار کے سامنے لی گئی سیلفی اکثر مسترد ہو جاتی ہے، اس لیے دن کی روشنی میں سفید دیوار کے سامنے تصویر لیں۔</p>"
             "<p>کمرشل لائسنس والا اصول بھی اکثر لوگ بھول جاتے ہیں۔ LTV لائسنس والے 35 سال کے ڈرائیور کو بھی میڈیکل سرٹیفیکیٹ لگانا ہوتا ہے، چاہے عمر کی شرط اس پر لاگو نہ ہو۔</p>"),
            ("پنجاب میں ڈرائیونگ لائسنس آن لائن رینیو کرنے کا طریقہ",
             "<p class=\"answer-block\">پنجاب میں ڈرائیونگ لائسنس آن لائن رینیو کرنے کے لیے سرکاری دستک ایپ کھولیں، ڈرائیونگ لائسنس کی تجدید چنیں، ڈور اسٹیپ ڈیلیوری منتخب کر کے فیسیلیٹیٹر کا کوڈ لکھیں۔ پھر شناختی کارڈ، تصویر، پرانا لائسنس اور میڈیکل سرٹیفیکیٹ اپ لوڈ کریں، PSID ادا کریں اور محکمے کی منظوری کا انتظار کریں۔</p>"
             "<ol><li><b>سرکاری دستک ایپ کھولیں</b> (مریم کی دستک) اور موبائل نمبر سے سائن ان کریں۔</li>"
             "<li><b>سروس چنیں:</b> لائسنس کی سروسز میں سے ڈرائیونگ لائسنس کی تجدید منتخب کریں۔</li>"
             "<li><b>ڈور اسٹیپ ڈیلیوری منتخب کریں:</b> اس راستے پر رجسٹرڈ فیسیلیٹیٹر آپ کی فائل چیک کرتا ہے۔</li>"
             f"<li><b>خود یا کسی کی طرف سے چنیں،</b> پھر فیسیلیٹیٹر کوڈ لکھیں۔ یہ مرحلہ ہماری <a href=\"/ur/guides/what-is-maryam-ki-dastak-facilitator-code/\">فیسیلیٹیٹر کوڈ گائیڈ</a> میں تفصیل سے ہے۔</li>"
             "<li><b>تجدید کی مدت چنیں:</b> 1، 2، 3، 4 یا 5 سال۔</li>"
             "<li><b>دستاویزات اپ لوڈ کریں</b> جو اوپر کی فہرست میں ہیں۔</li>"
             "<li><b>PSID ادا کریں</b> جو سسٹم بناتا ہے، بینکنگ ایپ، جاز کیش یا ایزی پیسہ سے، اور رسید سنبھال کر رکھیں۔ <a href=\"/ur/guides/how-to-pay-psid-punjab/\">PSID ادا کرنے کا طریقہ</a> دیکھیں۔</li>"
             "<li><b>کارڈ وصول کریں:</b> منظوری کے بعد نیا لائسنس پرنٹ ہو کر کوریئر سے آپ کے پتے پر آتا ہے۔</li></ol>"
             + _RN_IMG_STEPS +
             "<p>آپ <b>سیلف سروس</b> چن کر کوڈ کے بغیر ہر مرحلہ خود بھی کر سکتے ہیں۔ ڈور اسٹیپ ڈیلیوری ان لوگوں کے لیے بہتر ہے جو جمع کروانے سے پہلے دستاویزات چیک کروانا چاہتے ہیں یا والدین کے لیے درخواست دے رہے ہیں۔</p>"
             + _RN_CTA_MID),
            ("DLIMS، دستک ایپ یا فیسیلیٹیٹر: تجدید کس طریقے سے کریں؟",
             "<p class=\"answer-block\">پنجاب ڈرائیونگ لائسنس کی آن لائن تجدید سرکاری دستک ایپ سے جمع ہوتی ہے، جس نے تجدید کے پرانے DLIMS فارم کی جگہ مکمل طور پر لے لی ہے۔ آپ سیلف سروس سے خود درخواست دیں یا ڈور اسٹیپ ڈیلیوری چن کر رجسٹرڈ فیسیلیٹیٹر سے مدد لیں۔ DLIMS ویب سائٹ لائسنس ٹریک اور تصدیق کرنے کے لیے ہے۔</p><div class=\"table-wrap\"><table><caption>پنجاب ڈرائیونگ لائسنس کی تجدید کے طریقے</caption><thead><tr><th scope=\"col\">آپ کی ضرورت</th><th scope=\"col\">کہاں جائیں</th><th scope=\"col\">کیا ہوتا ہے</th></tr></thead><tbody><tr><td>آپ خود درخواست دے سکتے ہیں</td><td>دستک ایپ، سیلف سروس</td><td>آپ دستاویزات اپ لوڈ کر کے PSID ادا کرتے ہیں</td></tr><tr><td>آپ کو مدد چاہیے</td><td>دستک ایپ، ڈور اسٹیپ ڈیلیوری</td><td>فیسیلیٹیٹر درخواست چیک کر کے جمع کرواتا ہے؛ فیسیلیٹیٹر چارج لاگو ہوتا ہے</td></tr><tr><td>درخواست دے چکے ہیں</td><td>DLIMS ویب سائٹ</td><td>اسٹیٹس ٹریک کریں اور ای لائسنس حاصل کریں</td></tr><tr><td>لائسنس کو ختم ہوئے 5 سال یا زیادہ</td><td>پولیس خدمت مرکز، ای خدمت مرکز یا ٹریفک لائسنسنگ آفس</td><td>خود جانا ہوتا ہے</td></tr></tbody></table></div>"),
            ("پنجاب میں ڈرائیونگ لائسنس کی تجدید کی فیس: 1 سے 5 سال",
             "<p class=\"answer-block\">پنجاب میں ڈرائیونگ لائسنس کی تجدید کی فیس تین چیزوں پر منحصر ہے: آپ کی چنی ہوئی مدت (1 سے 5 سال)، کارڈ پر موجود لائسنس کی کیٹیگریز، اور لائسنس ختم ہو چکا ہو تو لیٹ جرمانہ۔ حتمی سرکاری رقم سرکاری دستک سسٹم کے بنائے گئے PSID پر لکھی ہوتی ہے۔</p>"
             f"<p>فیس کے نوٹیفکیشن بدلتے رہتے ہیں اور سوشل میڈیا پر شیئر ہونے والی فیس کی فہرستیں اکثر پرانی ہوتی ہیں۔ اس لیے ہم مستقل فہرست کے بجائے <a href=\"{_RN_CALC}\">پنجاب ڈرائیونگ لائسنس فیس کیلکولیٹر</a> رکھتے ہیں، جو سرکاری 1 سے 5 سال کے اصولوں پر بنا ہے اور فیس کی تفصیل PDF میں بھی دیتا ہے۔</p>"
             "<h3>تجدید کی فیس کن چیزوں سے بدلتی ہے</h3><ul>"
             "<li><b>تجدید کی مدت:</b> زیادہ مدت پر کل رقم زیادہ بنتی ہے، مگر جلد دوبارہ تجدید نہیں کروانی پڑتی۔</li>"
             "<li><b>لائسنس کی کیٹیگریز:</b> کار اور موٹر سائیکل دونوں والے کارڈ کی فیس ایک کیٹیگری سے زیادہ ہوتی ہے۔</li>"
             "<li><b>لیٹ تجدید:</b> ختم شدہ لائسنس پر جتنا عرصہ گزرا ہو اس کا جرمانہ لگتا ہے۔</li></ul>"
             "<p>سرکاری رقم صرف PSID سے ادا کریں۔ کوئی بھی اصل فیسیلیٹیٹر تجدید کی فیس کسی ذاتی اکاؤنٹ یا والٹ میں نہیں منگواتا۔</p>"),
            ("لاہور، راولپنڈی یا پنجاب کے کسی بھی شہر سے لائسنس رینیو کریں",
             "<p class=\"answer-block\">پنجاب ڈرائیونگ لائسنس کی آن لائن تجدید لاہور، راولپنڈی، فیصل آباد، ملتان، گوجرخان اور پنجاب کے ہر ضلع میں ایک ہی طریقے سے ہوتی ہے۔ دستک ایپ اور DLIMS پورے صوبے کے لیے ہیں، اس لیے دستاویزات اپ لوڈ اور PSID ادا کریں، نیا کارڈ کوریئر سے آ جاتا ہے۔</p>"
             "<p>جو لوگ <b>لاہور میں ڈرائیونگ لائسنس کی تجدید</b> یا <b>راولپنڈی ڈرائیونگ لائسنس رینیول آن لائن</b> تلاش کرتے ہیں وہ اکثر سمجھتے ہیں کہ لائسنسنگ سینٹر جانا پڑے گا۔ پنجاب کے لائسنس کی عام تجدید کے لیے اب یہ چکر ضروری نہیں۔</p>"
             "<div class=\"table-wrap\"><table><caption>آن لائن تجدید اور لائسنسنگ سینٹر کا موازنہ</caption><thead><tr><th scope=\"col\">نکتہ</th><th scope=\"col\">دستک ایپ سے آن لائن</th><th scope=\"col\">لائسنسنگ سینٹر جا کر</th></tr></thead><tbody>"
             "<tr><td>درخواست کہاں سے</td><td>گھر سے، اپنے فون پر</td><td>ضلعی لائسنسنگ سینٹر میں</td></tr>"
             "<tr><td>قطار</td><td>کوئی نہیں</td><td>سینٹر اور دن پر منحصر</td></tr>"
             "<tr><td>فیس کی ادائیگی</td><td>بینکنگ ایپ، جاز کیش یا ایزی پیسہ سے PSID</td><td>PSID یا جیسے سینٹر بتائے</td></tr>"
             "<tr><td>کارڈ کی ترسیل</td><td>کوریئر سے آپ کے پتے پر</td><td>جیسے سینٹر بتائے</td></tr>"
             "<tr><td>کس کے لیے بہتر</td><td>پنجاب کے لائسنس کی عام تجدید</td><td>بہت پرانے ختم شدہ لائسنس اور خاص کیس</td></tr></tbody></table></div>"
             f"<p>ہمارا دفتر گوجرخان میں ہے اور ہم گوجرخان اور راولپنڈی میں گھر پر بھی مدد کرتے ہیں۔ پنجاب کے دوسرے شہروں کے شہری یہی سروس مکمل آن لائن بک کرتے ہیں۔ بکنگ کی تفصیل ہمارے <a href=\"{R['renew'][0]}\">ڈرائیونگ لائسنس کی تجدید</a> کے صفحے پر ہے۔</p>"),
            ("پنجاب میں ختم شدہ ڈرائیونگ لائسنس: لیٹ تجدید کا طریقہ",
             "<p class=\"answer-block\">پنجاب میں ختم شدہ ڈرائیونگ لائسنس عام طور پر آن لائن رینیو ہو جاتا ہے، مگر جتنا عرصہ لائسنس ختم رہا اس کا لیٹ جرمانہ لگتا ہے۔ جس لائسنس کو ختم ہوئے پانچ سال یا اس سے زیادہ ہو گئے ہوں وہ آن لائن یا بیرون ملک سے رینیو نہیں ہوتا، اور لائسنس ہولڈر کو پنجاب میں پولیس خدمت مرکز، ای خدمت مرکز یا کسی بھی ٹریفک لائسنسنگ آفس میں خود جانا پڑتا ہے۔</p>"
             f"<p>ختم شدہ لائسنس پر گاڑی چلانے سے ٹریفک چالان ہو سکتا ہے، اس لیے تاریخ دیکھتے ہی تجدید شروع کریں۔ جتنی دیر ہو، PSID میں لیٹ جرمانہ اتنا زیادہ ہوتا ہے۔ ہمارا <a href=\"{_RN_CALC}\">فیس کیلکولیٹر</a> مدت ختم ہونے کی تاریخ کے حساب سے جرمانہ بھی شامل کرتا ہے۔</p>"
             f"<p><b>اوورسیز پاکستانیوں</b> کے لیے اسی سرکاری سسٹم سے بیرون ملک بیٹھے تجدید ممکن ہے، جس میں غیر ملکی موبائل نمبر اور میڈیکل سرٹیفیکیٹ جیسی باتیں شامل ہیں۔ یہ مراحل ہماری <a href=\"{R['abroad_guide'][0]}\">بیرون ملک سے لائسنس کی تجدید</a> والی گائیڈ میں ہیں۔</p>"
             "<p>اگر لائسنس کو ختم ہوئے کئی سال ہو گئے ہیں تو کوئی بھی ادائیگی کرنے سے پہلے ہمیں پیغام بھیجیں۔ ہم چیک کرتے ہیں کہ آپ کے کیس میں آن لائن تجدید ممکن ہے یا سینٹر جانا ہو گا، تاکہ ایسی درخواست کا PSID ادا نہ ہو جو آگے نہ بڑھ سکے۔</p>"),
            ("لائسنس گم ہو گیا اور مدت ختم ہونے والی ہے: تجدید یا ڈپلیکیٹ؟",
             "<p class=\"answer-block\">اگر پنجاب کا ڈرائیونگ لائسنس مدت ختم ہونے سے پہلے آخری سال میں گم یا چوری ہو جائے تو ڈپلیکیٹ کے بجائے تجدید کی درخواست دیں، اور ساتھ اصل ایف آئی آر یا گمشدگی رپورٹ لگائیں۔ اگر مدت ختم ہونے میں ایک سال سے زیادہ باقی ہو تو عام طور پر ڈپلیکیٹ لائسنس ہی درست سروس ہے۔</p>"
             "<p>اس اصول سے دو بار فیس دینے سے بچت ہوتی ہے۔ چند مہینوں میں ختم ہونے والے لائسنس کا ڈپلیکیٹ بنوایا جائے تو فوراً دوبارہ تجدید کروانی پڑتی ہے، جبکہ تجدید ایک ہی درخواست میں گمشدہ کارڈ کی جگہ نیا کارڈ بھی دیتی ہے اور مدت بھی بڑھا دیتی ہے۔</p>"
             "<ul><li><b>گم ہو گیا، ایک سال سے کم مدت باقی:</b> تجدید کی درخواست دیں اور اصل ایف آئی آر یا گمشدگی رپورٹ لگائیں۔</li>"
             "<li><b>گم ہو گیا، ایک سال سے زیادہ مدت باقی:</b> <a href=\"/ur/services/duplicate-driving-license/\">ڈپلیکیٹ ڈرائیونگ لائسنس</a> کی درخواست دیں۔</li></ul>"
             "<p>گمشدہ لائسنس کی گمشدگی رپورٹ بھی دستک سسٹم سے آن لائن بنتی ہے، اس کے لیے تھانے جانے کی ضرورت نہیں۔</p>"),
            ("رینیو شدہ لائسنس ٹریک کریں اور ای لائسنس ڈاؤن لوڈ کریں",
             "<p class=\"answer-block\">پنجاب میں ڈرائیونگ لائسنس کی تجدید منظور ہونے کے بعد سرکاری DLIMS ویب سائٹ پر شناختی کارڈ نمبر سے اسٹیٹس دیکھیں۔ کارڈ روانہ ہونے پر ٹریکنگ نمبر سے کوریئر کی ترسیل دیکھیں، اور کارڈ آنے تک دکھانے کے لیے DLIMS سے ڈیجیٹل ای لائسنس ڈاؤن لوڈ کر لیں۔</p>"
             "<aside class=\"card guide-track-box\" aria-labelledby=\"track-box-title\"><h3 id=\"track-box-title\">اسٹیٹس ٹریکنگ + ای لائسنس (DLIMS)</h3><ul>"
             f"<li><b>درخواست ٹریک کریں:</b> <a href=\"https://dlims.punjab.gov.pk/track\" {_RN_X}>DLIMS ٹریکنگ صفحے</a> پر تجدید کا اسٹیٹس دیکھیں۔ مکمل طریقہ ہماری <a href=\"{R['track'][0]}\">لائسنس ٹریکنگ گائیڈ</a> میں ہے۔</li>"
             f"<li><b>لائسنس کی تصدیق:</b> <a href=\"https://dlims.punjab.gov.pk/verify\" {_RN_X}>DLIMS Verify</a> پر اپنا نیا ریکارڈ چیک کریں۔</li>"
             f"<li><b>ای لائسنس:</b> ہماری <a href=\"{R['elicense_guide'][0]}\">پنجاب ای لائسنس ڈاؤن لوڈ گائیڈ</a> سے ڈیجیٹل لائسنس فون میں محفوظ کریں۔</li>"
             "<li><b>محکمے کا وقت:</b> منظوری کا وقت لائسنسنگ محکمہ طے کرتا ہے۔ ہم بغیر تاخیر درخواست جمع کرواتے ہیں اور آپ کو اپ ڈیٹ دیتے رہتے ہیں۔</li></ul></aside>"
             "<p>تجدید کے بعد بیرون ملک جانا ہے؟ انٹرنیشنل ڈرائیونگ پرمٹ درست پنجاب لائسنس کے مطابق ہونا چاہیے، اس لیے نیا کارڈ آنے کے بعد ہماری <a href=\"/ur/services/renewal-international-driving-license/\">انٹرنیشنل ڈرائیونگ پرمٹ کی تجدید</a> سروس دیکھیں۔</p>"),
        ],
        hero=("/assets/punjab-driving-license-renewal-guide-dastak-90807-v2.webp", _RN_HERO_ALT),
        related=(R["renew"], R["abroad_guide"], R["track"], R["elicense_guide"], R["valid_guide"], R["dup_guide"], ("/ur/services/duplicate-driving-license/", "ڈپلیکیٹ ڈرائیونگ لائسنس", "گم یا خراب لائسنس کی جگہ نیا کارڈ"), R["calc"]),
        sources=(("https://dastak.punjab.gov.pk/", "سرکاری دستک پورٹل (مریم کی دستک)"), ("https://dlims.punjab.gov.pk/", "پنجاب DLIMS: لائسنس کی معلومات اور تصدیق (سرکاری)")))),
    faqs=[
        ("پنجاب میں ڈرائیونگ لائسنس آن لائن کیسے رینیو کروائیں؟",
         "سرکاری دستک ایپ کھولیں، ڈرائیونگ لائسنس کی تجدید چنیں، ڈور اسٹیپ ڈیلیوری منتخب کر کے رجسٹرڈ فیسیلیٹیٹر کا کوڈ لکھیں۔ شناختی کارڈ، لائیو تصویر، پرانا لائسنس اور ضرورت ہو تو میڈیکل سرٹیفیکیٹ اپ لوڈ کریں، پھر PSID ادا کریں۔ نیا کارڈ کوریئر سے آپ کے پتے پر آتا ہے۔"),
        ("پنجاب میں ڈرائیونگ لائسنس کی تجدید کے لیے کون سی دستاویزات چاہئیں؟",
         "اصل شناختی کارڈ، سفید بیک گراؤنڈ والی لائیو تصویر اور پرانا ڈرائیونگ لائسنس۔ عمر 50 سال یا اس سے زیادہ ہو یا کمرشل لائسنس ہو تو میڈیکل سرٹیفیکیٹ بھی چاہیے۔ اصل لائسنس گم ہو گیا ہو تو اصل ایف آئی آر یا گمشدگی رپورٹ لگائیں۔"),
        ("کیا لائسنس کی تجدید کے لیے میڈیکل سرٹیفیکیٹ ضروری ہے؟",
         "میڈیکل سرٹیفیکیٹ تب ضروری ہے جب عمر 50 سال یا اس سے زیادہ ہو یا کمرشل ڈرائیونگ لائسنس (LTV، HTV، PSV) رینیو ہو رہا ہو۔ کم عمر کے پرائیویٹ کار یا موٹر سائیکل لائسنس والوں کو عام طور پر اس کی ضرورت نہیں، مگر سرکاری ایپ جو دستاویزات مانگے وہی لگائیں۔"),
        ("پنجاب میں لائسنس کتنے سال کے لیے رینیو ہوتا ہے؟",
         "آپ 1، 2، 3، 4 یا 5 سال کی مدت چن سکتے ہیں۔ سرکاری فیس مدت، لائسنس کی کیٹیگریز اور لیٹ جرمانے پر منحصر ہے، اس لیے PSID ادا کرنے سے پہلے ہمارے ڈرائیونگ لائسنس فیس کیلکولیٹر سے اندازہ لگا لیں۔"),
        ("پنجاب میں ڈرائیونگ لائسنس کی تجدید کی فیس کتنی ہے؟",
         "فیس لائسنس کی کیٹیگریز، تجدید کی مدت اور لائسنس ختم ہونے یا نہ ہونے پر منحصر ہے۔ پرانی ہو جانے والی فیس کی فہرست کے بجائے ہم سرکاری اصولوں پر بنا ڈرائیونگ لائسنس فیس کیلکولیٹر رکھتے ہیں۔ حتمی رقم وہی ہے جو سسٹم کے PSID پر آئے۔"),
        ("کیا ختم شدہ ڈرائیونگ لائسنس رینیو ہو سکتا ہے؟ (Expired license renew ho sakta hai?)",
         "جی ہاں۔ پنجاب کا ختم شدہ لائسنس عام طور پر آن لائن رینیو ہو جاتا ہے، مگر ختم رہنے کے عرصے کا لیٹ جرمانہ لگتا ہے۔ پانچ سال یا اس سے زیادہ پرانا ختم شدہ لائسنس بیرون ملک سے رینیو نہیں ہوتا، اور اس کے لیے پنجاب میں پولیس خدمت مرکز، ای خدمت مرکز یا کسی بھی ٹریفک لائسنسنگ آفس میں خود جانا پڑتا ہے۔"),
        ("کیا لاہور یا راولپنڈی میں دفتر جائے بغیر لائسنس رینیو ہو سکتا ہے؟",
         "جی ہاں۔ دستک ایپ سے آن لائن تجدید پنجاب کے کسی بھی شہر کے لائسنس کے لیے ہوتی ہے، جیسے لاہور، راولپنڈی، فیصل آباد اور ملتان۔ دستاویزات اپ لوڈ اور PSID ادا کریں، کارڈ کوریئر سے آتا ہے۔ بہت پرانے لائسنس جیسے خاص کیسز میں سینٹر جانا پڑ سکتا ہے۔"),
        ("لائسنس گم ہو گیا اور مدت ختم ہونے والی ہے، تجدید کروائیں یا ڈپلیکیٹ؟",
         "اگر لائسنس مدت ختم ہونے سے پہلے آخری سال میں گم یا چوری ہوا ہے تو ڈپلیکیٹ کے بجائے تجدید کی درخواست دیں اور اصل ایف آئی آر یا گمشدگی رپورٹ لگائیں۔ ایک سال سے زیادہ مدت باقی ہو تو عام طور پر ڈپلیکیٹ لائسنس درست سروس ہے۔"),
        ("Driving license renew kaise karein online Punjab mein?",
         "Dastak app kholein, driving license renewal select karein, Doorstep Delivery chunein aur facilitator code likhein. CNIC, white background wali live photo, purana license aur zaroorat ho to medical certificate upload karein, phir PSID pay karein. Naya license courier se ghar par aata hai."),
        ("رینیو شدہ لائسنس کیسے ٹریک کریں؟",
         "تجدید منظور ہونے کے بعد سرکاری DLIMS ویب سائٹ پر شناختی کارڈ نمبر سے اسٹیٹس دیکھیں اور ٹریکنگ نمبر سے کوریئر کی ترسیل دیکھیں۔ ہماری لائسنس ٹریکنگ گائیڈ دونوں مراحل بتاتی ہے، اور ای لائسنس گائیڈ ڈیجیٹل کاپی ڈاؤن لوڈ کرنے کا طریقہ بتاتی ہے۔"),
    ]))

_TR_WA = "https://wa.me/923455583530?text=" + __import__("urllib.parse", fromlist=["quote"]).quote("السلام علیکم۔ مجھے ڈرائیونگ لائسنس کی تجدید یا ٹریکنگ میں مدد چاہیے۔ فیسیلیٹیٹر کوڈ 90807")
_TR_CALC = "/ur/calculators/tools/punjab-driving-license-fee-calculator"
_TR_MID = (f'<aside class="card quick guide-cta" aria-label="تجدید یا ڈپلیکیٹ میں مدد"><b>لائسنس ختم ہو گیا یا کارڈ گم ہے؟ واٹس ایپ پر مدد لیں</b>'
           f'<p>پورے پنجاب میں ڈرائیونگ لائسنس کی تجدید اور ڈپلیکیٹ میں مدد۔ پہلے پیغام کریں، ہم بتا دیں گے کہ آپ کے کیس میں کیا چاہیے۔</p>'
           f'<div class="row"><a class="btn g" data-ga-event="guide_whatsapp_click" href="{_TR_WA}">تجدید یا ڈپلیکیٹ کا پوچھیں</a>'
           f'<a class="btn o" data-ga-event="guide_calculator_click" href="{_TR_CALC}">فیس کا اندازہ لگائیں</a></div></aside>')
_TR_CTA = (f'<div class="card quick guide-cta"><b>لائسنس میں مسئلہ ہے؟ دستک 90807 سے بات کریں</b><p>اگر آپ کا لائسنس ختم شدہ، گم شدہ یا رکا ہوا ہے تو ہم پورے پنجاب میں آن لائن تجدید، ڈپلیکیٹ اور کاغذات کی جانچ میں مدد کرتے ہیں۔ مریم کی دستک کے رجسٹرڈ فیسیلیٹیٹر <b>محمد عثمان</b> نے <b>800+ درخواستیں</b> مکمل کی ہیں اور گوگل پر <b>بہترین ریٹنگ</b> حاصل ہے۔</p>'
           f'<p>رجسٹرڈ فیسیلیٹیٹر کوڈ: {CODE} | واٹس ایپ: {PHONE}</p>'
           f'<div class="row"><a class="btn g" data-ga-event="guide_whatsapp_click" href="{_TR_WA}">واٹس ایپ پر رابطہ کریں</a><a class="btn o" data-ga-event="guide_calculator_click" href="{_TR_CALC}">فیس کا اندازہ لگائیں</a></div></div>')
PAGES.append(dict(
    path="/guides/how-to-track-driving-license-in-punjab/", kind="guide", main_class="service-detail page-shell", en_title="How to Track Your Driving License in Punjab",
    title="پنجاب ڈرائیونگ لائسنس آن لائن چیک کریں: شناختی کارڈ سے",
    desc="اپنا پنجاب ڈرائیونگ لائسنس دو مراحل میں چیک کریں: پہلے DLIMS پر شناختی کارڈ نمبر سے، پھر پاکستان پوسٹ پر ٹریکنگ آئی ڈی سے۔ مفت گائیڈ۔",
    h1="پنجاب ڈرائیونگ لائسنس ٹریکنگ: ڈیلیوری اسٹیٹس کیسے چیک کریں", eyebrow='<p class="eyebrow">ڈرائیونگ لائسنس گائیڈ</p>',
    og="/assets/track-driving-license-punjab-dastak-90807-v3-og.jpg",
    og_alt="پنجاب ڈرائیونگ لائسنس ٹریکنگ گائیڈ، DLIMS اور پاکستان پوسٹ، دستک آن لائن ڈاکومنٹ فیسیلیٹیشن (رجسٹرڈ فیسیلیٹیٹر کوڈ 90807)",
    crumbs=[("گائیڈز", "/ur/guides/"), ("لائسنس ٹریکنگ", "/ur/guides/how-to-track-driving-license-in-punjab/")], css=["/assets/guide-extras.css?v=4"], date="2026-12-23",
    body=guide_body(
        "لائسنس چیک کرنے کے لیے <bdi dir=\"ltr\">dlims.punjab.gov.pk/track</bdi> کھولیں اور بغیر ڈیش کے 13 ہندسوں والا شناختی کارڈ نمبر درج کریں۔ اگر اسٹیٹس \"Dispatched\" ہو تو ٹریکنگ آئی ڈی کاپی کر کے پاکستان پوسٹ پر ڈیلیوری چیک کریں۔",
        [
            ("مرحلہ 1: DLIMS پر شناختی کارڈ سے ڈرائیونگ لائسنس اسٹیٹس چیک کریں", '<ol><li>سرکاری <a href="https://dlims.punjab.gov.pk/track" rel="noopener">DLIMS ٹریکنگ صفحہ</a> کھولیں۔</li><li>اپنا 13 ہندسوں کا شناختی کارڈ نمبر بغیر ڈیش کے لکھیں، یا جو تفصیل صفحہ مانگے۔</li><li>سیکیورٹی چیک مکمل کر کے سرچ کریں۔</li><li>اسٹیٹس پڑھیں۔ الفاظ بدل سکتے ہیں، مگر عام طور پر یہ مراحل ہوتے ہیں:<ul><li><b>In process / تصدیق جاری:</b> درخواست ابھی چیک ہو رہی ہے۔</li><li><b>Approved / منظور:</b> لائسنس منظور ہو گیا، پرنٹنگ کا انتظار ہے۔</li><li><b>Printed / پرنٹ:</b> کارڈ پرنٹ ہو گیا، ڈسپیچ ہونا باقی ہے۔</li><li><b>Dispatched / روانہ:</b> کارڈ ڈاک کے حوالے ہو گیا۔ ٹریکنگ آئی ڈی نظر آئے تو کاپی کر لیں۔</li></ul></li></ol><figure class="guide-figure"><img src="/assets/punjab-driving-license-tracking-stages-dlims-dastak-90807.webp" width="1182" height="659" loading="lazy" decoding="async" alt="پنجاب ڈرائیونگ لائسنس ٹریکنگ کے 2 مراحل کا خاکہ: شناختی کارڈ سے DLIMS اسٹیٹس (In Process، Approved، Printed، Dispatched)، پھر پاکستان پوسٹ UMS ٹریکنگ اور گھر پر ڈیلیوری، دستک 90807"></figure>'),
            ("مرحلہ 2: پاکستان پوسٹ UMS پر لائسنس کی ڈیلیوری ٹریک کریں", '<ol><li>DLIMS سے ملنے والی ٹریکنگ یا کنسائنمنٹ آئی ڈی محفوظ کریں۔</li><li><a href="https://ep.gov.pk/services/ums_intro.asp" rel="noopener">پاکستان پوسٹ UMS پورٹل</a> کھولیں۔</li><li>Track &amp; Trace میں اپنا نمبر لکھیں۔</li><li>نتیجے میں ڈاک کی روانگی اور مقامی ڈاک خانے تک پہنچنے کی معلومات نظر آتی ہیں۔</li></ol><p class="ur-note">اپنا رجسٹرڈ موبائل نمبر فعال رکھیں۔ ڈاکیا ڈیلیوری سے پہلے کال کر سکتا ہے۔</p>'),
            ("ایک نظر میں: لائسنس ٹریکنگ کے مراحل", '<div class="guide-table-wrap"><table class="guide-table"><thead><tr><th scope="col">ٹریکنگ کا مرحلہ</th><th scope="col">سرکاری پورٹل</th><th scope="col">کیا درکار ہے</th><th scope="col">آپ کیا دیکھ سکتے ہیں</th></tr></thead><tbody><tr><td><strong>1. منظوری اور کارڈ کی پرنٹنگ</strong></td><td><a href="https://dlims.punjab.gov.pk/track" target="_blank" rel="noopener noreferrer">DLIMS پنجاب ٹریکنگ</a></td><td>13 ہندسوں کا شناختی کارڈ نمبر (یا جو تفصیل صفحہ مانگے)</td><td>تصدیق کی صورتحال، پرنٹنگ کا اسٹیٹس اور جہاں دستیاب ہو، ڈاک کی ٹریکنگ آئی ڈی</td></tr><tr><td><strong>2. کارڈ کی گھر پر ڈیلیوری</strong></td><td><a href="https://ep.gov.pk/services/ums_intro.asp" target="_blank" rel="noopener noreferrer">پاکستان پوسٹ EMTTS / UMS</a></td><td>DLIMS سے ملنے والی ٹریکنگ آئی ڈی</td><td>ڈاک کی ترسیل، مقامی ڈاک خانے میں پہنچنے اور ڈیلیوری کا اسٹیٹس</td></tr><tr><td><strong>3. ڈیجیٹل لائسنس</strong></td><td><a href="https://dlims.punjab.gov.pk/elicense" target="_blank" rel="noopener noreferrer">DLIMS ای لائسنس</a></td><td>DLIMS کی مانگی گئی تفصیل</td><td>جہاں دستیاب ہو، اپنے ریکارڈ کے لیے ڈیجیٹل ای لائسنس PDF ڈاؤن لوڈ کریں</td></tr></tbody></table></div>' + _TR_MID),
            ("پنجاب میں ڈرائیونگ لائسنس آن لائن چیک: کون سا صفحہ کھولیں؟", '<p>پنجاب میں ڈرائیونگ لائسنس آن لائن چیک کرنے کے لیے تین سرکاری صفحات ہیں: DLIMS ٹریکنگ صفحہ شناختی کارڈ نمبر سے درخواست کا اسٹیٹس بتاتا ہے، DLIMS ای لائسنس صفحہ ڈیجیٹل لائسنس دکھاتا ہے، اور ڈسپیچ کے بعد پاکستان پوسٹ UMS پرنٹ شدہ کارڈ کا سفر دکھاتا ہے۔</p><ul><li><b>درخواست کا اسٹیٹس:</b> سرکاری <a href="https://dlims.punjab.gov.pk/track" rel="noopener">DLIMS ٹریکنگ صفحہ</a> کھولیں اور شناختی کارڈ نمبر بغیر ڈیش کے لکھیں۔</li><li><b>لائسنس کی ڈیجیٹل کاپی:</b> DLIMS ای لائسنس صفحہ استعمال کریں۔ مکمل طریقہ ہماری <a href="/ur/guides/punjab-e-license-download/">پنجاب ای لائسنس ڈاؤن لوڈ گائیڈ</a> میں ہے۔</li><li><b>کارڈ اس وقت کہاں ہے:</b> اسٹیٹس Dispatched ہونے کے بعد DLIMS سے ملنے والی ٹریکنگ آئی ڈی پاکستان پوسٹ UMS پورٹل پر لکھیں۔</li></ul><p>ٹوکن یا درخواست نمبر پاس نہیں؟ DLIMS پر شناختی کارڈ نمبر سے آغاز کریں۔ کارڈ ڈسپیچ ہونے پر ٹریکنگ آئی ڈی وہیں نظر آ جاتی ہے۔</p>'),
            ("ای لائسنس کیسے ڈاؤن لوڈ کریں؟", '<p>منظوری کے بعد سرکاری <a href="https://dlims.punjab.gov.pk/elicense" rel="noopener">DLIMS ای لائسنس صفحے</a> سے ڈیجیٹل لائسنس دیکھا جا سکتا ہے۔ ڈیجیٹل ریکارڈ اور فزیکل کارڈ کی ڈیلیوری دو الگ مرحلے ہیں۔</p><p>ڈاؤن لوڈ کا مکمل طریقہ، کیو آر کوڈ سے تصدیق اور عام مسائل کا حل ہماری <a href="/ur/guides/punjab-e-license-download/">پنجاب ای لائسنس ڈاؤن لوڈ گائیڈ</a> میں پڑھیں۔</p>'),
            ("لائسنس کارڈ نہیں ملا؟ کہاں سے حاصل کریں", "<p class=\"answer-block\">اگر پنجاب میں ڈرائیونگ لائسنس کارڈ ڈیلیور نہ ہو تو ٹریفک پولیس پنجاب کے مطابق وہ لائسنس ہولڈر کے ضلع کے ڈسٹرکٹ ٹریفک آفس میں پہنچ جاتا ہے، جہاں سے اسے حاصل کیا جا سکتا ہے۔ فون بند ہو یا پتہ نامکمل ہو تو ڈیلیوری ناکام ہو سکتی ہے۔</p><ul><li><b>فون نمبر بند یا جواب نہ دینا:</b> ڈیلیوری عملہ رابطہ نہ کر سکے تو کارڈ نہیں پہنچ پاتا۔ لائسنس ریکارڈ میں دیا گیا موبائل نمبر چالو رکھیں۔</li><li><b>نامکمل پتہ:</b> کارڈ ریکارڈ والے پتے پر جاتا ہے۔ ٹریفک پولیس کے مطابق کچھ اضلاع کے پتے مختصر یا مختلف انداز میں لکھے ہوتے ہیں، اس لیے مکمل پتہ دیں۔</li><li><b>ڈیلیور نہ ہو:</b> کارڈ آپ کے ضلع کے ڈسٹرکٹ ٹریفک آفس میں چلا جاتا ہے۔ اصل شناختی کارڈ کے ساتھ وہاں سے حاصل کریں۔</li><li><b>UMS ٹریکنگ کا نتیجہ:</b> اگر UMS ٹریکنگ میں کارڈ آپ کے ضلعی دفتر میں ظاہر ہو تو جس ضلع سے لائسنس بنا ہے وہاں کے سی ٹی او / ڈسٹرکٹ ٹریفک آفس میں اصل شناختی کارڈ کے ساتھ جائیں۔ اگر ٹریکنگ نمبر نہ ہو یا ٹریکنگ میں کوئی ڈیٹا نہ آئے تو مزید تحقیق کے لیے اسی دفتر میں جائیں۔</li><li><b>پرنٹنگ اسٹیٹس:</b> DLIMS پر کچھ وقت پرنٹنگ کا اسٹیٹس رہ سکتا ہے۔ حتمی وقت محکمہ طے کرتا ہے، اس لیے چند دن بعد دوبارہ چیک کریں۔</li></ul>"),
            ("ڈرائیونگ لائسنس ٹریکنگ پنجاب: دفتر کے چکر بچانے والی مفید باتیں", '<p><b>آن لائن ڈرائیونگ لائسنس ٹریکنگ</b> کا بہترین طریقہ یہ ہے کہ ہر چند دن بعد DLIMS پر شناختی کارڈ سے اسٹیٹس دیکھیں، ٹریکنگ آئی ڈی ملتے ہی محفوظ کر لیں اور اپنا رجسٹرڈ موبائل نمبر فعال رکھیں۔ ان آسان عادتوں سے ڈیلیوری رکنے اور دفتر کے غیر ضروری چکروں سے بچا جا سکتا ہے۔</p><figure class="guide-figure"><img src="/assets/punjab-driving-license-delivery-delay-tips-dastak-90807.webp" width="1174" height="659" loading="lazy" decoding="async" alt="پنجاب میں گھر کے دروازے پر لائسنس کا لفافہ اور فون تھامے شہری، ڈیلیوری میں تاخیر سے بچنے کی 3 باتیں: فون نمبر فعال رکھیں، مکمل پتہ دیں، ٹریکنگ آئی ڈی محفوظ کریں، دستک 90807"></figure>''<ul><li><b>نئی درخواست کو چند دن دیں:</b> نئی فائل فوراً <b>DLIMS ڈرائیونگ لائسنس ٹریکنگ</b> میں نظر نہ آئے تو دوبارہ درخواست دینے کے بجائے چند دن بعد چیک کریں۔</li>''<li><b>لائسنس والے کا شناختی کارڈ نمبر لکھیں:</b> تجدید یا ڈپلیکیٹ لائسنس میں اسی شخص کا شناختی کارڈ نمبر لکھیں جس کے نام لائسنس ہے، فیس ادا کرنے والے کا نہیں۔</li>''<li><b>ہر اسٹیٹس کا اسکرین شاٹ لیں:</b> جب <b>لائسنس اسٹیٹس چیک</b> میں Dispatched آئے تو ٹریکنگ آئی ڈی کے ساتھ اسکرین شاٹ محفوظ کریں۔ ڈاک خانے میں پوچھ گچھ آسان ہو جاتی ہے۔</li>''<li><b>بیرونِ ملک سے ٹریکنگ:</b> اوورسیز پاکستانی بھی اسی طرح آن لائن اسٹیٹس دیکھ سکتے ہیں، مگر کارڈ لائسنس ریکارڈ میں درج پتے پر ہی جاتا ہے، اس لیے وہاں کسی سے رابطہ ممکن رکھیں۔</li>''<li><b>صرف سرکاری پورٹل استعمال کریں:</b> DLIMS اور پاکستان پوسٹ پر ٹریکنگ مفت ہے۔ نامعلوم ٹریکنگ صفحات یا کال کرنے والوں کو شناختی کارڈ نمبر یا OTP نہ دیں۔</li></ul>''<p>گوجرخان اور راولپنڈی میں ہمارے کام کے تجربے میں، ٹریکنگ سے زیادہ تاخیر بند موبائل نمبر یا نامکمل پتے کی وجہ سے ہوتی ہے۔</p>'),
            ("تجدید یا نئے لائسنس میں مدد", '<p>دستک 90807 گوجرخان، راولپنڈی اور پورے پنجاب میں ختم شدہ یا گم شدہ ڈرائیونگ لائسنس کے لیے دستاویزات کی جانچ اور گھر بیٹھے رہنمائی دیتا ہے۔ درخواست سے پہلے فیس کیلکولیٹر سے سرکاری فیس کا اندازہ لگا لیں، کیونکہ حتمی رقم سرکاری PSID پر نظر آتی ہے۔</p><p>اگر ابھی درخواست دینی ہے تو <a href="/ur/services/renewal-of-regular-license/">لائسنس کی تجدید</a> یا <a href="/ur/services/learner-driving-license/">لرنر پرمٹ</a> کا صفحہ دیکھیں۔</p>' + _TR_CTA),
        ],
        hero=("/assets/track-driving-license-punjab-dastak-90807-v3.webp", "پنجاب ڈرائیونگ لائسنس ٹریکنگ گائیڈ، DLIMS اور پاکستان پوسٹ، دستک آن لائن ڈاکومنٹ فیسیلیٹیشن (رجسٹرڈ فیسیلیٹیٹر کوڈ 90807)"),
        related=(R["renew_guide"], R["renew"], R["learner"]), sources=(("https://dlims.punjab.gov.pk/track", "پنجاب DLIMS ٹریکنگ (سرکاری)"), ("https://ep.gov.pk/services/ums_intro.asp", "پاکستان پوسٹ EMTTS / UMS"), ("https://dastak.punjab.gov.pk/", "سرکاری دستک پورٹل")), update="<p><b>اپ ڈیٹ، 12 دسمبر 2026:</b> ٹریفک پولیس پنجاب نے اعلان کیا ہے کہ ڈرائیونگ لائسنس ٹیسٹ پاس کرنے کے دن پرنٹ ہوگا اور چند دن میں گھر پر پہنچایا جائے گا، اور ٹریکنگ کے لیے DLIMS کو پاکستان پوسٹ سے جوڑا گیا ہے۔ حتمی وقت محکمے پر منحصر ہے۔ اگر کارڈ نہیں پہنچا تو <a href=\"#s6\">کارڈ کہاں سے ملے گا</a> دیکھیں۔</p>"),
    faq_intro='<p>ان جوابات میں پنجاب ڈرائیونگ لائسنس ٹریکنگ کا طریقہ ہے: DLIMS پر شناختی کارڈ سے اسٹیٹس، پاکستان پوسٹ UMS کی ٹریکنگ آئی ڈی، کارڈ میں تاخیر اور ای لائسنس کا استعمال۔ ڈیلیوری کا وقت محکمے اور ڈاک پر منحصر ہے، اس لیے کوئی مقررہ دن نہیں بتائے جاتے۔</p>',
    faqs=[
        ("پنجاب میں ڈرائیونگ لائسنس کیسے ٹریک کریں؟ (Driving license tracking Punjab)", "سرکاری DLIMS ٹریکنگ صفحے پر 13 ہندسوں کا شناختی کارڈ نمبر بغیر ڈیش کے لکھ کر اسٹیٹس دیکھیں۔ Dispatched کے ساتھ ٹریکنگ آئی ڈی آئے تو وہ نمبر پاکستان پوسٹ UMS پورٹل پر لکھ کر کارڈ کی ڈیلیوری ٹریک کریں۔"),
        ("کیا UMS ٹریکنگ نمبر سے لائسنس ٹریک ہو سکتا ہے؟", "جی ہاں۔ DLIMS پر ٹریکنگ یا کنسائنمنٹ آئی ڈی نظر آنے کے بعد اسے پاکستان پوسٹ UMS / EMTTS پورٹل پر لکھیں اور ڈاک کی ترسیل اور مقامی ڈاک خانے تک پہنچنے کی معلومات دیکھیں۔ ڈسپیچ سے پہلے ڈاک کا نمبر نہیں ہوتا، اس لیے صرف DLIMS دیکھیں۔"),
        ("لائسنس کا اسٹیٹس کیسے چیک کریں؟ (License status check kaise karein)", "سرکاری DLIMS ٹریکنگ صفحے پر اپنا 13 ہندسوں کا شناختی کارڈ نمبر لکھ کر اسٹیٹس دیکھیں۔"),
        ("پنجاب میں ڈرائیونگ لائسنس آن لائن کیسے چیک کریں؟ (Driving licence online check karne ka tarika)", "سرکاری DLIMS ٹریکنگ صفحے پر 13 ہندسوں کا شناختی کارڈ نمبر بغیر ڈیش کے لکھ کر اسٹیٹس دیکھیں۔ ڈیجیٹل کاپی کے لیے DLIMS ای لائسنس صفحہ اور ڈاک کے سفر کے لیے ڈسپیچ کے بعد ملنے والی ٹریکنگ آئی ڈی پاکستان پوسٹ UMS پر استعمال کریں۔"),
        ("DLIMS اور پاکستان پوسٹ UMS ٹریکنگ میں کیا فرق ہے؟", "DLIMS لائسنسنگ سسٹم کے اندر درخواست کی حالت بتاتا ہے: زیر عمل، منظور، پرنٹ یا ڈسپیچ۔ پاکستان پوسٹ UMS صرف ڈسپیچ کے بعد کام آتا ہے اور DLIMS کی ٹریکنگ آئی ڈی سے کارڈ کا اپنے پتے تک سفر دکھاتا ہے۔"),
        ("Dispatched کا کیا مطلب ہے؟", "اس کا مطلب ہے کہ کارڈ ڈاک کے حوالے ہو گیا ہے۔ اب پاکستان پوسٹ پر ٹریکنگ آئی ڈی سے ڈیلیوری دیکھیں۔"),
        ("ٹریکنگ آئی ڈی کہاں ملتی ہے؟", "اسٹیٹس Dispatched ہونے پر DLIMS کے نتیجے میں ٹریکنگ یا کنسائنمنٹ نمبر نظر آتا ہے۔"),
        ("میرا لائسنس ابھی پرنٹنگ میں دکھا رہا ہے، کیا کروں؟", "DLIMS پر کچھ وقت پرنٹنگ کا اسٹیٹس رہ سکتا ہے اور حتمی وقت محکمہ طے کرتا ہے۔ چند دن بعد DLIMS دوبارہ چیک کریں، رجسٹرڈ فون چالو اور پتہ مکمل رکھیں، اور اگر طویل عرصے تک کچھ نہ بدلے تو جہاں درخواست دی تھی وہاں کے لائسنسنگ آفس یا ڈسٹرکٹ ٹریفک آفس سے پوچھیں۔"),
        ("آن لائن درخواست کے بعد لائسنس پر پرانا ڈیٹا کیوں نظر آتا ہے؟", "آن لائن درخواست دینے کے بعد جب تک درخواست مکمل نہ ہو، ای لائسنس اور ٹریکنگ صفحے پر پرانا ڈیٹا ہی نظر آتا ہے۔ اپنی درخواست کا اسٹیٹس اور ای میل دیکھیں: زیر عمل ہو تو انتظار کریں، مسترد ہو تو مسئلہ درست کر کے دوبارہ جمع کرائیں۔ مکمل ہونے پر تازہ ڈیٹا نظر آئے گا۔"),
        ("ٹریفک پولیس نے لائسنس پرنٹنگ کے بارے میں کیا اعلان کیا ہے؟", "دسمبر 2026 میں ٹریفک پولیس پنجاب نے اعلان کیا کہ لائسنس ٹیسٹ پاس کرنے کے دن پرنٹ ہوگا اور چند دن میں گھر پر پہنچایا جائے گا، اور ٹریکنگ کے لیے DLIMS کو پاکستان پوسٹ سے جوڑا گیا ہے۔ حتمی وقت محکمے پر منحصر ہے۔"),
        ("پنجاب میں ڈرائیونگ لائسنس ملنے میں کتنے دن لگتے ہیں؟", "ڈیلیوری کا وقت مقرر نہیں۔ یہ محکمے، پرنٹنگ کے کام اور ڈاک کی ترسیل پر منحصر ہے، اس لیے دن گننے کے بجائے آن لائن اسٹیٹس ٹریک کریں۔ پرنٹنگ اور ڈسپیچ لائسنسنگ اتھارٹی کے پاس ہے، اس لیے تازہ اسٹیٹس کے لیے DLIMS ٹریکنگ صفحہ دیکھیں۔"),
        ("کیا فزیکل کارڈ آنے تک پنجاب ای لائسنس کارآمد ہے؟", "اگر DLIMS آپ کے ریکارڈ کے لیے ای لائسنس دیتا ہے تو آپ اسے PDF میں ڈاؤن لوڈ کر کے فون میں رکھ سکتے ہیں۔ کسی خاص صورتحال میں یہ قبول ہو گا یا نہیں، یہ ٹریفک حکام طے کرتے ہیں، اس لیے اصل شناختی کارڈ ساتھ رکھیں اور شک ہو تو اپنے لائسنسنگ آفس سے تصدیق کر لیں۔"),
        ("کیا ختم شدہ لائسنس آن لائن یا گھر بیٹھے رینیو ہو سکتا ہے؟", "رجسٹرڈ فیسیلیٹیٹر محمد عثمان (کوڈ 90807) گوجرخان، راولپنڈی اور پورے پنجاب میں لائسنس کی تجدید کے لیے دستاویزات کی جانچ اور درخواست میں مدد کرتے ہیں۔ اپنی کیٹیگری اور اہلیت جاننے کے لیے واٹس ایپ ‎+92-345-5583530 پر پیغام بھیجیں۔"),
        ("کیا دستک 90807 سرکاری ٹریکنگ ویب سائٹ ہے؟", "نہیں۔ ہم آزاد فیسیلیٹیٹر ہیں اور صرف رہنمائی کرتے ہیں۔ ٹریکنگ سرکاری DLIMS اور پاکستان پوسٹ کی ویب سائٹس پر ہوتی ہے۔"),
    ]))

_RJ_SLUG = "driving-license-application-rejected-punjab"
_RJ_WA = "https://wa.me/923455583530?text=" + __import__("urllib.parse", fromlist=["quote"]).quote("السلام علیکم۔ میں اپنے ڈرائیونگ لائسنس کے کاغذات درخواست سے پہلے چیک کروانا چاہتا ہوں۔ فیسیلیٹیٹر کوڈ 90807")
_RJ_CALC = "/ur/calculators/tools/punjab-driving-license-fee-calculator"
_RJ_FORMB = "/forms/punjab-driving-license-medical-form-b-dastak-90807.pdf"
_RJ_CTA = (f'<div class="card quick guide-cta"><b>درخواست واپس آ گئی ہے؟ ہمیں اسکرین شاٹ بھیجیں</b><p>ہم جمع کروانے سے پہلے آپ کی تصویر اور کاغذات محکمے کی شرائط کے مطابق چیک کرتے ہیں اور بتاتے ہیں کہ کیا درست کرنا ہے۔ تجدید کرنی ہو تو پہلے فیس کا اندازہ لگا لیں۔</p>'
           f'<div class="row"><a class="btn g" data-ga-event="guide_whatsapp_click" href="{_RJ_WA}">واٹس ایپ پر پوچھیں</a><a class="btn o" data-ga-event="guide_calculator_click" href="{_RJ_CALC}">تجدید کی فیس کا اندازہ</a></div></div>')
def _rj_fig(name, w, h, alt):
    return f'<figure class="guide-figure"><img src="/assets/{name}" width="{w}" height="{h}" alt="{alt}" loading="lazy" decoding="async"></figure>'
_RJ_HERO_ALT = "پریشان شخص موبائل پر پنجاب میں ڈرائیونگ لائسنس کی درخواست رد ہونے کا پیغام دیکھ رہا ہے، تصویر، فائل سائز اور فارم بی کی رہنمائی، دستک آن لائن ڈاکومنٹ فیسیلیٹیشن (رجسٹرڈ فیسیلیٹیٹر کوڈ 90807)"
_RJ_FIGS = {
    1: _rj_fig("driving-license-renewal-online-process-flow-punjab-dastak-90807.webp", 1200, 675, "پنجاب میں آن لائن ڈرائیونگ لائسنس تجدید کے پانچ مراحل: تفصیل لکھیں، پتہ ایڈٹ کریں اور کاغذات اپ لوڈ کریں، جمع کروا کر PSID بنائیں، 24 گھنٹے میں ادا کریں، محکمہ منظور یا رد کرتا ہے، دستک 90807"),
    2: _rj_fig("driving-license-photo-rules-correct-vs-wrong-punjab-dastak-90807.webp", 1200, 800, "ڈرائیونگ لائسنس کی درست تصویر اور پانچ غلط مثالیں: چشمہ، ماسک، سائیڈ پوز، پیچھے سایہ اور اضافی سفید جگہ، دستک 90807"),
    4: _rj_fig("driving-license-renewal-step-1-first-form-punjab-dastak-90807.webp", 1200, 800, "ڈرائیونگ لائسنس تجدید کے پہلے فارم کا نمونہ: شناختی کارڈ، لائسنس نمبر، اجرا کی تاریخ اور مدت، غلط نمبر یا تاریخ پر مرحلہ 2 نہیں کھلتا، دستک 90807"),
    5: _rj_fig("driving-license-renewal-step-2-upload-documents-punjab-dastak-90807.webp", 1200, 800, "مرحلہ 2 میں اپ لوڈ ہونے والی 7 فائلوں کی فہرست: تصویر، شناختی کارڈ آگے پیچھے، لائسنس آگے پیچھے، گمشدگی رپورٹ اور فارم بی، ہر فائل 500 KB سے کم، دستک 90807"),
}
_RJ_FIGS[6] = _rj_fig("driving-license-medical-form-b-checklist-punjab-dastak-90807.webp", 1200, 800, "ڈرائیونگ لائسنس کے میڈیکل فارم بی کی چیک لسٹ: تصویر اور کاغذ پر دو مہریں، ڈاکٹر کے نام کی مہر، ڈاکٹر کا شناختی کارڈ اور RMP نمبر، امیدوار کا نام اور میڈیکل کی تاریخ، دستک 90807")
def _rj_figs(secs):
    return [(h, b + _RJ_FIGS.get(i, "")) for i, (h, b) in enumerate(secs)]

# free guide: keep two help boxes, so drop the general one that guide_body adds
_b = PAGES[-1]["body"]; _i = _b.index('<div class="card book"><h2>مدد چاہیے؟</h2>'); _j = _b.index("<!--GFAQ-->", _i)
PAGES[-1]["body"] = _b[:_i] + _b[_j:]
PAGES.append(dict(
    path=f"/guides/{_RJ_SLUG}/", kind="guide", main_class="service-detail page-shell", en_title="Driving License Rejected in Punjab: Reasons and How to Fix",
    title="ڈرائیونگ لائسنس درخواست مسترد پنجاب: وجوہات اور حل",
    desc="پنجاب میں ڈرائیونگ لائسنس کی درخواست مسترد ہو گئی؟ عام وجوہات: تصویر کے اصول، 500 KB کی حد، لائسنس نمبر، کاغذات اور فارم بی، اور ہر مسئلے کا حل۔",
    h1="ڈرائیونگ لائسنس درخواست مسترد: پنجاب میں وجوہات اور حل", eyebrow='<p class="eyebrow">ڈرائیونگ لائسنس گائیڈ</p>',
    og="/assets/driving-license-application-rejected-punjab-dastak-90807-og.jpg?v=1",
    og_alt=_RJ_HERO_ALT,
    date="2026-12-08", published="2026-12-08",
    crumbs=[("گائیڈز", "/ur/guides/"), ("لائسنس درخواست مسترد", f"/ur/guides/{_RJ_SLUG}/")], css=["/assets/guide-extras.css?v=4"],
    body=guide_body(
        "پنجاب میں ڈرائیونگ لائسنس کی درخواستیں چند بار بار دہرائی جانے والی غلطیوں پر مسترد ہوتی ہیں: اصولوں کے خلاف تصویر، 500 KB سے بڑی فائل، غیر واضح کاغذات اور نامکمل میڈیکل فارم بی۔ غلط لائسنس نمبر یا اجرا کی تاریخ آپ کو پہلے ہی مرحلے پر روک دیتی ہے۔ اعتراض میں جو چیز لکھی ہو اسے درست کر کے دوبارہ جمع کروائیں۔",
        _rj_figs([
            ("پنجاب میں ڈرائیونگ لائسنس کی درخواستیں کیوں مسترد ہوتی ہیں؟",
             '<p>پنجاب میں ڈرائیونگ لائسنس کی درخواستیں زیادہ تر چھوٹی دستاویزی غلطیوں پر واپس آتی ہیں۔ عام وجوہات یہ ہیں: تصویر درست نہ ہونا، فائل 500 KB سے بڑی ہونا، شناختی کارڈ یا لائسنس کی تصویر دھندلی ہونا، اور میڈیکل فارم بی کا نامکمل ہونا۔ غلط لائسنس نمبر یا اجرا کی تاریخ آپ کو پہلے مرحلے پر روک دیتی ہے۔</p>'
             '<p>آن لائن تجدید دو مرحلوں میں ہوتی ہے۔ پہلے مرحلے میں شناختی کارڈ، لائسنس نمبر اور لائسنس کے اجرا کی تاریخ لکھتے ہیں۔ دوسرے مرحلے میں تصویر اور کاغذات اپ لوڈ ہوتے ہیں۔ رد ہونا دوسرے مرحلے کے بعد ہوتا ہے، جبکہ پہلے مرحلے کی غلط تفصیل صرف آگے بڑھنے سے روکتی ہے۔</p>'
             '<p>رد ہونے کی اطلاع درخواست کے اندر نظر آتی ہے اور ای میل پر بھی آتی ہے، اس لیے دونوں جگہ دیکھیں۔ اعتراض میں عام طور پر وہ چیز لکھی ہوتی ہے جو درست کرنی ہے۔</p>'
             '<ul><li><b>تصویر:</b> پنجاب بھر میں تجدید اور ڈپلیکیٹ کی درخواستوں میں سب سے عام وجہ۔</li><li><b>فائل کا سائز:</b> 500 KB سے بڑی تصویر اپ لوڈ نہیں ہوتی۔</li><li><b>پہلے مرحلے کی تفصیل:</b> غلط لائسنس نمبر یا اجرا کی تاریخ اپ لوڈ کے مرحلے سے پہلے روک دیتی ہے، یعنی ابھی رد ہونا نہیں ہوتا۔</li><li><b>کاغذات:</b> دھندلے، کٹے ہوئے، ایڈٹ کیے ہوئے یا رنگین فوٹو کاپی والے شناختی کارڈ اور لائسنس۔</li><li><b>میڈیکل فارم بی:</b> موجود نہ ہونا یا مہریں اور تفصیلات نامکمل ہونا۔</li><li><b>گمشدگی رپورٹ:</b> اصل نہ ہونا، پڑھی نہ جانا یا غلط انداز میں ہونا۔</li><li><b>پرانی درخواست کھلی ہونا:</b> پچھلی درخواست پراسیس میں ہو تو پورٹل نئی درخواست نہیں بننے دیتا۔</li></ul>'
             '<p>یہ باتیں پنجاب کے ہر ضلع پر لاگو ہوتی ہیں، چاہے آپ خود، ایپ سے یا فیسیلیٹیٹر کے ذریعے درخواست دیں۔ جمع کروانے سے پہلے مختصر چیک لسٹ دیکھ لینے سے زیادہ تر رد ہونے سے بچا جا سکتا ہے۔ سروس کا انتخاب باقی ہو تو <a href="/ur/guides/punjab-driving-license-renewal-online/">لائسنس کی تجدید آن لائن گائیڈ</a> پڑھیں۔</p>'),
            ("پنجاب میں آن لائن ڈرائیونگ لائسنس کی تجدید کیسے ہوتی ہے: مراحل",
             '<p>پنجاب میں آن لائن ڈرائیونگ لائسنس کی تجدید میں ادائیگی سے پہلے دو فارم ہوتے ہیں۔ پہلے مرحلے میں شناختی کارڈ، لائسنس نمبر اور اجرا کی تاریخ لکھتے ہیں۔ دوسرے مرحلے میں پتہ اور فون نمبر ایڈٹ کر کے کاغذات اپ لوڈ کرتے ہیں۔ پھر 24 گھنٹے کے لیے PSID بنتا ہے اور محکمہ کیس دیکھتا ہے۔</p>'
             '<p>ترتیب جاننے سے پتہ چلتا ہے کہ مسئلہ کہاں آتا ہے۔ پہلے مرحلے کی غلطی آپ کو روک دیتی ہے، جبکہ دوسرے مرحلے کی غلطی عام طور پر جائزے کے بعد رد ہونے کا سبب بنتی ہے۔</p>'
             '<ol><li><b>مرحلہ 1، آپ کی تفصیل:</b> شناختی کارڈ، لائسنس نمبر، اجرا کی تاریخ، تجدید کی مدت اور یہ کہ پرانا لائسنس پاس ہے یا نہیں، لکھیں۔ آگے بڑھنے کے لیے تفصیل درست ہونا ضروری ہے (نیچے لائسنس نمبر کا حصہ دیکھیں)۔</li><li><b>مرحلہ 2، ڈیٹا چیک کریں اور اپ لوڈ کریں:</b> آپ کا محفوظ ڈیٹا خود بخود آ جاتا ہے۔ جو ایڈٹ ہو سکتا ہے اسے درست کریں، پھر شناختی کارڈ آگے اور پیچھے، لائسنس آگے اور پیچھے، اپنی تصویر، لائسنس گم ہو تو گمشدگی رپورٹ، اور میڈیکل درکار ہو تو فارم بی اپ لوڈ کریں۔</li><li><b>کیس جمع کروائیں:</b> پورٹل فیس کے لیے PSID بناتا ہے۔</li><li><b>24 گھنٹے میں ادائیگی کریں:</b> PSID 24 گھنٹے بعد ختم ہو جاتا ہے۔ ختم ہو جائے تو اسی اکاؤنٹ اور اسی درخواست سے نیا PSID بنائیں۔</li><li><b>محکمے کا جائزہ:</b> محکمہ کیس دیکھ کر منظور یا رد کرتا ہے۔ رد ہونا درخواست میں نظر آتا ہے اور ای میل پر بھی آتا ہے۔</li></ol>'
             '<h3>مرحلہ 2 میں آپ کیا ایڈٹ کر سکتے ہیں</h3>'
             '<p>پہلا مرحلہ مکمل ہونے پر آپ کا ریکارڈ، نام اور پتہ سمیت، دوسرے مرحلے میں خود بخود آ جاتا ہے۔ اسے غور سے دیکھیں۔</p>'
             '<ul><li><b>ایڈٹ ہو سکتا ہے:</b> پتہ، فون نمبر، بلڈ گروپ اور قد۔</li><li><b>ایڈٹ نہیں ہو سکتا:</b> آپ کا نام، والد کا نام اور لائسنس کی کیٹیگری۔</li><li><b>صرف ایک پتہ:</b> جو پتہ آپ لکھیں گے وہی لائسنس پر چھپے گا اور وہیں لائسنس ڈیلیور ہو گا۔ پورٹل میں ڈیلیوری کے لیے الگ پتے کا کوئی آپشن نہیں، اس لیے ایسا پتہ لکھیں جہاں آپ کوریئر وصول کر سکیں۔</li></ul>'
             '<p>اگلے حصے بتاتے ہیں کہ ہر مرحلے میں کیا دیکھنا ہے تاکہ جائزہ منظوری پر ختم ہو۔</p>'),
            ("ڈرائیونگ لائسنس کی تصویر کے اصول: محکمہ کیا قبول کرتا ہے؟",
             '<p>پنجاب ڈرائیونگ لائسنس کی تصویر براہِ راست کھینچی ہوئی، سامنے سے سر اور کندھوں کی قریبی تصویر ہونی چاہیے، سادہ سفید پس منظر کے ساتھ، شناختی کارڈ کی تصویر جیسی۔ محکمہ سائیڈ پوز، چشمہ، ماسک، ٹوپی، سایہ، چمک اور کسی دوسری تصویر کی تصویر مسترد کر دیتا ہے۔</p>'
             '<p>تصویر نئی کھینچیں، فون کا کیمرہ آنکھوں کی سیدھ میں رکھیں اور دن کی روشنی میں کھڑکی کے سامنے کھڑے ہوں۔ کسی سے مدد لیں، کیونکہ سیلفی میں چہرہ اکثر ترچھا آ جاتا ہے۔ اپ لوڈ سے پہلے یہ نکات دیکھیں:</p>'
             '<ul><li><b>پس منظر:</b> سادہ سفید دیوار یا چادر، سر کے پیچھے سایہ نہ ہو۔</li><li><b>چہرہ:</b> کیمرے کی طرف سیدھا دیکھیں، آنکھیں کھلی اور صاف نظر آئیں، سر ترچھا یا مڑا ہوا نہ ہو۔</li><li><b>چہرے پر کچھ نہ ہو:</b> ماسک، ٹوپی، دھوپ کا چشمہ یا عام چشمہ نہیں، اور بال آنکھوں پر نہ ہوں۔</li><li><b>روشنی:</b> یکساں روشنی، چہرے یا چشمے پر چمک نہ ہو۔</li><li><b>فریمنگ:</b> سر اور اوپری کندھے، درمیان میں، اضافی سفید جگہ اور کالے کنارے کے بغیر۔</li><li><b>اصل تصویر:</b> براہِ راست کھینچی ہوئی، اسکرین شاٹ یا چھپی ہوئی تصویر کی تصویر نہیں۔</li></ul>'
             '<p>اسٹوڈیو کی پاسپورٹ سائز تصویر بھی چل سکتی ہے اگر پس منظر سادہ سفید اور تصویر صاف ہو۔ چھوٹی یا کھنچی ہوئی تصویر بھی مسترد ہوتی ہے، اس لیے اسکرین زوم کرنے کے بجائے برابر کراپ کریں۔</p>'),
            ("تصویر کا سائز: 500 KB سے بڑی فائل اپ لوڈ کیوں نہیں ہوتی؟",
             '<p>پنجاب ڈرائیونگ لائسنس کے اپ لوڈ صفحے پر 500 KB سے بڑی تصویر لگائیں تو ایرر آ جاتا ہے۔ آج کے فون کیمرے کئی ایم بی کی تصویر بناتے ہیں، اس لیے اپ لوڈ سے پہلے سائز کم کریں۔ تصویر، شناختی کارڈ اور لائسنس کی ہر فائل 500 KB سے کم رکھیں۔</p>'
             '<p>سب سے آسان طریقہ یہ ہے کہ پہلے کراپ کریں اور پھر سائز کم کریں۔ کراپ کی ہوئی تصویر پہلے ہی چھوٹی ہو جاتی ہے اور حد کے اندر لانے کے لیے ہلکی کمپریشن کافی ہوتی ہے۔</p>'
             '<ol><li>پہلے تصویر کو سر اور کندھوں تک کراپ کریں۔</li><li>فون یا کمپیوٹر میں فائل کی تفصیل کھول کر سائز دیکھیں۔</li><li>سائز 500 KB سے زیادہ ہو تو مفت امیج کمپریسر یا فون کا ری سائز آپشن استعمال کریں۔</li><li>سائز اور تصویر کا معیار دوبارہ دیکھیں، کیونکہ چہرہ صاف رہنا چاہیے۔</li><li>شناختی کارڈ اور لائسنس کی تصویروں کے ساتھ بھی یہی کریں، پھر اپ لوڈ کریں۔</li></ol>'
             '<div class="guide-tip"><b>مفید مشورہ:</b> معیار اتنا کم نہ کریں کہ شناختی کارڈ یا لائسنس کی تحریر پڑھی نہ جائے۔ صاف 400 KB کی تصویر دھندلی 100 KB کی تصویر سے بہتر ہے۔</div>'),
            ("مرحلہ 1: لائسنس نمبر اور اجرا کی تاریخ بالکل ویسے لکھیں جیسے چھپی ہے",
             '<p>پنجاب ڈرائیونگ لائسنس کی تجدید کے پہلے مرحلے میں شناختی کارڈ، لائسنس نمبر، لائسنس کے اجرا کی تاریخ، تجدید کی مدت اور یہ پوچھا جاتا ہے کہ پرانا لائسنس آپ کے پاس ہے یا نہیں۔ لائسنس نمبر یا اجرا کی تاریخ غلط ہو تو آپ آگے نہیں بڑھ سکتے اور کاغذات اپ لوڈ کا مرحلہ نہیں کھلتا۔ دونوں اپنے کارڈ سے بالکل ویسے لکھیں۔</p>'
             '<p>پورٹل دوسرا مرحلہ، جہاں کاغذات اپ لوڈ ہوتے ہیں، تبھی کھولتا ہے جب پہلا حصہ درست بھرا ہو۔ لائسنس نمبر یا اجرا کی تاریخ ریکارڈ سے نہ ملے تو سسٹم آپ کا ڈیٹا نہیں نکال پاتا اور آپ جاری نہیں رکھ سکتے۔</p>'
             '<ul><li><b>شناختی کارڈ:</b> آپ کا اپنا 13 ہندسوں کا نمبر۔</li><li><b>لائسنس نمبر:</b> بالکل ویسے جیسے کارڈ پر چھپا ہے۔</li><li><b>لائسنس کے اجرا کی تاریخ:</b> وہ تاریخ جو لائسنس پر لکھی ہے، آج کی تاریخ یا ختم ہونے کی تاریخ نہیں۔</li><li><b>تجدید کی مدت:</b> جتنے سال کے لیے کرانا ہے وہ منتخب کریں۔</li><li><b>پرانا لائسنس پاس ہے:</b> اپنی صورتحال کے مطابق جواب منتخب کریں۔ لائسنس گم ہو تو اپ لوڈ کے مرحلے میں گمشدگی رپورٹ درکار ہوتی ہے۔</li></ul>'
             '<div class="guide-table-wrap"><table class="guide-table"><thead><tr><th scope="col">نمبر کی قسم</th><th scope="col">مثال (فرضی)</th><th scope="col">کیسے لکھیں</th></tr></thead><tbody><tr><td><strong>نیا لائسنس</strong></td><td><span class="ltr">RI-24-10234</span></td><td>حروف، سال اور سیریل ڈیش کے ساتھ، بالکل چھپے ہوئے کی طرح</td></tr><tr><td><strong>پرانا لائسنس</strong></td><td><span class="ltr">123456</span></td><td>صرف ہندسے، بالکل چھپے ہوئے کی طرح</td></tr></tbody></table></div>'
             '<p>نئے نمبر میں حروف ضلع کا کوڈ ہیں (ہر ضلع کا اپنا کوڈ ہوتا ہے، مثلاً راولپنڈی کے لیے RI اور جہلم کے لیے JM)، دو ہندسے سال ہیں اور آخری حصہ سیریل ہے۔ سیریل ہر سال دوبارہ 1 سے شروع ہوتا ہے، اس لیے چھوٹا سیریل معمول کی بات ہے۔ صفر شامل نہ کریں اور ترتیب نہ بدلیں۔</p>'
             '<ul><li><b>غلط:</b> بڑے حروف کی جگہ چھوٹے حروف۔</li><li><b>غلط:</b> ڈیش ہٹا دینا۔</li><li><b>غلط:</b> ضلع اور سال چھوڑ کر صرف سیریل لکھنا۔</li><li><b>درست:</b> اپنے کارڈ سے ہر حرف اسی ترتیب میں نقل کرنا۔</li></ul>'),
            ("کاغذات کی غلطیاں: شناختی کارڈ، پرانا لائسنس اور پتہ",
             '<p>رد ہونے والی درخواستوں میں اکثر دھندلا شناختی کارڈ، کٹی یا ایڈٹ کی ہوئی پرانے لائسنس کی تصویر، اصل کی جگہ رنگین فوٹو کاپی، یا نامکمل پتہ ہوتا ہے۔ آگے اور پیچھے کی اصل، صاف اور لینڈ اسکیپ تصویریں اپ لوڈ کریں اور پتے میں ضلع ضرور لکھیں۔</p>'
             '<p>ہر اپ لوڈ کو ایک شخص خود دیکھتا ہے، اس لیے مکمل اسکین سے زیادہ صاف اور پڑھی جانے والی تصویر اہم ہے۔ ہر دستاویز کے لیے یہ نکات دیکھیں۔</p>'
             '<ul><li><b>شناختی کارڈ اور پرانا لائسنس:</b> اصل کارڈ کی آگے اور پیچھے کی تصویر، قریب سے کراپ کی ہوئی، چاروں کونے نظر آئیں۔</li><li><b>کوئی ایڈٹ نہیں:</b> رنگ، فلٹر یا برائٹنس نہ بدلیں، اور رنگین فوٹو کاپی یا اس کا اسکین اپ لوڈ نہ کریں۔</li><li><b>انداز:</b> تصویر لینڈ اسکیپ میں ہو، تحریر سیدھی اور پڑھی جانے والی ہو۔</li><li><b>پتہ:</b> یہی پتہ لائسنس پر چھپتا ہے اور اسی پر ڈیلیوری ہوتی ہے۔ مکمل موجودہ پتہ لکھیں اور ضلع شامل کریں۔ شہر میں مکان، گلی، علاقہ یا بلاک، تحصیل اور ضلع؛ گاؤں میں گاؤں، ڈاک خانہ، تحصیل اور ضلع۔</li><li><b>گمشدگی رپورٹ:</b> اصل لائسنس گم ہو تو اصل گمشدگی رپورٹ لگائیں، فوٹو کاپی نہیں، پولیس کی مہر پڑھی جائے، آپ کا نام اور شناختی کارڈ یا لائسنس نمبر نظر آئے، تصویر لینڈ اسکیپ میں ہو۔</li></ul>'
             '<p>لائسنس مدت ختم ہونے سے پہلے آخری سال میں گم ہوا ہو تو ڈپلیکیٹ کے بجائے تجدید کی درخواست دیں اور گمشدگی رپورٹ لگائیں۔ آپ کے کیس کے لیے کون سی سروس درست ہے، یہ <a href="/ur/services/renewal-of-regular-license/">لائسنس کی تجدید</a> اور <a href="/ur/services/duplicate-driving-license/">ڈپلیکیٹ ڈرائیونگ لائسنس</a> کے صفحات میں دیکھیں۔</p>'),
            ("میڈیکل فٹنس سرٹیفیکیٹ (فارم بی): پنجاب میں کسے درکار ہے؟",
             '<p>پنجاب میں ہر کمرشل لائسنس (LTV، HTV اور PSV) اور 50 سال یا اس سے زیادہ عمر کے ہر درخواست گزار کو، لائسنس کی کیٹیگری کوئی بھی ہو، میڈیکل فٹنس سرٹیفیکیٹ فارم بی درکار ہوتا ہے۔ مہروں اور ڈاکٹر کی تفصیلات کے بغیر فارم بی رد ہونے کی عام وجہ ہے۔</p>'
             '<p>فارم کی تصویر لینے سے پہلے ڈاکٹر سے اسے مکمل کروائیں۔ تیار فارم کو اس فہرست سے ملا لیں، کیونکہ کوئی ایک مہر یا تفصیل کم ہو تو محکمہ درخواست واپس بھیج سکتا ہے۔</p>'
             '<ul><li><b>دو مہریں:</b> ڈاکٹر کی ایک مہر آدھی آپ کی تصویر پر اور آدھی کاغذ پر، اور اس کے سامنے دوسری مہر جس پر ڈاکٹر کا نام پڑھا جائے۔</li><li><b>ڈاکٹر کی تفصیلات:</b> ڈاکٹر کا شناختی کارڈ نمبر اور رجسٹریشن (RMP) نمبر صاف لکھا ہو۔</li><li><b>آپ کی تفصیلات:</b> شناختی کارڈ کے مطابق پورا نام۔</li><li><b>تاریخ:</b> میڈیکل کی تاریخ لکھیں۔ بعض اضلاع میں یہ ضروری ہے، اس لیے ہر بار لکھیں۔</li><li><b>بلڈ گروپ:</b> ضرور لکھوائیں، کیونکہ یہ لائسنس پر چھپتا ہے۔ شناختی نشان کا خانہ کوئی نہ ہو تو خالی چھوڑا جا سکتا ہے۔</li><li><b>تصویر کا معیار:</b> پورا فارم لینڈ اسکیپ میں ہو، مہریں اور تحریر پڑھی جائے۔</li></ul>'
             f'<p>فارم ہماری <a href="{_RJ_FORMB}" download>فارم بی PDF</a> سے ڈاؤن لوڈ کریں یا <a href="/ur/downloads/">فارمز اور ڈاؤن لوڈز</a> کا صفحہ دیکھیں۔ اسے ہمیشہ سرکاری DLIMS سائٹ کے موجودہ فارم سے ملا لیں۔</p>'
             f'<div class="row"><a class="btn y" data-ga-event="form_download" href="{_RJ_FORMB}" download>فارم بی PDF ڈاؤن لوڈ کریں</a></div>'),
            ("آپ کی پرانی درخواست پراسیس میں ہے: دوبارہ درخواست کیوں نہیں بنتی؟",
             '<p>ایرر "آپ کی پرانی درخواست پراسیس میں ہے" سیلف سروس اور فیسیلیٹیٹر، دونوں طرح کی درخواستوں میں آتا ہے۔ PSID بن جانے کے بعد آپ اسی لائسنس کے لیے دوبارہ آن لائن درخواست نہیں دے سکتے۔ اسی اکاؤنٹ اور اسی درخواست سے نیا PSID بنائیں، یا پولیس خدمت مرکز یا ٹریفک آفس جائیں۔</p>'
             '<p>یہ ان عام ترین ایررز میں سے ہے جو ہم دیکھتے ہیں۔ بہت سے لوگ رد ہونے یا PSID ادا نہ ہونے کے بعد دوبارہ درخواست دینے کی کوشش کرتے ہیں، اور پورٹل پرانا کیس بند ہونے تک نئی درخواست روک دیتا ہے۔</p>'
             '<ul><li><b>ایک وقت میں ایک کیس:</b> پچھلی درخواست پراسیس میں ہو تو اسی لائسنس کی نئی درخواست نہیں بنتی۔</li><li><b>PSID ادا ہو یا نہ ہو:</b> کوئی فرق نہیں پڑتا۔ پرانا کیس پہلے کلیئر ہونا ضروری ہے۔</li><li><b>وہی اکاؤنٹ، نیا PSID:</b> دوبارہ ادائیگی کرنی ہو تو اسی اکاؤنٹ میں اسی درخواست سے نیا PSID بنائیں۔ نئی درخواست شروع نہ کریں۔</li><li><b>دوسرا اکاؤنٹ نہ بنائیں:</b> نیا اکاؤنٹ یا دوسری آئی ڈی اس رکاوٹ کو نہیں ہٹاتی۔</li><li><b>پاس ورڈ بھول گئے یا اکاؤنٹ کھو گیا:</b> آخری درخواست پراسیس میں ہو تو آپ دوبارہ آن لائن درخواست نہیں دے سکتے۔ تجدید کے لیے پولیس خدمت مرکز یا ٹریفک آفس جائیں۔</li></ul>'
             '<p>پہلی درخواست کے بعد اپنی لاگ ان تفصیلات محفوظ رکھیں، کیونکہ کھلے کیس پر گھر بیٹھے کام کرنے کا یہی واحد طریقہ ہے۔</p>'),
            ("رد ہونے والی ڈرائیونگ لائسنس درخواست کیسے درست کریں؟",
             '<p>پنجاب میں رد ہونے والی ڈرائیونگ لائسنس درخواست درست کرنے کے لیے درخواست میں نظر آنے والا یا ای میل پر آنے والا اعتراض پڑھیں، صرف وہی چیز درست کریں جس کا ذکر ہے، اور دوبارہ جمع کروائیں۔ قبول شدہ کاغذات نہ بدلیں۔ دوبارہ جمع کروانے سے پہلے تصویر، سائز، لائسنس نمبر اور فارم بی پھر دیکھ لیں۔</p>'
             '<ol><li><b>اعتراض پڑھیں:</b> درخواست اور ای میل کھول کر وہ چیز نوٹ کریں جو محکمے نے بتائی ہے۔</li><li><b>صرف وہی چیز درست کریں:</b> تصویر دوبارہ کھینچیں، سائز کم کریں، نمبر درست لکھیں یا فارم بی دوبارہ بنوائیں۔</li><li><b>باقی چیک کریں:</b> اس گائیڈ کی چیک لسٹ سے دوسری غلطی پکڑ لیں تاکہ دوسرا چکر نہ لگے۔</li><li><b>دوبارہ جمع کروائیں:</b> درست فائل اپ لوڈ کریں اور دیکھیں کہ درخواست کا اسٹیٹس بدلا یا نہیں۔</li><li><b>نتیجہ ٹریک کریں:</b> پیش رفت <a href="/ur/guides/how-to-track-driving-license-in-punjab/">لائسنس ٹریک کرنے کی گائیڈ</a> سے دیکھیں۔</li></ol>'
             '<p>اعتراض سمجھ نہ آئے تو واٹس ایپ پر اسکرین شاٹ بھیجیں، ہم بتا دیں گے کہ کون سی چیز درست کرنی ہے۔ حتمی منظوری ہمیشہ متعلقہ محکمے کے پاس ہے۔</p>'),
            ("دوبارہ رد ہو گئی؟ دو بار دوبارہ جمع کروانے کا موقع، پھر دفتر کا چکر",
             '<p>پنجاب میں آن لائن درخواست دینے والے شہری کو کل تین کوششیں ملتی ہیں: پہلی بار جمع کروانا اور رد ہونے کے بعد دو مزید مواقع۔ تیسری کوشش کے بعد بھی رد ہو جائے تو درخواست گزار کو کیس دوبارہ جمع کروانے کے لیے کسی بھی پولیس خدمت مرکز یا ٹریفک آفس جانا پڑتا ہے۔</p>'
             '<p>چونکہ کوششیں محدود ہیں، درست کی ہوئی فائل جلدی میں جمع نہ کروائیں۔ دوبارہ جمع کروانے سے پہلے اس گائیڈ کی چیک لسٹ سے ہر چیز دیکھ لیں تاکہ ہر کوشش کام آئے۔</p>'
             '<ol><li><b>پہلی کوشش:</b> رد ہو جائے تو اعتراض پڑھیں اور صرف بتائی گئی چیز نہیں، ہر وہ چیز درست کریں جس پر رد ہو سکتا ہے۔</li><li><b>دوسری اور تیسری کوشش:</b> پہلی بار رد ہونے کے بعد دو مزید مواقع ملتے ہیں۔ ہر بار پوری فائل دوبارہ چیک کریں۔</li><li><b>تیسری کوشش کے بعد رد ہونا:</b> اصل کاغذات لے کر کسی بھی پولیس خدمت مرکز یا ٹریفک آفس جائیں اور کیس وہیں دوبارہ جمع کروائیں۔</li></ol>'
             '<p>کاؤنٹر کے قواعد دفتر کے لحاظ سے تھوڑے مختلف ہو سکتے ہیں، اس لیے اصل شناختی کارڈ، پرانا لائسنس، تصویر اور (اگر لاگو ہو) فارم بی ساتھ لے جائیں۔ آخری کوشش سے پہلے دوسری نظر چاہیے تو فائلیں ہمیں واٹس ایپ پر بھیج دیں۔</p>' + _RJ_CTA),
            ("آن لائن جمع کروانے سے پہلے اپنے کاغذات چیک کروائیں",
             '<p>رجسٹرڈ فیسیلیٹیٹر جمع کروانے سے پہلے آپ کی تصویر، فائلوں کا سائز، لائسنس نمبر، شناختی کارڈ، گمشدگی رپورٹ اور فارم بی چیک کر سکتا ہے، تاکہ درخواست کسی چھوٹی غلطی پر واپس نہ آئے۔ دستک آن لائن ڈاکومنٹ فیسیلیٹیشن پورے پنجاب میں آن لائن اور گوجرخان اور راولپنڈی میں گھر پر مدد دیتی ہے۔</p>'
             '<p>سینکڑوں شہریوں کے ساتھ کام میں تقریباً ہر واپس آنے والی درخواست انہی نکات میں سے کسی ایک کی وجہ سے آتی ہے، اور غلطی پکڑ میں آ جائے تو زیادہ تر چند منٹ میں ٹھیک ہو جاتی ہے۔ ہم کچھ بھی جمع کروانے سے پہلے واٹس ایپ پر آپ کی تصویریں محکمے کی شرائط کے مطابق چیک کرتے ہیں اور بتاتے ہیں کہ کیا درست کرنا ہے۔</p>'
             f'<p>پہلے ہمارے <a href="{_RJ_CALC}">پنجاب ڈرائیونگ لائسنس فیس کیلکولیٹر</a> سے سرکاری فیس کا اندازہ لگائیں، پھر واٹس ایپ پر پیغام کریں۔ سروس کی تصدیق کے بعد کاغذات چیک کے لیے بھیجیں۔ متعلقہ گائیڈز: <a href="/ur/guides/punjab-driving-license-renewal-online/">لائسنس کی تجدید آن لائن</a> اور <a href="/ur/guides/punjab-e-license-download/">ای لائسنس ڈاؤن لوڈ</a>۔</p>'),
        ]),
        hero=("/assets/driving-license-application-rejected-punjab-dastak-90807.webp", _RJ_HERO_ALT),
        related=(R["renew_guide"], R["track"], R["renew"], ("/ur/services/duplicate-driving-license/", "ڈپلیکیٹ ڈرائیونگ لائسنس", "گم یا خراب لائسنس کی جگہ نیا کارڈ"), R["calc"]),
        sources=(("https://dlims.punjab.gov.pk/", "پنجاب DLIMS (سرکاری)"), ("https://dastak.punjab.gov.pk/", "سرکاری دستک پورٹل"))),
    faq_h2="ڈرائیونگ لائسنس رد ہونے کے بارے میں عام سوالات",
    faqs=[
        ("پنجاب میں میری ڈرائیونگ لائسنس کی درخواست کیوں مسترد ہوئی؟", "محکمہ چھوٹی دستاویزی غلطیوں پر درخواست واپس کرتا ہے: اصولوں کے خلاف تصویر، 500 KB سے بڑی فائل، غیر واضح شناختی کارڈ یا لائسنس کی تصویر، یا نامکمل میڈیکل فارم بی۔ غلط لائسنس نمبر یا اجرا کی تاریخ رد نہیں ہوتی، پہلے مرحلے پر ہی روک دیتی ہے۔ درخواست میں نظر آنے والا اعتراض اس چیز کا نام بتاتا ہے۔"),
        ("پنجاب ڈرائیونگ لائسنس پورٹل کون سی تصویر قبول کرتا ہے؟", "براہِ راست کھینچی ہوئی، سامنے سے سر اور کندھوں کی قریبی تصویر، سادہ سفید پس منظر پر، آنکھیں صاف نظر آئیں۔ چشمہ، ماسک، ٹوپی، سایہ، چمک، سائیڈ پوز اور چھپی ہوئی تصویر کی تصویر مسترد ہوتی ہے۔"),
        ("لائسنس اپ لوڈ کے لیے فائل کا سائز کتنا ہو؟", "500 KB سے بڑی فائل پر پورٹل میں ایرر آتا ہے۔ پہلے تصویر کراپ کریں، پھر اتنا کمپریس کریں کہ ہر فائل 500 KB سے کم رہے اور چہرہ اور کارڈ کی تحریر صاف رہے۔"),
        ("ڈرائیونگ لائسنس نمبر اور اجرا کی تاریخ درست کیسے لکھوں؟", "تجدید کے پہلے مرحلے میں شناختی کارڈ، لائسنس نمبر اور اجرا کی تاریخ لکھی جاتی ہے۔ نمبر بالکل ویسے لکھیں جیسے چھپا ہے، بڑے حروف اور ڈیش کے ساتھ، اور تاریخ وہی جو کارڈ پر ہے۔ دونوں میں سے کوئی غلط ہو تو آپ اپ لوڈ کے مرحلے تک نہیں پہنچ سکتے۔"),
        ("پنجاب میں میڈیکل سرٹیفیکیٹ (فارم بی) کسے چاہیے؟", "ہر کمرشل لائسنس (LTV، HTV اور PSV) اور 50 سال یا اس سے زیادہ عمر کے ہر درخواست گزار کو فارم بی چاہیے۔ مہریں، ڈاکٹر کی تفصیلات اور میڈیکل کی تاریخ لکھی اور پڑھی جانے والی ہو۔"),
        ("مجھے کیسے پتہ چلے گا کہ درخواست رد ہوئی؟", "رد ہونے کی اطلاع آپ کی درخواست کے اندر نظر آتی ہے اور آپ کی ای میل پر بھی آتی ہے۔ دونوں دیکھیں، لکھا ہوا اعتراض پڑھیں، وہی چیز درست کریں اور دوبارہ جمع کروائیں۔"),
        ("رد ہونے والی ڈرائیونگ لائسنس درخواست پر کل کتنی کوششیں ملتی ہیں؟", "کل تین کوششیں ملتی ہیں: پہلی بار جمع کروانا اور رد ہونے کے بعد دو مزید مواقع۔ تیسری کوشش کے بعد بھی رد ہو جائے تو کیس دوبارہ جمع کروانے کے لیے کسی بھی پولیس خدمت مرکز یا ٹریفک آفس جائیں۔"),
        ("\"آپ کی پرانی درخواست پراسیس میں ہے\" کا کیا مطلب ہے؟", "یہ ایرر سیلف سروس اور فیسیلیٹیٹر، دونوں طرح کی درخواستوں میں آتا ہے۔ PSID بن جانے کے بعد آپ اسی لائسنس کے لیے دوبارہ آن لائن درخواست نہیں دے سکتے۔ اسی اکاؤنٹ اور اسی درخواست سے نیا PSID بنائیں، یا پولیس خدمت مرکز یا ٹریفک آفس جائیں۔"),
        ("پاس ورڈ بھول گیا یا اکاؤنٹ کھو گیا، کیا دوبارہ آن لائن درخواست دے سکتا ہوں؟", "نہیں۔ آخری درخواست پراسیس میں ہو تو آپ دوبارہ آن لائن درخواست نہیں دے سکتے۔ تجدید کے لیے پولیس خدمت مرکز یا ٹریفک آفس جائیں۔"),
        ("کیا ڈیلیوری کا پتہ لائسنس پر چھپے پتے سے مختلف ہو سکتا ہے؟", "نہیں۔ پورٹل میں صرف ایک پتہ ہوتا ہے۔ وہی آپ کے لائسنس پر چھپتا ہے اور لائسنس اسی پتے پر ڈیلیور ہوتا ہے۔ مرحلہ 2 میں پتہ، فون نمبر، بلڈ گروپ اور قد ایڈٹ ہو سکتے ہیں، مگر نام، والد کا نام اور لائسنس کی کیٹیگری نہیں۔"),
        ("کیا دستک آن لائن ڈاکومنٹ فیسیلیٹیشن درخواست سے پہلے میرے کاغذات چیک کر سکتی ہے؟", "جی ہاں۔ ہم جمع کروانے سے پہلے واٹس ایپ پر آپ کی تصویر، فائلوں کا سائز، لائسنس نمبر اور کاغذات چیک کرتے ہیں اور بتاتے ہیں کہ کیا درست کرنا ہے۔ منظوری کا فیصلہ ہمیشہ متعلقہ محکمہ کرتا ہے۔"),
    ]))

_PC = "/ur/guides/punjab-police-character-certificate-online/"
_PC_X = 'target="_blank" rel="noopener noreferrer"'
_PC_SVC = "/ur/services/character-certificate/"
_PC_GPV = "/ur/services/general-police-verification/"
_PC_WA = "https://wa.me/923455583530?text=Assalam%20o%20Alaikum.%20Mujhe%20Facilitator%20Code%2090807%20ke%20sath%20police%20character%20certificate%20banwana%20hai."
_PC_HERO_ALT = "پنجاب پولیس کریکٹر سرٹیفیکیٹ کی گائیڈ کا پوسٹر، پورے پنجاب میں آن لائن مدد، دستک آن لائن ڈاکومنٹ فیسیلیٹیشن (رجسٹرڈ فیسیلیٹیٹر کوڈ 90807)"
_PC_CTA_TOP = (f'<div class="card quick guide-cta"><b>تھانے یا خدمت مرکز جائے بغیر پولیس کریکٹر سرٹیفیکیٹ چاہیے؟</b><p>رجسٹرڈ فیسیلیٹیٹر کوڈ {CODE} کے ساتھ بک کریں: واٹس ایپ پر دستاویزات کی مفت جانچ، بشمول پاسپورٹ اور اتھارٹی لیٹر۔</p>'
               f'<div class="row"><a class="btn g" data-ga-event="guide_whatsapp_click" href="{_PC_WA}">واٹس ایپ {PHONE}</a><a class="btn o" data-ga-event="guide_calculator_click" href="{_PC_SVC}">سروس کی تفصیل</a></div></div>')
_PC_CTA_MID = (f'<div class="card quick guide-cta"><b>ویزا کی آخری تاریخ قریب ہے؟ جمع کروانے سے پہلے رجسٹرڈ فیسیلیٹیٹر سے فائل چیک کروائیں</b><p>مریم کی دستک کے رجسٹرڈ فیسیلیٹیٹر <b>محمد عثمان (کوڈ {CODE})</b> جمع کروانے سے پہلے آپ کا شناختی کارڈ، پاسپورٹ اور تصویر چیک کرتے ہیں، تاکہ کسی کمی کی وجہ سے کریکٹر سرٹیفیکیٹ نہ رکے۔</p>'
               f'<div class="row"><a class="btn g" data-ga-event="guide_whatsapp_click" href="{_PC_WA}">واٹس ایپ پر پوچھیں</a><a class="btn o" data-ga-event="guide_calculator_click" href="{_PC_SVC}">سروس کی تفصیل دیکھیں</a></div></div>')
_PC_IMG_APPLY = ('<figure class="guide-figure"><img src="/assets/police-character-certificate-online-punjab-dastak-90807.webp" width="1200" height="670" loading="lazy" decoding="async" '
                 'alt="گھر میں دستک ایپ والا فون پکڑے شخص جو پنجاب پولیس کریکٹر سرٹیفیکیٹ کے لیے آن لائن اپلائی کر رہا ہے، میز پر پاسپورٹ اور شناختی کارڈ"></figure>')
_PC_IMG_ABROAD = ('<figure class="guide-figure"><img src="/assets/police-character-certificate-from-abroad-authority-letter-dastak-90807.webp" width="1200" height="670" loading="lazy" decoding="async" '
                  'alt="پنجاب میں رشتہ دار دستخط شدہ اتھارٹی لیٹر اور پاسپورٹ پکڑے بیرون ملک موجود فیملی ممبر سے ویڈیو کال پر، پولیس کریکٹر سرٹیفیکیٹ کے لیے"></figure>')


def _pc_top(b):
    k = '</div>\n<nav class="guide-contents'
    assert b.count(k) == 1
    return b.replace(k, '</div>' + _PC_CTA_TOP + '\n<nav class="guide-contents', 1)


PAGES.append(dict(
    path="/guides/punjab-police-character-certificate-online/", kind="guide", main_class="service-detail page-shell", en_title="Punjab Police Character Certificate",
    faq_h2="پنجاب پولیس کریکٹر سرٹیفیکیٹ: اکثر پوچھے جانے والے سوالات", date="2027-01-01", published="2026-12-29", css=["/assets/guide-extras.css?v=4"],
    meta="اپ ڈیٹ: 1 جنوری 2027 · قواعد کی جانچ: 19 دسمبر 2026 · تحریر: محمد عثمان، رجسٹرڈ فیسیلیٹیٹر",
    title="پولیس کریکٹر سرٹیفیکیٹ آن لائن اپلائی پنجاب: مکمل طریقہ",
    desc="پنجاب پولیس کریکٹر سرٹیفیکیٹ آن لائن اپلائی کرنے کا طریقہ: دستاویزات، میعاد، بیرون ملک سے اتھارٹی لیٹر، PSID ادائیگی، اسٹیٹس اور آن لائن تصدیق۔",
    h1="پنجاب پولیس کریکٹر سرٹیفیکیٹ آن لائن: اپلائی کرنے کا طریقہ", eyebrow='<p class="eyebrow">پنجاب پولیس گائیڈ</p>',
    og="/assets/punjab-police-character-certificate-guide-dastak-90807-v2-og.jpg?v=2", og_alt=_PC_HERO_ALT,
    crumbs=[("گائیڈز", "/ur/guides/"), ("کریکٹر سرٹیفیکیٹ گائیڈ", _PC)],
    body=_pc_top(guide_body(
        "جی ہاں، آپ سرکاری دستک ایپ کے ذریعے آن لائن درخواست دے سکتے ہیں۔ پنجاب پولیس کریکٹر سرٹیفیکیٹ کے لیے سرکاری دستک ایپ میں پولیس کریکٹر سرٹیفیکیٹ چنیں، ڈور اسٹیپ ڈیلیوری یا سیلف سروس منتخب کریں، اور اصل شناختی کارڈ، پاسپورٹ اور سفید بیک گراؤنڈ والی لائیو تصویر اپ لوڈ کریں۔ "
        "اپلائی کرنے کے لیے ویزا اسٹیمپ ضروری نہیں۔ بیرون ملک موجود شخص اپنے خونی رشتہ دار کو تصدیق شدہ اتھارٹی لیٹر بھیجتا ہے۔ ایک PSID ادا کریں اور سرٹیفیکیٹ کوریئر سے آ جاتا ہے۔",
        [
            ("پولیس کریکٹر سرٹیفیکیٹ کیا ہے اور کس کو چاہیے؟",
             "<p class=\"answer-block\">پنجاب میں <b>پولیس کریکٹر سرٹیفیکیٹ</b> پنجاب پولیس کی سرکاری دستاویز ہے جو آپ کے پولیس ریکارڈ کی تصدیق کرتی ہے۔ یہ ویزا، بیرون ملک نوکری اور امیگریشن کے لیے چاہیے ہوتا ہے۔ پنجاب کے پتے والے شہری سرکاری دستک ایپ سے تھانے یا خدمت مرکز جائے بغیر آن لائن اپلائی کر سکتے ہیں۔</p>"
             "<p>سرٹیفیکیٹ پنجاب پولیس جاری کرتی ہے۔ درخواست حکومتِ پنجاب کے <b>مریم کی دستک</b> پروگرام کے تحت سرکاری <a href=\"https://dastak.punjab.gov.pk/\" " + _PC_X + ">دستک پورٹل</a> سے جاتی ہے، اور تیار سرٹیفیکیٹ کوریئر سے آپ کے پتے پر آتا ہے۔</p>"
             "<p>جو شہری ہم سے یہ سرٹیفیکیٹ بنواتے ہیں ان میں زیادہ تر کو ویزا فائل، بیرون ملک نوکری کی آفر، غیر ملکی یونیورسٹی میں داخلے یا امیگریشن کی درخواست کے لیے چاہیے ہوتا ہے۔</p>"
             "<p>اگر پاکستان کے اندر کسی ادارے نے پولیس چیک مانگا ہے تو شاید آپ کو <b>جنرل پولیس ویریفیکیشن</b> چاہیے۔ دونوں کا فرق اسی گائیڈ میں آگے ہے۔</p>"
             "<p>ویزا آفس اور آجر اکثر اس دستاویز کو پولیس کلیئرنس سرٹیفیکیٹ بھی کہتے ہیں۔ یہ جاری ہونے کی تاریخ سے 180 دن تک کارآمد رہتا ہے، جیسا کہ اس پر لکھا ہوتا ہے، اور مانگنے والا دفتر طے کرتا ہے کہ وہ کتنا تازہ ہونا چاہیے۔ 2026 میں ایک قومی پولیس سرٹیفیکیٹ سسٹم کا اعلان ہوا تھا، اس لیے آج کے مراحل کے لیے سرکاری دستک ایپ دیکھتے رہیں۔</p>"),
            ("پنجاب میں پولیس کریکٹر سرٹیفیکیٹ کے لیے دستاویزات",
             "<p class=\"answer-block\">پنجاب میں پولیس کریکٹر سرٹیفیکیٹ کے لیے اصل شناختی کارڈ، اصل پاسپورٹ اور سفید بیک گراؤنڈ والی لائیو تصویر چاہیے۔ اپلائی کرنے کے لیے ویزا اسٹیمپ ضروری نہیں۔ بیرون ملک موجود درخواست گزار کو تصدیق شدہ اتھارٹی لیٹر بھی چاہیے، جو پنجاب میں اس کا رشتہ دار جمع کرواتا ہے۔</p>"
             "<h3>پولیس کریکٹر سرٹیفیکیٹ کی چیک لسٹ</h3><ul class=\"checklist\">"
             "<li><b>اصل شناختی کارڈ:</b> کارآمد اور صاف، دونوں طرف کی اسکین۔</li>"
             "<li><b>اصل پاسپورٹ:</b> معلومات والا صفحہ، صاف اور درست۔</li>"
             ""
             "<li><b>لائیو تصویر:</b> سفید بیک گراؤنڈ، کندھوں تک، چہرہ صاف۔</li>"
             "<li><b>اتھارٹی لیٹر:</b> صرف اس صورت میں جب آپ بیرون ملک ہوں۔ اس کے اصول نیچے بیرون ملک والے حصے میں ہیں۔</li></ul>"
             "<p>اپلائی کرنے کے لیے ویزا اسٹیمپ کی ضرورت نہیں۔ سفارت خانے عموماً پہلے پولیس کریکٹر سرٹیفیکیٹ مانگتے ہیں اور اس کے بعد ویزا اسٹیمپ لگاتے ہیں۔ اگر آپ کو یقین نہ ہو تو سفارت خانے سے پوچھ لیں کہ اسے کون سی دستاویز چاہیے۔</p>"
             "<p>دوسرا عام مسئلہ میعاد ختم شناختی کارڈ ہے۔ پہلے شناختی کارڈ کی تجدید کروائیں، کیونکہ درخواست کے لیے کارآمد کارڈ ضروری ہے۔</p>"),
            ("پنجاب میں پولیس کریکٹر سرٹیفیکیٹ آن لائن اپلائی کرنے کا طریقہ",
             "<p class=\"answer-block\">پنجاب میں پولیس کریکٹر سرٹیفیکیٹ آن لائن اپلائی کرنے کے لیے سرکاری دستک ایپ کھولیں، پولیس کریکٹر سرٹیفیکیٹ چنیں، ڈور اسٹیپ ڈیلیوری منتخب کر کے فیسیلیٹیٹر کا کوڈ لکھیں۔ شناختی کارڈ، پاسپورٹ اور لائیو تصویر اپ لوڈ کریں، PSID ادا کریں، اور پنجاب پولیس کی منظوری کے بعد سرٹیفیکیٹ کوریئر سے آتا ہے۔</p>"
             "<ol><li><b>سرکاری دستک ایپ کھولیں</b> (مریم کی دستک) اور موبائل نمبر سے سائن ان کریں۔</li>"
             "<li><b>سروس چنیں:</b> پولیس کی سروسز میں سے پولیس کریکٹر سرٹیفیکیٹ منتخب کریں۔</li>"
             "<li><b>ڈور اسٹیپ ڈیلیوری منتخب کریں:</b> اس راستے پر رجسٹرڈ فیسیلیٹیٹر جمع کروانے سے پہلے فائل چیک کرتا ہے۔</li>"
             "<li><b>خود یا کسی کی طرف سے چنیں،</b> پھر فیسیلیٹیٹر کوڈ لکھیں۔ یہ مرحلہ ہماری <a href=\"/ur/guides/what-is-maryam-ki-dastak-facilitator-code/\">فیسیلیٹیٹر کوڈ گائیڈ</a> میں ہے۔</li>"
             "<li><b>دستاویزات اپ لوڈ کریں</b> جو اوپر کی فہرست میں ہیں۔</li>"
             "<li><b>PSID ادا کریں</b> جو سسٹم بناتا ہے، بینکنگ ایپ، جاز کیش یا ایزی پیسہ سے، اور رسید سنبھال کر رکھیں۔ <a href=\"/ur/guides/how-to-pay-psid-punjab/\">PSID ادا کرنے کا طریقہ</a> دیکھیں۔</li>"
             "<li><b>سرٹیفیکیٹ وصول کریں:</b> منظوری کے بعد کوریئر سے آپ کے پتے پر بھیجا جاتا ہے۔</li></ol>"
             + _PC_IMG_APPLY +
             "<p>آپ <b>سیلف سروس</b> چن کر کوڈ کے بغیر ہر مرحلہ خود بھی کر سکتے ہیں۔ ڈور اسٹیپ ڈیلیوری ان لوگوں کے لیے بہتر ہے جو پاسپورٹ اور تصویر پہلے چیک کروانا چاہتے ہیں، یا بیرون ملک موجود کسی کے لیے رشتہ دار اپلائی کر رہا ہو۔</p>"
             + _PC_CTA_MID),
            ("بیرون ملک سے کریکٹر سرٹیفیکیٹ: اتھارٹی لیٹر کے اصول",
             "<p class=\"answer-block\">پنجاب سے تعلق رکھنے والے اوورسیز پاکستانی وطن آئے بغیر پولیس کریکٹر سرٹیفیکیٹ لے سکتے ہیں۔ ان کا خونی رشتہ دار اتھارٹی لیٹر کے ساتھ اپلائی کرتا ہے، جس پر سفارت خانے کی مہر ہو یا جانے پہچانے دو معزز افراد کی تصدیق ہو۔ لیٹر میں بیرون ملک قیام کی مدت بھی لکھی ہونی چاہیے۔</p>"
             "<h3>اتھارٹی لیٹر میں کیا ہونا چاہیے</h3><ul class=\"checklist\">"
             "<li><b>رشتہ دار کا نام</b> جو اپلائی کرے گا، جیسے والد، والدہ، بھائی یا بہن۔</li>"
             "<li><b>آپ کا پورا نام، شناختی کارڈ نمبر اور پاسپورٹ نمبر۔</b></li>"
             "<li><b>بیرون ملک قیام کی مدت:</b> مثلاً پاکستان سے روانگی کی تاریخ۔</li>"
             "<li><b>تصدیق:</b> سفارت خانے کی مہر، یا آپ کو جاننے والے دو معزز افراد کے دستخط۔</li>"
             "<li><b>آپ کے دستخط</b> اور تاریخ۔</li></ul>"
             + _PC_IMG_ABROAD +
             f"<p>دستخط شدہ لیٹر کے ساتھ اپنے شناختی کارڈ اور پاسپورٹ کی صاف اسکین بھی رشتہ دار کو بھیجیں۔ بغیر تصدیق کا لیٹر، یا جس میں قیام کی مدت نہ لکھی ہو، اوورسیز فائلیں واپس آنے کی ایک عام وجہ ہے۔ آپ ہمارا <a href=\"/forms/punjab-police-character-authority-letter-dastak-90807.pdf\">نمونہ اتھارٹی لیٹر (PDF) ڈاؤن لوڈ</a> کر سکتے ہیں، اور پہلے اپنے سفارت خانے کی ہدایات بھی دیکھ لیں۔</p>"
             f"<p>ساتھ ہی بیرون ملک سے پنجاب کا ڈرائیونگ لائسنس بھی رینیو کروانا ہے؟ ہماری <a href=\"{R['abroad_guide'][0]}\">بیرون ملک سے لائسنس کی تجدید</a> والی گائیڈ دیکھیں۔</p>"),
            ("پولیس کریکٹر سرٹیفیکیٹ کی فیس اور PSID سے ادائیگی",
             "<p class=\"answer-block\">پنجاب میں پولیس کریکٹر سرٹیفیکیٹ کی فیس سرکاری دستک سسٹم کے بنائے گئے ایک PSID سے ادا ہوتی ہے۔ اس PSID میں سرکاری درخواست فیس اور سروس چارجز اکٹھے شامل ہوتے ہیں۔ یہ بینکنگ ایپ، جاز کیش یا ایزی پیسہ سے ادا کریں، اور سرٹیفیکیٹ کے پیسے کبھی کسی ذاتی اکاؤنٹ میں نہ بھیجیں۔</p>"
             f"<p>پرانی خبروں اور سوشل میڈیا پوسٹس میں لکھی فیس اب بدل چکی ہے، اس لیے ان پر بھروسہ نہ کریں۔ موجودہ کل رقم ہمارے <a href=\"{_PC_SVC}\">پولیس کریکٹر سرٹیفیکیٹ سروس کے صفحے</a> پر ہے، اور PSID پر لکھی رقم ہی حتمی ہوتی ہے۔</p>"
             "<ul><li><b>ایک ادائیگی:</b> تمام چارجز PSID میں شامل ہیں۔</li>"
             "<li><b>رسید رکھیں:</b> سرٹیفیکیٹ آنے تک PSID ادائیگی کی تصدیق سنبھال کر رکھیں۔</li>"
             "<li><b>ادائیگی سے پہلے:</b> پاسپورٹ اور اتھارٹی لیٹر تیار رکھیں، تاکہ ایسی درخواست کی ادائیگی نہ ہو جو آگے نہ بڑھ سکے۔</li></ul>"),
            ("پولیس کریکٹر سرٹیفیکیٹ: آن لائن تصدیق اور اسٹیٹس",
             "<p class=\"answer-block\">پنجاب پولیس کریکٹر سرٹیفیکیٹ آن لائن چیک کرنے کے لیے اس پر چھپا QR کوڈ سکین کریں یا پولیس خدمت مرکز کا سرکاری تصدیقی صفحہ استعمال کریں۔ آجر اور سفارت خانے بھی یہی جانچ کرتے ہیں۔ درخواست کا اسٹیٹس سرکاری دستک ایپ میں نظر آتا ہے، جو جاری شدہ سرٹیفیکیٹ کی تصدیق سے الگ ہے۔</p>"
             "<aside class=\"card guide-track-box\" aria-labelledby=\"track-box-title\"><h3 id=\"track-box-title\">چیک اور تصدیق (سرکاری لنکس)</h3><ul>"
             f"<li><b>سرٹیفیکیٹ کی تصدیق:</b> سرٹیفیکیٹ پر چھپا QR کوڈ سکین کریں، پھر سرکاری <a href=\"https://pkm.punjab.gov.pk/public/app/verification\" {_PC_X}>PKM تصدیقی صفحہ</a> استعمال کریں۔ سرٹیفیکیٹ پر لکھا ہوتا ہے کہ تصدیق QR کوڈ اور لنک دونوں سے کریں۔</li>"
             "<li><b>مرحلہ وار چیک:</b> ہماری گائیڈ دیکھیں: <a href=\"/ur/guides/verify-police-character-certificate-punjab/\">QR کوڈ سے پولیس کریکٹر سرٹیفیکیٹ آن لائن چیک کریں</a>۔</li>"
             "<li><b>صفحہ کیا پوچھتا ہے:</b> دستاویز کی قسم (کریکٹر سرٹیفیکیٹ)، ضلع، شناختی کارڈ، جس ملک کے لیے سرٹیفیکیٹ ہے وہ ملک، PKM نمبر اور جاری ہونے کی تاریخ۔</li>"
             f"<li><b>پولیس خدمت مرکز:</b> پولیس کی دیگر سروسز سرکاری <a href=\"https://pkm.punjab.gov.pk/\" {_PC_X}>PKM ویب سائٹ</a> پر ہیں۔</li>"
             "<li><b>محکمے کا وقت:</b> ہم بغیر تاخیر درخواست جمع کرواتے ہیں؛ محکمہ عموماً 3 سے 5 ورکنگ دن لیتا ہے، بعض اوقات 24 گھنٹوں میں۔ حتمی وقت پنجاب پولیس پر منحصر ہے۔</li></ul></aside>"
             "<p>بہت سے لوگ سرٹیفیکیٹ <b>ڈاؤن لوڈ</b> کرنے کا طریقہ تلاش کرتے ہیں۔ دستک ایپ میں درخواست مکمل ظاہر ہونے پر یہ PDF کی صورت میں ڈاؤن لوڈ ہو سکتا ہے، اور چھپی ہوئی کاپی کوریئر سے بھی آتی ہے۔ سرٹیفیکیٹ ملتے ہی تصدیقی صفحے پر اس کی تفصیل چیک کریں۔ کچھ میل نہ کھائے تو سفارت خانے میں جمع کروانے سے پہلے جاری کرنے والے دفتر سے رابطہ کریں۔</p>"),
            ("پولیس کریکٹر سرٹیفیکیٹ بمقابلہ جنرل پولیس ویریفیکیشن",
             "<span id=\"vs-general-police-verification\"></span><p class=\"answer-block\">پولیس کریکٹر سرٹیفیکیٹ پاکستان سے باہر استعمال کے لیے ہے، جیسے ویزا، بیرون ملک نوکری اور امیگریشن، اور اس کے لیے پاسپورٹ چاہیے۔ جنرل پولیس ویریفیکیشن پاکستان کے اندر استعمال کے لیے ہے، جیسے نوکری، کرایہ دار کی رجسٹریشن یا اسلحہ لائسنس۔ سفارت خانے کریکٹر سرٹیفیکیٹ مانگتے ہیں۔ دونوں 180 دن تک کارآمد ہیں۔</p>"
             "<div class=\"table-wrap\"><table><caption>پولیس کریکٹر سرٹیفیکیٹ اور جنرل پولیس ویریفیکیشن کا موازنہ</caption><thead><tr><th scope=\"col\">نکتہ</th><th scope=\"col\">پولیس کریکٹر سرٹیفیکیٹ</th><th scope=\"col\">جنرل پولیس ویریفیکیشن</th></tr></thead><tbody>"
             "<tr><td>بنیادی استعمال</td><td>ویزا، بیرون ملک نوکری، امیگریشن</td><td>پاکستان میں نوکری، کرایہ دار کی رجسٹریشن اور اسلحہ لائسنس</td></tr>"
             "<tr><td>پاسپورٹ</td><td>ضروری</td><td>ضروری نہیں</td></tr>"
             "<tr><td>شناختی دستاویز</td><td>اصل شناختی کارڈ</td><td>اصل شناختی کارڈ یا ب فارم</td></tr>"
             "<tr><td>درخواست گزار بیرون ملک ہو</td><td>رشتہ دار اتھارٹی لیٹر کے ساتھ اپلائی کرے</td><td>بیرون ملک سے اپلائی ہو سکتی ہے، صرف پاکستان میں قابلِ استعمال</td></tr>"
             "<tr><td>سفارت خانے میں قبولیت</td><td>جی ہاں، سفارت خانے مانگتے ہیں</td><td>نہیں</td></tr>"
             "<tr><td>میعاد</td><td>جاری ہونے سے 180 دن</td><td>جاری ہونے سے 180 دن</td></tr>"
             "<tr><td>ترسیل</td><td>کوریئر</td><td>کوریئر</td></tr></tbody></table></div>"
             f"<p>غلط سروس اپلائی کرنے سے فیس اور وقت دونوں ضائع ہوتے ہیں۔ جب پاکستان کا کوئی آجر، مالک مکان یا لائسنسنگ دفتر پولیس چیک مانگے تو <a href=\"{_PC_GPV}\">جنرل پولیس ویریفیکیشن</a> بک کریں۔</p>"),
            ("لاہور، راولپنڈی یا پنجاب کے کسی بھی شہر سے بغیر دفتر جائے اپلائی کریں",
             "<p class=\"answer-block\">پنجاب پولیس کریکٹر سرٹیفیکیٹ کے لیے لاہور، راولپنڈی، فیصل آباد، ملتان، گوجرخان یا پنجاب کے کسی بھی ضلع سے آن لائن اپلائی ہو سکتا ہے۔ دستک ایپ پورے صوبے کے لیے ہے، اس لیے دستاویزات اپ لوڈ اور PSID ادا کریں، اور سرٹیفیکیٹ تھانے جائے بغیر کوریئر سے آپ تک پہنچتا ہے۔</p>"
             "<p>جو لوگ <b>لاہور</b> یا <b>راولپنڈی میں پولیس کریکٹر سرٹیفیکیٹ</b> تلاش کرتے ہیں وہ اکثر خدمت مرکز کی قطار کا سوچتے ہیں۔ عام درخواستوں کے لیے دستک کا آن لائن طریقہ یہ چکر ختم کر دیتا ہے۔</p>"
             f"<p>ہمارا دفتر گوجرخان میں ہے اور ہم گوجرخان اور راولپنڈی میں گھر پر بھی مدد کرتے ہیں۔ پنجاب کے دوسرے شہروں کے شہری اور پنجاب سے تعلق رکھنے والے اوورسیز پاکستانی یہی سروس مکمل آن لائن بک کرتے ہیں۔ بکنگ کی تفصیل ہمارے <a href=\"{_PC_SVC}\">کریکٹر سرٹیفیکیٹ سروس</a> کے صفحے پر ہے۔</p>"
             "<p>اپلائی کرنے سے پہلے پاسپورٹ یا شناختی کارڈ گم ہو گیا؟ <a href=\"/ur/services/loss-report/\">گمشدگی رپورٹ</a> بھی دستک سے آن لائن بنتی ہے۔</p>"),
        ],
        hero=("/assets/punjab-police-character-certificate-guide-dastak-90807-v2.webp", _PC_HERO_ALT),
        related=(R["character"], ("/ur/services/general-police-verification/", "جنرل پولیس ویریفیکیشن", "پاکستان میں نوکری اور داخلے کے لیے"), ("/ur/services/loss-report/", "گمشدگی رپورٹ", "گمشدہ دستاویزات کی آن لائن رپورٹ"), R["abroad_guide"], R["contact"], R["faq"]),
        sources=(("https://dastak.punjab.gov.pk/", "سرکاری دستک پورٹل (مریم کی دستک)"), ("https://pkm.punjab.gov.pk/", "پنجاب پولیس خدمت مرکز (سرکاری)"), ("https://pkm.punjab.gov.pk/public/app/verification", "PKM سرٹیفیکیٹ تصدیق (سرکاری)")))),
    faqs=[
        ("پنجاب میں پولیس کریکٹر سرٹیفیکیٹ آن لائن کیسے اپلائی کریں؟",
         "سرکاری دستک ایپ کھولیں، پولیس کریکٹر سرٹیفیکیٹ چنیں، ڈور اسٹیپ ڈیلیوری منتخب کر کے رجسٹرڈ فیسیلیٹیٹر کا کوڈ لکھیں۔ اصل شناختی کارڈ، پاسپورٹ اور سفید بیک گراؤنڈ والی لائیو تصویر اپ لوڈ کریں، بیرون ملک ہوں تو اتھارٹی لیٹر لگائیں، اور PSID ادا کریں۔ سرٹیفیکیٹ کوریئر سے آتا ہے۔"),
        ("پولیس کریکٹر سرٹیفیکیٹ کے لیے کون سی دستاویزات چاہئیں؟",
         "اصل شناختی کارڈ، اصل پاسپورٹ اور سفید بیک گراؤنڈ پر کندھوں تک کی لائیو تصویر۔ ویزا اسٹیمپ ضروری نہیں۔ بیرون ملک موجود شخص کو اپلائی کرنے والے رشتہ دار کے لیے تصدیق شدہ اتھارٹی لیٹر بھی چاہیے۔"),
        ("کیا پولیس کریکٹر سرٹیفیکیٹ کے لیے ویزا اسٹیمپ ضروری ہے؟",
         "جی نہیں۔ اپلائی کرنے کے لیے ویزا اسٹیمپ ضروری نہیں۔ سفارت خانے ویزا لگانے سے پہلے پولیس کریکٹر سرٹیفیکیٹ مانگتے ہیں، اس لیے جب سفارت خانہ مانگے تب اپلائی کریں۔ سفارت خانے سے پوچھ لیں کہ اسے کون سی دستاویز چاہیے اور وہ کتنی تازہ ہو۔"),
        ("پنجاب میں پولیس کریکٹر سرٹیفیکیٹ کتنے دن میں بنتا ہے؟",
         "ہم بغیر تاخیر درخواست جمع کرواتے ہیں۔ محکمہ عموماً 3 سے 5 ورکنگ دن لیتا ہے، بعض اوقات 24 گھنٹوں میں، اور حتمی وقت پنجاب پولیس پر منحصر ہے۔ منظوری کے بعد سرٹیفیکیٹ کوریئر سے بھیجا جاتا ہے، اس لیے ترسیل کا وقت آپ کے پتے پر منحصر ہے۔"),
        ("کیا پولیس کریکٹر سرٹیفیکیٹ آن لائن ٹریک ہو سکتا ہے؟",
         "آن لائن ٹریکنگ کا کوئی الگ صفحہ نہیں ہے۔ درخواست کا اسٹیٹس سرکاری دستک ایپ میں نظر آتا ہے، مثلاً محکمے کے پاس زیرِ التوا (Pending from Department) اور بعد میں مکمل (Completed)۔ اگر آپ نے ہمارے ذریعے بک کروایا ہے تو واٹس ایپ پر پیغام بھیجیں، ہم اسٹیٹس چیک کر دیں گے۔"),
        ("کیا پولیس کریکٹر سرٹیفیکیٹ ڈاؤن لوڈ کیا جا سکتا ہے؟",
         "جی ہاں۔ دستک ایپ میں درخواست مکمل ظاہر ہونے پر سرٹیفیکیٹ PDF کی صورت میں ڈاؤن لوڈ ہو سکتا ہے۔ اگر بکنگ ہم نے کی ہو تو ہم آپ کو PDF بھیج دیتے ہیں۔ چھپی ہوئی کاپی کوریئر سے بھی آتی ہے۔"),
        ("میرا پولیس کریکٹر سرٹیفیکیٹ لیٹ کیوں ہے؟",
         "انٹرنیٹ کی خرابی یا تھانے میں کارروائی کی وجہ سے دیر ہو سکتی ہے۔ دھندلی تصویر، نام میں فرق یا پاسپورٹ کی غلط معلومات جیسی غلطی پر دوبارہ درخواست دینی پڑ سکتی ہے۔ محکمہ عموماً 3 سے 5 ورکنگ دن لیتا ہے، بعض اوقات 24 گھنٹوں میں۔"),
        ("کیا پاسپورٹ کے بغیر پولیس کریکٹر سرٹیفیکیٹ بن سکتا ہے؟",
         "جی نہیں۔ پولیس کریکٹر سرٹیفیکیٹ کے لیے پاسپورٹ ضروری ہے۔ پاکستان کے اندر استعمال ہونے والی جنرل پولیس ویریفیکیشن کے لیے پاسپورٹ ضروری نہیں۔"),
        ("پنجاب میں پولیس کریکٹر سرٹیفیکیٹ کی فیس کتنی ہے؟",
         "سرکاری درخواست فیس سمیت تمام چارجز سرکاری دستک سسٹم کے بنائے گئے ایک PSID سے اکٹھے ادا ہوتے ہیں۔ اپلائی کرنے سے پہلے قابلِ ادائیگی کل رقم سرکاری PSID پر دیکھیں یا واٹس ایپ پر پوچھیں۔ کبھی ذاتی اکاؤنٹ میں پیسے نہ بھیجیں۔"),
        ("کیا بیرون ملک رہتے ہوئے پولیس کریکٹر سرٹیفیکیٹ بن سکتا ہے؟",
         "جی ہاں۔ پنجاب میں موجود خونی رشتہ دار، جیسے والد، والدہ، بھائی یا بہن، اتھارٹی لیٹر کے ساتھ آپ کے لیے اپلائی کر سکتا ہے۔ لیٹر پر آپ کے سفارت خانے کی مہر ہو یا آپ کو جاننے والے دو معزز افراد کی تصدیق ہو، اور اس میں بیرون ملک قیام کی مدت لکھی ہو۔"),
        ("پولیس کریکٹر سرٹیفیکیٹ آن لائن کیسے چیک کریں؟ (Character certificate online check)",
         "سرٹیفیکیٹ پر چھپا QR کوڈ سکین کریں، یا pkm.punjab.gov.pk پر پولیس خدمت مرکز کا سرکاری تصدیقی صفحہ کھولیں۔ صفحہ دستاویز کی قسم، ضلع، شناختی کارڈ، متعلقہ ملک، PKM نمبر اور جاری ہونے کی تاریخ پوچھتا ہے۔ آجر یا سفارت خانہ بھی یہی جانچ کر سکتا ہے۔ ریکارڈ میل نہ کھائے تو جاری کرنے والے پولیس دفتر سے رابطہ کریں۔"),
        ("کریکٹر سرٹیفیکیٹ اور جنرل پولیس ویریفیکیشن میں کیا فرق ہے؟",
         "پولیس کریکٹر سرٹیفیکیٹ پاکستان سے باہر استعمال کے لیے ہے، جیسے ویزا، بیرون ملک نوکری اور امیگریشن، اور اس میں پاسپورٹ چاہیے۔ جنرل پولیس ویریفیکیشن پاکستان کے اندر استعمال کے لیے ہے، جیسے نوکری، کرایہ دار کی رجسٹریشن یا اسلحہ لائسنس، اور سفارت خانے اسے قبول نہیں کرتے۔ مانگنے والے ادارے سے پوچھ لیں۔"),
        ("پولیس کریکٹر سرٹیفیکیٹ کتنے دن کارآمد رہتا ہے؟",
         "پولیس کریکٹر سرٹیفیکیٹ جاری ہونے کی تاریخ سے 180 دن تک کارآمد رہتا ہے۔ میعاد سرٹیفیکیٹ پر لکھی ہوتی ہے اور اس پر QR کوڈ بھی ہوتا ہے۔ جس سفارت خانے یا آجر نے مانگا ہے وہ طے کرتا ہے کہ وہ کتنا تازہ ہو، اس لیے جمع کروانے کی تاریخ کے قریب اپلائی کریں۔"),
        ("Police character certificate kaise banaye online Punjab mein?",
         "Dastak app kholein, Police Character Certificate select karein, Doorstep Delivery chunein aur facilitator code likhein. Original CNIC, passport aur white background wali live photo upload karein. Visa stamp lagwane ki zaroorat nahi. Phir PSID pay karein aur certificate courier se aata hai."),
        ("کیا پولیس کریکٹر سرٹیفیکیٹ کی وزارت خارجہ سے تصدیق ضروری ہے؟",
         "کچھ ممالک اور آجر سرٹیفیکیٹ قبول کرنے سے پہلے وزارت خارجہ یا اپنے سفارت خانے سے تصدیق مانگتے ہیں۔ یہ اصول ہر ملک کے لیے الگ ہیں، اس لیے سفر کرنے یا ویزا فائل جمع کروانے سے پہلے مانگنے والے سفارت خانے یا آجر سے تصدیق کر لیں۔"),
    ]))

_VT = "/ur/guides/vehicle-transfer-token-tax-punjab/"
_VT_X = 'target="_blank" rel="noopener noreferrer"'
_VT_SVC = "/ur/services/transfer-of-motor-vehicle/"
_VT_CAR = "/ur/calculators/tools/punjab-car-token-tax-transfer-fee-calculator"
_VT_BIKE = "/ur/calculators/tools/punjab-bike-registration-transfer-fee-calculator"
_VT_TOKEN = "/ur/guides/punjab-token-tax-payment-and-penalty/"
_VT_WA = "https://wa.me/923455583530?text=Assalam%20o%20Alaikum.%20Mujhe%20Facilitator%20Code%2090807%20ke%20sath%20gari%20ya%20bike%20transfer%20karwani%20hai."
_VT_HERO_ALT = "پنجاب میں گاڑی کی آن لائن ٹرانسفر کا بینر، سفید گاڑی اور موٹر سائیکل کے پاس بیچنے والا خریدار کو چابی دیتے ہوئے، دستک آن لائن ڈاکومنٹ فیسیلیٹیشن (رجسٹرڈ فیسیلیٹیٹر کوڈ 90807)"
_VT_CTA_TOP = (f'<div class="card quick guide-cta"><b>ایکسائز دفتر جائے بغیر گاڑی یا بائیک اپنے نام کروائیں</b><p>رجسٹرڈ فیسیلیٹیٹر کوڈ {CODE} کے ساتھ بک کریں: واٹس ایپ پر دستاویزات اور ٹوکن ٹیکس کی مفت جانچ، یا پہلے فیس کا اندازہ لگائیں۔</p>'
               f'<div class="row"><a class="btn g" data-ga-event="guide_whatsapp_click" href="{_VT_WA}">واٹس ایپ {PHONE}</a><a class="btn o" data-ga-event="guide_calculator_click" href="{_VT_CAR}">فیس کیلکولیٹر</a></div></div>')
_VT_CTA_MID = (f'<div class="card quick guide-cta"><b>گاڑی یا بائیک خریدی ہے؟ دفتر کے چکر کے بغیر اپنے نام کروائیں</b><p>مریم کی دستک کے رجسٹرڈ فیسیلیٹیٹر <b>محمد عثمان (کوڈ {CODE})</b> جمع کروانے سے پہلے آپ کی فائل، ٹوکن ٹیکس اور چالان چیک کرتے ہیں، تاکہ ٹرانسفر درمیان میں نہ رکے۔</p>'
               f'<div class="row"><a class="btn g" data-ga-event="guide_whatsapp_click" href="{_VT_WA}">واٹس ایپ پر پوچھیں</a><a class="btn o" data-ga-event="guide_calculator_click" href="{_VT_CAR}">ٹرانسفر فیس کا اندازہ</a></div></div>')
_VT_IMG_DOCS = ('<figure class="guide-figure"><img src="/assets/vehicle-transfer-documents-punjab-dastak-90807.webp?v=2" width="1200" height="670" loading="lazy" decoding="async" '
                'alt="پنجاب میں گاڑی کی ٹرانسفر کے لیے دستاویزات کا خاکہ: گاڑی کا نمبر، خریدار کا اصل شناختی کارڈ اور اصل فائل اور رجسٹریشن بُک یا کارڈ، اور پاک آئی ڈی ایپ پر خریدار اور بیچنے والے کی بائیومیٹرک"></figure>')
_VT_IMG_STEPS = ('<figure class="guide-figure"><img src="/assets/how-to-transfer-vehicle-ownership-punjab-steps-dastak-90807.webp?v=2" width="1200" height="670" loading="lazy" decoding="async" '
                 'alt="پنجاب میں گاڑی کی ملکیت کی منتقلی کے 5 مراحل: واٹس ایپ پر دستاویزات، ٹوکن ٹیکس اور چالان کی جانچ، PSID کی آن لائن ادائیگی، پاک آئی ڈی بائیومیٹرک اور کوریئر سے نیا کارڈ"></figure>')


def _vt_top(b):
    k = '</div>\n<nav class="guide-contents'
    assert b.count(k) == 1
    return b.replace(k, '</div>' + _VT_CTA_TOP + '\n<nav class="guide-contents', 1)


PAGES.append(dict(
    path="/guides/vehicle-transfer-token-tax-punjab/", kind="guide", main_class="service-detail page-shell", en_title="Vehicle Ownership Transfer in Punjab",
    faq_h2="پنجاب میں گاڑی کی ٹرانسفر: اکثر پوچھے جانے والے سوالات", date="2026-11-30", css=["/assets/guide-extras.css?v=4"],
    meta="اپ ڈیٹ: 1 جنوری 2027 · قواعد کی جانچ: 5 دسمبر 2026 · تحریر: محمد عثمان، رجسٹرڈ فیسیلیٹیٹر",
    title="پنجاب میں گاڑی اور بائیک ٹرانسفر آن لائن: مکمل طریقہ",
    desc="پنجاب میں گاڑی، موٹر سائیکل اور ای بائیک کی آن لائن ٹرانسفر: دستاویزات، بائیومیٹرک، اسٹیٹس چیک اور فیس کیلکولیٹر۔",
    h1="پنجاب میں گاڑی اور موٹر سائیکل کی ملکیت کی منتقلی آن لائن", eyebrow='<p class="eyebrow">گاڑی اور ایکسائز گائیڈ</p>',
    og="/assets/vehicle-ownership-transfer-online-punjab-dastak-90807-og.jpg?v=2", og_alt=_VT_HERO_ALT,
    crumbs=[("گائیڈز", "/ur/guides/"), ("گاڑی کی ملکیت کی منتقلی", _VT)],
    body=_vt_top(guide_body(
        "پنجاب میں گاڑی، موٹر سائیکل یا ای بائیک اپنے نام کروانے کے لیے گاڑی کا نمبر، خریدار کا اصل شناختی کارڈ اور اصل فائل اور رجسٹریشن بُک یا کارڈ چاہیے۔ "
        "رجسٹرڈ دستک فیسیلیٹیٹر ٹوکن ٹیکس اور چالان چیک کر کے درخواست جمع کرواتا ہے اور آپ ایک PSID آن لائن ادا کرتے ہیں۔ "
        "خریدار اور بیچنے والا پاک آئی ڈی ایپ یا نادرا ای سہولت پر بائیومیٹرک خود کرتے ہیں، اور نیا رجسٹریشن کارڈ کوریئر سے آتا ہے۔",
        [
            ("گاڑی کی ملکیت کی منتقلی کیا ہے اور کب ضروری ہے؟",
             "<p class=\"answer-block\">پنجاب میں گاڑی کی ملکیت کی منتقلی کا مطلب ہے رجسٹرڈ کار، موٹر سائیکل یا ای بائیک کو پنجاب ایکسائز کے ریکارڈ میں بیچنے والے کے نام سے خریدار کے نام پر سرکاری طور پر منتقل کرنا۔ ہر پرانی گاڑی خریدنے والے کو یہ کروانا ہوتا ہے، اور اب یہ ایکسائز دفتر جائے بغیر آن لائن ہو جاتا ہے۔</p>"
             "<p>جب تک ٹرانسفر نہ ہو، گاڑی بیچنے والے کے نام رہتی ہے۔ گاڑی سے جڑا ہر چالان، واجب الادا ٹوکن ٹیکس یا قانونی معاملہ پرانے مالک کے نام آتا ہے، اور خریدار گاڑی روکے جانے یا دوبارہ بیچنے پر اپنی ملکیت ثابت نہیں کر سکتا۔</p>"
             "<p>ٹرانسفر <b>محکمہ ایکسائز، ٹیکسیشن اینڈ نارکوٹکس کنٹرول</b> کرتا ہے۔ حکومتِ پنجاب کے <b>مریم کی دستک</b> پروگرام کے تحت رجسٹرڈ فیسیلیٹیٹر سرکاری <a href=\"https://dastak.punjab.gov.pk/\" " + _VT_X + ">دستک پورٹل</a> پر آپ کی درخواست جمع کرواتا ہے۔</p>"
             "<p>اوپن لیٹر پر گاڑی خرید کر اسے پہلے مالک کے نام چھوڑ دینا بعد میں مسئلہ بنتا ہے، جب وہ مالک بائیومیٹرک کے لیے نہیں ملتا۔ خریدتے ہی ٹرانسفر کروا لیں۔</p>"),
            ("پنجاب میں گاڑی اور بائیک ٹرانسفر کے لیے دستاویزات",
             "<p class=\"answer-block\">پنجاب میں گاڑی اور بائیک ٹرانسفر کے لیے گاڑی کا رجسٹریشن نمبر، خریدار کا اصل شناختی کارڈ اور گاڑی کی اصل فائل اور رجسٹریشن بُک یا کارڈ چاہیے۔ پنجاب ایکسائز کی منظوری سے پہلے خریدار اور بیچنے والے دونوں کو بائیومیٹرک تصدیق خود کرنی ہوتی ہے۔</p>"
             "<h3>گاڑی کی ٹرانسفر کی چیک لسٹ</h3><ul class=\"checklist\">"
             "<li><b>گاڑی کا نمبر:</b> رجسٹریشن کے کاغذات سے بالکل ملنا چاہیے۔</li>"
             "<li><b>خریدار کا اصل شناختی کارڈ:</b> کارآمد اور صاف۔ میعاد ختم کارڈ پر درخواست رک جاتی ہے۔</li>"
             "<li><b>اصل فائل اور رجسٹریشن بُک یا کارڈ:</b> بیچنے والے سے گاڑی کی مکمل فائل۔</li>"
             "<li><b>خریدار اور بیچنے والے کی بائیومیٹرک:</b> ہر شخص پاک آئی ڈی ایپ یا نادرا ای سہولت پر خود کرتا ہے۔</li></ul>"
             + _VT_IMG_DOCS +
             "<p>بیچنے والے کو رقم دینے سے پہلے گاڑی پر لکھے چیسس اور انجن نمبر فائل سے ملا لیں۔ رقم دینے سے پہلے فرق کا حل نکالنا بعد کی نسبت بہت آسان ہے۔</p>"
             "<p>بیچنے والے کا فون نمبر سنبھال کر رکھیں۔ اگر اس کی بائیومیٹرک مکمل نہ ہو تو ٹرانسفر مکمل نہیں ہو سکتی۔</p>"),
            ("پنجاب میں گاڑی کی ملکیت آن لائن منتقل کرنے کا طریقہ",
             "<p class=\"answer-block\">پنجاب میں گاڑی کی ملکیت آن لائن منتقل کرنے کے لیے رجسٹرڈ دستک فیسیلیٹیٹر کو واٹس ایپ پر پیغام کریں۔ سروس کی تصدیق کے بعد گاڑی کا نمبر، خریدار کا شناختی کارڈ اور اصل فائل بھیجیں۔ فیسیلیٹیٹر ٹوکن ٹیکس چیک کر کے درخواست جمع کرواتا ہے، آپ PSID آن لائن ادا کرتے ہیں، دونوں فریق پاک آئی ڈی بائیومیٹرک کرتے ہیں اور نیا کارڈ کوریئر سے آتا ہے۔</p>"
             "<ol><li><b>پہلے واٹس ایپ پر پیغام کریں:</b> سروس کی تصدیق کے بعد رجسٹریشن بُک یا کارڈ، فائل اور خریدار کے شناختی کارڈ کی صاف تصاویر بھیجیں۔</li>"
             "<li><b>ٹوکن ٹیکس اور چالان کی جانچ:</b> جمع کروانے سے پہلے ہم گاڑی کا ٹیکس اور زیر التوا چالان چیک کرتے ہیں (دیکھیں: <a href=\"/ur/services/traffic-challan/\">ٹریفک چالان</a> اور <a href=\"/ur/services/safe-city-challan/\">سیف سٹی چالان</a>)۔</li>"
             "<li><b>درخواست اور PSID:</b> ٹرانسفر کی درخواست سرکاری سسٹم میں جمع ہوتی ہے اور PSID بنتا ہے۔</li>"
             "<li><b>PSID آن لائن ادا کریں:</b> بینکنگ ایپ، جاز کیش یا ایزی پیسہ سے، اور رسید سنبھال کر رکھیں۔ <a href=\"/ur/guides/how-to-pay-psid-punjab/\">PSID ادا کرنے کا طریقہ</a> دیکھیں۔</li>"
             "<li><b>بائیومیٹرک تصدیق:</b> بیچنے والا اور خریدار پاک آئی ڈی ایپ یا نادرا ای سہولت پر خود تصدیق کرتے ہیں۔</li>"
             "<li><b>نیا رجسٹریشن کارڈ:</b> پنجاب ایکسائز کی منظوری کے بعد کارڈ کوریئر سے بھیجا جاتا ہے۔</li></ol>"
             + _VT_IMG_STEPS +
             "<p>بکنگ واٹس ایپ، فون، یا مریم کی دستک ایپ میں <b>ڈور اسٹیپ ڈیلیوری</b> منتخب کر کے فیسیلیٹیٹر کوڈ لکھ کر ہو سکتی ہے۔</p>"
             + _VT_CTA_MID),
            ("پاک آئی ڈی ایپ سے گاڑی کی ٹرانسفر کی بائیومیٹرک تصدیق",
             "<p class=\"answer-block\">پنجاب میں گاڑی کی ٹرانسفر کے لیے خریدار اور بیچنے والے دونوں کی بائیومیٹرک تصدیق لازمی ہے۔ ہر شخص یہ نادرا کی پاک آئی ڈی ایپ میں چہرے کی تصدیق سے، یا نادرا ای سہولت سینٹر پر خود کرتا ہے۔ دستک 90807 بائیومیٹرک سروس فراہم نہیں کرتا؛ ہم درخواست اور PSID کا کام کرتے ہیں۔</p>"
             "<h3>پاک آئی ڈی والا مرحلہ کیسے ہوتا ہے</h3><ul>"
             "<li><b>پہلے بیچنے والا:</b> پاک آئی ڈی ایپ میں سائن ان کر کے گاڑی منتخب کرتا ہے اور ٹرانسفر کی تصدیق شروع کرتا ہے۔</li>"
             "<li><b>پھر خریدار:</b> بیچنے والے کی دی گئی تفصیل سے اسی ایپ میں تصدیق کرتا ہے۔</li>"
             "<li><b>ایپ استعمال نہیں کر سکتے؟</b> دونوں میں سے کوئی بھی یہی مرحلہ نادرا ای سہولت سینٹر پر کر سکتا ہے۔</li></ul>"
             "<p><b>بیرون ملک موجود بیچنے والوں کے لیے:</b> بیرون ملک موجود بیچنے والا یہ بائیومیٹرک تصدیق پاک آئی ڈی ایپ میں کر سکتا ہے۔</p>"
             "<p>ایپ کی اسکرینیں بدل سکتی ہیں۔ پاک آئی ڈی ایپ کی اپنی ہدایات پر عمل کریں، اور کوئی مرحلہ مختلف لگے تو واٹس ایپ پر بتائیں۔</p>"),
            ("ٹرانسفر سے پہلے ٹوکن ٹیکس اور چالان کلیئر کریں",
             "<p class=\"answer-block\">پنجاب میں گاڑی کا واجب الادا ٹوکن ٹیکس ٹرانسفر کی ادائیگی میں شامل ہو جاتا ہے، اس لیے خریدنے سے پہلے ٹیکس کی پوزیشن چیک کریں۔ ڈیفالٹر گاڑی کی ٹرانسفر خریدار کی توقع سے مہنگی پڑتی ہے۔ ٹریفک یا سیف سٹی کے غیر ادا شدہ چالان بھی چیک کریں، کیونکہ وہ گاڑی کے ریکارڈ سے جڑے رہتے ہیں۔</p>"
             "<p>بیچنے والے سے پرانا ٹوکن ٹیکس ادا کروائیں، یا رقم دینے سے پہلے طے کر لیں کہ کون ادا کرے گا۔ بہت سے خریداروں کو کئی سال کا بقایا ٹیکس ٹرانسفر کے وقت پتا چلتا ہے۔</p>"
             f"<ul><li><b>ٹوکن ٹیکس:</b> بقایا اور جرمانے کا طریقہ ہماری <a href=\"{_VT_TOKEN}\">ٹوکن ٹیکس اور جرمانے کی گائیڈ</a> میں ہے۔</li>"
             f"<li><b>صرف ٹوکن ٹیکس جمع کروانا ہے:</b> ہماری <a href=\"/ur/services/token-tax/\">ٹوکن ٹیکس سروس</a> میں PSID سے ادائیگی موقع پر مکمل ہو جاتی ہے۔</li>"
             "<li><b>چالان:</b> مرحلہ 2 میں فائل کی جانچ کے دوران ہم زیر التوا چالان بھی دیکھتے ہیں۔</li></ul>"),
            ("پنجاب میں گاڑی اور بائیک ٹرانسفر فیس: کیلکولیٹر استعمال کریں",
             "<p class=\"answer-block\">پنجاب میں گاڑی کی ٹرانسفر فیس گاڑی کی قسم، انجن، قیمت اور ٹیکس پوزیشن پر منحصر ہے، اس لیے کوئی ایک رقم سب پر پوری نہیں اترتی۔ ہمارے پنجاب کار اور بائیک فیس کیلکولیٹر سرکاری چارجز کا اندازہ دیتے ہیں اور 950 روپے دستک فیسیلیٹیٹر چارجز بھی شامل کرتے ہیں۔ حتمی رقم PSID پر ہوتی ہے۔</p>"
             f"<ul><li><b>کار اور جیپ:</b> <a href=\"{_VT_CAR}\">پنجاب کار ٹرانسفر اور ٹوکن ٹیکس فیس کیلکولیٹر</a> استعمال کریں۔</li>"
             f"<li><b>بائیک اور ای بائیک:</b> <a href=\"{_VT_BIKE}\">پنجاب بائیک ٹرانسفر فیس کیلکولیٹر</a> استعمال کریں۔</li>"
             "<li><b>فیسیلیٹیٹر چارجز:</b> سرکاری دستک مینول کے مطابق ہر سروس پر 950 روپے، جو اسی PSID میں ادا ہوتے ہیں۔</li>"
             "<li><b>ادائیگی:</b> بینکنگ ایپ، جاز کیش یا ایزی پیسہ سے ایک PSID۔ کبھی ذاتی اکاؤنٹ میں رقم نہ بھیجیں۔</li></ul>"
             "<p>پرانی خبروں اور سوشل میڈیا پوسٹس میں لکھی فیس اکثر پرانی ہوتی ہے۔ اندازے کے لیے کیلکولیٹر دیکھیں اور PSID کی رقم کو حتمی سمجھیں۔</p>"),
            ("ٹرانسفر کا اسٹیٹس اور نیا رجسٹریشن کارڈ",
             "<p class=\"answer-block\">پنجاب میں گاڑی کی ٹرانسفر جمع ہونے کے بعد ہم سرکاری سسٹم میں درخواست پر نظر رکھتے ہیں اور خریدار کو واٹس ایپ پر پیش رفت بتاتے ہیں۔ پنجاب ایکسائز کی منظوری کے بعد نیا رجسٹریشن کارڈ کوریئر سے خریدار کے پتے پر جاتا ہے، اس لیے ترسیل کا وقت جگہ پر منحصر ہے۔</p>"
             "<aside class=\"card guide-track-box\" aria-labelledby=\"track-box-title\"><h3 id=\"track-box-title\">اسٹیٹس اور وقت</h3><ul>"
             "<li><b>محکمے کا وقت:</b> ہم بغیر تاخیر درخواست جمع کرواتے ہیں؛ محکمہ عموماً 3 سے 5 ورکنگ دن لیتا ہے، بعض اوقات 24 گھنٹوں میں۔ حتمی وقت پنجاب ایکسائز پر منحصر ہے۔</li>"
             f"<li><b>گاڑی کا ریکارڈ:</b> سرکاری <a href=\"https://excise.punjab.gov.pk/\" {_VT_X}>پنجاب ایکسائز ویب سائٹ</a> پر گاڑی کی تفصیل دیکھیں۔</li>"
             "<li><b>کارڈ کی ترسیل:</b> منظوری کے بعد کوریئر سے خریدار کے پتے پر۔</li></ul></aside>"
             "<p>تاخیر کی سب سے عام وجہ بیچنے والے کی ادھوری بائیومیٹرک ہے۔ جس دن PSID ادا کریں، اسی دن اسے بائیومیٹرک مکمل کرنے کا کہیں۔</p>"),
            ("کار، بائیک یا ای بائیک ٹرانسفر: اہم فرق ایک نظر میں",
             "<p class=\"answer-block\">پنجاب میں کار، بائیک اور ای بائیک کی ملکیت کی منتقلی کے لیے ایک جیسی دستاویزات اور آن لائن مراحل ہیں: گاڑی کا نمبر، خریدار کا شناختی کارڈ، اصل فائل اور دونوں فریقوں کی بائیومیٹرک۔ بنیادی فرق سرکاری فیس کا ہے، جو گاڑی کی قسم اور انجن پر منحصر ہے، اور اندازے کے لیے کیلکولیٹر کا۔</p>"
             "<div class=\"table-wrap\"><table><caption>پنجاب میں گاڑی کی قسم کے لحاظ سے ملکیت کی منتقلی</caption><thead><tr><th scope=\"col\">نکتہ</th><th scope=\"col\">کار یا جیپ</th><th scope=\"col\">بائیک</th><th scope=\"col\">ای بائیک</th></tr></thead><tbody>"
             "<tr><td>دستاویزات</td><td>گاڑی کا نمبر، خریدار کا شناختی کارڈ، اصل فائل اور بُک یا کارڈ</td><td>یکساں</td><td>یکساں</td></tr>"
             "<tr><td>بائیومیٹرک</td><td>خریدار اور بیچنے والا (پاک آئی ڈی یا ای سہولت)</td><td>خریدار اور بیچنے والا</td><td>خریدار اور بیچنے والا</td></tr>"
             f"<tr><td>فیس کا اندازہ</td><td><a href=\"{_VT_CAR}\">کار کیلکولیٹر</a></td><td><a href=\"{_VT_BIKE}\">بائیک کیلکولیٹر</a></td><td><a href=\"{_VT_BIKE}\">بائیک کیلکولیٹر</a></td></tr>"
             "<tr><td>ٹوکن ٹیکس کی جانچ</td><td>ہاں</td><td>ہاں</td><td>ہاں</td></tr>"
             "<tr><td>کارڈ کی ترسیل</td><td>کوریئر</td><td>کوریئر</td><td>کوریئر</td></tr></tbody></table></div>"
             "<p>بالکل نئی گاڑی خریدی ہے؟ اس کے لیے <a href=\"/ur/services/motor-vehicle-registration/\">نئی گاڑی کی رجسٹریشن</a> الگ سروس ہے، جو ہم گوجرخان اور راولپنڈی میں دیتے ہیں۔</p>"),
        ],
        hero=("/assets/vehicle-ownership-transfer-online-punjab-dastak-90807.webp?v=2", _VT_HERO_ALT),
        related=(R["transfer"], ("/ur/calculators/tools/punjab-car-token-tax-transfer-fee-calculator", "کار ٹرانسفر فیس کیلکولیٹر", "کار اور جیپ کی ٹرانسفر اور ٹوکن ٹیکس کا اندازہ"), ("/ur/calculators/tools/punjab-bike-registration-transfer-fee-calculator", "بائیک ٹرانسفر فیس کیلکولیٹر", "بائیک اور ای بائیک فیس کا اندازہ"), R["token"], R["contact"]),
        sources=(("https://dastak.punjab.gov.pk/", "سرکاری دستک پورٹل (مریم کی دستک)"), ("https://excise.punjab.gov.pk/", "محکمہ ایکسائز، ٹیکسیشن اینڈ نارکوٹکس کنٹرول پنجاب (سرکاری)")), doorstep=False)),
    faqs=[
        ("پنجاب میں گاڑی کی ملکیت آن لائن کیسے منتقل کریں؟",
         "گاڑی کا نمبر، خریدار کا اصل شناختی کارڈ اور اصل فائل اور رجسٹریشن بُک یا کارڈ رجسٹرڈ دستک فیسیلیٹیٹر کو بھیجیں۔ درخواست جمع ہوتی ہے، ادائیگی کے لیے PSID بنتا ہے، اور خریدار اور بیچنے والا بائیومیٹرک کرتے ہیں۔ پھر نیا رجسٹریشن کارڈ کوریئر سے آتا ہے۔"),
        ("گاڑی اپنے نام کیسے ٹرانسفر کروائیں؟",
         "گاڑی کا نمبر، خریدار کا اصل شناختی کارڈ اور گاڑی کی اصل فائل تیار رکھیں۔ رجسٹرڈ دستک فیسیلیٹیٹر سے درخواست جمع کروائیں اور PSID ادا کریں۔ خریدار اور بیچنے والا دونوں بائیومیٹرک تصدیق کریں۔"),
        ("پنجاب میں گاڑی کی ٹرانسفر کے لیے کون سی دستاویزات چاہئیں؟",
         "سرکاری دستک اصولوں کے مطابق گاڑی کا رجسٹریشن نمبر، خریدار کا اصل شناختی کارڈ اور گاڑی کی اصل فائل اور رجسٹریشن بُک یا کارڈ چاہیے۔ گاڑی کا نمبر کاغذات سے ملنا چاہیے، اور خریدار اور بیچنے والے دونوں کی بائیومیٹرک لازمی ہے۔"),
        ("کیا ٹرانسفر کے لیے بیچنے والے کی بائیومیٹرک ضروری ہے؟",
         "جی ہاں۔ پنجاب میں خریدار اور بیچنے والے دونوں کی بائیومیٹرک لازمی ہے۔ ہر شخص یہ پاک آئی ڈی ایپ یا نادرا ای سہولت سینٹر پر خود کرتا ہے۔ دستک 90807 بائیومیٹرک سروس فراہم نہیں کرتا؛ ہم درخواست، دستاویزات کی جانچ اور PSID کا کام کرتے ہیں۔"),
        ("کیا بیرون ملک موجود بیچنے والا پاکستان آئے بغیر گاڑی ٹرانسفر کر سکتا ہے؟",
         "بیرون ملک موجود بیچنے والا ٹرانسفر کی بائیومیٹرک تصدیق پاک آئی ڈی ایپ میں کر سکتا ہے۔ بیچنے والے کے پاس فعال پاک آئی ڈی اکاؤنٹ اور گاڑی کی تفصیل ہونی چاہیے۔"),
        ("پنجاب میں گاڑی کی ٹرانسفر میں کتنا وقت لگتا ہے؟",
         "ہم بغیر تاخیر درخواست جمع کرواتے ہیں۔ محکمہ عموماً 3 سے 5 ورکنگ دن لیتا ہے، بعض اوقات 24 گھنٹوں میں، اور حتمی وقت پنجاب ایکسائز پر منحصر ہے۔ منظوری کے بعد نیا کارڈ کوریئر سے آتا ہے، اس لیے ترسیل کا وقت آپ کے پتے پر بھی منحصر ہے۔"),
        ("پنجاب میں گاڑی کی ٹرانسفر فیس کتنی ہے؟",
         "سرکاری ٹرانسفر فیس گاڑی کی قسم، انجن، قیمت اور دیگر عوامل پر منحصر ہے اور PSID پر لکھی ہوتی ہے۔ ہمارے فیسیلیٹیٹر چارجز ہر سروس پر 950 روپے ہیں۔ اپلائی کرنے سے پہلے اندازے کے لیے ہمارا پنجاب کار یا بائیک ٹرانسفر فیس کیلکولیٹر دیکھیں۔"),
        ("کیا ٹرانسفر سے پہلے ٹوکن ٹیکس کلیئر کرنا ضروری ہے؟",
         "واجب الادا ٹوکن ٹیکس عام طور پر کلیئر کرنا ہوتا ہے، کیونکہ ڈیفالٹر گاڑی کی ٹرانسفر کی ادائیگی میں بقایا ٹوکن ٹیکس شامل ہوتا ہے۔ پہلے گاڑی کی ٹیکس پوزیشن چیک کریں۔ ہماری ٹوکن ٹیکس گائیڈ جرمانے سمجھاتی ہے، اور ادائیگی سے پہلے زیر التوا چالان بھی دیکھ لیں۔"),
        ("پنجاب میں بائیک ٹرانسفر فیس کتنی ہے؟",
         "بائیک ٹرانسفر فیس انجن اور بائیک کی تفصیل پر منحصر ہے، اس لیے سرکاری رقم PSID پر آتی ہے۔ ہمارا پنجاب بائیک ٹرانسفر فیس کیلکولیٹر فوری اندازہ دیتا ہے اور اس میں 950 روپے فیسیلیٹیٹر چارجز بھی شامل ہیں تاکہ پوری رقم سامنے رہے۔"),
        ("Gari ya bike apne naam kaise karwayein Punjab mein?",
         "Gari ka number, kharidar ka original CNIC aur gari ki original file aur book ya card tayyar rakhein. Facilitator application jama karwata hai aur PSID banta hai. Kharidar aur bechne wala dono Pak ID app se biometric khud karte hain. Phir naya card courier se aata hai."),
        ("کیا پنجاب میں بائیومیٹرک کے بغیر گاڑی ٹرانسفر ہو سکتی ہے؟",
         "نہیں۔ گاڑی کی ٹرانسفر کے لیے خریدار اور بیچنے والے دونوں کی بائیومیٹرک تصدیق ضروری ہے، اور اس کے بغیر درخواست مکمل نہیں ہوتی۔ ہر شخص یہ خود پاک آئی ڈی ایپ یا نادرا ای سہولت پر کرتا ہے۔ اگر بیچنے والا دستیاب نہ ہو تو اپنا سوال واٹس ایپ پر بھیجیں تاکہ ہم آپ کے کیس کا سرکاری اصول چیک کر سکیں۔"),
        ("کیا پنجاب کے کسی دوسرے شہر میں رجسٹرڈ گاڑی ٹرانسفر ہو سکتی ہے؟",
         "جی ہاں۔ آن لائن ٹرانسفر کا نظام پنجاب میں کہیں بھی رجسٹرڈ گاڑیوں کے لیے ہے، اس لیے لاہور میں رجسٹرڈ کار یا بائیک راولپنڈی یا گوجرخان کا خریدار بھی اپنے نام کروا سکتا ہے۔ پنجاب سے باہر رجسٹرڈ گاڑیوں پر ان کے صوبے کے اصول لاگو ہوتے ہیں۔"),
    ]))

# ================================================================ HUBS AND LOCAL PAGES
PAGES.append(dict(
    path="/services/", kind="hub", en_title="All services",
    title="پنجاب دستاویزی خدمات: آن لائن اپلائی | دستک 90807",
    desc="پنجاب بھر میں ڈرائیونگ لائسنس، پولیس اور گاڑی کی خدمات آن لائن۔ ڈومیسائل اور سول دستاویزات گوجرخان اور قریبی علاقوں میں۔ رجسٹرڈ فیسیلیٹیٹر کوڈ 90807۔",
    h1="دستک خدمات: سرکاری خدمات گھر کی دہلیز پر", og="/assets/punjab-services-and-guidance-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/")],
    body=f'''<div class="card quick"><b>مختصر تعارف</b><p>میں محمد عثمان ہوں، مریم کی دستک پروگرام کا رجسٹرڈ فیسیلیٹیٹر (کوڈ {CODE})۔ پورے پنجاب میں واٹس ایپ پر رہنمائی کرتا ہوں اور {AREAS} میں گھر آ کر سرکاری دستاویزات کا کام کرواتا ہوں۔ ہر سروس پر دستک فیسیلیٹیٹر چارجز 950 روپے ہیں، اور سرکاری فیس PSID پر لکھی ہوتی ہے۔</p></div>
<section class="service-module"><h2>ڈرائیونگ لائسنس</h2>{cards((R["renew"], R["learner"], R["track"]))}</section>
<section class="service-module"><h2>پولیس خدمات</h2>{cards((R["character"], ("/ur/services/general-police-verification/", "جنرل پولیس ویریفکیشن", "نوکری اور ویزا کے لیے پس منظر کی تصدیق"), ("/ur/services/tenant-registration/", "کرایہ دار کی رجسٹریشن", "مکان کرائے پر دینے والوں کے لیے"), ("/ur/services/loss-report/", "گمشدگی کی رپورٹ", "کاغذات گم ہونے کی رپورٹ")))}</section>
<section class="service-module"><h2>گاڑی اور ایکسائز</h2>{cards((R["transfer"], R["token"], ("/ur/services/motor-vehicle-registration/", "نئی گاڑی کی رجسٹریشن", "نئی گاڑی یا بائیک رجسٹر کروائیں")))}</section>
<section class="service-module"><h2>ڈومیسائل اور سول سرٹیفیکیٹس</h2>{cards((R["domicile"], ("/ur/services/birth-certificate/", "پیدائش سرٹیفیکیٹ", "یونین کونسل سے پیدائش کا اندراج"), ("/ur/services/marriage-certificate/", "نکاح نامہ سرٹیفیکیٹ", "شادی کا کمپیوٹرائزڈ سرٹیفیکیٹ"), ("/ur/services/e-stamping/", "ای اسٹامپ پیپر", "بیان حلفی اور دیگر اسٹامپ پیپر")))}</section>
<p class="ur-note">جن خدمات کے ساتھ (English) لکھا ہے ان کی تفصیل ابھی انگریزی میں ہے۔ اردو صفحات جلد آ رہے ہیں۔ <a href="/en/services/" lang="en">All services in English</a></p>
{booking_block("دستک سروس")}''',
    faqs=[
        ("دستک سروس کیا ہے؟", "مریم کی دستک حکومتِ پنجاب کا پروگرام ہے جس میں رجسٹرڈ فیسیلیٹیٹر گھر آ کر سرکاری دستاویزات کا کام کرواتا ہے۔ دستک 90807 ایک آزاد رجسٹرڈ فیسیلیٹیٹر کی سروس ہے۔"),
        ("فیسیلیٹیٹر چارجز کتنے ہیں؟", "دستک تربیتی مینول کے مطابق ہر سروس پر فیسیلیٹیٹر چارجز 950 روپے ہیں۔ سرکاری فیس الگ ہے اور PSID پر لکھی ہوتی ہے۔"),
        ("بکنگ کیسے کریں؟", "دستک ایپ میں Doorstep Delivery منتخب کر کے بکنگ کریں، یا ہماری واٹس ایپ ٹیم سے رابطہ کریں۔"),
    ]))

# ---------------------------------------------------------------- overseas renewal guide (added 2026-11-28)
_AB = "/ur/guides/punjab-driving-license-renewal-from-abroad/"
_AB_IMG = "/assets/punjab-driving-license-renewal-from-abroad-overseas-pakistanis-dastak-90807-v2"
_AB_STEPS_ALT = "بیرون ملک سے پنجاب ڈرائیونگ لائسنس کی تجدید کے 5 مراحل: واٹس ایپ پر دستاویزات کی جانچ، 1 سے 5 سال کی مدت کا انتخاب، سرکاری دستک ایپ سے درخواست، PSID کے ذریعے فیس کی ادائیگی اور پنجاب میں اہلِ خانہ کو کارڈ کی ترسیل، دستک آن لائن ڈاکومنٹ فیسیلیٹیشن (کوڈ 90807)"
_AB_HERO_ALT = "بیرون ملک مقیم پاکستانی سرکاری دستک ایپ کے ذریعے پنجاب ڈرائیونگ لائسنس آن لائن رینیو کر رہا ہے، دستک آن لائن ڈاکومنٹ فیسیلیٹیشن (رجسٹرڈ فیسیلیٹیٹر کوڈ 90807)، پنجاب، پاکستان"
_CALC_UR = "/ur/calculators/tools/punjab-driving-license-fee-calculator"
_WA_AB = WA + "?text=" + "%D8%A7%D9%84%D8%B3%D9%84%D8%A7%D9%85%20%D8%B9%D9%84%DB%8C%DA%A9%D9%85%DB%94%20%D9%85%DB%8C%DA%BA%20%D8%A8%DB%8C%D8%B1%D9%88%D9%86%20%D9%85%D9%84%DA%A9%20%D9%85%D9%82%DB%8C%D9%85%20%DB%81%D9%88%DA%BA%20%D8%A7%D9%88%D8%B1%20%D9%BE%D9%86%D8%AC%D8%A7%D8%A8%20%DA%88%D8%B1%D8%A7%D8%A6%DB%8C%D9%88%D9%86%DA%AF%20%D9%84%D8%A7%D8%A6%D8%B3%D9%86%D8%B3%20%D8%B1%DB%8C%D9%86%DB%8C%D9%88%20%DA%A9%D8%B1%D9%88%D8%A7%D9%86%D8%A7%20%DA%86%D8%A7%DB%81%D8%AA%D8%A7%20%DB%81%D9%88%DA%BA%DB%94%0A%D9%85%D9%84%DA%A9%3A%20%0A%D9%84%D8%A7%D8%A6%D8%B3%D9%86%D8%B3%20%D8%AE%D8%AA%D9%85%20%DB%81%D9%88%D9%86%DB%92%20%DA%A9%DB%8C%20%D8%AA%D8%A7%D8%B1%DB%8C%D8%AE%3A%20"
_N = lambda s: f'<span class="ltr">{s}</span>'

_AB_CTA_TOP = (f'<div class="card quick guide-cta"><b>بیرون ملک ہیں اور لائسنس رینیو کروانا ہے؟</b><p>رجسٹرڈ فیسیلیٹیٹر کوڈ {CODE} سے واٹس ایپ پر دستاویزات کی مفت جانچ کروائیں، یا پہلے سرکاری فیس کا اندازہ لگائیں۔</p>'
               f'<div class="row"><a class="btn g" data-ga-event="guide_whatsapp_click" href="{_WA_AB}">واٹس ایپ {PHONE}</a><a class="btn o" data-ga-event="guide_calculator_click" href="{_CALC_UR}">فیس کیلکولیٹر</a></div></div>')
_AB_CTA_MID = (f'<div class="card quick guide-cta"><b>نہ ٹکٹ، نہ قطار، نہ پریشانی</b><p>مریم کی دستک کے رجسٹرڈ فیسیلیٹیٹر <b>محمد عثمان (کوڈ {CODE})</b> آپ کا لائسنس آن لائن رینیو کروائیں گے۔ دستاویزات کی جانچ، درخواست کی تیاری اور اہلِ خانہ سے رابطہ، سب ہم کریں گے تاکہ آپ کو بیرون ملک سے کسی تاخیر یا الجھن کا سامنا نہ ہو۔</p>'
               f'<div class="row"><a class="btn g" data-ga-event="guide_whatsapp_click" href="{_WA_AB}">واٹس ایپ پر پوچھیں</a><a class="btn o" data-ga-event="guide_calculator_click" href="{_CALC_UR}">میری فیس کا اندازہ</a></div></div>')

PAGES.append(dict(
    path="/guides/punjab-driving-license-renewal-from-abroad/", kind="guide", main_class="service-detail page-shell", en_title="Punjab Driving License Renewal from Abroad",
    faq_h2="بیرون ملک سے تجدید کے بارے میں اکثر پوچھے جانے والے سوالات", date="2026-12-15", published="2026-11-28", css=["/assets/guide-extras.css?v=1"], meta=f"اپ ڈیٹ: 26 دسمبر 2026 · تحریر: محمد عثمان، رجسٹرڈ فیسیلیٹیٹر",
    title="اوورسیز پاکستانیوں کے لیے پنجاب ڈرائیونگ لائسنس کی آن لائن تجدید",
    desc="اوورسیز پاکستانی سعودی عرب، دبئی، برطانیہ، یورپ، امریکہ یا کینیڈا سے پنجاب لائسنس آن لائن رینیو کروائیں۔ دستاویزات، 5 سال کی شرط، میڈیکل اور فیس کیلکولیٹر۔",
    h1="بیرون ملک سے پنجاب ڈرائیونگ لائسنس کی تجدید: مکمل رہنمائی", eyebrow='<p class="eyebrow">اوورسیز پاکستانی · ڈرائیونگ لائسنس گائیڈ</p>',
    og=_AB_IMG + "-og.jpg?v=1", og_alt=_AB_HERO_ALT,
    crumbs=[("گائیڈز", "/ur/guides/"), ("بیرون ملک سے لائسنس کی تجدید", _AB)],
    body=guide_body(
        f"اوورسیز پاکستانی بیرون ملک سے پنجاب ڈرائیونگ لائسنس رینیو کروا سکتے ہیں، بشرطیکہ لائسنس کی مدت ختم ہوئے 5 سال سے کم عرصہ ہوا ہو۔ پہلے واٹس ایپ پر رابطہ کر کے اپنا کیس کنفرم کریں۔ پھر شناختی کارڈ، پرانا لائسنس اور تصویر وہیں بھیجیں، رجسٹرڈ فیسیلیٹیٹر کے ذریعے سرکاری دستک سروس سے درخواست دیں اور PSID آن لائن ادا کریں۔ نیا کارڈ پنجاب میں آپ کے گھر والوں کو ملتا ہے۔",
        [
            ("کیا اوورسیز پاکستانی بیرون ملک سے پنجاب لائسنس رینیو کر سکتے ہیں؟",
             f"<p><b>جی ہاں، اوورسیز پاکستانی بیرون ملک سے پنجاب ڈرائیونگ لائسنس رینیو کروا سکتے ہیں</b> اگر لائسنس آن لائن تجدید کا اہل ہو۔ درخواست سرکاری پنجاب دستک سروس سے جمع ہوتی ہے، سرکاری فیس PSID سے ادا ہوتی ہے اور نیا کارڈ پاکستان کے پتے پر، عموماً گھر والوں کے پاس، پہنچتا ہے۔</p>"
             "<p>ہر ہفتے دبئی، ریاض، لندن، میلان، ٹورنٹو اور دوسرے شہروں سے پاکستانی رابطہ کرتے ہیں جنہیں چھٹیوں میں گاڑی چلانے، بیرون ملک لائسنس کنورژن یا انٹرنیشنل ڈرائیونگ پرمٹ کے لیے پنجاب کا درست لائسنس چاہیے۔ زیادہ تر لوگ سمجھتے ہیں کہ انہیں پاکستان آنا پڑے گا، حالانکہ اکثر ایسا ضروری نہیں ہوتا۔</p>"
             f"<p><b>ایک شرط پکی ہے:</b> اگر لائسنس کی مدت ختم ہوئے <span class=\"ltr\">5</span> سال سے زیادہ ہو چکے ہیں تو یہ بیرون ملک سے رینیو نہیں ہو سکتا۔ اس کے لیے پنجاب میں پولیس خدمت مرکز، ای خدمت مرکز یا کسی بھی ٹریفک لائسنسنگ آفس جا کر خود تجدید کروانا ضروری ہے۔ گمشدہ لائسنس یا کچھ کیٹیگریز میں اضافی مراحل ہو سکتے ہیں، اس لیے پہلے واٹس ایپ پر دستاویزات چیک کروا لیں۔</p>" + _AB_CTA_TOP),
            ("بیرون ملک سے لائسنس تجدید کے لیے درکار دستاویزات",
             "<p>بیرون ملک سے پنجاب ڈرائیونگ لائسنس رینیو کروانے کے لیے <b>درست شناختی کارڈ</b>، <b>پرانا ڈرائیونگ لائسنس</b>، سفید بیک گراؤنڈ والی تازہ <b>تصویر</b> اور <b>50 سال یا اس سے زیادہ عمر یا کمرشل لائسنس ہو تو میڈیکل سرٹیفیکیٹ</b> چاہیے۔ یہ شرائط سرکاری دستک تربیتی مینول کے مطابق ہیں اور اوورسیز اور مقامی درخواست گزاروں پر یکساں لاگو ہوتی ہیں۔</p>"
             f"<figure class=\"guide-figure\"><img src=\"/assets/punjab-driving-license-renewal-abroad-documents-dastak-90807.webp\" width=\"1200\" height=\"670\" loading=\"lazy\" decoding=\"async\" alt=\"{esc('بیرون ملک سے پنجاب ڈرائیونگ لائسنس کی تجدید کے کاغذات کی فہرست: درست شناختی کارڈ اور پرانا لائسنس، سفید بیک گراؤنڈ والی تصویر، اور 50 سال یا اس سے زائد عمر یا کمرشل لائسنس پر میڈیکل سرٹیفیکیٹ')}\"></figure>"
             "<ul class=\"docs\"><li><b>شناختی کارڈ:</b> مدت ختم نہ ہوئی ہو۔ ضرورت ہو تو پہلے شناختی کارڈ رینیو کروائیں۔</li><li><b>پرانا ڈرائیونگ لائسنس:</b> اصل کارڈ یا اس کی صاف کاپی، چاہے مدت ختم ہو چکی ہو۔</li><li><b>تصویر:</b> کندھوں تک، سادہ سفید بیک گراؤنڈ، عینک اور ٹوپی کے بغیر۔</li><li><b>میڈیکل سرٹیفیکیٹ:</b> اگر عمر 50 سال یا اس سے زیادہ ہو یا کمرشل لائسنس (LTV، HTV، PSV) رینیو ہو رہا ہو۔</li>"
             "<li><b>ایف آئی آر یا گمشدگی رپورٹ:</b> صرف اگر اصل لائسنس گم ہو گیا ہو۔ دیکھیں <a href=\"/ur/services/duplicate-driving-license/\">ڈپلیکیٹ ڈرائیونگ لائسنس</a>۔</li><li><b>پنجاب کا پتہ اور رابطہ نمبر:</b> گھر کا کوئی فرد جو کارڈ وصول کر سکے۔</li></ul>"
             "<p>پہلے واٹس ایپ پر پیغام کریں۔ سروس کی تصدیق کے بعد یہ دستاویزات بھیجیں۔ تیاری کے لیے <a href=\"/ur/document-checklist/\">دستاویزات کی چیک لسٹ</a> بھی دیکھیں۔</p>"),
            ("بیرون ملک سے پنجاب ڈرائیونگ لائسنس آن لائن رینیو کرنے کا طریقہ",
             f"<p>بیرون ملک سے لائسنس کی تجدید پانچ مراحل میں ہوتی ہے: واٹس ایپ پر دستاویزات کی جانچ، 1 سے 5 سال کی مدت کا انتخاب، رجسٹرڈ فیسیلیٹیٹر کے ذریعے سرکاری دستک سروس سے درخواست، PSID کی ادائیگی، اور پنجاب میں گھر کے پتے پر کارڈ کی ٹریکنگ۔ جون 2026 سے پرانے DLIMS فارم کی جگہ دستک ایپ استعمال ہوتی ہے۔</p><p>پاکستان میں رہ کر تجدید کروا رہے ہیں؟ دیکھیں: <a href=\"/ur/guides/punjab-driving-license-renewal-online/\">پنجاب ڈرائیونگ لائسنس کی آن لائن تجدید</a>۔</p><p>بیرون ملک سے پولیس کریکٹر سرٹیفیکیٹ بھی چاہیے؟ دیکھیں: <a href=\"/ur/guides/punjab-police-character-certificate-online/\">پنجاب پولیس کریکٹر سرٹیفیکیٹ گائیڈ</a>۔</p>"
             f"<figure class=\"guide-figure\"><img src=\"/assets/punjab-driving-license-renewal-from-abroad-5-steps-dastak-90807.webp\" width=\"1200\" height=\"670\" loading=\"lazy\" decoding=\"async\" alt=\"{esc(_AB_STEPS_ALT)}\"></figure>"
             f"<h3>مرحلہ 1: سروس کی تصدیق کے لیے پیغام کریں</h3><p><a href=\"{WA}\">واٹس ایپ</a> پر اپنا ملک اور لائسنس ختم ہونے کی تاریخ بتائیں۔ اہلیت کی تصدیق کے بعد شناختی کارڈ، پرانا لائسنس اور تصویر بھیجیں۔ ادائیگی سے پہلے ان کی جانچ کی جاتی ہے۔</p>"
             f"<h3>مرحلہ 2: تجدید کی مدت منتخب کریں</h3><p>پنجاب کا لائسنس <b>1، 2، 3، 4 یا 5 سال</b> کے لیے رینیو ہو سکتا ہے۔ اوورسیز پاکستانی عموماً 5 سال چنتے ہیں تاکہ اگلی چھٹی تک لائسنس درست رہے۔ فیس کا اندازہ <a href=\"{_CALC_UR}\">ڈرائیونگ لائسنس فیس کیلکولیٹر</a> سے لگائیں۔</p>"
             f"<h3>مرحلہ 3: سرکاری دستک سروس سے درخواست</h3><p>سرکاری دستک ایپ میں <bdi dir=\"ltr\">Doorstep Delivery</bdi> منتخب کریں، پھر <bdi dir=\"ltr\">Self</bdi> یا <bdi dir=\"ltr\">On Behalf</bdi> چنیں اور ہمارا فیسیلیٹیٹر کوڈ لکھیں۔ پنجاب میں گھر کا کوئی فرد آپ کی طرف سے بکنگ کر سکتا ہے۔ مینول کے مطابق سفید بیک گراؤنڈ والی لائیو تصویر ضروری ہے، اس لیے بکنگ سے پہلے آپ کے کیس کا طریقہ طے کر لیا جاتا ہے۔</p>"
             "<h3>مرحلہ 4: PSID کی ادائیگی</h3><p>سرکاری سسٹم درست سرکاری فیس کے ساتھ <b>PSID</b> بناتا ہے۔ اسے کسی بھی پاکستانی بینکنگ ایپ یا موبائل والٹ سے ادا کریں، یا پاکستان میں گھر کے کسی فرد سے ادا کروا لیں۔</p>"
             "<h3>مرحلہ 5: کارڈ ٹریک کریں اور وصول کریں</h3><p>نیا کارڈ درخواست میں دیے گئے پاکستان کے پتے پر کوریئر سے آتا ہے۔ اسٹیٹس دیکھنے کے لیے <a href=\"/ur/guides/how-to-track-driving-license-in-punjab/\">ڈرائیونگ لائسنس ٹریک کرنے کا طریقہ</a> پڑھیں۔</p>" + _AB_CTA_MID),
            ("میڈیکل سرٹیفیکیٹ: 50 سال یا اس سے زائد عمر یا کمرشل لائسنس",
             f"<p>سرکاری دستک تربیتی مینول کے مطابق <b>50 سال یا اس سے زیادہ عمر یا کمرشل لائسنس (LTV، HTV، PSV) والے درخواست گزار کے لیے لائسنس کی تجدید پر میڈیکل سرٹیفیکیٹ لازمی</b> ہے۔ اوورسیز درخواست گزار بھی اسے دوسری دستاویزات کے ساتھ لگائیں۔ اگر میڈیکل بیرون ملک کسی ڈاکٹر سے کروایا ہے تو پہلے واٹس ایپ پر تصدیق کر لیں کہ آپ کے کیس میں یہ قابلِ قبول ہے یا نہیں۔</p>"
             "<p>یہ شرط سڑک کی حفاظت کے لیے ہے، اور بزرگ یا کمرشل لائسنس والے درخواست گزاروں کی درخواست رکنے کی سب سے عام وجہ یہی ہوتی ہے۔ سرٹیفیکیٹ تازہ، صاف پڑھنے کے قابل اور ڈاکٹر کے دستخط اور مہر کے ساتھ ہو۔</p>"
             f"<p>اگر آپ کی عمر 50 سال یا اس سے زیادہ ہے یا کمرشل لائسنس ہے اور آپ بیرون ملک ہیں تو اپنی عمر، لائسنس کی کیٹیگری اور سرٹیفیکیٹ کا ملک ہمیں <a href=\"{WA}\">واٹس ایپ</a> پر بتائیں۔ بکنگ سے پہلے آپ کو قابلِ عمل حل بتا دیا جائے گا۔</p>"),
            ("بیرون ملک سے لائسنس تجدید کی فیس: فیس کیلکولیٹر استعمال کریں",
             f"<p>بیرون ملک سے پنجاب ڈرائیونگ لائسنس کی تجدید کی <b>سرکاری فیس وہی ہے جو پاکستان میں ہے</b>۔ یہ لائسنس کی کیٹیگری، تجدید کی مدت اور جرمانے (اگر ہو) کے حساب سے بنتی ہے۔ اندازے کے لیے دستک 90807 فیس کیلکولیٹر استعمال کریں، حتمی رقم ہمیشہ سرکاری PSID پر لکھی ہوتی ہے۔</p>"
             f"<p>سرکاری فیس بدل سکتی ہے، اس لیے گائیڈز میں فیس کے جدول نہیں دیے جاتے۔ <a href=\"{_CALC_UR}\">پنجاب ڈرائیونگ لائسنس فیس کیلکولیٹر</a> 1 سے 5 سال کی تجدید کا اندازہ دیتا ہے اور PDF بھی ڈاؤن لوڈ ہوتی ہے۔</p>"
             f"<p>دستک تربیتی مینول کے مطابق فیسیلیٹیٹر چارجز {_N('Rs 950')} اور پلیٹ فارم چارجز {_N('Rs 19')} ہیں۔ لائسنس پر ایک سے زیادہ کیٹیگری ہوں تو سب سے زیادہ فیس والی کیٹیگری کی فیس لگتی ہے۔</p>"),
            ("ای لائسنس ڈاؤن لوڈ اور پنجاب میں اہلِ خانہ کو کارڈ کی ترسیل",
             "<p>منظوری کے بعد لائسنس ہولڈر شناختی کارڈ نمبر سے سرکاری پنجاب لائسنسنگ سروس پر <b>ڈیجیٹل ای لائسنس</b> دیکھ سکتا ہے، جبکہ <b>اصل کارڈ</b> درخواست میں دیے گئے پاکستان کے پتے پر کوریئر سے آتا ہے۔ اوورسیز پاکستانی عموماً گھر کے کسی فرد سے کارڈ وصول کروا کے بیرون ملک منگوا لیتے ہیں۔</p>"
             "<ul><li><b>ای لائسنس:</b> درست سرکاری لنک ہمارے <a href=\"/ur/citizen-tools/\">سرکاری پورٹلز</a> کے صفحے پر ہے۔ اس کی کاپی فون میں محفوظ رکھیں۔</li><li><b>اصل کارڈ:</b> بکنگ میں دیے گئے پاکستان کے پتے پر جاتا ہے۔ وصول کرنے والے کا فون آن رہے۔</li><li><b>بیرون ملک بھجوانا:</b> کارڈ ملنے کے بعد گھر والے اپنی پسند کے کوریئر سے آپ کو بھیج سکتے ہیں۔</li></ul>"
             "<p>منظوری اور ترسیل لائسنسنگ اتھارٹی کے اختیار میں ہے، دستک 90807 کے نہیں۔</p>"),
            ("ایکسپائر، گم شدہ یا انٹرنیشنل لائسنس: کون سی سروس آپ کے لیے ہے؟",
             "<p>اوورسیز درخواست گزار اپنے کیس کے مطابق درست سروس چنیں: ایکسپائر یا ختم ہوتے لائسنس پر <b>ریگولر تجدید</b>، گم اور ایکسپائر لائسنس پر گمشدگی رپورٹ کے ساتھ تجدید، اب بھی درست گم شدہ لائسنس پر <b>ڈپلیکیٹ لائسنس</b>، اور بیرون ملک ڈرائیونگ کے لیے <b>انٹرنیشنل ڈرائیونگ پرمٹ کی تجدید</b>۔</p>"
             "<div class=\"ur-table-wrap\"><table class=\"ur-fee\"><caption>آپ کے لیے کون سی سروس؟</caption><thead><tr><th scope=\"col\">آپ کی صورتحال</th><th scope=\"col\">سروس</th></tr></thead><tbody>"
             "<tr><td>لائسنس ایکسپائر ہے یا ہونے والا ہے (5 سال سے کم)</td><td><a href=\"/ur/services/renewal-of-regular-license/\">ڈرائیونگ لائسنس کی تجدید</a></td></tr>"
             "<tr><td>لائسنس کی مدت ختم ہوئے 5 سال یا اس سے زیادہ</td><td>آن لائن تجدید نہیں ہو سکتی۔ پولیس خدمت مرکز، ای خدمت مرکز یا کسی بھی ٹریفک لائسنسنگ آفس خود جائیں</td></tr>"
             "<tr><td>لائسنس گم، چوری یا خراب مگر ابھی درست، ایک سال سے زیادہ باقی</td><td><a href=\"/ur/services/duplicate-driving-license/\">ڈپلیکیٹ ڈرائیونگ لائسنس</a></td></tr>"
              "<tr><td>لائسنس گم اور ایکسپائر (5 سال سے کم)، یا میعاد کے آخری سال میں گم</td><td><a href=\"/ur/services/renewal-of-regular-license/\">ریگولر لائسنس کی تجدید</a>، ساتھ <a href=\"/ur/services/loss-report/\">گمشدگی کی رپورٹ</a> اپ لوڈ کریں</td></tr>"
             "<tr><td>انٹرنیشنل ڈرائیونگ پرمٹ چاہیے</td><td><a href=\"/ur/services/renewal-international-driving-license/\">انٹرنیشنل ڈرائیونگ لائسنس کی تجدید</a></td></tr>"
             "<tr><td>انٹرنیشنل پرمٹ گم ہو گیا</td><td><a href=\"/ur/services/duplicate-international-driving-license/\">ڈپلیکیٹ انٹرنیشنل ڈرائیونگ لائسنس</a></td></tr></tbody></table></div>"
             "<p>انٹرنیشنل پرمٹ کے لیے سرکاری مینول میں <b>کم از کم 6 ماہ کی مدت والا پاکستانی پاسپورٹ اور ویزا</b> بھی درج ہے۔ پنجاب کا لائسنس پہلے درست ہونا چاہیے، اس لیے پرمٹ سے پہلے لائسنس رینیو کروائیں۔</p>"),
            ("خطے کے لحاظ سے رہنمائی: خلیجی ممالک، برطانیہ، یورپ اور دیگر",
             "<p>دستک 90807 خلیجی ممالک، برطانیہ، یورپ، شمالی امریکہ اور ایشیا پیسیفک سمیت ہر ملک میں مقیم پاکستانیوں کا پنجاب ڈرائیونگ لائسنس رینیو کروانے میں مدد کرتا ہے۔ طریقہ ہر جگہ ایک ہی ہے: واٹس ایپ پر دستاویزات، سرکاری دستک سروس سے درخواست، PSID ادائیگی اور پنجاب میں کارڈ کی ترسیل۔</p>"
             "<h3>خلیجی ممالک (متحدہ عرب امارات، سعودی عرب، قطر، عمان، کویت، بحرین)</h3><p>خلیج میں کام کرنے والے بہت سے پاکستانیوں کو وہاں لائسنس کنورژن یا چھٹیوں کے لیے پنجاب کا درست لائسنس چاہیے ہوتا ہے۔ وقت کے فرق کے باوجود واٹس ایپ پر رابطہ آسان ہے اور کارڈ گھر والے وصول کر لیتے ہیں۔</p>"
             "<h3>برطانیہ اور یورپ (اٹلی، اسپین، جرمنی، فرانس وغیرہ)</h3><p>برطانیہ اور یورپ میں مقیم پاکستانی اکثر <a href=\"/ur/services/renewal-international-driving-license/\">انٹرنیشنل ڈرائیونگ پرمٹ</a> سے پہلے لائسنس رینیو کرواتے ہیں۔ اپنی سہولت کے مطابق کسی بھی وقت واٹس ایپ پر پیغام کریں۔ کام پاکستانی وقت کے مطابق آگے بڑھتا ہے۔</p>"
             "<h3>شمالی امریکہ (امریکہ اور کینیڈا)</h3><p>امریکہ اور کینیڈا سے وقت کا فرق زیادہ ہے، اس لیے واٹس ایپ میسج سب سے آسان طریقہ ہے۔ شناختی کارڈ درست رکھیں کیونکہ ایکسپائر شناختی کارڈ پر تجدید نہیں ہوتی۔</p>"
             "<h3>ایشیا پیسیفک اور دیگر ممالک</h3><p>آسٹریلیا، ملائیشیا، چین، جاپان یا کسی بھی ملک سے یہی آن لائن طریقہ ہے۔ صرف کارڈ کی ترسیل کا پتہ پنجاب میں ہونا چاہیے۔</p>"),
            ("وہ عام غلطیاں جو اوورسیز لائسنس تجدید میں تاخیر کا باعث بنتی ہیں",
             "<p>بیرون ملک سے لائسنس تجدید میں تاخیر کی عام وجوہات یہ ہیں: <b>ایکسپائر شناختی کارڈ</b>، <b>سفید بیک گراؤنڈ کے بغیر تصویر</b>، 50 سال یا اس سے زیادہ عمر میں <b>میڈیکل سرٹیفیکیٹ نہ ہونا</b>، غلط سروس کا انتخاب، اور کوریئر کی کال کے وقت پنجاب والا <b>رابطہ نمبر بند ہونا</b>۔</p>"
             "<ol><li><b>ایکسپائر شناختی کارڈ:</b> درخواست سے پہلے شناختی کارڈ رینیو کروائیں۔</li><li><b>غلط تصویر:</b> سادہ سفید بیک گراؤنڈ والی صاف اور تازہ تصویر دیں۔</li><li><b>50 سال یا اس سے زیادہ عمر یا کمرشل لائسنس میں میڈیکل نہیں:</b> دستاویزات کے ساتھ لگائیں۔</li><li><b>لائسنس 5 سال یا اس سے زیادہ پرانا ایکسپائر:</b> اس کے لیے پولیس خدمت مرکز، ای خدمت مرکز یا کسی بھی ٹریفک لائسنسنگ آفس میں خود جانا ضروری ہے، آن لائن تجدید نہیں ہو سکتی۔</li><li><b>غلط سروس:</b> گم اور ایکسپائر لائسنس کے لیے گمشدگی رپورٹ کے ساتھ تجدید ہے، ڈپلیکیٹ نہیں۔</li><li><b>وصول کرنے والے سے رابطہ نہ ہونا:</b> کارڈ پہنچنے تک گھر والے کا فون آن رکھیں۔</li></ol>"
             f"<p><a href=\"{WA}\">واٹس ایپ</a> پر پانچ منٹ کی جانچ ان میں سے تقریباً ہر مسئلے سے بچا لیتی ہے۔</p>"),
        ],
        hero=(_AB_IMG + ".webp", _AB_HERO_ALT),
        related=(R["renew_guide"], R["track"], R["dup_guide"], R["valid_guide"], ("/ur/guides/international-driving-permit-renewal-duplicate-punjab/", "انٹرنیشنل ڈرائیونگ پرمٹ کی تجدید اور ڈپلیکیٹ", "دستاویزات، 5 سال کی حد اور ڈیلیوری"), R["character"], R["token"], R["transfer"], R["gk"]),
        sources=(("https://dastak.punjab.gov.pk/", "سرکاری دستک پورٹل"), ("https://dlims.punjab.gov.pk/", "پنجاب DLIMS (سرکاری)"), ("/ur/citizen-tools/", "پنجاب کے سرکاری پورٹلز کی فہرست"))),
    faqs=[
        ("کیا میں بیرون ملک سے پنجاب ڈرائیونگ لائسنس رینیو کروا سکتا ہوں؟",
         f"جی ہاں۔ اگر لائسنس آن لائن تجدید کا اہل ہو تو اوورسیز پاکستانی بیرون ملک سے پنجاب ڈرائیونگ لائسنس رینیو کروا سکتے ہیں۔ درخواست سرکاری پنجاب دستک سروس سے جاتی ہے، سرکاری فیس PSID سے ادا ہوتی ہے اور نیا کارڈ پاکستان میں آپ کے دیے ہوئے پتے پر آتا ہے۔ رجسٹرڈ دستک فیسیلیٹیٹر واٹس ایپ پر یہ سارا کام آپ کے لیے کروا سکتا ہے۔"),
        ("DLIMS یا دستک ایپ سے لائسنس کیسے رینیو کریں؟",
         f"جون 2026 سے پنجاب میں لائسنس کی تجدید کی درخواست پرانے DLIMS فارم کی بجائے سرکاری دستک ایپ سے ہوتی ہے۔ ایپ میں Doorstep Delivery، پھر Self یا On Behalf چنیں اور ہمارا رجسٹرڈ فیسیلیٹیٹر کوڈ لکھیں۔ پنجاب میں گھر کا کوئی فرد آپ کی طرف سے بکنگ کر سکتا ہے اور فیسیلیٹیٹر درخواست تیار کرتا ہے۔"),
        ("بیرون ملک سے تجدید کے لیے کون سی دستاویزات چاہئیں؟",
         "پنجاب ڈرائیونگ لائسنس کی تجدید کے لیے درست شناختی کارڈ، پرانا ڈرائیونگ لائسنس، سفید بیک گراؤنڈ والی تازہ تصویر، اور 50 سال یا اس سے زیادہ عمر یا کمرشل لائسنس ہو تو میڈیکل سرٹیفیکیٹ چاہیے۔ اصل لائسنس گم ہو گیا ہو تو ایف آئی آر یا گمشدگی رپورٹ بھی لازمی ہے۔ پہلے واٹس ایپ پر پیغام کریں۔ سروس کی تصدیق کے بعد صاف کاپیاں بھیج کر جانچ کروائیں۔"),
        ("میرا لائسنس گم بھی ہے اور ایکسپائر بھی۔ کون سی سروس چنوں؟",
         "ریگولر لائسنس کی تجدید چنیں اور باقی دستاویزات کے ساتھ گمشدگی کی رپورٹ اپ لوڈ کریں۔ ڈپلیکیٹ صرف اس گم شدہ لائسنس کے لیے ہے جو ابھی درست ہو اور جس کی میعاد میں ایک سال سے زیادہ باقی ہو۔ اگر لائسنس کو ایکسپائر ہوئے 5 سال یا اس سے زیادہ ہو چکے ہیں تو وہ آن لائن رینیو نہیں ہو سکتا۔"),
         ("میرا لائسنس 5 سال یا اس سے زیادہ پہلے ایکسپائر ہوا تھا۔ کیا بیرون ملک سے رینیو ہو سکتا ہے؟",
         f"نہیں۔ جس پنجاب ڈرائیونگ لائسنس کی مدت ختم ہوئے 5 سال یا اس سے زیادہ ہو چکے ہوں وہ بیرون ملک سے آن لائن رینیو نہیں ہو سکتا۔ درخواست گزار کو پنجاب میں پولیس خدمت مرکز، ای خدمت مرکز یا کسی بھی ٹریفک لائسنسنگ آفس خود جانا ہوگا۔ سفر سے پہلے اپنے لائسنس کی تفصیل ہمیں واٹس ایپ پر بھیجیں تاکہ آپ کا کیس کنفرم ہو جائے۔"),
        ("کیا 50 سال یا اس سے زیادہ عمر یا کمرشل لائسنس پر میڈیکل سرٹیفیکیٹ ضروری ہے؟",
         f"جی ہاں۔ 50 سال یا اس سے زیادہ عمر یا کمرشل لائسنس (LTV، HTV، PSV) والے درخواست گزار کے لیے پنجاب ڈرائیونگ لائسنس کی تجدید پر میڈیکل سرٹیفیکیٹ لازمی ہے۔ اگر میڈیکل بیرون ملک کسی ڈاکٹر سے کروایا ہے تو پہلے سرٹیفیکیٹ ہمیں واٹس ایپ پر بھیجیں تاکہ آپ کو درست رہنمائی دی جا سکے۔"),
        ("کیا غیر ملکی موبائل نمبر کے ساتھ بیرون ملک سے پنجاب ڈرائیونگ لائسنس کی تجدید ہو سکتی ہے؟",
         "جی ہاں، لیکن بیرون ملک سے پنجاب ڈرائیونگ لائسنس کی تجدید کے لیے الرٹس اور کوریئر ڈیلیوری کال کی خاطر پاکستانی موبائل نمبر چاہیے۔ زیادہ تر اوورسیز پاکستانی پنجاب میں اہلِ خانہ کے ذریعے On Behalf اپلائی کرتے ہیں یا فعال پاکستانی رومنگ سم رکھتے ہیں۔ سرکاری نظام OTP آپ کے اپنے رجسٹرڈ موبائل نمبر پر SMS یا دستک ایپ میں بھیجتا ہے۔ اسے صرف رجسٹرڈ فیسیلیٹیٹر محمد عثمان (کوڈ 90807) کو، اور صرف اپنی فعال درخواست کے دوران بتائیں۔ کسی اور کو ہرگز نہ بتائیں۔ بکنگ سے پہلے واٹس ایپ پر رابطہ کریں، ہم بہترین طریقہ بتا دیں گے۔"),
        ("بیرون ملک سے لائسنس تجدید کی فیس کتنی ہے؟",
         "بیرون ملک سے پنجاب ڈرائیونگ لائسنس کی تجدید کی سرکاری فیس وہی ہے جو پاکستان میں ہے۔ یہ لائسنس کی کیٹیگری، 1 سے 5 سال کی مدت اور جرمانے (اگر ہو) کے حساب سے بنتی ہے۔ اندازے کے لیے دستک 90807 فیس کیلکولیٹر استعمال کریں، حتمی رقم ہمیشہ سرکاری PSID پر لکھی ہوتی ہے۔"),
        ("بیرون ملک سے پنجاب کا ای لائسنس کیسے ڈاؤن لوڈ کریں؟",
         "پنجاب ڈرائیونگ لائسنس کی تجدید منظور ہونے کے بعد ڈیجیٹل ای لائسنس سرکاری پنجاب لائسنسنگ سروس پر شناختی کارڈ نمبر سے دیکھا جا سکتا ہے۔ درست سرکاری لنک ہمارے سرکاری پورٹلز کے صفحے پر موجود ہے۔ ای لائسنس اور اصل کارڈ الگ الگ مراحل ہیں، اس لیے دونوں کا ریکارڈ محفوظ رکھیں۔"),
        ("پاکستان میں انٹرنیشنل ڈرائیونگ لائسنس کیسے رینیو کریں؟",
         f"پنجاب سے جاری انٹرنیشنل ڈرائیونگ پرمٹ سرکاری دستک سروس سے رینیو ہوتا ہے۔ سرکاری مینول کے مطابق کم از کم 6 ماہ کی مدت والا پاکستانی پاسپورٹ اور ویزا، اور درست پنجاب ڈرائیونگ لائسنس چاہیے۔ تفصیل کے لیے انٹرنیشنل ڈرائیونگ لائسنس کی تجدید کا صفحہ دیکھیں یا ہم سے واٹس ایپ پر پوچھیں۔"),
        ("کیا برطانیہ یا متحدہ عرب امارات کے لائسنس پر پاکستان میں گاڑی چلا سکتے ہیں؟",
         f"برطانیہ، متحدہ عرب امارات یا کسی دوسرے ملک کے لائسنس پر پاکستان میں گاڑی چلانے کا انحصار پاکستانی لائسنسنگ اداروں کے موجودہ قواعد اور آپ کے قیام کی مدت پر ہے۔ دستک 90807 غیر ملکی لائسنس جاری یا کنورٹ نہیں کرتا۔ متعلقہ ادارے سے قاعدہ چیک کریں یا درست سرکاری طریقے کے لیے ہم سے واٹس ایپ پر پوچھیں۔"),
        ("کیا بیرون ملک رہتے ہوئے پنجاب کا ڈرائیونگ لائسنس آن لائن رینیو ہو سکتا ہے؟",
         "جی ہاں۔ اگر لائسنس کی مدت ختم ہوئے 5 سال سے کم عرصہ ہوا ہے تو اوورسیز پاکستانی بیرون ملک سے ہی پنجاب ڈرائیونگ لائسنس آن لائن رینیو کروا سکتے ہیں۔ درخواست سرکاری دستک سروس سے جاتی ہے، فیس PSID سے ادا ہوتی ہے اور نیا کارڈ پنجاب میں گھر کے پتے پر آتا ہے۔"),
        ("اوورسیز پاکستانی کو لائسنس کی تجدید کے لیے کون سے کاغذات چاہئیں؟",
         "درست شناختی کارڈ، پرانا ڈرائیونگ لائسنس، سفید بیک گراؤنڈ والی تازہ تصویر، اور اگر عمر 50 سال یا اس سے زیادہ ہے یا کمرشل لائسنس ہے تو میڈیکل سرٹیفیکیٹ۔ لائسنس گم ہو گیا ہو تو ایف آئی آر یا گمشدگی رپورٹ بھی چاہیے۔ پہلے واٹس ایپ پر پیغام کریں۔ سروس کی تصدیق کے بعد کاغذات بھیج کر جانچ کروا لیں۔"),
        ("کون سے ممالک پاکستانی ڈرائیونگ لائسنس قبول کرتے ہیں؟",
         "ہر ملک کے قواعد الگ ہیں۔ کئی ممالک مختصر قیام والے مسافروں کو درست پاکستانی ڈرائیونگ لائسنس کے ساتھ انٹرنیشنل ڈرائیونگ پرمٹ پر گاڑی چلانے دیتے ہیں، جبکہ وہاں رہنے والوں کو عموماً مقامی لائسنس بنوانا پڑتا ہے۔ اپنے ملک کی ٹریفک اتھارٹی سے تصدیق کریں۔ سفر سے پہلے پنجاب کا لائسنس اور پھر انٹرنیشنل ڈرائیونگ پرمٹ رینیو کروائیں۔"),
    ]))

_FC = "/ur/guides/what-is-maryam-ki-dastak-facilitator-code/"
_FC_IMG = "/assets/maryam-ki-dastak-facilitator-code-punjab-dastak-90807-v2"
_FC_HERO_ALT = "مریم کی دستک ایپ میں فیسیلیٹیٹر کوڈ کی وضاحت کا بینر، فون پکڑے نوجوان کے ساتھ، دستک آن لائن ڈاکومنٹ فیسیلیٹیشن (رجسٹرڈ فیسیلیٹیٹر کوڈ 90807)، پنجاب، پاکستان"
_FC_X = 'target="_blank" rel="noopener noreferrer"'
_FC_HL = '<span class="ltr">1202</span>'
_FC_CALC = "/ur/calculators/"
_FC_WA = "https://wa.me/923455583530?text=Assalam%20o%20Alaikum.%20Mujhe%20Facilitator%20Code%2090807%20ke%20sath%20Dastak%20service%20book%20karni%20hai."
_FC_CTA_TOP = (f'<div class="card quick guide-cta"><b>دستک کی درخواست کسی تصدیق شدہ فیسیلیٹیٹر سے کروانا چاہتے ہیں؟</b><p>رجسٹرڈ فیسیلیٹیٹر کوڈ {CODE} کے ساتھ بک کریں: واٹس ایپ پر دستاویزات کی مفت جانچ، یا پہلے سرکاری فیس کا اندازہ لگائیں۔</p>'
               f'<div class="row"><a class="btn g" data-ga-event="guide_whatsapp_click" href="{_FC_WA}">واٹس ایپ {PHONE}</a><a class="btn o" data-ga-event="guide_calculator_click" href="{_FC_CALC}">فیس کیلکولیٹرز</a></div></div>')
_FC_CTA_MID = (f'<div class="card quick guide-cta"><b>دستاویزات کے بارے میں شک ہے؟ پہلے رجسٹرڈ فیسیلیٹیٹر سے چیک کروائیں</b><p>مریم کی دستک کے رجسٹرڈ فیسیلیٹیٹر <b>محمد عثمان (کوڈ {CODE})</b> جمع کروانے سے پہلے آپ کا شناختی کارڈ، تصاویر اور سروس کے کاغذات دیکھتے ہیں، تاکہ چھوٹی غلطی کی وجہ سے درخواست نہ رکے۔</p>'
               f'<div class="row"><a class="btn g" data-ga-event="guide_whatsapp_click" href="{_FC_WA}">واٹس ایپ پر پوچھیں</a><a class="btn o" data-ga-event="guide_calculator_click" href="{_FC_CALC}">فیس کا اندازہ لگائیں</a></div></div>')
_FC_IMG_STEPS = '<figure class="guide-figure"><img src="/assets/book-dastak-doorstep-service-facilitator-code-90807.webp" width="1600" height="900" loading="lazy" decoding="async" alt="پنجاب میں دستک ڈور اسٹیپ سروس بک کرنے کے چار مراحل: سروس چنیں، ڈور اسٹیپ ڈیلیوری، فیسیلیٹیٹر کوڈ 90807 لکھیں، درخواست جمع کریں"></figure>'
_FC_IMG_VERIFY = '<figure class="guide-figure"><img src="/assets/verify-dastak-facilitator-code-helpline-1202.webp" width="1600" height="893" loading="lazy" decoding="async" alt="دستاویزات دینے سے پہلے دستک فیسیلیٹیٹر کی تصدیق کی فہرست: سرکاری ہیلپ لائن 1202 پر کال کریں، نام اور کوڈ ملائیں، PSID کے علاوہ کوئی ادائیگی نہ کریں"></figure>'

def _fc_top(b):
    k = '</div>\n<nav class="guide-contents'
    assert b.count(k) == 1
    return b.replace(k, '</div>' + _FC_CTA_TOP + '\n<nav class="guide-contents', 1)

PAGES.append(dict(
    path="/guides/what-is-maryam-ki-dastak-facilitator-code/", kind="guide", main_class="service-detail page-shell", en_title="Maryam Ki Dastak Facilitator Code",
    faq_h2="مریم کی دستک فیسیلیٹیٹر کوڈ: اکثر پوچھے جانے والے سوالات", date="2026-12-30", published="2026-11-30", css=["/assets/guide-extras.css?v=5"], meta="شائع: 30 نومبر 2026 · اپ ڈیٹ: 30 دسمبر 2026 · تحریر: محمد عثمان، رجسٹرڈ فیسیلیٹیٹر",
    title="فیسیلیٹیٹر کوڈ کیا ہے؟ مریم کی دستک ایپ میں استعمال کا طریقہ",
    desc="دستک پنجاب میں فیسیلیٹیٹر کوڈ کیا ہے، دستک ایپ میں کہاں لکھیں، سیلف سروس اور ڈور اسٹیپ ڈیلیوری کا فرق، اور ہیلپ لائن 1202 سے فیسیلیٹیٹر کی تصدیق۔",
    h1="مریم کی دستک فیسیلیٹیٹر کوڈ: مطلب اور استعمال کا طریقہ", eyebrow='<p class="eyebrow">مریم کی دستک گائیڈ</p>',
    og=_FC_IMG + "-og.jpg", og_alt=_FC_HERO_ALT,
    crumbs=[("گائیڈز", "/ur/guides/"), ("فیسیلیٹیٹر کوڈ", _FC)],
    body=_fc_top(guide_body(
        "فیسیلیٹیٹر کوڈ مریم کی دستک کے ہر رجسٹرڈ فیسیلیٹیٹر کا اپنا منفرد نمبر ہوتا ہے۔ سب کے لیے ایک کوڈ نہیں ہوتا۔ یہ کوڈ سرکاری دستک ایپ میں ڈور اسٹیپ ڈیلیوری کے راستے پر لکھا جاتا ہے، سیلف سروس میں نہیں۔ دستاویزات دینے سے پہلے سرکاری ہیلپ لائن 1202 سے فیسیلیٹیٹر کا نام اور کوڈ تصدیق کریں۔",
        [
            ("مریم کی دستک پنجاب میں فیسیلیٹیٹر کوڈ کیا ہے؟",
             "<p class=\"answer-block\">مریم کی دستک میں <b>فیسیلیٹیٹر کوڈ</b> پنجاب کے ہر رجسٹرڈ فیسیلیٹیٹر کو دیا گیا منفرد نمبر ہے۔ شہری یہ کوڈ سرکاری دستک ایپ میں ڈور اسٹیپ ڈیلیوری کے راستے پر لکھتے ہیں، تاکہ ان کی درخواست سیدھی اسی فیسیلیٹیٹر کے پاس جائے جسے انہوں نے خود چنا اور جس پر انہیں بھروسہ ہے۔</p>"
             "<p><b>مریم کی دستک</b> حکومتِ پنجاب کا گھر کی دہلیز پر سرکاری خدمات کا پروگرام ہے۔ اس کے ذریعے ڈرائیونگ لائسنس، پولیس سرٹیفکیٹ، گاڑی کی منتقلی اور بہت سی دوسری دستاویزات سرکاری <a href=\"https://dastak.punjab.gov.pk/\" " + _FC_X + ">دستک پورٹل</a> اور ایپ سے بنتی ہیں، اور رجسٹرڈ فیسیلیٹیٹر شہریوں کو درست درخواست جمع کروانے میں مدد دیتے ہیں۔</p>"
             "<p>کچھ لوگ اسے <b>ایمپلائی کوڈ</b> بھی کہتے ہیں، ایپ میں اس خانے پر <span class=\"ltr\">Facilitator Code (Optional)</span> اور اندر <span class=\"ltr\">Enter Facilitator Employee Code</span> لکھا ہوتا ہے۔ گوجرخان میں اکثر شہری میرے پاس وہ کوڈ لے کر آتے ہیں جو کسی رشتہ دار یا فیس بک پوسٹ نے دیا ہو، اور پوچھتے ہیں کہ اس کا مطلب کیا ہے اور کیا اسے ایپ میں لکھنا محفوظ ہے۔</p>"),
            ("کیا دستک پنجاب میں سب کے لیے ایک ہی فیسیلیٹیٹر کوڈ ہے؟",
             "<p class=\"answer-block\">دستک پنجاب میں سب کے لیے ایک عام فیسیلیٹیٹر کوڈ نہیں ہوتا۔ مریم کی دستک پروگرام کے ہر رجسٹرڈ فیسیلیٹیٹر کا اپنا الگ کوڈ ہے۔ آپ جو کوڈ لکھتے ہیں وہی طے کرتا ہے کہ درخواست کس فیسیلیٹیٹر کو ملے گی، اس لیے صرف اسی کا کوڈ لکھیں جسے آپ جانتے ہوں اور جس کی تصدیق کر چکے ہوں۔</p>"
             "<p>ویڈیوز اور پوسٹس میں بعض اوقات ایک نمبر ایسے بتایا جاتا ہے جیسے وہ سب کے لیے ہو، حالانکہ وہ کسی ایک فیسیلیٹیٹر کا ذاتی کوڈ ہوتا ہے۔ اسے لکھنے سے آپ کی درخواست اسی شخص کے پاس جاتی ہے، کسی سرکاری دفتر کے پاس نہیں۔</p>"
             "<p>ایسا فیسیلیٹیٹر چنیں جس سے فون پر رابطہ ہو سکے، اور دستاویزات دینے سے پہلے سرکاری ہیلپ لائن سے کوڈ والے کا نام تصدیق کروا لیں۔ تصدیق کا طریقہ اسی گائیڈ میں آگے دیا گیا ہے۔</p>"),
            ("ڈرائیونگ لائسنس کے لیے فیسیلیٹیٹر کوڈ کہاں لکھیں؟",
             "<p class=\"answer-block\">ڈرائیونگ لائسنس ہو یا ڈور اسٹیپ ڈیلیوری کی کوئی اور سروس، <b>فیسیلیٹیٹر کوڈ</b> کا خانہ دستک ایپ کے فارم میں آخر کے قریب آتا ہے، یعنی تفصیل، تاریخ، وقت اور پتے کے بعد۔ یہ خانہ اختیاری ہے۔ کوڈ لکھیں، دستاویزات اور اقرار نامے پر ٹک کریں، پھر درخواست جمع کریں۔</p>"
             + _FC_IMG_STEPS +
             "<ol><li>سرکاری <b>دستک ایپ</b> (مریم کی دستک) کھولیں اور موبائل نمبر سے سائن ان کریں۔</li><li><b>سروس منتخب کریں:</b> مثلاً ڈرائیونگ لائسنس کی تجدید، پولیس کیریکٹر سرٹیفکیٹ یا گاڑی کی منتقلی۔</li><li><b>ڈور اسٹیپ ڈیلیوری چنیں:</b> یہ رجسٹرڈ فیسیلیٹیٹر والا راستہ ہے۔</li><li><b>خود یا کسی کی طرف سے:</b> اپنے لیے ہو تو خود، کسی دوسرے کے لیے ہو تو کسی کی طرف سے۔</li><li><b>تفصیل درج کریں۔</b> ڈرائیونگ لائسنس کی سروس میں درست تفصیل لکھ کر <b>چیک سٹیٹس</b> دبائیں۔</li><li><b>تاریخ، وقت اور نقشے پر پتا</b> منتخب کریں۔</li><li><b>فیسیلیٹیٹر کوڈ</b> اختیاری والے خانے میں لکھیں۔</li><li><b>موجود دستاویزات پر ٹک کریں،</b> اقرار نامہ قبول کریں اور <span class=\"ltr\">Submit Request</span> دبائیں۔</li></ol>"
             "<p><b>ڈور اسٹیپ ڈیلیوری میں آپ کو کچھ اپ لوڈ نہیں کرنا پڑتا۔</b> دستاویزات تیار رکھیں؛ فیسیلیٹیٹر انہیں خود لیتا ہے اور آپ کا کام مکمل کرتا ہے۔ سرکاری چارجز صرف سرکاری سسٹم کے PSID سے ادا ہوتے ہیں۔</p>"
             "<p>کوڈ کا خانہ نظر نہ آئے تو عموماً آپ سیلف سروس کے راستے پر ہوتے ہیں۔ واپس جا کر <b>ڈور اسٹیپ ڈیلیوری</b> چنیں۔ ایپ کی اسکرینیں وقتاً فوقتاً بدلتی ہیں، اس لیے سرکاری ایپ کی ہدایات پر عمل کریں۔</p>"),
            ("دستک درخواست جمع نہیں ہو رہی؟ 3 عام غلطیاں",
             "<p class=\"answer-block\">پنجاب میں دستک ڈور اسٹیپ ڈیلیوری کی درخواست عموماً تین وجہ سے جمع نہیں ہوتی: ڈرائیونگ لائسنس کی سروس میں چیک سٹیٹس نہ دبانا، نقشے کے بجائے پتا ہاتھ سے لکھنا، یا ایسا دن اور وقت چننا جس کی بکنگ کے اصول اجازت نہیں دیتے۔</p>"
             "<h3>1۔ چیک سٹیٹس نہیں دبایا</h3><p>لائسنس کی تجدید، ڈپلیکیٹ لائسنس، انٹرنیشنل ڈرائیونگ پرمٹ کی تجدید اور لرنر کی تجدید میں سبز <b>چیک سٹیٹس</b> بٹن ضروری ہے۔ درست تفصیل لکھ کر اسے دبائیں، ورنہ <b>جمع کرنے کا بٹن بند رہتا ہے</b>۔ کیریکٹر سرٹیفکیٹ جیسی دوسری سروسز میں یہ مرحلہ نہیں ہوتا۔</p>"
             "<h3>2۔ پتا ہاتھ سے لکھا</h3><p>پتا ہاتھ سے مت لکھیں، ورنہ ایپ ایرر دکھاتی ہے اور درخواست جمع نہیں ہوتی۔ نقشہ کھولیں، اسے اپنی درست جگہ پر لائیں اور پتا کنفرم کریں۔</p>"
             "<h3>3۔ تاریخ یا وقت درست نہیں</h3><ul class=\"checklist\"><li>بکنگ کم از کم <b>2 گھنٹے بعد</b> کی ہوتی ہے۔ شام 4 بجے آپ 6 بجے یا بعد کا وقت چن سکتے ہیں، ساڑھے پانچ نہیں۔</li><li>پیر سے ہفتہ تک شام 6 بجے کے بعد کی بکنگ اگلے دن صبح 9 بجے سے ہوتی ہے۔</li><li>اتوار یا چھٹی کے دن کے لیے بکنگ نہیں ہوتی۔</li></ul>"),
            ("دستک سیلف سروس اور ڈور اسٹیپ ڈیلیوری میں کیا فرق ہے؟",
             "<p class=\"answer-block\">دستک سیلف سروس میں درخواست اور ہر اگلا مرحلہ آپ خود کرتے ہیں اور فیسیلیٹیٹر کوڈ استعمال نہیں ہوتا۔ پنجاب میں ڈور اسٹیپ ڈیلیوری میں رجسٹرڈ فیسیلیٹیٹر آپ کی دستاویزات لے کر پورا کام خود کرتا ہے، آپ کو کچھ اپ لوڈ نہیں کرنا پڑتا۔ دونوں سرکاری راستے ہیں؛ انتخاب آپ پر ہے۔</p>"
             "<div class=\"table-wrap\"><table><caption>دستک سیلف سروس اور ڈور اسٹیپ ڈیلیوری کا موازنہ</caption><thead><tr><th scope=\"col\">نکتہ</th><th scope=\"col\">سیلف سروس</th><th scope=\"col\">ڈور اسٹیپ ڈیلیوری (رجسٹرڈ فیسیلیٹیٹر)</th></tr></thead><tbody>"
             "<tr><td>فیسیلیٹیٹر کوڈ</td><td>استعمال نہیں ہوتا</td><td>ایپ میں لکھا جاتا ہے</td></tr><tr><td>فارم کون بھرتا ہے</td><td>آپ خود</td><td>فیسیلیٹیٹر آپ کے ساتھ تیار کرتا ہے</td></tr><tr><td>جمع کروانے سے پہلے جانچ</td><td>آپ کی اپنی</td><td>فیسیلیٹیٹر شناختی کارڈ، تصاویر اور کاغذات دیکھتا ہے</td></tr><tr><td>اعتراض دور کرنا</td><td>خود پیروی کرتے ہیں</td><td>فیسیلیٹیٹر رہنمائی کرتا ہے</td></tr><tr><td>سرکاری فیس کی ادائیگی</td><td>سرکاری سسٹم کا PSID</td><td>سرکاری سسٹم کا PSID</td></tr><tr><td>کام کا وقت</td><td>متعلقہ محکمہ طے کرتا ہے</td><td>متعلقہ محکمہ طے کرتا ہے</td></tr></tbody></table></div>"
             "<p>میرے تجربے میں زیادہ تر درخواستیں چھوٹی غلطیوں سے رکتی ہیں: دھندلا شناختی کارڈ، رنگین پس منظر والی تصویر، یا غلط سروس کا انتخاب۔ فیسیلیٹیٹر یہ غلطیاں جمع کروانے سے پہلے پکڑ لیتا ہے۔ محکمے کا فیصلہ فیسیلیٹیٹر جلدی نہیں کروا سکتا۔</p>"),
            ("دستاویزات دینے سے پہلے فیسیلیٹیٹر کوڈ کی تصدیق کیسے کریں؟",
             "<p class=\"answer-block\">دستک فیسیلیٹیٹر کوڈ کی تصدیق کے لیے مریم کی دستک کی سرکاری ہیلپ لائن 1202 پر کال کریں اور فیسیلیٹیٹر کا نام اور کوڈ تصدیق کروائیں۔ تفصیل ملنے کے بعد ہی شناختی کارڈ اور دستاویزات دیں، ہر کام سرکاری دستک ایپ میں رکھیں، اور سرکاری چارجز صرف PSID سے ادا کریں۔</p>"
             "<h3>تصدیق اور دھوکہ دہی سے بچاؤ کی فہرست</h3><ul class=\"checklist\">"
             f"<li><b>ہیلپ لائن {_FC_HL} پر کال کریں:</b> سرکاری دستک ہیلپ لائن بتا سکتی ہے کہ کوڈ کسی رجسٹرڈ فیسیلیٹیٹر کا ہے یا نہیں۔</li>"
             "<li><b>نام اور کوڈ ملائیں:</b> بتایا گیا نام اسی شخص کا ہو جس سے آپ بات کر رہے ہیں۔</li><li><b>سرکاری ایپ میں رہیں:</b> درخواست دستک ایپ یا پورٹل سے جمع ہوتی ہے، کسی نجی فارم سے نہیں۔</li><li><b>ادائیگی صرف PSID سے:</b> سرکاری فیس کبھی ذاتی اکاؤنٹ یا والٹ میں نہ بھیجیں۔</li><li><b>OTP احتیاط سے دیں:</b> OTP صرف اسی فیسیلیٹیٹر کو دیں جسے آپ نے بک کیا ہے، اور صرف اپنی فعال درخواست کے لیے۔ پاس ورڈ یا بینکنگ کوڈ کبھی نہ دیں۔</li><li><b>PSID کی رسید سنبھالیں:</b> دستاویز ملنے تک ادائیگی کی تصدیق محفوظ رکھیں۔</li></ul>"
             "<h3>دستک ایپ میں اپنے فیسیلیٹیٹر کی جانچ کریں</h3>"
             f"<p>فیسیلیٹیٹر کوڈ کے ساتھ ڈور اسٹیپ ڈیلیوری بک کرنے کے بعد آپ کی درخواست میں مقرر فیسیلیٹیٹر (ایپ میں Muavin لکھا ہوتا ہے) کا نام، تصویر، ستاروں والی ریٹنگ اور کال یا پیغام کے بٹن نظر آتے ہیں۔ دیکھ لیں کہ یہ اسی شخص کی تفصیل ہے جس سے آپ مل رہے ہیں۔ اگر نہ ملے تو رک جائیں اور ہیلپ لائن {_FC_HL} پر کال کریں۔</p>"
             "<p>ایپ انگریزی میں ہو تو یہ نام نظر آئیں گے:</p><ol>"
             "<li>سرکاری دستک ایپ کھولیں اور <b>Dastak Requests</b> میں جائیں۔</li><li><b>On-Going Requests</b> پر ٹیپ کریں، پھر اپنی سروس چنیں۔</li><li><b>Muavin Details</b> کارڈ میں نام، تصویر اور ریٹنگ دیکھیں۔</li><li><b>Service Tracking</b> میں Request Placed سے Service Completed تک مراحل دیکھیں۔</li></ol>"
             "<figure class=\"guide-figure guide-figure-narrow\"><img src=\"/assets/dastak-app-facilitator-details-90807.webp\" width=\"1000\" height=\"390\" loading=\"lazy\" decoding=\"async\" alt=\"دستک ایپ کا Muavin Details کارڈ جس میں مقرر فیسیلیٹیٹر کا نام، تصویر، پانچ ستاروں کی ریٹنگ اور کال اور پیغام کے بٹن نظر آتے ہیں\"></figure>"
             "<figure class=\"guide-figure guide-figure-narrow\"><img src=\"/assets/dastak-app-service-tracking-steps-90807.webp\" width=\"1000\" height=\"1295\" loading=\"lazy\" decoding=\"async\" alt=\"دستک ایپ میں Service Tracking کے مراحل، Request Placed سے Service Completed تک، مکمل ہو چکی ڈور اسٹیپ درخواست کے لیے\"></figure>"
             "<p>سیلف سروس میں کوڈ کا خانہ نہیں ہوتا، اس لیے وہاں فیسیلیٹیٹر کارڈ نظر نہیں آتا۔</p>"
             + _FC_IMG_VERIFY +
             f"<p>پنجاب کے حکام عوامی طور پر خبردار کر چکے ہیں کہ جعلی ویب سائٹس، سوشل میڈیا پیجز اور ایجنٹ مریم کی دستک کے نام پر پیسے بٹورتے ہیں، اس لیے یہ چند منٹ کی جانچ ضروری ہے۔ ہیلپ لائن {_FC_HL} مریم کی دستک کی سرکاری ہیلپ لائن ہے، کسی کا ذاتی نمبر نہیں۔ تصدیق کے بارے میں مزید <a href=\"/ur/about/\">ہمارے بارے میں</a> صفحے پر پڑھیں۔</p>"),
            ("فیسیلیٹیٹر کوڈ 90807 سے دستک سروس کیسے بک کریں؟",
             f"<p class=\"answer-block\">فیسیلیٹیٹر کوڈ 90807 سے دستک سروس بک کرنے کے لیے سرکاری دستک ایپ میں سروس چنیں، ڈور اسٹیپ ڈیلیوری منتخب کریں، اختیاری خانے میں 90807 لکھیں اور درخواست جمع کریں۔ پھر فیسیلیٹیٹر آپ کی دستاویزات لیتا ہے، درخواست مکمل کرتا ہے اور محکمے کے فیصلے تک رہنمائی کرتا ہے۔</p>"
             f"<p><b>یہ کوڈ کس کا ہے؟</b> فیسیلیٹیٹر کوڈ {CODE} محمد عثمان کا ہے، جو حکومتِ پنجاب کے مریم کی دستک پروگرام کے رجسٹرڈ سٹیزن فیسیلیٹیٹر ہیں اور گوجرخان، راولپنڈی میں رہتے ہیں۔ میں کوئی سرکاری دفتر نہیں ہوں۔ ہیلپ لائن {_FC_HL} سے نام اور کوڈ تصدیق کریں، یا <a href=\"/ur/about/\">ہمارے بارے میں</a> کا صفحہ دیکھیں۔</p>"
             "<ol><li><b>پہلے پیغام بھیجیں (اختیاری):</b> سروس کا نام اور شہر واٹس ایپ پر بتائیں تاکہ ہم درکار دستاویزات بتا سکیں۔</li><li><a href=\"#s3\">اوپر دیے گئے مراحل</a> سے <b>ایپ میں بکنگ کریں</b>۔</li><li><b>دستاویزات تیار رکھیں۔</b> اپ لوڈ نہیں کرنی؛ فیسیلیٹیٹر خود لیتا ہے۔</li><li>سسٹم سے بنا <b>PSID ادا کریں</b> اور رسید سنبھالیں۔</li><li><b>کام ہم مکمل کرتے ہیں:</b> بلا تاخیر جمع کرواتے ہیں، اور محکمے کا اعتراض آئے تو رہنمائی کرتے ہیں۔</li></ol>"
             "<p><b>آپ کے ملک یا کنکشن سے ایپ نہیں کھل رہی؟</b> پہلے ہمیں واٹس ایپ کریں۔ ہم سروس اور علاقہ کنفرم کر کے آپ کی طرف سے کام بک کرتے ہیں، اور اس کے بعد ہی واٹس ایپ پر دستاویزات مانگتے ہیں۔ پورا طریقہ <a href=\"/ur/how-it-works/\">طریقہ کار</a> صفحے پر دیکھیں۔</p>" + _FC_CTA_MID),
            ("فیسیلیٹیٹر کے ذریعے پنجاب کی کون سی سروسز بک ہو سکتی ہیں؟",
             "<p class=\"answer-block\">پنجاب میں رجسٹرڈ دستک فیسیلیٹیٹر کے ذریعے ڈرائیونگ لائسنس کی تجدید، ڈپلیکیٹ لائسنس، لرنر پرمٹ، پولیس کیریکٹر سرٹیفکیٹ، گاڑی کی ملکیت کی منتقلی، ٹوکن ٹیکس اور بہت سی دوسری سروسز آن لائن بک ہوتی ہیں۔ ڈومیسائل اور سول سرٹیفکیٹس جیسی کچھ سروسز گوجرخان اور راولپنڈی میں مقامی طور پر ہوتی ہیں۔</p>"
             "<div class=\"table-wrap\"><table><caption>مقبول سروسز اور مزید معلومات</caption><thead><tr><th scope=\"col\">سروس</th><th scope=\"col\">علاقہ</th><th scope=\"col\">گائیڈ یا ٹول</th></tr></thead><tbody>"
             "<tr><td>ڈرائیونگ لائسنس تجدید، ڈپلیکیٹ، لرنر پرمٹ</td><td>پورا پنجاب، آن لائن</td><td><a href=\"/ur/guides/punjab-driving-license-renewal-online/\">لائسنس تجدید گائیڈ</a></td></tr>"
             "<tr><td>پولیس کیریکٹر سرٹیفکیٹ</td><td>پورا پنجاب، آن لائن</td><td><a href=\"/ur/guides/punjab-police-character-certificate-online/\">کیریکٹر سرٹیفکیٹ گائیڈ</a></td></tr>"
             "<tr><td>گاڑی، موٹر سائیکل اور ای بائیک کی منتقلی</td><td>پورا پنجاب، آن لائن</td><td><a href=\"/ur/calculators/\">فیس کیلکولیٹرز</a></td></tr>"
             "<tr><td>ڈومیسائل سرٹیفکیٹ</td><td>گوجرخان اور راولپنڈی</td><td><a href=\"/ur/guides/domicile-stamp-paper-gujar-khan-rawalpindi/\">ڈومیسائل گائیڈ</a></td></tr></tbody></table></div>"
             "<p><b>لائسنس کی تجدید کرنی ہے؟</b> بک کرنے سے پہلے <a href=\"/ur/calculators/tools/punjab-driving-license-fee-calculator\">پنجاب ڈرائیونگ لائسنس فیس کیلکولیٹر</a> سے سرکاری فیس کا اندازہ لگائیں۔</p>"),
        ],
        hero=(_FC_IMG + ".webp", _FC_HERO_ALT),
        related=(("/ur/how-it-works/", "طریقہ کار", "رجسٹرڈ فیسیلیٹیٹر کے ساتھ بکنگ کیسے ہوتی ہے"), ("/ur/about/", "ہمارے بارے میں", "محمد عثمان، رجسٹرڈ فیسیلیٹیٹر اور تصدیق کا طریقہ"), R["renew_guide"], R["calc"]),
        doorstep=False,
        sources=(("https://dastak.punjab.gov.pk/", "سرکاری دستک پورٹل (مریم کی دستک)"), ("https://pitb.gov.pk/node/10045", "PITB: فیسیلیٹیٹر رجسٹریشن کے لیے دستک فیسیلیٹیٹرز ایپ (سرکاری)")))),
    faqs=[
        ("مریم کی دستک فیسیلیٹیٹر کوڈ (ایمپلائی کوڈ) کیا ہے؟",
         "فیسیلیٹیٹر کوڈ حکومتِ پنجاب کے مریم کی دستک پروگرام میں ہر رجسٹرڈ فیسیلیٹیٹر کا منفرد نمبر ہے۔ کچھ لوگ اسے ایمپلائی کوڈ بھی کہتے ہیں۔ دستک ایپ میں ڈور اسٹیپ ڈیلیوری کے راستے پر یہ کوڈ لکھا جاتا ہے تاکہ درخواست آپ کے چنے ہوئے فیسیلیٹیٹر کو جائے۔"),
        ("کیا دستک پنجاب میں سب کے لیے ایک ہی فیسیلیٹیٹر کوڈ ہے؟",
         "نہیں۔ دستک پنجاب میں سب کے لیے ایک کوڈ نہیں ہوتا۔ ہر رجسٹرڈ فیسیلیٹیٹر کا اپنا منفرد کوڈ ہے، اور آپ کا لکھا ہوا کوڈ طے کرتا ہے کہ درخواست کس کو ملے گی۔ سوشل میڈیا پر 'سب کے لیے ایک کوڈ' والی پوسٹس سے محتاط رہیں۔"),
        ("دستک ایپ میں جمع کرنے کا بٹن بند کیوں ہے؟ (Submit button band kyun hai)",
         "ڈرائیونگ لائسنس کی سروس میں درست تفصیل لکھ کر سبز چیک سٹیٹس بٹن دبائیں۔ پھر تاریخ، وقت اور نقشے پر پتا مکمل کریں، دستاویزات پر ٹک کریں اور اقرار نامہ قبول کریں۔ ضروری مراحل مکمل ہونے تک جمع کرنے کا بٹن بند رہتا ہے۔"),
        ("کیا ڈور اسٹیپ ڈیلیوری میں دستاویزات اپ لوڈ کرنی پڑتی ہیں؟",
         "نہیں۔ ڈور اسٹیپ ڈیلیوری میں آپ کو کچھ اپ لوڈ نہیں کرنا پڑتا۔ درکار دستاویزات تیار رکھیں؛ فیسیلیٹیٹر انہیں لے کر آپ کی طرف سے کام مکمل کرتا ہے۔"),
        ("دستک ایپ میں فیسیلیٹیٹر کوڈ کا خانہ کیوں نظر نہیں آتا؟ (Code wala khana nahi aa raha)",
         "فیسیلیٹیٹر کوڈ کا خانہ ڈور اسٹیپ ڈیلیوری کے فارم میں آخر کے قریب، تفصیل، تاریخ، وقت اور پتے کے بعد آتا ہے۔ سیلف سروس میں یہ خانہ نہیں ہوتا۔ واپس جا کر ڈور اسٹیپ ڈیلیوری چنیں اور پتے سے نیچے تک اسکرول کریں۔"),
        ("کیا دستک سروس بک کرنے کے لیے فیسیلیٹیٹر کوڈ لکھنا لازمی ہے؟",
         "نہیں۔ ایپ میں اس خانے پر اختیاری لکھا ہوتا ہے۔ جب آپ چاہیں کہ ڈور اسٹیپ ڈیلیوری کی درخواست آپ کے بھروسے والے فیسیلیٹیٹر کو ملے تو اس کا کوڈ لکھیں۔ سیلف سروس میں کوڈ استعمال نہیں ہوتا۔"),
        ("دستاویزات دینے سے پہلے فیسیلیٹیٹر کوڈ کی تصدیق کیسے کریں؟",
         "مریم کی دستک کی سرکاری ہیلپ لائن 1202 پر کال کر کے فیسیلیٹیٹر کا نام اور کوڈ تصدیق کروائیں۔ دیکھیں کہ نام اسی شخص کا ہو جس سے آپ بات کر رہے ہیں، درخواست سرکاری ایپ میں رکھیں، اور سرکاری فیس صرف سسٹم کے PSID سے ادا کریں۔"),
        ("فیسیلیٹیٹر کوڈ 90807 سے پنجاب کی کون سی سروسز بک ہوتی ہیں؟",
         "فیسیلیٹیٹر کوڈ 90807 سے پورے پنجاب میں آن لائن ڈرائیونگ لائسنس تجدید، ڈپلیکیٹ لائسنس، لرنر پرمٹ، انٹرنیشنل ڈرائیونگ پرمٹ کی تجدید، پولیس کیریکٹر سرٹیفکیٹ، گاڑی کی منتقلی، ٹوکن ٹیکس اور دیگر سروسز بک ہوتی ہیں۔ ڈومیسائل اور سول سرٹیفکیٹس گوجرخان اور راولپنڈی میں ہوتے ہیں۔"),
        ("دستک سیلف سروس اور ڈور اسٹیپ ڈیلیوری میں کیا فرق ہے؟",
         "سیلف سروس میں درخواست اور ہر مرحلہ آپ خود کرتے ہیں اور کوڈ نہیں لگتا۔ ڈور اسٹیپ ڈیلیوری میں رجسٹرڈ فیسیلیٹیٹر دستاویزات لے کر پورا کام خود کرتا ہے اور محکمے کے فیصلے تک رہنمائی کرتا ہے۔ وقت ہمیشہ محکمہ طے کرتا ہے۔"),
        ("میں خود دستک فیسیلیٹیٹر کیسے بن سکتا ہوں؟",
         "فیسیلیٹیٹر رجسٹریشن حکومتِ پنجاب PITB کے ذریعے کرتی ہے۔ امیدوار سرکاری دستک فیسیلیٹیٹرز ایپ یا dastak.punjab.gov.pk سے اپلائی کرتے ہیں، اور ہیلپ لائن 1202 بتا سکتی ہے کہ آپ کے علاقے میں رجسٹریشن کھلی ہے یا نہیں۔ ہم فیسیلیٹیٹر بھرتی نہیں کرتے اور نہ رجسٹریشن کی کوئی فیس لیتے ہیں۔"),
        ("فیسیلیٹیٹر کوڈ 90807 کس کا ہے؟",
         "فیسیلیٹیٹر کوڈ 90807 محمد عثمان کا ہے، جو حکومتِ پنجاب کے مریم کی دستک پروگرام کے رجسٹرڈ سٹیزن فیسیلیٹیٹر ہیں اور گوجرخان، راولپنڈی میں رہتے ہیں۔ دستاویزات دینے سے پہلے سرکاری دستک ہیلپ لائن 1202 سے نام اور کوڈ کی تصدیق کر لیں۔"),
    ]))

_LL = "/ur/guides/learner-license-punjab-online/"
_LL_IMG = "/assets/learner-license-punjab-online-dastak-90807-v2"
_LL_HERO_ALT = "لرنر لائسنس پنجاب آن لائن کا بینر، گاڑی میں L لرنر نشان کے ساتھ نوجوان ڈرائیور، دستک آن لائن ڈاکومنٹ فیسیلیٹیشن (رجسٹرڈ فیسیلیٹیٹر کوڈ 90807)، پنجاب، پاکستان"
_LL_X = 'target="_blank" rel="noopener noreferrer"'
_LL_CALC = "/ur/calculators/tools/punjab-driving-license-fee-calculator"
_LL_WA = "https://wa.me/923455583530?text=Assalam%20o%20Alaikum.%20Mujhe%20Punjab%20learner%20license%20banwana%20hai."
_LL_CTA_TOP = (f'<div class="card quick guide-cta"><b>لائسنسنگ سینٹر جائے بغیر لرنر پرمٹ چاہیے؟</b><p>رجسٹرڈ فیسیلیٹیٹر کوڈ {CODE} سے واٹس ایپ پر دستاویزات کی مفت جانچ کروائیں، یا پہلے سرکاری فیس کا اندازہ لگائیں۔</p>'
               f'<div class="row"><a class="btn g" data-ga-event="guide_whatsapp_click" href="{_LL_WA}">واٹس ایپ {PHONE}</a><a class="btn o" data-ga-event="guide_calculator_click" href="{_LL_CALC}">فیس کیلکولیٹر</a></div></div>')
_LL_CTA_MID = (f'<div class="card quick guide-cta"><b>نہ قطار، نہ تصویر مسترد، نہ پریشانی</b><p>مریم کی دستک کے رجسٹرڈ فیسیلیٹیٹر <b>محمد عثمان (کوڈ {CODE})</b> آپ کا شناختی کارڈ اور تصویر چیک کریں گے، درست کیٹیگری منتخب کریں گے اور لرنر پرمٹ کی درخواست جمع کروائیں گے، تاکہ فائل مسترد نہ ہو اور لائسنسنگ سینٹر کا چکر بچ جائے۔</p>'
               f'<div class="row"><a class="btn g" data-ga-event="guide_whatsapp_click" href="{_LL_WA}">واٹس ایپ پر پوچھیں</a><a class="btn o" data-ga-event="guide_calculator_click" href="{_LL_CALC}">فیس کا اندازہ لگائیں</a></div></div>')

def _ll_top(b):
    k = '</div>\n<nav class="guide-contents'
    assert b.count(k) == 1
    return b.replace(k, '</div>' + _LL_CTA_TOP + '\n<nav class="guide-contents', 1).replace("<!--IMG_STEPS_UR-->", _LL_IMG_STEPS).replace("<!--IMG_TIPS_UR-->", _LL_IMG_TIPS)

_LL_IMG_STEPS = '<figure class="guide-figure"><img src="/assets/learner-license-punjab-steps-dastak-90807.webp" width="1200" height="668" loading="lazy" decoding="async" alt="پنجاب میں لرنر پرمٹ سے ڈرائیونگ لائسنس تک 5 مراحل کا انفوگرافک: لرنر پرمٹ کی درخواست، 42 دن پریکٹس، سائن ٹیسٹ، روڈ ٹیسٹ، ڈرائیونگ لائسنس، دستک 90807"></figure>'
_LL_IMG_TIPS = '<figure class="guide-figure"><img src="/assets/learner-license-punjab-driving-test-tips-dastak-90807.webp" width="1186" height="661" loading="lazy" decoding="async" alt="ہیلمٹ پہنے نوجوان موٹر سائیکل سوار ڈرائیونگ ٹیسٹ کی پریکٹس کر رہا ہے، پنجاب ڈرائیونگ ٹیسٹ پاس کرنے کی 3 تجاویز: ٹریفک نشانات سیکھیں، 42 دن پریکٹس کریں، ہیلمٹ پہنیں، دستک 90807"></figure>'

PAGES.append(dict(
    path="/guides/learner-license-punjab-online/", kind="guide", main_class="service-detail page-shell", en_title="Learner License Punjab Online",
    faq_h2="لرنر لائسنس پنجاب: اکثر پوچھے جانے والے سوالات", date="2026-12-15", published="2026-11-29", css=["/assets/guide-extras.css?v=4"], meta="شائع: 29 نومبر 2026 · تحریر: محمد عثمان، رجسٹرڈ فیسیلیٹیٹر",
    title="لرنر لائسنس پنجاب آن لائن: طریقہ، ٹیسٹ اور مدت",
    desc="پنجاب میں لرنر لائسنس آن لائن کیسے بنوائیں: دستاویزات، عمر، 180 دن کی مدت، 42 دن کا اصول اور ڈرائیونگ ٹیسٹ کی تیاری۔ مفت اردو گائیڈ 2027۔",
    h1="لرنر لائسنس پنجاب: آن لائن اپلائی کا طریقہ، ٹیسٹ اور مدت", eyebrow='<p class="eyebrow">ڈرائیونگ لائسنس گائیڈ</p>',
    og=_LL_IMG + "-og.jpg", og_alt=_LL_HERO_ALT,
    crumbs=[("گائیڈز", "/ur/guides/"), ("لرنر لائسنس پنجاب", _LL)],
    body=_ll_top(guide_body(
        "پنجاب میں ہر نئے ڈرائیور کو سب سے پہلے لرنر لائسنس چاہیے۔ سرکاری دستک ایپ یا لائسنسنگ سینٹر سے شناختی کارڈ، سفید پس منظر والی تصویر اور 50 سال یا اس سے زیادہ عمر یا کمرشل لائسنس پر میڈیکل سرٹیفکیٹ کے ساتھ اپلائی کریں۔ یہ 180 دن کارآمد رہتا ہے؛ ٹیسٹ سے پہلے اسے کم از کم 42 دن رکھنا ضروری ہے۔",
        [
            ("لرنر ڈرائیونگ لائسنس پنجاب: کون اپلائی کر سکتا ہے اور کون سی دستاویزات چاہئیں؟",
             "<p class=\"answer-block\"><b>پنجاب میں لرنر ڈرائیونگ لائسنس</b> ہر اس شخص کے لیے ہے جس کی عمر 18 سال یا زیادہ ہو اور جو موٹر سائیکل یا گاڑی چلانا سیکھنا چاہتا ہو۔ کمرشل کیٹیگری کے لیے عمر 21 سال سے زیادہ ہونی چاہیے۔ درست شناختی کارڈ، سفید پس منظر والی تازہ تصویر، اور 50 سال یا اس سے زیادہ عمر یا کمرشل لائسنس پر میڈیکل سرٹیفکیٹ درکار ہے۔</p>"
             "<p>ریگولر ڈرائیونگ لائسنس سے پہلے لرنر پرمٹ لازمی ہے، اس لیے <b>لرنر لائسنس پنجاب</b> مستقل لائسنس کی طرف پہلا قدم ہے۔</p>"
             "<h3>دستاویزات کی فہرست</h3><ul class=\"checklist\"><li><b>درخواست گزار کا اصل شناختی کارڈ:</b> درست اور آپ کی تفصیل کے عین مطابق ہو۔</li><li><b>سفید پس منظر والی تازہ تصویر:</b> کندھوں تک، ابھی کی کھینچی ہوئی، پرانی اسکین شدہ نہیں۔</li><li><b>میڈیکل سرٹیفکیٹ:</b> 50 سال یا اس سے زیادہ عمر یا کمرشل لائسنس کی صورت میں۔</li></ul>"
             "<p>گوجرخان اور راولپنڈی میں سینکڑوں شہریوں کی مدد کے تجربے میں، لرنر درخواست مسترد ہونے کی سب سے عام وجہ خراب تصویر ہوتی ہے: رنگین پس منظر، ٹوپی یا کالا چشمہ، یا دھندلی موبائل تصویر۔ دن کی روشنی میں سادہ سفید دیوار کے سامنے تصویر لیں۔</p>"),
            ("پنجاب میں لرنر لائسنس آن لائن کیسے اپلائی کریں؟ (قدم بہ قدم)",
             "<p class=\"answer-block\">پنجاب میں <b>لرنر لائسنس آن لائن اپلائی</b> کرنے کے لیے سرکاری دستک ایپ یا لائسنسنگ سینٹر استعمال کریں۔ ایپ میں لرنر ڈرائیونگ لائسنس سروس چنیں، ڈور اسٹیپ ڈیلیوری منتخب کریں، رجسٹرڈ فیسیلیٹیٹر کوڈ لکھیں، شناختی کارڈ اور تصویر لگائیں، پھر سرکاری سسٹم سے بننے والی PSID فیس ادا کریں۔</p>"
             "<h3>طریقہ 1: دستک ایپ سے گھر بیٹھے</h3><ol><li>گوگل پلے یا ایپ اسٹور سے <b>سرکاری دستک ایپ</b> انسٹال کریں اور موبائل نمبر سے سائن اپ کریں۔</li><li>ڈرائیونگ لائسنس سروسز میں <b>لرنر ڈرائیونگ لائسنس</b> منتخب کریں۔</li><li><b>ڈور اسٹیپ ڈیلیوری</b> چنیں، پھر خود یا کسی کی طرف سے۔ فیسیلیٹیٹر کوڈ کا خانہ صرف ڈور اسٹیپ ڈیلیوری میں آتا ہے، سیلف سروس میں نہیں۔</li><li>فیسیلیٹیٹر کوڈ لکھیں تاکہ رجسٹرڈ فیسیلیٹیٹر آپ کی دستاویزات چیک کر کے درخواست تیار کرے۔</li><li>شناختی کارڈ اور سفید پس منظر والی تصویر لگائیں، اور 50 سال یا اس سے زیادہ عمر یا کمرشل لائسنس پر میڈیکل سرٹیفکیٹ۔</li><li>ہر منتخب کیٹیگری کی فیس سرکاری سسٹم PSID کی صورت میں بناتا ہے؛ کسی بھی بینکنگ ایپ، جاز کیش یا ایزی پیسہ سے ادا کریں۔</li><li>منظوری کے بعد لرنر پرمٹ پی ڈی ایف دستاویز کی صورت میں جاری ہوتا ہے جسے محفوظ اور پرنٹ کیا جا سکتا ہے۔</li></ol>"
             "<h3>طریقہ 2: لائسنسنگ سینٹر سے</h3><p>آپ اصل شناختی کارڈ کے ساتھ اپنے شہر کے ڈرائیونگ لائسنسنگ سینٹر یا خدمت مرکز بھی جا سکتے ہیں۔ لاہور ہو یا راولپنڈی، پورے پنجاب میں ایک ہی نظام ہے، اس لیے آن لائن طریقہ ہر ضلع میں کام کرتا ہے۔</p>"
             f"<p>پہلے سرکاری فیس جاننا چاہتے ہیں؟ ہمارے <a href=\"{_LL_CALC}\">پنجاب ڈرائیونگ لائسنس فیس کیلکولیٹر</a> میں کیٹیگری چن کر اندازہ لگائیں؛ حتمی فیس وہی ہے جو PSID پر آئے۔</p>" + _LL_CTA_MID),
            ("موٹر سائیکل اور گاڑی کا لرنر لائسنس: کیا فرق ہے؟",
             "<p class=\"answer-block\">پنجاب میں <b>موٹر سائیکل لرنر لائسنس</b> اور گاڑی کے لرنر لائسنس کا طریقہ، دستاویزات اور 180 دن کی مدت ایک جیسی ہے۔ فرق صرف گاڑی کی کیٹیگری کا ہے۔ ایک ہی درخواست میں ایک سے زیادہ کیٹیگریز چنی جا سکتی ہیں، اور ہر کیٹیگری کی فیس الگ لگتی ہے۔</p>"
             "<div class=\"table-wrap\"><table><caption>موٹر سائیکل اور گاڑی کے لرنر پرمٹ کا موازنہ</caption><thead><tr><th scope=\"col\">نکتہ</th><th scope=\"col\">موٹر سائیکل</th><th scope=\"col\">گاڑی</th></tr></thead><tbody>"
             "<tr><td>کم از کم عمر</td><td>18 سال</td><td>18 سال</td></tr><tr><td>دستاویزات</td><td>شناختی کارڈ، تصویر، 50 سال یا اس سے زیادہ یا کمرشل پر میڈیکل</td><td>شناختی کارڈ، تصویر، 50 سال یا اس سے زیادہ یا کمرشل پر میڈیکل</td></tr><tr><td>مدت</td><td>180 دن</td><td>180 دن</td></tr><tr><td>ریگولر ٹیسٹ سے پہلے</td><td>کم از کم 42 دن</td><td>کم از کم 42 دن</td></tr><tr><td>پریکٹس کا مشورہ</td><td>ہمیشہ ہیلمٹ پہنیں، پہلے کھلے میدان میں پریکٹس کریں</td><td>تجربہ کار لائسنس یافتہ ڈرائیور کو ساتھ بٹھائیں</td></tr></tbody></table></div>"
             "<p>لرنر بائیک لائسنس سیکھنے کی اجازت ہے، مکمل لائسنس نہیں۔ اگر موٹر سائیکل اور گاڑی دونوں چلانی ہیں تو ایک ہی درخواست میں دونوں کیٹیگریز چننے سے وقت بچتا ہے۔</p>"),
            ("لرنر لائسنس کی مدت، ختم ہونا اور تجدید",
             "<p class=\"answer-block\"><b>پنجاب لرنر لائسنس</b> جاری ہونے کی تاریخ سے 180 دن، یعنی تقریباً چھ ماہ، کارآمد ہوتا ہے۔ اگر اس دوران ریگولر لائسنس کا ٹیسٹ پاس نہ ہو سکے تو انہی دستاویزات کے ساتھ لرنر لائسنس کی تجدید کروائیں: شناختی کارڈ، تازہ تصویر، اور 50 سال یا اس سے زیادہ عمر یا کمرشل لائسنس پر میڈیکل سرٹیفکیٹ۔</p>"
             "<ul><li><b>ابھی کارآمد ہے:</b> پریکٹس جاری رکھیں اور 42 دن بعد ٹیسٹ کی تیاری کریں۔</li><li><b>مدت ختم ہونے کے قریب:</b> وقت پر تجدید کروائیں تاکہ ٹیسٹ سے پہلے وقفہ نہ آئے۔</li><li><b>مدت ختم ہو چکی:</b> <a href=\"/ur/services/renewal-of-learners-driving-license/\">لرنر لائسنس کی تجدید</a> کروائیں، یا ریکارڈ چیک کرنے کے لیے ہمیں پیغام بھیجیں۔</li></ul>"
             f"<aside class=\"card guide-track-box\" aria-labelledby=\"track-box-title\"><h3 id=\"track-box-title\">اسٹیٹس ٹریک کریں + ای لائسنس (DLIMS)</h3><ul><li><b>درخواست کا اسٹیٹس:</b> <a href=\"https://dlims.punjab.gov.pk/track\" {_LL_X}>DLIMS ٹریکنگ صفحہ</a>۔</li><li><b>لائسنس کی تصدیق:</b> <a href=\"https://dlims.punjab.gov.pk/verify\" {_LL_X}>DLIMS ویریفائی</a>۔</li><li><b>ای لائسنس:</b> ریگولر لائسنس منظور ہونے کے بعد ہماری <a href=\"/ur/guides/punjab-e-license-download/\">پنجاب ای لائسنس ڈاؤن لوڈ گائیڈ</a> دیکھیں۔</li></ul></aside>"),
            ("لرنر پرمٹ کے بعد: 42 دن کا اصول اور ڈرائیونگ ٹیسٹ",
             "<p class=\"answer-block\">پنجاب میں <b>لرنر پرمٹ</b> ملنے کے بعد ریگولر ڈرائیونگ لائسنس کے ٹیسٹ کے لیے اسے کم از کم 42 دن رکھنا ضروری ہے، اور اس وقت پرمٹ کارآمد ہونا چاہیے۔ ریگولر لائسنس کے ٹیسٹ کے دو حصے ہیں: ٹریفک نشانات اور قوانین کا سائن ٹیسٹ، اور عملی روڈ ٹیسٹ۔</p>"
             "<ol><li><b>کم از کم 42 دن پریکٹس:</b> محفوظ جگہ پر تجربہ کار لائسنس یافتہ ڈرائیور کے ساتھ باقاعدہ پریکٹس کریں۔</li><li><b>ٹریفک نشانات یاد کریں:</b> ٹریفک قوانین کی سرکاری ہائی وے کوڈ کتاب سائن ٹیسٹ کی بہترین تیاری ہے۔</li><li><b>لائسنسنگ سینٹر جائیں:</b> اصل شناختی کارڈ اور کارآمد لرنر پرمٹ ساتھ لے جائیں۔</li><li><b>سائن ٹیسٹ اور روڈ ٹیسٹ پاس کریں:</b> دونوں پاس کرنے پر ریگولر لائسنس منظور ہو کر پرنٹ ہوتا ہے۔</li><li><b>ٹریک اور ڈاؤن لوڈ کریں:</b> <a href=\"/ur/guides/how-to-track-driving-license-in-punjab/\">لائسنس ٹریکنگ گائیڈ</a> سے پرنٹنگ اور ڈیلیوری دیکھیں۔</li></ol>"
             "<!--IMG_STEPS_UR--><p class=\"ur-note\">ٹیسٹ کا طریقہ اور انتظار کی مدت پنجاب ٹریفک پولیس طے کرتی ہے اور بدل سکتی ہے۔ ٹیسٹ سے پہلے اپنے لائسنسنگ سینٹر سے موجودہ قواعد کی تصدیق کر لیں۔</p>"),
            ("پنجاب ڈرائیونگ لائسنس ٹیسٹ: سائن ٹیسٹ اور روڈ ٹیسٹ کی تیاری",
             "<p class=\"answer-block\"><b>پنجاب ڈرائیونگ لائسنس ٹیسٹ</b> دو چیزیں جانچتا ہے۔ سائن ٹیسٹ میں ٹریفک نشانات، سگنلز اور قوانین کے سوال ہوتے ہیں، اور روڈ ٹیسٹ میں مقررہ راستے پر گاڑی پر قابو دیکھا جاتا ہے۔ زیادہ تر لوگ مشکل سوالوں سے نہیں بلکہ جلد بازی، انڈیکیٹر نہ دینے یا عام نشانات نہ جاننے سے فیل ہوتے ہیں۔</p>"
             "<h3>سائن ٹیسٹ کی تیاری</h3><ul><li>پہلے نشانات کی شکلیں اور رنگ سیکھیں: انتباہی، لازمی اور معلوماتی نشانات کا واضح انداز ہوتا ہے۔</li><li>ہائی وے کوڈ کتاب اور سرکاری مواد سے <b>ڈرائیونگ لائسنس ٹیسٹ کے سوال و جواب</b> کی تیاری کریں۔</li><li>ہر سوال پورا پڑھ کر جواب دیں؛ جلدی پڑھنے سے غلطیاں ہوتی ہیں۔</li></ul>"
             "<h3>روڈ ٹیسٹ کی تیاری</h3><ul><li>ہر موڑ اور لین بدلتے وقت انڈیکیٹر دیں۔</li><li>دونوں ہاتھ اسٹیئرنگ یا ہینڈل پر رکھیں اور رفتار آہستہ اور یکساں رکھیں۔</li><li>موٹر سائیکل سوار ہیلمٹ پہنیں اور موڑ پر پرسکون رہیں۔</li><li>گاڑی والے چلنے سے پہلے شیشے دیکھیں اور ریورس اور پارکنگ کی پریکٹس کریں۔</li></ul>"
             "<!--IMG_TIPS_UR--><p>کسی حصے میں فیل ہونے پر لائسنسنگ سینٹر کی مقرر کردہ مدت کے بعد دوبارہ ٹیسٹ دیا جا سکتا ہے۔ اسی دن دوبارہ ٹیسٹ کی تاریخ پوچھ لیں تاکہ درمیان میں مزید پریکٹس کر سکیں۔</p>"),
            ("لرنر لائسنس کیسے پرنٹ اور تصدیق کریں؟",
             "<p class=\"answer-block\"><b>پنجاب لرنر لائسنس</b> پی ڈی ایف دستاویز کی صورت میں جاری ہوتا ہے، اس لیے اسے موبائل میں محفوظ کریں اور کسی بھی دکان سے پرنٹ کروا لیں۔ لائسنس کا ریکارڈ چیک کرنے کے لیے سرکاری DLIMS ویب سائٹ استعمال کریں۔ پرنٹ یا تصدیق کے لیے کبھی کسی غیر سرکاری ویب سائٹ کو پیسے نہ دیں۔</p>"
             f"<ul><li><b>پی ڈی ایف دو جگہ محفوظ کریں:</b> ایک موبائل میں اور ایک اپنی ای میل یا واٹس ایپ پر۔</li><li><b>صاف پرنٹ نکالیں:</b> واضح A4 پرنٹ چیکنگ کے وقت آسانی سے پڑھا جاتا ہے۔</li><li><b>آن لائن چیک:</b> سرکاری <a href=\"https://dlims.punjab.gov.pk/\" {_LL_X}>DLIMS ویب سائٹ</a> اور جہاں دستیاب ہو اس کا ویریفائی آپشن استعمال کریں۔</li><li><b>پی ڈی ایف گم ہو گئی؟</b> شناختی کارڈ کی تفصیل کے ساتھ ہمیں پیغام بھیجیں، ہم درست سرکاری طریقہ بتائیں گے۔</li></ul>"),
        ],
        hero=(_LL_IMG + ".webp", _LL_HERO_ALT),
        related=(R["learner"], ("/ur/services/renewal-of-learners-driving-license/", "لرنر لائسنس کی تجدید", "مدت ختم ہونے پر لرنر پرمٹ دوبارہ کارآمد کروائیں"), R["renew_guide"], R["track"], R["juvenile_guide"], R["calc"]),
        sources=(("https://dlims.punjab.gov.pk/", "DLIMS پنجاب (سرکاری)"), ("https://dlims.punjab.gov.pk/track", "DLIMS درخواست ٹریکنگ (سرکاری)"), ("https://punjabpolice.gov.pk/", "پنجاب پولیس (سرکاری)"), ("https://dastak.punjab.gov.pk/", "سرکاری دستک پورٹل")))),
    faqs=[
        ("پنجاب میں لرنر لائسنس آن لائن کیسے بنوائیں؟ (Learner license kaise banaye)",
         "سرکاری دستک ایپ میں لرنر ڈرائیونگ لائسنس سروس چنیں، ڈور اسٹیپ ڈیلیوری منتخب کر کے رجسٹرڈ فیسیلیٹیٹر کوڈ لکھیں، پھر شناختی کارڈ اور سفید پس منظر والی تصویر لگائیں۔ فیس سرکاری سسٹم کی PSID سے ادا کریں۔ آپ لائسنسنگ سینٹر سے بھی درخواست دے سکتے ہیں۔"),
        ("لرنر لائسنس کے لیے کم از کم عمر کتنی ہے؟",
         "پنجاب میں موٹر سائیکل یا گاڑی کے لرنر پرمٹ کے لیے کم از کم عمر 18 سال ہے، جبکہ کمرشل کیٹیگری کے لیے 21 سال سے زیادہ۔ 16 سے 18 سال کے نوجوان 125cc تک دو پہیوں والی سواری کے لیے الگ جووینائل ڈرائیونگ پرمٹ کے لیے اپلائی کر سکتے ہیں۔ عمر شناختی کارڈ کے ریکارڈ سے چیک ہوتی ہے، اس لیے شناختی کارڈ درست ہونا ضروری ہے۔"),
        ("کیا لرنر پرمٹ کے لیے ٹیسٹ ہوتا ہے؟ (Learner license test hota hai?)",
         "لرنر پرمٹ کے لیے ڈرائیونگ ٹیسٹ نہیں ہوتا؛ یہ سیکھنے اور پریکٹس کی اجازت ہے۔ سائن ٹیسٹ اور روڈ ٹیسٹ بعد میں ریگولر لائسنس کے لیے ہوتے ہیں، جب لرنر پرمٹ کو کم از کم 42 دن ہو چکے ہوں اور وہ کارآمد ہو۔"),
        ("لرنر لائسنس کتنے دن کے لیے کارآمد ہوتا ہے؟",
         "پنجاب کا لرنر پرمٹ جاری ہونے کی تاریخ سے 180 دن، یعنی تقریباً چھ ماہ، کارآمد ہوتا ہے۔ اسی مدت میں پریکٹس اور ریگولر لائسنس کا ٹیسٹ مکمل کرنے کی کوشش کریں، ورنہ لرنر پرمٹ کی تجدید کروانی ہوگی۔"),
        ("لرنر کے کتنے دن بعد ڈرائیونگ ٹیسٹ دے سکتے ہیں؟ (Learner ke baad test kab)",
         "ریگولر ڈرائیونگ لائسنس کے ٹیسٹ کے لیے لرنر پرمٹ کم از کم 42 دن پرانا اور اس دن کارآمد ہونا چاہیے۔ ان 42 دنوں میں ڈرائیونگ کی پریکٹس کریں اور سائن ٹیسٹ کے لیے ٹریفک نشانات یاد کریں۔"),
        ("لرنر لائسنس کی مدت ختم ہو جائے تو کیا کریں؟",
         "ختم شدہ لرنر پرمٹ پر پریکٹس یا ریگولر ٹیسٹ نہیں ہو سکتا۔ لرنر لائسنس کی تجدید کروائیں، جس میں وہی دستاویزات لگتی ہیں: شناختی کارڈ، تازہ تصویر اور 50 سال یا اس سے زیادہ عمر یا کمرشل لائسنس پر میڈیکل سرٹیفکیٹ۔ شک ہو تو واٹس ایپ پر تفصیل بھیجیں۔"),
        ("کیا لرنر لائسنس کے لیے میڈیکل سرٹیفکیٹ ضروری ہے؟",
         "50 سال یا اس سے زیادہ عمر کے درخواست گزار اور کمرشل لائسنس کے لیے میڈیکل سرٹیفکیٹ لازمی ہے۔ کم عمر افراد کو صرف درست شناختی کارڈ اور سفید پس منظر والی تازہ تصویر چاہیے۔"),
        ("لرنر لائسنس پرنٹ یا ویریفائی کیسے کریں؟ (Learner license print kaise karein)",
         "لرنر پرمٹ پی ڈی ایف میں جاری ہوتا ہے، اسے موبائل میں محفوظ کر کے کسی بھی دکان سے پرنٹ کروا لیں۔ ریکارڈ چیک کرنے کے لیے سرکاری DLIMS ویب سائٹ کا ویریفائی آپشن استعمال کریں، اور کسی غیر سرکاری ویب سائٹ کو پیسے نہ دیں۔"),
    ]))

_JV = "/ur/guides/juvenile-driving-permit-punjab/"
_JV_IMG = "/assets/juvenile-driving-permit-punjab-dastak-90807"
_JV_STEPS = "/assets/juvenile-permit-5-steps-punjab-dastak-90807"
_JV_HERO_ALT = "ہیلمٹ پہنے نوجوان موٹر سائیکل کے ساتھ اور والدین: پنجاب میں 16 سے 18 سال کے لیے جووینائل ڈرائیونگ پرمٹ، دستک آن لائن ڈاکومنٹ فیسیلیٹیشن (رجسٹرڈ فیسیلیٹیٹر کوڈ 90807)، پنجاب، پاکستان"
_JV_STEPS_ALT = "پنجاب میں جووینائل ڈرائیونگ پرمٹ کے 5 مراحل: عمر کی جانچ، والدین کی رضامندی، لائسنسنگ سینٹر یا ای خدمت مرکز، سائن ٹیسٹ اور عملی ٹیسٹ، PSID فیس"
_JV_HAS_HERO = os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "juvenile-driving-permit-punjab-dastak-90807.webp"))
_JV_HAS_STEPS = os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "juvenile-permit-5-steps-punjab-dastak-90807.webp"))
_JV_X = 'target="_blank" rel="noopener noreferrer"'
_JV_CALC = "/ur/calculators/tools/punjab-driving-license-fee-calculator"
_JV_BIKE_CALC = "/ur/calculators/tools/punjab-bike-registration-transfer-fee-calculator"
_JV_LEARNER = "/ur/guides/learner-license-punjab-online/"
_JV_WA = "https://wa.me/923455583530?text=Assalam%20o%20Alaikum.%20Mujhe%20Punjab%20driving%20license%20service%20mein%20madad%20chahiye."
_JV_STEPS_FIG = (f'<figure class="guide-figure"><img src="{_JV_STEPS}.webp?v=1" width="1080" height="1080" loading="lazy" decoding="async" alt="{_JV_STEPS_ALT}"></figure>' if _JV_HAS_STEPS else "")
_JV_CTA = (f'<div class="card quick guide-cta"><b>ڈرائیونگ لائسنس سروسز میں مدد چاہیے؟</b><p>جووینائل پرمٹ لائسنسنگ سینٹر پر بنتا ہے، لیکن لرنر پرمٹ، لائسنس کی تجدید اور گاڑی کی منتقلی میں ہم پورے پنجاب میں آن لائن مدد کرتے ہیں۔ مریم کی دستک کے رجسٹرڈ فیسیلیٹیٹر <b>محمد عثمان</b> نے <b>800+ درخواستیں</b> مکمل کی ہیں اور گوگل پر <b>بہترین ریٹنگ</b> حاصل ہے۔</p>'
           f'<p>رجسٹرڈ فیسیلیٹیٹر کوڈ: {CODE} | واٹس ایپ: {PHONE}</p>'
           f'<div class="row"><a class="btn g" data-ga-event="guide_whatsapp_click" href="{_JV_WA}">واٹس ایپ پر رابطہ کریں</a><a class="btn o" data-ga-event="guide_calculator_click" href="{_JV_CALC}">فیس کا اندازہ لگائیں</a></div></div>')

PAGES.append(dict(
    path="/guides/juvenile-driving-permit-punjab/", kind="guide", main_class="service-detail page-shell", en_title="Juvenile Driving Permit Punjab",
    faq_h2="جووینائل ڈرائیونگ پرمٹ پنجاب: اکثر پوچھے جانے والے سوالات", date="2026-12-10", css=["/assets/guide-extras.css?v=4"], meta="شائع: 10 دسمبر 2026 · آخری جانچ: 10 دسمبر 2026 · تحریر: محمد عثمان، رجسٹرڈ فیسیلیٹیٹر",
    title="جووینائل ڈرائیونگ پرمٹ پنجاب: 16 سے 18 سال کے لیے طریقہ",
    desc="پنجاب میں 16 سے 18 سال کے لیے جووینائل ڈرائیونگ پرمٹ: دستاویزات، سائن اور روڈ ٹیسٹ، کہاں اپلائی کریں، ہیلمٹ اور 125cc کی حد، اور 18 سال کے بعد۔",
    h1="جووینائل ڈرائیونگ پرمٹ پنجاب: 16 سے 18 سال کی عمر کا طریقہ", eyebrow='<p class="eyebrow">ڈرائیونگ لائسنس گائیڈ</p>',
    **({"og": _JV_IMG + "-og.jpg?v=1", "og_alt": _JV_HERO_ALT} if _JV_HAS_HERO else {}),
    crumbs=[("گائیڈز", "/ur/guides/"), ("جووینائل ڈرائیونگ پرمٹ پنجاب", _JV)],
    body=guide_body(
        "جووینائل ڈرائیونگ پرمٹ پنجاب کا وہ محدود پرمٹ ہے جو 16 سے 18 سال کے نوجوانوں کو 125cc تک موٹر سائیکل، اسکوٹر یا ای بائیک چلانے کی اجازت دیتا ہے۔ اس کے لیے والدین یا سرپرست کے ساتھ لائسنسنگ سینٹر یا ای خدمت مرکز جانا پڑتا ہے۔ بی فارم یا جووینائل اسمارٹ کارڈ، تحریری رضامندی، سائن ٹیسٹ اور عملی ٹیسٹ پاس کرنا ضروری ہے۔ پرمٹ 18 سال پر خود ختم ہو جاتا ہے۔",
        [
            ("پنجاب میں جووینائل ڈرائیونگ پرمٹ کیا ہے؟ عمر اور شرائط",
             "<p class=\"answer-block\"><b>پنجاب میں جووینائل ڈرائیونگ پرمٹ</b> 16 سے 18 سال کے نوجوانوں کے لیے ایک محدود پرمٹ ہے۔ اس سے 125cc تک موٹر سائیکل، اسکوٹر یا ای بائیک چلائی جا سکتی ہے۔ والدین یا سرپرست کی تحریری رضامندی ضروری ہے اور پرمٹ 18 سال پورے ہونے پر خود بخود ختم ہو جاتا ہے۔</p>"
             "<p>پنجاب ٹریفک پولیس نے فروری 2026 میں یہ سہولت شروع کرنے کا اعلان کیا، اور پنجاب انفارمیشن ٹیکنالوجی بورڈ (PITB) نے بعد میں بتایا کہ یہ سروس ای خدمت مراکز پر بھی دستیاب ہے۔ یہ پرمٹ <b>ڈرائیونگ لائسنس نہیں</b> ہے؛ یہ ایک چھوٹی اور محدود اجازت ہے جس کے اپنے اصول ہیں۔</p>"
             "<p>سادہ الفاظ میں، 16 سے 18 سال کا نوجوان اس پرمٹ پر دو پہیوں والی سواری 125cc تک چلا سکتا ہے۔ کار، رکشہ یا بڑی موٹر سائیکل اس میں شامل نہیں۔ مقصد یہ ہے کہ نوجوان رائیڈرز نظام میں پہلے سے شامل ہوں اور والدین یا سرپرست فیصلے کا حصہ بنیں۔</p>"
             "<div class=\"table-wrap\"><table><caption>پنجاب میں جووینائل ڈرائیونگ پرمٹ ایک نظر میں</caption><thead><tr><th scope=\"col\">نکتہ</th><th scope=\"col\">سرکاری اعلانات کے مطابق</th></tr></thead><tbody>"
             "<tr><td>عمر</td><td>16 سے 18 سال</td></tr><tr><td>سواری</td><td>موٹر سائیکل، اسکوٹر اور ای بائیک، 125cc تک</td></tr><tr><td>عمر کا ثبوت</td><td>نادرا بی فارم یا جووینائل اسمارٹ کارڈ</td></tr><tr><td>رضامندی</td><td>والدین یا قانونی سرپرست کی تحریری رضامندی</td></tr><tr><td>ٹیسٹ</td><td>ٹریفک سائن ٹیسٹ اور عملی ڈرائیونگ ٹیسٹ</td></tr><tr><td>کہاں</td><td>قریبی لائسنسنگ سینٹر یا کوئی بھی ای خدمت مرکز</td></tr><tr><td>حفاظت</td><td>ہیلمٹ لازمی ہے</td></tr><tr><td>اختتام</td><td>18 سال پر خود ختم</td></tr></tbody></table></div>"
             "<div class=\"guide-tip\"><b>اہم نوٹ:</b> جووینائل ڈرائیونگ پرمٹ پنجاب ٹریفک پولیس اور ای خدمت مرکز کے نظام سے جاری ہوتا ہے۔ یہ دستک 90807 کی سروس نہیں ہے اور ہم آپ کی طرف سے اس کی درخواست نہیں دیتے۔ یہ گائیڈ صرف طریقہ سمجھاتی ہے تاکہ آپ کا خاندان تیاری کے ساتھ جائے۔</div>"),
            ("جووینائل پرمٹ کے لیے کون اپلائی کر سکتا ہے اور دستاویزات",
             "<p class=\"answer-block\">پنجاب میں <b>جووینائل ڈرائیونگ پرمٹ</b> کے لیے 16 سے 18 سال کے نوجوان کے پاس نادرا بی فارم یا جووینائل اسمارٹ کارڈ اور والدین یا قانونی سرپرست کی تحریری رضامندی ہونی چاہیے۔ سرپرست کو اس دن درخواست گزار کے ساتھ لائسنسنگ سینٹر یا ای خدمت مرکز آنا چاہیے۔</p>"
             "<p>پنجاب میں رہنے والا ہر نوجوان جس کی عمر 16 سے 18 سال کے درمیان ہو اپلائی کر سکتا ہے۔ عمر بی فارم یا جووینائل اسمارٹ کارڈ سے دیکھی جاتی ہے، اس لیے اس دستاویز پر تاریخِ پیدائش ہی فیصلہ کرتی ہے۔ اگر بچے کی 16ویں سالگرہ اگلے مہینے ہے تو سالگرہ گزرنے کا انتظار کریں۔</p>"
             "<h3>دستاویزات کی فہرست</h3><ul class=\"checklist\"><li><b>نادرا بی فارم یا جووینائل اسمارٹ کارڈ:</b> یہ عمر کا ثبوت ہے۔ اس کے بغیر درخواست نہیں ہو سکتی، اگر نہیں ہے تو پہلے نادرا سے بنوائیں۔</li><li><b>والدین یا قانونی سرپرست کی تحریری رضامندی:</b> سرپرست نوجوان رائیڈر کی ذمہ داری لیتا ہے۔</li><li><b>سرپرست کی موجودگی:</b> سرکاری اعلانات کے مطابق والدین یا سرپرست کو ساتھ آنا ہے۔</li><li><b>سرپرست کے شناختی کارڈ کی کاپی اور ایک پاسپورٹ سائز تصویر:</b> لائسنسنگ سینٹرز اور خبروں میں یہ شرط بتائی گئی ہے۔ سینٹر پر تصدیق کر لیں کیونکہ فہرست بدل سکتی ہے۔</li></ul>"
             "<p>گھر سے نکلنے سے پہلے دیکھ لیں کہ بی فارم پر نام، والد کا نام اور تاریخِ پیدائش وہی ہے جو آپ فارم میں لکھیں گے۔ معمولی فرق بھی درستی کے لیے واپس بھیج سکتا ہے۔</p>"
             "<p>اعلانات میں &ldquo;والدین یا قانونی سرپرست&rdquo; لکھا ہے، اس لیے کوئی بھی والد یا والدہ رضامندی دے سکتے ہیں۔ اگر دونوں دستیاب نہ ہوں تو سفر سے پہلے سینٹر سے پوچھ لیں کہ سرپرستی کا کون سا ثبوت چاہیے۔</p>"),
            ("پنجاب میں جووینائل ڈرائیونگ پرمٹ کے لیے اپلائی کیسے کریں؟",
             "<p class=\"answer-block\"><b>جووینائل ڈرائیونگ پرمٹ پنجاب</b> کے لیے مکمل آن لائن فارم نہیں بلکہ لائسنسنگ سینٹر یا ای خدمت مرکز پر جا کر اپلائی کیا جاتا ہے۔ درخواست گزار دستاویزات اور سرپرست کے ساتھ جاتا ہے، ٹیسٹ پاس کرتا ہے اور فیس DLIMS پنجاب سے بننے والی PSID کے ذریعے ادا کرتا ہے۔</p>"
             "<p>بہت سے لوگ &ldquo;juvenile driving permit online apply&rdquo; تلاش کرتے ہیں۔ ہمیں اس پرمٹ کی کوئی سرکاری آن لائن درخواست نہیں ملی۔ سرکاری اعلانات میں نوجوانوں کو لائسنسنگ سینٹر یا ای خدمت مرکز جانے کا کہا گیا ہے۔ آن لائن آپ صرف تیاری کر سکتے ہیں: ٹریفک نشانات سیکھیں اور وزٹ سے پہلے فہرست پڑھ لیں۔</p>"
             "<h3>مرحلہ وار طریقہ</h3><ol><li><b>اہلیت کی تصدیق:</b> عمر 16 سے 18 سال ہو اور بی فارم یا جووینائل اسمارٹ کارڈ تیار ہو۔</li><li><b>جگہ کا انتخاب:</b> اپنے قریبی ڈرائیونگ لائسنسنگ سینٹر یا کسی بھی ای خدمت مرکز جائیں۔ PITB نے ای خدمت مرکز کا وقت صبح 9:00 سے شام 5:00 بجے تک بتایا ہے۔</li><li><b>والدین یا سرپرست کے ساتھ جائیں:</b> وہ رضامندی پر دستخط کرتے ہیں اور درخواست گزار کے ساتھ رہتے ہیں۔</li><li><b>درخواست اور PSID:</b> فیس DLIMS پنجاب سسٹم سے بننے والی PSID پر ادا ہوتی ہے۔ ادائیگی کی رسید سنبھال کر رکھیں۔</li><li><b>دونوں ٹیسٹ پاس کریں:</b> پہلے ٹریفک سائن ٹیسٹ، پھر عملی ڈرائیونگ ٹیسٹ۔</li><li><b>پرمٹ حاصل کریں:</b> کاؤنٹر سے جانے سے پہلے نام، تاریخِ پیدائش اور سواری کی حد چیک کر لیں۔</li></ol>"
             + _JV_STEPS_FIG +
             "<h3>فیس کیسے لگتی ہے؟</h3><p>فیس پرمٹ کی مدت پر منحصر ہے کیونکہ پرمٹ 18 سال پر ختم ہو جاتا ہے۔ ایک سال یا اس سے کم مدت کا پرمٹ، یعنی 17 سال کے نوجوان کا کیس، <b>500 روپے</b> ہے۔ ایک سال سے زیادہ اور دو سال تک کا پرمٹ، یعنی 16 سال کے نوجوان کا کیس، <b>1,000 روپے</b> ہے۔ یہ رقم 10 دسمبر 2026 کو DLIMS پر چیک کی گئی۔ فیس اور طریقہ بدل سکتا ہے، اس لیے سینٹر پر تصدیق کریں۔ خبروں میں فیس مختلف طرح بیان ہوئی ہے، اور جو رقم PSID پر آئے وہی حتمی ہے۔</p>"
             f"<p>آگے چل کر ریگولر لائسنس بھی بنوانا ہے تو اس کا خرچ پہلے ہمارے <a href=\"{_JV_CALC}\">پنجاب ڈرائیونگ لائسنس فیس کیلکولیٹر</a> سے دیکھ لیں۔</p>"),
            ("جووینائل پرمٹ کا سائن ٹیسٹ اور عملی ڈرائیونگ ٹیسٹ",
             "<p class=\"answer-block\"><b>جووینائل ڈرائیونگ پرمٹ پنجاب</b> کے لیے دو ٹیسٹ ہیں: ٹریفک سائن ٹیسٹ اور عملی ڈرائیونگ ٹیسٹ۔ دونوں پاس کرنے والے کو پرمٹ ملتا ہے، اس لیے وزٹ سے پہلے ٹریفک نشانات سیکھنا اور والدین کی نگرانی میں آہستہ رفتار پر پریکٹس کرنا بہترین تیاری ہے۔</p>"
             "<p>دونوں ٹیسٹ سینٹر پر ہوتے ہیں۔ سائن ٹیسٹ میں دیکھا جاتا ہے کہ آپ عام ٹریفک نشانات پہچانتے ہیں یا نہیں اور ان کا مطلب جانتے ہیں یا نہیں۔ عملی ٹیسٹ میں موٹر سائیکل یا اسکوٹر پر بنیادی کنٹرول دیکھا جاتا ہے۔ دونوں پاس ہونے پر ہی درخواست پرمٹ بنتی ہے۔</p>"
             "<h3>ٹریفک سائن ٹیسٹ کی تیاری</h3><ul><li>پہلے تین اقسام سیکھیں: <b>انتباہی</b> نشانات (عموماً تکون)، <b>لازمی اور ممنوعہ</b> نشانات (عموماً گول)، اور <b>معلوماتی</b> نشانات (عموماً چوکور)۔</li><li>وہ نشانات پڑھیں جو روز راستے میں آتے ہیں: اسٹاپ، راستہ دیں، داخلہ ممنوع، ون وے، اوورٹیک ممنوع، رفتار کی حد اور پیدل گزرگاہ۔</li></ul>"
             "<h3>عملی ٹیسٹ کی تیاری</h3><ul><li>والدین کی نگرانی میں خالی کھلی جگہ پر آہستہ رفتار سے اسٹارٹ، بریک، موڑ اور توازن کی پریکٹس کریں۔</li><li>پریکٹس کے دوران ہیلمٹ پہنیں تاکہ ٹیسٹ والے دن عادت ہو۔</li><li>جانے سے پہلے موٹر سائیکل کے انڈیکیٹر، مرر اور بریک چیک کریں۔</li></ul>"
             f"<p>اگر پاس نہ ہوں تو سینٹر سے دوبارہ ٹیسٹ کا اصول پوچھیں اور انتظار کی مدت اندازے سے نہ مانیں۔ ریگولر لائسنس کے ٹیسٹ کی تفصیل کے لیے ہماری <a href=\"{_JV_LEARNER}\">لرنر لائسنس گائیڈ</a> پڑھیں۔</p>"),
            ("ہیلمٹ، رفتار کی حد اور پرمٹ منسوخی کے اصول",
             "<p class=\"answer-block\">پنجاب میں جووینائل ڈرائیونگ پرمٹ والے نوجوان کو ہیلمٹ پہننا، صرف 125cc تک موٹر سائیکل، اسکوٹر یا ای بائیک چلانا اور ٹریفک قوانین ماننا لازمی ہے۔ حکام کے مطابق سنگین یا بار بار خلاف ورزی پر پرمٹ منسوخ ہو سکتا ہے، اور 60 کلومیٹر فی گھنٹہ کی حد بتائی گئی ہے۔</p>"
             "<p>پرمٹ ایک رعایت ہے جس کی شرائط ہیں۔ اصول مختصر ہیں، لیکن توڑنے پر پرمٹ ختم ہو سکتا ہے۔</p>"
             "<ul><li><b>ہیلمٹ:</b> ہر بار لازمی ہے، چاہے پرمٹ جیب میں ہو۔ اسٹریپ بند کریں۔</li><li><b>سواری کی حد:</b> صرف 125cc تک۔ 150cc موٹر سائیکل اور کوئی بھی کار اس پرمٹ سے باہر ہے۔</li><li><b>رفتار:</b> ٹریفک حکام کے مطابق زیادہ سے زیادہ 60 کلومیٹر فی گھنٹہ۔ خالی سڑک پر بھی اسے حد سمجھیں۔</li><li><b>منسوخی:</b> سٹی ٹریفک پولیس کے حکام نے کہا ہے کہ سنگین اور بار بار خلاف ورزی پر پرمٹ منسوخ ہو سکتا ہے۔</li><li><b>اشارے اور لین:</b> سرخ بتی پر رکیں، اپنی لین میں رہیں اور کبھی الٹی سمت نہ چلیں۔</li></ul>"
             "<h3>کیا پرمٹ پنجاب سے باہر بھی درست ہے؟</h3><p>یہ پرمٹ پنجاب کے قواعد کے تحت جاری ہوتا ہے۔ ہمیں کوئی سرکاری بیان نہیں ملا کہ یہ پنجاب سے باہر بھی درست ہے، اس لیے اسے درست نہ سمجھیں۔ کسی دوسرے صوبے یا علاقے میں سفر سے پہلے ٹریفک پولیس سے پوچھ لیں، کیونکہ غلط کاغذ پر روکے جانے اور جرمانے کا خطرہ ہوتا ہے۔</p>"
             f"<p>یاد رکھیں کہ پرمٹ رائیڈر کے لیے ہے، موٹر سائیکل کے کاغذات کے لیے نہیں۔ جس بائیک پر پرمٹ استعمال ہو اس کی رجسٹریشن اور ٹوکن ٹیکس بھی ٹھیک ہونا چاہیے۔ اگر موٹر سائیکل خاندان میں کسی کے نام منتقل کرنی ہے تو ہماری <a href=\"/ur/guides/vehicle-transfer-token-tax-punjab/\">گاڑی اور بائیک ٹرانسفر گائیڈ</a> دیکھیں۔</p>"),
            ("18 سال پر کیا کریں؟ ریگولر موٹر سائیکل لائسنس کی طرف",
             "<p class=\"answer-block\">پنجاب میں جووینائل ڈرائیونگ پرمٹ 18 سال پورے ہونے پر خود ختم ہو جاتا ہے۔ پرمٹ ہولڈر پھر موجودہ پرمٹ کی بنیاد پر ریگولر موٹر سائیکل ڈرائیونگ لائسنس کے لیے اپلائی کر سکتے ہیں، نئے لرنر پرمٹ اور 42 دن کے انتظار کے بغیر۔ طریقہ اپنے لائسنسنگ سینٹر پر تصدیق کر لیں۔</p>"
             "<p>جووینائل پرمٹ خود لائسنس نہیں بنتا۔ 18ویں سالگرہ پر یہ رک جاتا ہے، لیکن پرمٹ ہولڈر موجودہ پرمٹ کی بنیاد پر <b>ریگولر موٹر سائیکل ڈرائیونگ لائسنس</b> کے لیے اپلائی کر سکتے ہیں، اس لیے نئے لرنر پرمٹ اور 42 دن کی مدت کی ضرورت نہیں۔ یہ حالیہ تبدیلی ہے، اس لیے جانے سے پہلے لائسنسنگ سینٹر پر درست مراحل اور ٹیسٹ کی تصدیق کر لیں۔</p>"
             "<p>بعد میں کوئی اور کیٹیگری، مثلاً کار، چاہیے ہو تو وہ ریگولر موٹر سائیکل لائسنس بننے کے بعد <b>اینڈورسمنٹ</b> کے ذریعے شامل ہوتی ہے، معمول کی شرائط کے ساتھ۔</p>"
             "<div class=\"table-wrap\"><table><caption>18 سال کا جووینائل پرمٹ ہولڈر اور نیا بالغ درخواست گزار</caption><thead><tr><th scope=\"col\">نکتہ</th><th scope=\"col\">18 سال پر جووینائل پرمٹ ہولڈر</th><th scope=\"col\">نیا بالغ درخواست گزار</th></tr></thead><tbody>"
             "<tr><td>پہلا قدم</td><td>موجودہ پرمٹ پر ریگولر موٹر سائیکل لائسنس کی درخواست</td><td>لرنر پرمٹ کی درخواست</td></tr><tr><td>لرنر پرمٹ</td><td>دوبارہ ضروری نہیں</td><td>پہلے ضروری</td></tr><tr><td>42 دن کی مدت</td><td>لاگو نہیں</td><td>ریگولر لائسنس ٹیسٹ سے پہلے لاگو</td></tr><tr><td>دوسری کیٹیگریز</td><td>بعد میں اینڈورسمنٹ سے</td><td>درخواست میں منتخب</td></tr><tr><td>کہاں</td><td>لائسنسنگ سینٹر</td><td>سرکاری دستک ایپ یا لائسنسنگ سینٹر</td></tr></tbody></table></div>"
             "<h3>18 سال پر اگلے قدم</h3><ol><li>18ویں سالگرہ سے چند ہفتے پہلے لائسنسنگ سینٹر جا کر پوچھیں کہ جووینائل پرمٹ ہولڈر کے لیے کون سی دستاویزات اور ٹیسٹ لاگو ہیں۔</li><li>18 سال کے ہونے پر موجودہ پرمٹ اور شناختی کارڈ کے ساتھ ریگولر موٹر سائیکل لائسنس کے لیے اپلائی کریں۔</li></ol>"
             f"<p>جس نے جووینائل پرمٹ نہیں لیا وہ اب بھی لرنر پرمٹ سے شروع کرتا ہے۔ اس راستے کے لیے ہماری <a href=\"{_JV_LEARNER}\">پنجاب لرنر لائسنس گائیڈ</a> پڑھیں، اور مدد چاہیے تو ہماری <a href=\"/ur/services/learner-driving-license/\">لرنر ڈرائیونگ لائسنس سروس</a> دیکھیں۔ موٹر سائیکل خریدنے یا منتقل کرنے کا اندازہ <a href=\"{_JV_BIKE_CALC}\">پنجاب بائیک رجسٹریشن اور ٹرانسفر فیس کیلکولیٹر</a> سے لگا لیں۔</p>" + _JV_CTA),
        ],
        hero=(_JV_IMG + ".webp", _JV_HERO_ALT) if _JV_HAS_HERO else None,
        related=(R["learner_guide"], R["learner"], R["vehicle_guide"], R["calc"]),
        sources=(("https://ekhidmat.punjab.gov.pk/", "ای خدمت مرکز پنجاب (سرکاری)"), ("https://trafficpolice.punjab.gov.pk/node/256", "پنجاب ٹریفک پولیس کا جووینائل پرمٹ نوٹس، 26 فروری 2026 (سرکاری)"), ("https://www.facebook.com/PunjabITBoard/", "پنجاب انفارمیشن ٹیکنالوجی بورڈ کا اعلان (سرکاری)"), ("https://dlims.punjab.gov.pk/", "DLIMS پنجاب (سرکاری)")),
        doorstep=False),
    faqs=[
        ("کیا 16 سال کا نوجوان پنجاب میں ڈرائیونگ پرمٹ بنوا سکتا ہے؟",
         "جی ہاں، 16 سال کا نوجوان پنجاب میں جووینائل ڈرائیونگ پرمٹ کے لیے اپلائی کر سکتا ہے۔ یہ 16 سے 18 سال کے لیے محدود پرمٹ ہے جس سے 125cc تک موٹر سائیکل، اسکوٹر یا ای بائیک چلائی جا سکتی ہے۔ والدین یا سرپرست کی تحریری رضامندی اور ٹیسٹ پاس کرنا ضروری ہے۔"),
        ("جووینائل ڈرائیونگ پرمٹ کیا ہے؟ (Juvenile driving permit kya hai)",
         "جووینائل ڈرائیونگ پرمٹ پنجاب کا وہ پرمٹ ہے جو 16 سے 18 سال کے نوجوانوں کو والدین یا سرپرست کی رضامندی سے 125cc تک دو پہیوں والی سواری چلانے کی اجازت دیتا ہے۔ یہ ریگولر لائسنس نہیں، کار پر لاگو نہیں ہوتا، اور 18 سال پر خود ختم ہو جاتا ہے۔"),
        ("کیا جووینائل ڈرائیونگ پرمٹ آن لائن اپلائی ہو سکتا ہے؟",
         "ہمیں جووینائل ڈرائیونگ پرمٹ کی کوئی سرکاری آن لائن درخواست نہیں ملی۔ نوجوانوں کو والدین یا سرپرست کے ساتھ لائسنسنگ سینٹر یا ای خدمت مرکز جانے کا کہا گیا ہے۔ آن لائن آپ ٹریفک نشانات سیکھ سکتے ہیں، لیکن درخواست، ٹیسٹ اور رضامندی سینٹر پر ہوتی ہے۔"),
        ("جووینائل ڈرائیونگ پرمٹ کے لیے کون سی دستاویزات چاہئیں؟",
         "نادرا بی فارم یا جووینائل اسمارٹ کارڈ عمر کے ثبوت کے لیے چاہیے، اور والدین یا قانونی سرپرست کی تحریری رضامندی جو ساتھ آئے۔ لائسنسنگ سینٹرز میں سرپرست کے شناختی کارڈ کی کاپی اور ایک پاسپورٹ سائز تصویر بھی بتائی گئی ہے، اس لیے سینٹر پر فہرست کی تصدیق کر لیں۔"),
        ("ٹریفک سائن ٹیسٹ کی تیاری کیسے کریں؟",
         "انتباہی، لازمی اور ممنوعہ، اور معلوماتی نشانات کے گروپ سیکھیں۔ چھوٹے روزانہ سیشن میں پریکٹس کریں، اپنے راستے کے نشانات پر زیادہ توجہ دیں، اور اسٹاپ، راستہ دیں، داخلہ ممنوع اور رفتار کی حد کے نشانات دہرائیں۔ والدین نشانات کے چارٹ سے آپ سے سوال پوچھ سکتے ہیں۔"),
        ("اگر ٹیسٹ میں فیل ہو جاؤں تو کیا کریں؟",
         "سائن ٹیسٹ یا عملی ٹیسٹ میں فیل ہونا آخری بات نہیں۔ لائسنسنگ سینٹر یا ای خدمت مرکز سے دوبارہ ٹیسٹ کا اصول پوچھیں، پھر کمزور حصوں کی پریکٹس کر کے واپس جائیں۔ انتظار کی مدت اندازے سے نہ مانیں، کیونکہ فیصلہ سینٹر کرتا ہے۔"),
        ("کیا اس پرمٹ پر 150cc موٹر سائیکل یا کار چلا سکتے ہیں؟",
         "نہیں۔ جووینائل ڈرائیونگ پرمٹ صرف 125cc تک موٹر سائیکل، اسکوٹر اور ای بائیک کے لیے ہے۔ 150cc موٹر سائیکل، کار یا رکشہ اس پرمٹ سے باہر ہیں۔ بڑی سواری چلانا پرمٹ کی شرائط توڑتا ہے اور جرمانے یا منسوخی کا باعث بن سکتا ہے۔"),
        ("کیا جووینائل ڈرائیونگ پرمٹ پنجاب سے باہر درست ہے؟",
         "ہمیں کوئی سرکاری بیان نہیں ملا کہ جووینائل ڈرائیونگ پرمٹ پنجاب سے باہر درست ہے۔ یہ پنجاب کے قواعد کے تحت جاری ہوتا ہے، اس لیے دوسرے صوبوں یا علاقوں میں اسے درست نہ سمجھیں۔ پنجاب سے باہر سفر سے پہلے ٹریفک پولیس سے پوچھ لیں۔"),
        ("18 سال کا ہونے پر کیا ہوتا ہے؟",
         "جووینائل ڈرائیونگ پرمٹ 18 سال پر خود ختم ہو جاتا ہے۔ پرمٹ ہولڈر موجودہ پرمٹ کی بنیاد پر ریگولر موٹر سائیکل ڈرائیونگ لائسنس کے لیے اپلائی کر سکتے ہیں، نئے لرنر پرمٹ اور 42 دن کے انتظار کے بغیر۔ دوسری کیٹیگریز، مثلاً کار، بعد میں اینڈورسمنٹ سے شامل ہوتی ہیں۔ مراحل سینٹر پر تصدیق کر لیں۔"),
    ]))

# IDP valid-countries guide: Urdu page lives in its own module (checker rows come from the English page)
import sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ur_idp_valid_countries import build as _idp_build  # noqa: E402
PAGES.append(_idp_build(globals()))

_EL = "/ur/guides/punjab-e-license-download/"
_EL_IMG = "/assets/punjab-e-license-download-dlims-dastak-90807-v2"
_EL_HERO_ALT = "موبائل فون پر DLIMS سے پنجاب ای لائسنس ڈاؤن لوڈ کرنے کی گائیڈ کا بینر، دستک آن لائن ڈاکومنٹ فیسیلیٹیشن (رجسٹرڈ فیسیلیٹیٹر کوڈ 90807)، پنجاب، پاکستان"
_EL_X = 'target="_blank" rel="noopener noreferrer"'
_EL_CALC = "/ur/calculators/tools/punjab-driving-license-fee-calculator"

PAGES.append(dict(
    path="/guides/punjab-e-license-download/", kind="guide", main_class="service-detail page-shell", en_title="Punjab e-License Download",
    faq_h2="پنجاب ای لائسنس ڈاؤن لوڈ: اکثر پوچھے جانے والے سوالات", date="2026-11-29", css=["/assets/guide-extras.css?v=4"], meta="شائع: 29 نومبر 2026 · تحریر: محمد عثمان، رجسٹرڈ فیسیلیٹیٹر",
    title="پنجاب ای لائسنس ڈاؤن لوڈ: DLIMS ای ڈرائیونگ لائسنس | دستک",
    desc="DLIMS سے پنجاب ای لائسنس (ای ڈرائیونگ لائسنس) شناختی کارڈ اور تاریخ پیدائش سے ڈاؤن لوڈ کریں، کیو آر کوڈ سے تصدیق کریں اور عام مسائل حل کریں۔ مفت گائیڈ۔",
    h1="پنجاب ای لائسنس ڈاؤن لوڈ: DLIMS سے ای ڈرائیونگ لائسنس کا طریقہ", eyebrow='<p class="eyebrow">ڈرائیونگ لائسنس گائیڈ · مفت معلومات</p>',
    og=_EL_IMG + "-og.jpg", og_alt=_EL_HERO_ALT,
    crumbs=[("گائیڈز", "/ur/guides/"), ("پنجاب ای لائسنس ڈاؤن لوڈ", _EL)],
    body=guide_body(
        "پنجاب ای لائسنس سرکاری DLIMS ویب سائٹ dlims.punjab.gov.pk کے ای لائسنس صفحے سے ڈاؤن لوڈ ہوتا ہے: 13 ہندسوں کا شناختی کارڈ نمبر ڈیش کے بغیر اور تاریخ پیدائش لکھیں، سیکیورٹی چیک مکمل کریں اور پی ڈی ایف بنا لیں۔ یہ سہولت لائسنس منظور ہونے کے بعد ملتی ہے، اس پر کیو آر کوڈ ہوتا ہے اور کارڈ پرنٹ ہونے تک اسے موبائل میں رکھا جا سکتا ہے۔",
        [
            ("پنجاب ای لائسنس کیا ہے اور کون ڈاؤن لوڈ کر سکتا ہے؟",
             "<p><b>پنجاب ای لائسنس</b> پنجاب ٹریفک پولیس کے <b>DLIMS</b> (ڈرائیونگ لائسنس انفارمیشن مینجمنٹ سسٹم) سے جاری ہونے والے ڈرائیونگ لائسنس کی سرکاری ڈیجیٹل کاپی ہے۔ جس کا لرنر، ریگولر یا انٹرنیشنل لائسنس منظور ہو چکا ہو، وہ شناختی کارڈ اور تاریخ پیدائش سے اسے پی ڈی ایف میں ڈاؤن لوڈ کر سکتا ہے۔</p>"
             "<p>لوگ اسے <b>ای ڈرائیونگ لائسنس</b> یا <b>ای لائسنس پنجاب</b> کے نام سے بھی تلاش کرتے ہیں۔ یہ اس لیے شروع کیا گیا کہ ڈرائیور صرف پلاسٹک کارڈ پر انحصار نہ کریں۔ اس پر <b>کیو آر کوڈ</b> ہوتا ہے جو سرکاری ریکارڈ سے جڑا ہوتا ہے، اس لیے اسے جعلی بنانا مشکل اور موقع پر چیک کرنا آسان ہے۔</p>"
             "<p>گوجرخان اور راولپنڈی میں روزانہ کے کام میں لائسنس منظور ہونے کے بعد میں شہریوں کو سب سے پہلے ای لائسنس دکھاتا ہوں۔ بہت سے لوگ کئی ہفتے کارڈ کا انتظار کرتے رہتے ہیں اور انہیں معلوم ہی نہیں ہوتا کہ ان کا ڈیجیٹل لائسنس DLIMS پر پہلے سے موجود ہے۔</p>"
             "<p>DLIMS کی سروسز اب پنجاب کی سرکاری دستک سروس سے بھی منسلک ہیں، جو سرکاری خدمات کا ون ونڈو پلیٹ فارم ہے۔ ای لائسنس کا صفحہ بدستور <bdi dir=\"ltr\">dlims.punjab.gov.pk</bdi> پر ہے۔</p>"),
            ("dlims.punjab.gov.pk سے ای لائسنس ڈاؤن لوڈ کرنے کا طریقہ",
             "<p><b>پنجاب ای لائسنس</b> ڈاؤن لوڈ کرنے کے لیے سرکاری DLIMS ای لائسنس صفحہ کھولیں، 13 ہندسوں کا شناختی کارڈ نمبر ڈیش کے بغیر اور تاریخ پیدائش بالکل ریکارڈ کے مطابق لکھیں، سیکیورٹی چیک مکمل کریں، پھر پی ڈی ایف بنا کر محفوظ کر لیں۔ موبائل پر یہ کام چند منٹ میں ہو جاتا ہے۔</p>"
             "<figure class=\"guide-figure\"><img src=\"/assets/punjab-e-license-download-steps-dlims-dastak-90807.webp\" width=\"1188\" height=\"663\" loading=\"lazy\" decoding=\"async\" alt=\"ڈی ایل آئی ایم ایس سے پنجاب ای لائسنس ڈاؤن لوڈ کرنے کے 4 مراحل: ای لائسنس صفحہ کھولیں، شناختی کارڈ اور تاریخ پیدائش لکھیں، سیکیورٹی چیک مکمل کریں اور پی ڈی ایف موبائل میں محفوظ کریں\"></figure>"
             "<h3>شروع کرنے سے پہلے کیا چاہیے</h3>"
             "<ul class=\"docs\"><li><b>شناختی کارڈ نمبر:</b> 13 ہندسے، ڈیش یا خالی جگہ کے بغیر۔ پاسپورٹ سے درخواست دینے والے اوورسیز افراد صفحے پر مانگی گئی تفصیل لکھیں۔</li>"
             "<li><b>تاریخ پیدائش:</b> بالکل وہی جو لائسنس کے ریکارڈ میں ہے، صفحے پر دکھائے گئے فارمیٹ میں۔</li>"
             "<li><b>منظور شدہ لائسنس:</b> ای لائسنس صرف DLIMS پر لائسنس منظور ہونے کے بعد نظر آتا ہے۔</li>"
             "<li><b>ایسا براؤزر جس میں ڈاؤن لوڈ کی اجازت ہو:</b> اینڈرائیڈ پر کروم یا آئی فون پر سفاری بہتر کام کرتے ہیں۔</li></ul>"
             "<h3>قدم بہ قدم: DLIMS پنجاب ای لائسنس ڈاؤن لوڈ</h3>"
             f"<ol><li><b>سرکاری صفحہ کھولیں:</b> <a href=\"https://dlims.punjab.gov.pk/elicense\" {_EL_X}>DLIMS ای لائسنس صفحہ</a> کھولیں، یا DLIMS پر <bdi dir=\"ltr\">License Info</bdi> اور پھر <bdi dir=\"ltr\">E-License</bdi> منتخب کریں۔</li>"
             "<li><b>پہلے صفحہ ریفریش کریں (عملی مشورہ):</b> اگر صفحہ کافی دیر سے کھلا ہے تو لکھنے سے پہلے ریفریش کریں۔ سیشن ختم ہونے اور ای لائسنس نہ بننے کی زیادہ تر غلطیاں پرانے صفحے کی وجہ سے ہوتی ہیں۔</li>"
             "<li><b>لائسنس کی قسم منتخب کریں:</b> اگر صفحہ آپشن دے تو وہی منتخب کریں جو آپ کے پاس ہے، مثلاً ریگولر یا انٹرنیشنل لائسنس۔</li>"
             "<li><b>شناختی کارڈ نمبر لکھیں:</b> 13 ہندسے ڈیش کے بغیر۔</li>"
             "<li><b>تاریخ پیدائش لکھیں:</b> فارم پر دکھائے گئے فارمیٹ کے مطابق، مثلاً سال، مہینہ اور دن۔</li>"
             "<li><b>سیکیورٹی چیک مکمل کریں:</b> صفحے پر دیا گیا کیپچا یا آسان سوال حل کریں۔</li>"
             "<li><b>بنائیں اور محفوظ کریں:</b> جنریٹ یا ڈاؤن لوڈ کا بٹن دبائیں، پی ڈی ایف موبائل میں محفوظ کریں اور بیک اپ کے لیے اپنی ای میل یا واٹس ایپ پر بھی بھیج دیں۔</li></ol>"
             "<p class=\"guide-note\">DLIMS کا ڈیزائن اور بٹنوں کے نام بدل سکتے ہیں۔ اگر کوئی نام مختلف نظر آئے تو سرکاری صفحے کی ہدایات پر عمل کریں۔</p>"),
            ("کیا کارڈ کی پرنٹنگ میں تاخیر کے دوران ای لائسنس قابلِ قبول ہے؟",
             "<p>پنجاب میں <b>ڈرائیونگ لائسنس کارڈ کی پرنٹنگ</b> میں وقت لگ سکتا ہے، لیکن لائسنس منظور ہوتے ہی ای لائسنس DLIMS پر دستیاب ہو جاتا ہے۔ پنجاب ٹریفک پولیس نے کیو آر کوڈ والا ای لائسنس لائسنس کے ڈیجیٹل ثبوت کے طور پر متعارف کروایا، تاکہ کارڈ پرنٹ ہو کر ڈاک سے آنے تک اسے موبائل پر رکھا جا سکے۔</p>"
             "<figure class=\"guide-figure\"><img src=\"/assets/punjab-e-license-qr-code-check-dastak-90807.webp\" width=\"1188\" height=\"663\" loading=\"lazy\" decoding=\"async\" alt=\"پنجاب میں ڈرائیور کارڈ میں تاخیر کے دوران موبائل پر ای لائسنس کا کیو آر کوڈ دکھا رہا ہے، دستک آن لائن ڈاکومنٹ فیسیلیٹیشن کی گائیڈ\"></figure>"
             "<p>بڑے شہروں میں اس کی اہمیت زیادہ ہے۔ <b>لاہور، راولپنڈی، گوجرخان، فیصل آباد اور ملتان</b> میں ڈرائیوروں کے لائسنس اکثر چیک ہوتے ہیں، اور محفوظ کی ہوئی ای لائسنس پی ڈی ایف کا کیو آر کوڈ اسکین کر کے اہلکار چند سیکنڈ میں سرکاری ریکارڈ دیکھ سکتا ہے۔</p>"
             "<p>تین چیزیں ساتھ رکھیں: <b>آف لائن محفوظ ای لائسنس پی ڈی ایف</b>، <b>اصل شناختی کارڈ</b> اور گاڑی کے کاغذات۔ اگر لائسنس کی مدت ختم ہو چکی ہے تو ای لائسنس پر بھی یہی نظر آئے گا، اس لیے یہ تجدید کا متبادل نہیں ہے۔</p>"
             "<aside class=\"card guide-track-box\" aria-labelledby=\"track-box-title\"><h3 id=\"track-box-title\">اسٹیٹس ٹریکنگ + ای لائسنس (DLIMS)</h3><ul>"
             f"<li><b>درخواست ٹریک کریں:</b> منظوری، پرنٹنگ اور ڈسپیچ <a href=\"https://dlims.punjab.gov.pk/track\" {_EL_X}>DLIMS ٹریکنگ صفحے</a> پر دیکھیں۔</li>"
             f"<li><b>لائسنس کی تصدیق:</b> <a href=\"https://dlims.punjab.gov.pk/verify\" {_EL_X}>DLIMS ویریفائی</a> پر لائسنس کا ریکارڈ چیک کریں۔</li>"
             f"<li><b>ڈاک میں کارڈ:</b> ڈسپیچ نمبر <a href=\"https://ep.gov.pk/services/ums_intro.asp\" {_EL_X}>پاکستان پوسٹ UMS ٹریکنگ</a> پر دیکھیں۔</li>"
             "<li><b>ٹریکنگ کا مکمل طریقہ:</b> ہماری <a href=\"/ur/guides/how-to-track-driving-license-in-punjab/\">پنجاب ڈرائیونگ لائسنس ٹریکنگ گائیڈ</a> پڑھیں۔</li></ul></aside>"),
            ("پنجاب ڈرائیونگ لائسنس آن لائن اور کیو آر کوڈ سے کیسے چیک کریں؟",
             "<p><b>پنجاب ڈرائیونگ لائسنس آن لائن چیک</b> کرنے کے لیے سرکاری DLIMS ویریفائی صفحے پر شناختی کارڈ اور لائسنس نمبر لکھیں۔ دوسرا طریقہ ای لائسنس کا کیو آر کوڈ ہے: اسے اسکین کرنے سے سرکاری ریکارڈ کھلتا ہے جس میں لائسنس ہولڈر کا نام، لائسنس کی مدت اور اجازت یافتہ گاڑیوں کی کیٹیگریز نظر آتی ہیں۔</p>"
             f"<ol><li><a href=\"https://dlims.punjab.gov.pk/verify\" {_EL_X}><bdi dir=\"ltr\">dlims.punjab.gov.pk/verify</bdi></a> کھولیں۔</li><li>شناختی کارڈ اور لائسنس نمبر لکھیں اور سیکیورٹی چیک مکمل کریں۔</li><li>نام، والد کا نام، مدت اور گاڑیوں کی کیٹیگریز کو کارڈ یا پی ڈی ایف سے ملائیں۔</li></ol>"
             "<p>آجر، رینٹ اے کار مالکان اور گاڑی خریدنے والے خاندان اکثر پوچھتے ہیں کہ ڈرائیور کا لائسنس کیسے چیک کریں۔ ویریفائی صفحہ اور کیو آر کوڈ دو سرکاری طریقے ہیں۔ واٹس ایپ پر بھیجا گیا اسکرین شاٹ اکیلا ثبوت نہیں، کیونکہ تصویر میں تبدیلی کی جا سکتی ہے۔</p>"),
            ("ای لائسنس نہیں بن رہا؟ DLIMS کے عام مسائل اور ان کا حل",
             "<p>جب <b>DLIMS ای لائسنس</b> نہ بنے تو عموماً وجہ ڈیش کے ساتھ لکھا شناختی کارڈ نمبر، ریکارڈ سے مختلف تاریخ پیدائش، ختم شدہ سیشن یا ابھی منظور نہ ہونے والا لائسنس ہوتی ہے۔ معلومات درست کر کے صفحہ ریفریش کرنے سے پنجاب ای لائسنس ڈاؤن لوڈ کے زیادہ تر مسائل حل ہو جاتے ہیں۔</p>"
             "<div class=\"table-wrap\"><table><caption>ای لائسنس کے عام مسائل اور حل</caption><thead><tr><th scope=\"col\">کیا نظر آ رہا ہے</th><th scope=\"col\">ممکنہ وجہ</th><th scope=\"col\">کیا کریں</th></tr></thead><tbody>"
             "<tr><td>ریکارڈ نہیں ملا</td><td>ڈیش کے ساتھ شناختی کارڈ یا غلط تاریخ پیدائش</td><td>صرف 13 ہندسے دوبارہ لکھیں اور تاریخ پیدائش لائسنس کے مطابق کریں</td></tr>"
             "<tr><td>سیشن ختم یا جمع کرنے کے بعد غلطی</td><td>صفحہ بہت دیر کھلا رہا</td><td>صفحہ ریفریش کر کے معلومات دوبارہ لکھیں</td></tr>"
             "<tr><td>ریکارڈ ابھی دستیاب نہیں</td><td>لائسنس ابھی زیرِ کارروائی ہے</td><td>DLIMS ٹریکنگ پر اسٹیٹس دیکھیں اور منظوری کے بعد دوبارہ کوشش کریں</td></tr>"
             "<tr><td>پی ڈی ایف نہیں کھلتی</td><td>براؤزر نے ڈاؤن لوڈ روک دیا</td><td>ڈاؤن لوڈ کی اجازت دیں یا کروم یا سفاری میں صفحہ کھولیں</td></tr>"
             "<tr><td>پرانا لائسنس کبھی نظر نہیں آتا</td><td>پرانا ریکارڈ سسٹم پر موجود نہیں</td><td>لائسنس کی تفصیل واٹس ایپ پر بھیجیں تاکہ درست سرکاری مرحلہ بتایا جا سکے</td></tr>"
             "</tbody></table></div>"
             "<p>ایک اور عملی مشورہ: جنریٹ کا بٹن بار بار نہ دبائیں۔ ایک بار دبا کر چند سیکنڈ انتظار کریں، کیونکہ بار بار دبانے سے سیکیورٹی چیک دوبارہ شروع ہو سکتا ہے۔</p>"),
            ("بیرون ملک پنجاب ای لائسنس کا استعمال: اوورسیز پاکستانیوں کے لیے",
             "<p>اوورسیز پاکستانی کسی بھی ملک سے DLIMS کے ذریعے <b>پنجاب ای لائسنس</b> ڈاؤن لوڈ کر سکتے ہیں۔ بیرون ملک اسے قبول کرنا الگ معاملہ ہے: ہر ملک کا لائسنسنگ ادارہ لائسنس کنورژن کے اپنے قواعد رکھتا ہے، اور بہت سے ادارے اصل کارڈ یا پنجاب سے اضافی تصدیق مانگتے ہیں، اس لیے پہلے متعلقہ ادارے سے معلوم کر لیں۔</p>"
             "<p>سفر میں پی ڈی ایف اور اصل کارڈ کی کاپی ساتھ رکھیں۔ اگر لائسنس کی مدت ختم ہو چکی ہے تو یاد رکھیں کہ <b>5 سال یا اس سے زیادہ پرانا ختم شدہ لائسنس آن لائن یا بیرون ملک سے رینیو نہیں ہو سکتا</b>؛ اس کے لیے پنجاب میں پولیس خدمت مرکز، ای خدمت مرکز یا کسی بھی ٹریفک لائسنسنگ آفس میں خود جانا ضروری ہے۔</p>"
             "<p>اہل لائسنس کے لیے ہماری <a href=\"/ur/guides/punjab-driving-license-renewal-from-abroad/\">بیرون ملک سے لائسنس کی تجدید کی گائیڈ</a> دستاویزات سے لے کر پاکستان میں آپ کے دیے ہوئے پتے تک کارڈ کی ترسیل تک پورا آن لائن طریقہ بتاتی ہے۔</p>"),
            ("لائسنس ختم، گم یا سفر کے لیے چاہیے؟ اگلا قدم",
             "<p>ای لائسنس ڈاؤن لوڈ کرنے سے لائسنس رینیو یا تبدیل نہیں ہوتا۔ اگر پنجاب ای لائسنس پر لائسنس کی مدت ختم، گمشدگی یا غلط کیٹیگری نظر آئے تو اگلا قدم متعلقہ سرکاری سروس ہے: تجدید، ڈپلیکیٹ لائسنس، لرنر پرمٹ، یا انٹرنیشنل ڈرائیونگ پرمٹ کی تجدید یا ڈپلیکیٹ۔</p>"
             f"<ul><li><b>مدت ختم:</b> 1 سے 5 سال کے لیے <a href=\"/ur/guides/punjab-driving-license-renewal-online/\">آن لائن تجدید</a> کروائیں اور فیس کا اندازہ <a href=\"{_EL_CALC}\">ڈرائیونگ لائسنس فیس کیلکولیٹر</a> سے لگائیں۔</li>"
             "<li><b>کارڈ گم یا خراب:</b> <a href=\"/ur/services/duplicate-driving-license/\">ڈپلیکیٹ ڈرائیونگ لائسنس</a> بنوائیں۔</li>"
             "<li><b>نیا ڈرائیور:</b> <a href=\"/ur/services/learner-driving-license/\">لرنر پرمٹ</a> سے شروع کریں، یا ختم شدہ لرنر پرمٹ کی تجدید کروائیں۔</li>"
             "<li><b>بیرون ملک سفر:</b> <a href=\"/ur/services/renewal-international-driving-license/\">انٹرنیشنل ڈرائیونگ پرمٹ کی تجدید</a> یا <a href=\"/ur/services/duplicate-international-driving-license/\">ڈپلیکیٹ</a>۔</li></ul>"),
        ],
        hero=(_EL_IMG + ".webp", _EL_HERO_ALT),
        related=(R["track"], R["renew_guide"], R["abroad_guide"], R["calc"]),
        sources=(("https://dlims.punjab.gov.pk/elicense", "DLIMS ای لائسنس (سرکاری)"), ("https://dlims.punjab.gov.pk/verify", "DLIMS لائسنس ویریفائی (سرکاری)"), ("https://dlims.punjab.gov.pk/track", "DLIMS ٹریکنگ (سرکاری)"), ("https://ep.gov.pk/services/ums_intro.asp", "پاکستان پوسٹ UMS ٹریکنگ"), ("https://dastak.punjab.gov.pk/", "سرکاری دستک پورٹل"))),
    faqs=[
        ("DLIMS سے پنجاب میں ای لائسنس ڈاؤن لوڈ کیسے کریں؟",
         "dlims.punjab.gov.pk پر سرکاری DLIMS ای لائسنس صفحہ کھولیں، 13 ہندسوں کا شناختی کارڈ نمبر ڈیش کے بغیر اور تاریخ پیدائش لکھیں، سیکیورٹی چیک مکمل کریں اور ای لائسنس جنریٹ کریں۔ پی ڈی ایف آپ کے موبائل یا کمپیوٹر پر کھل جائے گی یا ڈاؤن لوڈ ہو جائے گی۔ اسے محفوظ کریں اور ایک بیک اپ بھی رکھیں۔"),
        ("کیا اصل کارڈ کے بغیر پنجاب ای لائسنس قابلِ قبول ہے؟",
         "پنجاب ٹریفک پولیس نے ای لائسنس اس لیے متعارف کروایا کہ ڈرائیور اپنا لائسنس ڈیجیٹل طور پر دکھا سکیں، اور اس پر کیو آر کوڈ ہوتا ہے جسے اسکین کر کے چیک کیا جا سکتا ہے۔ لائسنس خود درست اور مدت کے اندر ہونا چاہیے۔ اصل شناختی کارڈ بھی ساتھ رکھیں اور پی ڈی ایف آف لائن محفوظ رکھیں۔"),
        ("کیا لائسنس منظور ہونے سے پہلے ای لائسنس ڈاؤن لوڈ ہو سکتا ہے؟",
         "نہیں۔ ای لائسنس اس لائسنس کی ڈیجیٹل کاپی ہے جو DLIMS پر پہلے سے موجود ہو۔ لرنر پرمٹ یا ریگولر لائسنس پہلے اپلائی، تصدیق اور منظور ہونا ضروری ہے۔ اگر درخواست زیرِ کارروائی ہے تو DLIMS ٹریکنگ پر اسٹیٹس دیکھیں اور منظوری کے بعد دوبارہ کوشش کریں۔"),
        ("DLIMS پر ای لائسنس کا ریکارڈ کیوں نہیں ملتا؟",
         "عام وجوہات یہ ہیں: شناختی کارڈ نمبر ڈیش کے ساتھ لکھا گیا، تاریخ پیدائش لائسنس کے ریکارڈ سے مختلف ہے، لائسنس ابھی منظور نہیں ہوا، یا بہت پرانا لائسنس سسٹم پر نہیں آیا۔ ہر تفصیل غور سے چیک کریں، صفحہ ریفریش کریں اور دوبارہ کوشش کریں۔"),
        ("کیا ای ڈرائیونگ لائسنس ڈاؤن لوڈ کرنا مفت ہے؟",
         "سرکاری DLIMS ای لائسنس صفحہ صرف شناختی کارڈ، تاریخ پیدائش اور سیکیورٹی چیک مانگتا ہے؛ ڈاؤن لوڈ کے لیے PSID ادائیگی کا کوئی مرحلہ نظر نہیں آتا۔ ای لائسنس ڈاؤن لوڈ کرنے کے لیے پیسے مانگنے والی غیر سرکاری ویب سائٹس یا ایجنٹوں سے محتاط رہیں اور صرف dlims.punjab.gov.pk استعمال کریں۔"),
        ("کیا اوورسیز پاکستانی بیرون ملک سے پنجاب ای لائسنس ڈاؤن لوڈ کر سکتے ہیں؟",
         "جی ہاں۔ DLIMS ای لائسنس صفحہ کسی بھی ملک سے آن لائن کام کرتا ہے، اس لیے اوورسیز پاکستانی شناختی کارڈ اور تاریخ پیدائش سے پی ڈی ایف ڈاؤن لوڈ کر سکتے ہیں۔ لائسنس کنورژن کے لیے غیر ملکی ادارہ ای لائسنس قبول کرے گا یا نہیں، یہ اس ملک کا فیصلہ ہے، اور بہت سے ادارے اصل کارڈ مانگتے ہیں۔"),
        ("پنجاب ڈرائیونگ لائسنس اصلی ہے یا نہیں، کیسے چیک کریں؟",
         "سرکاری DLIMS ویریفائی صفحے پر شناختی کارڈ اور لائسنس نمبر لکھیں، یا ای لائسنس پر موجود کیو آر کوڈ اسکین کریں۔ اصلی ریکارڈ میں لائسنس ہولڈر کی تفصیل، اجرا کی تاریخ، مدت اور اجازت یافتہ گاڑیوں کی کیٹیگریز نظر آتی ہیں۔ اگر تفصیل نہ ملے تو اس لائسنس پر بھروسہ نہ کریں۔"),
        ("میرے ای لائسنس پر لائسنس کی مدت ختم دکھا رہی ہے، کیا کروں؟",
         "ای لائسنس پر وہی مدت دکھائی جاتی ہے جو لائسنس کے ریکارڈ میں ہے، اس لیے دوبارہ ڈاؤن لوڈ کرنے سے ختم شدہ لائسنس ٹھیک نہیں ہوتا۔ آپ کو 1 سے 5 سال کے لیے ڈرائیونگ لائسنس کی تجدید کروانی ہوگی۔ سرکاری فیس کا اندازہ ہمارے فیس کیلکولیٹر سے لگائیں، پھر سرکاری دستک سروس سے درخواست دیں۔"),
    ]))


PAGES.append(dict(
    path="/guides/", kind="hub", en_title="Guides & Updates",
    title="پنجاب لائسنس، پولیس اور گاڑی گائیڈز | دستک 90807",
    desc="پنجاب میں ڈرائیونگ لائسنس، پولیس کریکٹر سرٹیفیکیٹ، ڈومیسائل، ٹوکن ٹیکس اور گاڑی کی منتقلی کی مرحلہ وار اردو گائیڈز۔ گوجرخان، راولپنڈی اور آن لائن۔",
    h1="اردو گائیڈز: سرکاری دستاویزات آسان زبان میں", og="/assets/punjab-services-and-guidance-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("گائیڈز", "/ur/guides/")],
    body=f'''<div class="card quick"><b>ان گائیڈز میں کیا ہے؟</b><p>ہر گائیڈ میں دستاویزات کی فہرست، قدم بہ قدم طریقہ، فیس کی معلومات اور عام سوالات آسان اردو میں ہیں۔ فیس کی معلومات صرف سرکاری دستک تربیتی مینول اور سرکاری پورٹل سے لی گئی ہیں۔</p></div>
{cards((R["abroad_guide"], R["renew_guide"], R["track"], R["character_guide"], R["vehicle_guide"]))}
<p class="ur-note">مزید گائیڈز انگریزی میں: <a href="/en/guides/" lang="en">Guides &amp; Updates</a></p>''',
    faqs=[]))

PAGES.append(dict(
    path="/calculators/", kind="hub", en_title="Fee Calculators",
    title="پنجاب فیس کیلکولیٹر: لائسنس، کار، بائیک | دستک 90807",
    desc="پنجاب ڈرائیونگ لائسنس، کار اور موٹر سائیکل کے ٹوکن ٹیکس اور منتقلی کی مفت فیس کا اندازہ لگائیں۔ سرکاری اور گھر پر سروس فیس الگ الگ۔ صرف اندازہ۔",
    h1="فیس کیلکولیٹر: لائسنس، کار اور موٹر سائیکل", og="/assets/punjab-services-and-guidance-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("فیس کیلکولیٹر", "/ur/calculators/")],
    body=f'''<div class="card quick"><b>اہم بات</b><p>یہ کیلکولیٹر صرف <b>اندازہ</b> دیتے ہیں۔ سرکاری فیس حکومت کے فیصلوں کے مطابق بدل سکتی ہے، اور حتمی رقم ہمیشہ سرکاری سسٹم کے PSID پر لکھی ہوتی ہے۔ گاڑی اور موٹر سائیکل کیلکولیٹر میں دستک فیسیلیٹیٹر چارجز 950 روپے شامل ہیں۔ کیلکولیٹرز میں اردو اور انگریزی دونوں زبانیں ہیں۔</p></div>
{cards((("/ur/calculators/tools/punjab-driving-license-fee-calculator", "ڈرائیونگ لائسنس فیس کیلکولیٹر", "تجدید کی فیس، 1 سے 5 سال کی مدت کے مطابق"), ("/ur/calculators/tools/punjab-car-token-tax-transfer-fee-calculator", "کار کی ملکیت کی منتقلی اور ٹوکن ٹیکس کیلکولیٹر", "کار کی ملکیت کی منتقلی کی فیس اور ٹوکن ٹیکس کا اندازہ"), ("/ur/calculators/tools/punjab-bike-registration-transfer-fee-calculator", "موٹر سائیکل رجسٹریشن اور ملکیت کی منتقلی کیلکولیٹر", "بائیک اور ای بائیک کی فیس کا اندازہ")))}
<section class="service-module"><h2>متعلقہ خدمات</h2>{cards((R["renew"], R["transfer"], R["token"]))}</section>''',
    faqs=[
        ("کیا کیلکولیٹر کی فیس حتمی ہے؟", "نہیں۔ کیلکولیٹر صرف اندازہ دیتا ہے۔ حتمی رقم سرکاری PSID پر ہوتی ہے۔"),
        ("کیا فیسیلیٹیٹر چارجز شامل ہیں؟", "گاڑی اور موٹر سائیکل کیلکولیٹر میں دستک فیسیلیٹیٹر چارجز 950 روپے شامل ہیں۔"),
    ]))

def local_body(name_ur, intro, quick, h2_areas, a_areas, h2_docs, a_docs, items, h2_cost, h2_time, book_label, wa_topic):
    """Local area page body (Gujar Khan, Rawalpindi): direct answers under every H2, 3 CTAs, calculators."""
    calc_btns = "".join(f'<a class="btn y" href="{_CALC[k][0]}" data-ga-event="service_calculator_click" data-tool-name="{_CALC[k][1]}">{_CALC[k][2]} {_ARR}</a>' for k in ("dl", "car", "bike"))
    return f'''<p>{intro}</p>
<div class="sd-actions"><a class="btn g" data-ga-event="service_whatsapp_click" href="{wa_link(wa_topic)}">واٹس ایپ: {PHONE}</a><a class="btn y" href="/ur/calculators/">اپنی فیس کا اندازہ لگائیں {_ARR}</a><a class="btn o" data-ga-event="service_call_click" href="tel:+923455583530">کال کریں</a></div>
<p class="sd-trust">رجسٹرڈ فیسیلیٹیٹر کوڈ {CODE} · آزاد سروس، سرکاری دفتر نہیں · <a href="/ur/about/#verify">میری تصدیق کریں</a></p>
<div class="card quick"><b>مختصر جواب</b><p>{quick}</p></div>
<section class="service-module"><h2>{h2_areas}</h2><p class="answer">{a_areas}</p></section>
<section class="service-module"><h2>{h2_docs}</h2><p class="answer">{a_docs}</p>{cards(items)}<p><a class="btn y" href="/ur/services/">تمام خدمات دیکھیں {_ARR}</a></p></section>
<section class="service-module fee-module"><h2>{h2_cost}</h2><p class="answer">سرکاری فیس دستک کا سرکاری سسٹم خود بناتا ہے اور ادائیگی سے پہلے PSID چالان پر نظر آتی ہے، اس لیے اس صفحے پر کوئی مقررہ فیس درج نہیں۔ ڈرائیونگ لائسنس، کار اور موٹر سائیکل کی خدمات کے لیے ہمارے مفت فیس کیلکولیٹر سے اندازہ لگائیں، باقی خدمات کی فیس مجھ سے واٹس ایپ پر پوچھیں۔</p>
<div class="card sd-calc"><p><strong>چند سیکنڈ میں اپنی فیس کا اندازہ لگائیں۔</strong> ہمارے مفت کیلکولیٹر اندازہ دکھاتے ہیں جو آپ PDF میں ڈاؤن لوڈ کر سکتے ہیں۔ یہ صرف اندازہ ہے؛ حتمی سرکاری فیس سرکاری PSID چالان پر آتی ہے۔</p><div class="row">{calc_btns}</div></div></section>
<section class="service-module"><h2>{h2_time}</h2><p class="answer">میں آپ کی درخواست بلا تاخیر جمع کرواتا ہوں۔ ڈومیسائل، پولیس اور گاڑی کی ملکیت کی منتقلی میں محکمہ عموماً 3 سے 5 ورکنگ دن لیتا ہے، کبھی 24 گھنٹوں میں بھی ہو جاتا ہے، اور حتمی وقت محکمے پر منحصر ہے۔ ای اسٹامپ، ٹوکن ٹیکس اور کرایہ دار رجسٹریشن موقع پر مکمل ہو جاتی ہیں۔</p></section>
{booking_block(book_label, f"سرکاری دستک سٹیزن ایپ میں <b>Doorstep Delivery</b> منتخب کریں، <b>Self</b> یا <b>On Behalf</b> چنیں اور Facilitator Code کے خانے میں {CODE} لکھیں۔ آپ واٹس ایپ پر پیغام یا کال بھی کر سکتے ہیں۔ Self Service میں فیسیلیٹیٹر کوڈ کا خانہ نہیں ہوتا، اس لیے ہمیشہ Doorstep Delivery منتخب کریں۔")}'''


_GOV_Q = "کیا دستک 90807 سرکاری دفتر ہے؟"
_GOV_A = (f"نہیں۔ دستک 90807 مریم کی دستک کے تحت ایک آزاد رجسٹرڈ سٹیزن فیسیلیٹیٹر (کوڈ {CODE}) ہے، کوئی سرکاری محکمہ یا سرکاری پورٹل نہیں۔ "
          'فیسیلیٹیٹر کی تصدیق دستک کی سرکاری ہیلپ لائن <span class="ltr">1202</span> سے کی جا سکتی ہے۔')
_DOM = ("/ur/services/duplicate-domicile/", "ڈپلیکیٹ ڈومیسائل", "گم شدہ ڈومیسائل کی دوسری کاپی، گوجرخان اور راولپنڈی")
_NOC = ("/ur/services/noc-for-domicile-transfer/", "ڈومیسائل منتقلی کا NOC", "دوسرے ضلع میں ڈومیسائل منتقل کرنے کے لیے NOC")
_BIRTH = ("/ur/services/birth-certificate/", "پیدائش سرٹیفیکیٹ", "یونین کونسل سے پیدائش سرٹیفیکیٹ میں مدد")
_DUPDL = ("/ur/services/duplicate-driving-license/", "ڈپلیکیٹ ڈرائیونگ لائسنس", "گم یا خراب لائسنس کی جگہ نیا کارڈ")
_LOSS = ("/ur/services/loss-report/", "گمشدگی رپورٹ", "گمشدہ دستاویزات کی آن لائن رپورٹ")

PAGES.append(dict(
    path="/gujar-khan/", kind="service", en_title="Gujar Khan", areas=("Gujar Khan", "Kallar Syedan", "Bewal", "Jabbar", "Qazian", "Jatli", "Daultala", "Sukho", "Mandra", "Kahuta", "Rawalpindi"),
    title="گوجرخان میں سرکاری دستاویزات: گھر پر مدد | دستک 90807",
    desc="گوجرخان اور قریبی علاقوں میں ڈومیسائل، ڈرائیونگ لائسنس، پولیس، گاڑی اور سول دستاویزات میں گھر پر مدد۔ رجسٹرڈ فیسیلیٹیٹر محمد عثمان، کوڈ 90807۔",
    h1="گوجرخان میں دستاویزات کی خدمات: گھر بیٹھے مدد", og="/assets/punjab-services-and-guidance-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1", date="2026-12-02",
    meta="آخری اپ ڈیٹ: 2 دسمبر 2026 · تحریر: محمد عثمان، رجسٹرڈ فیسیلیٹیٹر", faq_h2="گوجرخان کی سروس کے بارے میں عام سوالات",
    og_alt="گوجرخان میں دستاویزات کی خدمات، دستک آن لائن ڈاکومنٹ فیسیلیٹیشن (رجسٹرڈ فیسیلیٹیٹر کوڈ 90807)، صندل روڈ، گوجرخان",
    crumbs=[("گوجرخان", "/ur/gujar-khan/")],
    body=local_body(
        "گوجرخان",
        "دستک 90807 مریم کی دستک کے تحت ایک رجسٹرڈ سٹیزن فیسیلیٹیٹر سروس ہے، جس کا پتہ صندل روڈ، گوجرخان ہے۔ میں گوجرخان اور آس پاس کے شہریوں کے لیے ڈومیسائل، ڈرائیونگ لائسنس، پولیس، گاڑی اور سول دستاویزات کا کام کرتا ہوں۔",
        "دستک 90807 محمد عثمان کے ذریعے گوجرخان، پنجاب میں گھر پر دستاویزات کی مدد دیتی ہے، جو مریم کی دستک کے رجسٹرڈ سٹیزن فیسیلیٹیٹر ہیں۔ سرکاری دفاتر گئے بغیر ڈومیسائل، ڈرائیونگ لائسنس، پولیس، گاڑی اور سول دستاویزات کے لیے سرکاری دستک ایپ میں بکنگ کریں یا واٹس ایپ پر پیغام بھیجیں۔",
        "گوجرخان کے کن علاقوں میں گھر پر سروس ملتی ہے؟",
        "میں گوجرخان، کلر سیداں، بیول، جبّر، قاضیاں، جاتلی، دولتالہ، سکھو، مندرہ، کہوٹہ اور راولپنڈی میں گھر پر دستاویزات کی مدد دیتا ہوں۔ پہلے واٹس ایپ پر اپنا گاؤں یا شہر بتائیں، میں بکنگ سے پہلے تصدیق کر دوں گا کہ گھر پر وزٹ ممکن ہے یا نہیں۔",
        "گوجرخان میں آپ کون سی دستاویزات بنوا سکتے ہیں؟",
        "گوجرخان میں زیادہ تر کام ڈومیسائل کا ہوتا ہے، ساتھ ڈرائیونگ لائسنس کی تجدید، پولیس کریکٹر سرٹیفیکیٹ، گاڑی کی ملکیت کی منتقلی، ٹوکن ٹیکس اور <a href=\"/ur/services/birth-certificate/\">پیدائش سرٹیفیکیٹ</a>، <a href=\"/ur/services/death-certificate/\">وفات سرٹیفیکیٹ</a> اور <a href=\"/ur/services/marriage-certificate/\">نکاح (میرج) سرٹیفیکیٹ</a> بھی۔ نیچے کسی بھی سروس پر کلک کر کے مطلوبہ دستاویزات اور دستک ایپ میں بکنگ کا طریقہ دیکھیں۔",
        (R["domicile"], _DOM, _NOC, _BIRTH, R["renew"], R["character"], R["transfer"], R["token"], R["learner"]),
        "گوجرخان میں دستاویزی خدمات کی فیس کتنی ہوتی ہے؟",
        "گوجرخان میں دستاویز ملنے میں کتنا وقت لگتا ہے؟",
        "گوجرخان میں گھر پر دستاویزی مدد", "گوجرخان میں دستک سروس"),
    faqs=[
        (_GOV_Q, _GOV_A),
        ("گوجرخان میں آپ کا پتہ کیا ہے؟", "صندل روڈ، وارڈ نمبر 14، گوجرخان، ضلع راولپنڈی، پنجاب۔ آنے سے پہلے واٹس ایپ پر پیغام کر دیں تاکہ وقت طے ہو سکے۔"),
        ("کیا مجھے سرکاری دفتر جانا پڑے گا؟", "جو خدمات میں کرتا ہوں ان کے لیے دفتر جانا ضروری نہیں۔ دستک ایپ یا واٹس ایپ پر بکنگ کریں، اپنی دستاویزات تیار رکھیں، درخواست میں جمع کرواتا ہوں اور اسٹیٹس واٹس ایپ پر بتاتا رہتا ہوں۔"),
        ("کیا آپ گوجرخان کے آس پاس کے دیہات میں بھی آتے ہیں؟", "جی ہاں۔ میں کلر سیداں، بیول، جبّر، قاضیاں، جاتلی، دولتالہ، سکھو، مندرہ اور کہوٹہ میں بھی خدمات دیتا ہوں۔ وزٹ کا منصوبہ بنانے کے لیے پہلے واٹس ایپ پر اپنا گاؤں بتائیں۔"),
    ]))

PAGES.append(dict(
    path="/rawalpindi/", kind="service", en_title="Rawalpindi", areas=("Rawalpindi", "Gujar Khan", "Punjab"),
    title="راولپنڈی میں سرکاری دستاویزات: آن لائن مدد | دستک 90807",
    desc="راولپنڈی میں ڈرائیونگ لائسنس، پولیس، گاڑی اور ڈومیسائل دستاویزات کے لیے آن لائن درخواست۔ رجسٹرڈ فیسیلیٹیٹر محمد عثمان، کوڈ 90807، گوجرخان۔",
    h1="راولپنڈی میں دستاویزات کی خدمات: آن لائن مدد", og="/assets/punjab-document-services-online-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1", date="2026-12-02",
    meta="آخری اپ ڈیٹ: 2 دسمبر 2026 · تحریر: محمد عثمان، رجسٹرڈ فیسیلیٹیٹر", faq_h2="راولپنڈی کی سروس کے بارے میں عام سوالات",
    crumbs=[("راولپنڈی", "/ur/rawalpindi/")],
    body=local_body(
        "راولپنڈی",
        "راولپنڈی کے شہری دستک 90807 کے ذریعے ڈومیسائل، ڈرائیونگ لائسنس، پولیس اور گاڑی کی دستاویزات بنوا سکتے ہیں، جو مریم کی دستک کے تحت رجسٹرڈ سٹیزن فیسیلیٹیٹر سروس ہے۔ میں گوجرخان، ضلع راولپنڈی میں ہوتا ہوں اور آن لائن اور طے شدہ وقت پر گھر پر مدد کرتا ہوں۔",
        "دستک 90807 راولپنڈی کے شہریوں کو سرکاری دفاتر گئے بغیر ڈرائیونگ لائسنس، پولیس، گاڑی اور ڈومیسائل دستاویزات کے لیے اپلائی کرنے میں مدد دیتی ہے۔ ترجیحی خدمات پورے پنجاب میں آن لائن ہیں، جبکہ ڈومیسائل اور نئی گاڑی کی رجسٹریشن راولپنڈی میں دستیاب ہیں۔ شروع کرنے کے لیے واٹس ایپ پر اپنی سروس اور علاقہ لکھیں۔",
        "دستک 90807 سے راولپنڈی میں کون سی خدمات ملتی ہیں؟",
        "راولپنڈی میں آپ دستک 90807 سے ڈومیسائل، ڈرائیونگ لائسنس کی تجدید اور ڈپلیکیٹ، پولیس کریکٹر سرٹیفیکیٹ، گمشدگی رپورٹ، گاڑی کی ملکیت کی منتقلی اور ٹوکن ٹیکس کروا سکتے ہیں۔ ڈومیسائل اور نئی گاڑی کی رجسٹریشن گوجرخان اور راولپنڈی میں ہوتی ہے، باقی خدمات پورے پنجاب میں آن لائن ہیں۔",
        "کیا راولپنڈی سے دفتر گئے بغیر اپلائی کر سکتے ہیں؟",
        "جی ہاں۔ دستک 90807 راولپنڈی کے شہریوں کو ڈرائیونگ لائسنس کی تجدید، پولیس کریکٹر سرٹیفیکیٹ اور گاڑی کی ملکیت کی منتقلی جیسی ترجیحی خدمات آن لائن دلواتی ہے۔ دستک ایپ میں Doorstep Delivery سے بکنگ کریں یا واٹس ایپ پر پیغام بھیجیں، دستاویزات دیں، درخواست میں جمع کرواتا ہوں اور اسٹیٹس بھیجتا رہتا ہوں۔",
        (R["domicile"], _DOM, _NOC, R["renew"], _DUPDL, R["character"], _LOSS, R["transfer"], R["token"]),
        "راولپنڈی میں دستاویزی خدمات کی فیس کتنی ہوتی ہے؟",
        "راولپنڈی کے شہریوں کو دستاویز کتنے وقت میں ملتی ہے؟",
        "راولپنڈی میں دستک سے دستاویزی مدد", "راولپنڈی میں دستک سروس"),
    faqs=[
        (_GOV_Q, _GOV_A),
        ("کیا راولپنڈی میں آپ کا دفتر ہے؟", "میرا پتہ صندل روڈ، وارڈ نمبر 14، گوجرخان، ضلع راولپنڈی ہے۔ راولپنڈی شہر کے لیے میں آن لائن کام کرتا ہوں، اور گھر پر وزٹ واٹس ایپ پر طے کر کے ہوتا ہے۔"),
        ("کیا راولپنڈی میں پیدائش یا نکاح کا سرٹیفیکیٹ بھی بنتا ہے؟", "فی الحال نہیں۔ پیدائش، وفات، نکاح اور طلاق کے سرٹیفیکیٹ صرف گوجرخان اور قریبی دیہات تک محدود ہیں۔ اپنا علاقہ واٹس ایپ پر بتائیں، میں بتا دوں گا کہ کیا ممکن ہے۔"),
    ]))

PAGES.append(dict(
    path="/contact/", kind="hub", en_title="Contact",
    title="رابطہ: واٹس ایپ اور کال، گوجرخان | دستک 90807",
    desc="دستک آن لائن ڈاکومنٹ فیسیلیٹیشن سے واٹس ایپ، کال یا ای میل پر رابطہ کریں۔ پتہ صندل روڈ، گوجرخان۔ رجسٹرڈ فیسیلیٹیٹر محمد عثمان، کوڈ 90807۔",
    h1="رابطہ کریں", og="/assets/punjab-services-and-guidance-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("رابطہ", "/ur/contact/")],
    body=f'''<div class="card quick"><b>سب سے تیز رابطہ</b><p>واٹس ایپ پر اپنی سروس اور شہر لکھ کر بھیجیں: {PHONE}۔ آن لائن رابطہ کسی بھی وقت، گھر پر وزٹ پہلے سے وقت طے کر کے۔</p></div>
<div class="sd-actions"><a class="btn g" data-ga-event="contact_whatsapp_click" href="{WA}">واٹس ایپ {PHONE}</a><a class="btn y" data-ga-event="contact_call_click" href="tel:+923455583530">کال کریں</a></div>
<section class="service-module"><h2>رابطے کی تفصیل</h2><table class="ur-fee"><tbody>
<tr><th scope="row">نام</th><td>محمد عثمان، رجسٹرڈ دستک فیسیلیٹیٹر (کوڈ {CODE})</td></tr>
<tr><th scope="row">واٹس ایپ اور کال</th><td><a href="{WA}">{PHONE}</a></td></tr>
<tr><th scope="row">ای میل</th><td><a href="mailto:support@dastak90807.com"><span class="ltr">support@dastak90807.com</span></a></td></tr>
<tr><th scope="row">پتہ</th><td>صندل روڈ، وارڈ نمبر 14، گوجرخان، پنجاب <span class="ltr">47850</span></td></tr>
<tr><th scope="row">اوقات</th><td>آن لائن رابطہ کسی بھی وقت۔ گھر پر وزٹ پہلے سے وقت طے کر کے۔</td></tr>
</tbody></table><div class="row"><a class="btn o" href="https://www.google.com/maps/search/?api=1&amp;query=Dastak+Online+Document+Facilitation+Sandal+Road+Gujar+Khan" rel="noopener">گوگل میپ پر لوکیشن</a><a class="btn o" href="https://share.google/nmpsQYND7NTAnZzqI" rel="noopener">گوگل پروفائل اور ریویوز</a></div></section>
<section class="service-module"><h2>دھوکے سے بچیں</h2><ul><li>میں کبھی آپ سے پاس ورڈ یا OTP نہیں مانگتا۔</li><li>فیس ہمیشہ سرکاری سسٹم کے PSID سے ادا ہوتی ہے۔</li><li>کام مکمل ہونے اور ڈیلیوری کے بعد آپ کی دستاویزات ڈیلیٹ کر دی جاتی ہیں۔</li><li id="verify">{VERIFY}</li></ul></section>''',
    faqs=[
        ("آپ سے رابطہ کیسے کریں؟", "واٹس ایپ یا کال ‎+92-345-5583530، یا ای میل support@dastak90807.com۔"),
        ("کیا آپ کا دفتر ہے؟", "پتہ صندل روڈ، وارڈ نمبر 14، گوجرخان ہے۔ آنے سے پہلے واٹس ایپ پر وقت طے کر لیں۔"),
    ]))

HP = json.load(open(os.path.join(ROOT, "scripts", "home_parts.json"), encoding="utf-8"))
ARROW = HP["arrow"]


def home_card(icon, tag, title, links, more_href, more_text, wa_topic):
    lis = "".join(f'<li><a href="{h}">{t} ←</a></li>' for h, t in links)
    return (f'<article class="card home-category"><span class="home-popular">{tag}</span><span class="category-icon">{icon}</span>'
            f'<h3>{title}</h3><ul>{lis}</ul><div class="home-category-foot"><a class="btn y home-category-more" href="{more_href}">{more_text} {ARROW}</a>'
            f'<a class="btn g home-category-wa" href="{wa_link(wa_topic)}">واٹس ایپ پر پوچھیں</a></div></article>')


SV, TL = HP["svc"], HP["tools"]
for _t in TL:  # Phase 6: the calculators have Urdu pages
    _t["more"] = _t["more"].replace("/en/calculators/tools/", "/ur/calculators/tools/")
STRIP_TEXT = ["گھر کی دہلیز پر کاغذات کی وصولی اور ڈیلیوری", "سرکاری دستک پورٹل پر ہماری تصدیق کریں", "آزاد فیسیلیٹیشن سروس، سرکاری دفتر نہیں"]
strip_items = "".join(f"<li>{ic}<span>{t}</span></li>" for ic, t in zip(HP["strip"], STRIP_TEXT))
STRIP = ('<aside class="top trust-strip" aria-label="سروس کی خصوصیات"><div class="announcement-window"><div class="announcement-track">'
         f'<ul class="announcement-message">{strip_items}</ul></div></div>'
         '<button class="announcement-toggle" type="button" aria-label="سروس کی خصوصیات روکیں" data-resume-label="سروس کی خصوصیات دوبارہ چلائیں" hidden>Ⅱ</button></aside>')
TRUST = [("رجسٹرڈ فیسیلیٹیٹر", f"کوڈ {CODE}"), ("سرکاری پورٹلز", "پنجاب کے سرکاری سسٹم سے کارروائی"),
         ("اسٹیٹس اپ ڈیٹس", "ٹریکنگ آئی ڈی آپ کو دی جاتی ہے"), ("آزاد سروس", "سرکاری دفتر نہیں")]
trust_html = "".join(f'<div class="home-trust-item"><span>{ic}</span><div><strong>{a}</strong><small>{b}</small></div></div>'
                     for ic, (a, b) in zip(HP["trust"], TRUST))

HERO_ALT = ("گوجرخان، راولپنڈی اور پنجاب میں دستک فیسیلیٹیٹر گھر کی دہلیز پر شہری کو دستاویزات دیتے ہوئے، "
            "دستک آن لائن ڈاکومنٹ فیسیلیٹیشن (رجسٹرڈ فیسیلیٹیٹر کوڈ 90807)")

CARDS_SVC = "".join([
    home_card(SV[0]["icon"], "مقبول", "ڈرائیونگ لائسنس",
              [("/ur/services/learner-driving-license/", "لرنر پرمٹ"), ("/ur/services/renewal-of-regular-license/", "لائسنس کی تجدید"),
               ("/ur/guides/how-to-track-driving-license-in-punjab/", "لائسنس ٹریک کریں")], "/ur/services/#driving", "تمام خدمات", "ڈرائیونگ لائسنس"),
    home_card(SV[1]["icon"], "مقبول", "گاڑی اور ایکسائز",
              [("/ur/services/transfer-of-motor-vehicle/", "گاڑی اور موٹر سائیکل کی ملکیت کی منتقلی"), ("/ur/services/token-tax/", "ٹوکن ٹیکس"),
               ("/ur/guides/vehicle-transfer-token-tax-punjab/", "گاڑی اور بائیک ٹرانسفر گائیڈ")], "/ur/services/#vehicles", "تمام خدمات", "گاڑی اور ایکسائز"),
    home_card(SV[2]["icon"], "مقبول", "پولیس خدمات",
              [("/ur/services/character-certificate/", "پولیس کریکٹر سرٹیفیکیٹ"), ("/ur/guides/punjab-police-character-certificate-online/", "کریکٹر سرٹیفیکیٹ گائیڈ"),
               ("/ur/services/tenant-registration/", "کرایہ دار کی رجسٹریشن")], "/ur/services/#police", "تمام خدمات", "پولیس خدمات"),
    home_card(SV[3]["icon"], "گوجرخان", "سول دستاویزات",
              [("/ur/services/domicile-certificate/", "ڈومیسائل سرٹیفیکیٹ"), ("/ur/services/e-stamping/", "ای اسٹامپ"),
               ("/ur/services/birth-certificate/", "پیدائش سرٹیفیکیٹ")], "/ur/services/#civil", "تمام خدمات", "سول دستاویزات"),
    home_card(SV[4]["icon"], "رہنمائی", "جنگلات، وائلڈ لائف اور فشریز",
              [("/ur/services/fisheries-e-license/", "فشنگ لائسنس (ای لائسنس)"),
               ("/ur/services/wildlife-shooting-license/", "وائلڈ لائف شوٹنگ لائسنس"),
               ("/ur/services/wildlife-hunting-permit/", "شکار کے پرمٹ")], "/ur/services/#wildlife", "تمام خدمات", "جنگلات، وائلڈ لائف اور فشریز"),
    home_card(SV[5]["icon"], "رہنمائی", "ای بز کاروباری خدمات",
              [("/ur/services/ebiz-punjab-services/", "eBiz پنجاب سروسز"),
               ("/ur/services/general-inquiry-and-guide/", "گھر پر کاروباری سہولت")], "/ur/services/#ebiz", "تمام خدمات", "ای بز کاروباری خدمات"),
])
CARDS_TOOLS = "".join([
    home_card(TL[0]["icon"], "مفت", "ڈرائیونگ لائسنس فیس کیلکولیٹر",
              [(TL[0]["more"], "تجدید فیس (1 سے 5 سال)"), (TL[0]["more"], "نیا اور ڈپلیکیٹ لائسنس"), (TL[0]["more"], "انٹرنیشنل ڈرائیونگ پرمٹ")],
              TL[0]["more"], "ابھی حساب کریں", "ڈرائیونگ لائسنس فیس"),
    home_card(TL[1]["icon"], "مفت", "کار ٹوکن ٹیکس اور ملکیت کی منتقلی کیلکولیٹر",
              [(TL[1]["more"], "کار اور جیپ کا ٹوکن ٹیکس"), (TL[1]["more"], "کار کی ملکیت کی منتقلی فیس"), (TL[1]["more"], "فائلر اور نان فائلر ریٹس")],
              TL[1]["more"], "ابھی حساب کریں", "کار فیس"),
    home_card(TL[2]["icon"], "مفت", "موٹر سائیکل رجسٹریشن اور ملکیت کی منتقلی کیلکولیٹر",
              [(TL[2]["more"], "نئی بائیک رجسٹریشن فیس"), (TL[2]["more"], "موٹر سائیکل کی ملکیت کی منتقلی فیس"), (TL[2]["more"], "لائف ٹائم ٹوکن ٹیکس")],
              TL[2]["more"], "ابھی حساب کریں", "موٹر سائیکل فیس"),
])

STEPS = (
    '<li class="home-step"><span class="home-step-num">1</span><h3>شروع کرنے کا طریقہ منتخب کریں</h3>'
    f'<p>دستک ایپ میں <strong>Doorstep Delivery</strong> منتخب کریں، پھر <strong>Self</strong> یا <strong>On Behalf</strong> چنیں اور Facilitator Code کے خانے میں <strong>{CODE}</strong> لکھیں۔ '
    f'یا واٹس ایپ یا کال کریں: {PHONE}۔ میں آپ کو دستاویزات اور فیس کی تفصیل بتاتا ہوں۔</p><span class="home-step-tag">دستک ایپ · واٹس ایپ · فون</span></li>'
    '<li class="home-step"><span class="home-step-num">2</span><h3>درخواست مکمل کریں</h3>'
    '<p>میں دستاویزات کی تیاری میں رہنمائی کرتا ہوں اور آپ کے ساتھ درخواست مکمل کرتا ہوں۔ آپ SMS یا ایپ میں آنے والے کوڈ (OTP) سے تصدیق کرتے ہیں۔ گوجرخان اور راولپنڈی میں یہ کام آپ کے گھر پر ہو سکتا ہے۔</p>'
    '<span class="home-step-tag">آن لائن · گوجرخان اور راولپنڈی میں گھر پر</span></li>'
    '<li class="home-step"><span class="home-step-num">3</span><h3>جمع کروائیں اور ٹریک کریں</h3>'
    '<p>درخواست سرکاری دستک سسٹم کے ذریعے جمع ہوتی ہے اور فیس سرکاری PSID سے ادا ہوتی ہے۔ آپ کو ٹریکنگ آئی ڈی ملتی ہے اور محکمے کے کام مکمل کرنے تک میں آپ کو اپ ڈیٹ دیتا رہتا ہوں۔</p>'
    '<span class="home-step-tag">ٹریکنگ آئی ڈی · اسٹیٹس اپ ڈیٹس</span></li>'
)

MONTHS_UR = {"January":"جنوری","February":"فروری","March":"مارچ","April":"اپریل","May":"مئی","June":"جون","July":"جولائی",
             "August":"اگست","September":"ستمبر","October":"اکتوبر","November":"نومبر","December":"دسمبر"}
_track = HP["review_track"]
for _en, _ur in MONTHS_UR.items():
    _track = re.sub(r'(<time datetime="[^"]+">)(\d+) ' + _en + r' (\d{4})</time>', lambda m, u=_ur: f'{m.group(1)}{m.group(2)} {u} {m.group(3)}</time>', _track)

REVIEWS = (
    '<section class="band rev" id="reviews"><div class="wrap"><div class="home-review-heading"><div>'
    '<p class="eyebrow">ہمارے صارفین کی زبانی</p><h2>شہری کیا کہتے ہیں</h2>'
    '<p class="sub">گوجرخان، راولپنڈی اور پورے پنجاب میں جن شہریوں کی ہم نے مدد کی، ان کے منتخب تبصرے۔ <a href="/ur/reviews/">تمام کسٹمر ریویوز پڑھیں</a>۔</p></div>'
    '<a class="review-badge" href="https://share.google/nmpsQYND7NTAnZzqI" target="_blank" rel="noopener" data-ga-event="home_review_cta_click" '
    'aria-label="115 گوگل ریویوز میں 5 میں سے 4.9 ریٹنگ۔ ہمارا گوگل بزنس پروفائل کھولیں">'
    + HP["review_g"] +
    '<span class="review-score"><b class="ltr">4.9</b><span class="review-stars" aria-hidden="true">★★★★★</span></span>'
    '<span class="review-meta"><b>گوگل ریٹنگ</b><small><span class="ltr">115</span> ریویوز · سب دیکھیں ←</small></span></a></div>'
    '<div class="review-controls-row"><div class="review-controls">'
    '<button type="button" data-review-direction="1" aria-label="پچھلے تبصرے" aria-controls="home-review-track">→</button>'
    '<button type="button" data-review-direction="-1" aria-label="اگلے تبصرے" aria-controls="home-review-track">←</button></div></div>'
    '<div class="home-review-track" id="home-review-track" tabindex="0" role="region" aria-label="صارفین کے تبصرے">' + _track + '</div>'
    '<p class="sub">یہ تبصرے زیادہ تر ہمارے گوگل بزنس پروفائل اور چند فیس بک سفارشات سے لیے گئے ہیں اور صارفین کے اپنے الفاظ میں ہیں، اس لیے ان کا ترجمہ نہیں کیا گیا۔ '
    'کچھ تبصرے اقتباس ہیں۔ 25 دسمبر 2026 تک <span class="ltr">115</span> ریویوز سے گوگل ریٹنگ <span class="ltr">4.9</span>۔ ہر شخص کا تجربہ اور کام کا وقت مختلف ہو سکتا ہے۔ <a href="/ur/reviews/">تمام تبصرے پڑھیں</a></p>'
    '<div class="row"><a data-ga-event="home_review_cta_click" class="btn y" href="https://g.page/r/CcbPfWByTNL1ECE/review" target="_blank" rel="noopener">گوگل پر ریویو دیں</a>'
    '<a data-ga-event="home_review_cta_click" class="btn o" href="https://www.facebook.com/dastak90807/reviews" target="_blank" rel="noopener">فیس بک پر ریویو دیں</a></div></div></section>'
)

HOME_AREAS = ["گوجرخان", "کلر سیداں", "کہوٹہ", "راولپنڈی", "مندرہ", "بیول", "دولتالہ", "سکھو", "جاتلی", "قاضیاں", "پورے پنجاب میں آن لائن"]
FACILITATOR = (
    '<section class="band home-fc" id="contact"><div class="wrap"><div class="fc-grid">'
    '<article class="fc-profile" id="facilitator"><div class="fc-head">'
    '<img src="/assets/usman.webp" alt="محمد عثمان، مریم کی دستک کے رجسٹرڈ فیسیلیٹیٹر، کوڈ 90807، گوجرخان راولپنڈی" width="112" height="112" loading="lazy">'
    f'<div><span class="chip">فیسیلیٹیٹر کوڈ {CODE}</span><h2>اپنے رجسٹرڈ مریم کی دستک فیسیلیٹیٹر سے ملیں</h2><p class="fc-name">محمد عثمان</p></div></div>'
    f'<p>میں محمد عثمان ہوں، حکومتِ پنجاب کے مریم کی دستک پروگرام کے تحت رجسٹرڈ فیسیلیٹیٹر ہوں۔ '
    'میں پنجاب کے شہریوں کی سرکاری دستاویزات، ای لائسنس اور ای بز سے متعلق درخواستوں میں مدد کرتا ہوں۔</p>'
    '<p class="fc-label">آپ کے علاقے میں گھر پر وزٹ</p><ul class="area-tags">' + "".join(f"<li>{a}</li>" for a in HOME_AREAS) + '</ul>'
    f'<div class="ur-verify-box" id="verify"><h3>فیسیلیٹیٹر کی تصدیق کیسے کریں؟</h3><p>{VERIFY}</p></div>'
    '<a class="fc-more" href="/ur/about/">محمد عثمان کا تعارف اور رجسٹریشن کی تصدیق ←</a></article>'
    '<aside class="fc-contact"><p class="fc-eyebrow">آئیں آپ کے کاغذات مکمل کریں</p><h2>اپنے دستک فیسیلیٹیٹر سے رابطہ کریں</h2>'
    '<p>اپنی سروس اور شہر کا نام بھیجیں۔ میں آپ کو ضروری دستاویزات اور اگلے قدم بتا دوں گا۔</p>'
    f'<a class="btn fc-wa" href="{wa_link("دستک سروس میں رہنمائی")}">واٹس ایپ {PHONE}</a>'
    '<a class="btn fc-call" href="tel:+923455583530">محمد عثمان کو کال کریں</a>'
    '<p class="fc-line"><strong>ای میل:</strong> <a class="ltr" href="mailto:support@dastak90807.com">support@dastak90807.com</a></p>'
    '<p class="fc-line"><strong>دفتر:</strong> صندل روڈ، وارڈ نمبر <span class="ltr">14</span>، گوجرخان، راولپنڈی، پنجاب</p>'
    '<a class="fc-maplink" href="https://www.google.com/maps/place/Dastak+Online+Document+Facilitation/@33.2547796,73.2958553,17z/data=!4m5!3m4!1s0x392005c98ae34345:0xf5d24c72607dcfc6!8m2!3d33.2547796!4d73.2958553" target="_blank" rel="noopener">گوگل بزنس پروفائل پر ہماری لوکیشن کھولیں ↗</a></aside></div>'
    '<div class="fc-map"><iframe class="contact-map" title="گوجرخان میں دستک آن لائن ڈاکومنٹ فیسیلیٹیشن کی لوکیشن" src="https://www.google.com/maps?q=33.2547796,73.2958553&amp;z=17&amp;output=embed" width="800" height="320" loading="lazy" referrerpolicy="strict-origin-when-cross-origin"></iframe></div>'
    '<p class="fc-note">یہ ایک آزاد فیسیلیٹیشن سروس ہے، سرکاری دفتر نہیں۔ بکنگ سے پہلے شرائط اور دستیابی کی تصدیق کر لیں۔</p></div></section>'
)

# Parity with the English home: "More free tools" row and the 3 picture guide cards
_SVG = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{}"/></svg>'
TOOL_LINKS = ('<div class="home-tool-links"><p class="home-tool-links-label">مزید مفت ٹولز</p><div class="home-tool-links-row">'
    + "".join(f'<a class="btn o" href="{h}" data-ga-event="home_tool_launcher_click" data-tool-name="{n}">{_SVG.format(d)} {t}</a>' for h, n, d, t in (
        ("/ur/document-checklist/", "Document Checklist", "M9 11l2 2 4-4M5 4h14v16H5z", "دستاویزات کی چیک لسٹ"),
        ("/ur/citizen-tools/", "Tracking &amp; Official Portals", "M12 3a9 9 0 100 18 9 9 0 000-18zM3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18", "سرکاری پورٹلز"),
        ("/ur/downloads/", "Forms &amp; Downloads", "M12 4v11m0 0l-4-4m4 4l4-4M5 20h14", "فارمز اور ڈاؤن لوڈز")))
    + '</div></div><p class="home-tools-note">یہ صرف اندازہ ہے۔ سرکاری فیس پنجاب کا سرکاری سسٹم بناتا ہے۔ دستک 90807 ایک آزاد فیسیلیٹیشن سروس ہے۔</p>')
# Newest 3 guides from assets/guides.json (same list as the English home), Urdu text from each guide's "ur" block.
_GJ = json.load(open(os.path.join(ROOT, "assets", "guides.json"), encoding="utf-8"))["guides"]
_GJ = [g for g in _GJ if not g.get("en_only")]  # guides without an Urdu page yet stay off the Urdu home
_GJ = sorted(_GJ, key=lambda g: g["date"], reverse=True)  # stable: ties keep list order, like build_guides.py
_POP = sorted((g for g in _GJ if g.get("popular")), key=lambda g: g["popular"])
_NEW = [g for g in _GJ if not g.get("popular")][:3]
_missing_ur = [g["slug"] for g in _POP + _NEW if "ur" not in g]
if _missing_ur:
    raise SystemExit("[build_urdu] assets/guides.json: add a \"ur\" block (eyebrow, title, summary, thumb_alt) for: " + ", ".join(_missing_ur))


def _popular_cards(items):
    return "".join(f'<a class="popular-card" data-ga-event="home_guide_click" href="/ur/guides/{g["slug"]}/"><b>{html.escape(g["popular_title_ur"])}</b>'
                   '<span class="pp">مقبول</span><span class="go" aria-hidden="true">←</span></a>' for g in items)


def _home_cards(items):
    out = ""
    for g in items:
        u, alt = "/ur/guides/%s/" % g["slug"], html.escape(g["ur"]["thumb_alt"], quote=True)
        eb = g["ur"]["eyebrow"]
        out += (f'<article class="card guide-card local-guide" data-guide-category="{g["category"]}"><div class="guide-illustration has-thumb"><img src="/assets/{g["thumb"]}" width="640" height="357" loading="lazy" decoding="async" alt="{alt}"></div>'
                f'<div class="guide-body"><span class="eyebrow">{html.escape(eb)}</span><h3><a data-ga-event="home_guide_click" href="{u}">{html.escape(g["ur"]["title"])}</a></h3><p>{html.escape(g["ur"]["summary"])}</p>'
                f'<a data-ga-event="home_guide_click" class="btn y" href="{u}">گائیڈ پڑھیں <span aria-hidden="true">↗</span></a></div></article>')
    return out


HOME_GUIDES = ('<section class="wrap guides ur-home-guides" id="guides"><p class="eyebrow">تیاری کیسے کریں</p><h2>مقبول گائیڈز</h2>'
    '<p class="sub">پورے پنجاب اور اوورسیز پاکستانیوں کے لیے عملی معلومات۔</p><div class="popular-grid">' + _popular_cards(_POP)
    + '</div><h2>تازہ ترین گائیڈز</h2><div class="guide-grid">' + _home_cards(_NEW)
    + '</div><p><a data-ga-event="home_guide_click" href="/ur/guides/">تمام گائیڈز دیکھیں</a></p></section>')

HOME_BODY = (
    '<section class="hero"><div class="wrap two"><div>'
    f'<span class="chip">رجسٹرڈ فیسیلیٹیٹر · مریم کی دستک · کوڈ {CODE}</span>'
    '<h1>دستک آن لائن ڈاکومنٹ فیسیلیٹیشن <span>آپ کی دستاویزات، گھر بیٹھے</span></h1>'
    f'<p class="hero-services">ڈرائیونگ لائسنس، پولیس سرٹیفیکیٹ، گاڑی ٹرانسفر اور <a href="/ur/services/">دستک کی دیگر خدمات {ARROW}</a></p>'
    '<p class="hero-coverage">پورے پنجاب اور بیرونِ ملک آن لائن · گوجرخان اور راولپنڈی میں گھر کی دہلیز پر</p>'
    '<p class="lead">لمبی قطاروں اور دفتروں کے غیر ضروری چکروں سے بچیں۔ رجسٹرڈ فیسیلیٹیٹر محمد عثمان سارا کام شروع سے آخر تک خود کرتے ہیں اور واٹس ایپ یا دستک ایپ پر ہر اپ ڈیٹ دیتے ہیں۔ '
    '<a href="#verify">تصدیق کیسے کریں؟</a></p>'
    f'<div class="row"><a class="btn g" data-ga-event="hero_whatsapp_click" href="{wa_link("دستک سروس میں رہنمائی")}">واٹس ایپ: {PHONE}</a>'
    f'<a class="btn y hero-calc" data-ga-event="hero_calculator_click" href="#fee-calculators">فیس معلوم کریں {ARROW}</a>'
    f'<a class="btn o hero-call" data-ga-event="hero_call_click" href="tel:+923455583530">{HP["call"]}کال کریں {PHONE}</a></div></div>'
    f'<div class="art"><img src="/assets/muhammad-usman-dastak-90807-doorstep-facilitation-gujar-khan-urdu-rtl.webp" width="2400" height="1340" alt="{HERO_ALT}" fetchpriority="high" srcset="/assets/muhammad-usman-dastak-90807-doorstep-facilitation-gujar-khan-urdu-rtl-640w.webp 640w, /assets/muhammad-usman-dastak-90807-doorstep-facilitation-gujar-khan-urdu-rtl-1024w.webp 1024w, /assets/muhammad-usman-dastak-90807-doorstep-facilitation-gujar-khan-urdu-rtl-1440w.webp 1440w, /assets/muhammad-usman-dastak-90807-doorstep-facilitation-gujar-khan-urdu-rtl.webp 2400w" sizes="(max-width: 980px) 134vw, (max-width: 1939px) 66vw, 1280px"></div></div></section>'
    + STRIP +
    '<section class="wrap home-services" id="services" aria-labelledby="home-services-title"><p class="eyebrow">پورے پنجاب میں آن لائن · گوجرخان اور راولپنڈی میں گھر کی دہلیز پر</p>'
    '<h2 id="home-services-title">پنجاب میں کہیں سے بھی آن لائن اپلائی کریں</h2><p class="sub">دستک 90807 پنجاب میں کہیں سے بھی اور بیرون ملک سے ڈرائیونگ لائسنس، پولیس، گاڑی اور دیگر دستک خدمات کے لیے آن لائن اپلائی کرنے میں مدد دیتی ہے۔ نیچے اپنی خدمت منتخب کر کے دستاویزات اور اگلے قدم دیکھیں۔ <a href="/ur/gujar-khan/">گوجرخان</a> اور <a href="/ur/rawalpindi/">راولپنڈی</a> میں گھر پر وزٹ کی سہولت موجود ہے۔</p>'
    f'<div class="home-category-grid">{CARDS_SVC}</div></section>'
    '<section class="wrap home-tools" id="citizen-tools"><p class="eyebrow">مفت فیس کیلکولیٹر</p><h2 id="fee-calculators">اپنی فیس کا اندازہ لگائیں</h2>'
    '<p class="sub">دستک 90807 ڈرائیونگ لائسنس کی تجدید، کار اور موٹر سائیکل کی ملکیت کی منتقلی اور ٹوکن ٹیکس کے مفت پنجاب فیس کیلکولیٹر دیتی ہے۔ ہر کیلکولیٹر اندازہ دکھاتا ہے جو آپ دستک 90807 کے واٹر مارک کے ساتھ PDF میں ڈاؤن لوڈ کر سکتے ہیں۔ یہ صرف اندازہ ہے، حتمی سرکاری فیس PSID چالان پر ہوتی ہے۔</p>'
    f'<div class="home-category-grid">{CARDS_TOOLS}</div>' + form_f_pair(form_b_strip('ur'), 'ur') + TOOL_LINKS + '</section>'
    '<section class="band process" id="how-it-works"><div class="wrap"><p class="eyebrow">طریقہ کار</p><h2>3 آسان قدموں میں اپلائی کریں</h2>'
    f'<p class="sub home-steps-sub">دستک 90807 کے ذریعے اپلائی کرنا تین قدموں میں ہوتا ہے: دستک ایپ، واٹس ایپ یا فون سے آغاز کریں، درخواست مکمل کر کے OTP سے تصدیق کریں، پھر جمع کروائیں اور محکمے کے مکمل کرنے تک اسٹیٹس اپ ڈیٹس لیتے رہیں۔ گوجرخان اور راولپنڈی میں گھر پر مدد دستیاب ہے۔</p><ol class="home-steps">{STEPS}</ol>'
    f'<div class="home-trust-strip">{trust_html}</div>'
    f'<div class="row"><a class="btn g" href="{wa_link("سروس کی بکنگ")}">واٹس ایپ {PHONE}</a><a class="btn y" href="#fee-calculators">فیس معلوم کریں {ARROW}</a></div></div></section>'
    + REVIEWS + '<!--FAQ-->' + FACILITATOR +
    HOME_GUIDES
)

# Home page terminology (phase 1: home only; roll out to inner pages after approval)
HOME_BODY = HOME_BODY.replace("سرٹیفیکیٹ", "سرٹیفیکیٹ").replace("ملکیت کی منتقلی اور ٹوکن ٹیکس گائیڈ", "ملکیت کی منتقلی اور ٹوکن ٹیکس گائیڈ")

PAGES.append(dict(
    path="/", kind="hub", raw=True, main_class="home home-ur", en_title="Home",
    css=["/assets/home-wide.css", "/assets/home-refinement.css?v=20261229", "/assets/guide-cards.css?v=5", "/assets/hero-lines.css?v=2"], js=["/assets/home-refinement.js?v=third1"],
    title="دستک 90807 | گھر بیٹھے سرکاری دستاویزات، گوجرخان اور پنجاب",
    desc="ڈرائیونگ لائسنس، پولیس کریکٹر سرٹیفیکیٹ، گاڑی کی منتقلی، ٹوکن ٹیکس اور ڈومیسائل میں گھر بیٹھے مدد۔ مریم کی دستک رجسٹرڈ فیسیلیٹیٹر، کوڈ 90807، گوجرخان۔",
    h1="دستک آن لائن ڈاکومنٹ فیسیلیٹیشن", og="/assets/punjab-document-services-online-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    og_alt="دستک آن لائن ڈاکومنٹ فیسیلیٹیشن (رجسٹرڈ فیسیلیٹیٹر کوڈ 90807)، گوجرخان، راولپنڈی اور پنجاب میں گھر بیٹھے سرکاری دستاویزات",
    crumbs=[],
    body=HOME_BODY,
    faqs=[
        ("مریم کی دستک کیسے کام کرتی ہے؟", "مریم کی دستک حکومتِ پنجاب کا اقدام ہے جس کے تحت سرکاری خدمات گھر کی دہلیز پر دی جاتی ہیں۔ دستاویزات اور دستیابی کی تصدیق کے لیے ہماری واٹس ایپ ٹیم سے رابطہ کریں۔ درخواستیں پنجاب کے متعلقہ سرکاری نظام کے ذریعے جمع ہوتی ہیں۔"),
        ("فیسیلیٹیٹر کوڈ 90807 کی تصدیق کیسے کریں؟", "دستاویزات دینے سے پہلے سرکاری دستک پورٹل یا ایپ پر کوڈ 90807 چیک کریں، یا مریم کی دستک کی سرکاری ہیلپ لائن 1202 پر کال کر کے محمد عثمان اور کوڈ 90807 کی تصدیق کریں۔ 1202 سرکاری ہیلپ لائن ہے، ہمارا نمبر نہیں۔"),
        ("کیا یہ سرکاری ویب سائٹ ہے؟", "نہیں۔ یہ مریم کی دستک کے رجسٹرڈ فیسیلیٹیٹر (کوڈ 90807) کی آزاد سروس ہے، کوئی سرکاری ویب سائٹ یا محکمہ نہیں۔ سرکاری پورٹل dastak.punjab.gov.pk ہے۔"),
        ("آپ کن علاقوں میں خدمات دیتے ہیں؟", "گوجرخان، راولپنڈی اور قریبی علاقوں میں پہلے سے وقت طے کر کے گھر پر وزٹ کیا جاتا ہے۔ پورے پنجاب کے لیے آن لائن رہنمائی دستیاب ہے۔ اپنی سروس اور علاقے کے لیے دستیابی کی تصدیق کر لیں۔"),
        ("کیا آپ ڈرائیونگ لائسنس اور گاڑی کی ملکیت کی منتقلی میں مدد کرتے ہیں؟", "جی ہاں۔ ہم ڈرائیونگ لائسنس کی تجدید، ڈپلیکیٹ لائسنس، گاڑی کی رجسٹریشن اور ملکیت کی منتقلی کے لیے دستاویزات کی تیاری اور درخواست میں رہنمائی کرتے ہیں۔ جہاں لازمی ہو وہاں ٹیسٹ اور محکمے کا وزٹ ضروری رہتا ہے۔ یہ دفتر کوئی بائیومیٹرک سروس فراہم نہیں کرتا۔"),
        ("کیا آپ پولیس سرٹیفیکیٹ اور سول دستاویزات میں مدد کرتے ہیں؟", "پولیس کریکٹر سرٹیفیکیٹ، گمشدگی رپورٹ، ڈومیسائل، ای اسٹامپ اور سول رجسٹریشن کے بارے میں پوچھیں۔ شرائط اور کارروائی کا وقت متعلقہ سرکاری محکمے پر منحصر ہے۔"),
        ("کیا آپ ای بز اور فشریز کی درخواستوں میں مدد کرتے ہیں؟", "پنجاب ای بز کاروباری خدمات اور فشریز ای لائسنس کے بارے میں رہنمائی کے لیے رابطہ کریں۔ بکنگ سے پہلے سروس کی شرائط اور دستیابی کی تصدیق کر لیں۔"),
        ("اپلائی کرنے سے پہلے فیس کیسے معلوم کریں؟", "ہمارے پنجاب فیس کیلکولیٹر سے اندازہ لگائیں اور آگے بڑھنے سے پہلے سرکاری فیس اور فیسیلیٹیشن چارجز کی تصدیق کر لیں۔ حتمی فیس اور اہلیت متعلقہ محکمہ طے کرتا ہے۔"),
    ]))

_RS = re.compile(r"Rs\.? ?[\d,]+")
_ROMAN = re.compile(r"\((?=[A-Za-z])[A-Za-z][A-Za-z ,'\-]*\)")


_NUM = re.compile(r"\u200e?\+92-345-5583530|(?<![\d,.A-Za-z@])(?:90807|40805|47850|1202)(?![\d,A-Za-z.]\w)")
_APP = re.compile(r"Doorstep Delivery|Self Service|On Behalf|Facilitator Code|\bSelf\b")


def fix_bidi(doc):
    """Inside <main>: keep numbers, Rs amounts, app labels and Roman-Urdu brackets left-to-right and unbroken."""
    i, j = doc.find("<main"), doc.find("</main>")
    body = doc[i:j]
    skip = []
    k = body.find('<div class="home-review-track"')
    if k != -1:
        skip.append((k, body.find('</div><p class="sub">', k)))
    def text_fix(m):
        if any(a <= m.start() < b for a, b in skip):
            return m.group(0)
        before = body[max(0, m.start() - 40):m.start() + 1]
        t = m.group(0)
        if before.endswith('class="ltr">') or before.endswith('dir="ltr">'):
            return t
        t = _RS.sub(lambda x: f'<span class="ltr">{x.group(0)}</span>', t)
        t = _ROMAN.sub(lambda x: f'<bdi dir="ltr">{x.group(0)}</bdi>', t)
        t = _NUM.sub(lambda x: f'<span class="ltr">{x.group(0).lstrip(chr(0x200e))}</span>', t)
        t = _APP.sub(lambda x: f'<bdi dir="ltr">{x.group(0)}</bdi>', t)
        return t
    body = re.sub(r">[^<>]+<", text_fix, body)
    return doc[:i] + body + doc[j:]


# Phase 2: driving license and police service pages (body comes from the English page).
PHASE2_SERVICES = []
PAGES.append(dict(
    path="/services/renewal-of-learners-driving-license/", kind="service", en_title="Renewal of Learners Driving License",
    title="لرنر پرمٹ کی تجدید پنجاب: آن لائن درخواست | دستک 90807",
    desc="پنجاب بھر میں لرنر پرمٹ کی تجدید رجسٹرڈ فیسیلیٹیٹر کے ذریعے آن لائن کروائیں۔ ڈیجیٹل دستاویز اسی وقت، گوجرخان میں مدد۔ کوڈ 90807۔",
    h1="پنجاب میں لرنر پرمٹ کی تجدید: گھر بیٹھے آن لائن درخواست", og="/assets/driving-license-services-online-punjab-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("لرنر پرمٹ کی تجدید", "/ur/services/renewal-of-learners-driving-license/")], faqs=[]))
PHASE2_SERVICES.append("/services/renewal-of-learners-driving-license/")
PAGES.append(dict(
    path="/services/duplicate-driving-license/", kind="service", en_title="Duplicate Driving License",
    title="ڈپلیکیٹ ڈرائیونگ لائسنس پنجاب: آن لائن درخواست | دستک 90807",
    desc="ڈرائیونگ لائسنس گم یا خراب ہو گیا؟ ڈپلیکیٹ کی درخواست رجسٹرڈ فیسیلیٹیٹر کے ذریعے دیں۔ پورے پنجاب میں آن لائن، گوجرخان میں گھر پر مدد۔ کوڈ 90807۔",
    h1="ڈپلیکیٹ ڈرائیونگ لائسنس", og="/assets/duplicate-driving-license-punjab-online-apply-dastak-90807-og.jpg?v=1", og_alt="پنجاب میں گم ڈرائیونگ لائسنس: ڈپلیکیٹ، مدت ختم ہو تو تجدید، اور آن لائن گمشدگی رپورٹ، دستک 90807 (رجسٹرڈ فیسیلیٹیٹر کوڈ 90807)",
    crumbs=[("خدمات", "/ur/services/"), ("ڈپلیکیٹ ڈرائیونگ لائسنس", "/ur/services/duplicate-driving-license/")], faqs=[]))
PHASE2_SERVICES.append("/services/duplicate-driving-license/")
PAGES.append(dict(
    path="/services/renewal-international-driving-license/", kind="service", en_title="Renewal International Driving License",
    title="انٹرنیشنل ڈرائیونگ پرمٹ (IDP) رینیول پنجاب | دستک 90807",
    desc="انٹرنیشنل ڈرائیونگ پرمٹ (آئی ڈی پی) کی تجدید پنجاب میں رجسٹرڈ فیسیلیٹیٹر کے ذریعے کروائیں۔ پنجاب یا بیرون ملک سے آن لائن درخواست۔ کوڈ 90807۔",
    h1="انٹرنیشنل ڈرائیونگ لائسنس کی تجدید", og="/assets/driving-license-services-online-punjab-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("انٹرنیشنل ڈرائیونگ لائسنس کی تجدید", "/ur/services/renewal-international-driving-license/")], faqs=[]))
PHASE2_SERVICES.append("/services/renewal-international-driving-license/")
PAGES.append(dict(
    path="/services/duplicate-international-driving-license/", kind="service", en_title="Duplicate International Driving License",
    title="ڈپلیکیٹ انٹرنیشنل ڈرائیونگ پرمٹ (IDP) پنجاب | دستک 90807",
    desc="انٹرنیشنل ڈرائیونگ پرمٹ (آئی ڈی پی) گم ہو گیا؟ پنجاب میں ڈپلیکیٹ کی درخواست رجسٹرڈ فیسیلیٹیٹر کے ذریعے آن لائن دیں، پنجاب یا بیرون ملک سے۔ کوڈ 90807۔",
    h1="ڈپلیکیٹ انٹرنیشنل ڈرائیونگ لائسنس", og="/assets/driving-license-services-online-punjab-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("ڈپلیکیٹ انٹرنیشنل ڈرائیونگ لائسنس", "/ur/services/duplicate-international-driving-license/")], faqs=[]))
PHASE2_SERVICES.append("/services/duplicate-international-driving-license/")
PAGES.append(dict(
    path="/services/general-police-verification/", kind="service", en_title="General Police Verification",
    title="جنرل پولیس ویریفکیشن پنجاب: آن لائن درخواست | دستک 90807",
    desc="پاکستان میں نوکری یا داخلے کے لیے پولیس ویریفکیشن چاہیے؟ رجسٹرڈ فیسیلیٹیٹر کے ذریعے آن لائن درخواست دیں، گوجرخان میں گھر پر مدد۔ کوڈ 90807۔",
    h1="جنرل پولیس ویریفکیشن", og="/assets/police-documents-online-punjab-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("جنرل پولیس ویریفکیشن", "/ur/services/general-police-verification/")], faqs=[]))
PHASE2_SERVICES.append("/services/general-police-verification/")
PAGES.append(dict(
    path="/services/tenant-registration/", kind="service", en_title="Tenant Registration",
    title="کرایہ دار رجسٹریشن پنجاب: آن لائن درخواست | دستک 90807",
    desc="پنجاب پولیس میں کرایہ دار کی رجسٹریشن رجسٹرڈ فیسیلیٹیٹر کے ذریعے آن لائن کروائیں۔ مالک اور کرایہ دار کے شناختی کارڈ، کرایہ نامہ۔ کوڈ 90807۔",
    h1="کرایہ دار کی رجسٹریشن، پنجاب: آن لائن درخواست میں مدد", og="/assets/police-documents-online-punjab-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("کرایہ دار کی رجسٹریشن", "/ur/services/tenant-registration/")], faqs=[]))
PHASE2_SERVICES.append("/services/tenant-registration/")
PAGES.append(dict(
    path="/services/loss-report/", kind="service", en_title="Loss Report",
    title="گمشدگی رپورٹ پنجاب: آن لائن درخواست | دستک 90807",
    desc="پنجاب میں پولیس گمشدگی رپورٹ رجسٹرڈ فیسیلیٹیٹر کے ذریعے آن لائن درج کروائیں۔ شناختی کارڈ، دستاویزات یا گاڑی کی گمشدگی پر مدد۔ کوڈ 90807۔",
    h1="پنجاب پولیس گمشدگی رپورٹ: آن لائن درخواست میں مدد", og="/assets/police-documents-online-punjab-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("گمشدگی کی رپورٹ", "/ur/services/loss-report/")], faqs=[]))
PHASE2_SERVICES.append("/services/loss-report/")
PAGES.append(dict(
    path="/services/crime-report/", kind="service", en_title="Crime Report",
    title="جرم کی رپورٹ پنجاب: آن لائن درخواست | دستک 90807",
    desc="پنجاب میں جرم کی رپورٹ رجسٹرڈ فیسیلیٹیٹر کے ذریعے درج کروائیں۔ صرف شناختی کارڈ چاہیے، کام موقع پر مکمل، پنجاب بھر سے آن لائن۔ کوڈ 90807۔",
    h1="جرم کی رپورٹ، پنجاب: فیسیلیٹیٹر کے ساتھ آن لائن درخواست", og="/assets/police-documents-online-punjab-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("جرم کی رپورٹ", "/ur/services/crime-report/")], faqs=[]))
PHASE2_SERVICES.append("/services/crime-report/")
PAGES.append(dict(
    path="/services/copy-of-fir/", kind="service", en_title="Copy of FIR",
    title="ایف آئی آر کاپی پنجاب: آن لائن مدد | دستک 90807",
    desc="پنجاب میں ایف آئی آر کی کاپی رجسٹرڈ فیسیلیٹیٹر کے ذریعے آن لائن حاصل کریں۔ دستاویزات، طریقہ اور واٹس ایپ پر مدد، پنجاب بھر سے۔ کوڈ 90807۔",
    h1="ایف آئی آر کی کاپی، پنجاب: فیسیلیٹیٹر کے ساتھ آن لائن درخواست", og="/assets/police-documents-online-punjab-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("ایف آئی آر کی کاپی", "/ur/services/copy-of-fir/")], faqs=[]))
PHASE2_SERVICES.append("/services/copy-of-fir/")
PAGES.append(dict(
    path="/services/traffic-challan/", kind="service", en_title="Traffic Challan",
    title="ٹریفک چالان پنجاب: PSID اور ادائیگی | دستک 90807",
    desc="پنجاب کا ٹریفک چالان رجسٹرڈ فیسیلیٹیٹر کے ذریعے چیک، ٹریک اور ادا کریں۔ شناختی کارڈ یا گاڑی کی تفصیل کافی، PSID آپ کے لیے بنتا ہے۔ کوڈ 90807۔",
    h1="ٹریفک چالان، پنجاب: چیک، ٹریک اور PSID سے ادائیگی", og="/assets/police-documents-online-punjab-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("ٹریفک چالان", "/ur/services/traffic-challan/")], faqs=[]))
PHASE2_SERVICES.append("/services/traffic-challan/")
PAGES.append(dict(
    path="/services/safe-city-challan/", kind="service", en_title="Safe City Challan",
    title="سیف سٹی چالان پنجاب: PSID اور ادائیگی | دستک 90807",
    desc="پنجاب کا سیف سٹی چالان رجسٹرڈ فیسیلیٹیٹر کے ذریعے چیک، ٹریک اور ادا کریں۔ گاڑی کا نمبر یا شناختی کارڈ کافی، PSID آپ کے لیے بنتا ہے۔ کوڈ 90807۔",
    h1="سیف سٹی چالان، پنجاب: چیک، ٹریک اور PSID سے ادائیگی", og="/assets/police-documents-online-punjab-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("سیف سٹی چالان", "/ur/services/safe-city-challan/")], faqs=[]))
PHASE2_SERVICES.append("/services/safe-city-challan/")

# Phase 3: vehicle, domicile, e-stamp and civil service pages.
PAGES.append(dict(
    path="/services/motor-vehicle-registration/", kind="service", en_title="Motor Vehicle Registration",
    title="نئی گاڑی کی رجسٹریشن گوجرخان، راولپنڈی | دستک 90807",
    desc="گوجرخان اور راولپنڈی میں نئی گاڑی یا موٹر سائیکل کی رجسٹریشن کروائیں۔ دستاویزات، طریقہ اور فیس کا اندازہ۔ کارڈ کورئیر سے۔ کوڈ 90807۔",
    h1="گوجرخان اور راولپنڈی میں نئی گاڑی اور بائیک رجسٹریشن", og="/assets/vehicle-services-online-punjab-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("نئی گاڑی کی رجسٹریشن", "/ur/services/motor-vehicle-registration/")], faqs=[]))
PHASE2_SERVICES.append("/services/motor-vehicle-registration/")
PAGES.append(dict(
    path="/services/duplicate-domicile/", kind="service", en_title="Duplicate Domicile",
    title="ڈپلیکیٹ ڈومیسائل گوجرخان اور راولپنڈی | دستک 90807",
    desc="ڈومیسائل گم ہو گیا؟ گوجرخان یا راولپنڈی میں ڈپلیکیٹ رجسٹرڈ فیسیلیٹیٹر کے ذریعے بنوائیں۔ دستاویزات، طریقہ اور واٹس ایپ پر مدد۔ کوڈ 90807۔",
    h1="گوجرخان اور راولپنڈی میں ڈپلیکیٹ ڈومیسائل سرٹیفیکیٹ", og="/assets/domicile-civil-certificates-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("ڈپلیکیٹ ڈومیسائل", "/ur/services/duplicate-domicile/")], faqs=[]))
PHASE2_SERVICES.append("/services/duplicate-domicile/")
PAGES.append(dict(
    path="/services/modification-domicile/", kind="service", en_title="Modification Domicile",
    title="ڈومیسائل میں ترمیم گوجرخان، راولپنڈی | دستک 90807",
    desc="گوجرخان یا راولپنڈی میں ڈومیسائل کی درستگی یا ترمیم رجسٹرڈ فیسیلیٹیٹر کے ذریعے کروائیں۔ دستاویزات، طریقہ اور واٹس ایپ پر مدد۔ کوڈ 90807۔",
    h1="گوجرخان اور راولپنڈی میں ڈومیسائل سرٹیفیکیٹ میں ترمیم", og="/assets/domicile-civil-certificates-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("ڈومیسائل میں ترمیم", "/ur/services/modification-domicile/")], faqs=[]))
PHASE2_SERVICES.append("/services/modification-domicile/")
PAGES.append(dict(
    path="/services/noc-for-domicile-transfer/", kind="service", en_title="NOC for Domicile Transfer",
    title="ڈومیسائل منتقلی کا NOC، گوجرخان | دستک 90807",
    desc="دوسرے ضلع جا رہے ہیں؟ گوجرخان میں ڈومیسائل منتقلی کا NOC رجسٹرڈ فیسیلیٹیٹر کے ذریعے لیں۔ دستاویزات، طریقہ اور واٹس ایپ مدد۔ کوڈ 90807۔",
    h1="گوجرخان میں ڈومیسائل منتقلی کا NOC: درخواست میں مدد", og="/assets/domicile-civil-certificates-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("ڈومیسائل کی منتقلی کا NOC", "/ur/services/noc-for-domicile-transfer/")], faqs=[]))
PHASE2_SERVICES.append("/services/noc-for-domicile-transfer/")
PAGES.append(dict(
    path="/services/e-stamping/", kind="service", en_title="E-Stamping",
    title="ای اسٹامپ پیپر پنجاب: آن لائن درخواست | دستک 90807",
    desc="پنجاب میں ای اسٹامپ پیپر رجسٹرڈ فیسیلیٹیٹر کے ذریعے حاصل کریں۔ صرف شناختی کارڈ، ادائیگی PSID سے، بینک آف پنجاب سے لے کر آپ تک۔ کوڈ 90807۔",
    h1="ای اسٹامپ پیپر، پنجاب: فیسیلیٹیٹر کے ساتھ آن لائن درخواست", og="/assets/domicile-civil-certificates-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("ای اسٹامپ پیپر", "/ur/services/e-stamping/")], faqs=[]))
PHASE2_SERVICES.append("/services/e-stamping/")
PAGES.append(dict(
    path="/services/birth-certificate/", kind="service", en_title="Birth Certificate",
    title="پیدائش سرٹیفیکیٹ گوجرخان: آن لائن درخواست | دستک 90807",
    desc="گوجرخان میں پیدائش سرٹیفیکیٹ رجسٹرڈ فیسیلیٹیٹر کے ذریعے بنوائیں۔ دستاویزات کی فہرست، طریقہ اور واٹس ایپ پر گھر پر مدد۔ کوڈ 90807۔",
    h1="گوجرخان میں پیدائش سرٹیفیکیٹ: آن لائن درخواست میں مدد", og="/assets/domicile-civil-certificates-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("پیدائش سرٹیفیکیٹ", "/ur/services/birth-certificate/")], faqs=[]))
PHASE2_SERVICES.append("/services/birth-certificate/")
PAGES.append(dict(
    path="/services/death-certificate/", kind="service", en_title="Death Certificate",
    title="وفات سرٹیفیکیٹ گوجرخان: آن لائن درخواست | دستک 90807",
    desc="گوجرخان میں وفات سرٹیفیکیٹ رجسٹرڈ فیسیلیٹیٹر کے ذریعے بنوائیں۔ دستاویزات کی فہرست، طریقہ اور واٹس ایپ پر گھر پر مدد۔ کوڈ 90807۔",
    h1="گوجرخان میں وفات سرٹیفیکیٹ: آن لائن درخواست میں مدد", og="/assets/domicile-civil-certificates-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("وفات سرٹیفیکیٹ", "/ur/services/death-certificate/")], faqs=[]))
PHASE2_SERVICES.append("/services/death-certificate/")
PAGES.append(dict(
    path="/services/marriage-certificate/", kind="service", en_title="Marriage Certificate",
    title="میرج سرٹیفیکیٹ گوجرخان: آن لائن درخواست | دستک 90807",
    desc="گوجرخان میں میرج سرٹیفیکیٹ رجسٹرڈ فیسیلیٹیٹر کے ذریعے بنوائیں۔ نکاح نامے پر مبنی دستاویزات کی فہرست اور واٹس ایپ پر مدد۔ کوڈ 90807۔",
    h1="گوجرخان میں میرج سرٹیفیکیٹ: آن لائن درخواست میں مدد", og="/assets/domicile-civil-certificates-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("نکاح (میرج) سرٹیفیکیٹ", "/ur/services/marriage-certificate/")], faqs=[]))
PHASE2_SERVICES.append("/services/marriage-certificate/")
PAGES.append(dict(
    path="/services/divorce-certificate/", kind="service", en_title="Divorce Certificate",
    title="طلاق سرٹیفیکیٹ گوجرخان: آن لائن درخواست | دستک 90807",
    desc="گوجرخان میں طلاق سرٹیفیکیٹ رجسٹرڈ فیسیلیٹیٹر کے ذریعے بنوائیں۔ دستاویزات، یونین کونسل نوٹس کا طریقہ اور واٹس ایپ پر مدد۔ کوڈ 90807۔",
    h1="گوجرخان میں طلاق سرٹیفیکیٹ: آن لائن درخواست میں مدد", og="/assets/domicile-civil-certificates-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("طلاق سرٹیفیکیٹ", "/ur/services/divorce-certificate/")], faqs=[]))
PHASE2_SERVICES.append("/services/divorce-certificate/")
PAGES.append(dict(
    path="/services/general-inquiry-and-guide/", kind="service", en_title="General Inquiry and Guide",
    title="مریم کی دستک: رہنمائی اور انکوائری | دستک 90807",
    desc="مریم کی دستک کیسے کام کرتی ہے اور دستک ایپ کیسے استعمال کریں۔ گوجرخان اور پنجاب میں رجسٹرڈ فیسیلیٹیٹر سے رہنمائی لیں۔ کوڈ 90807۔",
    h1="مریم کی دستک: رہنمائی اور عام معلومات میں مدد", og="/assets/punjab-services-and-guidance-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("مریم کی دستک: رہنمائی اور عام معلومات", "/ur/services/general-inquiry-and-guide/")], faqs=[]))
PHASE2_SERVICES.append("/services/general-inquiry-and-guide/")
PAGES.append(dict(
    path="/services/other-punjab-dastak-services/", kind="service", en_title="Other Punjab Dastak Services",
    title="دیگر دستک خدمات پنجاب: پہلے مجھ سے پوچھیں | دستک 90807",
    desc="کیا آپ کی پنجاب کی سروس فہرست میں نہیں؟ واٹس ایپ پر سروس کا صحیح نام اور ضلع بھیجیں، میں بتا دوں گا کہ مدد کر سکتا ہوں یا نہیں۔ کوڈ 90807۔",
    h1="پنجاب کی دیگر دستک خدمات: بکنگ سے پہلے پوچھیں", og="/assets/punjab-services-and-guidance-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("پنجاب دستک کی دیگر خدمات", "/ur/services/other-punjab-dastak-services/")], faqs=[]))
PHASE2_SERVICES.append("/services/other-punjab-dastak-services/")
PAGES.append(dict(
    path="/services/fisheries-e-license/", kind="service", en_title="Fishing License (Fisheries E-License)", areas=("Punjab",),
    title="فشنگ لائسنس پنجاب آن لائن: درخواست میں مدد | دستک 90807",
    desc="پنجاب میں فشنگ لائسنس: پہلے واٹس ایپ پر پیغام کریں، ہم کیس جمع کرتے ہیں اور ای لائسنس PDF بھیجتے ہیں۔ پورٹل پر لاگ ان کی ضرورت نہیں۔ کوڈ 90807۔",
    h1="پنجاب میں فشنگ لائسنس: آن لائن درخواست (ای لائسنس)", og="/assets/fishing-license-punjab-online-dastak-90807-og.jpg?v=1", og_alt='پنجاب کی نہر کے کنارے چھڑی سے مچھلی پکڑتا شخص اور واٹس ایپ چیٹ والا فون: پنجاب میں فشنگ لائسنس گائیڈ، دستک آن لائن ڈاکومنٹ فیسیلیٹیشن (رجسٹرڈ فیسیلیٹیٹر کوڈ 90807)، پنجاب، پاکستان', css=["/assets/guide-extras.css?v=6"],
    crumbs=[("خدمات", "/ur/services/"), ("فشنگ لائسنس (فشریز ای لائسنس)", "/ur/services/fisheries-e-license/")], faqs=[]))
PHASE2_SERVICES.append("/services/fisheries-e-license/")
PAGES.append(dict(
    path="/services/wildlife-shooting-license/", kind="service", en_title="Wildlife Shooting License", areas=("Punjab",),
    title="شکار کا لائسنس پنجاب: وائلڈ لائف شوٹنگ لائسنس | دستک 90807",
    desc="پنجاب میں شکار (شوٹنگ) لائسنس: پہلے واٹس ایپ پر پیغام کریں۔ ہم کیس جمع کرتے ہیں اور لائسنس PDF بھیجتے ہیں۔ کوڈ 90807۔",
    h1="پنجاب میں شکار کا لائسنس: آن لائن درخواست (شوٹنگ لائسنس)", og="/assets/hunting-license-punjab-online-dastak-90807-og.jpg?v=1", og_alt='صبح کے وقت پنجاب کی دلدلی زمین کا راستہ، فون اور دستاویزات کا فولڈر: پنجاب میں شکار کے لائسنس کی گائیڈ، دستک آن لائن ڈاکومنٹ فیسیلیٹیشن (رجسٹرڈ فیسیلیٹیٹر کوڈ 90807)، پنجاب، پاکستان', css=["/assets/guide-extras.css?v=6"],
    crumbs=[("خدمات", "/ur/services/"), ("وائلڈ لائف شوٹنگ لائسنس", "/ur/services/wildlife-shooting-license/")], faqs=[]))
PHASE2_SERVICES.append("/services/wildlife-shooting-license/")
PAGES.append(dict(
    path="/services/wildlife-hunting-permit/", kind="service", en_title="Hunting Permit", areas=("Punjab",),
    title="شکار کا پرمٹ پنجاب آن لائن: تیتر، بٹیر | دستک 90807",
    desc="پنجاب میں شکار کے پرمٹ: تیتر، آبی پرندے، بٹیر، خرگوش، مور اور فیزنٹ۔ پہلے واٹس ایپ پر پیغام کریں، ہم کیس جمع کرتے ہیں۔ کوڈ 90807۔",
    h1="پنجاب شکار کا پرمٹ: تیتر، آبی پرندے، بٹیر", og="/assets/punjab-hunting-permits-online-dastak-90807-og.jpg?v=1", og_alt='پنجاب کے کھیتوں کا راستہ، فون اور چیک لسٹ: شکار کے پرمٹ کی گائیڈ، دستک آن لائن ڈاکومنٹ فیسیلیٹیشن (رجسٹرڈ فیسیلیٹیٹر کوڈ 90807)، پنجاب، پاکستان', css=["/assets/guide-extras.css?v=6"],
    crumbs=[("خدمات", "/ur/services/"), ("شکار کا پرمٹ", "/ur/services/wildlife-hunting-permit/")], faqs=[]))
PHASE2_SERVICES.append("/services/wildlife-hunting-permit/")
PAGES.append(dict(
    path="/services/ebiz-punjab-services/", kind="service", en_title="eBiz Punjab Services", areas=("Gujar Khan",),
    title="eBiz پنجاب سروسز گوجرخان میں | دستک 90807",
    desc="گوجرخان میں رجسٹرڈ فیسیلیٹیٹر کے ذریعے eBiz پنجاب سروسز کی درخواست دیں۔ دستک پر بکنگ کریں، ہم آپ کی eBiz درخواست درج اور جمع کراتے ہیں۔ کوڈ 90807۔",
    h1="گوجرخان میں eBiz پنجاب سروسز: دستک کے ذریعے درخواست کیسے دیں", og="/assets/punjab-services-and-guidance-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("خدمات", "/ur/services/"), ("eBiz پنجاب سروسز", "/ur/services/ebiz-punjab-services/")], faqs=[]))
PHASE2_SERVICES.append("/services/ebiz-punjab-services/")

# Phase 4: guides and content pages (body comes from the English page).
PHASE4_PAGES = []
PAGES.append(dict(
    path="/guides/punjab-token-tax-payment-and-penalty/", kind="guide", en_title="Punjab Token Tax 2026",
    title="پنجاب ٹوکن ٹیکس 2026: 30 نومبر گزر گیا، اب کیا کریں؟",
    desc="خبروں میں بتائی گئی 30 نومبر 2026 کی تاریخ گزر چکی ہے۔ سرکاری سسٹم میں اپنے واجبات اور جرمانہ چیک کریں، پھر PSID سے ادائیگی کریں۔",
    h1="پنجاب ٹوکن ٹیکس 2026: آخری تاریخ، جرمانہ اور ادائیگی", og="/assets/punjab-token-tax-guide-dastak-90807-og.jpg?v=2",
    date="2026-12-17", published="2026-11-24",
    og_alt="گاڑی کے ساتھ کھڑا شہری موبائل پر پنجاب ٹوکن ٹیکس چیک کر رہا ہے، دستک آن لائن ڈاکومنٹ فیسیلیٹیشن (رجسٹرڈ فیسیلیٹیٹر کوڈ 90807) کا بینر، گوجرخان، راولپنڈی، پنجاب",
    crumbs=[('رہنمائی', '/ur/guides/'), ('پنجاب ٹوکن ٹیکس 2026: آخری تاریخ، جرمانہ اور ادائیگی', '/ur/guides/punjab-token-tax-payment-and-penalty/')], faqs=[]))
PHASE4_PAGES.append("/guides/punjab-token-tax-payment-and-penalty/")
import sys as _sys2; _sys2.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ur_domicile_gujar_khan import build as _dom_build
PAGES.append(_dom_build(globals()))
PAGES.append(dict(
    path="/citizen-tools/", kind="page", en_title="Citizen Tools",
    title="پنجاب سرکاری پورٹلز: لائسنس، گاڑی، ای چالان | دستک 90807",
    desc="پنجاب کے سرکاری پورٹلز کے لنکس: DLIMS پر لائسنس ٹریک کریں، MTMIS پر گاڑی، ای چالان، پولیس، ڈومیسائل اور ای اسٹامپ کی تصدیق کریں۔ آزاد لنکس صفحہ۔",
    h1="پنجاب حکومت کے پورٹلز ایک جگہ", og="/assets/punjab-document-services-online-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[('پنجاب حکومت کے پورٹلز ایک جگہ', '/ur/citizen-tools/')], faqs=[]))
PHASE4_PAGES.append("/citizen-tools/")
PAGES.append(dict(
    path="/document-checklist/", kind="page", en_title="Document Checklist",
    title="پنجاب دستاویزات کی چیک لسٹ: لائسنس، پولیس | دستک 90807",
    desc="پنجاب کی مفت دستاویزی چیک لسٹ۔ اپنی سروس چنیں، موجود دستاویزات پر نشان لگائیں اور فہرست واٹس ایپ پر بھیجیں۔ گوجرخان، راولپنڈی اور پنجاب کے لیے۔",
    h1="پنجاب کی خدمات کے لیے دستاویزات کی چیک لسٹ", og="/assets/punjab-document-services-online-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[('پنجاب کی خدمات کے لیے دستاویزات کی چیک لسٹ', '/ur/document-checklist/')], faqs=[]))
PHASE4_PAGES.append("/document-checklist/")
PAGES.append(dict(
    path="/downloads/", kind="page", en_title="Downloads",
    title="پنجاب درخواست فارمز PDF: فارم F، ڈومیسائل | دستک 90807",
    desc="پنجاب کے درخواست فارمز PDF میں ڈاؤن لوڈ کریں: گاڑی رجسٹریشن فارم F، ڈرائیونگ لائسنس میڈیکل، ڈومیسائل اور سول ریکارڈ فارمز۔ ہر فارم کا ذریعہ درج۔",
    h1="پنجاب کے درخواست فارمز (PDF)", og="/assets/punjab-document-services-online-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[('پنجاب کے درخواست فارمز (PDF)', '/ur/downloads/')], faqs=[]))
PHASE4_PAGES.append("/downloads/")
PAGES.append(dict(
    path="/how-it-works/", kind="page", en_title="How it works",
    title="مریم کی دستک ڈور سٹیپ سروس بک کریں | کوڈ 90807",
    desc="کوڈ 90807 کے ساتھ دستک ڈور سٹیپ سروس کیسے بک کریں: Doorstep Delivery چنیں، درخواست مکمل کریں، PSID سے ادائیگی کریں اور اپنی دستاویز ٹریک کریں۔",
    h1="طریقہ کار", og="/assets/punjab-document-services-online-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[('طریقہ کار', '/ur/how-it-works/')], faqs=[]))
PHASE4_PAGES.append("/how-it-works/")
PAGES.append(dict(
    path="/reviews/", kind="page", en_title="Reviews",
    title="دستک 90807 ریویوز | گوجرخان فیسیلیٹیٹر",
    desc="دستک 90807 کے اصل گوگل ریویوز پڑھیں، گوجرخان میں محمد عثمان کی مریم کی دستک رجسٹرڈ فیسیلیٹیٹر سروس۔ 115 گوگل ریویوز میں ریٹنگ 4.9۔",
    h1="کسٹمر ریویوز", og="/assets/punjab-document-services-online-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[('کسٹمر ریویوز', '/ur/reviews/')], faqs=[]))
PHASE4_PAGES.append("/reviews/")

# Phase 5: about, FAQs and legal pages (body comes from the English page).
PHASE5_PAGES = []
PAGES.append(dict(
    path="/about/", kind="page", en_title="About",
    title="ہمارے بارے میں: محمد عثمان، کوڈ 90807 | دستک 90807",
    desc="محمد عثمان، مریم کی دستک کے رجسٹرڈ فیسیلیٹیٹر (کوڈ 90807)، گوجرخان۔ 800 سے زیادہ خدمات مکمل، گوگل پر بہترین ریٹنگ، بیرونِ ملک پاکستانیوں کے لیے آن لائن مدد۔",
    h1="محمد عثمان، گوجرخان میں آپ کے مریم کی دستک فیسیلیٹیٹر", og="/assets/punjab-document-services-online-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("محمد عثمان، گوجرخان میں آپ کے مریم کی دستک فیسیلیٹیٹر", "/ur/about/")], faqs=[]))
PHASE5_PAGES.append("/about/")
PAGES.append(dict(
    path="/faqs/", kind="page", en_title="FAQs",
    title="پنجاب دستاویزی خدمات کے سوالات | دستک 90807",
    desc="ڈرائیونگ لائسنس، گاڑی، پولیس، ڈومیسائل اور سول دستاویزات کی بکنگ، فیس اور ادائیگی کے بارے میں عام سوالات کے جواب، اور فیسیلیٹیٹر کوڈ 90807 کی تصدیق۔",
    h1="عام سوالات", og="/assets/punjab-document-services-online-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("عام سوالات", "/ur/faqs/")], faqs=[]))
PHASE5_PAGES.append("/faqs/")
PAGES.append(dict(
    path="/disclaimer/", kind="page", en_title="Disclaimer",
    title="ڈسکلیمر | دستک 90807",
    desc="دستک 90807 ایک آزاد رجسٹرڈ سٹیزن فیسیلیٹیٹر (کوڈ 90807) ہے، کوئی سرکاری محکمہ یا سرکاری پورٹل نہیں۔ فیس کے اندازے اور گائیڈز صرف رہنمائی ہیں۔",
    h1="ڈسکلیمر", og="/assets/punjab-document-services-online-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("ڈسکلیمر", "/ur/disclaimer/")], faqs=[], date="2026-11-29"))
PHASE5_PAGES.append("/disclaimer/")
PAGES.append(dict(
    path="/privacy/", kind="page", en_title="Privacy Policy",
    title="پرائیویسی پالیسی | دستک 90807",
    desc="دستک 90807 آپ کی دستاویزات اور رابطے کی معلومات کیسے استعمال کرتا ہے، انہیں کب تک رکھتا ہے، اور یہ ویب سائٹ کون سے اینالیٹکس ٹولز اور کوکیز استعمال کرتی ہے۔",
    h1="پرائیویسی پالیسی", og="/assets/punjab-document-services-online-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("پرائیویسی پالیسی", "/ur/privacy/")], faqs=[], date="2027-01-02"))
PHASE5_PAGES.append("/privacy/")
PAGES.append(dict(
    path="/terms/", kind="page", en_title="Terms & Conditions",
    title="شرائط و ضوابط | دستک 90807",
    desc="دستک 90807 کی شرائط و ضوابط: بکنگ کا طریقہ، PSID کے ذریعے فیس کی ادائیگی، رقم کی واپسی اور منسوخی، پراسیسنگ کا وقت اور آپ کی ذمہ داری۔",
    h1="شرائط و ضوابط", og="/assets/punjab-document-services-online-gujar-khan-rawalpindi-dastak-90807-og.jpg?v=1",
    crumbs=[("شرائط و ضوابط", "/ur/terms/")], faqs=[], date="2026-11-29"))
PHASE5_PAGES.append("/terms/")

# ---- International Driving Permit renewal + duplicate guide (Urdu) ----
_IDP_SLUG = "international-driving-permit-renewal-duplicate-punjab"
_IDP_HERO_ALT = "ہوائی اڈے پر پاسپورٹ اور انٹرنیشنل ڈرائیونگ پرمٹ تھامے پاکستانی شخص، پنجاب میں آئی ڈی پی کی تجدید اور ڈپلیکیٹ گائیڈ، دستک آن لائن ڈاکومنٹ فیسیلیٹیشن (رجسٹرڈ فیسیلیٹیٹر کوڈ 90807)"
_IDP_INFO = '<figure class="guide-info"><img src="/assets/international-driving-permit-which-service-dastak-90807.webp" width="1080" height="1350" loading="lazy" decoding="async" alt="چارٹ: پنجاب میں انٹرنیشنل ڈرائیونگ پرمٹ کی کون سی سروس چاہیے: تجدید، ڈپلیکیٹ، یا نئے اور پانچ سال سے پرانے پرمٹ کے لیے دفتر کا وزٹ"></figure>'
_IDP_SEC = [
    ("تجدید یا ڈپلیکیٹ: آپ کو انٹرنیشنل ڈرائیونگ پرمٹ کی کون سی سروس چاہیے؟",
     '<p>انٹرنیشنل ڈرائیونگ پرمٹ ختم ہونے والا ہو یا ختم ہو چکا ہو اور آپ کا پنجاب ڈرائیونگ لائسنس درست ہو تو پرمٹ کی تجدید کروائیں۔ پرمٹ گم، یا خراب ہو کر ناقابلِ پڑھائی ہو جائے تو ڈپلیکیٹ لیں۔ پہلی بار بننے والا پرمٹ نئی درخواست ہے، جس کے لیے دفتر جانا پڑتا ہے اور وہ آن لائن نہیں بن سکتا۔</p>'
     '<p>صحیح سروس اس پر منحصر ہے کہ آپ کے پرمٹ کے ساتھ کیا ہوا اور آپ کا ڈرائیونگ لائسنس کس حالت میں ہے۔ کاغذات جمع کرنے سے پہلے نیچے دی گئی جدول سے اپنا کیس دیکھیں۔</p>'
     '<div class="guide-table-wrap"><table class="guide-table"><thead><tr><th scope="col">آپ کی صورتحال</th><th scope="col">آپ کو کیا چاہیے</th><th scope="col">دستک کے ساتھ آن لائن؟</th></tr></thead><tbody>'
     '<tr><td><strong>پرمٹ ختم ہونے والا یا ختم (5 سال سے کم)، لائسنس درست</strong></td><td>پرمٹ کی تجدید</td><td>جی ہاں</td></tr>'
     '<tr><td><strong>پرمٹ گم، یا خراب ہو کر ناقابلِ پڑھائی</strong></td><td>گمشدگی رپورٹ کے ساتھ ڈپلیکیٹ پرمٹ</td><td>جی ہاں</td></tr>'
     '<tr><td><strong>پرمٹ کو ختم ہوئے 5 سال یا اس سے زیادہ</strong></td><td>لائسنسنگ دفتر جانا</td><td>نہیں</td></tr>'
     '<tr><td><strong>ڈرائیونگ لائسنس ختم ہو چکا</strong></td><td>پہلے لائسنس کی تجدید</td><td>جی ہاں، لائسنس کی تجدید</td></tr>'
     '<tr><td><strong>پہلے کبھی پرمٹ نہیں بنوایا</strong></td><td>نیا پرمٹ بالمشافہ</td><td>نہیں</td></tr>'
     '</tbody></table></div>'
     '<p>پنجاب کا انٹرنیشنل ڈرائیونگ پرمٹ صرف پنجاب ڈرائیونگ لائسنس رکھنے والوں کو ملتا ہے۔ پنجاب سے باہر کا جاری کردہ لائسنس اس کے لیے استعمال نہیں ہو سکتا۔</p>' + _IDP_INFO),
    ("انٹرنیشنل ڈرائیونگ پرمٹ کی تجدید کے لیے ضروری دستاویزات",
     '<p>پنجاب میں انٹرنیشنل ڈرائیونگ پرمٹ کی تجدید کے لیے آپ کا شناختی کارڈ، درست ڈرائیونگ لائسنس، کم از کم چھ ماہ کی مدت والا پاسپورٹ مع ویزا اور سفید پس منظر میں براہِ راست کھینچی ہوئی تصویر چاہیے۔ اگر آپ کی عمر 50 سال یا اس سے زیادہ ہے یا لائسنس کمرشل ہے تو میڈیکل سرٹیفیکیٹ لازمی ہے، اور گمشدگی رپورٹ صرف لائسنس گم ہونے پر۔</p>'
     '<p>اصل کاغذات تیار رکھیں اور ہر ایک کی صاف تصویر لیں۔ ہم سے رابطہ کرنے سے پہلے یہ چیزیں تیار کر لیں:</p>'
     '<ul><li><b>شناختی کارڈ:</b> آپ کا اپنا اصل کارڈ، آگے اور پیچھے۔</li><li><b>درست ڈرائیونگ لائسنس:</b> لائسنسنگ اتھارٹی کا جاری کردہ پنجاب لائسنس، آگے اور پیچھے۔</li><li><b>پاسپورٹ:</b> کم از کم چھ ماہ کی مدت باقی ہو، ویزا کے ساتھ۔</li><li><b>تصویر:</b> سادہ سفید پس منظر میں براہِ راست کھینچی ہوئی، سر اور اوپری کندھے۔</li><li><b>میڈیکل سرٹیفیکیٹ:</b> اس صورت میں جب آپ کی عمر 50 سال یا اس سے زیادہ ہو یا لائسنس کمرشل ہو۔</li><li><b>گمشدگی رپورٹ:</b> صرف اس صورت میں جب آپ کا اصل ڈرائیونگ لائسنس گم ہو۔</li></ul>'
     '<p>فہرست بدل سکتی ہے، اس لیے ہم درخواست جمع کرنے سے پہلے واٹس ایپ پر سرکاری دستک پورٹل کے مطابق اس کی تصدیق کرتے ہیں۔</p>'),
    ("کیا لائسنس ختم ہو چکا ہو تو آئی ڈی پی کی تجدید ہو سکتی ہے؟",
     '<p>نہیں۔ انٹرنیشنل ڈرائیونگ پرمٹ کی تجدید کے لیے درست ڈرائیونگ لائسنس ضروری ہے، اس لیے ختم شدہ لائسنس کی پہلے تجدید کروائیں اور پھر پرمٹ کی تجدید کی درخواست دیں۔ لائسنس گم بھی ہو اور ختم بھی، تو گمشدگی رپورٹ کے ساتھ تجدید ہوتی ہے، ڈپلیکیٹ درست سروس نہیں۔</p>'
     '<p>آئی ڈی پی آپ کے پنجاب ڈرائیونگ لائسنس سے جڑا ہوتا ہے، اس لیے لائسنس کی مدت ختم ہو تو پرمٹ کی تجدید نہیں ہو سکتی۔ ترتیب یاد رکھیں: پہلے لائسنس، پھر پرمٹ۔</p>'
     '<ul><li><b>لائسنس کو ختم ہوئے 5 سال سے کم:</b> آن لائن تجدید کروائیں، بیرون ملک سے بھی۔ ہماری <a href="/ur/guides/punjab-driving-license-renewal-from-abroad/">بیرون ملک سے لائسنس کی تجدید کی گائیڈ</a> دیکھیں۔</li><li><b>لائسنس گم اور ختم:</b> <a href="/ur/services/loss-report/">گمشدگی رپورٹ</a> کے ساتھ <a href="/ur/services/renewal-of-regular-license/">لائسنس کی تجدید</a> کی درخواست دیں، پھر آئی ڈی پی کی تجدید کروائیں۔</li><li><b>لائسنس کو ختم ہوئے 5 سال یا اس سے زیادہ:</b> بیرون ملک سے تجدید نہیں ہو سکتی۔ لائسنس ہولڈر کو پنجاب کے لائسنسنگ سینٹر جانا ہو گا۔</li></ul>'),
    ("بیرون ملک سے انٹرنیشنل ڈرائیونگ پرمٹ کی تجدید کیسے کروائیں؟",
     '<p>بیرون ملک سے انٹرنیشنل ڈرائیونگ پرمٹ کی تجدید کے لیے دستک ایپ یا واٹس ایپ پر سروس بُک کریں، اپنے کاغذات بھیجیں اور PSID ادا کریں۔ ہم آپ کی درخواست آن لائن بلا تاخیر جمع کراتے ہیں اور اسٹیٹس بتاتے رہتے ہیں۔ تجدید شدہ پرمٹ کوریئر سے پاکستان میں آپ کے خاندان کے پتے پر آتا ہے۔</p>'
     '<p>آپ کو سفر کی ضرورت نہیں۔ پاکستان میں آپ کے خاندان کا کوئی فرد پرمٹ وصول کر لیتا ہے۔</p>'
     '<ol><li><b>لائسنس چیک کریں:</b> تصدیق کریں کہ آپ کا پنجاب ڈرائیونگ لائسنس درست ہے۔</li><li><b>فیس کا اندازہ لگائیں:</b> <a href="/ur/calculators/tools/punjab-driving-license-fee-calculator">پنجاب ڈرائیونگ لائسنس فیس کیلکولیٹر</a> استعمال کریں۔</li><li><b>سروس بُک کریں:</b> سرکاری دستک ایپ میں Doorstep Delivery چنیں، Self یا On Behalf منتخب کریں اور ہمارا فیسیلیٹیٹر کوڈ لکھیں، یا سرکاری دستک ہیلپ لائن <span class="ltr">1202</span> پر کال کریں، یا ہمیں واٹس ایپ کریں۔</li><li><b>کاغذات بھیجیں:</b> صاف تصویریں واٹس ایپ پر بھیجیں تاکہ ہم انہیں دیکھ لیں۔</li><li><b>PSID ادا کریں:</b> سسٹم سرکاری فیس کے لیے PSID بناتا ہے، جسے آپ کسی بھی بینکنگ ایپ یا موبائل والٹ سے ادا کر سکتے ہیں۔</li><li><b>ہم کیس جمع کراتے ہیں:</b> ہم درخواست بلا تاخیر جمع کراتے ہیں۔ حتمی وقت محکمے پر منحصر ہے۔</li><li><b>پرمٹ وصول کریں:</b> پرمٹ پاکستان کے پتے پر کوریئر سے بھیجا جاتا ہے۔</li></ol>'
     '<p>دستک ایپ میں یہ سروس انٹرنیشنل ڈرائیونگ لائسنس کی تجدید کے نام سے درج ہے۔ کوڈ کا خانہ کیسے کام کرتا ہے، یہ ہماری <a href="/ur/guides/what-is-maryam-ki-dastak-facilitator-code/">فیسیلیٹیٹر کوڈ گائیڈ</a> میں پڑھیں۔</p>'),
    ("ڈپلیکیٹ انٹرنیشنل ڈرائیونگ پرمٹ: دستاویزات اور مراحل",
     '<p>ڈپلیکیٹ انٹرنیشنل ڈرائیونگ پرمٹ گم، یا خراب ہو کر ناقابلِ پڑھائی پرمٹ کی جگہ لیتا ہے۔ اس کے لیے شناختی کارڈ کی آگے اور پیچھے کی تصویر، حالیہ تصویر، پاسپورٹ، ویزا اور گمشدگی رپورٹ چاہیے۔ یہ سب واٹس ایپ پر بھیجیں اور ہم ڈپلیکیٹ کی درخواست جمع کراتے ہیں۔</p>'
     '<p>گم یا خراب پرمٹ کا ڈپلیکیٹ مل سکتا ہے۔ گمشدگی رپورٹ وہ کاغذ ہے جو لوگ سب سے زیادہ بھول جاتے ہیں، اور اس کے بغیر درخواست آگے نہیں بڑھتی۔</p>'
     '<ul><li><b>شناختی کارڈ:</b> آگے اور پیچھے کی صاف تصویریں۔</li><li><b>تصویر:</b> درخواست گزار کی حالیہ براہِ راست تصویر۔</li><li><b>پاسپورٹ اور ویزا:</b> پاسپورٹ کے صفحے اور ویزا کی صاف تصویریں۔</li><li><b>گمشدگی رپورٹ:</b> گم شدہ پرمٹ کی رپورٹ۔ ہم <a href="/ur/services/loss-report/">گمشدگی رپورٹ سروس</a> میں مدد کر سکتے ہیں۔</li></ul>'
     '<p>مراحل تجدید جیسے ہیں: بُک کریں، کاغذات بھیجیں، PSID ادا کریں اور ہم جمع کراتے ہیں۔ بکنگ کی تفصیل ہمارے <a href="/ur/services/duplicate-international-driving-license/">ڈپلیکیٹ انٹرنیشنل ڈرائیونگ پرمٹ سروس صفحے</a> پر ہے۔</p>'
     '<p>ڈپلیکیٹ <i>ڈرائیونگ لائسنس</i> الگ سروس ہے اور اس کے لیے بھی گمشدگی رپورٹ چاہیے۔ <a href="/ur/services/duplicate-driving-license/">ڈپلیکیٹ ڈرائیونگ لائسنس کا صفحہ</a> دیکھیں۔</p>'),
    ("نیا انٹرنیشنل ڈرائیونگ پرمٹ آن لائن کیوں نہیں بن سکتا؟",
     '<p>نیا انٹرنیشنل ڈرائیونگ پرمٹ آن لائن جاری نہیں ہوتا، چاہے آپ کے پاس درست پنجاب ڈرائیونگ لائسنس ہو۔ درخواست گزار کو پولیس خدمت مرکز یا کسی بھی ٹریفک آفس خود جانا ہوتا ہے، جہاں بائیومیٹرک تصدیق ہوتی ہے۔ دستک 90807 نئے پرمٹ کی درخواست یا بائیومیٹرک کی سروس نہیں دیتا۔</p>'
     '<p>پہلی بار کے پرمٹ کے لیے آن لائن درخواست کا جواب نہیں ہے۔ محکمہ نیا پرمٹ صرف بالمشافہ حاضری کے بعد جاری کرتا ہے۔</p>'
     '<ul><li><b>کہاں جائیں:</b> پنجاب میں پولیس خدمت مرکز یا کوئی بھی ٹریفک آفس۔</li><li><b>وہاں کیا ہوتا ہے:</b> آپ کے کاغذات دیکھے جاتے ہیں اور بائیومیٹرک دفتر میں آپ کا اپنا مرحلہ ہے۔</li><li><b>کون درخواست دے سکتا ہے:</b> صرف پنجاب ڈرائیونگ لائسنس رکھنے والے۔</li></ul>'
     '<p>پہلا پرمٹ بننے کے بعد تجدید اور کسی بھی ڈپلیکیٹ کا کام ہم آپ کے لیے آن لائن کر سکتے ہیں۔</p>'),
    ("انٹرنیشنل ڈرائیونگ پرمٹ کی مدت اور 5 سال کی حد",
     '<p>پاکستانی انٹرنیشنل ڈرائیونگ پرمٹ کم از کم ایک سال اور زیادہ سے زیادہ تین سال کے لیے درست ہوتا ہے۔ جس پرمٹ کو ختم ہوئے پانچ سال یا اس سے زیادہ ہو چکے ہوں، اس کی تجدید آن لائن نہیں ہو سکتی۔ ہولڈر کو ٹریفک آفس، لائسنسنگ سینٹر یا پولیس خدمت مرکز خود جانا ہو گا۔</p>'
     '<p>پرمٹ پر لکھی تاریخ سے پہلے تجدید کا منصوبہ بنائیں۔</p>'
     '<ul><li><b>مدت:</b> ایک سے تین سال، جیسا آپ کے پرمٹ پر لکھا ہو۔</li><li><b>5 سال سے کم عرصے سے ختم:</b> درست ڈرائیونگ لائسنس کے ساتھ آن لائن تجدید کروائیں۔</li><li><b>5 سال یا اس سے زیادہ عرصے سے ختم:</b> ٹریفک آفس، کسی بھی لائسنسنگ سینٹر، پولیس خدمت مرکز یا ای خدمت مرکز جائیں۔</li></ul>'
     '<p>پرمٹ کی مدت اور کسی ملک میں قبولیت دو الگ سوال ہیں۔ سفر سے پہلے منزل کا ملک چیک کریں، اس کے لیے ہماری <a href="/ur/guides/pakistan-international-driving-license-valid-countries/">پاکستانی انٹرنیشنل ڈرائیونگ لائسنس کن ممالک میں قبول ہے</a> گائیڈ دیکھیں۔</p>'),
    ("آپ کا انٹرنیشنل ڈرائیونگ پرمٹ پاکستان میں کیسے پہنچتا ہے؟",
     '<p>تجدید شدہ یا ڈپلیکیٹ انٹرنیشنل ڈرائیونگ پرمٹ کوریئر سے پاکستان کے کسی پتے پر بھیجا جاتا ہے، عام طور پر آپ کے خاندان کے گھر، ملک کے کسی بھی شہر میں۔ ڈیلیوری کا وقت محکمے اور کوریئر پر منحصر ہے، اس لیے دنوں کی ضمانت نہیں دی جا سکتی۔ بیرون ملک درخواست گزار خاندان کے کسی فرد سے وصولی کروا سکتے ہیں۔</p>'
     '<p>پرمٹ ایک فزیکل دستاویز ہے جو محکمہ کوریئر سے بھیجتا ہے۔ ایسا پتہ دیں جہاں خاندان کا کوئی فرد اسے وصول کر سکے۔</p>'
     '<ul><li><b>ڈیلیوری کا پتہ:</b> پاکستان میں آپ کے خاندان کا پتہ، کسی بھی شہر میں۔</li><li><b>کون وصول کرے گا:</b> خاندان کا فرد، جس کا فون نمبر درخواست میں ہو۔</li><li><b>اسٹیٹس ٹریک کریں:</b> <a href="https://dlims.punjab.gov.pk/track" rel="noopener">DLIMS ٹریک صفحے</a> پر اپنا شناختی کارڈ یا پاسپورٹ نمبر لکھیں۔ ہماری <a href="/ur/guides/how-to-track-driving-license-in-punjab/">ٹریکنگ گائیڈ</a> بھی دیکھیں۔</li><li><b>اپ ڈیٹ:</b> جمع کرانے کے بعد ہم واٹس ایپ پر بھی آپ کو بتاتے رہتے ہیں۔</li></ul>'
     '<p>آپ پنجاب میں ہیں تو پرمٹ آپ کے اپنے پتے پر آتا ہے۔</p>'),
    ("انٹرنیشنل ڈرائیونگ پرمٹ میں تاخیر کی عام وجوہات",
     '<p>انٹرنیشنل ڈرائیونگ پرمٹ کی درخواستوں میں تاخیر زیادہ تر کاغذات کی کمی یا غیر واضح ہونے سے ہوتی ہے: ختم شدہ ڈرائیونگ لائسنس، چھ ماہ سے کم مدت والا پاسپورٹ، دھندلی تصویر، ویزا کا صفحہ نہ ہونا یا گمشدگی رپورٹ نہ ہونا۔ جمع کرانے سے پہلے انہیں دیکھ لینے سے رد ہونے سے بچا جا سکتا ہے۔</p>'
     '<p>محکمہ کوئی ضروری کاغذ نہ ہونے یا نہ پڑھے جانے پر درخواست میں تاخیر یا اسے رد کر سکتا ہے۔</p>'
     '<ul><li><b>ختم شدہ ڈرائیونگ لائسنس:</b> پہلے لائسنس کی تجدید کروائیں۔</li><li><b>پاسپورٹ:</b> چھ ماہ سے کم مدت یا ویزا کا صفحہ غائب۔</li><li><b>تصویر:</b> براہِ راست نہ ہو، سفید پس منظر نہ ہو یا غلط کراپ ہو۔</li><li><b>میڈیکل سرٹیفیکیٹ:</b> 50 سال یا اس سے زیادہ عمر یا کمرشل لائسنس والے درخواست گزار کے لیے غائب۔</li><li><b>گمشدگی رپورٹ:</b> لائسنس یا پرمٹ گم ہونے پر غائب۔</li></ul>'
     '<p>جمع کرانے سے پہلے ہم ہر فائل واٹس ایپ پر آپ کے ساتھ دیکھ لیتے ہیں۔ لائسنس کی اپ لوڈ غلطیوں کے لیے ہماری <a href="/ur/guides/driving-license-application-rejected-punjab/">رد ہونے والی ڈرائیونگ لائسنس درخواست کی گائیڈ</a> پڑھیں۔</p>'),
]
_IDP_FAQS = [
    ("پنجاب میں میں اپنے انٹرنیشنل ڈرائیونگ پرمٹ (آئی ڈی پی) کی تجدید کیسے کروں؟",
     "پنجاب، پاکستان میں انٹرنیشنل ڈرائیونگ پرمٹ کی تجدید کے لیے دستک ایپ، ہیلپ لائن 1202 یا واٹس ایپ سے سروس بُک کریں۔ اپنا شناختی کارڈ، درست ڈرائیونگ لائسنس، ویزا کے ساتھ پاسپورٹ اور سفید پس منظر کی تصویر بھیجیں اور PSID ادا کریں۔ ہم درخواست بلا تاخیر جمع کراتے ہیں اور فیصلہ محکمہ کرتا ہے۔"),
    ("کیا آئی ڈی پی کی تجدید کے لیے درست ڈرائیونگ لائسنس ضروری ہے؟",
     "جی ہاں، پنجاب میں انٹرنیشنل ڈرائیونگ پرمٹ کی تجدید کے لیے درست پنجاب ڈرائیونگ لائسنس ضروری ہے۔ لائسنس ختم ہو چکا ہو تو پہلے لائسنس کی تجدید کروائیں، آن لائن یا دستک 90807 کے ذریعے، پھر آئی ڈی پی کی تجدید کی درخواست دیں۔ لائسنس کی مدت ختم ہو تو پرمٹ کی تجدید نہیں ہو سکتی۔"),
    ("کیا نیا انٹرنیشنل ڈرائیونگ پرمٹ آن لائن مل سکتا ہے؟",
     "نہیں، پنجاب، پاکستان میں نیا انٹرنیشنل ڈرائیونگ پرمٹ آن لائن جاری نہیں ہوتا، چاہے آپ کے پاس درست ڈرائیونگ لائسنس ہو۔ پہلی بار درخواست دینے والے کو پولیس خدمت مرکز یا کسی بھی ٹریفک آفس جانا ہو گا، جہاں بائیومیٹرک تصدیق ہوتی ہے۔ دستک 90807 آئی ڈی پی کی تجدید اور ڈپلیکیٹ میں مدد کرتا ہے، نئی درخواست میں نہیں۔"),
    ("کیا کسی دوسرے صوبے کے لائسنس پر پنجاب کا آئی ڈی پی مل سکتا ہے؟",
     "نہیں، پنجاب سے انٹرنیشنل ڈرائیونگ پرمٹ صرف پنجاب ڈرائیونگ لائسنس رکھنے والوں کو ملتا ہے۔ پنجاب سے باہر کا جاری کردہ لائسنس پنجاب آئی ڈی پی کے لیے استعمال نہیں ہو سکتا۔ تجدید یا ڈپلیکیٹ کی درخواست سے پہلے دیکھ لیں کہ آپ کا لائسنس کہاں سے جاری ہوا ہے۔"),
    ("پاکستانی انٹرنیشنل ڈرائیونگ پرمٹ کتنی مدت کے لیے درست ہوتا ہے؟",
     "پاکستانی انٹرنیشنل ڈرائیونگ پرمٹ کم از کم ایک سال اور زیادہ سے زیادہ تین سال کے لیے درست ہوتا ہے۔ اصل مدت آپ کے پرمٹ پر لکھی ہوتی ہے۔ تجدید اس تاریخ سے پہلے کروائیں، کیونکہ پانچ سال یا اس سے زیادہ عرصے سے ختم آئی ڈی پی کی تجدید آن لائن نہیں ہو سکتی۔"),
    ("کیا پانچ سال سے پہلے ختم ہونے والے آئی ڈی پی کی تجدید ہو سکتی ہے؟",
     "پانچ سال یا اس سے زیادہ عرصے سے ختم انٹرنیشنل ڈرائیونگ پرمٹ کی تجدید پنجاب میں آن لائن نہیں ہو سکتی۔ ہولڈر کو ٹریفک آفس، کسی بھی لائسنسنگ سینٹر، پولیس خدمت مرکز یا ای خدمت مرکز خود جانا ہو گا۔ پانچ سال سے کم عرصے سے ختم آئی ڈی پی کی تجدید آن لائن ہو سکتی ہے۔"),
    ("ڈپلیکیٹ انٹرنیشنل ڈرائیونگ پرمٹ کے لیے کیا چاہیے؟",
     "پنجاب میں ڈپلیکیٹ انٹرنیشنل ڈرائیونگ پرمٹ کے لیے شناختی کارڈ کی آگے اور پیچھے کی تصویر، حالیہ تصویر، پاسپورٹ، ویزا اور گمشدگی رپورٹ چاہیے۔ واٹس ایپ پر سروس کی تصدیق کے بعد یہ صاف تصویریں بھیجیں، اور دستک 90807 ڈپلیکیٹ کی درخواست بلا تاخیر جمع کراتا ہے۔"),
    ("کیا ڈپلیکیٹ ڈرائیونگ لائسنس کے لیے گمشدگی رپورٹ چاہیے؟",
     "جی ہاں، ڈپلیکیٹ پنجاب ڈرائیونگ لائسنس کے لیے گمشدگی رپورٹ (ایف آئی آر کاپی) ضروری ہے۔ لائسنس گم بھی ہو اور ختم بھی، تو ڈپلیکیٹ کے بجائے گمشدگی رپورٹ کے ساتھ تجدید کی درخواست دیں۔ دستک 90807 گمشدگی رپورٹ اور لائسنس کی درخواست دونوں میں مدد کر سکتا ہے۔"),
    ("بیرون ملک رہتا ہوں تو تجدید شدہ آئی ڈی پی کہاں پہنچے گا؟",
     "تجدید شدہ یا ڈپلیکیٹ انٹرنیشنل ڈرائیونگ پرمٹ کوریئر سے پاکستان کے کسی پتے پر بھیجا جاتا ہے، عام طور پر آپ کے خاندان کے گھر، ملک میں کہیں بھی۔ اوورسیز پاکستانی خاندان کے کسی فرد سے وصولی کروا سکتے ہیں۔ ڈیلیوری کا وقت محکمے اور کوریئر پر منحصر ہے، اس لیے دنوں کی ضمانت نہیں۔"),
    ("میں اپنے انٹرنیشنل ڈرائیونگ پرمٹ کا اسٹیٹس کیسے ٹریک کروں؟",
     "آپ سرکاری DLIMS ٹریک صفحے پر اپنا شناختی کارڈ یا پاسپورٹ نمبر لکھ کر انٹرنیشنل ڈرائیونگ پرمٹ کا اسٹیٹس دیکھ سکتے ہیں۔ دستک 90807 جمع کرانے کے بعد واٹس ایپ پر بھی اسٹیٹس بتاتا رہتا ہے۔ حتمی وقت پنجاب کے لائسنسنگ محکمے پر منحصر ہے۔"),
    ("پاکستانی انٹرنیشنل ڈرائیونگ پرمٹ کن ممالک میں قبول ہے؟",
     "پاکستانی انٹرنیشنل ڈرائیونگ پرمٹ کی قبولیت منزل کے ملک پر منحصر ہے، اور بعض ممالک میں اضافی کاغذات یا رہائشیوں کے لیے مقامی لائسنس ضروری ہوتا ہے۔ سفر سے پہلے ہماری پاکستانی انٹرنیشنل ڈرائیونگ لائسنس کے قابلِ قبول ممالک کی گائیڈ میں اپنا ملک چیک کریں۔"),
    ("کیا دستک 90807 سرکاری دفتر ہے؟",
     "نہیں، دستک 90807 سرکاری دفتر نہیں ہے۔ یہ گوجرخان، پنجاب میں رجسٹرڈ مریم کی دستک فیسیلیٹیٹر محمد عثمان کی آزاد سروس ہے۔ منظوری کا فیصلہ لائسنسنگ محکمہ کرتا ہے، اور آپ فیسیلیٹیٹر کی تصدیق سرکاری دستک ہیلپ لائن 1202 سے کر سکتے ہیں۔"),
]
PAGES.append(dict(
    path=f"/guides/{_IDP_SLUG}/", kind="guide", main_class="service-detail page-shell", en_title="International Driving Permit Renewal and Duplicate Guide",
    title="انٹرنیشنل ڈرائیونگ پرمٹ کی تجدید اور ڈپلیکیٹ گائیڈ",
    desc="پنجاب میں انٹرنیشنل ڈرائیونگ پرمٹ کی تجدید اور ڈپلیکیٹ: دستاویزات، درست لائسنس کی شرط، نیا آئی ڈی پی آن لائن کیوں نہیں بنتا، 5 سال کی حد اور ڈیلیوری۔",
    h1="انٹرنیشنل ڈرائیونگ پرمٹ کی تجدید اور ڈپلیکیٹ گائیڈ", eyebrow='<p class="eyebrow">ڈرائیونگ لائسنس گائیڈ</p>',
    og="/assets/international-driving-permit-renewal-duplicate-punjab-dastak-90807-og.jpg?v=1",
    og_alt=_IDP_HERO_ALT,
    date="2026-12-15", published="2026-12-15",
    crumbs=[("گائیڈز", "/ur/guides/"), ("انٹرنیشنل ڈرائیونگ پرمٹ", f"/ur/guides/{_IDP_SLUG}/")], css=["/assets/guide-extras.css?v=4", "/assets/guide-info.css?v=1"],
    body=guide_body(
        "آپ پنجاب ڈرائیونگ لائسنس درست ہونے پر دفتر گئے بغیر انٹرنیشنل ڈرائیونگ پرمٹ (آئی ڈی پی) کی تجدید یا ڈپلیکیٹ کروا سکتے ہیں۔ نیا آئی ڈی پی آن لائن جاری نہیں ہوتا، اس لیے پہلی بار درخواست دینے والے کو پولیس خدمت مرکز یا ٹریفک آفس جانا ہوتا ہے۔ دستک 90807 تجدید اور ڈپلیکیٹ کا کام کرتا ہے۔",
        _IDP_SEC,
        hero=("/assets/international-driving-permit-renewal-duplicate-punjab-dastak-90807.webp", _IDP_HERO_ALT),
        related=(("/ur/services/renewal-international-driving-license/", "انٹرنیشنل ڈرائیونگ پرمٹ کی تجدید", "دستاویزات اور بکنگ کا سروس صفحہ"), ("/ur/services/duplicate-international-driving-license/", "ڈپلیکیٹ انٹرنیشنل ڈرائیونگ پرمٹ", "گم یا خراب آئی ڈی پی کے لیے"), R["valid_guide"], R["abroad_guide"], ("/ur/services/loss-report/", "گمشدگی رپورٹ سروس", "ڈپلیکیٹ کے لیے ضروری کاغذ"), R["calc"]),
        sources=(("https://dlims.punjab.gov.pk/", "پنجاب DLIMS (سرکاری)"), ("https://dastak.punjab.gov.pk/", "سرکاری دستک پورٹل"))),
    faq_h2="انٹرنیشنل ڈرائیونگ پرمٹ کی تجدید اور ڈپلیکیٹ: عام سوالات",
    faqs=_IDP_FAQS,
))


# ---- Duplicate driving license guide (Urdu) ----
_DL_SLUG = "duplicate-driving-license-punjab-online"
_DL_HAS_HERO = True
_DL_TRACK = (
    "<aside class=\"card guide-track-box\" aria-labelledby=\"track-box-title\"><h3 id=\"track-box-title\">اسٹیٹس ٹریک کریں + ای لائسنس (DLIMS)</h3><ul>"
    f"<li><b>درخواست ٹریک کریں:</b> اپنا شناختی کارڈ نمبر لکھ کر <a href=\"https://dlims.punjab.gov.pk/track\" {_LL_X}>DLIMS ٹریکنگ صفحے</a> پر ڈپلیکیٹ کا اسٹیٹس دیکھیں۔ مکمل طریقہ ہماری <a href=\"{R['track'][0]}\">لائسنس ٹریکنگ گائیڈ</a> میں ہے۔</li>"
    f"<li><b>ای لائسنس:</b> ہماری <a href=\"{R['elicense_guide'][0]}\">پنجاب ای لائسنس ڈاؤن لوڈ گائیڈ</a> سے ڈیجیٹل لائسنس فون میں محفوظ کریں۔</li>"
    "<li><b>لائسنس نمبر بھول گئے؟</b> اسی ای لائسنس گائیڈ میں شناختی کارڈ اور تاریخ پیدائش سے نمبر معلوم کرنے کا طریقہ ہے۔</li>"
    "<li><b>محکمے کا وقت:</b> منظوری محکمے پر منحصر ہے۔ ہم بغیر تاخیر درخواست جمع کراتے ہیں۔</li></ul></aside>")
_DL_INFO = '<figure class="guide-info"><img src="/assets/lost-driving-license-duplicate-or-renewal-punjab-dastak-90807.webp" width="1080" height="1350" loading="lazy" decoding="async" alt="چارٹ: پنجاب میں گم، چوری یا خراب ڈرائیونگ لائسنس کے لیے کون سی سروس چاہیے: گمشدگی رپورٹ کے ساتھ یا بغیر ڈپلیکیٹ، گمشدگی رپورٹ کے ساتھ تجدید، یا لائسنسنگ سینٹر کا وزٹ"></figure>'
_DL_SEC = [
    ("ڈپلیکیٹ یا تجدید: آپ کو لائسنس کی کون سی سروس چاہیے؟",
     '<p>پنجاب میں لائسنس گم، چوری یا ناقابلِ مطالعہ ہو جائے اور اس کی میعاد میں ایک سال سے زیادہ باقی ہو تو ڈپلیکیٹ ڈرائیونگ لائسنس کی درخواست دیں۔ آخری سال میں گم ہو یا میعاد ختم ہو چکی ہو تو گمشدگی رپورٹ کے ساتھ تجدید کی درخواست دیں۔</p>'
     '<p>صحیح سروس اس پر منحصر ہے کہ کارڈ کے ساتھ کیا ہوا اور کتنی مدت باقی ہے۔ کاغذات جمع کرنے سے پہلے نیچے جدول میں اپنا کیس دیکھیں۔</p>'
     '<div class="guide-table-wrap"><table class="guide-table"><thead><tr><th scope="col">آپ کی صورتحال</th><th scope="col">آپ کو کیا چاہیے</th><th scope="col">دستک کے ساتھ آن لائن؟</th></tr></thead><tbody>'
     '<tr><td><strong>گم، چوری یا ناقابلِ مطالعہ، ایک سال سے زیادہ باقی</strong></td><td>گمشدگی رپورٹ (یا FIR) کے ساتھ ڈپلیکیٹ لائسنس</td><td>جی ہاں</td></tr>'
     '<tr><td><strong>خراب مگر پڑھا جا سکتا ہے</strong></td><td>ڈپلیکیٹ لائسنس، گمشدگی رپورٹ ضروری نہیں</td><td>جی ہاں</td></tr>'
     '<tr><td><strong>میعاد کے آخری سال میں گم</strong></td><td>گمشدگی رپورٹ کے ساتھ تجدید</td><td>جی ہاں</td></tr>'
     '<tr><td><strong>گم اور میعاد ختم (5 سال سے کم)</strong></td><td>گمشدگی رپورٹ کے ساتھ تجدید</td><td>جی ہاں</td></tr>'
     '<tr><td><strong>میعاد ختم ہوئے 5 سال یا اس سے زیادہ</strong></td><td>پنجاب کے لائسنسنگ سینٹر جانا</td><td>نہیں</td></tr>'
     '</tbody></table></div>'
     '<p>ڈپلیکیٹ لائسنس کی <b>میعاد وہی رہتی ہے</b> جو اصل لائسنس کی تھی۔ <b>لائسنس نمبر بھی وہی رہتا ہے</b>، ڈپلیکیٹ اور تجدید دونوں میں، کیونکہ وہ آپ کے شناختی کارڈ نمبر کے مطابق جاری ہوتا ہے۔</p>'
     '<p>لوگ اسے “driving licence gum ho gaya”، “gumshuda licence” یا “duplicate licence kaise banaye” لکھ کر بھی تلاش کرتے ہیں۔ جواب ایک ہی ہے: اوپر کا جدول دیکھیں۔</p>' + _DL_INFO),
    ("پنجاب میں ڈپلیکیٹ ڈرائیونگ لائسنس کے لیے ضروری دستاویزات",
     '<p>پنجاب میں ڈپلیکیٹ ڈرائیونگ لائسنس کے لیے آپ کا شناختی کارڈ، سفید پس منظر میں براہِ راست کھینچی ہوئی تصویر، اور لائسنس گم، چوری یا ناقابلِ مطالعہ ہونے پر گمشدگی رپورٹ یا FIR چاہیے۔ 50 سال یا اس سے زیادہ عمر کے درخواست گزار اور کمرشل لائسنس کے لیے میڈیکل سرٹیفیکیٹ لازمی ہے۔</p>'
     '<p>یہ چیزیں صاف تصویروں کی صورت میں تیار رکھیں:</p>'
     '<ul><li><b>شناختی کارڈ:</b> آپ کا اپنا کارڈ، آگے اور پیچھے۔</li><li><b>تصویر:</b> سادہ سفید پس منظر میں براہِ راست کھینچی ہوئی، اوپری کندھوں تک۔</li><li><b>گمشدگی رپورٹ (FIR کاپی):</b> گم، چوری یا ناقابلِ مطالعہ لائسنس کے لیے۔ پڑھا جانے والے خراب کارڈ کے لیے ضروری نہیں۔</li><li><b>میڈیکل سرٹیفیکیٹ:</b> 50 سال یا اس سے زیادہ عمر اور کمرشل لائسنس پر۔</li></ul>'
     '<p>ہم درخواست جمع کرنے سے پہلے سرکاری دستک پورٹل کے مطابق فہرست کی تصدیق کرتے ہیں۔</p>'),
    ("لائسنس گم، چوری یا خراب ہو جائے تو سب سے پہلے کیا کریں؟",
     '<p>پنجاب میں گم لائسنس کے لیے گمشدگی رپورٹ چاہیے، چوری کے لیے گمشدگی رپورٹ یا FIR، اور خراب لائسنس کے لیے رپورٹ صرف تب جب وہ پڑھا نہ جا سکے۔ پھر ڈپلیکیٹ کی درخواست دیں اور اس دوران ای لائسنس ڈاؤن لوڈ کر لیں۔</p>'
     '<ul><li><b>گم:</b> پہلے گمشدگی رپورٹ بنوائیں۔ ہماری <a href="/ur/services/loss-report/">گمشدگی رپورٹ سروس</a> یہ آن لائن کرتی ہے۔</li><li><b>چوری:</b> گمشدگی رپورٹ یا FIR کی کاپی، دونوں چلتی ہیں۔</li><li><b>خراب اور پڑھا جا سکتا ہے:</b> براہِ راست ڈپلیکیٹ کی درخواست دیں۔ گمشدگی رپورٹ ضروری نہیں۔</li><li><b>خراب اور پڑھا نہیں جا سکتا:</b> گمشدگی رپورٹ استعمال کریں۔</li></ul>'
     '<p>اس دوران اپنا <a href="/ur/guides/punjab-e-license-download/">ای لائسنس</a> ڈاؤن لوڈ کریں۔ یہ فزیکل کارڈ کے ساتھ ساتھ درست ہے۔</p>'
     '<p>لائسنس کی میعاد بھی دیکھیں۔ آخری سال میں گم ہونے والا لائسنس تجدید کا کیس ہے، ڈپلیکیٹ کا نہیں۔</p>'),
    ("ڈرائیونگ لائسنس کی گمشدگی رپورٹ (FIR کاپی) کیسے بنوائیں؟",
     '<p>ڈرائیونگ لائسنس کی گمشدگی رپورٹ آن لائن ٹائپ شدہ درخواست اور درخواست گزار کے دستخط سے بنتی ہے، ہاتھ سے لکھی درخواست ضروری نہیں۔ ایک ہی رپورٹ ڈپلیکیٹ اور تجدید دونوں کے لیے چل سکتی ہے، اور بیرون ملک سے بھی درخواست دی جا سکتی ہے۔</p>'
     '<p>گمشدگی رپورٹ کا آن لائن ویزرڈ شہری یا فیسیلیٹیٹر دونوں استعمال کر سکتے ہیں۔ تھانہ کاپی جاری کرتا ہے اور ہم آپ کے لیے وصول کرتے ہیں۔</p>'
     '<ul><li><b>درخواست:</b> ٹائپ شدہ چلتی ہے، لیکن آپ کے دستخط ضروری ہیں۔</li><li><b>ایک رپورٹ، دو کام:</b> ڈپلیکیٹ اور تجدید دونوں کے لیے۔</li><li><b>رپورٹ کی عمر:</b> کئی اضلاع میں تقریباً ایک سال پرانی رپورٹ قبول ہو جاتی ہے، لیکن کوئی طے شدہ اصول نہیں۔</li><li><b>وقت:</b> ہم بغیر تاخیر درخواست جمع کراتے ہیں۔ محکمہ عموماً 3–5 ورکنگ دن لیتا ہے، کبھی 24 گھنٹوں میں بھی ہو جاتا ہے، اور حتمی وقت محکمے پر منحصر ہے۔</li></ul>'),
    ("لائسنس گم بھی اور ختم بھی: ڈپلیکیٹ کے بجائے تجدید کیوں؟",
     '<p>جو لائسنس گم بھی ہو اور ختم بھی، اس کا ڈپلیکیٹ نہیں بن سکتا۔ ریگولر لائسنس کی تجدید کی درخواست دیں اور گمشدگی رپورٹ ساتھ لگائیں۔ اگر لائسنس کو ختم ہوئے پانچ سال سے کم ہوئے ہوں تو یہ آن لائن، بیرون ملک سے بھی، ہو سکتا ہے۔</p>'
     '<p>ڈپلیکیٹ صرف ایسے کارڈ کی جگہ لیتا ہے جس کی میعاد میں وقت باقی ہو۔ ورنہ محکمہ تجدید مانگتا ہے۔</p>'
     '<ul><li><b>5 سال سے کم عرصے سے ختم:</b> گمشدگی رپورٹ کے ساتھ آن لائن تجدید کروائیں۔ ہماری <a href="/ur/services/renewal-of-regular-license/">لائسنس کی تجدید سروس</a> اور <a href="/ur/guides/punjab-driving-license-renewal-online/">تجدید گائیڈ</a> دیکھیں۔</li><li><b>5 سال یا اس سے زیادہ عرصے سے ختم:</b> بیرون ملک سے تجدید نہیں ہو سکتی۔ لائسنس ہولڈر کو پنجاب کے لائسنسنگ سینٹر جانا ہو گا۔</li></ul>'),
    ("بیرون ملک سے ڈپلیکیٹ ڈرائیونگ لائسنس کیسے بنوائیں؟",
     '<p>اوورسیز پاکستانی بیرون ملک سے پنجاب کے ڈپلیکیٹ ڈرائیونگ لائسنس کی درخواست دے سکتے ہیں، گمشدگی رپورٹ سمیت۔ نیا کارڈ کوریئر سے پاکستان میں کسی بھی پتے پر آتا ہے۔ پنجاب میں آپ کا کوئی رشتہ دار دستک ایپ سے آپ کی طرف سے بھی درخواست دے سکتا ہے۔</p>'
     '<p>آپ کو سفر کی ضرورت نہیں۔ پہلے واٹس ایپ پر پیغام کریں۔ ہم آپ کی سروس اور علاقے کی تصدیق کر کے آپ کی طرف سے بکنگ کر دیتے ہیں، پھر آپ کاغذات وہیں بھیجتے ہیں اور ہم آن لائن درخواست دیتے ہیں۔</p>'
     '<ul><li><b>ڈیلیوری:</b> آپ کے بتائے ہوئے پاکستانی پتے پر کوریئر۔</li><li><b>On Behalf:</b> پنجاب میں کوئی بھی فرد مریم کی دستک ایپ کے On Behalf آپشن سے آپ کی طرف سے درخواست دے سکتا ہے۔</li><li><b>غیر ملکی نمبر یا بیرون ملک کا میڈیکل سرٹیفیکیٹ:</b> اپنے کیس کے لیے واٹس ایپ پر پوچھیں۔</li></ul>'),
    ("دستک کے ذریعے ڈپلیکیٹ ڈرائیونگ لائسنس کے مراحل",
     '<p>ڈپلیکیٹ ڈرائیونگ لائسنس کے لیے اپنا کیس چیک کریں، فیس کا اندازہ لگائیں، ضرورت ہو تو گمشدگی رپورٹ بنوائیں، سروس بُک کریں، کاغذات بھیجیں اور PSID ادا کریں۔ دستک 90807 آپ کی درخواست بلا تاخیر جمع کراتا ہے اور کارڈ کوریئر سے آتا ہے۔</p>'
     '<ol><li><b>کیس چیک کریں:</b> اوپر کے جدول میں تصدیق کریں کہ ڈپلیکیٹ ہی صحیح سروس ہے۔</li><li><b>فیس کا اندازہ لگائیں:</b> <a href="/ur/calculators/tools/punjab-driving-license-fee-calculator">پنجاب ڈرائیونگ لائسنس فیس کیلکولیٹر</a> استعمال کریں۔</li><li><b>گمشدگی رپورٹ بنوائیں:</b> صرف اگر آپ کے کیس میں ضروری ہو۔</li><li><b>سروس بُک کریں:</b> سرکاری دستک ایپ میں Doorstep Delivery چنیں، Self یا On Behalf منتخب کریں اور ہمارا فیسیلیٹیٹر کوڈ لکھیں، یا ہمیں واٹس ایپ کریں۔</li><li><b>کاغذات بھیجیں:</b> سروس اور علاقے کی تصدیق اور بکنگ کے بعد واٹس ایپ پر صاف تصویریں بھیجیں تاکہ ہم پہلے جانچ لیں۔</li><li><b>PSID ادا کریں:</b> سسٹم سرکاری فیس کے لیے PSID بناتا ہے۔</li><li><b>ہم جمع کراتے ہیں:</b> فیصلہ محکمہ کرتا ہے اور حتمی وقت محکمے پر منحصر ہے۔</li><li><b>کارڈ وصول کریں:</b> کارڈ کوریئر سے آتا ہے اور ڈیلیوری کا وقت مختلف ہو سکتا ہے۔</li></ol>'),
    ("ڈپلیکیٹ لائسنس کی حالت دیکھیں اور ای لائسنس استعمال کریں",
     '<p>پنجاب میں اپنی ڈپلیکیٹ ڈرائیونگ لائسنس درخواست کا اسٹیٹس آپ سرکاری DLIMS ٹریک صفحے پر شناختی کارڈ نمبر سے دیکھ سکتے ہیں۔ منظوری کے بعد آپ ای لائسنس بھی ڈاؤن لوڈ کر سکتے ہیں، جو فزیکل کارڈ کے ساتھ سڑک پر بھی درست ہے۔</p>' + _DL_TRACK),
    ("ڈپلیکیٹ ڈرائیونگ لائسنس کی درخواست میں تاخیر کی وجوہات",
     '<p>ڈپلیکیٹ ڈرائیونگ لائسنس کی درخواست میں تاخیر زیادہ تر بقایا چالان، گمشدگی رپورٹ نہ ہونے، شناختی کارڈ کی غیر واضح تصویر یا سفید پس منظر میں براہِ راست نہ کھینچی گئی تصویر سے ہوتی ہے۔ جمع کرانے سے پہلے انہیں دیکھ لینے سے رد ہونے سے بچا جا سکتا ہے۔</p>'
     '<ul><li><b>بقایا چالان:</b> درخواست دیتے وقت بغیر ادا چالان نظر آتے ہیں، اور پنجاب کی کوئی بھی سروس آگے بڑھنے سے پہلے انہیں ادا کرنا ضروری ہے۔</li><li><b>گمشدگی رپورٹ نہ ہونا:</b> گم، چوری یا ناقابلِ مطالعہ لائسنس کے لیے ضروری ہے۔</li><li><b>غلط سروس:</b> آخری سال میں گم یا ختم شدہ لائسنس کے لیے تجدید چاہیے۔</li><li><b>تصویر یا میڈیکل:</b> براہِ راست سفید پس منظر کی تصویر نہ ہو، یا 50 سال یا اس سے زیادہ عمر یا کمرشل لائسنس پر سرٹیفیکیٹ نہ ہو۔</li></ul>'
     '<p>گم شدہ لرنر پرمٹ کے لیے دفتر میں صرف شناختی کارڈ نمبر چاہیے۔ نام یا والد کے نام کی درستی دفتر میں لائسنس یا شناختی کارڈ کے ساتھ ہوتی ہے اور افسر اسی وقت سسٹم میں تبدیلی کر دیتا ہے۔ تاریخ پیدائش یا شناختی کارڈ نمبر کی درستی کے لیے تحریری درخواست دینی پڑتی ہے اور منظوری میں وقت لگتا ہے۔</p>'
     '<p>مزید غلطیاں ہماری <a href="/ur/guides/driving-license-application-rejected-punjab/">رد ہونے والی ڈرائیونگ لائسنس درخواست کی گائیڈ</a> میں ہیں۔</p>'),
]
_DL_FAQS = [
    ("پنجاب میں ڈپلیکیٹ ڈرائیونگ لائسنس کیسے بنتا ہے؟",
     "پنجاب میں ڈپلیکیٹ ڈرائیونگ لائسنس کے لیے دیکھیں کہ لائسنس میں ایک سال سے زیادہ باقی ہے، گم یا ناقابلِ مطالعہ ہو تو گمشدگی رپورٹ بنوائیں، پھر دستک ایپ یا واٹس ایپ سے بُک کریں۔ کاغذات بھیجیں، PSID ادا کریں اور ہم بلا تاخیر درخواست جمع کراتے ہیں۔"),
    ("ڈرائیونگ لائسنس گم ہو گیا ہے، کیا کریں؟",
     "لائسنس گم ہو جائے تو پہلے گمشدگی رپورٹ (FIR کاپی) بنوائیں۔ اگر میعاد میں ایک سال سے زیادہ باقی ہو تو ڈپلیکیٹ کی درخواست دیں۔ آخری سال میں گم یا ختم شدہ ہو تو گمشدگی رپورٹ کے ساتھ تجدید کروائیں۔ دستک 90807 دونوں کام آن لائن کرتا ہے۔"),
    ("کیا ڈپلیکیٹ ڈرائیونگ لائسنس کے لیے گمشدگی رپورٹ ضروری ہے؟",
     "جی ہاں، گم لائسنس کے ڈپلیکیٹ کے لیے گمشدگی رپورٹ (FIR کاپی) ضروری ہے۔ چوری کی صورت میں گمشدگی رپورٹ یا FIR چلتی ہے۔ خراب لائسنس کے لیے رپورٹ صرف تب چاہیے جب وہ پڑھا نہ جا سکے، اس لیے پڑھا جانے والے خراب کارڈ کو رپورٹ نہیں چاہیے۔"),
    ("کیا ڈپلیکیٹ لائسنس کی میعاد اور نمبر وہی رہتے ہیں؟",
     "جی ہاں، پنجاب میں ڈپلیکیٹ ڈرائیونگ لائسنس کی میعاد اصل کارڈ جیسی ہی رہتی ہے۔ لائسنس نمبر بھی وہی رہتا ہے، ڈپلیکیٹ اور تجدید دونوں میں، کیونکہ یہ شناختی کارڈ نمبر کے مطابق جاری ہوتا ہے۔ صرف فزیکل کارڈ بدلتا ہے۔"),
    ("لائسنس گم ہو جائے تو ڈپلیکیٹ بنوائیں یا تجدید؟",
     "اگر گم شدہ لائسنس کی میعاد میں ایک سال سے زیادہ باقی ہو تو ڈپلیکیٹ بنوائیں۔ آخری سال میں گم ہو یا ختم ہو چکا ہو تو گمشدگی رپورٹ کے ساتھ تجدید کروائیں۔ پانچ سال یا اس سے زیادہ پہلے ختم ہونے والے لائسنس کے لیے لائسنسنگ سینٹر جانا پڑتا ہے۔"),
    ("کیا میں بیرون ملک سے ڈپلیکیٹ ڈرائیونگ لائسنس کی درخواست دے سکتا ہوں؟",
     "جی ہاں، اوورسیز پاکستانی بیرون ملک سے پنجاب کے ڈپلیکیٹ ڈرائیونگ لائسنس کی درخواست دے سکتے ہیں، گمشدگی رپورٹ سمیت۔ کارڈ کوریئر سے پاکستان میں کسی بھی پتے پر پہنچتا ہے۔ ڈیلیوری کا وقت محکمے اور کوریئر پر منحصر ہے، اس لیے دن طے نہیں۔"),
    ("لائسنس گم ہو گیا اور نمبر بھول گیا ہوں، کیا کروں؟",
     "آپ ای لائسنس سروس کے ذریعے شناختی کارڈ نمبر اور تاریخ پیدائش سے لائسنس نمبر معلوم کر سکتے ہیں، جو دونوں آپ کے شناختی کارڈ پر لکھی ہیں۔ اس سے ای لائسنس بھی ڈاؤن لوڈ ہو جاتا ہے۔ ہماری پنجاب ای لائسنس ڈاؤن لوڈ گائیڈ میں طریقہ ہے، اور آپ کے ڈپلیکیٹ میں نمبر وہی رہتا ہے۔"),
    ("اگر ڈپلیکیٹ بننے کے بعد پرانا لائسنس مل جائے تو کیا ہوگا؟",
     "اگر پنجاب میں ڈپلیکیٹ جاری ہونے کے بعد آپ کو اصل ڈرائیونگ لائسنس مل جائے تو کچھ نہیں بدلتا۔ اصل کارڈ اور ڈپلیکیٹ دونوں درست رہتے ہیں، اور دونوں پر لائسنس نمبر اور میعاد ایک جیسی ہوتی ہے، اس لیے آپ کوئی بھی رکھ سکتے ہیں۔"),
    ("پنجاب میں ڈپلیکیٹ ڈرائیونگ لائسنس کی فیس کتنی ہے؟",
     "ڈپلیکیٹ ڈرائیونگ لائسنس کی سرکاری فیس لائسنس کی کیٹیگری پر منحصر ہے، اس لیے کوئی ایک رقم نہیں۔ ہمارا پنجاب ڈرائیونگ لائسنس فیس کیلکولیٹر کھولیں، اپنی کیٹیگری چنیں اور اندازہ لیں۔ سرکاری فیس دستک سسٹم کے بنائے PSID سے ادا ہوتی ہے۔"),
]
_DL_HERO_ALT = "مسکراتا پاکستانی شخص سادہ لائسنس کارڈ اور فون تھامے ہوئے، پنجاب میں ڈپلیکیٹ ڈرائیونگ لائسنس گائیڈ، دستک آن لائن ڈاکومنٹ فیسیلیٹیشن (رجسٹرڈ فیسیلیٹیٹر کوڈ 90807)"
PAGES.append(dict(
    path=f"/guides/{_DL_SLUG}/", kind="guide", main_class="service-detail page-shell", en_title="Duplicate Driving License Punjab: Lost, Stolen or Damaged",
    title="ڈپلیکیٹ ڈرائیونگ لائسنس پنجاب: گم، چوری یا خراب",
    desc="پنجاب میں ڈپلیکیٹ ڈرائیونگ لائسنس: دستاویزات، گمشدگی رپورٹ کب چاہیے، ڈپلیکیٹ یا تجدید، بیرون ملک سے درخواست، ڈیلیوری اور ٹریکنگ۔",
    h1="ڈپلیکیٹ ڈرائیونگ لائسنس پنجاب: گم، چوری یا خراب", eyebrow='<p class="eyebrow">ڈرائیونگ لائسنس گائیڈ</p>',
    **({"og": f"/assets/{_DL_SLUG}-dastak-90807-og.jpg?v=1", "og_alt": _DL_HERO_ALT} if _DL_HAS_HERO else {}),
    date="2026-12-16", published="2026-12-16",
    crumbs=[("گائیڈز", "/ur/guides/"), ("ڈپلیکیٹ ڈرائیونگ لائسنس", f"/ur/guides/{_DL_SLUG}/")], css=["/assets/guide-extras.css?v=4", "/assets/guide-info.css?v=1"],
    body=guide_body(
        "آپ پنجاب میں ڈپلیکیٹ ڈرائیونگ لائسنس آن لائن بنوا سکتے ہیں اگر لائسنس گم، چوری یا خراب ہو اور اس کی میعاد میں ایک سال سے زیادہ باقی ہو۔ گمشدگی رپورٹ (چوری میں FIR) چاہیے، سوائے پڑھے جانے والے خراب کارڈ کے۔ دستک 90807 درخواست جمع کراتا ہے۔",
        _DL_SEC,
        hero=(f"/assets/{_DL_SLUG}-dastak-90807.webp", _DL_HERO_ALT) if _DL_HAS_HERO else None,
        related=(("/ur/services/duplicate-driving-license/", "ڈپلیکیٹ ڈرائیونگ لائسنس سروس", "بکنگ کی تفصیل کا سروس صفحہ"), ("/ur/services/loss-report/", "گمشدگی رپورٹ سروس", "گم یا چوری شدہ لائسنس کے لیے ضروری کاغذ"), R["renew"], R["abroad_guide"], R["calc"]),
        sources=(("https://dlims.punjab.gov.pk/", "پنجاب DLIMS (سرکاری)"), ("https://dastak.punjab.gov.pk/", "سرکاری دستک پورٹل"))),
    faq_h2="ڈپلیکیٹ ڈرائیونگ لائسنس پنجاب: عام سوالات",
    faqs=_DL_FAQS,
))


# ---------------------------------------------------------------- Verify police character certificate guide (23 Dec 2026)
_VP_SLUG = "verify-police-character-certificate-punjab"
_VP_WA = "https://wa.me/923455583530?text=Assalam%20o%20Alaikum.%20Mujhe%20police%20certificate%20ke%20bare%20mein%20poochna%20hai.%20Facilitator%20Code%2090807."
_VP_SVC = "/ur/services/character-certificate/"
_VP_HERO_ALT = "پنجاب میں ایک شخص فون سے اپنا پولیس سرٹیفیکیٹ جمع کروانے سے پہلے چیک کر رہا ہے: QR کوڈ، تفصیل اور میعاد کی تاریخ"
_VP_INFO = ('<figure class="guide-figure"><img src="/assets/how-to-check-police-certificate-qr-code-punjab-dastak-90807.webp?v=2" width="1200" height="675" loading="lazy" decoding="async" '
            'alt="تین مراحل کی انفوگرافک: QR کوڈ اسکین کریں، شناختی کارڈ نمبر اور جمع کا جواب لکھیں، میعاد کی تاریخ دیکھیں۔ نمونہ صفحہ، اس پر کوئی اصل تفصیل نہیں"></figure>')
_VP_CTA_TOP = (f'<div class="card quick guide-cta"><b>نیا پولیس سرٹیفیکیٹ چاہیے اور تھانے نہیں جانا؟</b><p>پہلے واٹس ایپ پر پیغام کریں۔ ہم سروس اور علاقہ کی تصدیق کر کے آپ کی طرف سے بکنگ کرتے ہیں، اس کے بعد دستاویزات مانگتے ہیں۔</p>'
               f'<div class="row"><a class="btn g" data-ga-event="guide_whatsapp_click" href="{_VP_WA}">واٹس ایپ {PHONE}</a><a class="btn o" data-ga-event="guide_calculator_click" href="{_VP_SVC}">سروس کی تفصیل</a></div></div>')
_VP_CTA_MID = (f'<div class="card quick guide-cta"><b>سرٹیفیکیٹ بنوانے سے پہلے فائل چیک کروانا چاہتے ہیں؟</b><p>مریم کی دستک کے رجسٹرڈ فیسیلیٹیٹر <b>محمد عثمان (کوڈ {CODE})</b> سے واٹس ایپ پر پوچھیں۔ ہم بلا تاخیر درخواست جمع کراتے ہیں، محکمہ عموماً 3–5 کام کے دن لیتا ہے، کبھی 24 گھنٹوں میں بھی ہو جاتا ہے، اور حتمی وقت محکمے پر منحصر ہے۔</p>'
                f'<div class="row"><a class="btn g" data-ga-event="guide_whatsapp_click" href="{_VP_WA}">واٹس ایپ پر پوچھیں</a><a class="btn o" data-ga-event="guide_calculator_click" href="{_VP_SVC}">سروس کی تفصیل دیکھیں</a></div></div>')
_VP_CTA_END = (f'<div class="card book guide-cta"><h2>کوڈ {CODE} کے ساتھ اپنا پولیس سرٹیفیکیٹ بنوائیں</h2><p>میں <b>محمد عثمان</b> ہوں، مریم کی دستک کا رجسٹرڈ فیسیلیٹیٹر (<b>کوڈ {CODE}</b>)۔ میں <b>800+ درخواستیں</b> مکمل کر چکا ہوں اور گوگل پر میری <b>بہترین ریٹنگ</b> ہے۔ پورے پنجاب اور بیرون ملک پاکستانیوں کے لیے آن لائن مدد، اور گوجرخان و راولپنڈی میں گھر پر وزٹ۔</p>'
               f'<p>واٹس ایپ: {PHONE} | ای میل: <a href="mailto:support@dastak90807.com">support@dastak90807.com</a></p><div class="row"><a class="btn g" data-ga-event="guide_whatsapp_click" href="{_VP_WA}">واٹس ایپ پر بات کریں</a><a class="btn o" data-ga-event="guide_calculator_click" href="{_VP_SVC}">سروس کی تفصیل</a></div></div>')
_VP_SEC = [
    ("پنجاب پولیس کریکٹر سرٹیفیکیٹ آن لائن چیک کرنے کا طریقہ",
     '<p>پنجاب پولیس کریکٹر سرٹیفیکیٹ آن لائن چیک کرنے کے لیے سرٹیفیکیٹ پر چھپا QR کوڈ فون سے اسکین کریں، سرٹیفیکیٹ ہولڈر کا شناختی کارڈ نمبر اور صفحے پر آیا چھوٹا سا جمع کا جواب لکھیں، پھر Submit دبائیں۔ نتیجے کے صفحے پر سرٹیفیکیٹ کی تفصیل اور میعاد کی تاریخ نظر آتی ہے۔</p>'
     '<ol><li><b>QR کوڈ اسکین کریں۔</b> فون کا کیمرہ سرٹیفیکیٹ پر چھپے QR کوڈ کی طرف کریں اور کھلنے والا صفحہ کھولیں۔</li>'
     '<li><b>شناختی کارڈ نمبر لکھیں۔</b> اس شخص کا نمبر لکھیں جس کے نام سرٹیفیکیٹ بنا ہے۔</li>'
     '<li><b>جمع کا جواب لکھیں۔</b> صفحے پر ایک چھوٹا سا سوال ہوتا ہے، مثلاً 1 + 9۔ اس کا جواب لکھیں۔ صاف نہ پڑھا جائے تو صفحے سے نیا سوال لے لیں۔</li>'
     '<li><b>Submit دبائیں۔</b> نتیجے کا صفحہ کھل جاتا ہے۔</li>'
     '<li><b>ہر سطر کا کاغذی سرٹیفیکیٹ سے موازنہ کریں</b>، جیسا اگلے حصے میں بتایا ہے۔</li></ol>' + _VP_INFO +
     '<p>یہ جمع کا سوال کیپچا ہے، یعنی چھوٹا سا ٹیسٹ جو بتاتا ہے کہ صفحہ انسان استعمال کر رہا ہے، پروگرام نہیں۔ کوئی سائن اِن یا ایپ ضروری نہیں، عام فون براؤزر کافی ہے۔</p>'
     '<p><b>جنرل پولیس ویریفکیشن</b> بھی اسی طرح چیک ہوتی ہے۔ اس کے QR کوڈ کو اسکین کریں، شناختی کارڈ نمبر اور جواب لکھیں اور نتیجہ پڑھیں۔ اس حصے میں دی گئی انفوگرافک ہماری بنائی نمونہ تصویر ہے، اس پر کوئی اصل نام یا نمبر نہیں۔</p>'
     '<p>سرٹیفیکیٹ صرف اسی دفتر کو دکھائیں جس نے مانگا ہو۔ QR کوڈ اور شناختی کارڈ نمبر مل کر آپ کی ذاتی تفصیل کھول دیتے ہیں، اس لیے سرٹیفیکیٹ کی تصویر سوشل میڈیا یا پبلک گروپس میں نہ ڈالیں۔</p>'),
    ("ویریفکیشن صفحہ کیا دکھاتا ہے: نام، میعاد اور تفصیل",
     '<p>پنجاب پولیس کا ویریفکیشن صفحہ سرٹیفیکیٹ ہولڈر کی تصویر، نام، والد کا نام، شناختی کارڈ، مقصد، پاسپورٹ کی تفصیل، ملک اور قیام کی مدت، پولیس ریکارڈ کی حالت، اور میعاد کی تاریخ کے ساتھ اصل ہونے کا بیان دکھاتا ہے۔ استعمال سے پہلے ہر سطر کاغذی سرٹیفیکیٹ سے ملائیں۔</p>'
     '<p>بعض سطریں سرٹیفیکیٹ کی قسم کے مطابق تھوڑی مختلف ہو سکتی ہیں، اس لیے نیچے کا جدول عملی چیک لسٹ سمجھیں، سرکاری فہرست نہیں۔</p>'
     '<div class="guide-table-wrap"><table class="guide-table"><thead><tr><th scope="col">ویریفکیشن صفحے پر</th><th scope="col">کیا چیک کریں</th></tr></thead><tbody>'
     '<tr><td>تصویر، نام اور والد کا نام</td><td>تصویر آپ کی ہو اور ہجے شناختی کارڈ اور پاسپورٹ سے بالکل ملیں۔</td></tr>'
     '<tr><td>شناختی کارڈ نمبر</td><td>آپ کے لکھے نمبر اور کاغذی سرٹیفیکیٹ کے نمبر سے ملے۔</td></tr>'
     '<tr><td>پاسپورٹ نمبر اور اجرا کی تفصیل</td><td>پاسپورٹ سے ملے۔ یہ سطر کریکٹر سرٹیفیکیٹ پر آتی ہے جس کے لیے پاسپورٹ چاہیے۔</td></tr>'
     '<tr><td>مقصد اور ملک</td><td>وہی وجہ اور ملک ہو جس کے لیے آپ نے اپلائی کیا، مثلاً نوکری یا ویزا۔</td></tr>'
     '<tr><td>قیام کی جگہ اور مدت</td><td>پاکستان میں قیام کی جگہ اور مدت کی تاریخیں دیکھیں۔</td></tr>'
     '<tr><td>ریکارڈ کی حالت</td><td>جو لکھا ہے وہی پڑھیں کہ ریکارڈ ملا یا نہیں۔</td></tr>'
     '<tr><td>میعاد کی تاریخ</td><td>فائل جمع کروانے کے دن تک آگے کی تاریخ ہو۔</td></tr></tbody></table></div>'
     '<p>اگر کوئی سطر غلط لگے تو سرٹیفیکیٹ کہیں جمع نہ کروائیں۔ نیچے عام مسائل والے حصے میں اگلا قدم بتایا ہے۔</p>'),
    ("سرٹیفیکیٹ کی میعاد: 180 دن آپ کی فائل کے لیے کیوں اہم ہیں",
     '<p>پنجاب پولیس کریکٹر سرٹیفیکیٹ جاری ہونے کی تاریخ سے 180 دن کے لیے درست ہوتا ہے، اور میعاد کی تاریخ سرٹیفیکیٹ پر چھپی اور ویریفکیشن صفحے پر نظر آتی ہے۔ سفارت خانہ، آجر یا یونیورسٹی طے کرتی ہے کہ سرٹیفیکیٹ کتنا تازہ چاہیے، اس لیے جمع کروانے کی تاریخ کے قریب اپلائی کریں۔</p>'
     '<p>روزمرہ کام میں سب سے زیادہ سوال میعاد کی تاریخ کا آتا ہے۔ لوگ سرٹیفیکیٹ جلدی لے لیتے ہیں، ویزا اپائنٹمنٹ کا انتظار کرتے ہیں، اور پھر پتا چلتا ہے کہ 180 دن گزر چکے۔</p>'
     '<ul><li><b>تاریخ کہاں ہے:</b> چھپے سرٹیفیکیٹ پر، اور ویریفکیشن صفحے کے اصل ہونے والے بیان میں۔</li>'
     '<li><b>گنتی کیسے ہوتی ہے:</b> اجرا کی تاریخ سے 180 دن، کوریئر سے ملنے کے دن سے نہیں۔</li>'
     '<li><b>اپائنٹمنٹ سے پہلے:</b> میعاد اور جمع کروانے کی تاریخ کے درمیان دن گنیں۔ سرٹیفیکیٹ پہلے ختم ہو رہا ہو تو نئی درخواست کی منصوبہ بندی کریں۔</li>'
     '<li><b>پہلے ہی ختم ہو چکا:</b> جس دفتر نے مانگا اس سے پوچھیں کہ پرانا قبول ہے یا نہیں۔ نہیں تو نیا سرٹیفیکیٹ چاہیے۔</li></ul>'
     '<p>جنرل پولیس ویریفکیشن بھی 180 دن کے لیے درست ہے۔ جو دستاویز آپ کے پاس ہو اس کی تاریخ دیکھیں۔</p>' + _VP_CTA_MID),
    ("کریکٹر سرٹیفیکیٹ اور جنرل پولیس ویریفکیشن کا فرق",
     '<p>پولیس کریکٹر سرٹیفیکیٹ پاکستان سے باہر استعمال کے لیے ہے، مثلاً ویزا، بیرون ملک نوکری اور امیگریشن، اور اس کے لیے پاسپورٹ چاہیے۔ جنرل پولیس ویریفکیشن پاکستان کے اندر، جیسے نوکری، کرایہ دار رجسٹریشن اور اسلحہ لائسنس، کے لیے ہے۔ سفارت خانے کریکٹر سرٹیفیکیٹ مانگتے ہیں۔ دونوں 180 دن کے لیے درست ہیں۔</p>'
     '<div class="guide-table-wrap"><table class="guide-table"><thead><tr><th scope="col">نکتہ</th><th scope="col">پولیس کریکٹر سرٹیفیکیٹ</th><th scope="col">جنرل پولیس ویریفکیشن</th></tr></thead><tbody>'
     '<tr><td>بنیادی استعمال</td><td>ویزا، بیرون ملک نوکری، امیگریشن</td><td>پاکستان میں نوکری، کرایہ دار رجسٹریشن اور اسلحہ لائسنس</td></tr>'
     '<tr><td>پاسپورٹ</td><td>ضروری</td><td>پاکستان کے اندر استعمال کے لیے ضروری نہیں</td></tr>'
     '<tr><td>سفارت خانوں میں قبول</td><td>جی ہاں، سفارت خانے یہی مانگتے ہیں</td><td>نہیں</td></tr>'
     '<tr><td>چیک کرنے کا طریقہ</td><td>QR کوڈ اسکین، شناختی کارڈ اور جواب</td><td>QR کوڈ اسکین، شناختی کارڈ اور جواب</td></tr>'
     '<tr><td>درخواست گزار بیرون ملک</td><td>رشتہ دار اتھارٹی لیٹر کے ساتھ اپلائی کرتا ہے</td><td>بیرون ملک سے اپلائی ہو سکتا ہے، صرف پاکستان میں درست</td></tr><tr><td>میعاد</td><td>اجرا سے 180 دن</td><td>اجرا سے 180 دن</td></tr></tbody></table></div>'
     '<p>غلط سرٹیفیکیٹ بنوانے سے فیس اور وقت ضائع ہوتا ہے۔ دستاویزات اور مراحل کے لیے ہماری <a href="/ur/guides/punjab-police-character-certificate-online/">پولیس کریکٹر سرٹیفیکیٹ آن لائن اپلائی گائیڈ</a> اور صرف پاکستان کے لیے <a href="/ur/services/general-police-verification/">جنرل پولیس ویریفکیشن سروس</a> دیکھیں۔</p>'),
    ("سرٹیفیکیٹ چیک نہ ہو یا مسترد ہو: عام وجوہات",
     '<p>پنجاب پولیس کا سرٹیفیکیٹ اس وقت چیک نہیں ہوتا جب شناختی کارڈ نمبر غلط لکھا ہو، جمع کا جواب غلط ہو، QR کوڈ خراب ہو، یا تفصیل پاسپورٹ سے مختلف ہو۔ نام یا پاسپورٹ نمبر غلط ہو تو عموماً نئی درخواست چاہیے، اس لیے جمع کروانے سے پہلے ہر سطر دیکھ لیں۔</p>'
     '<ul><li><b>غلط شناختی کارڈ نمبر:</b> اسی شخص کا نمبر لکھیں جس کے نام سرٹیفیکیٹ بنا ہے، کسی رشتہ دار کا نہیں۔</li>'
     '<li><b>غلط جواب:</b> صفحے سے نیا سوال لیں اور دوبارہ کوشش کریں۔</li>'
     '<li><b>خراب یا دھندلا QR کوڈ:</b> اصل کاغذی سرٹیفیکیٹ یا اس کا صاف پرنٹ اسکین کریں۔</li>'
     '<li><b>صفحہ نہ کھلنا:</b> کچھ دیر بعد یا دوسرے انٹرنیٹ پر کوشش کریں۔</li>'
     '<li><b>تفصیل پاسپورٹ یا شناختی کارڈ سے مختلف:</b> سرٹیفیکیٹ جمع نہ کروائیں۔ ہمارے تجربے میں نام یا پاسپورٹ نمبر کی غلطی پر درست تفصیل کے ساتھ دوبارہ درخواست دینا پڑتی ہے۔</li>'
     '<li><b>میعاد ختم:</b> تاریخ گزر چکی ہو تو نیا سرٹیفیکیٹ چاہیے، الا یہ کہ مانگنے والا دفتر کچھ اور کہے۔</li>'
     '<li><b>غلط قسم:</b> سفارت خانے کریکٹر سرٹیفیکیٹ مانگتے ہیں، جنرل پولیس ویریفکیشن نہیں۔</li></ul>'
     '<p>صفحے کی تفصیل کاغذی سرٹیفیکیٹ سے نہ ملے تو سرٹیفیکیٹ کہیں استعمال کرنے سے پہلے جاری کرنے والے پولیس دفتر سے رابطہ کریں۔</p>'
     '<h3>جب سفارت خانہ نیشنل پولیس بیورو کا سرٹیفیکیٹ مانگے</h3>'
     '<p>ہر سفارت خانہ نہیں مانگتا، مگر کچھ مانگتے ہیں۔ اس صورت میں شہری پہلے پنجاب پولیس سے کریکٹر سرٹیفیکیٹ لیتا ہے، پھر اسے نیشنل پولیس بیورو کو دیتا ہے، اور بیورو اس کی بنیاد پر دوسرا کریکٹر سرٹیفیکیٹ جاری کرتا ہے۔ وہ دوسرا سرٹیفیکیٹ سفارت خانے میں جمع ہوتا ہے۔</p>'
     '<p>دستک نیشنل پولیس بیورو کا سرٹیفیکیٹ نہیں بناتی اور اس مرحلے میں کوئی مدد نہیں دیتی۔ اپلائی کرنے سے پہلے اپنے سفارت خانے سے پوچھیں کہ کون سا سرٹیفیکیٹ چاہیے۔ اگست 2026 کی خبروں کے مطابق وفاقی حکومت نے قومی آن لائن پولیس کلیئرنس سسٹم کی منظوری دی ہے، اس لیے موجودہ طریقے کے لیے سرکاری اعلانات دیکھتے رہیں۔</p>'),
    ("نیا سرٹیفیکیٹ چاہیے؟ رجسٹرڈ فیسیلیٹیٹر کے ساتھ اپلائی کریں",
     '<p>پنجاب میں نیا پولیس کریکٹر سرٹیفیکیٹ یا جنرل پولیس ویریفکیشن چاہنے والے پہلے دستک کو واٹس ایپ پر پیغام کریں۔ ہم سروس کی تصدیق کر کے آپ کی طرف سے بکنگ کرتے ہیں، اور اس کے بعد دستاویزات مانگتے ہیں۔ ہم بلا تاخیر درخواست جمع کراتے ہیں اور محکمہ عموماً 3–5 کام کے دن لیتا ہے۔</p>'
     '<p>کبھی 24 گھنٹوں میں بھی ہو جاتا ہے، مگر حتمی وقت محکمے پر منحصر ہے۔ منظوری کے بعد سرٹیفیکیٹ کوریئر سے بھیجا جاتا ہے، اس لیے ڈیلیوری آپ کے پتے پر منحصر ہے۔</p>'
     '<ol><li><b>واٹس ایپ پر پیغام کریں</b> اور بتائیں کون سا سرٹیفیکیٹ چاہیے اور آپ پنجاب میں ہیں یا بیرون ملک۔</li>'
     '<li><b>ہم سروس اور علاقہ کی تصدیق کرتے ہیں</b> اور آپ کی طرف سے بکنگ کرتے ہیں۔</li>'
     '<li><b>پھر ہم واٹس ایپ پر دستاویزات مانگتے ہیں</b> اور جمع کروانے سے پہلے محکمے کے قواعد کے مطابق جانچتے ہیں۔</li>'
     '<li><b>آپ سرکاری سسٹم کا بنایا PSID ادا کرتے ہیں۔</b> کبھی کسی ذاتی اکاؤنٹ میں رقم نہ بھیجیں۔</li>'
     '<li><b>سرٹیفیکیٹ کوریئر سے آتا ہے۔</b> اسی دن اس کا QR کوڈ اسکین کر کے ہر سطر چیک کریں۔</li></ol>'
     '<p>بیرون ملک سے اپلائی کر رہے ہیں؟ پنجاب میں آپ کا خونی رشتہ دار اتھارٹی لیٹر کے ساتھ آپ کی طرف سے درخواست دیتا ہے۔ <a href="/ur/guides/punjab-police-character-certificate-online/#s4">اتھارٹی لیٹر کے قواعد</a> ہماری اپلائی گائیڈ میں ہیں۔ فیسیلیٹیٹر کوڈ کیسے کام کرتا ہے، یہ <a href="/ur/guides/what-is-maryam-ki-dastak-facilitator-code/">فیسیلیٹیٹر کوڈ گائیڈ</a> میں پڑھیں۔</p>'
     '<p>بکنگ کی تفصیل کے لیے <a href="/ur/services/character-certificate/">پولیس کریکٹر سرٹیفیکیٹ سروس</a> دیکھیں۔</p>' + _VP_CTA_END),
]
_VP_FAQS = [
    ("پنجاب میں پولیس کریکٹر سرٹیفیکیٹ آن لائن کیسے چیک کریں؟",
     "سرٹیفیکیٹ پر چھپا QR کوڈ فون سے اسکین کریں۔ صفحہ ہولڈر کا شناختی کارڈ نمبر اور ایک چھوٹا جمع کا سوال مانگتا ہے۔ دونوں لکھ کر Submit دبائیں۔ نتیجے کے صفحے پر سرٹیفیکیٹ کی تفصیل اور میعاد کی تاریخ آتی ہے جسے آپ کاغذی کاپی سے ملاتے ہیں۔"),
    ("پولیس کریکٹر سرٹیفیکیٹ کا QR کوڈ کیا کھولتا ہے؟",
     "QR کوڈ پنجاب پولیس کا ویریفکیشن صفحہ کھولتا ہے۔ ہولڈر کا شناختی کارڈ نمبر اور جواب لکھنے کے بعد صفحہ تصویر، نام، پاسپورٹ کی تفصیل، مقصد، ریکارڈ کی حالت اور میعاد کی تاریخ کے ساتھ اصل ہونے کا بیان دکھاتا ہے۔"),
    ("ویریفکیشن صفحہ شناختی کارڈ نمبر اور جمع کا سوال کیوں مانگتا ہے؟",
     "شناختی کارڈ نمبر سے صرف وہی تفصیل کھول سکتا ہے جو ہولڈر کا نمبر جانتا ہو۔ جمع کا سوال کیپچا ہے، یعنی چھوٹا ٹیسٹ جو بتاتا ہے کہ صفحہ انسان استعمال کر رہا ہے، پروگرام نہیں۔ سوال صاف نہ پڑھا جائے تو نیا سوال لے لیں۔"),
    ("پولیس کریکٹر سرٹیفیکیٹ کتنے دن درست رہتا ہے؟",
     "پولیس کریکٹر سرٹیفیکیٹ جاری ہونے کی تاریخ سے 180 دن درست رہتا ہے۔ میعاد سرٹیفیکیٹ پر چھپی ہوتی ہے اور ویریفکیشن صفحے پر بھی میعاد کی تاریخ نظر آتی ہے۔ جس سفارت خانے یا آجر نے مانگا، وہی طے کرتا ہے کہ سرٹیفیکیٹ کتنا تازہ چاہیے۔"),
    ("کیا کریکٹر سرٹیفیکیٹ کی میعاد ختم ہوتی ہے؟",
     "جی ہاں۔ اجرا کی تاریخ سے 180 دن بعد سرٹیفیکیٹ کی میعاد ختم ہو جاتی ہے۔ ویزا اپائنٹمنٹ یا نوکری میں جمع کروانے سے پہلے میعاد کی تاریخ دیکھیں۔ پہلے ختم ہو رہی ہو تو مانگنے والے دفتر سے پوچھیں کہ پرانا قبول ہے، یا نئی درخواست کی منصوبہ بندی کریں۔"),
    ("کیا کریکٹر سرٹیفیکیٹ اور جنرل پولیس ویریفکیشن ایک ہی ہیں؟",
     "نہیں۔ پولیس کریکٹر سرٹیفیکیٹ پاکستان سے باہر استعمال کے لیے ہے اور اس کے لیے پاسپورٹ چاہیے۔ جنرل پولیس ویریفکیشن پاکستان کے اندر، جیسے نوکری، کرایہ دار رجسٹریشن اور اسلحہ لائسنس، کے لیے ہے۔ سفارت خانے کریکٹر سرٹیفیکیٹ مانگتے ہیں، جنرل پولیس ویریفکیشن نہیں۔"),
    ("کیا جنرل پولیس ویریفکیشن بھی اسی طرح چیک ہوتی ہے؟",
     "جی ہاں۔ جنرل پولیس ویریفکیشن کا QR کوڈ اسکین کریں، ہولڈر کا شناختی کارڈ نمبر اور جواب لکھیں، پھر Submit دبائیں۔ نتیجے کا صفحہ اسی طرح کھلتا ہے اور آپ تفصیل کاغذی دستاویز سے ملاتے ہیں۔"),
    ("صفحے کی تفصیل میرے سرٹیفیکیٹ سے نہ ملے تو کیا کروں؟",
     "سرٹیفیکیٹ جمع نہ کروائیں۔ اپنے شناختی کارڈ نمبر اور پاسپورٹ کے مطابق نام کے ہجے چیک کریں۔ فرق حقیقی ہو تو جاری کرنے والے پولیس دفتر سے رابطہ کریں۔ ہمارے تجربے میں غلط تفصیل پر عموماً نئی درخواست دینا پڑتی ہے۔"),
    ("کیا سفارت خانے نیشنل پولیس بیورو کا سرٹیفیکیٹ مانگتے ہیں؟",
     "ہر سفارت خانہ نہیں مانگتا، مگر کچھ مانگتے ہیں۔ شہری پہلے پنجاب پولیس کا سرٹیفیکیٹ لیتا ہے، پھر اسے نیشنل پولیس بیورو کو دیتا ہے جو اس کی بنیاد پر دوسرا سرٹیفیکیٹ جاری کرتا ہے۔ دستک یہ مرحلہ نہیں کرتی، اس لیے پہلے اپنے سفارت خانے سے پوچھیں۔"),
    ("police character certificate online check karne ka tarika kya hai؟",
     "سرٹیفیکیٹ پر چھپا QR کوڈ فون سے اسکین کریں۔ صفحے پر ہولڈر کا شناختی کارڈ نمبر لکھیں اور چھوٹا سا جمع کا سوال حل کریں، پھر Submit دبائیں۔ نتیجے کے صفحے پر تفصیل اور میعاد کی تاریخ آ جاتی ہے۔ ہر سطر اپنے کاغذی سرٹیفیکیٹ سے ملا لیں۔"),
]

def _vp_top(b):
    k = '</div>\n<nav class="guide-contents'
    assert b.count(k) == 1
    return b.replace(k, '</div>' + _VP_CTA_TOP + '\n<nav class="guide-contents', 1)

PAGES.append(dict(
    path=f"/guides/{_VP_SLUG}/", kind="guide", main_class="service-detail page-shell", en_title="Verify Police Character Certificate Online in Punjab (QR)",
    title="پولیس کریکٹر سرٹیفیکیٹ آن لائن چیک پنجاب (QR)",
    desc="پنجاب پولیس کریکٹر سرٹیفیکیٹ آن لائن چیک کریں: QR کوڈ اسکین کریں، شناختی کارڈ نمبر اور جواب لکھیں، میعاد کی تاریخ دیکھیں۔ میعاد 180 دن۔",
    h1="پنجاب پولیس کریکٹر سرٹیفیکیٹ آن لائن چیک کرنے کا طریقہ", eyebrow='<p class="eyebrow">پنجاب پولیس گائیڈ</p>',
    og=f"/assets/{_VP_SLUG}-dastak-90807-og.jpg?v=2", og_alt=_VP_HERO_ALT,
    date="2026-12-23", published="2026-12-23",
    meta="اپ ڈیٹ: 23 دسمبر 2026 · قواعد کی جانچ: 23 دسمبر 2026 · تحریر: محمد عثمان، رجسٹرڈ فیسیلیٹیٹر",
    crumbs=[("گائیڈز", "/ur/guides/"), ("پولیس سرٹیفیکیٹ چیک کریں", f"/ur/guides/{_VP_SLUG}/")], css=["/assets/guide-extras.css?v=4"],
    body=_vp_top(guide_body(
        "پنجاب پولیس کریکٹر سرٹیفیکیٹ آن لائن چیک کرنے کے لیے سرٹیفیکیٹ پر چھپا QR کوڈ اسکین کریں، ہولڈر کا شناختی کارڈ نمبر اور صفحے پر آیا چھوٹا جمع کا جواب لکھیں، اور Submit دبائیں۔ نتیجے کے صفحے پر تفصیل، ریکارڈ کی حالت اور میعاد کی تاریخ آتی ہے۔ جنرل پولیس ویریفکیشن بھی اسی طرح چیک ہوتی ہے۔",
        _VP_SEC,
        hero=(f"/assets/{_VP_SLUG}-dastak-90807.webp?v=2", _VP_HERO_ALT),
        related=(R["character_guide"], R["character"], ("/ur/services/general-police-verification/", "جنرل پولیس ویریفکیشن", "پاکستان کے اندر نوکری اور داخلے کے لیے"), ("/ur/guides/what-is-maryam-ki-dastak-facilitator-code/", "فیسیلیٹیٹر کوڈ گائیڈ", "کوڈ 90807 کیسے کام کرتا ہے"), ("/ur/how-it-works/", "بکنگ کا طریقہ", "رجسٹرڈ فیسیلیٹیٹر کے ساتھ مراحل"), R["faq"]),
        sources=(("https://dastak.punjab.gov.pk/", "سرکاری دستک پورٹل"),))),
    faq_h2="پولیس سرٹیفیکیٹ چیک کرنا: اکثر پوچھے جانے والے سوالات",
    faqs=_VP_FAQS,
))

# Hub pages: layout comes from the English page itself (scripts/ur_hub_convert.py).
from ur_hub_convert import convert as _hub_convert  # noqa: E402
# Click-to-load videos on the renewal-from-abroad guide: placed at the end of the steps section.
# Fee calculator video: player on the renewal guide, text link only on the renewal service page.
for _p in PAGES:
    if _p["path"] == "/guides/punjab-driving-license-renewal-online/":
        _i = _p["body"].find('پنجاب میں ڈرائیونگ لائسنس کی تجدید کی فیس: 1 سے 5 سال' + "</h2>")
        if _i < 0:
            raise SystemExit("[build_urdu] fee video: fee heading not found")
        _j = _p["body"].index("</section>", _i)
        _p["body"] = _p["body"][:_j] + '<h3>ویڈیو: اپنی تجدید فیس کا اندازہ دیکھیں</h3><p>یہ مختصر اردو ویڈیو بتاتی ہے کہ ہمارے <a href="/ur/calculators/tools/punjab-driving-license-fee-calculator">ڈرائیونگ لائسنس فیس کیلکولیٹر</a> سے اندازہ کیسے لگائیں۔</p><figure class="guide-video"><button type="button" class="guide-video-play" data-video="Bb73EZ5Lycg" aria-label="ویڈیو چلائیں: لائسنس تجدید فیس کا اندازہ"><img src="/assets/punjab-driving-license-renewal-fee-calculator-video-dastak-90807-thumb.webp" width="640" height="360" loading="lazy" decoding="async" alt=""><span class="gv-icon" aria-hidden="true"></span></button><figcaption>فیس کیلکولیٹر پر ہماری مختصر ویڈیو دیکھیں۔ <a href="https://www.youtube.com/shorts/Bb73EZ5Lycg" target="_blank" rel="noopener">یوٹیوب پر دیکھیں</a></figcaption></figure>' + _p["body"][_j:] + '<script src="/assets/guide-video.js?v=1" defer></script>'
        _p["css"] = list(_p.get("css", [])) + ['/assets/guide-video.css?v=1']
    elif _p["path"] == "/services/renewal-of-regular-license/":
        _i = _p["body"].index('class="service-module fee-module"')
        _j = _p["body"].index("</section>", _i)
        _p["body"] = _p["body"][:_j] + '<p><a href="https://www.youtube.com/shorts/Bb73EZ5Lycg" target="_blank" rel="noopener">فیس کیلکولیٹر استعمال کرنے کی مختصر ویڈیو دیکھیں</a></p>' + _p["body"][_j:]


GUIDE_VIDEOS = {
    "/guides/how-to-track-driving-license-in-punjab/": [
        "مرحلہ 2: پاکستان پوسٹ UMS پر لائسنس کی ڈیلیوری ٹریک کریں",
        "<div class=\"guide-video-notes\"><h3>ویڈیو: پنجاب ڈرائیونگ لائسنس کارڈ کیسے ٹریک کریں</h3><p>یہ مختصر اردو ویڈیو بتاتی ہے کہ لائسنس کارڈ کہاں پہنچا ہے، یہ کیسے دیکھیں:</p><ol><li>DLIMS ٹریکنگ صفحہ کھولیں اور شناختی کارڈ نمبر بغیر ڈیش کے لکھیں۔</li><li>اسٹیٹس Dispatched ہو تو ٹریکنگ نمبر کاپی کریں۔</li><li>یہ نمبر پاکستان پوسٹ کے ٹریکنگ صفحے پر ڈالیں۔</li><li>کارڈ نہ ملے تو اپنے متعلقہ پوسٹ آفس سے، پھر ضلع کے ٹریفک آفس سے پتا کریں۔</li></ol></div><figure class=\"guide-video\"><button type=\"button\" class=\"guide-video-play\" data-video=\"Cio0YxYUEfc\" aria-label=\"ویڈیو چلائیں: لائسنس کارڈ کیسے ٹریک کریں\"><img src=\"/assets/punjab-driving-license-tracking-video-dastak-90807-thumb.webp\" width=\"640\" height=\"360\" loading=\"lazy\" decoding=\"async\" alt=\"\"><span class=\"gv-icon\" aria-hidden=\"true\"></span></button><figcaption>لائسنس ٹریکنگ پر ہماری مختصر ویڈیو دیکھیں۔ <a href=\"https://www.youtube.com/shorts/Cio0YxYUEfc\" target=\"_blank\" rel=\"noopener\">یوٹیوب پر دیکھیں</a></figcaption></figure><script type=\"application/ld+json\">{\"@context\": \"https://schema.org\", \"@type\": \"VideoObject\", \"name\": \"ویڈیو: پنجاب ڈرائیونگ لائسنس کارڈ کیسے ٹریک کریں\", \"description\": \"DLIMS اور پاکستان پوسٹ سے ڈرائیونگ لائسنس کارڈ ٹریک کرنے پر دستک آن لائن ڈاکومنٹ فیسیلیٹیشن کی مختصر اردو ویڈیو۔\", \"thumbnailUrl\": \"https://www.dastak\\u00390807.com/assets/punjab-driving-license-tracking-video-dastak-\\u00390807-thumb.webp\", \"uploadDate\": \"2026-12-29T17:30:00+05:00\", \"duration\": \"PT43S\", \"embedUrl\": \"https://www.youtube-nocookie.com/embed/Cio0YxYUEfc\", \"inLanguage\": \"ur\"}</script>"
    ],
    "/guides/punjab-police-character-certificate-online/": [
        "پنجاب میں پولیس کریکٹر سرٹیفیکیٹ آن لائن اپلائی کرنے کا طریقہ",
        "<div class=\"guide-video-notes\"><h3>ویڈیو: پنجاب میں پولیس کریکٹر سرٹیفیکیٹ آن لائن</h3><p>یہ مختصر اردو ویڈیو بتاتی ہے کہ سرٹیفیکیٹ کس کو چاہیے اور کیا تیار رکھنا ہے:</p><ol><li>ویزا، نوکری یا بیرون ملک تعلیم کے لیے اکثر اس کی ضرورت ہوتی ہے۔</li><li>دستاویزات: شناختی کارڈ، پاسپورٹ اور سفید پس منظر والی تصویر۔</li><li>بیرون ملک مقیم افراد اتھارٹی لیٹر کے ساتھ خونی رشتہ دار کے ذریعے اپلائی کر سکتے ہیں۔</li><li>اتھارٹی لیٹر پر سفارت خانے کی مہر یا دو معزز افراد کی تصدیق، اور بیرون ملک قیام کی مدت درج ہونی چاہیے۔</li></ol></div><figure class=\"guide-video\"><button type=\"button\" class=\"guide-video-play\" data-video=\"kY2V-vvt3PY\" aria-label=\"ویڈیو چلائیں: پنجاب میں پولیس کریکٹر سرٹیفیکیٹ\"><img src=\"/assets/police-character-certificate-punjab-video-dastak-90807-thumb.webp\" width=\"640\" height=\"360\" loading=\"lazy\" decoding=\"async\" alt=\"\"><span class=\"gv-icon\" aria-hidden=\"true\"></span></button><figcaption>پولیس کریکٹر سرٹیفیکیٹ پر ہماری مختصر ویڈیو دیکھیں۔ <a href=\"https://www.youtube.com/shorts/kY2V-vvt3PY\" target=\"_blank\" rel=\"noopener\">یوٹیوب پر دیکھیں</a></figcaption></figure><script type=\"application/ld+json\">{\"@context\": \"https://schema.org\", \"@type\": \"VideoObject\", \"name\": \"پنجاب میں پولیس کریکٹر سرٹیفیکیٹ آن لائن\", \"description\": \"پنجاب پولیس کریکٹر سرٹیفیکیٹ آن لائن اپلائی کرنے پر دستک آن لائن ڈاکومنٹ فیسیلیٹیشن کی مختصر اردو ویڈیو۔\", \"thumbnailUrl\": \"https://www.dastak\\u00390807.com/assets/police-character-certificate-punjab-video-dastak-\\u00390807-thumb.webp\", \"uploadDate\": \"2026-12-28T21:29:11+05:00\", \"duration\": \"PT32S\", \"embedUrl\": \"https://www.youtube-nocookie.com/embed/kY2V-vvt3PY\", \"inLanguage\": \"ur\"}</script>",
    ],
    "/guides/duplicate-driving-license-punjab-online/": [
        "دستک کے ذریعے ڈپلیکیٹ ڈرائیونگ لائسنس کے مراحل",
        "<div class=\"guide-video-notes\"><h3>ویڈیو: پنجاب میں ڈرائیونگ لائسنس گم ہو جائے تو</h3><p>یہ مختصر اردو ویڈیو بتاتی ہے کہ لائسنس گم ہو جائے تو کیا کریں:</p><ol><li>سب سے پہلے آن لائن گمشدگی رپورٹ بنوائیں۔</li><li>پھر پنجاب میں کہیں سے بھی ڈپلیکیٹ لائسنس کے لیے آن لائن اپلائی کریں۔</li><li>اگر لائسنس ختم ہو چکا ہے یا ایک سال سے کم باقی ہے تو تجدید کروائیں۔</li><li>بیرون ملک ہوں تو کارڈ کوریئر سے پاکستان میں آپ کے دیے ہوئے پتے پر بھیجا جاتا ہے۔</li></ol></div><figure class=\"guide-video\"><button type=\"button\" class=\"guide-video-play\" data-video=\"eBRPI87e6MQ\" aria-label=\"ویڈیو چلائیں: ڈرائیونگ لائسنس گم ہو جائے تو\"><img src=\"/assets/lost-driving-license-punjab-video-dastak-90807-thumb.webp\" width=\"640\" height=\"360\" loading=\"lazy\" decoding=\"async\" alt=\"\"><span class=\"gv-icon\" aria-hidden=\"true\"></span></button><figcaption>گم شدہ ڈرائیونگ لائسنس پر ہماری مختصر ویڈیو دیکھیں۔ <a href=\"https://www.youtube.com/shorts/eBRPI87e6MQ\" target=\"_blank\" rel=\"noopener\">یوٹیوب پر دیکھیں</a></figcaption></figure><script type=\"application/ld+json\">{\"@context\": \"https://schema.org\", \"@type\": \"VideoObject\", \"name\": \"پنجاب میں ڈرائیونگ لائسنس گم ہو جائے تو\", \"description\": \"پنجاب میں گم شدہ ڈرائیونگ لائسنس اور ڈپلیکیٹ لائسنس پر دستک آن لائن ڈاکومنٹ فیسیلیٹیشن کی مختصر اردو ویڈیو۔\", \"thumbnailUrl\": \"https://www.dastak\\u00390807.com/assets/lost-driving-license-punjab-video-dastak-\\u00390807-thumb.webp\", \"uploadDate\": \"2026-12-29T11:06:05+05:00\", \"duration\": \"PT42S\", \"embedUrl\": \"https://www.youtube-nocookie.com/embed/eBRPI87e6MQ\", \"inLanguage\": \"ur\"}</script>",
    ],
    "/guides/punjab-driving-license-renewal-from-abroad/": [
        "بیرون ملک سے پنجاب ڈرائیونگ لائسنس آن لائن رینیو کرنے کا طریقہ",
        "<div class=\"guide-video-notes\"><h3>ویڈیو: بیرون ملک سے پنجاب لائسنس کی تجدید</h3><p>یہ مختصر اردو ویڈیو اوورسیز پاکستانیوں کو بیرون ملک سے لائسنس تجدید کا طریقہ بتاتی ہے:</p><ol><li>اگر لائسنس ختم ہوئے 5 سال سے کم ہوئے ہیں تو آن لائن تجدید ہو سکتی ہے۔ 5 سال یا اس سے زیادہ ہونے پر بیرون ملک سے تجدید ممکن نہیں۔</li><li>پہلے ہمیں واٹس ایپ کریں اور اپنی مطلوبہ سروس بتائیں۔</li><li>ہم تصدیق کر کے درخواست بک کرتے ہیں، پھر آپ دستاویزات بھیجتے ہیں، مثلاً شناختی کارڈ، لائسنس اور تصویر۔</li><li>تجدید شدہ کارڈ پنجاب میں آپ کے گھر والوں کے پتے پر پہنچایا جاتا ہے۔</li></ol></div><figure class=\"guide-video\"><button type=\"button\" class=\"guide-video-play\" data-video=\"TYedUFxhU8w\" aria-label=\"ویڈیو چلائیں: بیرون ملک سے لائسنس کی تجدید\"><img src=\"/assets/punjab-driving-license-renewal-from-abroad-overseas-pakistanis-dastak-90807-v2-thumb.webp\" width=\"640\" height=\"357\" loading=\"lazy\" decoding=\"async\" alt=\"\"><span class=\"gv-icon\" aria-hidden=\"true\"></span></button><figcaption>بیرون ملک سے لائسنس کی تجدید پر ہماری مختصر ویڈیو دیکھیں۔ <a href=\"https://www.youtube.com/shorts/TYedUFxhU8w\" target=\"_blank\" rel=\"noopener\">یوٹیوب پر دیکھیں</a></figcaption></figure><script type=\"application/ld+json\">{\"@context\": \"https://schema.org\", \"@type\": \"VideoObject\", \"name\": \"ویڈیو: بیرون ملک سے پنجاب لائسنس کی تجدید\", \"description\": \"یہ مختصر اردو ویڈیو اوورسیز پاکستانیوں کو بیرون ملک سے لائسنس تجدید کا طریقہ بتاتی ہے: اگر لائسنس ختم ہوئے 5 سال سے کم ہوئے ہیں تو آن لائن تجدید ہو سکتی ہے۔ 5 سال یا اس سے زیادہ ہونے پر بیرون ملک سے تجدید ممکن نہیں۔\", \"thumbnailUrl\": \"https://www.dastak\\u00390807.com/assets/punjab-driving-license-renewal-from-abroad-overseas-pakistanis-dastak-\\u00390807-v2-thumb.webp\", \"uploadDate\": \"2026-12-25T16:00:00+05:00\", \"duration\": \"PT23S\", \"embedUrl\": \"https://www.youtube-nocookie.com/embed/TYedUFxhU8w\", \"inLanguage\": \"ur\"}</script>"
    ]
}
for _p in PAGES:
    if _p["path"] in GUIDE_VIDEOS:
        _head, _fig = GUIDE_VIDEOS[_p["path"]]
        _i = _p["body"].find(_head + "</h2>")
        if _i < 0:
            raise SystemExit("[build_urdu] video: steps heading not found on " + _p["path"])
        _j = _p["body"].index("</section>", _i)
        _p["body"] = _p["body"][:_j] + _fig + _p["body"][_j:] + '<script src="/assets/guide-video.js?v=1" defer></script>'
        _p["css"] = list(_p.get("css", [])) + ["/assets/guide-video.css?v=1"]


_FC_VIDEO = '<section id="guide-video" class="service-module"><h2>ویڈیو: دستک میں فیسیلیٹیٹر کوڈ کہاں لکھیں؟</h2><p class="answer-block">پنجاب میں مریم کی دستک ایپ میں فیسیلیٹیٹر کوڈ درج کرنے کے لیے اپنی سروس منتخب کریں، ڈور اسٹیپ ڈیلیوری دبائیں، تفصیل، تاریخ، وقت اور پتا درج کریں، پھر Optional لکھے ہوئے خانے میں کوڈ لکھ کر درخواست جمع کریں۔ یہ مختصر اردو ویڈیو یہی ترتیب دکھاتی ہے۔</p><figure class="guide-video"><button type="button" class="guide-video-play" data-video="RTOI4w_A2jg" aria-label="ویڈیو چلائیں: فیسیلیٹیٹر کوڈ کہاں لکھیں"><img src="/assets/facilitator-code-punjab-video-dastak-90807-thumb.webp" width="640" height="360" loading="lazy" decoding="async" alt=""><span class="gv-icon" aria-hidden="true"></span></button><figcaption>فیسیلیٹیٹر کوڈ پر ہماری مختصر ویڈیو دیکھیں۔ <a href="https://www.youtube.com/shorts/RTOI4w_A2jg" target="_blank" rel="noopener">یوٹیوب پر دیکھیں</a></figcaption></figure><div class="guide-video-notes"><ol><li>دستک ایپ کھولیں اور اپنی سروس منتخب کریں۔</li><li>ڈور اسٹیپ ڈیلیوری دبائیں۔</li><li>اپنی تفصیل اور پتا درج کریں۔</li><li>کوڈ والے خانے میں فیسیلیٹیٹر کوڈ لکھیں اور درخواست جمع کریں۔</li><li>اس راستے میں کچھ اپ لوڈ نہیں کرنا؛ باقی کام فیسیلیٹیٹر کرتا ہے۔</li></ol></div></section><script type="application/ld+json">{"@context": "https://schema.org", "@type": "VideoObject", "name": "دستک میں فیسیلیٹیٹر کوڈ کہاں لکھیں؟", "description": "پنجاب میں مریم کی دستک ایپ میں فیسیلیٹیٹر کوڈ کہاں لکھنا ہے، اس پر دستک آن لائن ڈاکومنٹ فیسیلیٹیشن کی مختصر اردو ویڈیو۔", "thumbnailUrl": "https://www.dastak\\u00390807.com/assets/facilitator-code-punjab-video-dastak-\\u00390807-thumb.webp", "uploadDate": "2026-12-31T09:00:00+05:00", "duration": "PT43S", "embedUrl": "https://www.youtube-nocookie.com/embed/RTOI4w_A2jg", "inLanguage": "ur"}</script>'
for _p in PAGES:
    if _p["path"] == _FC[3:]:
        _k = '<nav class="guide-contents'
        _a = '<li><a href="#s1">'
        if _p["body"].count(_k) != 1 or _p["body"].count(_a) != 1:
            raise SystemExit("[build_urdu] facilitator code video: anchor not found")
        _p["body"] = _p["body"].replace(_k, _FC_VIDEO + _k, 1).replace(_a, '<li><a href="#guide-video">ویڈیو: دستک میں فیسیلیٹیٹر کوڈ کہاں لکھیں؟</a></li>' + _a, 1) + '<script src="/assets/guide-video.js?v=1" defer></script>'
        _p["css"] = list(_p.get("css", [])) + ["/assets/guide-video.css?v=1"]


for _p in PAGES:
    if _p["path"] in ("/services/", "/guides/", "/calculators/", "/contact/") or _p["path"] in PHASE2_SERVICES or _p["path"] in PHASE4_PAGES or _p["path"] in PHASE5_PAGES:
        _h = _hub_convert(_p["path"].strip("/"))
        _p.update(hub_en=True, raw=True, main_class=_h["main_class"], body=_h["body"], faqs=_h["faqs"],
                  css=_h["css"], js=_h["js"], h1=re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", _h["body"], re.S).group(1)))


for _p in PAGES:
    _d = UR_DATES.get(_p["path"])
    if _d:
        _p.setdefault("published", _p.get("date", UPDATED))  # keep datePublished unchanged
        _p["date"] = _d
        _p.setdefault("meta", f"آخری اپ ڈیٹ: {ur_date(_d)} · تحریر: محمد عثمان، رجسٹرڈ فیسیلیٹیٹر")
_unknown = sorted(set(UR_DATES) - {_p["path"] for _p in PAGES})
if _unknown:
    raise SystemExit(f"scripts/ur_dates.json has paths that are not Urdu pages: {_unknown}")


from form_b_link import add as form_b_link  # noqa: E402
from form_f_link import add as form_f_link  # noqa: E402


def main(out_root=None):
    for p in PAGES:
        out_dir = os.path.join(out_root or ROOT, "ur", p["path"].strip("/"))
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(sync_schema(form_f_link(form_b_link(fix_bidi(page(p)), "ur", p["path"]), "ur", p["path"])))
    print(f"Built {len(PAGES)} Urdu pages")


if __name__ == "__main__":
    import sys
    # --out DIR writes to DIR/ur/... instead of the repo (used by scripts/check_urdu_drift.py)
    main(sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None)
