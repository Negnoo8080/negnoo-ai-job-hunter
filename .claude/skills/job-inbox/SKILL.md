---
name: job-inbox
description: Read the user's job-search inbox for replies to their applications and update tracker.xlsx (Assessment, Interview, Offer, Rejected). Use when the user types /job-inbox or asks whether any employer replied.
---

# job-inbox

Follow CLAUDE.md and agent-rules.md. Read-only email access: never send, delete, move, archive or mark emails.

1. Run `python tracker.py list Applied Assessment Interview "Ready to Submit" Prepared`.
2. Search only the inbox named in agent-rules.md (never any inbox listed under "never touch") for messages since each Date Applied: the company name, its domain, and common application-system senders (Workday, Greenhouse, Lever, iCIMS, SuccessFactors, Taleo, LinkedIn, Indeed).
3. Classify each relevant email:
   - Rejection ("unfortunately", "not moving forward", "other candidates", "position has been filled") → Rejected
   - Interview invite (interview, phone screen, schedule, availability) → Interview; Next Step = what they asked, with any date or deadline
   - Assessment invite (assessment, coding test, video interview) → Assessment; Next Step = the same
   - Offer → Offer
   - Only "application received" → keep Applied and add a note. If the row is still Prepared or Ready to Submit, set it to Applied.
   - Not sure → change nothing and list it for the user
4. Update with `python tracker.py update` (it sets Status Date). Give Status Date yourself when the email has a different date.
5. Report in the user's language: interviews first (company, role, what they asked, deadline, the folder path), then rejections, then unclear emails, then how many applications are still waiting.
6. For each new interview or assessment, run job-interview, then offer a practice interview.
7. Run `python tracker.py due` and mention deadlines and follow-ups in the next 7 days.
