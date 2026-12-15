# Codex Efficiency

Two skills designed to reduce wasted Codex work without changing model settings or skipping necessary verification.

## Installation

1. Click **Code → Download ZIP** and extract it.
2. Copy the desired folders from `skills/` into `~/.agents/skills/` (Windows: `%USERPROFILE%\.agents\skills`). Plus works independently.
3. For automatic lightweight guidance, merge [AGENTS.md](AGENTS.md) into `~/.codex/AGENTS.md` (Windows: `%USERPROFILE%\.codex\AGENTS.md`). Replace the old Efficiency block, not unrelated instructions. If `AGENTS.override.md` is active, update it instead. Start a new session.

## Usage

- `$codex-efficiency` — normal replies.
- `$codex-efficiency-plus` — concise replies, same coding and testing requirements.

The recommended global instructions apply on every task; they request the Plus skill only when useful. Avoid stacking overlapping optimizers. Keep specialist skills. Actual allowance savings are not established; one early informal test showed only a small improvement.
