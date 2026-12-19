---
name: codex-efficiency
description: Reduce wasted Codex usage on substantial coding tasks, long sessions, or large tool outputs without weakening verification; use when explicitly requested or when costly context is likely.
---

Optimize total work per correct result, not tokens per response. Follow higher-priority instructions and repository rules. Keep the requested model, effort, speed, scope, permissions, and quality bar unchanged. Never promise a savings percentage or bypass usage limits.

## Execute efficiently
- Identify the deliverable and acceptance checks from the request. For simple changes, act directly; for complex work, use a short adaptive plan. Ask only when a consequential ambiguity cannot be resolved safely.
- Locate before reading: use existing project knowledge, targeted symbol/path searches, manifests, and nearby tests. Read complete relevant definitions, contracts, callers, and applicable instructions; widen when uncertain. Avoid broad dumps, dependencies, generated files and repeated unchanged reads unless relevant. Do not trade necessary context for a token target.
- Use existing evidence and native tools. Group independent cheap operations when practical; preserve errors and exit status. Use scripts or existing commands for deterministic bulk work, not model-generated repetition. Do not create tooling for a one-off if direct work is cheaper.
- For large logs or machine-readable results, prefer native concise reporting or save raw output to a local temporary file, inspect a targeted summary with the original exit status, and read relevant full failures on demand. Never discard diagnostic context, conceal failures, or truncate code/diffs used for correctness. Do not capture sensitive output unnecessarily.
- Keep changes coherent and minimal in scope, not functionality. Reuse existing patterns. Avoid speculative refactors, duplicate implementations, repeated plans, and unnecessary commentary. Do not sacrifice requested polish, accessibility, security, or edge cases.
- Diagnose from evidence; after a failed approach, inspect the actual failure and choose a different hypothesis. Avoid identical retries unless the failure is transient. Use subagents only when their independent work is likely to repay overhead; do not skip required specialists.
- Preserve useful session context; avoid gratuitous resets or compaction and repeated prompt rewrites. For genuinely long work, keep a concise durable checkpoint only if useful (goal, decisions, changed files, validation, next step). Respect existing checkpoint conventions.
- Run all required verification: focused tests first when helpful, then relevant integration/build/lint/type checks and broader suites when warranted. Inspect exact diffs and failure output. Never claim unrun checks passed. Continue until the requested result is complete or genuinely blocked.
- Final response: result, material changes, verification, limitations. Match requested detail; avoid repeating code already saved unless requested.

## Optional workflows (load only when needed)
- Usage/config audit, third-party tools, long sessions: `references/optimization.md`.
- Research rationale and source links: `references/research.md`.
- Measure actual benefit or compare variants: `references/benchmark.md` and `scripts/compare_runs.py`.

Do not load all references by default. Do not automatically install other tools, change configs, start benchmarks, or send data elsewhere. If optimization adds friction or obscures evidence, revert to normal workflow immediately.
