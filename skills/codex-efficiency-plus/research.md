# Research review, 2026-12-15

Ten research areas (not ten independently executed agents). The findings are from retrieved web pages, abstracts, documentation and video descriptions; videos were not watched in full. No live Codex trial was conducted for this release. Results from other models/harnesses are not claims about this plugin.

| Area | Finding and decision |
|---|---|
| 1. Five-hour and weekly allowance | [OpenAI reset mechanics](https://help.openai.com/en/articles/20001498-how-resets-work-in-codex): one workload draws down both windows, with independent reset times. Use measured allowance per completed task, not wall-clock time alone. |
| 2. Accounting | [OpenAI rate card](https://help.openai.com/en/articles/12642688-chatgpt-rate-card-for-plus-pro-and-business) distinguishes fresh input, cached input and output; [observability](https://developers.openai.com/api/docs/guides/agents-api/observability) includes reasoning in output. New optional weighted diagnostic avoids double counting; rates must be supplied, not guessed. |
| 3. Skill overhead | [Rethinking skills](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra): slim descriptions, progressive disclosure and avoid unnecessary routine instructions. Preserve requested default activation, keep the core short, no mandatory audit. |
| 4. Cache | [Prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching) and [Context Has a Price](https://arxiv.org/abs/2611.22238): removing history may break caching and increase spend. Avoid manual history rewriting and forced compaction. |
| 5. Tool output | [Squeez](https://arxiv.org/abs/2604.04979) reports strong pruning but imperfect recall; [Token Reduction Is Not Cost Reduction](https://arxiv.org/abs/2607.12161) describes loss of edit anchors. Preserve raw evidence, use targeted native reads or exact explicitly selected ranges instead of semantic compression. |
| 6. Repeated project work | [TokenEconomizer](https://arxiv.org/abs/2610.22732) reports mean cost reductions of 18.4–30.9% across its tested agent/model settings, but one setting lost a percentage point of task success. Its experience-driven controller is not this plugin. Reuse verified environment facts and diagnose repeated failures; no autonomous persistent memory or tool pruning. |
| 7. Harness / latency | [System Optimizations for Cost-Efficient Agent Harnesses](https://arxiv.org/abs/2611.12122) reports up to 35% lower cost in its benchmark with harness interposition. [Codex prompting guide](https://developers.openai.com/cookbook/examples/gpt-5/codex_prompting_guide) favors coherent edits and native tools. Use exact batched reads only when useful, no invasive proxy. |
| 8. Tool discovery | [Tool search](https://developers.openai.com/api/docs/guides/tools-tool-search) supports deferred discovery in certain API environments. Use available native capabilities; do not assume API configuration changes apply to subscription Codex. Keep relevant specialist tools enabled. |
| 9. Delegation | [OpenAI multi-agent](https://developers.openai.com/api/docs/guides/responses-multi-agent): independent parallel tasks can reduce elapsed time, but additional agents can increase tokens. No fixed runtime swarm. |
| 10. Outcome evaluation | [OpenAI skill evals](https://developers.openai.com/blog/eval-skills), [Kontext benchmark](https://kontext.security/blog/token-saving-tools-benchmark), and [Dasein comparison](https://github.com/daseinlabs/code-compression-bench): measure all work, quality and actual cost; do not treat output-byte savings as allowance savings. Compare matched tasks with both windows and identical settings. |

## Video discovery

- [How I use Codex without burning through my tokens](https://www.youtube.com/watch?v=us9P7c3Mbds): description discusses terminal filtering and model routing. Filtering is optional; model substitution excluded.
- [Ultimate guide: 7 ways to reduce token consumption](https://www.youtube.com/watch?v=CspfpD5YKBY): description discusses context, cache and observed usage. Not a controlled comparison.
- [How Codex Works — Dominik Kundel](https://www.youtube.com/watch?v=shRR1e2HXMk): description discusses tool deferral and skill descriptions.
- [Save 90% of your Claude Code tokens (or Cursor, Codex...)](https://www.youtube.com/watch?v=8Wwff_ljmks): headline concerns tool/context reduction, not demonstrated five-hour or weekly allowance savings.

## Rejected for default deployment

Changing models or effort, hard output limits, automatic context deletion, aggressive log filtering, unverified persistent caches, a ten-agent swarm, and extra model-based optimization passes all risk quality, speed or usage. A targeted, reversible strategy is preferable. No claim of zero regressions or a numerical allowance saving is made.

## v3.6 game production research
- [Blender Studio: Assembling the World](https://studio.blender.org/blog/dogwalk-assembling-the-world/): the Dogwalk production uses modular asset libraries and procedural Geometry Nodes. Adopt project-owned reusable construction, not automatic simplification of bespoke assets.
- [Blender Studio asset pipeline](https://studio.blender.org/tools/addons/asset_pipeline): production hooks and asset publishing illustrate the value of separating reusable pipeline code from authored data.
- [Blender API: dependency graph](https://docs.blender.org/api/current/bpy.types.Depsgraph.html), [Object API](https://docs.blender.org/api/current/bpy.types.Object.html), [Mesh API](https://docs.blender.org/api/current/bpy.types.Mesh.html): evaluated mesh diagnostics should release temporary meshes and distinguish evaluated from source geometry.
- [Game development with Codex](https://developers.openai.com/blog/how-to-build-games-with-astra?site_locale=en): reproducible starting points for iteration. [Modeling Studio](https://developers.openai.com/showcase/codex-modeling-studio): example of developing tools and iterating against observed limitations. These are examples, not quota benchmarks.
- [Unreal Derived Data Cache](https://dev.epicgames.com/documentation/unreal-engine/using-derived-data-cache-in-unreal-engine?lang=en-US), [Data Validation](https://dev.epicgames.com/documentation/unreal-engine/data-validation-in-unreal-engine): use native caching and validation where appropriate rather than inventing a second cache.
- [Codex prompting guide](https://developers.openai.com/cookbook/examples/gpt-5/codex_prompting_guide): coherent edits instead of repeated micro-patches. [Game asset pipeline course](https://www.youtube.com/watch?v=gW5ceMbaZEo): reviewed description, not full course; covers geometry, materials and production pipeline.
No measured savings in these sources transfer directly to this skill. No live Blender or engine integration or controlled Codex trial was conducted for this release.
