#!/usr/bin/env python3
"""The full loop on a made-up account, with a simulated clock. All data is synthetic.

  python3 examples/demo.py
"""
import contextlib
import datetime as dt
import io
import json
import os
import random
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared" / "scripts"))
import xloop  # noqa: E402

DAY = dt.timedelta(days=1)
clock = dt.datetime(2026, 3, 2, 9, tzinfo=dt.timezone.utc)
xloop.now = lambda: clock
rng = random.Random(4)


def run(*args, stdin=""):
    out, sys.stdin = io.StringIO(), io.StringIO(stdin)
    with contextlib.redirect_stdout(out):
        if xloop.main([str(a) for a in args]):
            raise SystemExit("demo failed")
    return json.loads(out.getvalue())


def pid(t):
    return str((int(t.timestamp() * 1000) - 1288834974657) << 22)


def numbers(t, reach):
    """Import one post's numbers as read two days after publishing."""
    run("import", "-", "--as-of", xloop.iso(t + 2 * DAY),
        stdin=json.dumps([{"id": pid(t), "impressions": int(reach)}]))


with tempfile.TemporaryDirectory() as folder:
    os.environ["X_SKILLS_HOME"] = folder
    print("SYNTHETIC DATA: made-up account, simulated clock\n")
    for i in range(20):
        numbers(clock - (24 - i) * DAY, rng.lognormvariate(6.8, 0.5))
    b = run("baseline")["baselines"][0]
    print(f"Setup     {b['posts']} past posts, median {b['median']:.0f} impressions at 48 hours")

    rule = run("rule-add", "Open with the mistake, not the lesson")
    print(f"Rule {rule['id']}   {rule['text']} (testing)\n")
    for _ in range(16):
        p = run("predict", "--text-file", "-", "--hypothesis", "opening with the mistake beats my usual",
                "--rule", "R1", "--probability", "0.7", stdin="draft")
        posted = clock + dt.timedelta(minutes=30)
        clock = posted + dt.timedelta(minutes=1)
        run("publish", p["id"], f"https://x.com/demo/status/{pid(posted)}")
        numbers(posted, rng.lognormvariate(7.3, 0.5))
        clock += 2 * DAY
        r = run("review")["predictions"][-1]
        print(f"{r['prediction']:<4} said 70%   {r['value']:>5} vs {r['baseline']:>6.0f}   {r['result']}")
        found = run("review")["rules"][0]
        if found["proposal"]:
            break

    print(f"\nReview    {found['hits']} of {found['results']} beat the median; proposal: {found['proposal']}")
    if found["proposal"] == "supported":
        run("rule-set", "R1", "supported", "--approved")
        print("Approved  R1 is now in the playbook as supported, and its count starts again")
    acc = run("review")["accuracy"]
    print(f"Accuracy  Brier {acc['brier']} (0.25 is what guessing scores; lower is better)")
