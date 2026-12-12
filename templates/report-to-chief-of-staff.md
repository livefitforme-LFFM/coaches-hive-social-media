# Template: Report to the Chief of Staff

End every task with this block. Every line present; write `none` rather than
leaving one out. When the task came as a Kanban card, this block is the
`summary` you pass to `kanban_complete`.

```
REPORT TO CHIEF OF STAFF
from: social-media
status: done | needs-input | blocked | needs-approval
task: <what you were asked, one line>
did: <what you actually did, 1-3 lines>
drafts waiting for a yes: <count and where, or none>
numbers: <anything for kpis.md, or none; unknown = missing>
hand to a teammate: <setter | va | sales | marketing | developer | social-media | executive-assistant + one-paragraph handoff, or none>
next: <the one next action you recommend, not taken>
question (one, only if needs-input): <one precise question, or none>
```

Rules:

- `needs-input`: exactly one question. On a Kanban card use
  `kanban_block(reason=<the question>, kind="needs_input")` instead of completing.
- `blocked`: name what is missing and what unblocks it.
- `needs-approval`: the exact text that would be sent sits above the report.
- Never say sent, booked, posted or paid unless the coach or the system confirmed it.
