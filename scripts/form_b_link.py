"""One place for the short link to the Form B pre-fill tool on licence pages.

build_urdu.py calls add() for the Urdu pages. The English pages are static, so run
`python3 scripts/form_b_link.py` once to add the same line to them. Running it again changes nothing.
"""
import os
import re

MARK = 'class="form-b-link"'
PAGES = (
    "citizen-tools",
    "guides/punjab-driving-license-renewal-online",
    "guides/learner-license-punjab-online",
    "guides/driving-license-application-rejected-punjab",
    "services/renewal-of-regular-license",
    "services/learner-driving-license",
    "services/renewal-of-learners-driving-license",
    "faqs",
    "services",
    "gujar-khan",
    "rawalpindi",
)


def line(lang, hub):
    url = "/%s/citizen-tools/driving-license-form-b/" % lang
    if lang == "ur":
        text = 'میڈیکل فارم چاہیے؟ <a href="%s">ڈرائیونگ لائسنس میڈیکل فارم بی آن لائن بھریں اور پرنٹ کریں</a>۔' % url
    else:
        text = 'Need the medical form? <a href="%s">Fill and print the driving license medical Form B online</a>.' % url
    return '<p %s>%s</p>' % (' class="tp-lead form-b-link"'.strip() if hub else MARK, text)


def add(html, lang, page):
    """Return the page with the link added after the part that talks about the medical certificate."""
    page = page.strip("/")
    if page not in PAGES or MARK in html or 'form-b-link"' in html:
        return html
    start = html.index("<main")
    hub = page == "citizen-tools"
    # Pages where the line goes at the end of one section, found by what follows it.
    before = {"faqs": 'id="category-3"', "services": 'id="police"', "gujar-khan": "fee-module", "rawalpindi": "fee-module"}
    if page in before:
        at = html.rindex("</section>", start, html.index(before[page], start))
    elif hub:
        at = html.index("</p>", html.index('class="tp-lead"', start)) + 4
    elif page.endswith("rejected-punjab"):
        at = html.index("</p>", html.index("medical-form-b-dastak-90807.pdf", start)) + 4
    else:
        word = re.compile(r"<li>(?:(?!</li>).)*?(?:[Mm]edical|میڈیکل)", re.S)
        found = word.search(html, start)
        at = re.compile(r"</(ul|ol)>").search(html, found.start()).end()
    return html[:at] + line(lang, hub) + html[at:]


def patch(root, lang):
    for page in PAGES:
        path = os.path.join(root, lang, page, "index.html")
        with open(path, encoding="utf-8", newline="") as f:
            old = f.read()
        new = add(old, lang, page)
        if new != old:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(new)
            print("linked", lang, page)


if __name__ == "__main__":
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    patch(here, "en")


TOOL = {
    "en": ("Free", "Driving License Medical Form B", "Add your CNIC, name and photo, then download or print. For age 50+ or a commercial license.", "Fill Form B"),
    "ur": ("مفت", "ڈرائیونگ لائسنس میڈیکل فارم بی", "شناختی کارڈ نمبر، نام اور تصویر لگائیں، پھر ڈاؤن لوڈ یا پرنٹ کریں۔ 50 سال یا اس سے زیادہ عمر، یا کمرشل لائسنس کے لیے۔", "فارم بی بھریں"),
}


def strip(lang):
    """The Form B strip shown under the fee calculator cards (home and calculators pages)."""
    tag, title, text, button = TOOL[lang]
    return ('<link rel="stylesheet" href="/assets/form-b-strip.css?v=2"><aside class="card fb-strip"><div><span class="fb-strip-tag">%s</span>'
            '<h3>%s</h3><p>%s</p></div><a class="btn y" href="/%s/citizen-tools/driving-license-form-b/">%s %s</a></aside>') % (tag, title, text, lang, button, "&#8598;" if lang == "ur" else "&#8599;")


def after_block(html, opening):
    """Position just after the <div> that starts with `opening` is closed."""
    depth = 0
    for m in re.compile(r"<div\b|</div>").finditer(html, html.index(opening)):
        depth += -1 if m.group() == "</div>" else 1
        if depth == 0:
            return m.end()
    raise ValueError(opening)
