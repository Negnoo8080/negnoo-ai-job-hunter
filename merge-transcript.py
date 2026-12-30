"""Merge an application's resume with your transcript into one PDF, for postings that ask for both.

Usage:
    python merge-transcript.py applications/NN-folder [more folders]

The transcript path is "transcript_pdf" in profile.json. Rerun after the transcript is
reissued; it overwrites the merged file.
"""
import glob
import json
import os
import sys

from pypdf import PdfReader, PdfWriter

HERE = os.path.dirname(os.path.abspath(__file__))
if not os.path.exists(os.path.join(HERE, "profile.json")):
    sys.exit("ERROR: profile.json is missing. Run /job-setup first.")
with open(os.path.join(HERE, "profile.json"), encoding="utf-8") as f:
    PROFILE = json.load(f)
T = os.path.join(HERE, PROFILE.get("transcript_pdf") or "")
if not PROFILE.get("transcript_pdf") or not os.path.isfile(T):
    sys.exit("ERROR: set transcript_pdf in profile.json to your transcript PDF first.")
if len(sys.argv) < 2:
    sys.exit(__doc__)

for d in sys.argv[1:]:
    found = [f for f in glob.glob(os.path.join(d, "*_Resume.pdf")) if "Transcript" not in f]
    if not found:
        sys.exit(f"ERROR: no *_Resume.pdf in {d}. Build it with --separate first.")
    out = found[0].replace("_Resume.pdf", "_Resume_and_Transcript.pdf")
    w = PdfWriter()
    for path in (found[0], T):
        for page in PdfReader(path).pages:
            w.add_page(page)
    w.add_metadata({"/Title": f"{PROFILE['name']} Resume and Transcript", "/Author": PROFILE["name"]})
    w.write(out)
    print("OK", out, len(w.pages), "pages")
