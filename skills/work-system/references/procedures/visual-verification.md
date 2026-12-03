# Visual Verification Procedure

Inspect GUI and rendered visual changes directly in the running interface. Structural and visual
inspection are both required. Automated assertions, unattended scripts, and generated files do
not replace direct operation and inspection.

## Select and inspect visual states

Use the rendered interface. Perform the exact triggering action on the exact target and observe
the resulting interface state. Capture and inspect screenshots of each relevant visual state.
Also inspect the available DOM, accessibility tree, or component hierarchy for identity, state,
semantics, and layout relationships.

1. Read the agreed requirements, accepted prototypes, and affected interface code. Make a
   working list of the display changes caused by each affected control, including changes while
   editing input. Use that list to check each affected requirement. Identify what must remain
   visible and usable, and which positions or sizes must stay unchanged. Include controls that
   reveal additional content or change what is displayed.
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
4. After repairs, repeat the checks those repairs could affect.

After the checks pass, compare the working list with the recorded actions and observations,
step by step. Inspect any required state that the next action replaced before it was observed.
Complete those inspections before finishing visual verification.

Exercise themes, display sizes, intermediate states, and data conditions that can affect the
change. Check that the affected tasks work from start to finish, including correcting errors and
trying again. Inspect alignment, hierarchy, contrast, wrapping, overflow, clipping, gaps, and
style leakage. When an accepted prototype exists, open both it and the finished interface in a
browser, replay its recorded flows, and compare the result with the prototype and its agreed
requirements.

## Result

Record the inspected flows, visual and structural observations, conditions exercised, and any
visual defects or missing observations in the validation evidence. Delete temporary captures
after inspection and required review, before committing, unless I explicitly asked to keep them.
