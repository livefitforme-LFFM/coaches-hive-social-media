# Changelog

All notable changes to the Coaches Hive Social Media distribution.

## 1.0.0 - 2026-12-12

- First Coaches Hive release, lesson 4.6 Your AI Social Media Employee. Draft-and-render release:
  it drafts and renders locally and never posts, schedules, comments,
  messages, uploads or signs in anywhere.
- 30 social media skills in `skills/social-media-core/`, the
  `social-hyperframes` integration skill, 15 HyperFrames skills in
  `skills/hyperframes-video/` (derived from HeyGen's HyperFrames `v0.8.138`,
  Apache-2.0, checksum-locked against `vendor/`), 26 templates, 13 docs, 7
  worked examples, 92 behavior evals, `scripts/validate.py`,
  `scripts/hyperframes_vendor.py`, `scripts/check_upstream_contract.py`,
  `scripts/run_evals.py`, `tests/test_tools.py`, `tests/test_install.py` and
  `tests/test_hyperframes_integration.py`. Run `scripts/validate.py` before
  pushing.
- `config.yaml`: 61 `approvals.deny` rules (pinned HyperFrames CLI
  only, no self-update, cloud render, publish or sign-in, no `hermes cron`
  from the agent, no video downloaders), scheduling, browser, desktop control,
  account connection, image and voice toolsets disabled, `approvals.mode:
  manual`, memory and skill writes behind approval, subagents cannot
  self-approve, `terminal.home_mode: profile`.
- Coaches Hive wiring: the employee reports to the **Chief of Staff** (Module 2,
  lesson 2.3, profile `chief-of-staff`) with the `REPORT TO CHIEF OF STAFF`
  block; the team roster is Chief of Staff, Executive Assistant, Setter, VA,
  Sales, Marketing, Developer, Social Media; hand-backs name those teammates.
  Ads and Support are named in some skills as planned teammates.
- Reads the coach's second brain (Module 3) at `~/second-brain` first for the
  offer, exact prices, ideal client, voice, proof and approval rules, and
  builds `local/creator-profile.md` from it. Added `skills/coaching-hive/`
  (`second-brain-check`, `report-to-chief-of-staff`),
  `templates/report-to-chief-of-staff.md`, `templates/task-brief.md`,
  `docs/chief-of-staff-handoff.md`, `docs/new-employee-checklist.md` and
  `share-brain.sh`.
