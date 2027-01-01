# x-skills

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.png">
  <img src="assets/hero-light.png" alt="Call it before you post. Check it after. A chart of 16 synthetic posts: 13 beat the account's usual views, so the rule being tested is supported.">
</picture>

Agent skills that learn what works for **your** X (Twitter) account. Each post
starts with a prediction, gets checked against the real numbers, and updates a
playbook that is yours alone.

```text
/plugin marketplace add fujiezee/x-skills
/plugin install x-skills@x-skills
```

Then ask: *"Write a tweet: we doubled our price and churn didn't change."*

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/loop-dark.png">
  <img src="assets/loop-light.png" alt="Predict before you post, publish it yourself, measure after 48 hours, update the playbook once you approve.">
</picture>

Run it yourself on made-up data: `python3 examples/demo.py`.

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

## More skills

- [reddit-skills](https://github.com/fujiezee/reddit-skills): check a
  community's rules before you post on Reddit, and learn from what gets removed.
- [xiaohongshu-skills](https://github.com/fujiezee/xiaohongshu-skills): turn
  real experience into Xiaohongshu (RedNote) notes, and learn from your numbers.
- [launch-skills](https://github.com/fujiezee/launch-skills): decide whether a
  product is ready for Show HN or Product Hunt, prepare, and read the result.
- [interview-skills](https://github.com/fujiezee/interview-skills): plan customer
  interviews, keep quotes checked word for word, and count what people did.
- [appstore-skills](https://github.com/fujiezee/appstore-skills): check an app
  against Apple's review guidelines, and answer a rejection with checked quotes.
- [animated-github-readme](https://github.com/fujiezee/animated-github-readme): turn
  a real run of your project into an animated README image, and help people find it.

## Development

```bash
python3 tools/sync.py                    # after editing shared/
python3 -m unittest discover -s tests
python3 evals/run.py                     # uses your Claude account
python3 tools/render_images.py           # redraw the images, needs Chrome
```

MIT license.
