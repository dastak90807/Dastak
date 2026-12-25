#!/usr/bin/env python3
"""Change the public "completed services" count (for example 800+ to 900+) everywhere at once.

Usage (run from the repo root):
  python3 scripts/set_citizen_count.py 900            dry run: lists every line that would change
  python3 scripts/set_citizen_count.py 900 --apply    writes the change and updates scripts/site_facts.json
  python3 scripts/set_citizen_count.py --check        lists every place that shows the current count and rating

Google rating card (shown with its date in only a few places):
  python3 scripts/set_citizen_count.py --rating 4.8 --reviews 120 --date "1 January 2027"          dry run
  python3 scripts/set_citizen_count.py --rating 4.8 --reviews 120 --date "1 January 2027" --apply  writes it
  (any of the three can be given alone; the date is the day you read the numbers on Google)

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


UR_MONTHS = {"January": "جنوری", "February": "فروری", "March": "مارچ", "April": "اپریل", "May": "مئی",
             "June": "جون", "July": "جولائی", "August": "اگست", "September": "ستمبر",
             "October": "اکتوبر", "November": "نومبر", "December": "دسمبر"}
RATING_SKIP = ("calculators" + os.sep + "tools", "form-f")
R_KW = re.compile(r"review|ریویو|rating|ریٹنگ|Rated", re.I)
N_KW = re.compile(r"review|ریویو", re.I)


def ur_date(d):
    m = re.match(r"^(\d{1,2}) ([A-Za-z]+) (\d{4})$", d.strip())
    if not m or m.group(2) not in UR_MONTHS:
        raise SystemExit('Date must look like "25 December 2026".')
    return "%s %s %s" % (m.group(1), UR_MONTHS[m.group(2)], m.group(3))


def windowed(text, rx, new, kw, win=110):
    """Replace rx matches by new only when a keyword is within win characters."""
    out, last, n = [], 0, 0
    for m in rx.finditer(text):
        near = text[max(0, m.start() - win): m.end() + win]
        out.append(text[last:m.start()])
        if kw.search(near):
            out.append(new); n += 1
        else:
            out.append(m.group(0))
        last = m.end()
    out.append(text[last:])
    return "".join(out), n


def rating_files():
    for p in files():
        if os.path.basename(p) == "AGENTS.md" or any(k in p for k in RATING_SKIP):
            continue
        yield p


def rating_change(old, new, text):
    """old/new = dicts with rating, reviews, date. Returns (new_text, number_of_replacements)."""
    total = 0
    if old["rating"] != new["rating"]:
        rx = re.compile(r"(?<![\d.])%s(?![\d])" % re.escape(old["rating"]))
        text, n = windowed(text, rx, new["rating"], R_KW); total += n
    if old["reviews"] != new["reviews"]:
        rx = re.compile(r"(?<![\d,.])%s(?![\d])" % re.escape(str(old["reviews"])))
        text, n = windowed(text, rx, str(new["reviews"]), N_KW); total += n
    if old["date"] != new["date"]:
        for a, b in ((r"(as of |checked on |checked )%s" % re.escape(old["date"]), r"\g<1>" + new["date"]),
                     (r"%s(?= تک| کو چیک)" % re.escape(ur_date(old["date"])), ur_date(new["date"]))):
            text, n = re.subn(a, b, text); total += n
    return text, total


def rating_scan(old, new):
    hits, texts = {}, {}
    for p in rating_files():
        try:
            with open(p, encoding="utf-8") as f:
                s = f.read()
        except (UnicodeDecodeError, OSError):
            continue
        out, k = rating_change(old, new, s)
        if k and out != s:
            rows = []
            a, b = s.splitlines(), out.splitlines()
            for i, (x, y) in enumerate(zip(a, b), 1):
                if x != y:
                    rows.append((i, re.sub(r"\s+", " ", re.sub(r"<[^>]*>", "", y)).strip()[:110]))
            hits[p] = rows or [(0, "(change inside one long line)")]
            texts[p] = out
    return hits, texts


def opt(argv, name):
    if name in argv:
        i = argv.index(name)
        if i + 1 < len(argv):
            return argv[i + 1]
        raise SystemExit("%s needs a value." % name)
    return None


def load_facts():
    with open(FACTS, encoding="utf-8") as f:
        return json.load(f)


def rating_mode(argv):
    facts = load_facts()
    old = {"rating": str(facts["google_rating"]), "reviews": int(facts["google_review_count"]),
           "date": facts["google_checked"]}
    new = dict(old)
    if opt(argv, "--rating"):
        new["rating"] = opt(argv, "--rating")
    if opt(argv, "--reviews"):
        new["reviews"] = int(opt(argv, "--reviews"))
    if opt(argv, "--date"):
        new["date"] = opt(argv, "--date"); ur_date(new["date"])
    if new == old:
        print("Rating card already shows %s from %d reviews as of %s. Nothing to do." % (old["rating"], old["reviews"], old["date"]))
        return 0
    hits, texts = rating_scan(old, new)
    print("Rating card: %s / %d reviews / %s  ->  %s / %d reviews / %s  in %d files:" % (
        old["rating"], old["reviews"], old["date"], new["rating"], new["reviews"], new["date"], len(hits)))
    for p, rows in sorted(hits.items()):
        print("\n" + os.path.relpath(p, ROOT))
        for ln, snip in rows[:4]:
            print("  line %d: %s" % (ln, snip))
        if len(rows) > 4:
            print("  ... and %d more lines" % (len(rows) - 4))
    if "--apply" not in argv:
        print("\nDry run only. Read the list above, then run again with --apply.")
        return 0
    for p, out in texts.items():
        with open(p, "w", encoding="utf-8") as f:
            f.write(out)
    facts["google_rating"], facts["google_review_count"], facts["google_checked"] = new["rating"], new["reviews"], new["date"]
    with open(FACTS, "w", encoding="utf-8") as f:
        json.dump(facts, f, ensure_ascii=False, indent=2)
        f.write("\n")
    left, _ = rating_scan(new, old)
    print("\nDone. Files changed: %d." % len(texts))
    return 0


def main(argv):
    if any(a in argv for a in ("--rating", "--reviews", "--date")):
        return rating_mode(argv)
    if "--check" in argv or len(argv) == 0:
        cur = load_current()
        hits, _ = scan(cur)
        facts = load_facts()
        print("Current count: %d+  |  shown in %d files" % (cur, len(hits)))
        print("Rating card: %s from %s reviews as of %s" % (facts["google_rating"], facts["google_review_count"], facts["google_checked"]))
        for p, rows in sorted(hits.items()):
            print(" ", os.path.relpath(p, ROOT), "x%d" % len(rows))
        return 0
    try:
        skip = {argv[i + 1] for i, a in enumerate(argv) if a in ("--rating", "--reviews", "--date") and i + 1 < len(argv)}
        new = int([a for a in argv if not a.startswith("--") and a not in skip][0])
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
