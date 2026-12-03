# Planning document formats

## Specification

Use the parent issue body for the specification, linking applicable project agreements and
release plans rather than copying them:

```markdown
# <Outcome>

## Problem Statement

## Solution

## User Stories

1. As an <actor>, I want <behavior>, so that <benefit>.

## Implementation Decisions

## Testing Decisions

## Out of Scope

## Further Notes
```

Use the project glossary and respect applicable architecture decisions. Capture the accepted
behavior, supported uses, interfaces, schemas, interactions, and test interfaces, preferring the
highest stable test interface available. Avoid file-by-file instructions and fragile snippets;
include a concise state machine, schema, reducer, type definition, usage example, or function
declaration only when it states a decision more precisely than prose.

Under `Implementation Decisions`, keep agreed conclusions without copying linked rationale or
evidence, linking each feature's planning issue (for multi-feature efforts) and constraining
domain or architecture decisions. Record full agreed scope under `Solution`, exclusions under
`Out of Scope`, and order implementation via ticket dependencies.

## Implementation ticket

Decompose implementation into self-contained logical units sized for one fresh context with
observable deliverables, acceptance checks, and genuine dependencies (one feature may need
several tickets). Check existing ownership before opening a sub-issue; design questions and
refinements stay in the feature's planning issue:

```markdown
# <NN> <Ticket title>

**What to build:** <observable end-to-end behavior>

**Blocked by:** <ticket links or none>

- [ ] <acceptance criterion>
- [ ] <acceptance criterion>

## Accepted sources

## Continuation

- Pickup command: `python3 <skill-directory>/scripts/navigate.py adopt novel-work implementation --record <ticket-issue-url>`

## Completion evidence
```

Follow the work store's issue lifecycle. Link the specification and required decisions, research,
prototypes, or project docs under `Accepted sources`. Number in dependency order, pick next
tickets by satisfied dependencies rather than numbers, place shared types/schemas/interfaces in
an early foundation ticket, and serialize heavy overlapping edits with `Blocked by`. Keep each
ticket's live continuation notes (branch, PR, commits, next action) and completion evidence on
its own sub-issue.

Prefer vertical slices across all needed layers. For a mechanical change too large to keep tests
passing in one ticket, split into adding the new structure, moving callers, and removing the old
structure with explicit dependencies. Include file paths or code snippets only when an accepted
prototype requirement, usage example, type definition, or function declaration requires them;
link shared examples and declarations instead of copying them.
