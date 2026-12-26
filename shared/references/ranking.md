# What is known about ranking on X

Label every ranking claim with its source. If it is not on this page and you
have not checked it, say it is a guess.

**Source code**: [`xai-org/x-algorithm` at `303c941`](https://github.com/xai-org/x-algorithm/blob/303c941ad2758d42e51c1224782d25782e9dcdb6/home-mixer/params/param.rs), read 2026-12-27.

| Predicted action | Default weight |
|---|---|
| Video post term (`PostVideoWeight`) | 25.0 |
| Share by copying link | 20.0 |
| Quote | 7.0 |
| Reply | 5.0 |
| Share by DM | 5.0 |
| Follow author | 4.0 |
| Share | 2.118 |
| Repost | 1.0 |
| Like | 0.708 |
| Open link | 0.2 |
| Report | -234.0 |
| Not interested | -61.8 |
| Mute author | -58.8 |
| Block author | -31.2 |

How to read it:

- Each weight multiplies the *predicted probability* that one viewer acts. The
  comments in the source reject count comparisons such as "one report cancels
  468 likes". Do not write "a reply is worth 7 likes".
- These are defaults in published code. Live values can differ.
- The reply weight has an extra 15.0 boost parameter for mutual follows.
- A cold-start path has a 50,000 follower cap and a 2 hour post age limit. The
  code does not promise any particular post extra reach.
- We found no bookmark term in the value model, scorers, or parameters, and no
  fixed penalty for links. That is not proof that neither matters: the models
  that predict each action can use other inputs.

**Useful reading, with care:** posts someone would send to a specific person,
quote, or answer line up with the highest positive weights. That is a
hypothesis to test on the account, not a rule.

**Community reports** (unverified): best posting times, link penalties, hashtag
penalties, and "the first 30 minutes". Offer these only as things to test.
