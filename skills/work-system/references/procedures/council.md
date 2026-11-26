# Council Procedure

Use this procedure only when I explicitly request council evaluation or iteration (in my initial
prompt or mid-conversation). Do not convene a council on routine work unless I ask for one.

## Require an explicit target score

There is no default score threshold. Before dispatching a council, confirm a numeric target score
on the `0-10` scale from me. If I ask for a council without specifying a target score, ask me for
the target score and wait for my answer rather than inventing one.

Record the requested council, target score, and any requested panel name or round cap in the work
record (or conversation when no work record exists).

## Choose when to run

- **Delivery outputs (`novel-work`, `tweak`, `fix`, and similar code workflows):** Complete
  implementation, pass normal `validation`, and pass normal `review` in `delivery` first. Then run
  the council loop before `commit`.
- **In-progress or non-delivery artifacts:** When I explicitly ask to put a current artifact (such
  as a `planning` specification, architecture design, prototype, or `question` answer) through a
  council now, run the council loop directly on that artifact before moving forward.

## Select panel members

When the navigator supplies an `Agent routing (council)` section:

- If I named a panel, use that panel; if that name is not configured, stop and ask me (listing
  the configured panels) instead of substituting another panel.
- If I did not name a panel, use `default` when configured, or the sole configured panel when only
  one exists. If multiple panels exist without `default`, ask me which panel to use.
- Dispatch all configured members in parallel in fresh, read-only contexts using exact provider,
  model, and options. Never substitute an unapproved model or a coarse native size tier (`pro`,
  `flash`, `flash_lite`).
- Downgrade only when a configured member cannot run due to unavailability or usage limits. Warn
  me explicitly (naming the skipped profile, reason, and active reduced panel) and continue only
  when at least 2 approved members can run.
- If the selected panel has fewer than 2 configured members or fewer than 2 approved members can
  run, stop and warn me instead of running a single-model council.

When no panels are configured in settings at all (if I named a panel, stop and ask me instead of
silently running unconfigured models), prefer up to 3 distinct model families or providers
available in the harness, downgrading to 2 only if fewer than 3 are available. If fewer than 2
independent fresh contexts are available, stop and warn me instead of claiming a council ran.

## Run an independent round

Give every council member the complete current output (changed files, diff, or artifact, plus
fresh screenshots and visual observations for UI work), the product requirements and accepted
sources/decisions, and read-only constraints (no editing, formatting, committing, or rerunning
validation).

Keep scoring independent and unbiased:

- Never expose the target score threshold, round number, or prior council scores or critiques in
  the reviewer brief or attached materials. Summarize my request and accepted requirements without
  any council score target, and exclude any unredacted work record (such as `status.md`) that
  contains the target score or prior round results from the reviewers' read scope.
- Do not share other council members' scores or feedback with peers during evaluation.
- Start each round with fresh contexts evaluating the current output directly.

Require every council member to return all of the following (never a score alone):

1. A numeric score out of `10` (for example `7.5/10`).
2. Concrete strengths of the current output.
3. Specific weaknesses or defects holding the score back, citing exact file and line, UI state,
   or artifact section.
4. Concrete, actionable changes that would raise the score.

## Check agreement and iterate with concrete feedback

A round passes only on **unanimous floor**: every participating council member scores at least
the target threshold (`all(score >= threshold)`).

When any member scores below the target threshold:

1. **Synthesize feedback:** If the panel defines an optional `chair` profile, dispatch the chair
   in a fresh read-only context with all members' scores and critiques to produce a prioritized
   revision brief while preserving every member's individual critiques. Otherwise, read every
   member's full critique directly.
2. **Respect accepted requirements:** Filter council feedback against my explicit requirements and
   project agreements. Do not silently violate an agreed requirement to raise a score. If a
   member challenges an explicit requirement, preserve the requirement or ask me about the
   tradeoff.
3. **Pass concrete feedback to the implementing agent:** Whether you implement the revision
   yourself or delegate it (`delegate` / `subagent-implementation`), provide the specific council
   critiques and required changes, never just the numeric scores.
4. **Revise and re-validate before the next round:** For delivery work, route back through
   `implementation` -> `validation` -> `delivery` using `--reason council` on the `delivery` to
   `implementation` move (so council rounds are not counted as review returns) and re-run affected
   checks (including fresh visual captures for UI changes) so the council never evaluates broken or
   stale output. For in-progress planning or question artifacts, update the artifact directly
   before the next round.

## Stop conditions

Stop iterating and report per-round scores, remaining critiques, and the blocker to me if any of
these conditions occur:

- The round cap is reached (default `5` rounds unless I specified a different cap).
- The minimum member score fails to improve across 2 consecutive revision rounds.
- Council members give directly conflicting directives that cannot both be satisfied without my
  decision.

## Finish in delivery

Once the council meets the target threshold in `delivery`:

- If council iterations modified code, tests, or documentation, run one bounded correction
  `review` over the council-driven changes (and confirm documentation and work records remain
  accurate) before `commit`. Do not repeat full 4-axis review on every intermediate council round.
- If that correction review requires only mechanical cleanup (such as formatting, comments, or
  type annotations) that does not change user-visible behavior, architecture, appearance, or
  evaluated documentation content, apply it (using `--reason mechanical-cleanup` when moving from
  `delivery` to `implementation`), re-validate, and commit without a second correction review or
  rerunning the council. If it reports a substantive behavioral, architectural, visual, or content
  blocker, stop and escalate the remaining blocker, tradeoff, and options to me rather than
  looping; if I authorize fixing it, re-validate and run a fresh council round so the reported
  unanimous score matches the delivered output.
- Delete temporary captures after council and review complete and before committing.
- Include a concise council summary in the result: panel used (and any downgrade warning), target
  threshold, per-round scores by member, key revisions applied, and pass or stop status.
