# Codex Efficiency v3.0

**More useful coding work per allowance. Same model, full verification.** An independent community plugin for Codex, with two response styles and optional offline measurement of the five-hour and weekly windows. Not affiliated with OpenAI. No proxy, additional model calls by default, telemetry, quota changes, or forced model downgrades.

## Choose a mode

| Skill | Response style | Coding and verification |
| --- | --- | --- |
| `$codex-efficiency` | Normal, natural responses | Full |
| `$codex-efficiency-plus` | Short, direct progress and answers | Full |

Use **one**, not both. Plus is explicit opt-in and does not shorten requested code, documentation or necessary explanations. Both reduce avoidable work, not the quality bar.

## Installation

Use the supported Codex skill/plugin installation workflow for your client. This repository includes a portable plugin manifest and a Codex compatibility manifest. For standalone use, the two directories under `skills/` are the skills. Do not copy the full research or playbook into always-loaded instructions. The optional helper scripts require Python 3.10+; core skills need no Python or extra dependencies. Verify availability in your client's skill picker. For example:

```text
$codex-efficiency Fix the failing tests and verify the complete change.
$codex-efficiency-plus Fix the failing tests and verify the complete change.
```

## How it works

- Find relevant code and contracts before reading; preserve exact evidence and widen when uncertain.
- Reuse verified project knowledge and cache-friendly context; avoid unnecessary retries and duplicate work.
- Use native tools and deterministic operations; preserve full output and exit status for noisy commands. Optional `capture.py` stores exact combined output locally rather than printing it into context. Use only for predictable large noninteractive commands, not for ordinary commands or when live output is needed.
- Complete every requirement, test and review; no fixed token cap, reasoning downgrade, or premature stopping.

## How much does it save?

**Actual percentage: not measured yet.** The following are hypothetical arithmetic examples, not estimates of plugin performance. If a workload consumes the full five-hour allowance after 30 active minutes at a fixed pace:

| Measured reduction (hypothetical) | Equivalent workload multiplier | Equivalent active time |
| ---: | ---: | ---: |
| 25% | 1.33x | 40 min |
| 50% | 2x | 60 min |
| 75% | 4x | 120 min |
| 90% | 10x | 300 min |

Other work, reset timing and weekly limits affect actual availability. No zero-regression or universal savings guarantee. The goal is to detect regressions and preserve quality, not claim impossibility of regressions.

## Measure real results

[Measurement protocol](skills/codex-efficiency/references/quota-benchmark.md) prioritizes actual five-hour percentage points consumed and separately reports weekly usage. It includes invalid/reset/capped meter detection, rounding sensitivity, quality/speed screens, and independent five-hour eligibility. Compare stock, Normal and Plus with matched tasks in separate CSV files. No live model calls are launched by the tools.

```sh
python skills/codex-efficiency/scripts/quota_eval.py examples/quota-runs.csv --resolution 1
python -m unittest discover -s tests -v
```

The example is fictional. [Local session counters](skills/codex-efficiency/scripts/session_usage.py) optionally parse explicitly selected JSONL without printing messages. Never commit personal logs or measurement data. [Research notes](skills/codex-efficiency/references/research.md) explain why cache-preserving, reversible methods are preferred over global compression.

## Development

Offline tests and Windows/Linux CI configuration are included. CI results and live Codex evaluations are separate; an offline pass is not evidence of allowance savings. See [evaluation plan](EVALUATION.md). Contributions should retain exact diagnostic access and full quality checks, and report any observed regression.
