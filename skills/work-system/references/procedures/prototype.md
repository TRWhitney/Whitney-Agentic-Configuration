# Prototype Procedure

Build a runnable prototype so I can operate and evaluate proposed behavior to settle one open
decision. An agreed prototype defines production requirements, not production code.

## Define the question

State the single answerable question, alternatives to compare, and observations needed to
decide. Pick the simplest runnable form showing the behavior or constraint; do not prototype a
broad, unanswerable topic.

For visual decisions, compare distinct layouts, hierarchies, or main interactions rather than
cosmetic variants, including enough interaction to exercise the flow (or a built-in switcher
between variants or states when there is no product interaction). Static mockups, screenshots,
videos, and descriptions can support comparison but cannot replace a runnable prototype.

## Build and try it

- Reuse the project's stack, components, and tools when helpful, adding only minimal setup and
  keeping shared dependencies and tools in normal project locations.
- Share code across prototypes for already-accepted behavior, styles, and appearance, marking
  what production must match.
- Label prototype behavior and sample data as non-production, isolating them via a separate
  route, module, fixture, query parameter, or feature flag in normal Git history.
- Build only what affects the decision; skip production hardening, storage, compatibility, and
  surrounding features unless needed.
- Exercise relevant interactions, states, themes, and display sizes yourself. Do not add
  production regression tests or count prototype checks as production testing or validation.
- Launch every alternative and walk each task end-to-end, including cancellation and error cases,
  before presenting. For visual prototypes, inspect rendered images and structure across
  layout-affecting content variations and display sizes, include normal, empty, error, and
  unavailable states, and check keyboard focus. Provide complete run instructions and
  non-sensitive sample data so I can try it without rebuilding the environment or code.
- Include an in-prototype prompt stating what is under review, concrete steps to try, and what
  to look for.
- Add adjustment controls, stable labels, or preference export only when helpful for comparison,
  limited to the question and named identically in prototype and notes.
- Provide stable region and control names for discussion (prefer a prototype-only hover and
  keyboard-focus toggle that does not alter layout or behavior) and reuse those names in
  recorded feedback.
- Iterate on my feedback until we agree or conclude inconclusive. If feedback reports a missing
  effect, inspect the running prototype and code before editing, state the expected change,
  diagnose why the last attempt missed it, and apply the smallest supported fix. After two
  failed attempts at the same effect, diagnose both the cause and the process gap before trying
  again.

State whether results support an alternative, reject it, or are inconclusive; never turn an
inconclusive result into an agreed decision.

## Record the decision and save the source

Treat an agreed prototype as a requirement for production work. Before recording acceptance,
present what production must match and what it may change:

- Required: behavior, hierarchy, relationships, interactions, states, responsive layout, themes,
  and intentional exclusions.
- Flexible: placeholder content, sample data, implementation choices, and allowed variations.

Show me this interpretation and obtain my explicit confirmation before recording acceptance.
Wait for that confirmation rather than recording acceptance in the same turn. Once confirmed,
record the flows, states, actions, target elements, and results used to accept it, finish
inspection and any required review, and keep rejected alternatives available and marked
rejected before replying.

Save notes in existing prototype docs or `docs/prototypes/<prototype-slug>.md` with agreed
requirements, preferences, findings, complete run instructions, and links to the isolated
runnable source. Keep useful comparisons and rejection reasons in those notes, and apply the
skill's evidence-retention rules to delete temporary captures and disposable outputs before
committing. Production work still requires its own tests, error handling, and validation.

## Result

Report the question, decision or inconclusive outcome, agreed requirements, direct observations,
links to saved files, limitations, and remaining uncertainty.
