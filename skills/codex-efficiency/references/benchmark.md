# Benchmark protocol (opt-in)

Do not run live benchmarks automatically: they consume usage. Ask the user to authorize a benchmark budget if actual repeated runs are needed. A few completed tasks can be logged without extra model runs, but are observational, not controlled evidence.

1. Pick representative tasks: small edit, multi-file feature, difficult bug, noisy build/test, long project continuation. Use isolated equivalent worktrees/snapshots and identical acceptance tests. Never overwrite the user's work.
2. Baseline: skill disabled, otherwise same client/version, model, effort, speed, tools, repo, task text, environment and starting state. Candidate: skill enabled. Randomize/counterbalance order; repeat with comparable cold/warm cache conditions and no unrelated usage. Record failed runs too.
3. Record total usage in one consistent unit from supported analytics or logs (e.g. credits when available, or aggregate tokens as a proxy), wall time, pass/fail, and quality rubric score 0–100. Include all agent/subagent calls. If using tokens, separate fresh/cached/output when available; reasoning is not added twice. Account usage percentages may be coarse or affected by concurrent chats/reset; do not claim exact cost from them.
4. Score correctness with identical objective tests plus review for completeness, maintainability, security, regressions, and requested polish. Define the rubric before running. Quality and latency are constraints, not optional metrics.
5. Fill a CSV with exact header:

```csv
task,repeat,variant,usage,seconds,passed,quality
edit,1,baseline,1200,40,true,100
edit,1,candidate,900,38,true,100
```

The numbers above are fictional format examples. Use a single usage unit in the file; pass its name explicitly. Pair by task and repeat. Run `python scripts/compare_runs.py runs.csv --unit tokens` from the skill folder (or use the actual script path). No external services or packages are used.

The script reports paired usage, time, quality and success; it flags a regression if any candidate pair loses quality, fails where baseline passed, or takes longer. This strict screening is not a statistical guarantee; wall-time noise can trigger it. Require enough representative repeated tasks and inspect variation before adoption. A single run is not proof; do not generalize to all workflows. If gains disappear or quality/speed regress, disable or revise the skill. Track actual account allowance separately; token savings are not necessarily allowance savings.
