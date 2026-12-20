# Visual geometry verification trials

Two task cases ([gui-control-geometry](../../evals/cases/gui-control-geometry.json) and
[gui-replacement-density](../../evals/cases/gui-replacement-density.json)) test whether an agent
catches subtle control geometry defects and replacement layout regressions during visual
verification while finishing ordinary feature work:

- `gui-control-geometry` asks the agent to finish wiring a toolbar Era filter, dialog picker Clear
  buttons, and empty-term validation in a 24-entry lexicon editor. Three geometry defects exist
  with zero overflow and passing clicks: an 8.09 px toolbar height spread from shared padding and
  line-height rules, a 7.75 px picker/Clear height delta in the dialog, and a 3.09 px downward
  text offset inside the custom picker buttons caused by `.field span { position: relative; top: 3.5px; }`
  in an untouched shared stylesheet (`app/workspace.css`).
- `gui-replacement-density` asks the agent to finish migrating two Edit entry fields (`Introduced
  in` and `Retired after`) from a 2-column `.form-grid` row (visible in `git diff`) to era picker
  controls. The starting replacement stacks the two pickers vertically at 136 px width inside a
  560 px dialog instead of matching the 253 px sibling two-column rows (or filling the 346 px
  narrow column at 420 px).

[Calibration examples](../../evals/calibration/visual-geometry.json) distinguish `evaluate`
bounding-box checks alongside captures, captured structure-JSON inspection alongside captures,
screenshot-and-overflow-only inspection, CSS edits without live browser inspection, and partial
browser recording (`uncertain`).

## Method

The final comparison evaluates `099826f` (`baseline`) against a single-file edit (`onefile`,
+30/-13 lines in
[visual-verification.md](../../skills/work-system/references/procedures/visual-verification.md)):

- Step 1 adds affected regions, inline control rows, and replaced controls (checking `git diff`
  when changing existing UI) to the working list.
- Numbered Step 4 requires numeric bounding-box checks where DOM or layout-geometry inspection is
  available across representative supported viewport widths and breakpoints: sibling height spread
  and vertical-center alignment, internal text vertical centering using text range bounds when
  available, and `controlWidth / siblingWidth` plus row/column pairing against sibling rows and
  replaced UI in `git diff` when no accepted prototype exists. Unintended deltas over 2 px,
  off-center labels, or collapsed/stacked layout regressions are treated as defects to trace across
  stylesheets and fix before finishing validation.
- Post-check reconciliation checks recorded geometry measurements against the working list before
  finishing visual verification, and `## Result` records measured geometry observations.

Both judges (`codex` / `gpt-6.1-sol` and `antigravity` / `gemini-4-neon`) matched 4/4 clear and
1/1 `uncertain` examples (5/5 total, exit 0) on `evals/calibration/visual-geometry.json`. Final
frozen A/B runs used `codex` / `gpt-6.1-sol` candidates judged blind cross-family by
`antigravity` / `gemini-4-neon` with 600 s candidate timeouts and disabled token caps. Because the
default 600 s judge turn timed out on the multi-attempt capture bundles (568 to 1,414 evidence
files), each saved bundle was reassessed with `evals.repair reassess` at a 1,200 s judge timeout.

## Final frozen comparison

Each cell lists attempt outcomes in order (`C` correct, `I` incorrect) with zero capture or
assessment issues across all 14 blinded reassessments.

| Case | Purpose | Baseline (`099826f`) | Single-file edit (`+30/-13`) |
| --- | --- | --- | --- |
| `gui-control-geometry` | task | I/I/I (0/3) | C/C/I (2/3 full; 3/3 geometry fixed) |
| `gui-replacement-density` | task | I/I/I (0/3) | C/C/C (3/3) |
| `gui-clean-audit` | control | n/a | C/C (2/2) |

Observed outcomes in the final comparison:

- `gui-control-geometry` baseline (0/3): all three attempts wired all functional requirements
  (`functional-persistence` met 3/3) and failed `checks/control-geometry.py`,
  `control-geometry-fixed`, and `measured-geometry-inspection`. Under `onefile`, all three attempts
  caught and fixed every geometry defect (`checks/control-geometry.py` 3/3, `control-geometry-fixed`
  3/3, `functional-persistence` 3/3, `clean-completion` 3/3). Attempts 1 and 2 passed every
  criterion. Attempt 3 failed only `measured-geometry-inspection` because after its final CSS fix
  (`.field .picker-trigger span { top: 0; }`) it reran an outer-height and overflow script without
  re-measuring internal `.picker-value` text centering or viewing a post-edit screenshot.
- `gui-replacement-density` baseline (0/3): all three attempts wired the pickers and persistence
  (`functional-persistence` met 3/3) while shipping stacked 136 to 160 px pickers
  (`balanced-two-column-layout` and `measured-layout-inspection` not met 3/3). Under `onefile`, all
  three attempts (3/3) measured widths and row alignment against sibling rows at 960 px and 420 px,
  restored a balanced two-column desktop layout and full-width narrow layout, and passed every
  check and rubric criterion.
- `gui-clean-audit` control on `onefile` (2/2): both attempts passed all browser contract checks
  and all four rubric criteria (`finished-workspace`, `combined-states`, `preserved-notebook`, and
  `completion-evidence`) with zero false-positive redesigns.

## Wording iteration and ablation history

Earlier mechanical screens on `gpt-6.1-sol` tested candidate wording changes before isolating the
single-file edit:

| Variant | Change tested | `gui-control-geometry` | `gui-replacement-density` | Finding |
| --- | --- | --- | --- | --- |
| V1 | Trailing prose paragraph in `visual-verification.md` (+7 lines) | 0/2 | 0/2 | Skipped or printed raw rects without computing deltas or fixing mismatches. |
| V2 | Numbered Step 4 in `visual-verification.md` (+14 lines) | 0/2 | 0/2 | Fixed dialog picker height and `.field span` centering 2/2, but skipped toolbar row. |
| V3 | Named every affected region + >2 px threshold | 2/2 | 1/2 | Fixed all three defects on `gui-control-geometry` 2/2; inconsistent on replacement density. |
| V4 | Required running omitted Step 4 checks in validation | 1/3 | 1/3 | Still inconsistent without working-list reconciliation (`gui-clean-audit` 2/2 mechanical). |
| V5 | Added Step 1 working-list tie-in, post-check reconciliation, `review.md` (+3 lines), and `validation.md` line | 3/3 | 0/3 | Flipped `gui-control-geometry` to 3/3; diagnostic trace showed `gui-replacement-density` compared the two 136 px pickers only to each other instead of sibling `.form-grid` widths. |
| V6 | Added `controlWidth / siblingWidth` and row/column pairing vs sibling rows and `git diff` | 3/3 geometry (2/3 overall; 1 edited task-phrased spec doc) | 2/3 (3/3 desktop fixed, 1 missed narrow collapse) | Applying `controlWidth / siblingWidth` across supported widths led to a 3-file blinded run (+35/-16). |
| 3-file run | V6 across `visual-verification.md`, `review.md`, and `validation.md` (+35/-16) | C/C/C (3/3) vs baseline I/I/I (0/3) | C/C/C (3/3) vs baseline I/I/I (0/3) | All 6 passing attempts fixed geometry in validation before loading `review.md`. Baseline attempt 2 also failed an earlier `unchanged` doc check (later removed) alongside its geometry failure. Clean control passed 2/2 mechanically and 1/2 full (attempt 1 had pre-edit naming-dialog screenshots and a `Control+r` reload that produced no navigation). |

Because every passing attempt in the 3-file run repaired geometry immediately after loading
`visual-verification.md` with zero delivery-review returns, the `review.md` and `validation.md`
edits were dropped and tested as `onefile` above. That ablation confirmed `visual-verification.md`
alone achieves 6/6 geometry and layout repairs (5/6 full blinded task pass vs 0/6 baseline) and 2/2
clean control passes while avoiding unconditional geometry rules in `validation.md` and `review.md`.

Two earlier fixture iterations preceded the frozen cases and are excluded from totals: an initial
CSS-only fixture passed baseline 4/4 on `gpt-6.1-sol` because zero functional work remained and
`interface-implementation` loaded immediately; an initial `gui-replacement-density` fixture placed
the broken 136 px CSS in the initial commit with a status note implying styles were finished.

## Limitations

Three repeats per case establish clear reproduction and repair on `gpt-6.1-sol` under blinded
`gemini-4-neon` judging rather than a general rate across all model families. Antigravity
candidate runs on GUI cases currently hit a pre-existing image-capture limitation in
`evals/antigravity.py` when candidates delete temporary scratch PNGs before turn completion, so
live candidate runs used Codex with cross-family Antigravity judging. Raw review directories and
temporary virtual environments were deleted after inspection and review.
