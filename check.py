"""Check an application package before it is marked Ready to Submit.

Usage:
    python check.py <#>      the row number in tracker.xlsx

Prints PASS, FAIL or LOOK for each point. Any FAIL must be fixed. LOOK needs a human read.
It does not replace reading the resume, the letter and the form.
"""
import json
import os
import re
import sys

from openpyxl import load_workbook
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
if not os.path.exists(os.path.join(HERE, "profile.json")):
    sys.exit("ERROR: profile.json is missing. Run /job-setup first.")
with open(os.path.join(HERE, "profile.json"), encoding="utf-8") as _f:
    PROFILE = json.load(_f)
NEVER = PROFILE.get("never_claim", [])
_c = PROFILE.get("contact", {})
CONTACT = [v for v in [_c.get("phone"), _c.get("email")] + [l["label"] for l in _c.get("links", []) if "." in l["label"]] if v]
PREFIX = PROFILE.get("file_prefix", "") + "_"
TARGET = PROFILE.get("target", {})
GENERIC = {"inc", "ltd", "corp", "corporation", "company", "canada", "group", "the", "of", "investments", "limited", "co"}
failed = False


def report(ok, text, soft=False):
    global failed
    failed |= not ok and not soft
    print(("PASS" if ok else "LOOK" if soft else "FAIL") + ": " + text)


def words(t):
    return re.findall(r"[a-z0-9]+", str(t or "").lower())


def has(term, text):
    return re.search(r"(?<!\w)" + re.escape(term.lower()) + r"(?!\w)", text.lower()) is not None


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    ws = load_workbook(os.path.join(HERE, "tracker.xlsx"), read_only=True)["Applications"]
    data = list(ws.iter_rows(values_only=True))
    rows = [dict(zip(data[0], r)) for r in data[1:] if r[0] is not None]
    row = next((r for r in rows if str(r["#"]) == sys.argv[1]), None)
    if not row:
        sys.exit(f"ERROR: no row with number {sys.argv[1]}.")
    company, position = row["Company"], row["Position"]
    print(f"#{row['#']} {company}, {position}\n")
    path = os.path.join(HERE, row["Resume & Cover Letter"] or "")
    if not os.path.isfile(path):
        sys.exit("FAIL: the PDF path in the tracker is empty or the file is missing.")

    name = os.path.basename(path)
    report(name.startswith(PREFIX) and not re.search(r"_\d+\.pdf$|^\d", name), f"file name: {name}")
    texts = [re.sub(r"\s+", " ", p.extract_text()) for p in PdfReader(path).pages]
    report(len(texts) == 2, f"pages: {len(texts)} (must be 2)")
    resume, letter = texts[0], " ".join(texts[1:])

    core = [w for w in words(company) if w not in GENERIC] or words(company)
    report(all(has(w, letter) for w in core), f"cover letter names {company}")
    others = {r["Company"] for r in rows if r["Company"] and words(r["Company"]) != words(company)}
    wrong = []
    for o in others:
        k = [w for w in words(o) if w not in GENERIC]
        if k and not set(k) & set(core) and has(" ".join(k), letter):
            wrong.append(o)
    report(not wrong, "no other company from the tracker in the letter" + (f": found {', '.join(wrong)}" if wrong else ""))
    key = {w for w in words(position) if len(w) > 3 and not w.isdigit()
           and w not in {"summer", "intern", "internship", "student", "months", "opportunities", "office", "toronto"}}
    hit = [w for w in key if has(w, letter)]
    report(bool(hit) or not key, f"cover letter matches the job title (shared words: {', '.join(sorted(hit)) or 'none'})", soft=True)

    both = resume + " " + letter
    report(all(c in resume for c in CONTACT), "contact details on the resume")
    bad = [n for n in NEVER if has(n, resume)]
    report(not bad, "no skills from the NEVER list" + (f": found {', '.join(bad)}" if bad else ""))
    left = re.findall(r"\[[^\]]{0,40}\]|\bTODO\b|\bTBD\b|\bXX+\b|lorem ipsum", both, re.I)
    report(not left, "no placeholders left" + (f": {left}" if left else ""))
    report("—" not in both, "no long dashes")
    ai = re.findall(r"generated (?:with|by)|as an ai|co-authored", both, re.I)
    report(not ai, "no tool attribution")
    must = TARGET.get("must_mention", [])
    report(all(m in resume for m in must), "resume mentions " + (", ".join(must) or "the target term"))
    for other in TARGET.get("wrong_terms", []):
        if other in both:
            report(False, f"wrong term mentioned: {other}")

    folder = os.path.dirname(path)
    post = os.path.join(folder, "job-post.md")
    if os.path.isfile(post):
        text = open(post, encoding="utf-8").read()
        report(all(has(w, text) for w in core), "saved posting is for the same company")
        report(" ".join(words(position)) in " ".join(words(text)), "saved posting has the same job title")
        if row["Job ID"]:
            report(str(row["Job ID"]).lower() in text.lower(), f"saved posting has Job ID {row['Job ID']}", soft=True)
    else:
        report(False, "job-post.md is missing")
    print("\nRESULT: " + ("NOT READY, fix every FAIL." if failed else "Package checks passed. Now check the form itself."))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
