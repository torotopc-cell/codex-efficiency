# Codex Efficiency

Two skills designed to make your five-hour and weekly Codex limits last longer by reducing unnecessary work, without changing your model, reasoning effort or required quality checks. Especially useful for coding, game development and Blender workflows.

## How it saves usage

- **Coding:** avoids redundant file reads, repeated commands, unnecessary retries and duplicate debugging work.
- **Context:** reads relevant code and log sections, batches independent operations and preserves useful cached context.
- **3D modeling:** reuses Blender generators, modifies affected assets instead of rebuilding everything, and batches compatible headless operations.
- **Game development:** uses local mesh diagnostics and asset dependency checks to reduce repeated inspection, exports and avoidable AI-mediated revisions.
- **Asset transfer:** keeps generated mesh arrays and encoded geometry in files when a supported file-based or local transfer is available; verifies one representative integration route before scaling it to related assets. Optional exact local Luau data packaging can eliminate manual transcription of generated mesh payloads in compatible file-synced projects.
- **Agent coordination:** avoids routine multi-agent swarms and duplicate project intake; preserves necessary independent review and specialist skills.
- **Responses:** Plus removes unnecessary narration and filler while keeping requested explanations, code and deliverables complete.

Optional local Python tools preserve access to exact evidence and do not make AI requests. Neither mode lowers reasoning effort, simplifies final assets or skips necessary testing. Actual allowance savings vary by workload and have not yet been established in controlled tests; informal user tests showed small improvements.

## v3.9: repeated game playtests and visual evidence

- Batch compatible engine assertions and capture required states once per relevant revision. Local explicit layout checks flag measurable UI issues before expensive visual feedback; final visual inspection and controls/playtests remain required.
- Exact screenshot-byte duplicate detection, not perceptual downsampling or automatic visual approval.
- Optional Blender exact-coordinate face candidate checks in the existing evaluated mesh audit, with no topology changes.
- Numeric rollout diagnostics now group observed tool names into broad fixed categories and count recognized structured image blocks; these are not per-operation token or quota estimates.



## Installation

1. Click **Code → Download ZIP** and extract it.
2. Copy the desired folders from `skills/` into `~/.agents/skills/` (Windows: `%USERPROFILE%\.agents\skills`). Plus works independently.
3. For default skill loading, merge [AGENTS.md](AGENTS.md) into `~/.codex/AGENTS.md` (Windows: `%USERPROFILE%\.codex\AGENTS.md`). Replace the old Efficiency block, not unrelated instructions. If `AGENTS.override.md` is active, update it instead. Start a new session.

## Usage

- `$codex-efficiency` — normal replies.
- `$codex-efficiency-plus` — concise replies, same coding and testing requirements, optional Blender and game development workflows.

The recommended global instructions request Plus on every task; they are not a runtime guarantee. Use one efficiency mode at a time and keep relevant specialist skills. Optional Python 3.10+ helpers are not required for normal use. No automatic scans or benchmarks. A small Blender 4.3.2 diagnostic smoke test and offline fixtures were run; live Roblox/Unreal integration, model compliance and quota savings remain untested.

For user-requested diagnostics, `skills/codex-efficiency-plus/scripts/trace_summary.py` reports numeric tool input/output sizes, repeated call counts and usage observations from explicitly selected local rollout logs without exposing their messages or paths. It is not a quota calculator. See [tools.md](skills/codex-efficiency-plus/tools.md).
