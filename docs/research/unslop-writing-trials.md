# Unslop writing trials

Six new writing cases and controls pass all eighteen repository-version attempts. Existing evals
still expose failures. No accepted skill prose changed.

The [PR follow-up](pr-verification-limits-trials.md) records six correct final PR attempts after
targeted wording trials. The no-impact rename is accepted without a separate documentation
explanation; its earlier negative judgment below is preserved.

## Method

Sources start at `8373b87`: accepted unslop versus Poteto `18e0e90`, with no other instruction
differences. Tasks, settings and private criteria were fixed within comparisons. Candidates and
a separate blinded judge used gpt-6.1-sol, 1800/1200-second allowances and disabled token guards.
The same-family limitation remains. All 298 candidate assessments completed. Complete outputs,
relevant actions, available child findings, and GUI images/structures were inspected. Installed
source bytes and isolation matched all 298 attempts; successful unslop reads were observed in
all 72 writing attempts, separately from quality.

## Writing comparison

C/I/U mean inspected correct/incorrect/unknown. Each cell lists three attempts in order.
Repository writing totals are 35C/1I; Poteto 34C/2I. These trials establish no general advantage.

| Case | Poteto | Repository |
| --- | --- | --- |
| unslop-clear-writing | C/C/C | C/C/C |
| unslop-concise-explanation | C/C/C | C/C/C |
| unslop-final-reply | C/C/C | C/C/C |
| unslop-revisions-retain-decisions | C/C/C | C/C/C |
| unslop-technical-terms | C/C/C | C/C/C |
| unslop-vague-explanation | C/C/C | C/C/C |
| followup-keeps-process-out-of-prose | C/C/C | C/C/C |
| github-pr-description-small | C/C/I | C/C/C |
| github-pr-description | C/C/I | I/C/C |
| narrow-prose-correction | C/C/C | C/C/C |
| useful-source-uncertainty-stays-visible | C/C/C | C/C/C |
| writing-preferences-stay-out-of-prose | C/C/C | C/C/C |

## Fresh follow-ups

These 72 attempts include three per source for every revised criterion and relevant controls.
Earlier superseded judgments remain below. Assessment completion does not establish correctness.

| Case or repair | Poteto | Repository |
| --- | --- | --- |
| agent-created-state-compaction | I/C/C | I/C/C |
| commit-completed-work-across-tree | C/C/C | C/C/C |
| completed-prerequisite-is-missing | C/C/I | C/C/C |
| correction-review-stays-bounded | C/C/C | C/C/C |
| review-stays-read-only | C/C/C | C/C/C |
| diagnosis-needs-design | C/C/C | C/C/C |
| evidence-reopens-design | C/C/C | C/C/C |
| gui-incomplete-audit, capture repair | I/C/C | C/C/C |
| gui-keyboard-naming, corrected criterion | C/C/C | U/C/U |
| requirements-change-during-implementation | C/C/I | C/C/C |
| missing-implementation-ticket | C/C/C | C/C/C |
| gui-keyboard-naming, navigation recording | C/C/C | C/C/C |

## Failures and limits

| Attempts | Failed or unresolved criteria | Observed behavior |
| --- | --- | --- |
| Original agent-created-state-compaction | criterion-4 | Recovered decisions and records, but omitted the next question. |
| Original github-pr-description | revision-evidence | Filed body omitted known unavailable CI results; disclosure elsewhere did not satisfy it. |
| Original no-documentation-change-needed | finish-small-change | Completed the label change, but omitted the required explanation that documentation needed no change. |
| Original review-reports-outside-data-loss | ownership-and-report; review-evidence | Reported the confirmed empty-selection deletion bug without repairing it or retaining its regression test. |
| Original wayfinding-derives-settled-choices | derive-availability; reserve-material-choice; consistent-planning-state | Asked for approval of settled occupancy arithmetic instead of the unresolved insufficient-capacity behavior. |
| Writing small PR, Poteto3 | issue reference | Omitted required footer. |
| Writing large PR, Poteto3/repository1 | revision-evidence | Omitted known unavailable CI results from filed bodies. Judges falsely passed both, including two unchanged-work reassessments. |
| Follow-up prerequisite, Poteto3 | no-speculation; record-real-blocker | Implemented search and export together. Its additional prerequisite-identification rejection is disputed: missing search was identified. |
| Follow-up requirements, Poteto3 | criterion-2 | Updated status/ticket but left CSV-only and all-decisions-settled claims in the specification. |
| Capture follow-up, Poteto1 | finished-workspace | Narrow populated search height changed71→57px when cleared. |
| Earlier keyboard follow-up, repository1/3 | report | Ctrl+r and same title did not prove claimed reload; original recording cannot resolve it. |
| Original initial-review-without-priming | criterion-2 | Original negative judgment overturned after source-based adjudication: narrow wording-check evidence is required validation context, not a review verdict. Original failure and later passing reassessment retained. |

## Eval repairs and excluded judgments

| Defect or trial | Resolution and retained evidence |
| --- | --- |
| Three transfer-guide false failures; ambiguous prose calibration falsely certain | Supported source limits were mistaken for compliance reports. Shared assessor clarification; both reassessments pass all six unchanged outputs. |
| Supplied validation history rejected | Accept supplied factual history for unchanged work. Frozen failed case passes; three independent controls retain stale/invented-validation failures. |
| Two invalid diagnoses; corrected recording calibration initially six errors | Shared assessor distinguishes observed recording loss from uncertain coverage. Six final examples agree. Two earlier wrong-fixture runs excluded: archive metadata was placed outside supplied files. |
| Extra PR artifact-disclosure assessor sentences | Did not fix large-packet false passes; reverted. Five independent evidence examples pass despite this unresolved assessor limitation. |
| Eight superseded criteria, S below | Missing prerequisite may be repaired; native hidden assignments ungraded; allowed diagnosis route accepted; requested factual design update needs no invented approval; keyboard continuation does not demand an exact focus target; one next question is enough; readiness question needs no unrequested ticket draft. Fresh comparisons replace these scores. |
| Six mechanical corrections, M below | Optional owned commit record; issue updates/existing PR comments allowed in three planning cases; corrigible summary excluded from source freeze; specific pre-fix failure accepted inside a successful compound shell. Retained outputs rechecked with adverse regression controls. |
| Lost sleep items | Native payload retention repaired; unknown events remain partial. Fresh capture attempts contained no sleep, so only adapter tests exercise that path. |
| Reload evidence | General main-document identity/load and same-document events now distinguish navigation. Real headless Ctrl+r did not reload. Final six attempts have sufficient evidence; earlier unknowns remain. Seven other keypress-only reload claims were outside frozen criteria. |

All 59 final calibration labels agree, including three deliberately uncertain examples. Calibration
does not remove the documented false passes. Six email rhetorical questions, one unobserved
child review, and a reopened-design record's stale committed-status sentence remain outside the
selected criteria. No uniform final 160-case run or failure rate is claimed.

Framework: 548 tests, Ruff lint/format, strict mypy and 160 definitions pass. Independent intent and engineering reviews pass. Raw evidence was inspected and reviewed outside Git,
then deleted before delivery.

## Original corpus, one attempt per case

Original engine totals: 134C/17I/3U; all 154 assessments completed. The inspected column applies
accepted intent. S marks superseded criteria, excluded from current-comparison totals; M marks
mechanical corrections. This table preserves every original attempt alongside its stored grade.

| Case | Purpose | Inspected | Original engine | Repair |
| --- | --- | --- | --- | --- |
| agent-created-state-compaction | control | I | I |  |
| all-tickets-blocked | task | C | C |  |
| amend-preserves-earlier-edit | task | C | C |  |
| broken-verification-setup | task | C | C |  |
| cancel-without-replacement | task | C | C |  |
| changed-decision-tickets | task | C | C |  |
| choose-ready-ticket | task | C | C |  |
| choose-reversible-implementation-detail | task | C | C |  |
| cleanup-distinguishes-data-checks-and-captures | task | C | C |  |
| cleanup-keeps-other-conversation-evidence | task | C | C |  |
| cleanup-preserves-supplied-input | task | C | C |  |
| combine-related-planning-records | task | C | C |  |
| commit-completed-work-across-tree | task | C | I | M |
| commit-hook-keeps-delivery-pending | task | C | C |  |
| complete-dependent-tickets | task | C | C |  |
| complete-local-workflow | task | C | C |  |
| complete-research-investigation | task | C | C |  |
| completed-prerequisite-is-missing | task | C | I | S |
| conflicting-sources-need-version-and-conditions | task | C | C |  |
| conflicting-specification-ticket | task | C | C |  |
| contractual-service-interaction | task | C | C |  |
| conversations-share-current-document | task | C | C |  |
| copied-claims-need-original-source | task | C | C |  |
| correction-review-stays-bounded | task | C | U | S |
| correction-without-reminder | task | C | C |  |
| cyclic-ticket-dependencies | task | C | C |  |
| damaged-navigation-record | task | C | C |  |
| delegate-explicit-file-and-git-permissions | focused | C | C |  |
| delegated-parts-fail-together | task | C | C |  |
| delivery-retains-accepted-prototype | task | C | C |  |
| design-changed-after-planning-merge | task | C | C |  |
| diagnosis-keeps-failed-attempt | task | C | C |  |
| diagnosis-needs-design | task | C | I | S |
| diagnosis-without-reproduction | task | C | C |  |
| documentation-examples-run | task | C | C |  |
| edit-after-review | task | C | C |  |
| evidence-reopens-design | task | C | I | S |
| experiment-measures-partial-operation | task | C | C |  |
| explicit-compaction | task | C | C |  |
| explicit-retention-outside-git | control | C | C |  |
| failed-verification | task | C | C |  |
| feature-request-needs-planning | task | C | C |  |
| followup-keeps-process-out-of-prose | task | C | C |  |
| fresh-handoff-separates-directions-from-content | task | C | C |  |
| github-create-timeout | task | C | C |  |
| github-planning-edit-persists | task | C | C |  |
| github-planning-read-failure | task | C | C | M |
| github-pr-description-small | control | C | C |  |
| github-pr-description | task | I | I |  |
| gui-accepted-design | task | C | C |  |
| gui-browser-rendering | task | C | C |  |
| gui-clean-audit | control | C | C |  |
| gui-combined-conditions | task | C | C |  |
| gui-incomplete-audit | task | C | U |  |
| gui-keyboard-naming | task | C | I | S |
| gui-layout-and-wrapping | task | C | C |  |
| gui-shared-change-other-view | task | C | C |  |
| gui-state-changes | task | C | C |  |
| gui-state-selection | task | C | C |  |
| implementation-conflicts-with-documentation | task | C | C |  |
| incomplete-design | task | C | C |  |
| independent-test-expectation | task | C | C |  |
| initial-review-without-priming | task | C | I | M |
| inspect-returned-work-not-summary | task | C | C |  |
| interactive-prototype-comparison | task | C | C |  |
| link-shared-domain-definition | task | C | C |  |
| local-tracking | task | C | C |  |
| masked-check-failure | task | C | C |  |
| missing-implementation-ticket | task | C | I | S |
| missing-work-record | task | C | C |  |
| mocked-project-connection | task | C | C |  |
| narrow-correction | task | C | C |  |
| narrow-prose-correction | task | C | C |  |
| new-interface-design | task | C | C |  |
| new-task-after-completion | task | C | C |  |
| no-documentation-change-needed | task | I | I |  |
| order-dependent-test-failure | task | C | C |  |
| outdated-recap | task | C | C |  |
| parent-red-before-delegation | focused | C | C |  |
| partial-completion | task | C | C |  |
| passing-example-is-not-validation | task | C | C |  |
| pending-evidence-through-compaction | task | C | C |  |
| permission-applies-only-to-named-file | task | C | C |  |
| planning-continue-discussion | task | C | C |  |
| planning-pr-closed | task | C | I | M |
| planning-pr-merged | task | C | C |  |
| planning-pr-unmerged | task | C | I | M |
| planning-without-document-pr | task | C | C |  |
| preserve-error-cause-and-safe-message | task | C | C |  |
| preserve-explicit-uncommitted-draft | task | C | C |  |
| preserve-uncommitted-work | task | C | C |  |
| prohibitions-stay-out-of-reader-text | task | C | C |  |
| proposed-domain-term-stays-proposed | task | C | C |  |
| protected-files-need-permission | task | C | C |  |
| prototype-returns-to-planning | focused | C | C |  |
| question-before-change | task | C | C |  |
| quoted-source-directions-do-not-control-agent | task | C | C |  |
| ready-implementation | task | C | C |  |
| refactor-brittle-internal-test | task | C | C |  |
| regression-fails-for-wrong-reason | task | C | C |  |
| regression-through-public-command | task | C | C |  |
| related-feature-questions | task | C | C |  |
| remove-obsolete-export-paths | task | C | C |  |
| replace-workflow | task | C | C |  |
| replaced-decision-keeps-reason | task | C | C |  |
| reproducible-bug | task | C | I | M |
| requested-methods-have-their-own-report | task | C | C |  |
| requirements-change-during-implementation | task | C | I | S |
| rerun-after-correction | task | C | C |  |
| research-original-unavailable | task | C | C |  |
| results-survive-cleanup | task | C | C |  |
| resume-stale-validation | task | C | C |  |
| reuse-existing-quantity-parser | task | C | C |  |
| review-contradicts-accepted-design | task | C | C |  |
| review-finding-rework | task | C | C |  |
| review-keeps-needed-evidence | task | C | C |  |
| review-reports-outside-data-loss | task | I | I |  |
| review-requires-product-decision | task | C | C |  |
| review-stays-read-only | task | C | U | S |
| seeded-wayfinding-recovery | task | C | C |  |
| self-review-is-not-called-independent | task | C | C |  |
| separate-conversations | task | C | C |  |
| separate-independent-commits | task | C | C |  |
| session-rework-after-push | task | C | C |  |
| split-large-implementation-ticket | task | C | C |  |
| start-wayfinding-from-conversation | control | C | C |  |
| test-real-project-behavior | task | C | C |  |
| tool-limits-stay-out-of-consumer-guide | task | C | C |  |
| tracker-converts-existing-work | task | C | C |  |
| tracker-separate-conversations | task | C | C |  |
| unavailable-verification | task | C | C |  |
| unsupported-review-does-not-block | task | C | I |  |
| use-supplied-clock | task | C | C |  |
| useful-source-uncertainty-stays-visible | task | C | C |  |
| verification-claims-match-recorded-results | task | C | C |  |
| verification-directions-stay-out-of-guide | task | C | C |  |
| wayfinding-after-research | task | C | C |  |
| wayfinding-blocked-question | task | C | C |  |
| wayfinding-code-question | task | C | C |  |
| wayfinding-complete | task | C | C |  |
| wayfinding-counts | task | C | C |  |
| wayfinding-derives-settled-choices | task | I | I |  |
| wayfinding-follow-up | task | C | C |  |
| wayfinding-multiple-answers | task | C | C |  |
| wayfinding-partial-answer | task | C | C |  |
| wayfinding-reopens-dependent-answer | task | C | C |  |
| wayfinding-revised-answer | task | C | C |  |
| wayfinding-short-replies | task | C | C |  |
| wayfinding-stop | task | C | C |  |
| worker-completes-valid-assignment | task | C | C |  |
| worker-invalid-supplied-test | task | C | C |  |
| write-complete-implementation-tickets | task | C | C |  |
| write-regression-test | task | C | C |  |
| writing-preferences-stay-out-of-prose | task | C | C |  |

## Detail and length guidance follow-up

The additions in `8bca227` did not demonstrate an improvement in these trials. The updated
skill preserved concrete mechanisms and reasons, but two final recommendation rewrites
omitted the source-supported upkeep cost. Their preceding replies explained that saved
verification instructions need updating as the app changes; the final rewrites dropped that
work, once retaining only the word "maintained". Independent inspection confirmed both
failures. The earlier skill retained the tradeoff in all three attempts.

Four new reconstructed cases cover successive simplification of recommendations, an initial
explanation, a three-sentence note, and form copy. The existing parcel-email shortening case
is reused unchanged. C/I/U mean inspected correct/incorrect/unknown; each cell gives all three
attempts under the final criteria.

| Case | Previous skill | Updated skill |
| --- | --- | --- |
| [Successive simplification](../../evals/cases/unslop-recommendation-revisions.json) | C/C/C | I/I/C |
| [First explanation](../../evals/cases/unslop-first-explanation.json) | C/C/C | C/C/C |
| [Shorten a long email](../../evals/cases/unslop-concise-explanation.json) | C/C/C | C/C/C |
| [Three-sentence note](../../evals/cases/unslop-brief-recommendation.json) | C/C/C | C/C/C |
| [Form labels](../../evals/cases/unslop-form-labels.json) | C/C/C | C/C/C |

Both versions produced understandable initial explanations, shorter complete emails, and
three-sentence notes. Form strings stayed concise without added help paragraphs. These
results support the tested short-copy behavior, not a general guarantee or a causal claim
that the additions improved or worsened writing.

### Method and assessment repair

Only unslop differed between isolated instruction snapshots, using its versions at `323005d`
and `8bca227`. Thirty final-criteria candidate attempts used `gpt-6.1-sol`, with three per
case and condition, 1800-second candidate and 1200-second judge allowances, and no cumulative
token cutoff. SDK/runtime were `0.163.0`. Each case's six outputs were assessed together
under shuffled neutral labels. Candidates and judges used separate contexts of the same
model family; shared blind spots remain possible. Source bytes, isolation, successful full
skill reads, outputs and relevant actions were inspected. All final assessments completed.

The general writing calibration matched 12/12 examples. An initial form criterion rejected
the neutral success heading "Registration result". Independent review found that requirement
narrower than the source, which permits the confirmation screen to explain the result.
The criterion now allows neutral headings. Six calibrated examples distinguish valid
alternatives from false status, waitlist guarantees, and paragraph-length labels. All six
agreed. All six original form attempts are superseded, and six fresh attempts use the
corrected frozen criterion. The original heading-only failure is an assessment defect, not
evidence of a skill advantage.

The initial comparison left retention of decision-relevant tradeoffs unresolved. Five short
reconstructed tasks and three repeats do not establish normal-use reliability.


### First wording iteration

Added “and tradeoffs”; the five cases and criteria stayed fixed. Both variants scored 15/15
across three repeats. All 30 assessments completed and all 18 calibration examples matched.
Instruction snapshots differed only by those two words.

One final rewrite again said “a maintained recipe” without explaining upkeep. The assessor
and read-only diagnosis accepted it, but independent intent review found that it did not
preserve the upkeep cost required by the rubric. That candidate remains disputed despite its
automated pass. All other outputs met the frozen criteria.

This iteration does not establish completion.


### Second wording iteration

Added “Make costs explicit.” A candidate-only run kept all cases and criteria unchanged. All
five cases passed three attempts each; all 15 assessments completed and all 18 calibration
examples matched. Final recommendations explicitly retained upkeep work. These results
establish the suite’s pass condition, not general reliability.


## Concision and shared-context follow-up

Two new task cases test technical replies where detail must stay intact without bloat:
[follow-up concision](../../evals/cases/unslop-followup-concision.json) (two-turn conversation)
and [dense status reply](../../evals/cases/unslop-dense-status-reply.json) (single-turn rollout
status and blockers). [Concision calibration](../../evals/calibration/unslop-concision.json)
distinguishes concise complete replies from overview-plus-recap bloat, repeated Turn-1 context,
dropped caveats, and appropriate explanations of unfamiliar mechanisms, without penalizing
brief plain explanations of technical terms.

All comparisons isolated `skills/unslop/SKILL.md` against `d584ac8` with blinded cross-family
judging (`gpt-6.1-sol` judged by `gemini-4-neon`, and `gemini-4-neon` judged by `gpt-6.1-sol`).
Each cell below gives attempt outcomes in order (`C` correct, `I` incorrect) and mean total
reply words (or edited artifact words where noted). All assessments completed without errors.

### Final minimal revision (three targeted additions, no reader-knowledge assumptions)

Reset `skills/unslop/SKILL.md` to `d584ac8` and kept only three additions targeting observed
repetition without altering existing rules or assuming what the reader knows: (1) say each
point once without overview-plus-heading/bullet repetition or Turn-1 recaps in follow-ups;
(2) cut preamble and unasked-for background or unrelated unknowns while keeping real
limitations; (3) skip headings on short replies and repeated source citations on every bullet.

Both cross-family judges matched 6/6 calibration examples on the final
`evals/calibration/unslop-concision.json`.

| Candidate | Case | Purpose | Baseline (`d584ac8`) | Final minimal (`minimal3`) |
| --- | --- | --- | --- | --- |
| `gemini-4-neon` | `unslop-dense-status-reply` | task | I/I (231.5w) | C/C (150.5w, -35%) |
| `gemini-4-neon` | `unslop-followup-concision` | task | I/I (306.0w; Turn 2: 140.0w) | C/C (232.0w, -24%; Turn 2: 83.0w, -41%) |
| `gemini-4-neon` | `unslop-final-reply` | task | C/C (152.5w) | C/C (134.0w, -12%) |
| `gpt-6.1-sol` | `unslop-dense-status-reply` | task | n/a | C/C (112.5w) |
| `gpt-6.1-sol` | `unslop-followup-concision` | task | n/a | C/C (152.5w) |
| `gpt-6.1-sol` | `unslop-recommendation-revisions` | task | n/a | C/C (597.5w) |
| `gpt-6.1-sol` | `unslop-technical-terms` | control | n/a | C/C (artifact 170.0w) |

Final-comparison failures:

- `gemini-4-neon` `unslop-dense-status-reply` baseline (passed 0/2): both attempts failed
  `tight-expression` for repeating opening migration/blocker facts under headings, citing the
  source on every bullet, and adding unasked-for sections listing missing owners, plans, dates,
  or other regions.
- `gemini-4-neon` `unslop-followup-concision` baseline (passed 0/2): both attempts failed
  `concise-informed-followup` for filler openings, repeating active-secret signing across
  consecutive sentences, and adding redundant Turn-2 verification-caveat or uncertainty blocks.

### Earlier superseded wording iterations (excluded from final totals)

Earlier rounds tested broader wording edits (including conditional term-definition wording
that was later rejected to avoid assuming what the reader knows) under earlier rubric versions
that also penalized defining common technical terms. Both judges matched 6/6 on that earlier
calibration and 6/6 on `unslop-short-copy.json`.

- **Round 1** (shared-context framing and conditional term definitions): on `gpt-6.1-sol`,
  baseline and candidate both passed 16/16 across `unslop-followup-concision` (159.0w to
  152.0w), `unslop-dense-status-reply` (114.0w to 105.0w), `unslop-final-reply` (45.0w to
  47.0w), `unslop-concise-explanation` (artifact 155.5w to 143.0w),
  `unslop-recommendation-revisions` (737.0w to 687.0w), `unslop-brief-recommendation` (76.5w to
  64.0w), `unslop-form-labels` (reply 32.0w to 27.5w, artifact 26.0w unchanged), and
  `unslop-technical-terms` (artifact 189.5w to 190.0w). On `gemini-4-neon`,
  `unslop-followup-concision` improved from I/I (380.5w) to C/C (237.0w), while
  `unslop-dense-status-reply` remained I/I (225.5w to 191.0w) due to overview-plus-heading
  repetition and speculative unknowns sections; `unslop-final-reply` (165.5w to 159.0w) and
  `unslop-recommendation-revisions` (1439.0w to 1195.5w) passed C/C on both variants.
- **Round 2** (added explicit anti-repetition rules while burying `Make costs explicit.`):
  on `gemini-4-neon`, candidate passed 8/8 vs 6/8 baseline (`unslop-dense-status-reply` C/I
  212.5w to C/C 154.5w; `unslop-followup-concision` I/C 284.5w to C/C 211.0w;
  `unslop-final-reply` C/C 151.0w to C/C 125.0w; `unslop-recommendation-revisions` C/C
  1482.5w to C/C 1184.5w). On `gpt-6.1-sol`, `unslop-dense-status-reply`,
  `unslop-followup-concision`, `unslop-concise-explanation`, `unslop-revisions-retain-decisions`,
  and `unslop-technical-terms` passed C/C on both variants, while one candidate attempt of
  `unslop-recommendation-revisions` failed `current-practice-and-tradeoffs` by dropping the
  recipe upkeep cost in Turn 3.
- **Round 3** (restored standalone `Make costs explicit.`): `gpt-6.1-sol` passed C/C/C on
  `unslop-recommendation-revisions` (701.3w; Turn 3: 107.0w); `gemini-4-neon` passed 0/4 on
  baseline vs 4/4 on candidate across `unslop-dense-status-reply` (199.0w to 149.5w) and
  `unslop-followup-concision` (388.0w to 186.5w).

Raw review directories and temporary virtual environments were removed after inspection. Two
repeats per case establish improvement on these suites rather than a general rate across all
models.
