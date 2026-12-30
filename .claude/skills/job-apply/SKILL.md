---
name: job-apply
description: Apply to a job posting end to end - review it, score it, build a tailored resume and cover letter PDF in its own folder, fill the application form, run the final check, submit (or hand over, per the user's submission mode) and log it in tracker.xlsx. Use when the user pastes a job posting or link, or when a search finds a fit.
---

# job-apply

Follow CLAUDE.md and agent-rules.md for every rule. If setup is not finished, run job-setup first.

1. **Get the posting.** Open the link in its own browser tab. From a job board, follow it to the employer's own apply page (company site or its application system). Prefer the employer's own page.
2. **Duplicate check.** `python tracker.py list` for the same Job ID, URL, or company + job title. Never apply twice.
3. **Review.** Pay, term and dates, location and work model, track, requirements met and gaps, the eligibility check, match score and priority with a one-line reason. Below the threshold or not eligible: do not apply; log it as Closed with the reason.
4. **Legitimacy check.** Quick web search on the company and posting. Likely scams are logged as Closed with the reason, never applied to.
5. **Build the package.**
   - Use the row's # in tracker.xlsx. If there is no row yet, add it first with Status = Reviewed to get its number.
   - Create `applications/NN-company-shortjobtitle/`.
   - Write `config.json` there: the matching track, small true tailoring (summary focus, skills order, bullet order, projects) and the cover letter. Only facts from profile.json and agent-rules.md.
   - Run `python resume-builder.py applications/NN-.../config.json applications/NN-.../<file_prefix>_Company_Position.pdf --separate`. The main PDF must be exactly 2 pages (resume + cover letter).
   - If the posting asks for a transcript, run `python merge-transcript.py applications/NN-...`.
   - Render page 1 and look at it, then run `python check.py <#>` and fix every FAIL.
   - Update the row: Status = Prepared, Resume & Cover Letter = the PDF path.
6. **Save the posting** as `job-post.md` (title, company, URL, date saved, full text) and `notes.md` (track, why it fits, eligibility wording, short why-this-company and why-this-role answers in the user's voice).
7. **Fill the form** with agent-rules.md and application-answers.md. Attach this job's own PDF. If the site needs a sign-in, account creation, a code or a CAPTCHA, stop: that is a blocker for the user.
8. **Final check.** Run the quality check in agent-rules.md on the review page: every answer under the right question, contact details, dates, this job's PDF attached.
9. **Submit or hand over.** Follow the submission mode in agent-rules.md. If the user must approve each one, stop here, show the summary and wait. Count it as Applied only after the site shows a confirmation.
10. **Log it right away.** `python tracker.py update <#>` with the new Status and a Next Step that says what happened. A blocked application stays Prepared with the blocker in Next Step.
11. **Report** in the user's language: one short line per posting (applied, waiting for approval, or skipped and why).

## Form tips
- React-based forms (for example Workday) may ignore plain value changes: use the native value setter and fire input/change events, then read the value back.
- Open dropdowns one at a time, pick the option, then read the field back and retry if it is wrong.
- Pick dates with the calendar control rather than typing, when typing is not accepted.
- If a Save/Continue button stays disabled, reload, refill and re-read every answer before Submit.
