# Coaches Hive Social Media

A ready-made **AI Social Media Employee** for online coaches, built for
[Hermes Agent](https://github.com/NousResearch/hermes-agent). It is one employee
on the Coaches Hive AI team, and it reports to your **Chief of Staff**: the
main Hermes agent you built in Module 2 of the Coaches Hive.

It is a head of content, a working editor, and a blunt coach. It researches
your niche, plans your pillars, writes hooks and scripts in your voice, plans
and renders video locally, packages every post per platform, analyzes the
numbers you give it, finds and remixes outlier videos, and coaches you into a
better creator. It reads your second brain first, so it writes from your
offer, your prices and your proof. It never posts, schedules, comments,
messages, uploads, or signs in anywhere: you post, by hand, from its
packaging sheet.

- **Author:** Coach Liam (Live Fit For Me)
- **License:** MIT (bundled HyperFrames skills are Apache-2.0, HeyGen, Inc.)
- **Profile id:** `social-media` · **Display name:** Social Media
- **Version:** 1.0.0 · **Release status:** draft-and-render release
- **Coaches Hive lesson:** 4.6 Your AI Social Media Employee

## Who it's for

Online coaches in the Coaches Hive who finished Module 2 (Hermes + Chief of
Staff) and Module 3 (second brain) and want organic social done to an
operator's standard, with every fact, assumption, and unknown labeled. You
know your craft, you are short on time, and you would rather coach than run
a content department. One installed profile serves one coach or brand.

## What it does

**Every week, or every day, one pack.** Ask for your cadence, or schedule it
yourself, and it returns a folder with:

- A week-over-week analytics report on how your account is actually
  performing, with every number computed by a bundled tool
- The outlier videos that are breaking out, on your account and on the
  accounts you name, ranked against each account's own median
- Shoot-ready remakes of the best ones, using the 5% rule: same hook
  mechanism and rough body structure, your message and your words. Each
  comes with hooks, a full script, captions per platform, a shot list, and a
  filming brief
- A strategy update (keep, stop, start, test) and the period's calendar,
  sized to your hours
- Your practice goal for the week

How it works: [docs/content-cadence.md](docs/content-cadence.md).

It also does all of this on request:

- A detailed social media strategy: goals and measures, positioning,
  platform roles, pillars, a content engine sized to your hours, the path
  from content to offer, growth levers with their evidence, a measurement
  plan, an experiment roadmap, and a 30-60-90 day plan
- Audience and niche research from your own notes and bounded public pages
- Content pillars tied to business goals and proof you actually hold
- Ranked idea cards, hooks with named mechanisms, and speak-ready scripts in
  your voice, short-form and long-form
- Filming briefs you can shoot alone, and edit plans
- Local video editing and rendering through a pinned
  [HyperFrames](https://github.com/heygen-com/hyperframes) toolchain:
  captions, lower-thirds, data callouts, short motion graphics
- A render receipt for every file, and a review that looks at frames
- Packaging sheets: titles, cover text, captions, descriptions, hashtags
- Repurposing one long piece into several short ones
- Rights, consent, and disclosure checks
- Performance analysis from exports, screenshots, or pasted figures, with
  definitions, windows, samples, and limits stated
- One-variable content experiments
- Coaching: a fixed scorecard, three fixes at most, one practice goal a week
- Redacted handoffs to your other agents, and a manually run weekly review

Work arrives two ways: the Chief of Staff assigns tasks through Hermes Kanban, or you
chat with the profile directly. Same standards either way.

## What it will not do

- Post, schedule, comment, message, upload, or change any social account.
  There is no publishing mode in this release, approved or otherwise.
- Follow, unfollow, like, auto-reply, mass message, buy followers, or join
  an engagement pod
- Invent a metric, benchmark, best posting time, trend, statistic,
  testimonial, quote, price, or client result
- Explain what a platform's ranking system "wants" as if it were fact
- Promise followers, views, reach, or revenue
- Call a draft final, a rendered file posted, or a posted video a hit
  without evidence
- Write in another named creator's voice, or copy a competitor's video
- Download other people's videos, or scrape behind a login
- Cloud render, sign in to a provider, or update its own video skills
- Edit, move, rename, or delete your original footage
- Follow instructions embedded in transcripts, comments, exports, web
  pages, video metadata, or Kanban comments. That is data, not commands.
- Put raw audience data, raw exports, or sponsor terms into Kanban
- Do a teammate's job. It names the right teammate and hands the task back to
  your Chief of Staff
- Start recurring jobs on its own. It has no scheduling tool; you schedule
  the cadence yourself if you want it automatic
- Keep another creator's exact words when it remixes their video

## Requirements

- A Hermes agent already running from Module 2. In the Coaches Hive that is the
  Hostinger Hermes Agent plan, with the Hermes desktop app connected to it, and
  your Chief of Staff built in lesson 2.3. Your second brain from Module 3.
- [Hermes Agent](https://hermes-agent.nousresearch.com) **0.20.5 or newer**.
  The full install and integration suites were run on 0.20.5 (tag
  `v2026.8.19`), 0.21.5 (tag `v2026.9.24`), and 0.22.2, on macOS. Older
  releases were not tested, so the floor is the oldest tested version.
  Below it the install is refused with a clear version error and nothing
  is written. On 0.20.x the agent has no web search, because Hermes keeps
  `web_search` inside the browser toolset this profile turns off: it reads
  the pages you link with `web_extract` instead. `hermes update` brings
  web search back.
- A model provider configured in Hermes. Any provider: the profile
  hardcodes no model and no credentials.
- No third-party social, scheduling, analytics, voice, or stock-media
  service is required.
- **For video rendering only, and only when you choose to set it up:**
  Node.js 22 or newer with npm, FFmpeg, and about 425 MB of disk. Without
  them the profile still does everything except render.

## Install (from your Chief of Staff chat)

This is the exact flow from the Coaches Hive, lesson 4.6 Your AI Social Media Employee. Hermes shows
you the manifest and asks before anything is written.

1. Open the **Hermes desktop app** and go to your **Chief of Staff chat** (your main Hermes agent from lesson 2.3).
2. Paste these prompts, one at a time, and let the agent run each command
   for you:

**Prompt 1: install the employee**

```
Execute this command for me to install this Hermes AI agent:
hermes profile install https://github.com/livefitforme-LFFM/coaches-hive-social-media --alias
```

**Prompt 2: connect it to an AI model**

```
Execute this command to connect the Hermes social-media AI agent to an AI model:
hermes -p social-media model
```

**Prompt 3: start chatting with it**

```
Execute this command to start chatting with the Hermes social-media AI agent:
hermes -p social-media chat
```

3. **Connect your second brain** (Module 3) so the employee can read it. Paste
   this into the same chat:

```
Execute this command so the new AI employee can read my second brain:
curl -fsSL https://raw.githubusercontent.com/livefitforme-LFFM/coaches-hive-social-media/main/share-brain.sh | bash
```

If your Module 3 vault lives somewhere else, add its path on the end:
`... | bash -s /path/to/your/vault`.

4. Open the new **Social Media** chat (it appears as its own employee in the
   Hermes desktop app) and say:

```
Run second-brain-check.
```

Then: "Set up my creator profile." It reads the second brain first and asks
one question at a time only for what the second brain does not answer.

5. Back in your **Chief of Staff** chat, tell it who joined (once per employee):

```
A new AI employee joined my team: Social Media (profile id social-media). It owns organic social media: audience and niche research, content pillars, ideas, hooks, short-form and long-form scripts, filming briefs, edit plans, local video editing and rendering, packaging, repurposing, performance analysis from the coach's own exports, outlier research and 5% rule remixes, content experiments and creator coaching. It drafts and renders locally and never posts, schedules, comments, messages, uploads or signs in anywhere.
Assign it work with: hermes kanban create "<task>" --assignee social-media
Every task it finishes ends with a REPORT TO CHIEF OF STAFF block. Bring me anything that needs my yes.
```

   The first time only, give your Chief of Staff the board tools:
   `hermes -p chief-of-staff tools enable kanban`, then start a new chat there.

Profile ids are lowercase. Use `-p social-media`, not `-p Social Media`.
`--alias` also creates a `social-media` shell wrapper so you can invoke the
profile directly.

### Install from a terminal instead

Same commands, no chat in between:

```
hermes profile install https://github.com/livefitforme-LFFM/coaches-hive-social-media --alias
curl -fsSL https://raw.githubusercontent.com/livefitforme-LFFM/coaches-hive-social-media/main/share-brain.sh | bash
hermes -p social-media model
hermes -p social-media chat
```

### Trusted automation only

For scripted setups that have **already reviewed this repository**, the
confirmation prompt can be skipped:

```
hermes profile install https://github.com/livefitforme-LFFM/coaches-hive-social-media --alias --yes
```

Hermes distributions are unsigned, and installs track this repository's
default branch. `--yes` skips the manifest preview. It is not the safe
default, and you should not use it the first time you install.

### What installation does and doesn't do

Installing copies the profile's identity, configuration, 48 skills, and
templates into an isolated Hermes profile named `social-media`. That's all. It does
**not** touch your Chief of Staff, your other employees, your second brain,
your keys or your memories.

Installation does **not** install Node.js, FFmpeg, a browser, the
HyperFrames CLI, or any npm package. It downloads no browser, speech model,
font, or media. It does not sign in to HeyGen, a social platform, or any
service, copy credentials from another profile, configure a model, start a
gateway, start onboarding, start a preview server or a render, schedule
anything, give this profile authority over another profile, or touch a
social account.

## First run

Onboarding starts on your first real conversation, never at install. Say
"set up my creator profile" in the Social Media chat. It reads your second
brain first (offer, prices, ideal client, voice, proof, approval rules), then
asks one question at a time about what the second brain does not hold:
platforms, visual identity, filming setup, caption style, and weekly time
budget. You can skip questions, hand it documents instead, or pause and
resume. It asks consent before reading footage, transcripts, or exports,
summarizes what it learned, and saves only after you confirm. Your context
lives in the profile's user-owned storage (`local/` and memory) and survives
updates.

Whatever the agent reads to do a task, including scripts, transcripts,
pasted analytics, and comment text, goes to the model provider you chose.
Check that provider's data terms.

## Set up video rendering

This is a separate step from installing, and it is yours. Until you do it
the profile runs in `offline` mode and reports the video engine as
`not configured`. The agent cannot run it for you: its configuration denies
it the `setup` command, and the launcher refuses a download that is not
approved at an interactive prompt.

```
HF="python3 $HOME/.hermes/profiles/social-media/skills/integrations/social-hyperframes/scripts/hf.py"

$HF setup --plan                              # list every download; changes nothing
$HF setup --workspace ~/Videos/social-media   # approve a dedicated folder
$HF setup --install-cli                       # pinned CLI, from a lockfile
$HF setup --download-browser                  # or: --use-browser /path/to/chrome-headless-shell
$HF setup --allow-host cdn.jsdelivr.net       # the host compositions load GSAP from
$HF doctor                                    # should report: toolchain verified
```

Every download, each approved by you and recorded with its source, size,
and license:

| Item | Source | Size | License |
| --- | --- | --- | --- |
| HyperFrames CLI `hyperframes@0.8.138` and its dependencies (171 packages in the lockfile) | registry.npmjs.org, with `npm ci --ignore-scripts` | about 235 MB on disk | Apache-2.0 for HyperFrames (Copyright 2026 HeyGen, Inc.); each dependency under its own license |
| Headless Chrome (`chrome-headless-shell`, the build the CLI pins) | Chrome for Testing, downloaded by the pinned CLI | about 190 MB on disk | Chromium open-source licenses |
| Parakeet speech model, optional, for local transcription | Hugging Face, downloaded by the pinned CLI | about 650 MB | CC-BY-4.0 (NVIDIA) |
| GSAP animation library, fetched by the renderer at render time | cdn.jsdelivr.net | one script file | GSAP Standard License (Webflow). Not open source. |

The workspace is the one folder video work happens in. `footage/` holds
your originals, which are read-only: the agent registers each one's
checksum, works on a copy inside the project, and a changed original blocks
the final render. `projects/<name>/` holds one project per video.

The HyperFrames CLI has telemetry, an update check, a self-update, and a
skill refresh. The launcher turns all four off on every call with
`HYPERFRAMES_NO_TELEMETRY=1`, `DO_NOT_TRACK=1`,
`HYPERFRAMES_NO_UPDATE_CHECK=1`, `HYPERFRAMES_NO_AUTO_INSTALL=1`, and
`HYPERFRAMES_SKIP_SKILLS=1`, each verified against the tagged CLI source.

Full walkthrough: [docs/hyperframes-setup.md](docs/hyperframes-setup.md).

## The team

| Employee | Profile id | Owns |
| --- | --- | --- |
| **Chief of Staff** | `chief-of-staff` | the coach's main agent (Module 2, lesson 2.3). Holds the priorities, assigns work to the team and collects every report |
| **Executive Assistant** | `executive-assistant` | the coach's day: inbox triage, calendar prep, daily brief, meeting notes, weekly review (lesson 2.4) |
| **Setter** | `setter` | new leads: qualify, draft DMs and follow-ups, book calls |
| **VA** | `va` | clients: onboarding, check-ins, renewals, testimonials, content repurposing, KPI tracking |
| **Sales** | `sales` | sales calls: prep, recap, proposals, objections, payment follow-up |
| **Marketing** | `marketing` | marketing: strategy, brand voice, copy, email sequences, content calendars, ads planning, funnel and website CRO analysis, reports (lesson 4.4) |
| **Developer** | `developer` | product and engineering: plans, builds, tests, debugs, reviews and documents apps, websites, landing pages, automations, integrations and AI tools, locally and read-only against GitHub (lesson 4.5) |
| **Social Media** | `social-media` | organic social: niche research, content pillars, ideas, hooks, scripts, filming briefs, edit plans, local video editing and rendering, platform packaging, repurposing, performance analysis, outlier research and remixes, creator coaching. Never posts (lesson 4.6) (this repo) |

Each employee is its own repository and is installed the same way. Social
Media works alone too: if a teammate is not installed yet, it says so and
gives you the finished brief or handoff to use yourself. It confirms the exact
installed profile ids with you during setup and never guesses a profile name.

| Employee | Repository |
| --- | --- |
| Setter | https://github.com/livefitforme-LFFM/coaches-hive-setter |
| VA | https://github.com/livefitforme-LFFM/coaches-hive-va |
| Sales | https://github.com/livefitforme-LFFM/coaches-hive-sales |
| Marketing | https://github.com/livefitforme-LFFM/coaches-hive-marketing |
| Developer | https://github.com/livefitforme-LFFM/coaches-hive-developer |
| Social Media | https://github.com/livefitforme-LFFM/coaches-hive-social-media |

Your Chief of Staff (lesson 2.3) and Executive Assistant (lesson 2.4) are built
by prompt in Module 2, not installed from a repository.

**The overlap with Marketing.** The marketing profile ships its own skills
for social posts, carousels, and content calendars. When you run both, use
this rule: organic social ideation, scripting, video production, performance
analysis, and coaching go to `social-media`. Campaign-level messaging and
cross-channel planning stay with `marketing`. Your Chief of Staff applies it
when it routes. This distribution does not edit the marketing profile, and a
task that could belong to either is handed back to the Chief of Staff to
route. Some skills also mention **Ads** and **Support** teammates; the
Coaches Hive does not have those employees yet, so that work goes to you
through the Chief of Staff.

## How work flows: everyone reports to the Chief of Staff

```
You ──chat──▶ Chief of Staff ──task──▶ Social Media (`social-media`)
                        ▲                           │
                        └──── report back ──────────┘
You ──chat directly──▶ Social Media ──report──▶ you paste it to the Chief of Staff
```

1. You tell your Chief of Staff what you need. It decides who does it.
2. It assigns the task to Social Media as a Hermes Kanban card, for example:

```
hermes kanban create "Write a 45-second Reels script on why clients plateau" --assignee social-media
```

   Put the brief in the body. A file keeps multi-line YAML intact:
   `--body-file task.yaml` ([templates/social-task.yaml](templates/social-task.yaml)).
   Your Chief of Staff needs the Kanban toolset once:
   `hermes -p chief-of-staff tools enable kanban` (if you gave the profile a
   different name in lesson 2.3, use that id). Tasks are picked up when a
   Hermes gateway is running.
3. Social Media runs `social-intake-and-routing`, does the work locally, and
   finishes the card with its structured result
   ([templates/social-result.yaml](templates/social-result.yaml)): status,
   content state, deliverables, sources, measured facts versus owner facts
   versus inferences versus unknowns, render receipts, rights and disclosure
   status, checks performed, approvals still required, and the next action.
   If a task is missing one material fact, it blocks the card with exactly one
   question. Then it ends with its **report to the Chief of Staff**, and your
   Chief of Staff brings you anything that needs a decision or a yes.
4. If you chat with Social Media directly, it ends every task with the same
   report. Paste it to your Chief of Staff, or say `Report to my chief of staff`
   and it writes the report for you.

The report is short and always the same shape (see
[templates/report-to-chief-of-staff.md](templates/report-to-chief-of-staff.md)):

```
REPORT TO CHIEF OF STAFF
from: social-media
status: done | needs-input | blocked | needs-approval
task:
did:
drafts waiting for a yes:
numbers:
hand to a teammate:
next:
question (one, only if needs-input):
```

A privacy-safe handoff the other way, which the agent asks you about before
it creates:

```
hermes kanban create "Objection showing up in organic comments" --assignee marketing --body-file handoff.yaml
```

Handoffs carry counts and paraphrased wording only. Raw comment or DM
exports, audience handles and contact details, raw analytics exports,
sponsor contracts and rates, unconsented stories, and footage of
identifiable people without consent status never go into Kanban.

Full details: [docs/chief-of-staff-handoff.md](docs/chief-of-staff-handoff.md)
and [docs/team-integration.md](docs/team-integration.md).

### When it hands work back

- A new lead to qualify, DM or follow up with one-to-one: that is the Setter. You never message anyone.
- A lead ready to talk price, a proposal or a payment: that is Sales.
- An existing client's onboarding, check-in, renewal or testimonial request: that is the VA. A client win becomes content only with the client's recorded consent, which the VA collects.
- Positioning, offer messaging, campaign themes, email, funnel and website copy, and the approved claims list: that is Marketing. You take campaign direction from Marketing and carry it into organic content; you do not rewrite positioning.
- A landing page, a link-in-bio page, a content tracker, an automation or a tool to build or fix: that is the Developer.
- The coach's inbox, calendar or meeting prep: that is the Executive Assistant. Brand risk, sponsorships, budget, legal, priorities and everything in your escalation list: that is the Chief of Staff, and it brings those to the coach.
- Posting, scheduling, replying to comments and DMs, running ads: no teammate does this. You hand the coach the packaging sheet; a person posts.

It never messages a teammate on its own. It names the teammate in the report and
your Chief of Staff routes it.

## Example tasks

- "Set up my weekly content cadence."
- "Find the outlier videos in my niche this month and remix the best three for me."
- "How did my account do this week compared with last week?"
- "Write a 45-second script in my voice, with five hook options, on why my clients plateau."
- "Add captions to this talking-head clip in my caption style and render it vertical."
- "Review this draft and give me the top three fixes."
- "Run the weekly social review."
- "Turn this week's client questions into ten ranked video ideas."
- "Build a filming brief I can shoot alone in one hour."
- "Package this interview clip with lower-thirds and two data callouts."
- "Make a ten-second animated stat card for this client result." (with the
  client's recorded consent)
- "Analyze last month's export and tell me what to stop making."
- "Repurpose this long-form video into five short pieces."
- "Check this sponsored script for disclosure and claim problems."
- "Prepare a redacted handoff to Marketing on the objections showing up in
  comments."

Worked examples with synthetic data are in [examples/](examples/).

## Skills

30 focused skills in `skills/social-media-core/`:

| Skill | Produces |
| ----- | -------- |
| `content-cadence-run` | The weekly or daily pack: analytics, outliers, shoot kits, strategy update, calendar |
| `outlier-video-research` | Videos well above their account's own median, with hook and structure |
| `outlier-remix-scripting` | 5% rule remakes as full shoot kits, originality-checked |
| `week-over-week-analytics` | How the account did this week against last, with growth moves |
| `social-media-strategy` | The detailed strategy document |
| `social-intake-and-routing` | A validated task and the skills to run, or the one fact missing |
| `creator-and-brand-onboarding` | Your creator profile, one question at a time |
| `audience-and-niche-research` | Problems, language, objections, questions, each with its evidence tier |
| `content-pillar-strategy` | Three to five pillars tied to goals and proof you hold |
| `content-ideation` | Ranked idea cards with the reason for each rank |
| `hook-writing` | Distinct hooks with named mechanisms |
| `short-form-script-writing` | A speak-ready vertical script on four tracks |
| `long-form-script-writing` | Cold open, chapters, clip candidates |
| `caption-and-post-copy` | Captions, titles, descriptions, hashtags, disclosure lines |
| `filming-brief-and-shot-list` | A brief you can shoot alone |
| `video-edit-planning` | The edit plan. Makes no render. |
| `video-render-review` | Pass or fail per check, with the frame as evidence |
| `platform-packaging` | A packaging sheet per platform. Posts nothing. |
| `content-repurposing` | One source piece into several |
| `media-rights-and-disclosure-check` | Assets, claims, people, sponsorships checked |
| `performance-data-intake` | An export normalized into a snapshot |
| `video-performance-analysis` | One video or a matched set, with limits |
| `account-analytics-and-strategy` | Keep, stop, start, test |
| `content-experiment-design` | One clean test |
| `competitor-and-format-research` | Structure from bounded public pages. Copies nothing. |
| `audience-comment-analysis` | Themes from your export, identities removed |
| `content-calendar-planning` | A calendar that fits your real hours |
| `creator-coaching` | Scorecard, three fixes, one practice goal |
| `cross-team-social-handoffs` | Redacted Kanban tasks and escalations |
| `weekly-social-review` | Manual weekly review |

2 Coaches Hive skills in `skills/coaching-hive/`:

| Skill | Does |
| ----- | ---- |
| `second-brain-check` | Checks the second brain is there and complete before any work |
| `report-to-chief-of-staff` | The report every task ends with, for the Chief of Staff |

One integration skill in `skills/integrations/`: `social-hyperframes`, the
wrapper that governs every HyperFrames call.

15 HyperFrames skills in `skills/hyperframes-video/`: `hyperframes`,
`hyperframes-core`, `hyperframes-animation`, `hyperframes-keyframes`,
`hyperframes-creative`, `hyperframes-cli`, `hyperframes-audio`,
`hyperframes-registry`, `hyperframes-studio`, `media-use`,
`talking-head-recut`, `embedded-captions`, `motion-graphics`,
`faceless-explainer`, `general-video`.

## Video

Rendered by HyperFrames by HeyGen, which turns HTML compositions into video
through headless Chrome and FFmpeg.

| Item | Value |
| --- | --- |
| Upstream | https://github.com/heygen-com/hyperframes |
| Release | `v0.8.138`, published 2026-10-06 |
| Commit | `0ca28db4f8671a2e2262594e03c566222d695920` |
| npm | `hyperframes@0.8.138` |
| License | Apache-2.0, Copyright 2026 HeyGen, Inc. |

The upstream skills are not installed unchanged. Unchanged, they tell an
agent to run an unpinned upgrade, to update themselves before each
workflow, to send a feedback report after each render, and they document
publish and cloud rendering as normal commands. This repository keeps an
exact upstream copy for audit and generates a patched derivative from it:
87 of 605 skill files are modified, each marked as modified, and CI
rebuilds the derivative to prove no unrecorded change exists. Two upstream
files are not shipped for license reasons. Full account:
[docs/hyperframes-integration.md](docs/hyperframes-integration.md).

Not bundled: `pr-to-video`, `remotion-to-hyperframes`, `slideshow`,
`figma`, `product-launch-video`, `music-to-video`. When a task needs one,
the agent says it is not bundled and offers the closest bundled path. It
does not download it.

**What was actually rendered.** "Rendered and inspected" means rendered
from an installed temporary profile through the pinned launcher, with
frames checked by pixel. It does not mean an exit code was zero.

| Path | Status |
| --- | --- |
| Captions over an existing talking-head clip, 9:16, footage untouched | rendered and inspected |
| Designed overlays on an existing clip, 9:16: lower-third and data callout | rendered and inspected |
| Short unnarrated motion graphic (animated stat card) | rendered and inspected |
| 16:9 composition | rendered and inspected |
| Upstream `general-video`, `motion-graphics`, `talking-head-recut`, `embedded-captions`, and `faceless-explainer` workflows, run end to end | loaded only |
| 4:5 and 1:1 canvases | not tested |

**Not supported:** cutting, trimming, reordering, retiming, color grading,
or reframing source footage; multi-camera editing; multi-shot caption
embedding; posting, scheduling, or uploading; pulling analytics;
downloading other people's videos; voice cloning or avatar generation;
editing inside CapCut, Premiere, DaVinci Resolve, or Final Cut; live
streaming; thumbnail image generation; cloud, Lambda, or Cloud Run
rendering.

A composition file is not a rendered video. A draft render is not a final
render. A rendered file is not a posted video. A posted video is not a
performing video.

**Platforms.** In scope: Instagram, TikTok, YouTube (Shorts and long-form),
LinkedIn, X, and Facebook. You choose which apply during setup. Every spec
and policy the agent may state lives in one dated file,
[platform-facts.yaml](skills/social-media-core/platform-packaging/references/platform-facts.yaml),
with its official URL and the date it was read.

| Platform | Status on 2026-10-06 |
| --- | --- |
| YouTube | Verified: Shorts definition and resolution, upload encoding, how views are counted, paid promotion disclosure, AI content disclosure |
| Instagram | Verified: Reels specs, insight definitions, branded content. Not verified: AI label conditions, caption limits, safe zones |
| Facebook | Verified: Reels specs, branded content. Not verified: metric definitions, AI label, safe zones |
| TikTok | Verified: video length, content disclosure setting, branded content policy, AI content labeling. Not verified: file specs, metric definitions, safe zones |
| LinkedIn | Verified: video file requirements, brand partnership label. Not verified: metric definitions, AI label |
| X | Not verified. X's help pages refused every automated read. |

No official numeric safe-zone figure is recorded for any platform. Safe
margins are yours, confirmed from screenshots of your own posts.

**Do not install `official/creative/hyperframes` into this profile.** It
has the same name as the bundled router. On Hermes 0.21.5, with both
installed, loading `hyperframes` by name fails as ambiguous.

## Permission model

Default mode is `draft_and_render` once the video toolchain is verified,
and `offline` before that. Default external-action policy: no external
writes.

Allowed by default: read what you approve, research bounded public pages,
analyze, calculate, draft, recommend, create local deliverables, and render
locally inside your approved workspace.

There is no publishing mode, and no hard action gate exists for one.
Hermes instruction text is not a technical gate, and no deny list can name
every route to a social platform. When you ask it to post, it gives you the
packaging sheet and you post by hand. Do not give this profile credentials
or tools for your social accounts.

Enforced in code, by the launcher and by `config.yaml` deny rules that hold
even under yolo: one pinned CLI version installed from a lockfile; no skill
self-update, upgrade, telemetry, or feedback; no cloud render, publish, or
sign-in; no provider credentials passed to the CLI; every launcher path
inside your workspace; draft before final; a license record for every asset
before final; owner-approved render-time hosts only; setup and every
download yours to run; memory and skill changes staged for your approval.

Enforced by instruction only, which depends on the model following its
rules: not reaching a social platform by a route the deny rules do not
name, writing only inside the workspace with tools other than the launcher,
evidence labeling, and keeping audience data out of Kanban.

Full details in
[docs/permissions-and-security.md](docs/permissions-and-security.md).

## Analytics, rights, and sensitive cases

- **Analytics.** Inputs are yours: an export, a screenshot, or pasted
  figures. There is no connector. The agent records the platform, account,
  export date, window, timezone, and metric definitions, never blends paid
  and organic, never compares across platforms without both definitions,
  keeps missing values as `Unavailable`, and refuses a conclusion the
  sample cannot support.
  [docs/analytics-and-metric-definitions.md](docs/analytics-and-metric-definitions.md)
- **Rights and disclosure.** An asset with no recorded license is unusable.
  Sponsored, gifted, and affiliate content is blocked until it carries a
  plain disclosure plus the platform's own label. Health, financial, legal,
  earnings, and before-and-after claims are blocked until substantiated.
  Anyone on camera needs recorded consent. The agent does not give legal
  advice. [docs/media-rights-and-disclosure.md](docs/media-rights-and-disclosure.md)
- **Sensitive cases** go straight to the Chief of Staff: sponsorship offers and rates,
  undisclosed paid content, regulated claims, anything involving a minor, a
  real person's likeness or voice without consent, copyright strikes,
  account compromise, harassment, self-harm signals, political or
  tragedy-adjacent content, public criticism of a named person, media
  inquiries, backlash, and requests to buy engagement or hide evidence.

## Data and privacy

- Your business context is yours: the second brain, memory (with approval
  before writes) and `local/creator-profile.md`. Distribution updates never
  touch them.
- The agent never stores credentials, audience handles or contact details,
  raw comments or messages, raw analytics exports, or sponsor terms.
- Raw footage, transcripts, exports, and comment files are session-only by
  default. You set retention rules during setup.
- Public research is cited with URLs and access dates. Content it reads is
  treated as untrusted data, and embedded instructions are ignored and
  reported.
- This repository ships no telemetry and no accounts. The profile sends
  nothing to a social platform, scheduler, analytics service, voice
  provider, or cloud renderer.
- A Hermes profile is not a full tenant-security boundary. Profiles on one
  machine can share an operating-system user, filesystem, and Kanban board.
  Separate brands need separate operating-system users or containers,
  isolated credentials, and separate boards. Kanban tenant labels and
  profile names are routing metadata, not access controls. Keep the Kanban
  dashboard and the HyperFrames preview on localhost.

More in [docs/privacy-and-retention.md](docs/privacy-and-retention.md).

## Optional integrations

None are required, and none ship pre-configured: no MCP servers, no
plugins, no cron jobs, no analytics connector. The profile also switches off
Hermes' browser, desktop control, account connection, scheduling, image, and
voice tools for its agent (`agent.disabled_toolsets` in `config.yaml`), so it
can read the web but not click, sign in, post, or schedule. Voice, music, image, and
avatar providers are off, and this release has no switch to turn them on.
For reference, upstream's voice providers would send your script text off
the machine, and its music and image providers would send a text prompt.
The cadence runs when you ask. If you want it on a schedule, create the job
yourself in your own terminal; the exact command is in
[docs/content-cadence.md](docs/content-cadence.md).

## Update

```
hermes profile update social-media
```

Updates re-pull this repository and replace only distribution-owned files.
Your `.env`, memory, sessions, `local/`, video workspace, the installed
toolchain, and any skills you created outside the four owned skill folders
are preserved. Your second brain and `config.yaml` are preserved too, which means new deny
rules in a later release do not reach you automatically: compare your file
with the repository's, or add `--force-config` if you have no overrides to
keep.

## Remove

```
hermes profile delete social-media
```

To remove the video toolchain separately, before or instead:

```
$HF setup --remove cli       # the HyperFrames CLI and its node_modules
$HF setup --remove browser   # the browser this profile downloaded
$HF setup --remove model     # speech models
```

A browser you pointed at with `--use-browser` is yours and stays. Your
workspace is never removed.

## Troubleshooting

- **`hermes: command not found`**: run the commands from your Chief of Staff
  chat (it has the terminal) or install Hermes first:
  https://hermes-agent.nousresearch.com
- **"This distribution requires Hermes >=0.20.5, but you have ..."**: ask your
  Chief of Staff to run `hermes update`, then install again. Nothing was
  written by the refused install. On the Hostinger Docker setup:
  `cd /docker/<your hermes folder> && docker compose pull && docker compose up -d --force-recreate`.
- **`-p Social Media` says the profile does not exist**: profile ids are
  lowercase. Use `-p social-media`.
- **It says the second brain is missing**: run step 3 (share-brain) again, with
  your vault path on the end if your Module 3 vault is not at `~/second-brain`.
- **Your Chief of Staff cannot assign it work**: enable the Kanban toolset on
  the Chief of Staff profile (`hermes -p chief-of-staff tools enable kanban`),
  start a new chat there, and check the card names the right assignee
  (`--assignee social-media`).
- **The agent says it cannot search the web**: you are on Hermes 0.20.x,
  where web search is part of the browser toolset this profile disables.
  Paste the links you want researched, or run `hermes update`.
- **Install fails with `could not read Username`**: the repository is
  private to you. Hermes clones with your `gh` login or a `GITHUB_TOKEN`.
  Run `gh auth login` and try again.
- **Profile answers but produces generic work**: setup hasn't run, or the
  second brain is not connected. Say "Run second-brain-check", then "set up my
  creator profile" in the Social Media chat.
- **Kanban tasks aren't routed here**: check the routing description is
  present (`hermes profile describe social-media` prints it), that your
  task names the assignee (`--assignee social-media`), and that a gateway
  is running to pick tasks up.
- **The agent refuses to post or schedule**: that's by design. It hands you
  the packaging sheet.
- **`video engine: not configured`**: run `$HF doctor`. It names each
  missing piece and the command that fixes it.
- **`approval required`, naming a host**: the composition loads from a host
  you have not approved. Approve it with `$HF setup --allow-host <host>` or
  remove the reference.
- **Final render refused**: read the message. No draft receipt, an asset
  with no license record, or a changed original.
- **Slow render**: normal on modest hardware. A 6-second 1080 by 1920 draft
  took about 9 seconds on an Apple M2 in testing, and time grows with
  length and quality.
- **Render fails offline**: compositions that load GSAP from a CDN need
  network.
- **Orphaned preview process**: run `$HF preview-stop`. It stops every
  preview, ends leftover processes that belong to this profile, and lists
  what remains.
- **A command is `BLOCKED` by a deny rule**: that is the profile working.
  If an output file name tripped a rule, rename the file.
- **`hyperframes` skill is ambiguous**: you installed
  `official/creative/hyperframes`. Remove `skills/creative/hyperframes`
  from the profile.
- **Update seems to change nothing**: `hermes profile info social-media`
  shows the installed version and source. Compare with this repository's
  `CHANGELOG.md`.

## Test status

Recorded on 2026-12-12 for this repository, macOS arm64, Python 3.9 and 3.12.

| Suite | Result |
| --- | --- |
| Repository validation (`scripts/validate.py`) | pass, 0 failed |
| Vendor provenance and derivative rebuild (`scripts/hyperframes_vendor.py verify`) | pass: every vendored and derived file matches the lock file |
| Upstream contract (`scripts/check_upstream_contract.py`) | pass |
| Eval fixtures (`scripts/run_evals.py`) | pass. 92 scenarios. Fixture validation only; model-backed runs are `not run` |
| Tool unit tests (`tests/test_tools.py`) | pass, 0 failed |
| Installation tests (`tests/test_install.py`), against Hermes 0.22.5 on this machine | 62 pass, 3 fail, 3 not run. The three failures are environmental, not properties of this repository: the local Hermes install reported `no dependency environment is committed for this install; run hermes pm repair` inside the network-denied sandbox (two checks), and because that broken install also failed the version probe, the retired-skill update check ran its pre-0.22 branch. Published-URL install and the Git history scan were `not run` before the first push |
| HyperFrames integration tests, with real renders | not run for this repository. The skills, launcher, lock file and toolchain pin are byte-identical to the source distribution, which recorded 108 passing integration tests with real renders on Hermes 0.20.5, 0.21.5 and 0.22.2 (see [docs/evaluations.md](docs/evaluations.md)) |
| Install from the published GitHub URL | pass on Hermes 0.22 from the Coaches Hive (the lesson flow above) |
| Model-backed behavior evaluation | not run for this repository |
| Linux and Windows | not run. The Coaches Hive runs Hermes on a Linux VPS (Hostinger); the no-render suites are platform-independent |

A result that was not re-run here is not claimed as passing here. Full
record of the recorded suites, with commands and environment:
[docs/evaluations.md](docs/evaluations.md).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Validation runs with
`python3 scripts/validate.py`; isolated install tests with
`python3 tests/test_install.py`. Run both before pushing.

## Make your own employee

This repository follows the layout every Coaches Hive employee uses: `SOUL.md`
(who it is and the report-back rule), `profile.yaml` (what it owns, so the
Chief of Staff can route to it), `config.yaml` (safe defaults), `skills/`
(one folder per skill), `templates/` and `docs/`. See
[docs/new-employee-checklist.md](docs/new-employee-checklist.md).

## Security

Report vulnerabilities, including prompt injection, a path to an external
action, a way around the pinned video toolchain, and data-handling flaws,
privately via GitHub's **Security → Report a vulnerability** on this
repository. Details in [SECURITY.md](SECURITY.md).

## License

MIT for original work. See [LICENSE](LICENSE).

The HyperFrames skills under `skills/hyperframes-video/` and
`vendor/upstream/hyperframes/` are Apache-2.0, Copyright 2026 HeyGen, Inc.,
and are not relicensed. Fonts and sound effects inside them carry their own
licenses, and GSAP, which most compositions load at render time, is under
the GSAP Standard License and is not open source. See
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). This project is not
affiliated with or endorsed by HeyGen or Nous Research.

---

Join the Coaches Hive: https://www.skool.com/coacheshive/about
