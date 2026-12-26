---
name: x-write
description: "Write, edit, or adapt X (Twitter) posts and threads in the user's voice, without AI-sounding patterns, and record a prediction so the result can be tested. Use for every request to write or fix a tweet, however short, because it holds the user's voice profile and tested rules: \"write a tweet\", \"turn this into a thread\", \"this tweet sounds like AI, fix it\", \"I posted it\", \"写条推特\", \"把这段写成一条推特\", \"去掉推文的AI味\". Not for replying to someone else's post (x-reply), other platforms, or Twitter API code."
---

# X Write

Read `references/ground-rules.md` and `references/writing.md`. Then run
`xloop.py where`, and read `profile.md` and `xloop.py playbook` if they exist.
Missing setup never blocks a draft.

## Write

1. **Find the point** in the material. If a key fact is missing, ask one
   question, or draft with a `[gap]`.
2. **Draft** one version. Offer a second only if it takes a truly different angle.
   Apply `supported` rules unless they hurt this post, and at most one
   `testing` rule.
3. **Edit** against `writing.md`. Read the draft next to what the user gave you:
   if theirs was stronger anywhere, restore it. Then compare with the sample posts: would a
   follower notice someone else wrote it?
4. **Count** with `xloop.py count`. Fix anything too long.
5. **Show** the final post first, ready to copy. Add at most two short lines:
   the main choice you made, and any fact to verify.

## Record the prediction

Once the user settles on the text and plans to publish, offer this in one line.
If they decline, stop.

1. State what the post tests, such as "opening with the failure beats my
   usual". Link a `testing` rule if one fits (`xloop.py rule-add "<rule>"`
   creates one, once the user agrees).
2. Give a probability of beating their recent median impressions. 0.5 means no
   idea. Use past results; do not flatter the draft.
3. Run `xloop.py predict --text-file <file> --hypothesis "..." --probability 0.55 [--rule R1]`.
   Tell the user the id and show any warning. If the text changes in substance
   before publishing, record a new one with `--supersedes P1`.

## After publishing

When the user shares the link: `xloop.py publish P1 <link>`. Tell them when to
come back with the numbers. For a thread, use the first post.

For questions about the algorithm, read `references/ranking.md`.
