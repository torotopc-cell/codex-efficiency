# Evidence review — 2026-12-15

Purpose: optimize correct completed work per unit of actual usage. Research is selective rather than an exhaustive systematic review; these sources support design choices, not a measured result for this skill.

## Official sources
1. OpenAI, [shared usage limits](https://help.openai.com/en/articles/20001625-understanding-chatgpt-and-codex-shared-usage-limits): allowance depends on task and model; tokens processed/generated matter. Check the actual account's Usage screen. No plugin can promise extra quota.
2. OpenAI, [managing usage](https://help.openai.com/en/articles/20001516-managing-usage-with-gpt-6-astra-in-chatgpt-and-codex): model, reasoning level, size, speed modes, and multi-step work affect consumption. Keep settings fixed for a fair comparison; changing them can change quality or latency.
3. OpenAI, [Rethinking skills and prompts](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra): concise descriptions, selective reference loading, and smaller global instructions reduce context clutter. Do not force extensive preflight on small tasks.
4. OpenAI, [Skills concepts](https://developers.openai.com/plugins/concepts/skills): skills contain reusable instructions/resources, not a billing-control mechanism.
5. OpenAI, [Shell, Skills, Compaction](https://developers.openai.com/blog/skills-shell-tips): use disk and targeted retrieval for large artifacts and native compaction for long-running work when appropriate.
6. OpenAI, [Codex prompting guide](https://developers.openai.com/cookbook/examples/gpt-5/codex_prompting_guide): use precise context, appropriate tools and long-context support; harness behavior is version-specific.
7. OpenAI, [Prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching) and [stable prefixes](https://developers.openai.com/api/docs/guides/keep-prefix-unchanged): cache reuse depends on matching prefixes and compatible settings; avoid unnecessary rewriting. These API mechanics do not establish an exact subscription quota formula.
8. OpenAI, [latency optimization](https://developers.openai.com/api/docs/guides/latency-optimization): generation, new inputs, and request round trips affect speed. Optimize total elapsed task time, not one call alone.
9. OpenAI, [multi-agent](https://developers.openai.com/api/docs/guides/responses-multi-agent): delegation adds work and may raise token use. Choose only useful independent subtasks.
10. OpenAI, [skill evals](https://developers.openai.com/blog/eval-skills) and [cost/quality evaluation](https://developers.openai.com/cookbook/examples/agent_optimization/optimizing_agents_for_cost_and_quality): evaluate task outcome, process, and efficiency together; compare against baseline rather than assume improvements.
11. OpenAI, [observability](https://developers.openai.com/api/docs/guides/agents-api/observability): distinguish cached input, output and reasoning; output totals may already include reasoning. Do not double-count.
12. OpenAI, [using skills for maintenance](https://developers.openai.com/blog/skills-agents-sdk): deterministic scripts can reduce repeated model work; use simple reproducible interfaces.

## Third-party evidence (not guarantees)
- [Kontext November 21, 2026 benchmark](https://kontext.security/blog/token-saving-tools-benchmark): repeated coding-ticket evaluations of five tools did not establish reliable cost reductions; cache effects and run variability were material. Small selected sample; not proof that no tool can help any workload.
- [Dasein Code-Compression Bench](https://github.com/daseinlabs/code-compression-bench): a separate SWE-bench experiment reported savings for some configurations and higher cost for others. Different harness/model/settings and methods limit generalization. Vendor/community findings need replication.
- [RTK savings explanation](https://github.com/rtk-ai/rtk/blob/develop/docs/guide/resources/savings-explained.md): shell-output estimates measure a subset of work, not total billed usage. Do not treat them as subscription savings.
- [Tura benchmark](https://github.com/Tura-AI/benchmark/blob/main/doc/blog-token-saving-plugins.md): illustrates why cached input and total trajectory matter; third-party benchmark with its own methodology.

## Decision matrix
| Approach | Default | Rationale / risk |
|---|---|---|
| Targeted source discovery and fewer redundant steps | Yes | High relevance; widen whenever evidence is incomplete |
| Concise updates, exact final deliverables | Yes | Low risk, likely modest alone |
| Native summaries + raw diagnostic access | Conditional | Useful for large outputs; don't hide failures |
| Stable session context | Yes | Avoid needless cache churn; retain useful context |
| Scoped skills and rules | Yes | Avoid always-loaded overhead |
| Native compaction / durable checkpoints | Conditional | Long tasks only; may lose details or add overhead |
| Delegation and parallelism | Conditional | Can save time but increase usage |
| External filters / indexing / lossy compression | Off | Mixed evidence, retrieval or cache risk |
| Lower effort/model / speed-mode changes | Off | Not equivalent quality/speed; separate consent and test |
| Automated billing or quota modifications | Never | Not a supported optimization |

**Conclusion:** the strongest defensible objective is fewer redundant actions and less irrelevant fresh context, with intact verification and controlled experiments. No universal savings percentage follows from the sources. The skill is intentionally small so the optimization itself does not become a major context cost.

## v2 supplemental evidence (2026-12-15)
- [Official reset behavior](https://help-lb.openai.com/en/articles/20001498-how-resets-work-in-codex): the two allowance periods can reset independently while drawing on the same usage; do not model them as two independent pools of tokens.
- [Plus/Pro rate card](https://help.openai.com/en/articles/12642688-chatgpt-rate-card-plus-and-pro-plans): Work and Codex share Plus allowances. Other usage can contaminate a paired test. Credit prices are not a proof of included quota conversion.
- [Context Has a Price](https://arxiv.org/abs/2611.22238): open-model agent experiments found that removing observations can increase cost when prefix reuse is discounted. Context retrieval can cut commands yet increase end-to-end cost. Different harnesses and pricing; do not generalize to Plus. Default: preserve cache-friendly context and avoid blind pruning.
- [SWE-Pruner](https://arxiv.org/abs/2601.16746): reports token savings in several benchmarks, but not zero quality loss across Codex workloads. Treat as experimental, not default.
- [TokenEconomizer](https://github.com/microsoft/TokenEconomizer): recurring repository workflows can reuse facts and intervene in repeated failures. Its adaptive tooling has setup/learning costs and does not establish zero regression. Adopt the lightweight behavioral ideas, not automatic tool removal or model calls.
- [CodeGrep](https://arxiv.org/abs/2608.05886) and [ContextBench](https://contextbench.github.io/): retrieval quality and downstream correctness are distinct from context volume; precise retrieval with expansion is preferable to a hard file/token cap. No extra retrieval model installed.
- [Prompt cache diagnostics](https://developers.openai.com/api/docs/guides/prompt-caching/diagnostics): exact prefixes and compatible settings matter for API cache reuse. Codex subscription accounting cannot be inferred from this alone.
- [Codex rate-limit implementation](https://github.com/openai/codex/blob/main/codex-rs/codex-api/src/rate_limits.rs) and [account protocol](https://github.com/openai/codex/blob/main/codex-rs/app-server-protocol/src/protocol/v2/account.rs): window metadata and usage counters may be available; these implementation details are version-specific. Prefer the actual Usage UI and never write session logs or billing state.

No live Codex run is measured by this release. Research informs a conservative design, not an observed multiplier. The default has no proxy, model downgrade, global filters, mandatory instrumentation or automatic learning calls. Each optional optimization should be evaluated on full successful work including its own overhead.
