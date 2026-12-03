# Research procedure

Investigate factual questions for the current feature or agreed work, keeping related questions,
comparisons, and experiments together. Return findings to the current state and work record
without making product decisions, changing requirements, or expanding scope.

## Define the question

Locate the feature's existing research-and-planning ticket or work record and any existing
research report, keeping follow-up questions and architecture concerns in that same planning
ticket. State the questions, why they matter, scope, exclusions, needed sources or checks, and
stop condition. Stop once findings support the current decision, returning product or preference
decisions to me in the same work item. Read code, configuration, history, and project docs
yourself when they answer the question; never delegate ordinary repository reading.

## Investigate

- Use a fresh-context subagent when available for external sources, technology or standards
  comparisons, unfamiliar topics, conflicting claims, or independent experiments. Follow any
  `Agent routing (research)` section supplied by the navigator (pinned profiles, exact-model
  dispatch, and usage-limit fallback warnings). If this work was delegated to you, do it
  yourself; do not delegate again. Never delegate basic orientation or reading a few files; for
  larger investigations, read decision-affecting sources yourself before delegating further.
- Give the subagent the question, scope, relevant sources, source restrictions, expected result,
  cleanup rules, and requested exceptions without suggesting an answer, supplying an untested
  hypothesis, or including unrelated history. Keep one subject's related questions in one
  assignment.
- Keep subagent Git access read-only, prohibiting staging, committing, altering history, or
  discarding changes. Prohibit edits outside assigned scope and require findings with citations.
- Try multiple search terms and sources before concluding information is unavailable. Prefer
  original, authoritative, current sources; use secondary sources for context or disagreements.
- Verify important claims against original sources (repeated copies are not independent
  confirmation) and cite source paths/locations or direct external links.
- Investigate disagreements by comparing dates, versions, assumptions, and conditions rather than
  picking the convenient answer.
- Stay within the question and stop when findings support the decision. Put temporary code,
  data, and raw outputs outside the checkout and record setup, measured comparisons, failures,
  and limitations needed to rerun useful checks.

## Check and record findings

Inspect sources behind important findings and confirm citations support claims. Separate facts,
inferences, recommendations, and uncertainty, stating missing information instead of assuming.

Create a research report only when future work needs its findings, reasons, or citations and no
existing report covers the subject. Use the repository layout or
`docs/research/<research-slug>.md`. Update that report for later questions and experiments, and
preserve every earlier finding that still applies. Keep it under 500 words plus a compact
results table unless I explicitly request more, covering question, scope, conclusion,
supporting sources, disagreements, limitations, concise rerun instructions for useful checks,
and effects on the work, linking sources rather than copying them. Omit raw captures, cleanup
inventories, and statements narrating temporary-file deletion. Otherwise record findings in the
answer, decision, specification, or ticket that needs them. Apply the skill's
evidence-retention rules after inspection and required review.

## Result

Return the answer, sources, disagreements, uncertainty, impact on the work, and decisions or
questions still needing my judgment.
