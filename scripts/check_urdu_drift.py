#!/usr/bin/env python3
"""Check that rebuilding the Urdu pages would not change the live Urdu pages.

Builds every Urdu page into a temporary folder (the repo is never written) and compares it
with the committed ur/ pages. The footer and the guide-layout.css link are ignored because
the footer is injected site-wide by functions/_middleware.js.

Exit 0: every difference is already listed in scripts/ur_drift_known.json.
Exit 1: a page differs and is not listed (new drift), or a listed page now matches (remove it).

Usage: python3 scripts/check_urdu_drift.py [--show]   (--show prints the changed lines)
"""
import difflib
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KNOWN = os.path.join(ROOT, "scripts", "ur_drift_known.json")


def norm(html):
    html = re.sub(r"<footer.*?</footer>", "", html, flags=re.S)
    html = re.sub(r"<link[^>]*guide-layout\.css[^>]*>", "", html)
    return html.replace("><", ">\n<").split("\n")


def main():
    show = "--show" in sys.argv
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "build_urdu.py"), "--out", tmp],
                           capture_output=True, text=True)
        if r.returncode != 0:
            print("Urdu build failed:\n" + (r.stdout + r.stderr)[-1500:])
            return 1
        drift = {}
        for dirpath, _, names in os.walk(os.path.join(tmp, "ur")):
            if "index.html" not in names:
                continue
            built = os.path.join(dirpath, "index.html")
            rel = os.path.relpath(built, tmp).replace(os.sep, "/")
            live_path = os.path.join(ROOT, rel)
            if not os.path.exists(live_path):
                drift[rel] = ["(page does not exist in the repo)"]
                continue
            a = norm(open(live_path, encoding="utf-8").read())
            b = norm(open(built, encoding="utf-8").read())
            if a != b:
                drift[rel] = [l for l in difflib.unified_diff(a, b, lineterm="", n=0)
                              if l[:1] in "+-" and l[:3] not in ("+++", "---")]
    known = set(json.load(open(KNOWN, encoding="utf-8"))["pages"]) if os.path.exists(KNOWN) else set()
    new = sorted(set(drift) - known)
    fixed = sorted(known - set(drift))
    for rel in sorted(drift):
        tag = "known" if rel in known else "NEW"
        print(f"[{tag}] {rel}: {len(drift[rel])} changed lines")
        if show:
            for l in drift[rel]:
                print("   ", l[:200])
    for rel in fixed:
        print(f"[now matches] {rel}: remove it from scripts/ur_drift_known.json")
    print(f"{len(drift)} page(s) would change on rebuild; {len(new)} new, {len(fixed)} no longer drifting")
    if new or fixed:
        print("FAIL: do not commit a full Urdu rebuild until this is fixed.")
        return 1
    print("OK: nothing new. " + ("Known drift remains; a full rebuild is still NOT safe." if drift else "A full rebuild is safe."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
