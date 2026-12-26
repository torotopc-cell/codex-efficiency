# Visual and integration QA

## Compare captures across revisions

When a render overwrites a familiar path, file names and timestamps alone are unreliable. For large batches, use stable relative capture names such as `phone/menu.png` tied to the same state, camera and viewport. Preserve originals by revision. Prefer an existing harness list of expected files, one relative name per line. Record the first batch before regenerating anything.

```text
python scripts/visual_evidence.py --root revision1 --list shots.txt --report-new first.json
python scripts/visual_evidence.py --root revision2 --list shots.txt --previous first.json --report-new second.json
```

Or supply relative paths directly instead of `--list shots.txt`. Reports contain selected names and SHA-256 digests. Keep them private and local. No directory scan. The comparison prints changed, added and omitted names plus unchanged counts. Exit 1 flags omitted names, 2 signals an error such as a missing requested file, invalid baseline or occupied destination. A change alone is informational. Investigate omitted or missing states. Verify that every expected capture was freshly produced. A byte match cannot rule out a stale capture, prove behavior or replace independent and final review.

Preserve the complete acceptance matrix (devices, control modes, fresh save, reload, respawn, progression, camera, animation, visual polish). Reduce model-mediated setup and repeated checks, not coverage. Do not build a test framework for a one-off check.

1. For a controllable local Studio/Unreal test, reuse the existing harness and batch compatible deterministic assertions in one engine session, with named states, per-check results and exact failures stored locally. Capture screenshots/recordings at all required meaningful states. Avoid repeated agent polling of unchanged status or emitting one tool response per frame. Use a supported blocking/wait operation or existing completion signal if available; do not assume bridge methods. Stop and diagnose a failing boundary before a long automated traversal when continuation is invalid. Keep isolated sessions for tests that require reset or fresh state.
2. Before expensive visual feedback, check known measurable defects locally: missing controls, required visibility, containment, selected forbidden overlaps, text fit, action binding after respawn, progression counters, input mode, camera and motion assertions where possible. Use actual client state, not assumptions from source. For Roblox, read settled GuiObject AbsolutePosition/AbsoluteSize, effective Visible (including ancestor visibility and ScreenGui.Enabled), AbsoluteRotation and TextFits (where supported). Obtain safe-area/viewport rect in the same coordinate system as the selected elements. Treat rotation, unknown coordinates, clipping, nonrectangular UI, world-space UI and scrolling separately. Use the actual target projection for an explicit HUD-vs-world-target test only when the projected bounds/visibility are valid. Use existing assertions directly or the optional local contract checker described below. An unverified result is not a pass.
3. Review actual rendered output for every required artistic/functional state and device; do not auto-approve from metrics. Group previews only when each is readable at the needed resolution; inspect individual originals at full size for fine text, artifacts, interaction targets, materials or uncertain composition. Keep all required playback and visual review. Never replace a meaningful separate state by another screenshot merely because the files look alike. If the same captured image was already reviewed at the required fidelity and for the same unchanged state, camera, requirements and dependencies, don't ask the model to view it again for the same question. Optional visual_evidence.py flags exact byte duplicates among explicitly selected local files; it never judges similarity or authorizes omission.
4. For a repeatable defect, fix the affected source, regenerate only affected outputs with known dependencies, and run affected tests plus the full required final suite. Retain the original evidence with state, revision, viewport/input mode, build and test provenance. Reuse earlier results only when their actual dependencies and required verification context are unchanged; uncertain or changed inputs require verification. A final integrated game must still be played/tested.
5. Keep Extra High/selected model and effort unchanged. Avoid asking several agents to re-read the same trace or inspect identical images. Give a necessary independent evaluator the actual deliverable, rubric and evidence, not just another agent's approval. No automatic extra review cycle. Keep concise tool output, exact raw logs and artifacts local and accessible.

## Optional layout contract
Use existing project assertions if available. For several settled snapshots on disk, an explicit fixture can be checked in one invocation: `python <skill>/scripts/layout_audit.py PHONE.json TABLET.json DESKTOP.json`. No dependencies. JSON shape:
```json
{"viewport":[0,0,800,600],"elements":{"action":{"rect":[620,480,120,60],"visible":true,"axis_aligned":true,"text_fits":true},"target":{"rect":[300,200,80,80],"visible":true,"axis_aligned":true}},"checks":[{"kind":"viewport","ids":["action"]},{"kind":"text_fits","ids":["action"]},{"kind":"disjoint","ids":["action","target"]}]}
```
All rects are [left,top,width,height] in one verified screen coordinate system. Author checks from actual UI intent, not arbitrary all-pairs overlap. For `inside` put child first, parent second; `viewport`, `visible`, `text_fits` accept one ID. `axis_aligned` must be explicitly true for geometry checks. All checks require selected elements to be effectively visible. Missing/unknown state is unverified. Intentional overlaps need no disjoint check; do not silently loosen criteria to pass. Exit 1 means failure or unknown, 2 invalid evidence. Output uses zero-based check index; keep original snapshots for diagnosis. Snapshot extraction is project/engine-specific; this tool does not connect to Studio or capture images. It cannot validate z-order, alpha, actual hit-testing, clipping masks or aesthetics. Use the normal engine and visual checks for those.

Roblox APIs: https://create.roblox.com/docs/reference/engine/classes/GuiBase2d and https://create.roblox.com/docs/reference/engine/classes/TextLabel . Verify actual client context and current APIs as needed.

## 3.10 client snapshot collection
When an existing local client test can use a temporary ModuleScript, load scripts/studio_probe.luau through that test environment. Call its returned function after layout settles. Example using project-provided variables and the same contract format as above:

```lua
local snapshot = probe({{"action", actionButton}, {"menu", menuPanel}}, safeRect, {
    {kind="viewport", ids={"action"}},
    {kind="text_fits", ids={"action"}},
    {kind="disjoint", ids={"action","menu"}}
})
```

Only assert disjointness when both should be visible and separate. Supply live PlayerGui descendants, a verified same-space safeRect and named checks. Use the existing test output route to serialize the snapshot as JSON for layout_audit.py. No bridge or file write is installed. If no compatible harness exists, use native assertions. Keep the helper out of shipped code. The probe reads visibility flags through ScreenGui and text fit for TextLabel/TextButton. Confirm the correct active PlayerGui yourself. Check clipping, opacity, occlusion, animated transitions, projected world targets and input behavior separately.

## 3.10 repeated captures
For trusted static 8-bit RGB/RGBA PNG pairs with existing Pillow, use `python scripts/pixel_changes.py --pair BEFORE.png AFTER.png` (repeat --pair per aligned comparison). It checks every channel, reports changed pixel counts and [left,top,right-exclusive,bottom-exclusive] bounds. Use the bounds to locate changes in original captures. No threshold, resize or modification. Exit 2 or review means use normal visual review. Only reuse a previous inspection of identical pixels for the same unchanged question and context. Different states, required final reviews and behavior checks still need their own verification. Avoid comparing unrelated frames or moving cameras.
