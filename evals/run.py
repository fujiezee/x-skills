#!/usr/bin/env python3
"""Check that Claude Code picks the right skill. Uses your account; not part of the unit tests.

  python3 evals/run.py [--out <file>]

Each case runs in an empty folder with this plugin. Personal CLAUDE.md files
are switched off, but your own installed skills stay visible.
"""
import argparse
import concurrent.futures as cf
import json
import os
import subprocess
import tempfile
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def claude(prompt, model, timeout=240):
    cmd = ["claude", "-p", prompt, "--model", model, "--strict-mcp-config",
           "--no-session-persistence", "--output-format", "stream-json", "--verbose",
           "--plugin-dir", str(ROOT), "--allowedTools", "Skill", "Read", "Bash(python3:*)"]
    skills, answer = [], ""
    with tempfile.TemporaryDirectory() as work:
        env = {**os.environ, "X_SKILLS_HOME": f"{work}/x-data", "CLAUDE_CODE_DISABLE_CLAUDE_MDS": "1"}
        p = subprocess.Popen(cmd, cwd=work, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL, encoding="utf-8")
        timer = threading.Timer(timeout, p.kill)
        timer.start()
        try:
            for line in p.stdout:
                try:
                    e = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if e.get("type") == "assistant":
                    skills += [c["input"].get("skill", "").split(":")[-1] for c in e["message"]["content"]
                               if c.get("type") == "tool_use" and c.get("name") == "Skill"]
                    if skills:
                        p.kill()
                        break
                elif e.get("type") == "result":
                    answer = e.get("result") or ""
                    if e.get("is_error"):
                        raise RuntimeError(f"claude failed: {answer[:200]}")
        finally:
            timer.cancel()
            if p.poll() is None:
                p.kill()
            p.stdout.close()
            p.wait()
    return skills, answer


def triggers(a):
    cases = json.loads((HERE / "triggers.json").read_text(encoding="utf-8"))

    def one(c):
        skills, answer = claude(c["prompt"], a.model)
        ours = [s for s in skills if s.startswith("x-")]
        ok = (ours[:1] == [c["skill"]]) if c["skill"] else (not ours and bool(answer or skills))
        return {**c, "used": skills, "pass": ok}
    with cf.ThreadPoolExecutor(a.jobs) as pool:
        out = list(pool.map(one, cases))
    for r in out:
        print("pass" if r["pass"] else "FAIL", r["skill"], r["used"], r["prompt"][:60])
    return {"passed": sum(r["pass"] for r in out), "total": len(out), "cases": out}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default="claude-sonnet-5-6")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--out")
    args = ap.parse_args()
    res = {"model": args.model, **triggers(args)}
    if args.out:
        Path(args.out).write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "cases"}))
