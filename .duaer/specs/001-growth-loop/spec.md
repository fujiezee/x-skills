# 001: X skills with a growth loop

Status: awaiting confirmation

## Goal

Agent skills that help a person grow an X account and get measurably better at
it. Every post starts with a recorded prediction, gets checked against real
results, and updates a playbook specific to that account.

## Users

People worldwide who run their own X account with an AI agent. Repository docs
are in English. The skills write in the user's language, with English and
Chinese tested.

## What exists already

| Repository | Covers | Gap we found |
|---|---|---|
| sergebulaev/x-skills | Writing, approval, voice memory learned from edits | No learning from published results found; ranking weights given as high/medium/low |
| Jakeschincariol/x-agent-skill | Writing, niche outliers, reads the ranking code, audits analytics exports | README describes no predictions recorded before posting and checked afterwards |
| rohunvora/x-research-skill | Search and research | Excludes posting and account management |

Reading the ranking code and auditing exports are therefore not unique. The
difference is the full loop: predict, publish, measure, update.

## In scope: five skills

| Skill | Result for the user |
|---|---|
| `x-setup` | Voice profile, topics, goal, and a data source, from existing posts |
| `x-radar` | A short list of rising topics and posts worth a reply, with links and reasons |
| `x-write` | A post, thread, or adaptation of existing content, with AI patterns removed and a prediction recorded |
| `x-reply` | Replies that add something, or advice not to reply |
| `x-review` | Prediction against result, and proposed playbook changes |

### The loop

1. **Predict.** Before publishing, record the hypothesis being tested, the
   metric, and the probability of beating the account's recent median. A
   recorded prediction cannot be edited, only superseded.
2. **Publish.** The user posts it. The skills never post, reply, like, or follow.
3. **Measure.** Compare posts at the same age, 48 hours by default.
4. **Update.** A playbook rule is `testing`, `supported`, or `retired`. Below
   the minimum sample it stays `testing`. The user approves every change.

Results are reported as associations, not proof of cause: topic, timing, and
luck also move reach. Prediction accuracy is scored and shown, including when
it is no better than guessing.

### Data sources

| Source | Needs | Limits |
|---|---|---|
| Pasted numbers or an analytics export | Nothing | Manual |
| Official X API | User's own developer app and credentials | Paid: $0.005 per post read; $0.001 for eligible reads of the user's own data |

Any paid call shows its estimated cost and waits for approval. No scraping, no
cookies, no third-party publishing service.

### Ranking facts

Every ranking claim links to a pinned commit of `xai-org/x-algorithm` and is
labelled `source code`, `X documentation`, or `community report`.

Checked at commit `303c941ad2758d42e51c1224782d25782e9dcdb6`, in
`home-mixer/params/param.rs`:

| Predicted action | Default weight |
|---|---|
| Share by copying link | 20.0 |
| Quote | 7.0 |
| Reply | 5.0 |
| Share by DM | 5.0 |
| Follow author | 4.0 |
| Repost | 1.0 |
| Like | 0.708 |

- Weights multiply a predicted probability for one viewer. They are not
  exchange rates between counts; the source comments say so explicitly.
- These are defaults in published code. Live values may differ.
- A search of the value model, scorers, and parameters found no bookmark term,
  so "bookmarks boost reach" must not be presented as a source-code fact.

## Out of scope for the first version

- Automatic posting, replies, DMs, likes, or follows
- Image and video generation
- Multiple accounts, teams, and hosted services
- Other platforms. Shared code is extracted when the second repository needs it.

## Acceptance

1. All five skills work with pasted data and no credentials or paid service.
2. Installation is tested in Claude Code and Codex.
3. The ledger uses only the Python standard library. Tests cover changed
   predictions, missing results, posts of different ages, and small samples.
4. A sample account runs the full loop from setup to an approved playbook
   change, using clearly labelled synthetic data.
5. Skills trigger on the right requests and stay quiet on unrelated ones, in
   English and Chinese.
6. A blind comparison against sergebulaev/x-skills uses 20 fixed briefs and the
   same model. Prompts, outputs, and results are published even if we lose. The
   README claims superiority only where the results support it.
7. Text fetched from X is treated as data. Tests include posts containing
   instructions aimed at the agent.
8. The repository contains no credentials, personal data, or local machine paths.
9. The README states what it does, how to install it, and one real example
   within the first screen.

## Defaults to confirm

- Repository name `x-skills`, MIT license
- Goal: adoption and reputation, with no product promotion
- Pushing and making the repository public happens only on explicit request
