---
name: second-brain-check
description: Use before the first task of a session, or when a draft needs a fact you cannot find. Checks the coach's second brain (Module 3) is connected and complete, and interviews the coach to fill any gap.
version: 1.1.0
author: Coach Liam
license: MIT
metadata:
  hermes:
    tags: [second-brain, setup]
    related_skills: [report-to-chief-of-staff]
---

# Second brain check

The second brain is the vault the coach built in Module 3 of the Coaches Hive
(an Obsidian vault kept by Claude Code as an LLM Wiki). Every employee reads it
at `~/second-brain`; `share-brain.sh` links the vault there for every profile.
It is where the coach's offer, exact prices, ideal client, voice and approval rules
live, so every script, caption and strategy starts from facts instead of a guess.

## Steps

1. List `~/second-brain`.
   - **Missing or empty**: tell the coach the second brain is not connected to
     this employee yet, and give them the one command to paste into their main
     Hermes agent chat:
     `curl -fsSL https://raw.githubusercontent.com/livefitforme-LFFM/coaches-hive-social-media/main/share-brain.sh | bash -s /path/to/their/vault`
     (without the path if the vault is already at `~/second-brain`). Stop until it is connected.
2. If `index.md` exists, read it first: it is the catalogue of the wiki. Then
   find the pages that cover these topics (they may be files with these names,
   or wiki pages the index points to):
   `business-profile.md`, `offer.md`, `ideal-client.md`, `voice.md`, `faq.md`,
   `objections.md`, `client-process.md`, `approval-rules.md`, `kpis.md`.
3. For each topic that is missing or near-empty (under 5 lines), note it.
4. If nothing is missing, reply `Second brain OK` and continue the task.
5. If something is missing, tell the coach which topics and ask ONE question at
   a time to fill them. Voice notes are fine. Save each answer to the right
   page as you go (and update `index.md` and `log.md` if the vault has them),
   and the one-line key fact to memory.
6. Never guess to fill a gap. "I don't know yet" is a valid answer: write
   `Not known yet: ask coach` in the page so nobody invents it later.

## Done when

The second brain is connected, every topic exists, the coach has read them
back, and the coach said they're right.
