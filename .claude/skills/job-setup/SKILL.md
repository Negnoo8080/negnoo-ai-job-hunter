---
name: job-setup
description: First-run setup. Interview the user about their background, target jobs and rules, then create their private agent-rules.md, profile.json, application-answers.md and tracker.xlsx from the templates. Use on the first run, when agent-rules.md or profile.json is missing or still has [bracket] placeholders, or when the user types /job-setup or asks to change their profile.
---

# job-setup

Goal: turn the templates into the user's own private files by asking questions, never by guessing. Every value comes from the user's answers or from a file they give you.

## 0. Start
- Check what exists: `agent-rules.md`, `profile.json`, `application-answers.md`, `tracker.xlsx`. If some are already filled, only ask about the `[brackets]` still left, or about the part the user wants to change.
- Say in two lines what will happen: about 10 minutes of questions, the answers stay on this computer only (they are in .gitignore), and any question can be skipped.
- Ask which language they want for reports, and use it from then on.

## 1. Fastest path: an existing resume
Ask whether they have a resume (PDF, DOCX or pasted text) or a LinkedIn profile export. If yes, read it and draft the answers from it, then show the draft and ask them to confirm or fix each part. Never add anything that is not in their resume or answers.

## 2. Ask in small rounds (3 to 5 questions at a time, wait for answers)
Use the AskUserQuestion tool for choices and plain questions for free text.
1. **Who you are:** full name, city and region, email, phone (or leave it off), LinkedIn, GitHub, portfolio or other links.
2. **What you want:** field, job types (internship, co-op, full-time, part-time, contract), level, start date and length, locations, remote/hybrid/on-site, commute limits, salary floor if any, industries to prefer or avoid.
3. **Eligibility:** credential and status (student, graduate, years of experience), work authorization in the target country (only whether they are allowed to work and need sponsorship, never ID numbers), postings they are NOT eligible for.
4. **Experience:** for each job: company, title, city, dates, what they did, tools, and real results with numbers they are willing to stand behind. Help them turn this into 3 to 5 strong, true bullets and get approval for each.
5. **Skills:** skills they can discuss in an interview, and skills or tools they must never claim.
6. **Education, projects, certifications:** program, school, dates, courses worth listing; 2 to 6 projects with tools and results; certificates with issuer and date or "In progress".
7. **Tracks:** the 1 to 5 kinds of roles they apply to (for example "software", "data", "marketing", "design"). For each: the text for "looking for", which skill groups and projects to show first, and the bullet order.
8. **Rules:** submission mode (ask before every Submit, or submit after the final check), which email inbox to read for replies (read-only), anything never to touch (for example a current employer's accounts), personal traits for cover letters, things never to mention.
9. **Form answers:** common application questions (work authorization, sponsorship, relocation, notice period, how they heard about the job, voluntary self-identification: default "prefer not to say" unless they choose otherwise). Never ask for passwords, government ID numbers, bank details or date of birth.

## 3. Write the files
- `profile.json` from `profile.example.json`: replace every `[bracket]`, delete keys the user does not want (for example an empty phone), keep the structure.
- `agent-rules.md` from `agent-rules.template.md`: fill every `[bracket]`; adjust the scoring weights and thresholds only if the user asks.
- `application-answers.md`: one line per question and answer.
- `python tracker.py init` to create the empty tracker.
- Never write these files to a public place, a commit or a web search.

## 4. Check
1. Search all four files for `[` placeholders that are still left; ask about each one or remove it with the user's OK.
2. Run `python resume-builder.py --master master-resume.pdf`, render page 1 and look at it. It must be one page. Fix with the user if it is too long.
3. Show the user the master resume and a short summary of their rules (tracks, score threshold, submission mode).

## 5. Finish
Tell the user, in their language, what was created and how to start: paste a job posting link to run job-apply, or ask "check my inbox" for job-inbox. Suggest running /job-setup again whenever something changes (a new job, project or certificate).
