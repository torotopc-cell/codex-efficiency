# Codex Efficiency

[Version history and downloads](CHANGELOG.md) · [GitHub Releases](https://github.com/torotopc-cell/codex-efficiency/releases)

Two skills designed to make your five-hour and weekly Codex limits last longer by reducing unnecessary work, without changing your model, reasoning effort or required quality checks. Especially useful for coding, game development and Blender workflows.

## How it reduces repeated work

- **Coding:** avoids redundant file reads, repeated commands, unnecessary retries and duplicate debugging work.
- **Context:** reads relevant code and log sections, batches independent operations and preserves useful cached context.
- **3D modeling:** reuses Blender generators, modifies affected assets instead of rebuilding everything, and batches compatible headless operations.
- **Game development:** uses local mesh diagnostics and asset dependency checks to reduce repeated inspection, exports and avoidable AI-mediated revisions.
- **Asset transfer:** keeps generated mesh arrays and encoded geometry in files when a supported file-based or local transfer is available; verifies one representative integration route before scaling it to related assets. Optional exact local Luau data packaging can eliminate manual transcription of generated mesh payloads in compatible file-synced projects.
- **Agent coordination:** avoids routine multi-agent swarms and duplicate project intake; preserves necessary independent review and specialist skills.
- **Responses:** Plus removes unnecessary narration and filler while keeping requested explanations, code and deliverables complete.

Optional local Python tools preserve access to exact evidence and do not make AI requests. Neither mode lowers reasoning effort, simplifies final assets or skips necessary testing. Actual allowance savings vary by workload and have not yet been established in controlled tests.

## What’s new in Plus v3.10

| Workflow | How it reduces repeated work |
| --- | --- |
| Blender | Save the full mesh audit locally and return only counts and flagged objects. Check for possible duplicate faces without editing geometry. |
| Roblox Studio | Collect UI measurements in a compatible client test harness and check several layouts together for clipping, hidden controls and unwanted overlap. |
| Screenshot review | Find identical files or use optional Pillow support to locate exact pixel changes in comparable PNGs. Keep final visual review and playtests. |
| Coding | Group identical build errors and warnings with counts and line numbers so you can inspect the original log without rerunning the build. |

See the [local tools guide](skills/codex-efficiency-plus/tools.md) and [visual testing guide](skills/codex-efficiency-plus/visual-qa.md).

## Installation

1. Click **Code → Download ZIP** and extract it.
2. Copy the desired folders from `skills/` into `~/.agents/skills/` (Windows: `%USERPROFILE%\.agents\skills`). Plus works independently.
3. For default skill loading, merge [AGENTS.md](AGENTS.md) into `~/.codex/AGENTS.md` (Windows: `%USERPROFILE%\.codex\AGENTS.md`). Replace the old Efficiency block, not unrelated instructions. If `AGENTS.override.md` is active, update it instead. Start a new session.

## Usage

- `$codex-efficiency` — normal replies.
- `$codex-efficiency-plus` — concise replies, same coding and testing requirements, optional Blender and game development workflows.

The recommended global instructions request Plus on every task; they are not a runtime guarantee. Use one efficiency mode at a time and keep relevant specialist skills. Optional Python 3.10+ helpers are not required for normal use. No automatic scans or benchmarks. A small Blender 4.3.2 diagnostic smoke test and offline fixtures were run; live Roblox/Unreal integration, model compliance and quota savings remain untested.

For user-requested diagnostics, `skills/codex-efficiency-plus/scripts/trace_summary.py` reports numeric tool input/output sizes, repeated call counts and usage observations from explicitly selected local rollout logs without exposing their messages or paths. It is not a quota calculator. See [tools.md](skills/codex-efficiency-plus/tools.md).
