# Code investigation procedure

Separate how existing code works now from why it was built that way. Keep investigation
read-only and return grounded findings to the active state.

## Establish current behavior ("how it works")

- Trace the current code, configuration, tests, and observable runtime behavior directly.
- Follow execution paths, data flow, and state transitions from entry points to outputs.
- Do not rely on design docs, ADRs, comments, or old commits as proof of current behavior
  without checking the current implementation.

## Establish rationale ("why it is this way")

- Check decision and history sources for intent and constraints: `git log -S`, `git log -L`,
  `git blame`, commit messages, pull requests, issues, ADRs, design docs, and work records.
- Do not infer intent from the current code and present it as recorded rationale.
- When history and documentation do not record why a behavior or constraint exists, state
  explicitly that the rationale is unrecorded and label any hypothesis as an inference.

## Handle drift and surprising safeguards

- When current code disagrees with documentation or commit history, report both clearly:
  current code and runtime behavior establish what happens today, while documentation and
  history establish prior intent.
- Before proposing or making changes that alter or remove an unusual guard, limit, fallback,
  or workaround, inspect its history and decision records first rather than assuming it is
  accidental.
- During planning, tweak, or fix work, clarify whether the code drifted from an active
  requirement or the record is stale, and treat unrecorded rationale for surprising behavior
  as an open decision rather than guessing.

## Result

Return file paths and line numbers for current behavior, commit hashes or document links for
recorded rationale, any drift between records and code, any unrecorded rationale, and any
decisions that need my input.
