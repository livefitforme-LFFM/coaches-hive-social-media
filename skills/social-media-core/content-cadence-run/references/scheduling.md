# Running the cadence on a schedule

The profile never schedules itself. It has no scheduling tool (its
configuration disables the `cronjob` toolset) and its deny rules block the
`hermes cron` commands that create or change jobs. A schedule exists only if
the owner creates one, in their own terminal.

Verified against the Hermes 0.20.5, 0.21.5, and 0.22.2 CLI (`hermes cron create --help`).

## Weekly, Monday at 08:00

```bash
hermes -p social-media cron create "0 8 * * 1" \
  "Run my weekly content cadence: analytics, outliers, remixes, strategy update, calendar." \
  --name social-weekly-cadence --skill content-cadence-run --deliver local
```

## Daily, every day at 07:00

```bash
hermes -p social-media cron create "0 7 * * *" \
  "Run my daily content cadence." \
  --name social-daily-cadence --skill content-cadence-run --deliver local
```

`--deliver local` keeps the result inside Hermes. Use `--deliver telegram`
or another target only if you have set that platform up.

Scheduled jobs run when the Hermes gateway is running (`hermes gateway start`),
or once on demand with `hermes -p social-media cron tick`.

## Before the first scheduled run

- Save the cadence settings by running the skill once by hand.
- Drop each new export into the inbox folder named in the settings before
  the run. The run never pulls analytics from a platform.
- Put competitor observations and transcripts in the research folder.

## What an unattended run does

The profile's approvals set `cron_mode: deny`, so a scheduled run cannot
execute any command Hermes treats as dangerous. A run reads files, runs the
two bundled metrics and originality tools, and writes the pack into the
output folder. Anything that needs a decision is written into the pack.

## Changing or stopping it

```bash
hermes -p social-media cron list
hermes -p social-media cron pause social-weekly-cadence
hermes -p social-media cron remove social-weekly-cadence
```
