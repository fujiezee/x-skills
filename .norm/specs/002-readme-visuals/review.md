Round: 1
Commit: 536c61b9944b1e890685b8cab7fea0d81705c5ca

What this change does: it adds README images drawn from the demo output,
removes the comparison from the READMEs, and moves job records to `.norm/`.
Expected load: one maintainer running the image script by hand.

Checked: the script reads its numbers from the committed demo output and calls
Chrome with an argument list, no shell. No skill or shared code changed.

UI checks: light and dark versions viewed, text readable at 830 px, alt text
present, hits and misses differ by shape as well as color.

No findings.

Verdict: Ship.
