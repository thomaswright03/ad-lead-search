# ad-lead-search

Runs the twice-a-day lead search for Wright AI Solutions, and the knocks for the calling app's
auto "I know them" texts (`.github/workflows/auto-know.yml`, switched on or off in the calling
app's Settings).

This repository has no code of its own. Its one workflow, `.github/workflows/find-leads.yml`,
checks out [thomaswright03/ad-lead-finder](https://github.com/thomaswright03/ad-lead-finder),
runs that repository's lead finder and saves the leads to the same database the calling app
reads. It is a separate public repository so the search does not use the main repository's
GitHub Actions minutes.

## Setup

In Settings > Secrets and variables > Actions, add:

| Secret | What it is |
| --- | --- |
| `DATABASE_URL` | The Neon connection string, the same value as in ad-lead-finder. Required. |
| `SOURCE_REPO_TOKEN` | A fine-grained token with read-only "Contents" access to ad-lead-finder. Needed only once that repository is private. |
| `RESEND_API_KEY`, `EMAIL_FROM`, `BOT_ALERT_TO` | Optional. Same values as in ad-lead-finder, for an email when a run cannot reach the database. |

## Running it

Actions > Find leads > Run workflow. Leave both boxes blank for a full run, or type a small
number in the first box to check only that many companies.

## What the public can see

Run logs here are public. The search runs with `PUBLIC_LOG=1`, so the log shows counts and
reasons but no business name, link or full phone number, and no log file is kept. The leads
themselves are only in the database.

## To change how leads are found

Change the code and `config.example.yaml` in ad-lead-finder. This repository picks up its
`main` branch on the next run.
