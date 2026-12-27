#!/usr/bin/env python3
"""Read-only check of the share image (og:image / twitter:image) on every page.

Usage:  python3 scripts/check_share_images.py            (summary + problems)
        python3 scripts/check_share_images.py --list     (also list every page and its image)

It never writes a file. Exit code is 1 when a problem is found, so it can be run
before every merge. Pages with robots noindex, redirect-only pages and
calculators/tools are skipped.

Problems reported:
  MISSING       page has no og:image
  FILE-MISSING  og:image points to a file that is not in the repo
  PLACEHOLDER   image is one of the old green placeholders in assets/og/
  GENERIC       image is the old generic banner (replaced on 27 Dec 2026)
  SIZE          image is not 1200x630 or is over 300 KB
  ALT           og:image:alt or twitter:image:alt is missing
  TWITTER       twitter:image is missing or different from og:image
"""
import os
import re
import struct
import sys
from collections import Counter, defaultdict
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git", "node_modules", "scripts", "functions"}
SKIP_PREFIXES = ("calculators/tools",)
GENERIC = {"dastak-online-document-facilitation-punjab-og.jpg"}
MAX_BYTES = 300 * 1024

META = re.compile(r"<meta\s+(?:property|name)=\"([^\"]+)\"\s+content=\"([^\"]*)\"\s*/?>")


def jpeg_size(path):
    """Return (width, height) of a JPEG without extra libraries."""
    with open(path, "rb") as f:
        data = f.read()
    if data[:2] != b"\xff\xd8":
        return None
    i = 2
    while i < len(data) - 9:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        seg = struct.unpack(">H", data[i + 2:i + 4])[0]
        i += 2 + seg
    return None


def image_path(url):
    path = urlparse(url).path.lstrip("/")
    return os.path.join(ROOT, path)


def main():
    show_list = "--list" in sys.argv
    problems = defaultdict(list)
    usage = Counter()
    checked = 0
    size_cache = {}

    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        if "index.html" not in filenames:
            continue
        rel = os.path.relpath(os.path.join(dirpath, "index.html"), ROOT).replace(os.sep, "/")
        if rel.startswith(SKIP_PREFIXES):
            continue
        with open(os.path.join(ROOT, rel), encoding="utf-8", errors="ignore") as f:
            html = f.read()
        metas = {}
        for name, content in META.findall(html):
            metas.setdefault(name, content)
        if "noindex" in metas.get("robots", ""):
            continue
        if "og:title" not in metas and "og:image" not in metas:
            continue  # redirect-only page
        checked += 1
        og = metas.get("og:image")
        if not og:
            problems["MISSING"].append(rel)
            continue
        fname = os.path.basename(urlparse(og).path)
        usage[fname] += 1
        if show_list:
            print(f"{rel:70s} {fname}")
        if "/assets/og/" in og:
            problems["PLACEHOLDER"].append(rel)
        if fname in GENERIC:
            problems["GENERIC"].append(rel)
        p = image_path(og)
        if not os.path.exists(p):
            problems["FILE-MISSING"].append(f"{rel}  ({fname})")
        else:
            if p not in size_cache:
                dims = jpeg_size(p) if p.lower().endswith((".jpg", ".jpeg")) else None
                size_cache[p] = (dims, os.path.getsize(p))
            dims, nbytes = size_cache[p]
            if nbytes > MAX_BYTES or (dims is not None and dims != (1200, 630)):
                problems["SIZE"].append(f"{rel}  ({fname}: {dims}, {nbytes // 1024} KB)")
        if not metas.get("og:image:alt") or not metas.get("twitter:image:alt"):
            problems["ALT"].append(rel)
        if metas.get("twitter:image") != og:
            problems["TWITTER"].append(rel)

    total = sum(len(v) for v in problems.values())
    print(f"Pages checked: {checked}")
    print(f"Distinct share images: {len(usage)}")
    shared = [(n, c) for n, c in usage.most_common() if c > 2]
    if shared:
        print("Images used by more than 2 pages (EN + UR pair = 2):")
        for n, c in shared:
            print(f"  {c:3d}  {n}")
    if not total:
        print("OK: no share image problems found.")
        return 0
    print(f"PROBLEMS: {total}")
    for kind, items in problems.items():
        print(f"\n{kind} ({len(items)})")
        for it in items:
            print("  " + it)
    return 1


if __name__ == "__main__":
    sys.exit(main())
