# Review Procedure

Check validated work against the request and engineering standards. Keep review independent and
read-only; never edit files or repeat validation during review.

## Establish the review scope

Give reviewers the complete work for the accepted outcome, including every change for this task.
Do not dispatch review if task scope cannot be identified.

Gather my request, acceptance checks, specification or ticket, agreed decisions and prototype
requirements, project agreements and release plan, current verification evidence, and affected
public interfaces. Share temporary evidence paths and keep them until review finishes; include
the skill's evidence-retention rules and any explicit exceptions without requiring committed
captures.

For an initial complete review, provide these sources without prior conclusions, suspected
defects, or unrelated project history. For a correction review, provide the admitted blocking
findings, exact correction changes, and renewed evidence, bounding review strictly to those
admitted findings, the correction changes, and conclusions those changes could plausibly affect.
Do not re-audit unchanged code or reopen settled parts of the initial review.

## Dispatch independent review

Run one complete review of the accepted outcome; do not dispatch another complete review merely
because the first found a blocker.

For an initial complete review, prefer separate fresh-context subagents for the intent and
engineering axes when available. One fresh reviewer may cover the intent and engineering axes
together only for a genuinely small, low-risk change when `intent` and `engineering` do not have
distinct pinned routes, and only if it reports each axis separately. Always assign the comment
axis to its own fresh-context subagent, and always assign the simplification axis to its own
fresh-context subagent whenever the change includes code or tests. Never combine the comment or
simplification axes with each other or with any other axis during an initial complete review.
Follow any `Agent routing (review)` section supplied by the navigator (pinned profiles,
exact-model dispatch, usage-limit fallback warnings, and `prefer_cross_family` for unpinned
axes); otherwise prefer another model family or provider when available, or a fresh-context
subagent of the current provider. If fresh contexts are unavailable, review yourself without
claiming independent review.

For a correction review, run one bounded pass covering only relevant axes: axes with admitted
blockers (or, after council-driven changes, intent plus engineering when code or tests changed),
comment only when comments were added or edited, and simplification only when non-trivial new
code was introduced. One fresh reviewer may cover relevant axes for a small correction if it
reports each axis separately. Instruct correction reviewers to verify admitted blockers are
resolved, check only for direct regressions from the correction, treat findings as blocking only
for broken accepted requirements, data loss or security risks, or real regressions in supported
usage, and classify synthetic or exhaustive edge-case permutations of heuristic rules not
promised by accepted sources as nonblocking follow-ups.

Tell every reviewer which files they may read and which Git operations they may use. Reviewers
must work read-only: no editing or formatting files, staging or committing, altering history,
discarding work, or destructive commands. They may inspect existing evidence but must not rerun
validation.

- **Intent axis:** Compare the final change and demonstrated behavior against accepted intent
  for missing or wrong behavior, scope creep, visual or interaction mismatches, unproven
  acceptance checks, and unintended changes.
- **Engineering axis:** Check architecture and dependency boundaries, maintainability, types,
  error handling, security, focused test quality, and unnecessary complexity against applicable
  constraints. Flag tests that merely copy configuration defaults, implementation, or wording
  without an independent requirement.
- **Comment axis:** Follow [comment reviewer instructions](../reviewers/comment-reviewer.md),
  including existing comments in affected code even when unchanged by the diff.
- **Simplification axis:** Follow [simplification reviewer instructions](../reviewers/simplification-reviewer.md)
  on changed and directly affected code; treat confirmed objective code bloat as blocking.

For UI changes, compare inspected views, states, and conditions against agreed requirements and
prototypes. Trace recorded actions and observations through affected tasks and flag required
states replaced by the next action before observation, even when checks passed.

Require each finding to give file and line when applicable, the violated source or observable
consequence, and impact. Separate objective defects, judgment calls, and missing evidence; omit
praise and implementation narration; state `no findings` when an axis is clean.

## Assess findings

Verify every proposed finding against the complete work and accepted sources. Reject unsupported
findings and combine duplicates (reviewer agreement does not replace direct evidence). Keep
objective defects, judgment calls needing my input, and missing or stale evidence distinct.

A finding is blocking only when all four conditions hold:

- It cites concrete evidence in the complete work.
- It contradicts accepted intent or an applicable repository constraint, or demonstrates a
  significant problem.
- It occurs under a use or environment supported by accepted sources, unless it is a credible
  security or data-integrity risk.
- Fixing it belongs to the current accepted outcome rather than unrelated future work.

Any concern missing a condition must not fail review. Reject speculative hardening, stylistic
preference, synthetic or exhaustive edge-case permutations of heuristic or best-effort rules not
promised by accepted sources, and misuse outside the supported boundary. Record concrete, useful
nonblocking follow-ups separately without adding them to the active workflow unless I accept
them.

Report a credible security or data-loss concern immediately even when its ownership lies outside
the accepted outcome. Treat uncertainty over task ownership or supported uses as a judgment for
me rather than silently expanding scope. Fix confirmed bugs that contradict accepted
requirements, even outside the current change.

Never modify the work while reviewing. An admitted blocker fails review. After fixing admitted
blockers and re-validating, run a bounded correction review over the admitted findings,
correction changes, and conclusions they could plausibly affect. Admit a new blocker there only
if the correction caused it or invalidated a conclusion within that boundary; never admit
unrelated defects outside the correction changes.

Do not enter an open-ended correction loop:

- If a correction review finds only mechanical cleanup (formatting, typos, lint, comments, or
  type annotations) without changing behavior, architecture, or public interfaces, apply it via
  `--reason mechanical-cleanup`, re-validate, and commit without another correction review.
- If the first bounded correction review still reports a blocker, evaluate whether reviews are
  pushing pedantic or speculative changes rather than real defects before returning to
  `implementation` a second time; continue only for real defects within the correction boundary,
  followed by one more bounded correction review.
- Outside `--reason mechanical-cleanup`, a third return from `delivery` to `implementation` is
  reserved for a substantial redesign or real defect materially changing agreed behavior, public
  interfaces, or architecture; otherwise stop and ask me about the blocker, tradeoff, and
  options, or return to `planning` or `discovery` when requirements or boundaries are ambiguous.
- The navigator prompts a pedantry check on return 2, gives a strong stop-and-ask warning on
  return 3, and blocks return 4 without explicit authorization (`--allow-review-return`).

## Result

Return concise findings for the owning record without keeping reviewer transcripts, evidence
manifests, or elaborate review records; the parent agent deletes temporary captures after
required review and before committing. Report the reviewed outcome, axes reviewed, independence
per axis, pass or fail per axis, each blocking finding (evidence, impact, classification),
unresolved judgments, and nonblocking follow-ups (noting they do not fail review). State
`no blocking findings` for a passing axis and `no findings` when clean.
