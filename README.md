# Codex Efficiency

[Version history and downloads](CHANGELOG.md) · [GitHub Releases](https://github.com/torotopc-cell/codex-efficiency/releases)

Codex Efficiency Plus is the default workflow for coding, everyday questions, writing, research, game development and media. It reduces repeated setup, reads and diagnostics while keeping your selected model, reasoning effort and required quality checks. Normal mode remains available by explicit request.

[Download standalone Plus v3.11.0](https://github.com/torotopc-cell/codex-efficiency/releases/download/v3.11.0/codex-efficiency-plus-v3.11.0.zip)

## What changed in v3.11

| Workflow | How to use it |
| --- | --- |
| Desktop default | Merge [AGENTS.md](AGENTS.md) into your global Codex instructions. It requests Plus for every task and follow-up. The standalone copy takes precedence when both copies are present. |
| Resume and revise | Start from the last accepted version, verify any running jobs and resume unfinished checks. See [workflows.md](skills/codex-efficiency-plus/workflows.md) for writing, research, Unity, Unreal, Java mods and video. |
| Asset changes | Add `--impact` to an asset snapshot comparison to identify changed jobs and downstream consumers. Check undeclared dependencies separately. |
| Repeated captures | Compare saved fingerprints across revisions. Changed content at the same path, new captures and omitted names are reported separately. |
| Blender motion | Sample evaluated object transforms in a single session. Save the full matrices locally and inspect a compact summary of exact holds, nonfinite samples and optional endpoint differences. Keep playback and artistic review. |

## How it reduces repeated work

- **Coding:** avoids redundant file reads, repeated commands, unnecessary retries and duplicate debugging work.
- **Context:** reads relevant code and log sections, batches independent operations and preserves useful cached context.
- **3D modeling:** reuses Blender generators, modifies affected assets instead of rebuilding everything, and batches compatible headless operations.
- **Game development:** uses local mesh diagnostics and asset dependency checks to reduce repeated inspection, exports and avoidable AI-mediated revisions.
- **Asset transfer:** keeps generated mesh arrays and encoded geometry in files when a supported file-based or local transfer is available; verifies one representative integration route before scaling it to related assets. Optional exact local Luau data packaging can eliminate manual transcription of generated mesh payloads in compatible file-synced projects.
- **Agent coordination:** avoids routine multi-agent swarms and duplicate project intake; preserves necessary independent review and specialist skills.
- **Responses:** Plus removes unnecessary narration and filler while keeping requested explanations, code and deliverables complete.

Optional local Python tools preserve access to exact evidence and do not make AI requests. Neither mode lowers reasoning effort, simplifies final assets or skips necessary testing. Actual allowance savings vary by workload and have not yet been established in controlled tests.

## Existing diagnostics from v3.10

| Workflow | How it reduces repeated work |
| --- | --- |
| Blender | Save the full mesh audit locally and return only counts and flagged objects. Check for possible duplicate faces without editing geometry. |
| Roblox Studio | Collect UI measurements in a compatible client test harness and check several layouts together for clipping, hidden controls and unwanted overlap. |
| Screenshot review | Find identical files or use optional Pillow support to locate exact pixel changes in comparable PNGs. Keep final visual review and playtests. |
| Coding | Group identical build errors and warnings with counts and line numbers so you can inspect the original log without rerunning the build. |

See the [local tools guide](skills/codex-efficiency-plus/tools.md) and [visual testing guide](skills/codex-efficiency-plus/visual-qa.md).

## Installation

1. Extract the standalone ZIP linked above, or use the repository's `skills/` directory.
2. Back up previous standalone copies outside the skills directory. Copy `codex-efficiency-plus/` into `~/.agents/skills/`. On Windows, confirm `%USERPROFILE%\.agents\skills\codex-efficiency-plus\SKILL.md` exists.
3. Merge [AGENTS.md](AGENTS.md) into `~/.codex/AGENTS.md` (Windows `%USERPROFILE%\.codex\AGENTS.md`). Preserve unrelated instructions. If `AGENTS.override.md` is active, update that file instead. Start a fresh Codex session.

## Usage

- `$codex-efficiency` — normal replies.
- `$codex-efficiency-plus` — concise replies, same coding and testing requirements, optional Blender and game development workflows.

The [Codex instruction hierarchy](https://developers.openai.com/codex/guides/agents-md/) and [skill selection](https://developers.openai.com/codex/skills/) still apply. The global instructions request Plus every time. Actual use depends on the active configuration, available skills and higher-priority instructions. The plugin alone cannot guarantee invocation. Keep relevant specialist skills. The optional helpers use Python 3.10+ or Blender. There are no automatic scans or benchmarks. Live Roblox and Unreal integration and allowance savings remain unverified.

For user-requested diagnostics, `skills/codex-efficiency-plus/scripts/trace_summary.py` reports numeric tool input/output sizes, repeated call counts and usage observations from explicitly selected local rollout logs without exposing their messages or paths. It is not a quota calculator. See [tools.md](skills/codex-efficiency-plus/tools.md).
