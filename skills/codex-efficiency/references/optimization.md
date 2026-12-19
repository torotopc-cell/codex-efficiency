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
