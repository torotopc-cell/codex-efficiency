# Codex Efficiency v2.0

A skills-only Codex plugin focused on **successful work per five-hour allowance**, with weekly allowance as a secondary metric. It preserves model, reasoning level, scope, safety and verification. No proxy, authentication changes, quota manipulation, mandatory tools or telemetry. No guaranteed usage savings or zero-regression claim; live Codex A/B testing has not been performed.

## Use
Install the private plugin in Codex and invoke `$codex-efficiency` before expensive work. For local installation, follow your Codex client's supported skill/plugin installation workflow; the `skills/codex-efficiency` directory is the standalone skill. Do not copy all reference files into your always-loaded instructions. The compact skill is the default; optional references load only when needed.

For recurring projects, use this optional instruction in an existing applicable `AGENTS.md` (do not duplicate or overwrite other rules):

> Minimize wasted work, not quality: reuse verified facts, locate relevant context before reading, avoid repeated work, preserve exact failures, and complete all required checks. Use codex-efficiency when helpful.

## Measurement
Read [quota-benchmark.md](skills/codex-efficiency/references/quota-benchmark.md). Copy the synthetic example and replace it with real observations. The primary metric is actual five-hour percentage points consumed, not estimated shell-output tokens. Weekly is separate. The evaluator rejects resets, saturation, inconsistent settings and contaminated or incomplete observations and flags every recorded quality/speed regression. Its rounding bounds are not statistical confidence intervals. It makes no model calls.

```sh
python skills/codex-efficiency/scripts/quota_eval.py examples/quota-runs.csv --resolution 1
python -m unittest discover -s tests -v
```

The example is fictional, not evidence of savings. A second optional tool reports only recognized numeric counters from an explicitly selected local rollout JSONL file; no raw messages or uploads. The legacy token comparison script remains available. No dependencies beyond Python 3.9+ for the optional tools.

## Why this design
[Research notes](skills/codex-efficiency/references/research.md) discuss official usage rules, prompt caching, retrieval, tool-output compression and independent benchmarks. Cutting raw context may increase total cost or reduce task success; the default avoids lossy compression and automatic model changes. The workflow seeks fewer redundant model turns, context reads and retries, not reduced reasoning or verification.

## Release status
Offline tests cover measurement, reset detection, saturation, malformed data, regressions and privacy boundaries. They do not prove live usage savings. Publish only verified claims and keep personal logs, credentials and account details outside the repository. No third-party code bundled.
