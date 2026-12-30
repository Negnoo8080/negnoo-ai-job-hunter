---
name: job-interview
description: Build an interview preparation package for a role - company research, job analysis, likely technical and behavioural questions, STAR answers from the user's true experience, and questions to ask. Use when an interview or assessment invite arrives or the user asks to prepare for an interview.
---

# job-interview

Follow CLAUDE.md and agent-rules.md. Never reply to the invite, book a time or accept anything for the user.

1. **Collect** the tracker row, `job-post.md`, `notes.md`, the PDF that was sent, and what the invite says (type, date, time zone, length, people, platform, deadline). If the role has no folder, create `applications/NN-company-shortjobtitle/`. If the posting was not saved, look for it online and say so if it is gone.
2. **Write `interview-prep.md`** in that folder, in simple language, most useful first:
   1. **At a glance:** date, time, format, people, deadline, what to bring, what the user still has to do
   2. **Company research:** what they do, products, recent news, values, the team if known, with links and dates
   3. **Job analysis:** what they care about most, the user's proof for each point, honest gaps and a good way to answer them
   4. **Role questions:** 10 to 12 likely technical or role-specific questions with short answers at the user's level, plus topics to review
   5. **Behavioural questions:** 6 to 8 likely ones, each matched to one of the user's stories
   6. **STAR answers:** 4 to 6 drafts (Situation, Task, Action, Result) in the user's voice, about 90 seconds each
   7. **Relevant experience:** the parts of their background that fit this role, with a 30-second version to say out loud
   8. **Questions to ask:** 5 good ones
   For an assessment, replace parts 5, 6 and 8 with the format, likely topics and a short practice plan.
3. **Only true stories.** Build answers from agent-rules.md, profile.json and the resume. When a detail is missing, write `[add: ...]` for the user to fill in. Never invent a result, number, conflict or feeling. Never include an employer's confidential information.
4. Never look for or use leaked questions or answers to a company's live assessment.
5. **Update** the row with `python tracker.py update`: Next Step = what they asked, with the date and deadline.
6. **Report** in the user's language: date and deadline first, the file path, the details to add, and an offer to run a practice interview.
