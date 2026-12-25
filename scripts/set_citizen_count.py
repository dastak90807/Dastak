#!/usr/bin/env python3
"""Change the public "completed services" count (for example 800+ to 900+) everywhere at once.

Usage (run from the repo root):
  python3 scripts/set_citizen_count.py 900            dry run: lists every line that would change
  python3 scripts/set_citizen_count.py 900 --apply    writes the change and updates scripts/site_facts.json
  python3 scripts/set_citizen_count.py --check        lists every place that shows the current count

What it replaces, in .html, .json and .py files plus AGENTS.md:
  "<current>+"                (for example 800+)
  "<current> سے زیادہ"         (Urdu: more than 800)
It does not touch font weights, fee tables, calculator formulas, the PKR 950 fee or watermarks.
Always read the dry-run list before --apply, then open a branch and a pull request.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FACTS = os.path.join(ROOT, "scripts", "site_facts.json")
EXTS = (".html", ".json", ".py")
SKIP_DIRS = {".git", "node_modules"}
SKIP_FILES = {"site_facts.json", "set_citizen_count.py"}
EXTRA = ["AGENTS.md"]


def load_current():
    with open(FACTS, encoding="utf-8") as f:
        return int(json.load(f)["completed_services"])


def files():
    for root, dirs, names in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for n in names:
            if n in SKIP_FILES:
                continue
            if n.endswith(EXTS):
                yield os.path.join(root, n)
    for n in EXTRA:
        p = os.path.join(ROOT, n)
        if os.path.exists(p):
            yield p


def patterns(num):
    return [
        (re.compile(r"(?<![\d,.])%d\+" % num), "%d+"),
        (re.compile(r"(?<![\d,.])%d سے زیادہ" % num), "%d سے زیادہ"),
    ]


def scan(num, new=None):
    """Return {path: [(line_number, before, after_or_None)]} and the new text per path."""
    hits, texts = {}, {}
    for p in files():
        try:
            with open(p, encoding="utf-8") as f:
                s = f.read()
        except (UnicodeDecodeError, OSError):
            continue
        out, rows = s, []
        for rx, fmt in patterns(num):
            if new is not None:
                out = rx.sub(fmt % new, out)
        for i, line in enumerate(s.splitlines(), 1):
            if any(rx.search(line) for rx, _ in patterns(num)):
                snippet = re.sub(r"\s+", " ", re.sub(r"<[^>]*>", "", line)).strip()
                rows.append((i, snippet[:110]))
        if rows:
            hits[p] = rows
            texts[p] = out
    return hits, texts


def main(argv):
    if "--check" in argv or len(argv) == 0:
        cur = load_current()
        hits, _ = scan(cur)
        print("Current count: %d+  |  shown in %d files" % (cur, len(hits)))
        for p, rows in sorted(hits.items()):
            print(" ", os.path.relpath(p, ROOT), "x%d" % len(rows))
        return 0
    try:
        new = int([a for a in argv if not a.startswith("--")][0])
    except (IndexError, ValueError):
        print(__doc__)
        return 2
    cur = load_current()
    if new == cur:
        print("The count is already %d+. Nothing to do." % cur)
        return 0
    hits, texts = scan(cur, new)
    print("%d+ -> %d+ in %d files:" % (cur, new, len(hits)))
    for p, rows in sorted(hits.items()):
        print("\n" + os.path.relpath(p, ROOT))
        for ln, snip in rows:
            print("  line %d: %s" % (ln, snip))
    if "--apply" not in argv:
        print("\nDry run only. Read the list above, then run again with --apply.")
        return 0
    for p, out in texts.items():
        with open(p, "w", encoding="utf-8") as f:
            f.write(out)
    with open(FACTS, encoding="utf-8") as f:
        facts = json.load(f)
    facts["completed_services"] = new
    with open(FACTS, "w", encoding="utf-8") as f:
        json.dump(facts, f, ensure_ascii=False, indent=2)
        f.write("\n")
    left, _ = scan(cur)
    print("\nDone. Files changed: %d. Old %d+ still found in %d files." % (len(texts), cur, len(left)))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except BrokenPipeError:
        sys.exit(0)
