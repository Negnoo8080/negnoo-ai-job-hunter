"""Build a one-page resume (page 1) and a cover letter (page 2) as one ATS-friendly PDF.

All personal content comes from profile.json (created by /job-setup from profile.example.json).
Each application has a small config.json that picks a track and tailors it.

Usage:
    python resume-builder.py <config.json> <output.pdf> [--separate]
    python resume-builder.py --master <output.pdf>      the untailored resume from the "general" track

--separate also writes <output>_Resume.pdf and <output>_Cover_Letter.pdf, for forms that
ask for two files.

Config (JSON):
    track             a key of "tracks" in profile.json (default "general")
    summary           optional text that replaces the summary
    looking_for       optional text that replaces the track's {looking_for}
    skills            optional list of skill keys from profile.json, or [label, value] pairs
    experience_order  optional {job key: [bullet indexes or full bullet strings]}
    projects          optional list of project keys or full project strings
    cover_letter      {date, company, address_lines, greeting, paragraphs, closing}

The resume must fit on exactly 1 page (long bullets are shortened at clause boundaries
when needed; fonts never change) and the whole PDF must be exactly 2 pages.
"""
from io import BytesIO
import json
import os
import re
import sys

from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import HRFlowable, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
MARGINS = dict(leftMargin=0.5 * 72, rightMargin=0.5 * 72, topMargin=0.4 * 72, bottomMargin=0.4 * 72)
W = letter[0] - 1.0 * 72

name_style = ParagraphStyle("name", fontName="Times-Roman", fontSize=24, leading=27, alignment=TA_CENTER)
contact_style = ParagraphStyle("contact", fontName="Helvetica", fontSize=8.3, leading=11, alignment=TA_CENTER)
head = ParagraphStyle("head", fontName="Times-Roman", fontSize=12.5, leading=14, spaceBefore=5)
body = ParagraphStyle("body", fontName="Helvetica", fontSize=9, leading=11.52)
bul = ParagraphStyle("bul", parent=body, leftIndent=12, bulletIndent=0, bulletFontSize=7, bulletOffsetY=2)
right = ParagraphStyle("right", parent=body, alignment=2)
cl_body = ParagraphStyle("cl", fontName="Helvetica", fontSize=10.5, leading=14.5, spaceAfter=9)
cl_line = ParagraphStyle("cl_line", fontName="Helvetica", fontSize=10.5, leading=14.5)


def load_profile():
    path = os.path.join(HERE, "profile.json")
    if not os.path.exists(path):
        sys.exit("ERROR: profile.json is missing. Run /job-setup first (it is made from profile.example.json).")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


P = None  # the profile, loaded in main()


def section(t):
    return [Paragraph(t, head), HRFlowable(width="100%", thickness=0.8, color=colors.black, spaceBefore=1, spaceAfter=3)]


def b(t):
    return Paragraph(t, bul, bulletText="•")


def rows(*pairs):
    """Lines with the right-hand text (dates, location) aligned to the right margin."""
    t = Table([[Paragraph(l, body), Paragraph(r, right)] for l, r in pairs], colWidths=[W * 0.7, W * 0.3])
    t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                           ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                           ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return [t, Spacer(1, 1)]


def header():
    c = P["contact"]
    parts = [c.get("location"), c.get("phone")]
    if c.get("email"):
        parts.append(f'<a href="mailto:{c["email"]}">{c["email"]}</a>')
    parts += [f'<a href="{l["url"]}">{l["label"]}</a>' for l in c.get("links", [])]
    return [Paragraph(P["name"].upper(), name_style),
            Paragraph(" | ".join(p for p in parts if p), contact_style),
            Spacer(1, 2)]


def resume_content(cfg):
    """The editable resume content (bullet lists) for one application."""
    tracks = P["tracks"]
    name = cfg.get("track", "general")
    if name not in tracks:
        sys.exit(f"ERROR: unknown track '{name}'. Use one of: {', '.join(tracks)}")
    track = tracks[name]
    jobs = {j["key"]: j for j in P.get("experience", [])}
    order = {**track.get("experience_order", {}), **cfg.get("experience_order", {})}
    experience = []
    for key, job in jobs.items():
        picks = order.get(key, list(range(len(job["bullets"]))))
        experience.append({**job, "bullets": [job["bullets"][i] if isinstance(i, int) else i for i in picks]})
    skills = []
    for s in cfg.get("skills") or track.get("skills") or list(P.get("skills", {})):
        skills.append(tuple(s) if isinstance(s, list) else tuple(P["skills"][s]))
    projects = [P["projects"].get(p, p) for p in (cfg.get("projects") or track.get("projects") or list(P.get("projects", {})))]
    looking = cfg.get("looking_for") or track.get("looking_for") or P.get("target", {}).get("looking_for", "")
    return {"summary": cfg.get("summary") or P.get("summary", "").replace("{looking_for}", looking),
            "skills": skills, "experience": experience, "projects": projects}


def resume_story(c):
    story = header()
    for title, kind in P["sections"]:
        if kind == "summary" and c["summary"]:
            story += section(title) + [Paragraph(c["summary"], body)]
        elif kind == "education" and P.get("education"):
            story += section(title)
            for e in P["education"]:
                story += rows((f"<b>{e['title']}</b>", e.get("right", "")), (e.get("subtitle", ""), e.get("subright", "")))
                story += [b(t) for t in e.get("bullets", [])]
        elif kind == "skills" and c["skills"]:
            story += section(title) + [Paragraph(f"<b>{k}:</b> {v}", body) for k, v in c["skills"]]
        elif kind == "experience" and c["experience"]:
            story += section(title)
            for i, job in enumerate(c["experience"]):
                if i:
                    story.append(Spacer(1, 2))
                story += rows((f"<b>{job['company']}</b>", job.get("dates", "")),
                              (f"<i>{job['title']}</i>", job.get("location", "")))
                story += [b(t) for t in job["bullets"]]
        elif kind == "projects" and c["projects"]:
            story += section(title) + [b(t) for t in c["projects"]]
        elif kind == "certifications" and P.get("certifications"):
            story += section(title) + [b(t) for t in P["certifications"]]
    return story


def cover_story(cl):
    for k in ("date", "company", "greeting", "paragraphs", "closing"):
        if k not in cl:
            sys.exit(f"ERROR: cover_letter is missing '{k}'.")
    story = header() + [Spacer(1, 4), HRFlowable(width="100%", thickness=0.6, color=colors.black, spaceBefore=2, spaceAfter=16)]
    story.append(Paragraph(cl["date"], cl_body))
    story.append(Paragraph(cl["company"], cl_line))
    story += [Paragraph(line, cl_line) for line in cl.get("address_lines", [])]
    story.append(Spacer(1, 12))
    story.append(Paragraph(cl["greeting"], cl_body))
    story += [Paragraph(p, cl_body) for p in cl["paragraphs"]]
    story.append(Spacer(1, 4))
    story.append(Paragraph(cl["closing"], cl_line))
    story.append(Paragraph(P["name"], cl_line))
    return story


def render(story, out, title=None):
    doc = SimpleDocTemplate(out, pagesize=letter, title=title or f"{P['name']} Resume", author=P["name"], **MARGINS)
    doc.build(story)


def pages(story):
    buf = BytesIO()
    render(story, buf)
    buf.seek(0)
    return len(PdfReader(buf).pages)


def plain(t):
    return re.sub(r"<[^>]+>", "", t)


def line_count(t):
    return round(b(t).wrap(W - 12, 1000)[1] / bul.leading)


def shorten(t):
    """Cut as little as possible from the end of a bullet so it takes one line less, or None."""
    head_end = t.find("</b>")
    head_end = t.find(":", head_end) + 1 if head_end != -1 else 0
    text = t.rstrip(".")
    # Only cut at clause boundaries, never inside a list or inside parentheses.
    pattern = (r",? and (?=(?:a |an |add |\w+ed\b))|, including | through | for | using | with (?=(?:a |an |input ))"
               r"|, (?=\w+ed\b)")
    cuts = [m.start() for m in re.finditer(pattern, text)
            if m.start() > head_end + 25 and text[:m.start()].count("(") == text[:m.start()].count(")")
            and not (m.group() == " for " and "such as" in text[:m.start()])]
    for cut in reversed(cuts):
        new = text[:cut].rstrip(", ") + "."
        if line_count(new) < line_count(t):
            return new
    return None


def fit_resume(c):
    """Shorten the longest bullets until the resume fits on one page. Fonts never change."""
    changed = []
    while pages(resume_story(c)) > 1:
        cands = [(len(plain(t)), ("projects", i, None), t) for i, t in enumerate(c["projects"])]
        cands += [(len(plain(t)), ("experience", j, i), t) for j, job in enumerate(c["experience"])
                  for i, t in enumerate(job["bullets"])]
        for _, (kind, a, i), t in sorted(cands, key=lambda x: -x[0]):
            new = shorten(t)
            if new:
                changed.append((plain(t), plain(new)))
                if kind == "projects":
                    c["projects"][a] = new
                else:
                    c["experience"][a]["bullets"][i] = new
                break
        else:
            sys.exit("ERROR: the resume does not fit on one page and no bullet can be shortened further. "
                     "Remove a project or a bullet in the config.")
    for old, new in changed:
        print(f"Shortened to fit one page:\n  before: {old}\n  after:  {new}")
    return c


def main():
    global P
    P = load_profile()
    args = sys.argv[1:]
    separate = "--separate" in args
    args = [a for a in args if a != "--separate"]
    if len(args) == 2 and args[0] == "--master":
        c = fit_resume(resume_content({"track": "general"}))
        render(resume_story(c), args[1])
        print(f"Resume pages: {pages(resume_story(c))}\nOK: {args[1]}")
        return
    if len(args) != 2:
        sys.exit(__doc__)
    cfg_path, out = args
    with open(cfg_path, encoding="utf-8") as f:
        cfg = json.load(f)
    if "cover_letter" not in cfg:
        sys.exit("ERROR: the config needs a 'cover_letter' object (page 2).")

    c = fit_resume(resume_content(cfg))
    resume_pages = pages(resume_story(c))
    cover_pages = pages(cover_story(cfg["cover_letter"]))
    if cover_pages != 1:
        sys.exit(f"ERROR: the cover letter is {cover_pages} pages. Shorten the paragraphs so it fits on one page.")
    render(resume_story(c) + [PageBreak()] + cover_story(cfg["cover_letter"]), out)
    total = len(PdfReader(out).pages)
    print(f"Resume pages: {resume_pages} | Cover letter pages: {cover_pages} | Total PDF pages: {total}")
    if resume_pages != 1 or total != 2:
        sys.exit(f"ERROR: expected resume = 1 page and PDF = 2 pages, got resume = {resume_pages}, PDF = {total}.")
    print(f"OK: {out}")
    if separate:
        base = re.sub(r"\.pdf$", "", out)
        render(resume_story(c), base + "_Resume.pdf")
        render(cover_story(cfg["cover_letter"]), base + "_Cover_Letter.pdf", f"{P['name']} Cover Letter")
        print(f"OK: {base}_Resume.pdf\nOK: {base}_Cover_Letter.pdf")


if __name__ == "__main__":
    main()
