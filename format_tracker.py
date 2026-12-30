#!/usr/bin/env python3
"""Make the job tracker easy to read, as the same single Applications table.

    python3 format_tracker.py tracker.xlsx              # update the file in place
    python3 format_tracker.py tracker.xlsx new.xlsx     # write a new file instead

Safe to run again; run it after every change so labels and colours stay current.
From other code: `from format_tracker import apply`, then `apply(wb)` before saving.

Three columns hold values that are hard to read. Each keeps its header and full
value in a hidden column at the end of the table, so code that looks columns up by
header name still works. A short version is shown in the old position:

    Status                 -> Application Status  (see LABELS)
    Job URL                -> Job Link            ("Open job", clickable)
    Resume & Cover Letter  -> Resume File         (file name in plain words)

Colours are plain fills, not conditional formatting, because Apple Numbers appears to
mark every cell that has a formula-based rule with a blue corner.
"""
import os
import re
import sys
from copy import copy
from datetime import datetime

from openpyxl import load_workbook
from openpyxl.formatting.formatting import ConditionalFormattingList
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.cell_range import MultiCellRange

DATA = "Applications"
OLD_VIEWS = ("Overview", "Submitted", "Skipped")  # from the first, rejected design
SHOWN = {"Status": "Application Status", "Job URL": "Job Link",
         "Resume & Cover Letter": "Resume File"}
LABELS = {"Found": "Pending", "Reviewed": "Pending", "Prepared": "Pending",
          "Ready to Submit": "Pending", "Applied": "Submitted",
          "Assessment": "Assessment", "Interview": "Interview", "Offer": "Offer",
          "Rejected": "Rejected", "Closed": "Skipped"}
COLORS = {"Submitted": ("CFE3F7", "174A7C"), "Pending": ("FFE9A8", "664D00"),
          "Assessment": ("E3D7F5", "4F2F86"), "Interview": ("CDEFD6", "17592D"),
          "Offer": ("7FCF97", "0F3D1E"), "Rejected": ("F8CBC6", "8A1C12"),
          "Skipped": ("E4E4E4", "5A5A5A")}
WIDTHS = {"#": 6, "Company": 24, "Position": 58, "Job ID": 15, "Job Link": 11,
          "Date Posted": 12, "Deadline": 12, "Match Score": 9, "Priority": 10,
          "Salary": 21, "Work Model": 10, "Application Status": 14, "Status Date": 12,
          "Date Applied": 12, "Resume File": 38, "Follow-up Date": 12, "Recruiter": 18,
          "Next Step": 60, "Notes": 60, "Category": 11, "Location": 24, "Source": 20,
          "Referral Contact": 18}
WRAP = ("Company", "Position", "Salary", "Resume File", "Location", "Source")
CENTER = ("#", "Job Link", "Date Posted", "Deadline", "Match Score", "Priority", "Work Model",
          "Application Status", "Status Date", "Date Applied", "Follow-up Date", "Category")
NAVY, INK, LINK = "1F4E78", "222222", "1A5FB4"
LINE = Border(bottom=Side(style="thin", color="D9DEE4"))


def font(color=INK, **kw):
    return Font(name="Arial", size=11, color=color, **kw)


def headers(ws):
    return {c.value: c.column for c in ws[1] if c.value}


def data_end(ws):
    return max(r for r in range(1, ws.max_row + 1) if any(c.value is not None for c in ws[r]))


def move_raw_columns(wb, ws, last):
    """Once only: move each hard-to-read column to the end, leaving its place free."""
    for raw, shown in SHOWN.items():
        cols = headers(ws)
        if shown in cols:
            continue
        old, new = cols[raw], max(cols.values()) + 1
        for r in range(1, last + 1):
            ws.cell(r, new).value = ws.cell(r, old).value
            ws.cell(r, old).value = None
        ws.cell(1, old).value = shown
        a, b = get_column_letter(old), get_column_letter(new)
        for rule in ws.data_validations.dataValidation:
            if str(rule.sqref).startswith(a + "2:"):
                rule.sqref = MultiCellRange(f"{b}2:{b}{last}")
        # Formulas on other sheets (Summary) must follow the column.
        for sheet in wb:
            for row in sheet.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and cell.value.startswith("="):
                        cell.value = cell.value.replace(f"{DATA}!${a}$2:${a}$", f"{DATA}!${b}$2:${b}$")


def _prefix():
    """The PDF name prefix from profile.json (for example "Jane_Doe"), shown without it."""
    try:
        import json
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "profile.json"), encoding="utf-8") as f:
            return json.load(f).get("file_prefix", "").replace("_", " ").strip()
    except (OSError, ValueError):
        return ""


def file_label(path):
    name = os.path.splitext(os.path.basename(str(path or "")))[0].replace("_", " ")
    prefix = _prefix()
    if prefix and name.startswith(prefix + " "):
        name = name[len(prefix) + 1:]
    return name or None


def apply(wb):
    for name in OLD_VIEWS:
        if name in wb.sheetnames:
            del wb[name]
    ws = wb[DATA]
    last = data_end(ws)
    move_raw_columns(wb, ws, last)
    cols = headers(ws)

    unknown = {ws.cell(r, cols["Status"]).value for r in range(2, last + 1)} - set(LABELS)
    if unknown:
        raise ValueError(f"Status not in LABELS: {unknown}")

    ws.conditional_formatting = ConditionalFormattingList()
    for key in [k for k in ws._cells if k[0] > last]:  # empty styled rows
        del ws._cells[key]
    for row in [r for r in ws.row_dimensions if r > last]:
        del ws.row_dimensions[row]
    for rule in ws.data_validations.dataValidation:
        col = re.match(r"[A-Z]+", str(rule.sqref)).group()
        rule.sqref = MultiCellRange(f"{col}2:{col}{last}")

    for r in range(2, last + 1):
        ws.cell(r, cols["Application Status"]).value = LABELS[ws.cell(r, cols["Status"]).value]
        ws.cell(r, cols["Resume File"]).value = file_label(ws.cell(r, cols["Resume & Cover Letter"]).value)
        url = str(ws.cell(r, cols["Job URL"]).value or "")
        for name in ("Position", "Job Link"):
            ws.cell(r, cols[name]).hyperlink = None
        cell = ws.cell(r, cols["Job Link"])
        cell.value = None
        if url.startswith("http"):
            cell.hyperlink = url
            cell.value = "Open job"

    thin = Side(style="thin", color="FFFFFF")
    for name, col in cols.items():
        dim = ws.column_dimensions[get_column_letter(col)]
        dim.width, dim.hidden = WIDTHS.get(name, 16), name in SHOWN
        side = "center" if name in CENTER else "left"
        place = Alignment(horizontal=side, vertical="center", wrap_text=name in WRAP,
                          indent=0 if side == "center" else 1)
        head = ws.cell(1, col)
        head.font, head.fill = font("FFFFFF", bold=True), PatternFill("solid", fgColor=NAVY)
        head.alignment, head.border = Alignment(horizontal=side, vertical="center", wrap_text=True, indent=place.indent), Border(right=thin)
        for r in range(2, last + 1):
            cell = ws.cell(r, col)
            cell.font, cell.fill, cell.border, cell.alignment = font(), PatternFill(), LINE, copy(place)
            if isinstance(cell.value, datetime):
                cell.number_format = "yyyy-mm-dd"
            if name == "Company":
                cell.font = font(bold=True)
            elif name == "Job Link":
                cell.font = font(LINK, underline="single")
            elif name == "Application Status":
                back, ink = COLORS[cell.value]
                cell.fill, cell.font = PatternFill("solid", fgColor=back), font(ink, bold=True)
    ws.row_dimensions[1].height = 34
    for r in range(2, last + 1):
        long = any(len(str(ws.cell(r, cols[n]).value or "")) > 1.75 * WIDTHS[n]
                   for n in ("Company", "Position", "Resume File"))
        ws.row_dimensions[r].height = 48 if long else 34

    ws.sheet_view.showGridLines = False
    ws.freeze_panes = "D2"
    visible = max(c for n, c in cols.items() if n not in SHOWN)
    ws.auto_filter.ref = f"A1:{get_column_letter(visible)}{last}"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    wb.active = wb.sheetnames.index(DATA)
    for sheet in wb:
        sheet.sheet_view.tabSelected = sheet.title == DATA


def records(wb):
    """Every stored value by header name, without the display columns."""
    ws = wb[DATA]
    cols = {n: c for n, c in headers(ws).items() if n not in SHOWN.values()}
    return [{n: ws.cell(r, c).value for n, c in cols.items()} for r in range(2, data_end(ws) + 1)]


def main(source, target):
    stamp = os.stat(source).st_mtime_ns
    wb = load_workbook(source)
    before = records(wb)
    apply(wb)
    temp = target + ".tmp.xlsx"
    wb.save(temp)
    if records(load_workbook(temp)) != before:
        os.remove(temp)
        sys.exit("Stopped: the data would have changed. The file was not touched.")
    if os.stat(source).st_mtime_ns != stamp:
        os.remove(temp)
        sys.exit("Stopped: someone else saved the file meanwhile. Run it again.")
    os.replace(temp, target)
    print(f"OK: {len(before)} applications, data unchanged, saved to {target}")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[-1])
