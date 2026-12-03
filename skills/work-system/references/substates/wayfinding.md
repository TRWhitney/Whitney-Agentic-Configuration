# Wayfinding substate

Turn a broad or unclear request into agreed requirements using a decision map. Plan decisions
here, never production code. Use the displayed format for the map and feature tickets.

Before asking the first question, create any missing map and planning record, reusing existing
records. Route project-wide questions to `docs/project.md`, release questions to the release
plan, and feature questions to the existing feature planning ticket. Link the map and those
records from the work record.

## Define the goal

Describe the finished result in one or two sentences, agree on full scope and acceptance checks,
put exclusions under `Out of scope`, and keep unclear topics under `Not yet specified` until
their design impact is settled. Group questions by feature under planning's
one-ticket-per-feature rule, identify how to answer open questions and what blocks them, and
avoid speculative questions.

## Continue after each answer or correction

Pick precise, unanswered, unblocked questions that block specifying or building the agreed scope
(which may be sections of one document or design issue). Claim a feature ticket before working
on it. Start each final reply with:

`Planning: <n> decided, <n> ready, unspecified: <topics or none>`

List the map's `Not yet specified` topics after `unspecified`. Build every final reply (including
factual answers) with the displayed `reply` command and send its output unchanged. Use `--recap`
only when I explicitly request a summary without a new answer or correction (no new question
needed); otherwise ask the next unresolved question in the same reply, including after
compaction, and keep asking unless I postpone the discussion.

Name the current decision and what it blocks, give relevant facts and option consequences,
recommend an answer with its reason, and ask one main question. Group questions that share facts
and are clearer answered together; do not split them or create separate records for separate
questions. Do not paste the map, recap everything after each answer, or estimate percentages or
fixed question counts (give a larger update only when the goal or remaining work shifts
significantly).

Use research for factual questions and prototypes when trying something helps decide; a `task`
answers a question and is never production implementation. Apply project conventions and
delegated judgment for reversible details within agreed behavior, recording them in the existing
planning record without a separate approval ticket. Leave judgment calls to me, and work on
another unblocked decision while research runs.

## Update the map and tickets

After each answer or correction, update requirements and supporting sources in the linked
document or feature ticket. Before replying, verify the map lists only unanswered questions as
open, the progress line matches the map, and the reply asks the next ready question. Keep a
ticket open while any blocking question remains; once settled, mark it resolved, update its
tracker issue state, and link the conclusion from the map.

Reassess next decisions and unspecified topics, adding new blocking questions to the existing
linked record. Before handoff, consolidate redundant records under planning's rules and update
map links and blockers. Link research, agreed prototypes, and domain docs instead of copying
them.

Keep the map an index: feature planning records requirements, implementation tickets describe
build work. Finish when full agreed scope is clear and all blocking decisions are settled so a
fresh context can write specifications and tickets without guessing my intent. Deferred choices
must not affect acceptance checks or be reported resolved.

## Result

Report the goal, agreed scope, links to agreed requirements, exclusions, deferred work, and any
remaining unspecified topics or ready decisions (or confirm none remain). Leave wayfinding when
finished or cancelled (research, prototypes, and record updates return here). Leaving returns to
planning, where specification and ticketing still finish before implementation.
