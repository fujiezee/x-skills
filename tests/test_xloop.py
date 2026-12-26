import datetime as dt
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "shared" / "scripts"))
import x_api  # noqa: E402
import xloop  # noqa: E402

T0 = dt.datetime(2026, 6, 1, 12, tzinfo=dt.timezone.utc)
DAY = dt.timedelta(days=1)


def pid(t, n=0):
    return str(((int(t.timestamp() * 1000) - 1288834974657) << 22) + n)


class Loop(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name)
        env = mock.patch.dict(os.environ, {"X_SKILLS_HOME": self.tmp.name})
        env.start(); self.addCleanup(env.stop)
        self.clock = T0
        clock = mock.patch.object(xloop, "now", lambda: self.clock)
        clock.start(); self.addCleanup(clock.stop)

    def run_(self, *args, ok=True, stdin=""):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err), mock.patch("sys.stdin", io.StringIO(stdin)):
            code = xloop.main([str(a) for a in args])
        self.assertEqual(code, 0 if ok else 2, err.getvalue() or out.getvalue())
        return json.loads(out.getvalue()) if ok else err.getvalue()

    def seed(self, n=12, impressions=lambda i: 100 + i, age=2 * DAY, start=None):
        start = start or self.clock - 30 * DAY
        rows = [{"id": pid(start + i * DAY, i), "text": f"p{i}", "impressions": impressions(i),
                 "observed_at": xloop.iso(start + i * DAY + age)} for i in range(n)]
        return self.run_("import", "-", stdin=json.dumps(rows))

    def predict(self, *extra, p=0.6, ok=True):
        return self.run_("predict", "--text-file", "-", "--hypothesis", "h", "--probability", p, *extra,
                         stdin="hello", ok=ok)

    def post(self, pred, impressions=None, after=2 * DAY):
        self.clock += dt.timedelta(minutes=10)
        posted, id_ = self.clock, pid(self.clock)
        self.run_("publish", pred, id_)
        if impressions is not None:
            self.run_("import", "-", "--as-of", xloop.iso(posted + after),
                      stdin=json.dumps([{"id": id_, "impressions": impressions}]))
        self.clock += DAY
        return id_

    def results(self):
        return {r["prediction"]: r for r in self.run_("review")["predictions"]}

    def test_full_loop(self):
        self.seed()
        p = self.predict()
        self.assertEqual(p["baseline"]["median"], 105.5)
        self.post("P1", 200)
        r = self.results()["P1"]
        self.assertEqual((r["result"], r["value"]), ("hit", 200))

    def test_changed_ledger_is_detected(self):
        self.seed(); self.predict()
        f = self.folder / "ledger.jsonl"
        f.write_text(f.read_text().replace("0.6", "0.9"))
        self.assertIn("was changed", self.run_("review", ok=False))

    def test_removed_entry_is_detected(self):
        self.seed(); self.predict(); self.predict()
        f = self.folder / "ledger.jsonl"
        f.write_text(f.read_text().splitlines(True)[1])
        self.assertIn("was changed", self.run_("review", ok=False))

    def test_supersede_only_before_publishing(self):
        self.seed(); self.predict(); self.predict("--supersedes", "P1")
        self.assertEqual(list(self.results()), ["P2"])
        self.post("P2")
        self.predict("--supersedes", "P2", ok=False)

    def test_prediction_must_come_first(self):
        self.seed(); self.predict()
        self.assertIn("before the prediction", self.run_("publish", "P1", pid(T0 - DAY), ok=False))

    def test_a_post_belongs_to_one_prediction(self):
        self.seed(); self.predict(); self.predict()
        id_ = self.post("P1")
        self.run_("publish", "P2", id_, ok=False)

    def test_waiting_due_missed(self):
        self.seed(); self.predict(); self.post("P1")
        self.assertEqual(self.results()["P1"]["result"], "waiting")
        self.clock += DAY
        self.assertEqual(self.results()["P1"]["result"], "due")
        self.clock += 3 * DAY
        self.assertEqual(self.results()["P1"]["result"], "missed")

    def test_wrong_age_does_not_count(self):
        self.seed(); self.predict(); self.post("P1", 9999, after=dt.timedelta(hours=5))
        self.assertEqual(self.results()["P1"]["result"], "waiting")

    def test_later_numbers_do_not_change_a_result(self):
        self.seed(); self.predict(); id_ = self.post("P1", 50)
        self.clock += 5 * DAY
        self.run_("import", "-", "--as-of", xloop.iso(self.clock), stdin=json.dumps([{"id": id_, "impressions": 9999}]))
        self.assertEqual(self.results()["P1"]["result"], "miss")

    def test_old_export_uses_mature_window(self):
        self.seed(age=20 * DAY, start=T0 - 60 * DAY)
        self.assertEqual(self.predict()["baseline"]["window"], "mature")

    def test_too_few_posts_is_unscored(self):
        self.seed(n=9)
        self.assertIn("warning", self.predict())
        self.post("P1", 9999)
        self.assertEqual(self.results()["P1"]["result"], "unscored")

    def test_replies_are_not_in_the_baseline(self):
        rows = [{"id": pid(T0 - 20 * DAY + i * DAY), "text": "@a hi", "impressions": 1,
                 "observed_at": xloop.iso(T0 - 18 * DAY + i * DAY)} for i in range(12)]
        self.run_("import", "-", stdin=json.dumps(rows))
        self.assertEqual(self.run_("baseline")["baselines"][0]["posts"], 0)

    def run_rule(self, outcomes):
        for hit in outcomes:
            pid_ = self.predict("--rule", "R1")["id"]
            self.post(pid_, 10_000 if hit else 1)

    def test_rule_needs_eight_results_and_approval(self):
        self.seed(); self.run_("rule-add", "open with the failure")
        self.run_rule([True] * 7)
        rule = self.run_("review")["rules"][0]
        self.assertEqual((rule["proposal"], rule["next_check_at"]), (None, 8))
        self.run_("rule-set", "R1", "supported", "--approved", ok=False)
        self.run_rule([True])
        self.assertEqual(self.run_("review")["rules"][0]["proposal"], "supported")
        self.run_("rule-set", "R1", "supported", ok=False)
        self.run_("rule-set", "R1", "supported", "--approved")
        self.assertEqual(self.run_("playbook")["supported"][0]["id"], "R1")
        self.assertEqual(self.run_("review")["rules"][0]["results"], 0)

    def test_bad_rule_is_retired(self):
        self.seed(); self.run_("rule-add", "x"); self.run_rule([False] * 8)
        self.assertEqual(self.run_("review")["rules"][0]["proposal"], "retired")

    def test_judge_checkpoints(self):
        self.assertIsNone(xloop.judge([True, False] * 7)["proposal"])
        self.assertEqual(xloop.judge([True, False] * 12)["reason"], "no clear effect")
        self.assertEqual(xloop.judge([True, False] * 4 + [True] * 7)["next_check_at"], 16)

    def test_growing_account_does_not_flatter_a_rule(self):
        self.seed(); self.run_("rule-add", "x")
        start = self.clock
        self.run_rule([True] * 8)
        rows = [{"id": pid(start + i * dt.timedelta(hours=20), 7), "impressions": 20_000 * (i + 1),
                 "observed_at": xloop.iso(start + i * dt.timedelta(hours=20) + 2 * DAY)} for i in range(9)]
        self.run_("import", "-", stdin=json.dumps(rows))
        rule = self.run_("review")["rules"][0]
        self.assertGreater(rule["comparison"]["used"], 0.8)
        self.assertIsNone(rule["proposal"])

    def test_brier(self):
        self.seed(); self.predict(p=0.8); self.post("P1", 9999)
        a = self.run_("review")["accuracy"]
        self.assertEqual((a["brier"], a["better_than_guessing"]), (0.04, None))

    def test_x_analytics_csv(self):
        id_ = pid(T0 - 3 * DAY)
        text = ("\ufeffPost id,Date,Post text,Post Link,Impressions,Likes,New follows\n"
                f'{id_},"Fri, May 29, 2026","two\nlines, ok",https://x.com/a/status/{id_},"1,234",5,1\n'
                'bad,,,,,,\n')
        f = self.folder / "e.csv"; f.write_text(text, encoding="utf-8")
        out = self.run_("import", f)
        self.assertEqual((out["imported"], len(out["skipped"])), (1, 1))
        post = xloop.load_posts()[id_]
        self.assertEqual(post["snapshots"][0]["metrics"]["impressions"], 1234)
        self.assertEqual(post["text"], "two\nlines, ok")

    def test_import_twice_is_harmless(self):
        self.seed()
        self.assertEqual(self.seed()["imported"], 0)

    def test_bad_input_is_explained(self):
        self.assertIn("no usable posts", self.run_("import", "-", stdin="[]", ok=False))
        self.assertIn("invalid JSON", self.run_("import", "-", stdin="[{", ok=False))
        self.run_("publish", "P9", "https://evil.example/x.com/a/status/1", ok=False)
        self.predict("--rule", "R9", ok=False)

    def test_count(self):
        n = xloop.weighted_length
        self.assertEqual(n("a" * 280), 280)
        self.assertEqual(n("你好"), 4)
        self.assertEqual(n("cafe\u0301"), 4)
        for emoji in "👾", "🙋🏽", "👨‍🎤", "👨‍👩‍👧‍👦", "🇯🇵", "❤️", "1️⃣":
            self.assertEqual(n(emoji), 2, emoji)
        self.assertEqual(n("see https://example.com/very/long/path?q=1"), 27)
        self.assertEqual(n("example.com"), 23)
        self.assertEqual(n("看https://example.com/a你好"), 29)
        out = self.run_("count", "-", stdin="one\n---\n" + "b" * 281)
        self.assertEqual([p["fits"] for p in out], [True, False])

    def test_rank_prefers_unusual_reach(self):
        when = xloop.iso(T0)
        rows = [{"id": pid(T0 - DAY, i), "author": "small", "impressions": v, "observed_at": when}
                for i, v in enumerate([100, 100, 100, 100, 1000])]
        rows.append({"id": pid(T0 - DAY, 9), "author": "big", "impressions": 90_000, "observed_at": when})
        out = self.run_("rank", "-", stdin=json.dumps(rows))["posts"]
        self.assertEqual((out[0]["author"], out[0]["times_author_median"]), ("small", 10.0))


class Api(unittest.TestCase):
    def call(self, *args, pages=()):
        out, err, calls = io.StringIO(), io.StringIO(), []
        it = iter(pages)

        def fake(path, params=None):
            calls.append((path, params)); return next(it)
        with mock.patch.object(x_api, "get", fake), redirect_stdout(out), redirect_stderr(err):
            code = x_api.main(list(args))
        return code, out.getvalue(), err.getvalue(), calls

    def test_no_request_without_cost_approval(self):
        for extra in ([], ["--max-cost", "0.1"]):
            code, _, err, calls = self.call("search", "ai", *extra)
            self.assertEqual((code, calls), (3, []))
            self.assertIn("$0.75", err)

    def test_never_asks_for_more_than_approved(self):
        page = {"data": [{"id": "1", "text": "t", "created_at": "2026-06-01T00:00:00.000Z"}] * 100,
                "meta": {"next_token": "n"}}
        code, out, _, calls = self.call("search", "ai", "--limit", "105", "--max-cost", "9", pages=[page])
        self.assertEqual((code, len(calls), len(json.loads(out)["posts"])), (0, 1, 100))

    def test_output_imports(self):
        pages = [{"data": {"id": "7"}}, {"data": [{"id": pid(T0), "text": "hi", "created_at": "2026-06-01T12:00:00.000Z",
                 "public_metrics": {"impression_count": 5, "like_count": 1}}], "meta": {}}]
        _, out, _, calls = self.call("user", "@me", "--max-cost", "1", pages=pages)
        row = xloop.normalize(json.loads(out)["posts"][0], T0)
        self.assertEqual((row["metrics"], row["author"]), ({"impressions": 5, "likes": 1}, "me"))
        self.assertEqual(calls[1][0], "/2/users/7/tweets")


class Repository(unittest.TestCase):
    def test_shared_files_are_synced(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import sync
        with mock.patch.object(sys, "argv", ["sync", "--check"]), redirect_stdout(io.StringIO()):
            self.assertEqual(sync.main(), 0)

    def test_skill_files(self):
        import re
        for f in ROOT.glob("skills/*/SKILL.md"):
            text = f.read_text(encoding="utf-8")
            self.assertTrue(text.startswith(f"---\nname: {f.parent.name}\n"))
            self.assertLessEqual(len(re.search(r'description: "(.*)"\n', text)[1]), 1024)
            for ref in re.findall(r"references/[\w-]+\.md", text):
                self.assertTrue((f.parent / ref).exists(), f"{f}: {ref}")
            for name in re.findall(r"\b(xloop|x_api)\.py", text):
                self.assertTrue((f.parent / "scripts" / f"{name}.py").exists(), f"{f}: {name}")

    def test_versions_match(self):
        a = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
        b = json.loads((ROOT / ".codex-plugin/plugin.json").read_text())
        c = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())["plugins"][0]
        self.assertEqual({a["version"], b["version"], c["version"]}, {a["version"]})


if __name__ == "__main__":
    unittest.main()
