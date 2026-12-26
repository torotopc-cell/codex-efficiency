# Codex Efficiency release history

[GitHub Releases](https://github.com/torotopc-cell/codex-efficiency/releases) · Download any version using its source link below.

## v3.11.0 — Desktop Plus default, asset changes and motion checks

Plus is now the default for Codex tasks and follow-ups when you merge the included AGENTS.md. Normal mode remains available by explicit request. Updated guidance covers long-running jobs, focused revisions, writing, research, Unity, Unreal, Java mods and video.

- Trace changed asset jobs and their downstream consumers with `asset_inputs.py --impact`.
- Compare capture contents across runs, including files overwritten at the same path.
- Inspect evaluated Blender object motion, exact holds and endpoint differences in one pass. Keep the full report locally.
- Avoid false file-change errors from Windows path and handle timestamps.

On Windows, all 120 Python tests passed on Python 3.12 and 3.15. The Lua mock and a headless Blender 5.3.1 animation smoke test passed. The two-object, 24-frame Blender fixture produced a 241-byte summary for a 7,727-byte report. This measures diagnostic JSON size only. Live Roblox and Unreal integration, universal invocation and allowance savings remain unverified.

For a standalone installation, extract the Plus ZIP and follow INSTALL.txt. Preserve your existing global instructions and start a fresh Codex session.

[Standalone Plus ZIP](https://github.com/torotopc-cell/codex-efficiency/releases/download/v3.11.0/codex-efficiency-plus-v3.11.0.zip) · [Source ZIP](https://github.com/torotopc-cell/codex-efficiency/archive/refs/tags/v3.11.0.zip) · [Browse files](https://github.com/torotopc-cell/codex-efficiency/tree/v3.11.0)

## v3.10.0 — Smaller Blender reports and precise visual comparisons

Blender can save full audit details locally and return only counts and flagged objects. A 29-cube test reduced the JSON shown from 6,988 bytes to 155. This measures report size only.

Plus can now locate changed pixels in comparable PNGs, collect Roblox UI measurements from a compatible client harness and group repeated build errors by line number. Earlier screenshot checks only recognized byte-identical files.

91 Python tests and a Lua mock passed. Live Roblox integration and allowance savings remain unverified.

[Source ZIP](https://github.com/torotopc-cell/codex-efficiency/archive/775832ceb1bac704a58879803e9897bf1edc0927.zip) · [Browse files](https://github.com/torotopc-cell/codex-efficiency/tree/775832ceb1bac704a58879803e9897bf1edc0927)

## v3.9.0 — Visual checks across devices

Check UI bounds, text fit and selected overlaps across saved layouts. Detect byte-identical screenshots and flag possible duplicate Blender faces. Final visual inspection and playtests remain part of the workflow.

Restored from the archived package.

[Source ZIP](https://github.com/torotopc-cell/codex-efficiency/archive/0ce52437f70dce7d7f6cc02525b5b853dc47b792.zip) · [Browse files](https://github.com/torotopc-cell/codex-efficiency/tree/0ce52437f70dce7d7f6cc02525b5b853dc47b792)

## v3.8.0 — Exact Luau data packaging

Convert asset bytes into a deterministic Luau module for compatible local loaders. Trace summaries also flag repeated calls and large tool inputs so you can investigate repeated work.

[Source ZIP](https://github.com/torotopc-cell/codex-efficiency/archive/f4ebd4419eac51fa432e79bbef6cea87a0ff5022.zip) · [Browse files](https://github.com/torotopc-cell/codex-efficiency/tree/f4ebd4419eac51fa432e79bbef6cea87a0ff5022)

## v3.7.0 — Game asset transfer and trace diagnostics

Verify a representative import before scaling up. Keep mesh arrays in local files and inspect numeric tool payload summaries from explicitly selected sessions.

[Source ZIP](https://github.com/torotopc-cell/codex-efficiency/archive/5c11a68b02aee9d766dc1936075672bcfe462690.zip) · [Browse files](https://github.com/torotopc-cell/codex-efficiency/tree/5c11a68b02aee9d766dc1936075672bcfe462690)

## v3.6.0 — Evaluated mesh checks

Inspect evaluated geometry for invalid coordinates and zero-area faces. Dependency snapshots identify changed files and export settings that may require another build.

[Source ZIP](https://github.com/torotopc-cell/codex-efficiency/archive/f0b2eb85a46db2936f666445f5eaeac3cd9c64b4.zip) · [Browse files](https://github.com/torotopc-cell/codex-efficiency/tree/f0b2eb85a46db2936f666445f5eaeac3cd9c64b4)

## v3.5.0 — Headless Blender inventory

Query scene objects, materials, rigs and actions in one Blender run. Game development guidance covers reusable generators, animation checks and targeted debugging.

[Source ZIP](https://github.com/torotopc-cell/codex-efficiency/archive/44a3d6ccf2083499a631194d4086fafb8fd353dc.zip) · [Browse files](https://github.com/torotopc-cell/codex-efficiency/tree/44a3d6ccf2083499a631194d4086fafb8fd353dc)

## v3.4.0 — Batched code reads

Read multiple exact line ranges together and merge overlapping selections. Optional weighted diagnostics let you explore how different token categories contribute under supplied rates.

[Source ZIP](https://github.com/torotopc-cell/codex-efficiency/archive/dd01cf432e1de43b9e79bfa588b7423bf0862adb.zip) · [Browse files](https://github.com/torotopc-cell/codex-efficiency/tree/dd01cf432e1de43b9e79bfa588b7423bf0862adb)

## v3.3.0 — Focused command output

Plus can show relevant matches and the end of a noisy command while saving the complete log and its exit status. Inspect failures without running the build again.

[Source ZIP](https://github.com/torotopc-cell/codex-efficiency/archive/005dd6c4291c1601cddc37ec01008e0d31a99b10.zip) · [Browse files](https://github.com/torotopc-cell/codex-efficiency/tree/005dd6c4291c1601cddc37ec01008e0d31a99b10)

## v3.2.0 — Lighter default instructions

Moves optional detail out of routine work. Local diagnostics separate cached input and reasoning tokens so you can investigate a costly session without double counting.

[Source ZIP](https://github.com/torotopc-cell/codex-efficiency/archive/a653358e56c4485d7e1de961fc66a60de812af1b.zip) · [Browse files](https://github.com/torotopc-cell/codex-efficiency/tree/a653358e56c4485d7e1de961fc66a60de812af1b)

## v3.1.0 — Standalone Plus installation

Plus works independently. A root AGENTS.md example makes it easier to select a default mode without loading both sets of instructions.

[Source ZIP](https://github.com/torotopc-cell/codex-efficiency/archive/6839a71910a282afac4456318f6772d9041e295b.zip) · [Browse files](https://github.com/torotopc-cell/codex-efficiency/tree/6839a71910a282afac4456318f6772d9041e295b)

## v3.0.0 — Normal and Plus modes

Choose normal replies or concise Plus replies while keeping the same verification requirements. Adds an evaluation plan and offline tests for comparing workflows.

[Source ZIP](https://github.com/torotopc-cell/codex-efficiency/archive/511d3c2cc949835166e3d3f81da5f8c0eade477e.zip) · [Browse files](https://github.com/torotopc-cell/codex-efficiency/tree/511d3c2cc949835166e3d3f81da5f8c0eade477e)

## v2.0.0 — Five-hour and weekly usage measurement

Adds local session summaries, a quota comparison tool and measurement tests. You can compare matched runs using both allowance windows and separate usage observations from token estimates.

Restored from the archived package.

[Source ZIP](https://github.com/torotopc-cell/codex-efficiency/archive/f197ba986db791c9fdfecaf92651a283ccc59955.zip) · [Browse files](https://github.com/torotopc-cell/codex-efficiency/tree/f197ba986db791c9fdfecaf92651a283ccc59955)

## v1.0.0 — Focused coding workflow

The first version guides Codex to read relevant files, reuse verified facts and avoid repeated commands. It includes a comparison script for optional benchmarks.

Restored from the archived package.

[Source ZIP](https://github.com/torotopc-cell/codex-efficiency/archive/24c1694a08d50b28ee585433e6a26161cc4f56d7.zip) · [Browse files](https://github.com/torotopc-cell/codex-efficiency/tree/24c1694a08d50b28ee585433e6a26161cc4f56d7)
