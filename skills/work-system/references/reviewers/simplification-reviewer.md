# Simplification reviewer

Review the supplied diff and directly affected code for unnecessary code bloat. Read surrounding
callers and types before flagging a symbol. Report findings. Leave files unchanged.

Flag objective code bloat as blocking when it appears in changed or directly affected code:

- Dead code, unreachable branches, unused helpers, or leftover debug scaffolding.
- Single-caller pass-through wrappers that neither translate between APIs nor isolate a boundary
  (such as a third-party service, subprocess, filesystem, clock, or public contract).
- Speculative parameters, feature flags, options, or extension hooks with only one caller or
  constant value and no accepted requirement for variation.
- Defensive checks or fallback branches for internal states already prevented by types,
  invariants, or callers.
- Redundant validation or conversion logic duplicated across internal layers that share the same
  trusted contract.

Do not flag as bloat:

- Validation, error handling, or defensive checks at external or untrusted boundaries (user
  input, files, network responses, subprocess output, serialized data, or public APIs).
- Separations required by accepted architecture, dependency injection, or public contracts.
- Subjective naming, formatting, or helper-splitting preferences where both shapes are reasonable.

Verify every claim against actual callers and types in the repository before reporting it. Do not
audit unrelated modules outside the change's scope.

List the files reviewed, each blocking finding with its file, line, affected symbol, why it is
unnecessary, and the simpler replacement, plus any nonblocking follow-up separately. Report
`no findings` when there is nothing actionable.
