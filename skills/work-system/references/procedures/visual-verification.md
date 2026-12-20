# Visual Verification Procedure

Inspect GUI and rendered visual changes directly in the running interface. Structural and visual
inspection are both required. Automated assertions, unattended scripts, and generated files do
not replace direct operation and inspection.

## Select and inspect visual states

Use the rendered interface. Perform the exact triggering action on the exact target and observe
the resulting interface state. Capture and inspect screenshots of each relevant visual state.
Also inspect the available DOM, accessibility tree, or component hierarchy for identity, state,
semantics, and layout relationships.

1. Read the agreed requirements, accepted prototypes, and affected interface code (including
   `git diff` when changing existing UI). Make a working list of every affected region, inline
   control row, replaced control, and display change caused by each affected control, including
   changes while editing input. Use that list to check each affected requirement. Identify what
   must remain visible and usable, and which positions, widths, or heights must stay consistent.
   Include controls that reveal additional content or change what is displayed.
2. In each affected part of the interface, use realistic content that exercises its wrapping,
   scrolling, and formatting. Vary text length, item count, and content structure where supported.
   Keep that content in place through interactions that hide or restore it. Combine content and
   display conditions when they can affect one another.
3. Follow each affected task through success, failure, and recovery where supported. Inspect
   feedback when it appears, changes, and clears, including while editing input before submitting
   again. Inspect content when it becomes empty or returns.
   Observe each change before taking the next action. In automated flows, capture or query the
   rendered interface after each action that changes content, feedback, or layout. Inspect those
   observations, including the changed content and surrounding layout.
4. Where DOM or layout-geometry inspection is available, compute numeric bounding-box checks for
   every affected region, inline control row, and replaced control on the working list at
   representative supported viewport widths and breakpoints rather than eyeballing screenshots or
   skimming raw rects:
   - Sibling height spread (`max - min`) and vertical-center alignment across inline controls in
     a row (inputs, selects, triggers, and adjacent buttons).
   - Vertical centering of rendered text or labels inside custom or styled controls (using text
     range bounds when available), plus overflow and clipping.
   - For added or replaced controls without an accepted prototype, `controlWidth / siblingWidth`
     and row/column pairing against sibling rows and replaced UI in `git diff` at those widths
     (flagging extra stacked rows, narrowed widths, or dead horizontal space).
   Run these checks in validation if earlier checks omitted them. Treat unintended deltas over
   2 px, off-center control labels, or collapsed/stacked layout regressions as defects: trace
   computed styles across stylesheets and return to implementation to fix them before finishing
   validation.
5. After repairs, repeat the checks those repairs could affect.

After the checks pass, compare the working list with the recorded actions, geometry measurements,
and observations, step by step. Inspect any required state replaced before observation and run
any missing geometry check before finishing visual verification.

Exercise themes, display sizes, intermediate states, and data conditions that can affect the
change. Check that the affected tasks work from start to finish, including correcting errors and
trying again. Inspect alignment, hierarchy, contrast, wrapping, overflow, clipping, gaps, and
style leakage. When an accepted prototype exists, open both it and the finished interface in a
browser, replay its recorded flows, and compare the result with the prototype and its agreed
requirements.

## Result

Record the inspected flows, visual, structural, and measured geometry observations (checked
rows/controls and computed deltas), conditions exercised, and any visual defects or missing
observations in the validation evidence. Delete temporary captures after inspection and required
review, before committing, unless I explicitly asked to keep them.
