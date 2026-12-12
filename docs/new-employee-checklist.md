# Checklist: add a new Coaches Hive AI employee

Every employee follows the same layout and the same rule: it reports to the
**Chief of Staff** (Module 2, lesson 2.3). Copy `coaches-hive-setter` and work
through this list.

## 1. Repository (GitHub, org `livefitforme-LFFM`)

- [ ] Name it `coaches-hive-<id>`. `<id>` is lowercase, letters and hyphens only
      (`setter`, `va`, `sales`, `marketing`, `developer`, `social-media`; next: `ads`, `support`, ...). It is the
      Hermes profile id, so it must be unique on the coach's machine.
- [ ] `distribution.yaml`: `name: <id>`, `version: 1.0.0`, `hermes_requires: ">=0.20.0"`,
      and `distribution_owned` exactly: `distribution.yaml, profile.yaml, SOUL.md,
      config.yaml, templates, skills/coaching-hive`.
- [ ] `profile.yaml`: `display_name`, and a one-paragraph `description` of what it
      **owns**, ending with "Reports every finished task back to the Chief of
      Staff." This is what the Chief of Staff and the Kanban router read.
- [ ] `SOUL.md`: copy the setter's and change only the role paragraph, the
      "When a task belongs to a teammate" bullets, and `from: <id>` in the report.
      Keep "Read first", "Rules you never break", "Your team" (add the new
      employee to the roster, with the arrow on it) and "Report to the Chief of
      Staff" as they are.
- [ ] `config.yaml`: copy as-is (approvals on memory and skill writes).
- [ ] `skills/coaching-hive/`: one folder per skill, each a `SKILL.md` with
      frontmatter (`name`, `description` in quotes if it contains a colon, `version`,
      `author: Coach Liam`, `license: MIT`), then Steps and Never. Always include
      `second-brain-check` and `report-to-chief-of-staff` (copy from the setter,
      change `coaches-hive-setter` to the new repo name in `second-brain-check`).
- [ ] `templates/`: copy `report-to-chief-of-staff.md` (change `from:`) and `task-brief.md`.
- [ ] `docs/`: copy `chief-of-staff-handoff.md` and `architecture.md`, change the
      role, the examples and the hand-back bullets.
- [ ] `share-brain.sh`, `LICENSE`, `.gitignore`, `CHANGELOG.md`: copy.
- [ ] `README.md`: copy the setter's. Change the title, role, lesson number,
      install URL, `-p <id>`, examples, skills table, and add the new repo to the
      team tables.

## 2. Add it to the team everywhere

- [ ] Add the new employee to the "Your team" roster in the `SOUL.md` of every
      other employee (Setter, VA, Sales, Marketing, Developer, Social Media), to the team table in
      `docs/chief-of-staff-handoff.md`, and to the team tables in their READMEs.
      Bump their versions and CHANGELOGs; coaches pick the change up with
      `hermes profile update <id>`.
- [ ] Add a row to the "Who owns what" table in Skool lesson 2.3 (the "Your AI
      team reports to your Chief of Staff" section). The Chief of Staff is built by
      prompt, so that lesson is where coaches teach it the roster.

## 3. Test it before Skool

From your own Chief of Staff chat:

```
hermes profile install https://github.com/livefitforme-LFFM/coaches-hive-<id> --alias
hermes -p <id> model
curl -fsSL https://raw.githubusercontent.com/livefitforme-LFFM/coaches-hive-<id>/main/share-brain.sh | bash
hermes -p <id> chat
```

- [ ] `Run second-brain-check` says `Second brain OK`.
- [ ] One real task ends with a `REPORT TO CHIEF OF STAFF` block.
- [ ] From the Chief of Staff: `hermes kanban create "<task>" --assignee <id>`
      runs and the report comes back on the card.

## 4. Skool lesson (Module 4)

Create lesson `4.x Your AI <Role> Employee` (4.4 is Marketing, 4.5 is Developer, 4.6 is Social Media) with exactly this body, so every
lesson reads the same:

```
AI <Role> Employee: https://github.com/livefitforme-LFFM/coaches-hive-<id>

Description
<the role paragraph from SOUL.md>

This employee reports to your Chief of Staff (Module 2, lesson 2.3). Every task
it finishes ends with a short report your Chief of Staff acts on, and your Chief
of Staff can assign it work.

Steps to install the <Role> AI employee

Go to your Chief of Staff chat inside the Hermes desktop app and paste these one
at a time:

Step 1. Execute this command for me to install this Hermes AI agent:
hermes profile install https://github.com/livefitforme-LFFM/coaches-hive-<id> --alias

Step 2. Execute this command to connect the Hermes <id> AI agent to an AI model:
hermes -p <id> model

Step 3. Execute this command so the new AI employee can read my second brain (Module 3):
curl -fsSL https://raw.githubusercontent.com/livefitforme-LFFM/coaches-hive-<id>/main/share-brain.sh | bash

Step 4. Execute this command to start chatting with the Hermes <id> AI agent:
hermes -p <id> chat

Then open the new <Role> chat and say: Run second-brain-check.

Step 5. Back in your Chief of Staff chat, tell it who joined:
A new AI employee joined my team: <Role> (profile id <id>). It owns <what it owns>.
Assign it work with: hermes kanban create "<task>" --assignee <id>
Every task it finishes ends with a REPORT TO CHIEF OF STAFF block. Bring me anything that needs my yes.
```

Profile ids are lowercase in every command (`-p va`, never `-p VA`).
