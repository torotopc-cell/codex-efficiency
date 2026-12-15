# Codex Efficiency

Two skills designed to reduce wasted Codex work without changing model settings or skipping necessary verification.

## Installation

1. Click **Code → Download ZIP** and extract it.
2. Copy the desired folders from `skills/` into `~/.agents/skills/` (Windows: `%USERPROFILE%\.agents\skills`). Plus works independently.
3. For default skill loading, merge [AGENTS.md](AGENTS.md) into `~/.codex/AGENTS.md` (Windows: `%USERPROFILE%\.codex\AGENTS.md`). Replace the old Efficiency block, not unrelated instructions. If `AGENTS.override.md` is active, update it instead. Start a new session.

## Usage

- `$codex-efficiency` — normal replies.
- `$codex-efficiency-plus` — concise replies, same coding and testing requirements.

The recommended global instructions request Plus on every task. They are instructions, not a runtime guarantee. Avoid stacking overlapping optimizers. Keep specialist skills. Actual allowance savings are not established; informal user tests showed small improvements. Plus includes optional exact batched reads, log previews and local usage diagnostics (Python 3.10+). No automatic scans or benchmarks.

Game development (Blender/headless, modeling, animation and debugging): Plus includes an on-demand workflow and optional read-only Blender inventory, evaluated mesh diagnostics and explicit asset dependency snapshots. No reduction in final art quality or required game checks is intended. Blender integration and allowance savings are not yet live-tested for this release.
