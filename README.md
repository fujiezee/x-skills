# x-skills

Agent skills that learn what works for **your** X (Twitter) account. Each post
starts with a prediction, gets checked against the real numbers, and updates a
playbook that is yours alone.

```text
/plugin marketplace add fujiezee/x-skills
/plugin install x-skills@x-skills
```

Then ask: *"Write a tweet: we doubled our price and churn didn't change."*

What the loop looks like (synthetic data, from [`examples/demo.py`](examples/demo.py)):

```text
Rule R1   Open with the mistake, not the lesson (testing)

P9   said 70%     381 vs    908   miss
P10  said 70%    2611 vs    908   hit
...
Review    13 of 16 beat the median; proposal: supported
Accuracy  Brier 0.165 (0.25 is what guessing scores; lower is better)
```

## Skills

| Skill | Ask it to |
|---|---|
| `x-setup` | Learn your voice and import past numbers |
| `x-radar` | Find topics and posts worth a reply |
| `x-write` | Write or fix a post or thread, and record a prediction |
| `x-reply` | Draft a reply, or tell you not to send one |
| `x-review` | Compare predictions with results and update your playbook |

English and Chinese are tested. The skills never post, reply, like, or follow
for you.

## Other ways to install

Codex:

```bash
codex plugin marketplace add fujiezee/x-skills
codex plugin add x-skills@x-skills
```

Any agent that reads `SKILL.md`, all skills or one:

```bash
npx skills add fujiezee/x-skills
npx skills add fujiezee/x-skills --skill x-write
```

The tools need Python 3.9 or later and no packages.

## Data and cost

Paste your numbers or export a CSV from X analytics. Nothing else is needed.

The official X API is optional. Set `X_BEARER_TOKEN` in your environment. Every
call shows its highest possible cost and stops until you agree. It has been
tested with simulated responses only, not against the live API.

Your data stays in `~/.x-skills` (or `$X_SKILLS_HOME`). The text you share is
also seen by the AI agent you use.

## How a rule earns its place

A rule is judged at 8, 16, and 24 results against your own recent median. If
the whole account is growing, the bar goes up, so growth is not mistaken for
good writing. A useless rule still passes about 7% of the time, and topic,
timing, and luck always play a part. Details: [method](shared/references/method.md).

Claims about ranking link to a pinned commit of
[X's published code](shared/references/ranking.md), and guesses are labelled as guesses.

## Compared with another X skill set

We compared drafts with [sergebulaev/x-skills](https://github.com/sergebulaev/x-skills),
using the same model, 20 briefs a round, and a judge that did not know the source.

| Round | We won | They won | Tie |
|---|---|---|---|
| 1 | 8 | 11 | 1 |
| 2, new briefs after we improved our writing rules | 12 | 3 | 5 |

We wrote the briefs, and the judge is an AI model. Many drafts were nearly
identical. This tests drafting without a voice profile; it says nothing about
reach on X. All prompts, drafts, and votes are in [`evals`](evals).

## Development

```bash
python3 tools/sync.py                    # after editing shared/
python3 -m unittest discover -s tests
python3 evals/run.py triggers            # uses your Claude account
```

MIT license.
