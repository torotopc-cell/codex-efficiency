# Repeated work and revisions

Use the relevant section only. Prefer existing tools, records and formats. Simple questions and one-off edits need no setup.

## Continue an unfinished task

- Recover the last accepted result, latest correction and remaining acceptance checks. Use the actual files, version, dirty changes and live job state. If a render, build or upload may still be running, check its outcome before starting another. Never infer completion from an old note.
- For a long interruption or requested handoff, update the existing project note when appropriate. Keep the goal, accepted decisions, changed inputs, evidence locations and next unresolved step together. Avoid copying chat history, credentials or logs into a project.
- Treat a new requirement, modified dependency, changed host, expired source or stale artifact as a reason to revisit the affected conclusions. When impact is unclear, widen verification. Preserve user edits and independent review. An unresolved prerequisite blocks only the steps that depend on it.

## Writing, research and references

- Preserve the user's language, names, tone, constraints and requested output form. For a revision, carry accepted details forward and check the whole result for contradictions. Supply the complete revised artifact when requested. A request for a prompt should produce a usable prompt. A request to build should produce and verify the build.
- For comparisons, use the same criteria for all candidates. For technical choices, start with audience, devices, distribution, existing tools and important trade-offs. Explain which constraint drives the recommendation.
- Reuse a source for the claims it supports. Check dates, versions and conflicts with primary sources. When a screenshot, file or recording matters, inspect the supplied material at the required fidelity. Track page or time ranges where useful. Distinguish visible values, spoken claims and estimates. A transcript or sample cannot establish full visual coverage.
- For tables and documents, map requested edits to source rows or sections. Preserve formulas, units and structure. Recompute affected totals and inspect the final exported layout as appropriate.

## Builds and playtests

- Use the project's pinned environment. Check an uncertain prerequisite once before a long run. After an editor license, lock, network or toolchain failure, isolate the cause, continue independent work and retry when evidence changes. Preserve raw exit codes, logs, warnings and per-test outcomes.
- For Unity, use the matching editor and packages. Separate Edit Mode, Play Mode and player tests. When supported use a fresh `-testResults` file for each run. For Unreal, batch compatible automation cases with a fresh `-ReportExportPath`. Only resume an unchanged interrupted run and account for in-progress failures. Compare planned IDs with the current report, including skipped or missing tests. Keep required device, gameplay and packaged-build checks.
- For Java mods, confirm the game version, loader, mappings, JDK and Gradle wrapper together. Reuse normal incremental tasks when valid. Avoid habitually cleaning between edits. Check resources, mod metadata, final JAR contents and relevant client and dedicated-server startup. Preserve side boundaries and required multiplayer coverage.
- Keep one integration owner. Give workers independent scopes, the relevant contracts and expected checks. Give an independent reviewer the actual deliverable and rubric. Consolidate findings once. Avoid resending full logs or asking each worker to repeat setup.

## Motion graphics and video

- Keep editable scenes, clip timing, audio cues and export settings. Use stable shot and frame IDs with revision-specific paths. Identify which assets, tracks, transitions, simulations and downstream composites depend on an edit. Regenerate the full affected range, including temporal effects and preroll. Render the complete sequence when dependencies are uncertain.
- Review changed shots, boundaries, text readability, movement and audio sync in real playback. Check each final output independently. With an existing FFmpeg installation, inspect local export metadata in one pass per file using `ffprobe -v error -show_entries stream=index,codec_type,codec_name,width,height,avg_frame_rate,duration,sample_rate,channels:format=duration -of json FILE`. Inspect timing or decode frames when necessary. Metadata alone cannot prove cadence, sync, successful decoding or artistic quality.

[Unity tests](https://docs.unity3d.com/Packages/com.unity.test-framework@1.4/manual/reference-command-line.html) · [Unreal automation](https://dev.epicgames.com/documentation/en-us/unreal-engine/run-automation-tests-in-unreal-engine) · [Gradle incremental builds](https://docs.gradle.org/current/userguide/incremental_build.html) · [ffprobe](https://ffmpeg.org/ffprobe.html)
