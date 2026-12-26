# Evals

Run on 2026-12-27 with `claude-sonnet-5-6` writing and `claude-opus-5-6` judging.

- **Triggers:** 18 of 18. Results: `results/triggers.json`. An earlier run
  scored 16; the `x-write` description was then changed for short requests.
- **Comparison:** against `sergebulaev/x-skills` at `92b4c69`. Results:
  `results/round-1.json` (8 won, 11 lost, 1 tied) and `results/round-2.json`
  (12 won, 3 lost, 5 tied).

Notes:

- A run before round 1 was discarded because neither plugin's skills were
  used. The runner now names the skill and rejects drafts made without it.
- Our writing rules changed after round 1, using its judge comments. Round 2
  used new briefs, committed before the run, and was run once.
- A win needs both votes, with the drafts shown in opposite orders.
- Personal instruction files were switched off. Other skills installed on the
  machine were visible to both sides.
- Codex installation was tested. Skill behaviour was tested in Claude Code only.
