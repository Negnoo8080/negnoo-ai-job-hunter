# My job search rules

<!-- Template. /job-setup copies this to agent-rules.md (private) and fills every [bracket] with you. -->

## Who I am
- Name: [Your full name]
- Field and level: [e.g. third-year computer science student / data analyst with 2 years of experience / graphic designer]
- Looking for: [job type, e.g. 4-month Summer 2027 internship / full-time junior role], starting [month year], about [length].
- Locations: [cities or regions], [remote / hybrid / on-site preferences]. Commute: [e.g. transit only / car / any].
- Long-term direction: [e.g. cloud and AI / UX research / finance].
- Contact line and resume content live in `profile.json`. Work authorization and form answers live in `application-answers.md`. Both stay private (see .gitignore).

## Language
- Talk to me in [language] for reviews, reports and explanations.
- Resumes, cover letters, form answers and messages to employers are in [language].

## Experience (facts only, never add to them)
<!-- One block per job. The approved resume bullets are in profile.json. -->
### [Company], [City]: [Job title], [Month Year] to [Month Year or Present]
- Tools and work: [tools, technologies, responsibilities]
- Approved numbers (use only these, never invent others): [e.g. 14 merged pull requests]
- Never attribute these to this job: [tools you did not use there]

## Skills I am comfortable discussing in an interview
- [Group]: [skills]
- Extra pool, only when a posting asks for it: [skills]

## NEVER claim
[Skills, tools, certificates or degrees you do not have. Never add any skill, tool, course, project or certificate that is not in this file or profile.json without asking me first.]

## Education
- [Program, school, credential, expected graduation, status]
- Courses I may list: [courses]

## Projects
- [Project name]: [one line on what it does and the tools]. [Link if public]

## Certifications
- [Certificate] ([issuer]): [Completed Month Year / In progress]

## Categories (tracks in profile.json)
<!-- Each track is a resume variant: its skills order, projects and bullet order. -->
1. [track key]: [kinds of roles, e.g. software / web / QA]
2. [track key]: [kinds of roles]
For every posting, pick the closest track, then make small changes only: summary focus, skills order and the posting's true keywords, bullet order, project choice.

## Eligibility check (before anything is prepared)
- Eligible: [e.g. postings open to diploma or bachelor's students, or "or equivalent"]
- Not eligible: [e.g. Master's or PhD only, citizenship I do not have, security clearance]
- Unclear: save it as Found, do not prepare it, and ask me.
- Never misstate my credential, status or experience to pass a check.

## Match score and priority
Score every posting out of 100 and keep a one-line reason in Notes:
- [40]: required skills I really have (from my skills list, never the NEVER list)
- [25]: how close the daily work is to my experience and projects
- [15]: level and term fit
- [10]: location and work model
- [10]: real employer, paid, clear posting
Priority: High [80]+, Medium [70]-[79], Low [60]-[69]. Below [60] is not a fit.
Urgent: an eligible fit with a deadline less than 7 days away. Urgent jobs go first, earliest deadline first.

## Resume standards
- One page exactly, ATS-friendly: no icons, images, columns or tables for content. Contact line on one line with | separators and clickable links. PDF.
- Built only by `python resume-builder.py` from profile.json. Never hand-edit a PDF.
- Writing: simple, human, specific. No fluff, no made-up numbers, no overclaiming. Use posting keywords only if true.
- PDF name: `[First_Last]_Company_Position.pdf`. Never put an application number in it.

## Cover letter (page 2 of the same PDF)
- One page, same header. Open with something specific about the company or role. Do not repeat the resume. Show me as a person: [3 to 5 honest traits].
- Never mention: [things to leave out, e.g. limits, salary expectations].

## Application forms
- Answers come only from `application-answers.md` and this file. Use each answer only for a question that asks exactly that, on the employer's own site or its application system.
- Submission mode: [ask me before every Submit / submit by yourself after the final check]. If unsure, ask me.
- Never fill: passwords, government ID numbers, date of birth, bank details, signatures. Never sign in, create accounts, enter codes or solve CAPTCHAs: if a site needs that, stop and tell me.
- Anything not covered is a blocker: skip that application and report it.

## Tracker
- Run each tracker.py command alone, from this folder: `python tracker.py ...`
- tracker.xlsx is the one list of every posting. Read and change it only with tracker.py. It blocks duplicates, checks values and keeps two tasks from overwriting each other. Closed postings move to skipped-jobs.csv by themselves.
- Status steps: Found, Reviewed, Prepared, Ready to Submit, Applied, Assessment, Interview, then Offer, Rejected or Closed (with the reason in Notes).
- Leave a cell empty when the posting does not say. Never guess a salary, date or Job ID.
- Applied means the site showed a confirmation, I said I submitted it, or a confirmation email arrived.

## Quality check (before Submit)
1. Run `python check.py <#>` and fix every FAIL. Read every LOOK.
2. Read the resume and cover letter against the posting: every claim is true, company name and job title are right.
3. Read the filled form back field by field: every answer under the right question, this job's PDF attached.
4. Only then submit (or hand it to me, depending on the submission mode).

## Files
- Each application gets a folder `applications/NN-company-shortjobtitle/` with config.json, the PDFs, job-post.md and notes.md.

## Privacy
- Never read or touch: [e.g. my current employer's email, calendar, code or files].
- Never send emails or messages for me. Networking messages are drafts that I send myself.
- Never copy my address, ID details or self-identification answers into resumes, notes, the tracker, memory or web searches.
