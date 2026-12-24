"""One place for the links to the Form F tool.

build_urdu.py calls add() for the Urdu pages. The English pages are static, so run
`python3 scripts/form_f_link.py` once to add the same links to them. Running it again changes nothing.
"""
import os
import re

PAGES = ("citizen-tools", "services", "faqs", "gujar-khan", "rawalpindi", "services/motor-vehicle-registration", "downloads")
FORM_PDF = "punjab-excise-vehicle-registration-form-f-dastak-90807.pdf"


def url(lang):
    return "/%s/citizen-tools/vehicle-registration-form-f/" % lang


def add(html, lang, page):
    """Return the page with its link to the Form F tool added."""
    page = page.strip("/")
    if page not in PAGES or url(lang) in html.split("<main", 1)[-1].split("</main>")[0]:
        return html
    start = html.index("<main")
    if lang == "ur":
        text = 'نئی گاڑی رجسٹر کروانی ہے؟ <a href="%s">فارم ایف آن لائن بھریں اور پرنٹ کریں</a>۔' % url(lang)
        button, arrow = "آن لائن بھریں", "&#8598;"
    else:
        text = 'Registering a new vehicle? <a href="%s">Fill and print Form F online</a>.' % url(lang)
        button, arrow = "Fill online", "&#8599;"
    if page == "downloads":
        card = html.index(FORM_PDF, start)
        at = html.index('<div class="dl-btns">', html.rindex("<article", start, card)) + len('<div class="dl-btns">')
        return html[:at] + '\n<a class="btn y" href="%s">%s %s</a>' % (url(lang), button, arrow) + html[at:]
    if page == "services/motor-vehicle-registration":
        at = html.index("</ul>", html.index('<ul class="docs"', start)) + 5
        return html[:at] + '\n<p class="form-f-link">%s</p>' % text + html[at:]
    # Hub pages: right after the Form B line.
    found = re.compile(r'<p[^>]*form-b-link"[^>]*>.*?</p>', re.S).search(html, start)
    cls = "tp-lead form-f-link" if page == "citizen-tools" else "form-f-link"
    return html[:found.end()] + '\n<p class="%s">%s</p>' % (cls, text) + html[found.end():]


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
        else:
            print("not changed", lang, page)


if __name__ == "__main__":
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    patch(here, "en")
    patch(here, "ur")
