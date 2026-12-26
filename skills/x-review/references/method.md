# How results are judged

- **Hit:** the post beats the account's median for the same metric at the same
  age. The median is fixed when the prediction is recorded, from up to 30
  recent posts, with at least 10. Replies are left out.
- **Same age:** numbers read 36 to 72 hours after publishing, or, if there is no
  baseline at that age, numbers read after 7 days or more. The first reading in
  the window counts, so later imports do not change a result.
- **When a rule is judged:** only at 8, 16, and 24 results. Checking after every
  post would sooner or later make luck look like a pattern.
- **Supported:** this many hits would happen by chance at most 5% of the time at
  that check. Across all three checks, a useless rule passes about 7% of the time.
- **Retired:** clearly worse than usual, or no clear effect after 24 results.
- **Growing accounts:** they beat their old median with any post. When there are
  at least 8 posts without the rule in the same period, their hit rate becomes
  the bar if it is above 50%.
- **After approval** the count starts again, so a supported rule can still fail.

This is not a controlled experiment. The user chooses when to use a rule, and
topic, timing, and luck all matter.
