# Review Procedure

Check validated work against the request and look for engineering problems. Keep review
independent and read-only. Do not implement changes or repeat validation during review.

## Establish the review scope

Give reviewers the complete work for the accepted outcome, including every change made for the
task. If the task scope cannot be identified, do not dispatch review.

Gather my request, acceptance checks, specification or ticket, agreed decisions and prototype
requirements, applicable project agreements and release plan, current verification evidence,
and affected public interfaces.

Give reviewers temporary evidence paths and keep the files until review is done. Include the
retention rules and explicit exceptions in each assignment. Do not require committed captures
or full run histories unless I explicitly requested them.

For the initial complete review, provide these sources without prior conclusions, suspected
defects, or unrelated project history. For a correction review, provide the admitted blocking
findings, the exact changes made to address them, and renewed verification evidence. Bound that
review strictly to those admitted findings, the correction changes, and conclusions those changes
could plausibly affect. Do not re-audit unchanged code or reopen settled parts of the initial
review.

## Dispatch independent review

Perform one complete review of the accepted outcome. Do not dispatch another complete review
merely because the first review found a blocker.

For the initial complete review, prefer separate fresh-context subagents for the intent and
engineering axes when available. One fresh reviewer may cover the intent and engineering axes
together only for a genuinely small, low-risk change when `intent` and `engineering` do not have
distinct pinned routes, and only if it reports each axis separately. Always assign the comment
axis to its own fresh-context subagent, and always assign the simplification axis to its own
fresh-context subagent whenever the change includes code or tests. Never combine the comment or
simplification axes with each other or with any other axis during an initial complete review.
When the navigator supplies an `Agent routing (review)` section, follow its rules for each axis
(using pinned profiles, exact-model dispatch, and usage-limit fallback warnings for configured
axes, and its `prefer_cross_family` guidance for unpinned axes). Otherwise, when the harness
provides another model family or provider, prefer it for independent review over the model family
that implemented the work; otherwise use a fresh-context subagent of the current provider. If
fresh contexts are unavailable, perform the reviews yourself and do not claim independent review.

For a correction review, run a single bounded pass covering only the axes relevant to the
correction: the axes that had admitted blockers (or, for a post-council bounded correction review
over council-driven changes, the intent axis plus the engineering axis when code or tests
changed), plus the comment axis only when the correction adds or edits comments, and the
simplification axis only when the correction introduces non-trivial new code. One fresh reviewer
may cover the relevant axes for a small correction if it reports each axis separately. Tell
correction reviewers to verify that the admitted blockers are resolved, check only for direct
regressions introduced by the correction, treat findings as blocking only when they break
accepted requirements, cause data loss or security risks, or introduce real regressions in
supported usage, and classify synthetic or exhaustive edge-case permutations of heuristic rules
not promised by accepted sources as nonblocking follow-ups.

Give every reviewer the files they may read and Git operations they may use. Reviewers must work
read-only: they must not edit or format files, stage or commit changes, alter repository
history, discard work, or use destructive commands. They may inspect existing evidence but must
not rerun validation checks or turn review into another validation pass.

- **Intent axis:** Compare the final change and demonstrated behavior with accepted intent. Look
  for missing or incorrect behavior, scope creep, visual or interaction mismatches, unproven
  acceptance checks, and unintended changes.
- **Engineering axis:** Compare the change with applicable engineering constraints. Inspect
  architecture and dependency boundaries, maintainability, types, error handling, security,
  focused test quality, and unnecessary complexity.
- **Comment axis:** Review comments using the [comment reviewer instructions](../reviewers/comment-reviewer.md).
  Include existing comments in the affected code, even when the diff leaves them unchanged.
- **Simplification axis:** Review changed and directly affected code for objective code bloat using
  the [simplification reviewer instructions](../reviewers/simplification-reviewer.md). Treat
  confirmed objective bloat as blocking.

For changes to a user interface, compare the inspected views, states, and conditions with the
agreed requirements and accepted prototypes. Trace the recorded actions and observations through
the affected tasks. Identify required states that the next action replaces before they are
observed, even when every supplied check passed.

Require each finding to identify the affected file and line when applicable, the violated source
or observable consequence, and its impact. Separate objective defects, judgment calls, and
missing evidence. Omit praise and implementation narration, and state `no findings` when an axis
is clean.

## Assess findings

Validate every proposed finding against the complete work and accepted sources before accepting
it. Reject unsupported findings and combine duplicates; reviewer agreement does not replace
direct evidence. Keep objective defects distinct from choices that require my judgment and from
evidence that is missing or stale.

Treat a finding as blocking only when all of these conditions hold:

- It identifies concrete evidence in the complete work.
- It contradicts accepted intent or an applicable repository constraint, or demonstrates a
  significant problem.
- It occurs through a use or environment supported by the accepted sources, unless it is a
  credible security or data-integrity risk.
- Correcting it belongs to the current accepted outcome rather than unrelated future work.

A concern that does not meet every condition must not fail the review. Reject speculative
hardening, stylistic preference, synthetic or exhaustive edge-case permutations of heuristic or
best-effort rules not promised by accepted sources, and misuse outside the supported boundary.
Record a concrete and useful concern as a nonblocking follow-up only when it would help future
work; do not add it to the active workflow without my acceptance.

Report a credible security or data-loss concern immediately even when its ownership lies outside
the accepted outcome. Treat uncertainty about which task covers a problem or which uses are
supported as a judgment for me rather than silently expanding the work.

Fix confirmed bugs that contradict the accepted requirements, including bugs outside
the current change.

Do not modify the work while reviewing it. An admitted blocking finding makes the review fail.
After fixing admitted blockers and re-validating, run a bounded correction review over the
admitted findings, the correction changes, and conclusions those changes could plausibly affect.
Admit a new blocker during correction review only when the correction caused it or invalidated a
conclusion within that boundary; do not admit unrelated defects outside the correction changes.

Do not enter an open-ended correction loop:

- If a correction review finds only mechanical cleanup (such as formatting, typos, lint fixes,
  comments, or type annotations) that does not change behavior, architecture, or public
  interfaces, apply the cleanup (using `--reason mechanical-cleanup` when moving from `delivery`
  to `implementation`), re-validate, and commit without another correction review.
- If the first bounded correction review still reports a blocker, evaluate whether the reviews are
  pushing pedantic or speculative changes instead of real defects before returning to
  `implementation` a second time; continue only for real defects within the correction boundary,
  followed by one more bounded correction review.
- Outside `--reason mechanical-cleanup`, a third return from `delivery` to `implementation` is
  reserved for a substantial redesign or real defect that materially changes agreed behavior,
  public interfaces, or architecture; otherwise stop and ask me about the remaining blocker,
  tradeoff, and options, or return to `planning` or `discovery` when the underlying requirement or
  boundary is ambiguous.
- The navigator prompts a pedantry check on a second review return, gives a strong warning to stop
  and ask on a third return, and blocks a fourth return without my explicit authorization
  (`--allow-review-return`).

## Result

Return concise findings for the owning record. Do not retain reviewer transcripts, evidence
manifests, or elaborate review records. The parent agent deletes temporary captures after
required review and before committing.

Include the reviewed outcome, the axes reviewed, whether each review was independent, and a pass
or fail for each axis. Include each blocking finding with its evidence, impact, and
classification, plus any unresolved judgment. List nonblocking follow-ups separately and state
that they do not fail review. State `no blocking findings` for a passing axis and `no findings`
when the axis has no reportable observation.
