#!/usr/bin/env python3
"""Site-wide structured-data check for dastak90807.com.

Run before every push:  python3 scripts/check_schema.py

Fails (exit 1) when a page has:
  * a JSON-LD datePublished/dateModified without a time zone (Google Rich Results warns),
  * an Organization sameAs list that is missing one of the verified profile URLs
    or uses a different spelling of one (for example a capital letter in the Facebook name),
  * AggregateRating or Review markup about our own business (Google self-serving review policy),
  * JSON-LD that does not parse,
  * business or author details that differ from scripts/business_schema.json.

Notes (not failures): sameAs URLs that are not in the verified list.
"""
import json
import re
import subprocess
import sys

from sync_schema import differences

VERIFIED = [
    "https://www.facebook.com/dastak90807",
    "https://www.instagram.com/dastak90807",
    "https://www.tiktok.com/@dastak90807",
    "https://www.youtube.com/@Dastak90807",
    "https://www.linkedin.com/in/dastak90807",
    "https://www.snapchat.com/@dastak90807",
    "https://www.pinterest.com/dastak90807/",
    "https://x.com/dastak90807",
    "https://whatsapp.com/channel/0029VbEdgGRAu3aLblsW5g0Y",
    "https://share.google/nmpsQYND7NTAnZzqI",  # Google Business Profile short link (confirmed by Usman, 9 Dec 2026)
]
LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
TZ = re.compile(r"(Z|[+-]\d{2}:\d{2})$")


def nodes(data):
    if isinstance(data, list):
        for d in data:
            yield from nodes(d)
    elif isinstance(data, dict):
        if "@graph" in data:
            yield from nodes(data["@graph"])
        yield data


def main():
    files = [f for f in subprocess.check_output(["git", "ls-files", "*.html"], text=True).split("\n") if f]
    errors, notes = [], {}
    for f in files:
        html = open(f, encoding="utf-8").read()
        for raw in LD.findall(html):
            try:
                data = json.loads(raw)
            except ValueError as e:
                errors.append(f"{f}: JSON-LD does not parse ({e})")
                continue
            for n in nodes(data):
                t = n.get("@type")
                types = t if isinstance(t, list) else [t]
                if "AggregateRating" in types or "Review" in types:
                    errors.append(f"{f}: {t} markup is not allowed on our own business")
                for k in ("datePublished", "dateModified"):
                    v = n.get(k)
                    if isinstance(v, str) and not TZ.search(v):
                        errors.append(f"{f}: {k} '{v}' has no time zone (use ...T00:00:00+05:00)")
                if ("Organization" in types or "LocalBusiness" in types) and "sameAs" in n:
                    same = n["sameAs"] if isinstance(n["sameAs"], list) else [n["sameAs"]]
                    for v in VERIFIED:
                        if v not in same:
                            errors.append(f"{f}: sameAs is missing the verified URL {v}")
                    for v in same:
                        if v not in VERIFIED:
                            notes.setdefault(v, []).append(f)
    for page, _ in differences():
        errors.append(f"{page}: business or author details differ from scripts/business_schema.json "
                      "(run python3 scripts/sync_schema.py --apply)")
    for v, fs in notes.items():
        print(f"NOTE: sameAs not in verified list: {v} ({len(fs)} pages)")
    if errors:
        print(f"FAIL: {len(errors)} problem(s)")
        for e in errors[:40]:
            print(" -", e)
        if len(errors) > 40:
            print(f" ... and {len(errors) - 40} more")
        sys.exit(1)
    print(f"check OK: {len(files)} html files, dates have time zones, sameAs has all verified profiles, no self-reviews")


if __name__ == "__main__":
    main()
