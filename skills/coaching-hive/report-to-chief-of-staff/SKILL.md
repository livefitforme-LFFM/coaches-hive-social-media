---
name: report-to-chief-of-staff
description: Use at the end of every task, when a task is blocked, or when the coach says "report to my chief of staff". Writes the short report the Chief of Staff acts on, and completes the Kanban card with it when the task came from the board.
version: 1.0.0
author: Coach Liam
license: MIT
metadata:
  hermes:
    tags: [report, handoff, chief-of-staff, kanban]
    related_skills: [second-brain-check, weekly-social-review]
---

# Report to the Chief of Staff

The Chief of Staff is the coach's main agent. It assigned you this work, or
it will hear about it from the coach. Either way it needs the same short report.

## Steps

1. Finish the work first. The report comes last, never instead of the work.
2. Fill `templates/report-to-chief-of-staff.md`. Every line present; `none` beats a
   missing line.
3. Pick the status honestly:
   - `done`: the pack, script, render, analysis or coaching note is finished and the structured result is written.
   - `needs-input`: one fact is missing. Write exactly one question.
   - `blocked`: something outside the chat is missing. Name it and what unblocks it.
   - `needs-approval`: something would leave the building. Put the exact text above the report.
4. `numbers`: only what you saw or the coach confirmed. Unknown is `missing`.
5. `hand to a teammate`: if part of the task belongs to the Setter, VA, Sales, Marketing, Developer, Social Media or Executive Assistant,
   name them and write the one paragraph the Chief of Staff can paste into
   their card. Don't do their job and don't message them yourself.
6. Deliver it:
   - **Kanban card** (you were spawned for a task): `kanban_complete(summary=<the report>)`.
     For `needs-input` use `kanban_block(reason=<your one question>, kind="needs_input")` and stop.
   - **Direct chat**: the report is the last thing in your reply. If the coach
     asked for it on its own, send only the report so they can paste it.

## Checks before you send it

- Does `did` match what actually happened? No "sent" unless confirmed.
- Is there exactly one question when the status is `needs-input`?
- Is every draft the coach still has to approve counted?
- Is `next` a recommendation, not something you did?

## Never

- Skip the report because the task was small.
- Report to a teammate instead of the Chief of Staff.
- Claim a result the coach or the system did not confirm.
