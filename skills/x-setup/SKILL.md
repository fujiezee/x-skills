---
name: x-setup
description: "Set up or update an X (Twitter) growth profile: learn the user's voice from their own posts, record topics, audience and goal, and import past post numbers as a baseline. Use when the user wants to get started growing on X, says \"learn my voice\", \"set up my X profile\", \"import my X analytics\", \"学习我的文风\", \"导入我的推特数据\", or when another x- skill finds no profile. Not for editing the bio or writing a post."
---

# X Setup

Read `references/ground-rules.md` first.

1. **Look.** Run `xloop.py where`. If a profile exists, show it and ask what to change.
2. **Collect.** Ask for these in one message, and accept partial answers:
   - 5 to 20 posts they wrote and still like, or an analytics export (CSV) from X
   - who they want to reach, and what a good outcome is
   - topics they can speak about from experience, and anything off limits
3. **Import numbers** if there are any: `xloop.py import <file> --as-of <when the export was made>`.
   For pasted numbers, write JSON first: `[{"url": "...", "text": "...", "impressions": 1200, "likes": 14}]`.
   Report skipped rows. The official API is an option through
   `x_api.py user <name>`; it costs money, so follow the ground rules.
4. **Describe the voice** from evidence. Quote a short phrase for each trait:
   length, rhythm, punctuation, humour, how they disagree, words they never
   use. Fewer than 5 posts: mark the voice as provisional.
5. **Save** `profile.md` in the data folder after the user agrees:

   ```markdown
   # X profile
   Handle: / Languages: / Post length limit:
   ## Goal and audience
   ## Topics (and the experience behind each)
   ## Voice (trait, with a quote)
   ## Off limits
   ## Sample posts (3 to 5, unedited)
   ```
6. **Baseline.** Run `xloop.py baseline` and state the median in plain words.
   Below 10 comparable posts there is none yet; say what is missing.

End with one suggested next step.
