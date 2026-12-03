# Implementation State

Build the agreed behavior, tests, and refactoring needed to keep affected code maintainable. Use
earlier states for requirement changes and validation for completion checks.

## Understand the change

Start from agreed requirements, acceptance checks, supporting documents or prototypes, and the
affected code and interfaces. If a check, source, or architecture constraint is missing,
contradictory, or impossible, report it and return to the first state that can settle it without
guessing intent or expanding scope.

Refactor across files, layers, and interfaces when it improves code involved in this change or
directly connected code blocking a clean implementation. Do not keep awkward structure merely to
shrink the diff, and do not hunt unrelated code or start separate refactoring without direction.
Preserve unrelated behavior and keep affected tests passing.

Investigate repeated special cases, callers reproducing another component's internal steps, or
repeated casts and disabled type checks. If agreed types or responsibility boundaries cause the
problem, return to planning and use the architecture procedure; keep design-preserving choices
in implementation.

## Build the change

Use the testing procedure when changing behavior, refactoring, or adding or changing tests.

- Subtract dead weight in involved and directly connected code before adding structure: delete
  dead branches, collapse single-caller pass-through wrappers without a boundary role, and drop
  redundant internal checks already guaranteed by types or callers without hunting unrelated
  modules.
- Remove duplication, misleading abstractions, obsolete interfaces, and unnecessary complexity
  in involved code; improve responsibility boundaries and dependencies.
- Separate domain and application logic from GUI rendering and interaction via explicit
  interfaces and data where practical.
- Inject varying dependencies (services, storage, time) instead of hiding them in globals,
  service locators, or domain constructors.
- Use precise types and explicit states; never weaken types merely to compile.
- Handle errors where useful context can be added. Keep validation and error handling at
  external or untrusted boundaries (user input, files, network, subprocesses, public APIs),
  preserving underlying causes for diagnosis without exposing internals to users.
- Reuse suitable dependencies when a library removes substantial custom code and fits the stack;
  do not rebuild existing libraries or add broad frameworks for narrow needs.
- Add abstractions only for required behavior or existing variation, not hypothetical extension
  points, speculative flags, or impossible internal states.
- When removing something, delete its deprecated paths, aliases, compatibility code, and
  duplicate implementations unless explicitly required.

Connect every layer required for the user-visible result; an internal helper alone does not
satisfy a feature acceptance check. Load specialist procedures when their cues apply and include
their results. Implementation tests support development; validation still checks the final
result.

## Continue

Before moving to validation, inspect your diff to remove leftover scaffolding, unused helpers,
single-caller pass-through wrappers, speculative options, and redundant internal checks. Move to
validation when the agreed behavior works across all affected layers, focused and affected tests
pass, and no known defect or unresolved product or architecture decision remains. Return
misunderstood requirements or missing decisions to the first state that can settle them, keeping
still-valid work.
