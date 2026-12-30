"""Read and update tracker.xlsx safely, by column name.

Usage:
    python tracker.py init                   create an empty tracker.xlsx (first run)
    python tracker.py list [Status ...]      show rows, optionally only these statuses
    python tracker.py add <json | ->         add a row (use - to read the JSON from stdin)
    python tracker.py update <#> <json | ->  change only the given columns of row number #
    python tracker.py due [days]             deadlines and follow-ups in the next days (default 7)
    python tracker.py stats                  counts and response rate

JSON keys are the column names, dates are "YYYY-MM-DD". Example:
    {"Company": "Example Corp", "Position": "Software Developer Intern", "Job ID": "R-0001", "Status": "Found"}

"add" refuses a job that is already there (same Job ID, URL, or company and position),
including jobs in skipped-jobs.csv.
Skipped postings (Status "Closed") never stay in tracker.xlsx: add and update move them to
skipped-jobs.csv, with their number and Notes, so the search still knows them.
"list Closed" shows them. No posting is ever lost. Setting Status also sets Status Date, and Applied also fills
Date Applied and a Follow-up Date two weeks later when those are empty.
"""
import datetime as dt
import csv
import fcntl
import json
import os
import re
import sys

from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
FILE = os.path.join(HERE, "tracker.xlsx")
SKIPPED = os.path.join(HERE, "skipped-jobs.csv")
VIEW = ("Application Status", "Job Link", "Resume File")  # rebuilt by format_tracker
STATUSES = ["Found", "Reviewed", "Prepared", "Ready to Submit", "Applied", "Assessment",
            "Interview", "Offer", "Rejected", "Closed"]
COLUMNS = ["#", "Company", "Position", "Job ID", "Job URL", "Date Posted", "Deadline", "Match Score", "Priority",
           "Salary", "Work Model", "Status", "Status Date", "Date Applied", "Resume & Cover Letter", "Follow-up Date",
           "Recruiter", "Next Step", "Notes", "Category", "Location", "Source", "Referral Contact"]


def categories():
    """Categories are the track names in profile.json (for example software, data, design)."""
    try:
        with open(os.path.join(HERE, "profile.json"), encoding="utf-8") as f:
            return list(json.load(f).get("tracks", {})) or None
    except (OSError, ValueError):
        return None


CHOICES = {"Status": STATUSES, "Priority": ["High", "Medium", "Low"],
           "Work Model": ["Remote", "Hybrid", "On-site"]}
if categories():
    CHOICES["Category"] = categories()
DATES = ["Date Posted", "Deadline", "Status Date", "Date Applied", "Follow-up Date"]


def columns(ws):
    return {c.value: c.column for c in ws[1] if c.value}


def rows(ws, cols):
    out = []
    for r in range(2, ws.max_row + 1):
        if ws.cell(r, cols["#"]).value is not None:
            out.append((r, {k: ws.cell(r, c).value for k, c in cols.items()}))
    return out


def day(v):
    return v.date() if isinstance(v, dt.datetime) else v


def show(v):
    return day(v).isoformat() if isinstance(v, (dt.date, dt.datetime)) else v


def norm(v):
    return re.sub(r"[^a-z0-9]+", " ", str(v or "").lower()).strip()


def url_key(v):
    v = str(v or "").strip().lower()
    m = re.search(r"linkedin\.com/jobs/view/(?:[^/?]*-)?(\d+)", v)
    if m:
        return "linkedin:" + m.group(1)
    return re.sub(r"^https?://(www\.)?", "", v).split("#")[0].rstrip("/")


def clean(data, cols):
    out = {}
    for k, v in data.items():
        if k not in cols:
            sys.exit(f"ERROR: no column named '{k}'. Columns: {', '.join(cols)}")
        if k == "#":
            sys.exit("ERROR: the row number is set automatically.")
        if v in ("", None):
            v = None
        elif k in DATES:
            try:
                v = dt.datetime.strptime(str(v), "%Y-%m-%d")
            except ValueError:
                sys.exit(f"ERROR: {k} must be YYYY-MM-DD, got '{v}'.")
        elif k in CHOICES and v not in CHOICES[k]:
            sys.exit(f"ERROR: {k} must be one of: {', '.join(CHOICES[k])}. Got '{v}'.")
        elif k == "Match Score":
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= 100:
                sys.exit("ERROR: Match Score must be a number from 0 to 100.")
        elif isinstance(v, str) and v.startswith("="):
            sys.exit(f"ERROR: {k} cannot start with '='.")
        out[k] = v
    return out


def read_skipped():
    if not os.path.exists(SKIPPED):
        return []
    with open(SKIPPED, newline="", encoding="utf-8-sig") as f:
        out = []
        for d in csv.DictReader(f):
            d = {k: (v if v != "" else None) for k, v in d.items()}
            d["#"] = int(d["#"])
            for k in DATES:
                if d.get(k):
                    d[k] = dt.datetime.strptime(d[k][:10], "%Y-%m-%d")
            if d.get("Match Score"):
                d["Match Score"] = float(d["Match Score"]) if "." in d["Match Score"] else int(d["Match Score"])
            out.append(d)
        return out


def write_skipped(items, cols):
    fields = [c for c in cols if c not in VIEW]
    tmp = SKIPPED + ".new"
    with open(tmp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for d in sorted(items, key=lambda d: d["#"]):
            w.writerow({k: (show(d.get(k)) if d.get(k) is not None else "") for k in fields})
    os.replace(tmp, SKIPPED)


def tidy(ws, cols, skipped):
    """Move rows with Status Closed out of the sheet into the skipped list, then close the gaps."""
    keep, moved = [], []
    for r, e in rows(ws, cols):
        (moved if e["Status"] == "Closed" else keep).append(e)
    if not moved:
        return False
    skipped.extend(moved)
    data_cols = [c for c in cols if c not in VIEW]
    last = ws.max_row
    for i, e in enumerate(keep, start=2):
        for k in data_cols:
            ws.cell(i, cols[k]).value = e[k]
    for i in range(len(keep) + 2, last + 1):
        for c in cols.values():
            ws.cell(i, c).value = None
            ws.cell(i, c).hyperlink = None
    return True


def status_dates(new, old):
    today = dt.datetime.combine(dt.date.today(), dt.time())
    if new.get("Status") and new["Status"] != old.get("Status"):
        new.setdefault("Status Date", today)
        if new["Status"] == "Applied":
            applied = new.get("Date Applied") or old.get("Date Applied") or new["Status Date"] or today
            new["Date Applied"] = applied
            if not new.get("Follow-up Date") and not old.get("Follow-up Date"):
                f = applied + dt.timedelta(days=14)
                while f.weekday() > 4:
                    f += dt.timedelta(days=1)
                new["Follow-up Date"] = f
    return new


def duplicate(data, existing):
    for _, e in existing:
        same_company = norm(e["Company"]) == norm(data.get("Company"))
        if same_company and data.get("Job ID") and norm(e["Job ID"]) == norm(data["Job ID"]):
            return e
        if data.get("Job URL") and e["Job URL"] and url_key(e["Job URL"]) == url_key(data["Job URL"]):
            return e
        if same_company and norm(e["Position"]) == norm(data.get("Position")):
            if not (data.get("Job ID") and e["Job ID"]):
                return e
    return None


def write(ws, cols, r, data):
    for k, v in data.items():
        ws.cell(r, cols[k]).value = v
        if k in DATES:
            ws.cell(r, cols[k]).number_format = "yyyy-mm-dd"


def save(wb):
    if os.path.exists(os.path.join(HERE, "~$tracker.xlsx")):
        sys.exit("ERROR: tracker.xlsx is open in Excel. Nothing was saved. Close it and run this again.")
    tmp = os.path.join(HERE, ".tracker-new.xlsx")
    sys.path.insert(0, HERE)
    from format_tracker import apply  # rebuilds Application Status, Job Link, Resume File and the colours
    apply(wb)
    wb.save(tmp)
    load_workbook(tmp).close()
    os.replace(tmp, FILE)


def main():
    args = sys.argv[1:]
    if not args or args[0] not in ("init", "list", "add", "update", "due", "stats"):
        sys.exit(__doc__)
    cmd = args[0]
    if cmd == "init":
        if os.path.exists(FILE):
            sys.exit("tracker.xlsx already exists. Nothing was changed.")
        from openpyxl import Workbook
        wb = Workbook()
        ws = wb.active
        ws.title = "Applications"
        ws.append(COLUMNS)
        save(wb)
        print("OK: created tracker.xlsx")
        return
    if not os.path.exists(FILE):
        sys.exit("ERROR: tracker.xlsx is missing. Run: python tracker.py init")
    lock = open(os.path.join(HERE, ".tracker.lock"), "w")
    fcntl.flock(lock, fcntl.LOCK_EX)
    wb = load_workbook(FILE)
    ws = wb["Applications"]
    cols = columns(ws)
    existing = rows(ws, cols)
    skipped = read_skipped()

    if cmd == "list":
        for _, e in existing + [(None, d) for d in skipped]:
            if (len(args) == 1 and e["Status"] != "Closed") or e["Status"] in args[1:]:
                print(json.dumps({k: show(v) for k, v in e.items() if v is not None}, ensure_ascii=False))
    elif cmd == "due":
        today = dt.date.today()
        end = today + dt.timedelta(days=int(args[1]) if len(args) > 1 else 7)
        for _, e in existing:
            label = f"#{e['#']} {e['Company']}, {e['Position']} ({e['Status']})"
            if e["Deadline"] and e["Status"] in STATUSES[:4] and day(e["Deadline"]) <= end:
                late = " PASSED" if day(e["Deadline"]) < today else ""
                print(f"{'URGENT ' if 0 <= (day(e['Deadline']) - today).days < 7 else ''}Deadline {show(e['Deadline'])}{late}: {label}")
            if e["Follow-up Date"] and e["Status"] not in ("Offer", "Rejected", "Closed") and day(e["Follow-up Date"]) <= end:
                print(f"Follow up {show(e['Follow-up Date'])}: {label}")
    elif cmd == "stats":
        for s in STATUSES[:-1]:
            print(f"{s}: {sum(e['Status'] == s for _, e in existing)}")
        sent = [e for _, e in existing if e["Date Applied"]]
        heard = [e for e in sent if e["Status"] in ("Assessment", "Interview", "Offer", "Rejected")]
        print(f"Sent: {len(sent)} | Heard back: {len(heard)}" + (f" ({len(heard) / len(sent):.0%})" if sent else ""))
    else:
        raw = args[-1] if len(args) == (2 if cmd == "add" else 3) else sys.exit(__doc__)
        data = clean(json.loads(sys.stdin.read() if raw == "-" else raw), cols)
        if cmd == "add":
            if not data.get("Company") or not data.get("Position"):
                sys.exit("ERROR: Company and Position are required.")
            dup = duplicate(data, existing + [(None, d) for d in skipped])
            if dup:
                where = "skipped-jobs.csv" if dup["Status"] == "Closed" else "the tracker"
                sys.exit(f"DUPLICATE: already in {where} as #{dup['#']} "
                         f"{dup['Company']}, {dup['Position']} ({dup['Status']}). Nothing was added.")
            data.setdefault("Status", "Found")
            number = max([e["#"] for _, e in existing] + [d["#"] for d in skipped], default=0) + 1
            r = max([i for i, _ in existing], default=1) + 1
            ws.cell(r, cols["#"]).value = number
            write(ws, cols, r, status_dates(data, {}))
        else:
            match = [(r, e) for r, e in existing if str(e["#"]) == args[1]]
            smatch = [d for d in skipped if str(d["#"]) == args[1]]
            if not match and not smatch:
                sys.exit(f"ERROR: no row with number {args[1]}.")
            if match:
                r, old = match[0]
                number = old["#"]
                write(ws, cols, r, status_dates(data, old))
            else:
                old = smatch[0]
                number = old["#"]
                old.update(status_dates(data, dict(old)))
                if old["Status"] != "Closed":  # back from skipped into the tracker
                    skipped.remove(old)
                    r = max([i for i, _ in existing], default=1) + 1
                    write(ws, cols, r, {k: v for k, v in old.items() if k in cols and k not in VIEW})
        moved = tidy(ws, cols, skipped)
        if moved or (cmd == "update" and not match):
            write_skipped(skipped, cols)
        save(wb)
        print(f"OK: #{number} saved.")


if __name__ == "__main__":
    main()
