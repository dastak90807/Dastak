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
    if hub:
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
