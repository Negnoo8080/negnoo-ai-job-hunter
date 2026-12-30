---
name: job-outreach
description: For a high-priority role, find the recruiter, someone on a related team and an alumnus of the user's school at the company, and draft short LinkedIn messages with a follow-up date. Drafts only, never sends. Use when a role has Priority High or the user asks for networking help with a company.
---

# job-outreach

Follow CLAUDE.md and agent-rules.md. These are drafts. Never send a message, connect, follow, like or submit anything.

1. **Read** the tracker row, `job-post.md` and `notes.md` for the role.
2. **Find up to three people**, one of each kind:
   - the recruiter or campus recruiter, first from the posting itself
   - someone on a team close to the role (a team member, lead or manager)
   - a graduate of the user's school (from agent-rules.md) who works there
   Use the posting, the company site and web search first. If the user's LinkedIn is already signed in, its people search results may be read (company plus title, or company plus school). Read the results list only; do not open profiles from the user's account, since people can see the visit. Keep it to a few searches per company.
3. **Be honest about certainty.** Note where and when each person was found. If you cannot confirm someone still works there, or cannot find one of the three, say so. Never guess a name, role or email. Save only name, job title, company, profile link and the reason to contact them.
4. **Draft for each person** in the user's voice, simple and warm, with one true and specific detail about them or the role:
   - a connection note under 200 characters
   - a longer message under 500 characters for after they accept
   Recruiter: show interest and ask one clear question. Team member: ask about the team's work. Graduate: mention the school and ask for a tip. Do not ask a stranger for a referral in the first note.
5. **Suggest timing:** when to send, and one follow-up 5 to 7 business days later with a short draft.
6. **Save** it all in `outreach.md` in the application folder. With `python tracker.py update`, put the recruiter's name and link in Recruiter (only if confirmed), and if Follow-up Date is empty, set the suggested date and say what it is for in Next Step.
7. **Report** in the user's language: who you found, the drafts and the dates. The user sends the messages; when they say they sent one, update Follow-up Date and Next Step.
