---
name: x-review
description: "Review how the user's X (Twitter) posts performed: compare recorded predictions with real numbers, find what works for this account, and propose playbook changes. Use for \"how did my tweets do\", \"review my X week\", \"what's working on my X account\", \"here are the numbers for that post\", \"复盘我的推特\", \"哪些推文有效\". Not for finding topics (x-radar), writing (x-write), or analytics of other platforms."
---

# X Review

Read `references/ground-rules.md` and `references/ranking.md`.

1. **Get numbers.** Import an export, or write pasted numbers to JSON:
   `[{"url": "...", "text": "...", "impressions": 1200, "replies": 4}]`, then
   `xloop.py import <file> --as-of <when they were read>`. Ask when that was if
   it is unclear; it decides which posts can be compared. `x_api.py user <name>`
   works too, after the user approves the cost.
2. **Run** `xloop.py review`.
3. **Report**, shortest useful version first:
   - each prediction: expected, result, and the median it was compared with
   - accuracy: `brier` is better when lower, and 0.25 is what guessing 50% every
     time scores. Say plainly when the predictions are no better than that
   - `due`: numbers needed now. `missed`: the window passed and it cannot be scored
4. **Explain with care.** Offer possible reasons as guesses. A few posts are an
   anecdote. Say "posts with this did better", never "this caused".
5. **Playbook.** Only the tool decides what the evidence supports. For each rule
   with a `proposal`, show results, hits, and the comparison rate, then ask. On a yes:
   `xloop.py rule-set R1 supported --approved`. With no proposal, say how many
   more results are needed (`next_check_at`).
6. **Next.** Suggest one thing to test next, as a rule that could turn out
   wrong. Add it with `xloop.py rule-add` if the user agrees.

No predictions yet? Rank the imported posts by impressions, describe the top
and bottom few, and turn one pattern into the first rule to test. Patterns
found by looking back are ideas, not evidence.

How rules are judged: `references/method.md`.
