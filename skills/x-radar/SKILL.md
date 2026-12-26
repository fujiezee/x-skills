---
name: x-radar
description: "Find what to post about or reply to on X (Twitter) right now: rising topics in the user's niche and posts worth joining, ranked by how unusual their reach is. Use for \"what should I post about today\", \"find posts to reply to\", \"what's taking off in my niche on X\", \"今天推特发什么\", \"找值得回复的帖子\". Not for writing the post (x-write), drafting a reply to a given post (x-reply), or general web research."
---

# X Radar

Read `references/ground-rules.md` first. Then run `xloop.py where` and read
`profile.md` and `xloop.py playbook`. Without a profile, ask for the niche and
goal in one line and continue.

1. **Get posts.** Use what the user has, in this order:
   - posts, links, or an export they paste
   - a search tool already available in this session
   - `x_api.py search "<query> -is:retweet lang:en"`, after they approve the cost.
     Save the output to a file so it can be ranked.

   With none of these, say you cannot see X right now, ask for 5 to 10 posts
   from accounts they follow, and offer 3 topics from their own experience.
   Never present remembered posts as current.
2. **Rank.** `xloop.py rank <file>`. `times_author_median` shows a post doing
   better than that author's usual, which matters more than raw size. It needs
   5 posts from the same author. `impressions_per_hour` favours new posts.
3. **Choose** at most 5. Keep a post only if the user has something to add from
   their topics. Drop bait, pile-ons, and tragedies used for reach.
4. **Deliver** a table: the post (link), why it is moving, what the user could
   add, and `post` or `reply`. State when the data was read and how many posts
   were looked at.

Offer to draft the first one with `x-write` or `x-reply`.
