# The content cadence

One run gives you everything for the next week, or the next day: how the
account did, which videos are breaking out, shoot-ready remakes of the best
ones, what to change in the plan, and the calendar.

## What a run returns

A folder, one per run date, inside the output folder you choose:

| File | What it is |
| --- | --- |
| `00-pack.md` | The index: headline, decisions you need to make, next actions, your shooting time |
| `01-analytics.md` | Week-over-week report (daily mode: since the last run) |
| `02-outliers.yaml` | Outlier study: your account and the accounts you name |
| `03-remix-<n>.md` | One shoot kit per remix: hooks, four-track script, captions per platform, shot list, filming brief, props, edit notes |
| `04-strategy-update.md` | Keep, stop, start, test, each with its evidence |
| `05-calendar.yaml` | The period's plan, inside your hours |
| `06-coaching.md` | Last period's practice goal reviewed, and the next one |

Nothing in the pack is posted or scheduled.

## Set it up once

1. Finish onboarding, so the profile has your offers, voice, pillars, and hours.
2. Ask: "Set up my weekly content cadence." The agent asks, one at a time: weekly or daily, run day and time, how many shoot kits per run, which accounts to watch, and which folders to use. It saves `local/social-media/cadence.yaml` after you confirm. The template is `templates/cadence-config.yaml`.
3. Before each run, drop your newest analytics export into the inbox folder. For competitor outliers, add a row per post to `research/competitors.csv` (account, platform, url, published, views, caption, observed_on, transcript_file) and put transcripts next to it. The agent never downloads a video.

## Run it

```
hermes -p social-media chat
```

Then: "Run my weekly cadence."

## Schedule it (optional, your step)

The profile cannot schedule itself. Run this in your own terminal:

```bash
hermes -p social-media cron create "0 8 * * 1" \
  "Run my weekly content cadence: analytics, outliers, remixes, strategy update, calendar." \
  --name social-weekly-cadence --skill content-cadence-run --deliver local
```

Daily: use `"0 7 * * *"`. Jobs run while the Hermes gateway is running. Full
detail: `skills/social-media-core/content-cadence-run/references/scheduling.md`.

## How outliers are found

`social_metrics.py outliers` compares each post with its own account's median
for the metric you choose. A post at or above your multiple (3 by default) is
an outlier. An account needs your minimum number of posts (8 by default)
before its median counts; below that, the tool says how many more posts it
needs and flags nothing. Boosted posts never count. These numbers are your
settings, not a standard.

Public figures for other accounts are used exactly as the page showed them on
the date you observed them, and each account is compared only with itself.

## The 5% rule

A remix keeps the outlier's hook mechanism and hook template, its beat order,
its rough beat lengths, its total length, and its format. It rewrites every
word in your voice with your message, your proof, and one of your approved
calls to action.

Every remix of another creator's video goes through `originality_check.py`
before you see it. The check fails a script that shares more than 7 words in a
row with the source, or more than 10% of its five-word phrases. A remix of your
own outlier is reported, not blocked, because the words are already yours.

The agent will not keep another creator's exact hook words. The template is
what carries over.

## Where the numbers come from

Every median, total, percentage, ratio, and outlier comes from
`social_metrics.py`. The agent reports what the tool printed. The tool keeps
missing values as `Unavailable`, keeps boosted posts out of organic figures,
flags weeks below your minimum sample, warns when two weeks' posts were read
at different ages, and refuses to compare two platforms.

## What it will not do

Post, schedule, or upload. Pull analytics from a platform. Download anyone's
video. Copy another creator's words. Invent a number, a trend, a best posting
time, or a result. Promise growth.
