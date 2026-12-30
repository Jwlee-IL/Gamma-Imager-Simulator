# AGENTS.Conventions.Measurement — writing and auditing the code that produces numbers

Scope: every piece of code whose output is a number that a finding, an evidence entry (`EV-nn`), a requirement, a
decision or a default rests on — the study classes in `src/Gcam.Simulation` and the CLI commands that run them, the
evidence recipes, probes, aggregator and fits in `samples/evidence/`, the RTL scoring scripts in `rtl/`, the planner's
scratch probes, and the oracles and statistics helpers tests judge with (`tests/Gcam.Tests/Harness/`). General test
conventions (names, layers, fakes, which tests earn their place) are in [AGENTS.Conventions.Code](AGENTS.Conventions.Code.md);
seed ensembles and how a number reaches the evidence register are in [AGENTS.md](../AGENTS.md) and
[AGENTS.Conventions.Docs](AGENTS.Conventions.Docs.md). Reasons for every rule: [AGENTS.Rationale](AGENTS.Rationale.md).

**At a glance**
- Before measuring, say which decision the number can change; fix the judgement's form before seeing results (§1).
- While writing, five rules are **mandatory**: a count ledger, an asymmetric oracle with one mutation tried, an oracle
  outside the code under test, the number tied to what actually ships, failures read first (§2).
- Before a number enters the evidence register, a decision or a default — and whenever the author asks — audit the
  code on three axes: is the instrument right, does a test catch a broken instrument, does the recorded number
  reproduce from the outputs (§3).
- The plan carries three fields — count ledger, oracle design, mutations tried; an empty field blocks review (§4).

## 1. Before measuring

| Rule | Why |
|---|---|
| Name the decision, default or requirement the measurement can change. A measurement that changes nothing is not run; a measurement whose instrument breaks is first re-asked whether it still changes a decision before the instrument is fixed | A measurement tied only to an earlier measurement grows without end ("measuring for the sake of measuring") |
| Fix the form of the judgement before the results: the failure definition, the baseline, the criterion, the seed set and N. A rule changed after seeing results is marked *chosen after the results*, with the date, and is confirmed on a third, disjoint seed set before it becomes a default | A value chosen on the check seeds is no longer validated by them (TODO-36: 360 iterations chosen, missed on the check seeds, 400 confirmed on a third set); the MLEM near-field "2–3 mm" did not survive a blind criterion (theme 66) |
| A result says only "observed / not observed under these conditions"; a small effect is reported as small | Several realism effects turned out small for this camera; a pass is not a proof of absence |

## 2. Writing measurement code — five mandatory rules

| # | Rule | What it prevents |
|---|---|---|
| 1 | **Count ledger.** Emit it in the output file, next to the number: the population (what, how many), the unit of analysis and the independent unit (repeats of one seed, scenario or pixel are one unit), exclusions counted by reason (in the result file, not a log), and failures (instrument failure, refused input, timeout) in a different column from outcomes (negative / positive). A summary refuses to print a number when the ledger does not balance (an unfinished case, an exclusion without a reason, a row-count mismatch). A number quoted in a document carries its denominator | mixed denominators and populations, silently dropped samples, one sample counted as several (the TRX adapter reported `notExecuted = 0` beside 28 skipped cases) |
| 2 | **The oracle crosses the line.** An instrument test's known answer is asymmetric: different pitches or extents per axis, a non-square region, prediction and truth of different sizes, values on both sides of a boundary (before rounding). A test of a safety or acceptance condition first asserts that the computation ran (not that input was refused). The author of the code inserts at least one mutation into a key instrument line (axis, scale, denominator, threshold, sign), watches a test go red, and writes the line and the result in the plan's record. A surviving mutation is either a documented double defence or a missing test, which is added | symmetric oracles that cannot see a swapped axis or a dropped scale; a pass by refusal; boundary flips (a ROI corner on a cell centre flipped the count by half a pixel — UI oracles now pin corners on cell boundaries, and at least one verdict must not be invariant to translation or flip) |
| 3 | **The oracle lives outside the code under test.** Expected values come from analysis, a hand calculation or an independent implementation, never from the function under test. When a synthetic generator and a measurer share a definition, state that definition once in the plan and implement it twice; where one function is used on both sides, write "an error in that function is not seen" | circular tests; generator and measurer agreeing on the same wrong assumption ("an oracle that reuses product code repeats its bugs") |
| 4 | **Tie the number to what was measured.** A judging number is measured on what actually ships — the engine build, the default scenario and decoder, the evidence recipe's pinned hash. A number from another variant (a probe build, a different scenario, a tuned copy) is quoted only under that variant's name. The document's sentence is checked against the rule the code actually applied | measuring something other than the product; documents whose stated rule differs from the code's (an evidence headline that the implementer could not reproduce — EV-03's rank-23 figure, TODO-18) |
| 5 | **Read failures first.** Read the failure markers (status, reason, refusal count) before the outcomes. What the instrument could not measure never goes into an outcome category ("not detected", "negative"). Zero cases, every case with the same reason, or every case with the same value is a reason to inspect the instrument, not a result. Any assumption the synthetic input makes that the real case does not (clean zero, a peak present, no background) is written in the plan | failures counted as results; behaviour that holds only on clean synthetic input (the Co-60 "bias" that was undersampling — Findings 55) |

## 3. Auditing measurement code

Run this audit on the code behind a number before the number enters `VV.Gcam.Evidence`, a decision, a requirement or a
default, and on the author's word for a whole family.

| Axis | What to check | How |
|---|---|---|
| ① **Is the instrument right?** | The function measures the quantity the document names: units (mm, degrees, keV, counts vs weighted counts), the coordinate frame, axis order and sign, pitch / magnification applied, inclusive vs exclusive boundaries, **excluded samples and the denominator** (does the exclusion rule match the plan, is the excluded count reported), the aggregation unit (seed, scenario, pixel — not mixed, no repeated sample counted as independent), the RNG seeds, exceptions swallowed so that a case silently disappears, whether the literature or requirement threshold and the code's threshold are the same number | read the code line by line against the plan and the document's sentences |
| ② **Does a known-answer test catch a broken instrument?** | The tests feed an analytic or injected answer to that instrument — not an expectation recomputed by the same code, not an always-true assertion, not a tolerance so wide nothing fails, not a generator and measurer sharing one assumption; a safety condition does not pass only by refusing input | **mutation**: insert an error into one key instrument line at a time (scale, axis, boundary, denominator, threshold) and see whether a test goes red. A surviving mutation is recorded as a documented double defence or a test gap; an instrument function without a test is recorded as "no test" |
| ③ **Does the recorded number reproduce?** | The number in the document comes out of the outputs (CSV, JSON, the committed `samples/evidence/results/`, logs) by the same computation | re-aggregate the outputs and compare; do not re-run heavy jobs. A number whose source cannot be found is recorded as "source not found" |

- **Who and where.** The auditor is an independent reviewer (by default a fresh Codex conversation per family, read-only
  apart from the mutations). Mutations go into an audit-only `git worktree`, one at a time, each undone at once from a
  copy taken before the mutation; `git status` must be clean at the end. Nothing is committed from the audit worktree.
- **Grades.** FATAL — the instrument is wrong and a number in a finding, evidence entry, decision or default is wrong,
  or there is no measurement that number can rest on. MAJOR — an instrument defect that does not change the recorded
  conclusion (say why, with numbers). MINOR — a test gap or a small mismatch between document and code. Each family gets
  one line: *trustworthy / conditional / hard to trust*. Every finding names the documents and IDs that use the number:
  whether the conclusion changes is the point.
- **Then.** The planner reopens the source for every finding and judges it CONFIRMED, WEAK or REFUTED (an exploring
  agent's verdict is never taken as is). A confirmed FATAL is fixed by the session that knows the family; a changed
  result updates its evidence entry and every row in its "Used by" column in the same commit. Test gaps are filled when
  the family is next opened. The audit's prompts, logs and reports stay outside git; the conclusion per family goes into
  its plan's record.

## 4. Enforcement

- **The plan's three fields.** A plan that writes or changes measurement code has three fields: *Count ledger* (what is
  counted, in which unit, what is excluded and why), *Oracle design* (which asymmetry, which boundaries) and *Mutations
  tried* (line and result). *Count ledger* and *Oracle design* are filled before the review turn and an empty one blocks
  it; *Mutations tried* is marked *pending implementation* until then and must hold line and result before the
  implementation is accepted.
- **Implementer prompts.** A measurement turn's prompt carries the measurement item of the prompt checklist in
  [AGENTS.Planning](AGENTS.Planning.md); a report without the ledger and the mutations tried is sent back.
- **Planner verification.** On hand-over the planner inserts one instrument mutation of its own and re-runs one seed of
  each new or changed evidence family (AGENTS.Planning, procedure step 6).
- **No format checker.** The ledger's format is not machine-checked: families differ, and a checker would itself be a
  harness for a harness (AGENTS.Conventions.Code, "Which tests earn their place").
