# Negnoo AI Job Hunter

**An AI agent that hunts jobs for you.** A [Claude Code](https://docs.claude.com/en/docs/claude-code/overview) agent that runs a job search end to end, for any field: it reviews and scores postings, builds a tailored one-page resume and cover letter for each one, fills application forms, tracks every application in a spreadsheet, reads employer replies, prepares you for interviews and drafts networking messages.

It ships with **no personal data**. On the first run it interviews you about your background, goals and rules, then customizes itself from your answers.

> ⭐️ **If this helps your job search, give it a star!** It helps other job seekers find it too.

## What it does

| Skill | What happens |
|---|---|
| `job-setup` | First run. Asks you questions (or reads your existing resume), then writes your private profile, rules and tracker. |
| `job-apply` | Paste a job link: eligibility check, match score out of 100, legitimacy check, tailored resume + cover letter PDF, form filling, final quality check, tracker update. |
| `job-inbox` | Reads replies in your job-search inbox (read-only) and moves applications to Assessment, Interview, Offer or Rejected. |
| `job-interview` | Builds an interview prep file: company research, job analysis, likely questions, STAR answers from your real experience, questions to ask. |
| `job-outreach` | Finds the recruiter, a team member and an alumnus at the company and drafts short LinkedIn messages. Drafts only; you send them. |

### Python tools

- `resume-builder.py`: builds an ATS-friendly PDF (resume on page 1, cover letter on page 2) from your `profile.json` and a small per-job config. Guarantees exactly one page and shortens long bullets at clause boundaries instead of shrinking fonts.
- `tracker.py`: the only way the agent reads or writes `tracker.xlsx`. Blocks duplicate applications, validates values, sets status dates and follow-up dates, lists deadlines (`due`) and response rates (`stats`), and uses a file lock so parallel tasks cannot overwrite each other.
- `check.py`: pre-submit checks on a package: file name, page count, the right company in the letter, no other company's name, contact details, no skills from your never-claim list, no leftover placeholders.
- `format_tracker.py`: keeps the spreadsheet readable (status colours, clickable job links, frozen headers).
- `merge-transcript.py`: appends your transcript to the resume when a posting asks for one.

## Setup

1. Install [Claude Code](https://docs.claude.com/en/docs/claude-code/overview) and Python 3.10+.
2. Clone and install:
   ```bash
   git clone https://github.com/Negnoo8080/negnoo-ai-job-hunter.git
   cd negnoo-ai-job-hunter
   pip install -r requirements.txt
   ```
3. Start Claude Code in the folder and run the setup:
   ```bash
   claude
   ```
   then type `/job-setup`. Answer the questions (about 10 minutes). Have your resume handy to make it faster.
4. Paste a job link to apply, or say "check my inbox".

For form filling and inbox reading, Claude Code needs a browser tool (for example Claude in Chrome) and, if you want inbox checks, read access to your email.

## How customization works

Every personal detail lives in files that are created during setup and never committed (see `.gitignore`):

| Template (public) | Your file (private) | Holds |
|---|---|---|
| `profile.example.json` | `profile.json` | Resume content: contact line, experience bullets, skills, projects, certifications, and resume *tracks* (one per kind of role you apply to) |
| `agent-rules.template.md` | `agent-rules.md` | Your targets, eligibility rules, scoring weights, never-claim list, submission mode, privacy limits |
| (none) | `application-answers.md` | Standard form answers |
| (none) | `tracker.xlsx` | Every posting and its status |

Placeholders look like `[Your full name]`. The agent refuses to start real work while any are left.

## Safety rules built in

- Only true facts: nothing is added to your resume that you did not give it; missing details become `[add: ...]` for you to fill in.
- Never types passwords, creates accounts, enters verification codes or solves CAPTCHAs.
- Email access is read-only. Networking messages are drafts only.
- You choose whether it asks before each Submit.
- Likely scam postings are skipped.

## Project layout

```
CLAUDE.md                  agent entry point (loads your agent-rules.md)
agent-rules.template.md    rules template, filled by /job-setup
profile.example.json       resume content template
.claude/skills/            job-setup, job-apply, job-inbox, job-interview, job-outreach
resume-builder.py  tracker.py  check.py  format_tracker.py  merge-transcript.py
```

## License

MIT. See [LICENSE](LICENSE).
