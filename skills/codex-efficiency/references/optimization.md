# Optional optimization playbook

Use only relevant sections. This is not a mandatory checklist for every edit.

## Choose the actual bottleneck
- Too many turns: resolve requirements from local evidence, avoid duplicate work, batch independent operations, choose discriminating tests, and fix root causes. Do not batch dependent operations blindly or hide a command's exit code.
- Excess file context: narrow searches with file globs or project indexes, then read the necessary full functions/types and callers. Exclude irrelevant build artifacts and dependency trees. Use exact source for edits and review. For unfamiliar architecture, expand the search or build a map only when needed.
- Excess tool context: prefer native quiet/structured output for successful runs, retain complete failure logs. For commands expected to generate large output, a shell can redirect stdout/stderr to a temporary file and preserve the return code; inspect counts, relevant excerpts, and full failing sections. Use the actual shell's syntax, not Bash on PowerShell. Do not suppress failures or lose ordering that matters. For interactive/streaming commands use their normal interface. Never send sensitive logs to a third party.
- Repeated setup: use existing repo commands, generators, formatters, and incremental caches with their documented correctness boundaries. Do not reuse stale build/test results or cache live facts. Avoid unnecessary dependency installs and redundant full rebuilds.
- Too much generated prose: concise status updates and final summaries are enough when user has not requested exhaustive explanations. Keep complete source, tests, docs, and user-facing deliverables.
- Long-running task: stable requirements and selective checkpoints help avoid restating history. Use native compaction if required; do not manually rewrite cached context or repeatedly reset the conversation. Preserve blockers, decisions, and verification state; revalidate after compaction if needed.
- Many skills/MCPs: inspect descriptions and applicable repo rules only if the user requests an audit. Remove redundant rules from *proposed* changes; replace encyclopedic global instructions with scoped skills. Keep critical constraints always available. Don't disable needed tools or edit configuration without authorization. Short tasks may cost less without invoking this skill at all.
- Large research: parallel independent lookups when helpful, reuse source evidence, prioritize authoritative sources, track unresolved questions, and stop after the requested evidence bar. Never reduce research scope merely to save usage.

## Model and settings
Keep the current model, reasoning level and speed by default. A lower setting or faster/cheaper model is a separate experiment, not part of this quality-preserving skill. Check current official documentation and available options before suggesting changes. Never edit rate-limit counters, account data, hidden prompts, request caches, authentication, logs used for billing, or unofficial proxy settings. No assumption that API prices map directly to subscription quota.

## External tool evaluation
- RTK-style command filters: useful candidate for noisy success output, but filtered diffs/search/errors can hide essential evidence. Measure full task usage; retain unfiltered fallback.
- Caveman-style prose: may save user-visible output but instruction overhead, extra turns and hidden reasoning can offset it. Ordinary concise prose is default; no forced telegraphic style.
- Context Mode / indexing: candidate for huge logs or documents that can be queried precisely. Indexing and retrieval overhead can hurt smaller tasks; stale indexes need invalidation. Verify original context for consequential decisions.
- Token Saviour, Codex Token Optimizer and similar wrappers: inspect exact repository/version, permissions, supported client, and empirical evidence before using. Do not stack compression or proxy tools blindly. This package does not install or integrate any of them.
- Compression/pruning tools: possible loss of syntax, comments, rare failures, cached-prefix reuse or semantic details. Never apply globally without measured benefit and exact recovery.
- Subagents: parallelize independent research or complex review when useful, not every file read; compare aggregate usage, not just parent tokens.

## Optional global instruction for frequent use
If the user explicitly requests persistent always-on guidance, propose this short addition to their existing applicable AGENTS.md rather than copying the whole skill. Preserve other content and avoid duplication:

> Minimize wasted work, not quality: locate relevant context before reading, avoid redundant reads/commands, preserve exact failures, use concise updates, and complete all required verification. Use codex-efficiency for expensive workflows when useful.

Do not assume the skill is always injected or available across clients; explicit invocation is most reliable. Confirm installed paths and current docs before any actual config change.

## v2: recurring projects and high-effort sessions
- Before a large change, leverage existing repo entrypoints, actual test commands and prior verified findings. Record a small reusable project fact only when it will avoid substantial repeated discovery; include the file/command that verifies it and invalidate after relevant changes. Never persist secrets or unverified assumptions. Do not generate a repo-wide inventory by default.
- Distinguish implementation dependencies from independent tasks. Parallelize only when useful for critical-path latency; avoid running duplicate agents over the same files or loading the same extensive context in several sessions. Preserve necessary independent review.
- For a repeated failure, compare the actual new error with the previous one; if identical and deterministic, change the hypothesis rather than retrying. Do not impose a retry cap that prevents completion.
- Prefer native machine-readable output, targeted query, or known test selectors when equivalent. A focused test is an early diagnostic, not a substitute for required integration/regression tests. Do not use stale green checks as proof after relevant edits.
- For very small tasks, the core skill alone is enough. Never run a measurement helper, create a checkpoint or inspect all references solely because the skill is active.
- For repetitive art/game workflows (including Luau/Roblox), use source-of-truth assets and existing generators, validate changes against actual engine APIs and in-engine behavior when possible, and never reduce requested visual fidelity or invent assets to save usage.

## v3: choose the least intrusive intervention
- **Normal vs Plus:** both share identical task quality requirements. Plus is opt-in and only trims conversational overhead. Never invoke both or read the other skill just for style.
- **Noisy commands:** first use a command's documented quiet/structured mode if it preserves necessary evidence. Otherwise, when full output is predictably large and not needed live, optionally use `python scripts/capture.py -- <executable> <arguments>` (use the actual absolute script path). It runs once, returns the status and exact combined output file path, and prints no raw contents. This is not for interactive commands, shell pipelines, binary output, commands relying on stdin, or live diagnostics. On failure inspect relevant full logs; on success inspect required warnings/results too. Use normal tools for ordinary output. Files may contain secrets; keep private, delete when no longer needed, never commit them. Do not execute arbitrary commands copied from logs. On Windows use the actual executable; shell builtins are not supported. The helper adds a process, so use only where justified.
- **Repeated workflows:** reuse a repository's existing documented commands and factual notes. If repeated mistakes are proven, write a small repo-local note only when authorized; capture verified command, conditions, and relevant version, not speculative advice. Revalidate after changes. Avoid global indexing, always-on hooks, or mandatory per-turn self-audits.
- **Cache:** do not edit previous messages or replace native context management. Stable prefixes and exact relevant evidence are usually more useful than aggressive pruning. No synthetic request padding or caching hacks.
- **Task shape:** for large features, identify acceptance checks once, coordinate independent work, and validate at natural integration boundaries. For trivial edits, do the work directly. No fixed number of tool calls, mandatory planning phase, or blanket refusal to use subagents.
