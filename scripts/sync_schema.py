#!/usr/bin/env python3
"""Keep the business and author details in JSON-LD the same on every page.

Single source: scripts/business_schema.json. Only JSON-LD blocks are changed,
never visible page content, so hand-fixed Urdu text is safe.

python3 scripts/sync_schema.py            # list pages that would change
python3 scripts/sync_schema.py --apply    # write them

The build scripts call apply() on their output, and check_schema.py fails
when a page differs.
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
with open(os.path.join(ROOT, "scripts", "business_schema.json"), encoding="utf-8") as fh:
    DATA = json.load(fh)
BUSINESS = DATA["business"]
PERSON = DATA["person"]
ORG_ID = BUSINESS["@id"]
BLOCK = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)


def _types(node):
    t = node.get("@type")
    return set(t if isinstance(t, list) else [t])


def _is_business(node):
    if not _types(node) & {"Organization", "LocalBusiness"}:
        return False
    if node.get("@id") == ORG_ID:
        return True
    return "@id" not in node and str(node.get("name", "")).startswith("Dastak Online Document Facilitation")


def _top_nodes(data):
    return data["@graph"] if "@graph" in data else [data]


def _is_main(node):
    """A described business node, not a short mention (name and URL only is still a mention)."""
    return _is_business(node) and node.get("@id") == ORG_ID and bool(set(node) - {"@type", "@id", "name", "url"})


def _contacts(value):
    """Keep a page's own contact points; only fill in the missing languages."""
    if value is None:
        return dict(DATA["contactPoint"])
    points = [dict(p) for p in (value if isinstance(value, list) else [value])]
    for point in points:
        point.setdefault("availableLanguage", DATA["contactPoint"]["availableLanguage"])
    return points if isinstance(value, list) else points[0]


def _person(node, lang):
    """The facilitator: same name, title, photo and About link wherever he is described."""
    head = {"@type": "Person", **PERSON, "url": DATA["defaults"][lang]["aboutPage"]}
    out = {"@context": node["@context"]} if "@context" in node else {}
    out.update(head)
    for key, value in node.items():
        out.setdefault(key, value)
    return out


def _full(node, lang):
    # One fixed field order, so a rebuilt page and a synced page are identical.
    out = {"@context": node["@context"]} if "@context" in node else {}
    out.update(BUSINESS)
    # A page's own wording wins; the default only fills a gap.
    for key in ("alternateName", "description"):
        out[key] = node.get(key, DATA["defaults"][lang][key])
    out["founder"] = _person({}, lang)
    out["contactPoint"] = _contacts(node.get("contactPoint"))
    for key, value in node.items():
        out.setdefault(key, value)
    return out


def _walk(value, has_main, top, lang):
    if isinstance(value, list):
        return [_walk(v, has_main, top, lang) for v in value]
    if not isinstance(value, dict):
        return value
    if _is_business(value):
        mention = not _is_main(value)
        if mention and (has_main or not top):
            return {"@id": ORG_ID}
        value = _full(value, lang)
    node = {k: _walk(v, has_main, k == "@graph", lang) for k, v in value.items()}
    if "Person" in _types(node) and node.get("name") == "Muhammad Usman":
        node = _person(node, lang)
    if "Service" in _types(node):
        node.pop("inLanguage", None)  # not a Service property; pages keep their own language tags
    if "WebApplication" in _types(node) and "provider" not in node:
        node["provider"] = {"@id": ORG_ID}
    return node


def apply(html):
    """Return the page with its JSON-LD brought in line with the shared details."""
    blocks = [json.loads(m.group(2)) for m in BLOCK.finditer(html)]
    if not blocks:
        return html
    tops = [n for d in blocks for n in _top_nodes(d)]
    has_main = any(_is_main(n) for n in tops)
    mentions_business = any(ORG_ID in m.group(2) or "Dastak Online Document Facilitation" in m.group(2)
                            for m in BLOCK.finditer(html))
    # A page that only mentions the business gets one full node, so every reference resolves.
    needs_node = mentions_business and not has_main and not any(_is_business(n) for n in tops)
    index = {"i": 0}
    lang = "ur" if re.search(r'<html[^>]*\blang="ur', html) else "en"

    def rewrite(match):
        i = index["i"]
        index["i"] += 1
        raw = match.group(2)
        data = json.loads(raw)
        new = _walk(data, has_main, True, lang)
        if i == 0 and needs_node:
            graph = new["@graph"] if "@graph" in new else [{k: v for k, v in new.items() if k != "@context"}]
            new = {"@context": new.get("@context", "https://schema.org"), "@graph": graph + [_full({}, lang)]}
        if json.dumps(new) == json.dumps(data):  # field order counts too
            return match.group(0)
        text = json.dumps(new, ensure_ascii=False, indent=2 if "\n" in raw.strip() else None)
        if "\n" in raw.strip():
            text = "\n" + text + "\n"
        return match.group(1) + text.replace("</", "<\\/") + match.group(3)

    return BLOCK.sub(rewrite, html)


def pages():
    out = subprocess.check_output(["git", "ls-files", "en/*.html", "ur/*.html"], text=True, cwd=ROOT)
    return [p for p in out.split("\n") if p]


def differences():
    changed = []
    for page in pages():
        with open(os.path.join(ROOT, page), encoding="utf-8", newline="") as fh:
            html = fh.read()
        new = apply(html)
        if new != html:
            changed.append((page, new))
    return changed


def main():
    changed = differences()
    if "--apply" in sys.argv:
        for page, html in changed:
            with open(os.path.join(ROOT, page), "w", encoding="utf-8", newline="") as fh:
                fh.write(html)
    print("%d page(s) %s" % (len(changed), "updated" if "--apply" in sys.argv else "would change"))
    if "--apply" not in sys.argv:
        for page, _ in changed:
            print(" -", page)


if __name__ == "__main__":
    main()
