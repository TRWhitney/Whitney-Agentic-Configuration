# Performance procedure

Investigate performance, evaluate improvements, and verify measured claims or requirements.

## Define the measurement

State the operation or comparison, any agreed target, and the input sizes, concurrency,
environment, and metric needed. Use representative workloads and project tools where suitable.
Read the measurement code to verify timing start/end, inclusions, and exclusions; cover the
complete operation relevant to the claim (measure subparts only with their share of the whole).

## Establish reliable evidence

- Confirm intended work runs inside timing: requests finish, data is read/written, async work
  completes, and results are consumed.
- Verify output correctness and count completed work, failures, retries, and timeouts alongside
  speed; faster rejection or incomplete work is not an improvement.
- Record versions, build options, configuration, cache state, and competing load. Compare
  equivalent work under comparable deployment-appropriate settings, resolving consequential
  configuration differences before recommending an option.
- For comparisons, run each alternative at least five times, alternating A, B, A, B, ... so
  warmup, cache effects, and load shifts do not consistently favor one option. Report the median
  and range (or the benchmark's appropriate statistics). When results are close, use the
  benchmark tool's statistical comparison or an appropriate statistical test to assess whether
  the repeated measurements support a difference despite variation; report uncertainty if no
  winner is established.
- Sanity-check claimed savings against measured step time (removing a 100 ms step cannot save
  500 ms) and reported throughput against CPU, storage, or network capacity; investigate
  impossible results before citing them.

For an explicitly requested rough estimate, one run suffices if completion and correctness are
checked; label it as a single-run estimate and note any simulated work or delays. Always use
repeated comparisons when choosing between options or claiming an improvement or regression.
Reuse existing evidence only when code, workload, configuration, and observations still match.

## Explain and evaluate changes

Identify the bottleneck from measurements; when unclear, profile CPU, waiting, allocation, or
I/O separately from reported timing runs so instrumentation does not skew comparisons, and check
whether the benchmark or load generator is limiting results.

When evaluating an improvement, establish a baseline before changing code. Optimize in order:
remove unnecessary or repeated work, then reduce frequency, defer, or move work off the
user-waiting path (where accepted behavior permits), then consider concurrency or a cheaper
implementation. Measure each attempt against baseline while preserving behavior, and stop once
the agreed goal is met.

### Iterate with keep-or-revert discipline

When reaching the goal takes multiple candidate changes, run isolated attempts instead of
stacking unmeasured edits:

- **Freeze the measurement first:** Lock harness, workload, and correctness check before attempt
  1 and keep them unchanged across attempts; if a harness defect surfaces mid-run, fix it and
  re-establish the baseline before testing further edits.
- **Test one hypothesis per attempt:** Change one isolated optimization at a time and compare it
  against the current accepted baseline using alternating A/B runs.
- **Keep or revert cleanly:** Keep an attempt only when correctness holds, the metric improves
  over the current baseline, and the gain justifies added complexity; otherwise revert cleanly
  before the next hypothesis.
- **Log multi-attempt runs outside the checkout:** Record attempt number, single hypothesis,
  correctness check, metric and delta against current baseline, and `keep`/`revert` verdict in a
  temporary log outside the checkout. Before committing, distill attempts into a compact results
  table in the report or work record and delete the temporary log under evidence-retention
  rules (single-attempt passes need no external log).
- **Stop explicitly:** Stop when the agreed goal is met, an attempt or time budget ends, or
  consecutive attempts show no meaningful gain or hit a measured hardware or architectural
  ceiling; report the best kept result and why further gains need a different approach.

When verifying a completed change, reproduce the claimed comparison and requirement under its
stated conditions (a faster internal helper does not prove the complete operation improved).
Distinguish measured differences from causal explanations, and tested workloads from production
claims. Keep code and test edits in implementation, routing defects, inadequate checks, or
unresolved requirements through the active state's routes.

## Result

For comparisons, state faster, slower, no measurable difference, or inconclusive (call
inconclusive when the limiting factor is unknown, an alternative is misconfigured for intended
use, or correctness/completion could not be checked, naming the missing evidence). Report units,
run counts, variation, completed work and errors, conditions, and for changes include baseline,
after, and difference (plus a compact per-attempt hypothesis/correctness/delta/`keep`-or-`revert`
table for multi-attempt optimizations). Separate confirmed causes from hypotheses, state whether
agreed targets were met, preserve reusable commands/scripts and concise findings, and apply the
skill's evidence-retention rules to raw captures.
