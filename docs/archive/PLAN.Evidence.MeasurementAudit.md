# PLAN.Evidence.MeasurementAudit — audit every evidence family's measurement code on three axes

Scope: the first full audit under [AGENTS.Conventions.Measurement](../AGENTS.Conventions.Measurement.md) §3 of the code
behind every Monte Carlo and RTL number in `VV.Gcam.Evidence` (EV-01 … EV-36): the study classes and CLI commands, the
evidence probe recipes, the seed driver, aggregators and fits in `samples/evidence/`, the RTL studies in `rtl/`, and the
test oracles those numbers lean on. Not here: fixing what the audit finds (follow-up tasks after the author has seen the
findings), re-running seed ensembles, the analytic entries (EV-24, 26, 27, 28) beyond axis ③ where a script computes them.

Status: **done 2026-12-30** — audit (8 groups, every finding judged) and follow-ups F1 … F5 committed (`1facbc9` DOI,
`1f19c02` docs, `f26d5d5` pipeline + tests by Codex, the closing commit for catalog / CI); the readout-preset
re-qualification (a7-01) continues as TODO-57.

## Author's decisions

| # | Decision | Words |
|---|---|---|
| A1 | Full audit (option B), every evidence family | "B로 진행해" (2026-12-30) |
| A2 | Auditor: Codex `gpt-6.3-astra`, reasoning effort `xhigh` | "Codex 할당량 넉넉하니까 Astra xhigh로 진행해" (2026-12-30) |

A2 applies to this audit; the repository default implementer model (`gpt-6.1-sol`, AGENTS.Planning) is unchanged.

## What exists (checked 2026-12-30)

- `samples/evidence/manifest.json`: 49 families (33 `cli`, 10 `probe`, 6 `rtl`), seed lists in `seeds.json`
  (`O128`, `F128`, `RTL_PIXEL32`, `RTL_MULTI32`). Further manifests: `manifest-ambient-v1…v3`, `manifest-angres-v1…v2`,
  `manifest-background-shape-v1…v2`, `manifest-csco-v1`, `manifest-readout-v1`, `manifest-studio-readout-v1…v5`;
  `samples/evidence/depthlik/` has its own manifest, seeds and analysis.
- Pipeline: `run_seeds.py` (driver, provenance schema 1), `aggregate.py` (refuses missing / failed / mismatched runs),
  `provenance.py`, `cascade_fit.py`, `rtl_seeds.py`, `angres/aggregate_angres.py`, the Studio-readout drivers and
  selectors; committed summaries in `samples/evidence/results/` (`aggregate.csv`, `aggregate_discrete.csv`,
  `values.json`, `cascade_fit.json`, per-study result files).
- Probe recipes: `samples/evidence/probe/Program.cs` modes `precise`, `scan`, `scanextra`, `bias`, `fov`, `gap`,
  `spatial`, `depthsharp`, `materials`, `viewer`, and the readout / background recipe classes.
- Study classes in `src/Gcam.Simulation`, CLI dispatch in `src/Gcam.Cli/Commands/`; test oracles in
  `tests/Gcam.Tests/Harness/` (`Stat.cs`, `Rigs.cs`); Python tests in `samples/evidence/tests/`.
- Earlier corrections that show why the audit is worth it: EV-03's rank-23 headline (TODO-18), the single-μ crystal
  (theme 52), the Co-60 "bias" (Findings 55), the MLEM near-field figure (theme 66).

## Audit groups

One Codex conversation per group, one audit-only worktree per group (`C:\gw\gcam-audit-<g>`, detached at the audited
commit). Two groups run at a time (the machine is shared; ~12 GB free at planning time).

| Group | Families | Evidence |
|---|---|---|
| a0 pipeline | `run_seeds.py`, `aggregate.py`, `provenance.py`, `cascade_fit.py` (fit only), `seeds.json` / manifests, `Harness/Stat.cs`, `Harness/Rigs.cs` | every EV quoted over seeds |
| a1 imaging | `sweep`, `sweep_head`, `noise`, `noise_head`, `noise_orig`, `thickness`, `thickness_wide`, `array`, `masktaper`, `subcell`, `precise`, `scan`, `scanextra`, `bias`, `fov`, `openfraction`, angres v1–v2 | EV-01 … EV-09 |
| a2 reconstruction and depth | `mlem`, `mixedfield`, `mixediso`, `doi`, `depth`, `depth-joint`, `depth3d`, `depthdesign`, `depthsharp`, `viewer`, `depthlik` | EV-10, 11, 13, 33 |
| a3 spectra, isotopes, detector, dose | `compton`, `compton-strip`, `mixedstrip`, `spatial`, csco v1, `cascade` (+ fit use), `nonprop`, `materials`, `gap`, `uniformity`, `deadtime`, `dose` | EV-14, 15, 19, 20, 22, 23 |
| a4 background | `background`, `antimask`, `shield`, ambient v1–v3, background-shape v1–v2 | EV-12, 25, 34, 35 |
| a5 tolerances and thermal | `maskfab`, `align`, `defects`, `thermal`; axis ③ of EV-24, 26, 27, 28 where a script computes them | EV-29 … EV-32 (+ AN) |
| a6 RTL | `rtl_material`, `rtl_peak`, `rtl_pixel`, `rtl_multi`, `rtl_frontend`, `rtl_seeds.py`, the `rtl/*_study.py` and `analyze.py` they run | EV-16, 17, 18, 21 |
| a7 readout | readout v1, studio-readout v1–v5, `ReadoutStudy` and the readout recipes / drivers / selectors | EV-36, the Studio readout offer |

## Steps

1. Per group: create the worktree; write the prompt (guard block, the audit brief below, the group's families and EV
   entries, the report format); start `codex exec -m gpt-6.3-astra -c model_reasoning_effort=xhigh -s danger-full-access`
   in the background, one command; read the log head (`model`, `sandbox`, `reasoning effort`, `session id`).
2. On completion: audit the command log (AGENTS.Planning pattern), check `git -C <wt> status --porcelain` is empty, read
   the report.
3. The planner reopens the source of every finding and judges it CONFIRMED / WEAK / REFUTED; the judged table goes into
   §Record below. A surviving mutation the planner doubts is re-tried by the planner.
4. When every group is judged: a summary for the author — per family *trustworthy / conditional / hard to trust*, the
   confirmed FATAL / MAJOR findings with the documents and IDs that use each number, proposed follow-up tasks.
5. Remove the audit worktrees. Audit prompts, logs and reports stay outside git (`%LOCALAPPDATA%\Gcam\audit-2026-12-30\`).

## Audit brief (common to every prompt)

- Axes ① ② ③ and grades exactly as AGENTS.Conventions.Measurement §3; read that document first.
- Mutations: one at a time in the group's worktree through the edit tool, reverted through the edit tool at once;
  `git status --porcelain` empty at the end. Build in the worktree is allowed; run only the tests that cover the mutated
  line (filtered `dotnet test`, `pytest` on one file); no seed-ensemble reruns (`run_seeds.py` only with `--n 2` when a
  smoke run is needed to see a code path), no desktop.
- Axis ③: re-aggregate the committed outputs (`samples/evidence/results/`, per-study result files) and compare with
  every number the group's EV entries and Findings themes quote.
- Report: per family one verdict line; findings `<group>-nn` with grade, axis, file:line, quoted code / text, the
  mutation (line, result) if any, the documents and IDs that use the number, whether the conclusion changes; and a
  ledger: instrument functions read, mutations tried / killed / survived, numbers re-aggregated / matching /
  mismatching / source not found.

## Done when

Every group's report is judged, the summary is in front of the author, worktrees are removed, and this plan's §Record
holds the judged findings and the ledger totals.

## Not here

Fixes (follow-up tasks); changes to `VV.*` (only after confirmed findings and the author's decision); seed reruns.

## §Now

- Closed. Records outside git: `%LOCALAPPDATA%\Gcam\audit-2026-12-30\` (prompts, logs, reports of the eight audit
  turns and the three F4 / F5 turns); worktree `C:\gw\gcam-f4` and branch `todo56-f4` to be removed after the push.

## Summary (2026-12-30)

127 findings after the planner's judgement (several repeat across groups — e.g. a0-01 = a2-11 = a3-02, a0-04 in every
group): **6 FATAL, 66 MAJOR, 55 MINOR**; no finding was REFUTED; the planner lowered nine auditor grades (a label or a
scope was wrong while the number was right). 199 mutations tried: 94 killed, 105 survived. Axis ③ found the committed
summaries internally consistent (a0: 21,877 cross-file checks, 0 mismatches); the mismatches are between documents and
outputs.

| FATAL | Evidence | What is wrong | Kind |
|---|---|---|---|
| a2-01 | EV-13 | DOI study deposits a displaced point unchecked; truncation puts out-of-array deposits into pixel 0; corrected boundary changes the 30 mm test result from +0.30 to −18.1 mm | code bug → fix and rerun |
| a7-01 | EV-36, Findings 69, Studio offers | Studio readout probes drop the outer seed when deriving integer seeds; optical table, calibration and held-out transports are shared by every seed | code bug → fix and rerun, or restate the evidence |
| a1-01 | EV-03 | "every rank ≥ 13 … at most 0.29 usable" — 0.339 exists at D 25 mm | document number |
| a2-02 | EV-33 | the 240 mm depth "width" joins disconnected regions; connected width 135 mm | document number |
| a3-04 | EV-23 | live-time correction "fails past ~150 mSv/h" — the crossing is ~129 mSv/h; no alarm decision simulated | document number |
| a4-01 | EV-34 | decoder-pull bounds 0.73 mm / 0.1 mm exceeded (3.11 mm; 36 conditions) | document number |

Proposed follow-ups (none started; the author decides):

- **F1 — code bugs with reruns:** DOI boundary (a2-01) — fix, add an asymmetric boundary test, rerun the `doi` family
  (small); Studio readout seed derivation (a7-01) — fix, then either rerun the v4 / v5 qualification (long) or restate
  EV-36 / Findings 69 as conditional on shared transports.
- **F2 — the four FATAL document numbers** (EV-03, EV-23, EV-33, EV-34) and every row that cites them (PRS, LIM, Findings),
  no rerun.
- **F3 — MAJOR wording corrections** in one docs task (labels, scopes, "unhurt", "co-located", denominators, ranges).
- **F4 — evidence-pipeline hardening:** `aggregate.py` (spurious `mixediso` row, gate after rounding, exclusion ledger,
  SD at N ≤ 1, `--family` publication, N check), shield parser, Cs-under-Co empty configurations, cascade convergence
  status, the whole-file seed pin that blocks the EV-35 rerun, probe scenario pins.
- **F5 — test gaps:** known-answer tests for the instruments whose surviving mutations would flip a headline number
  (MLEM threshold 0.25 → 0.40, `Stat.cs`, angular RMS / FWHM, maskfab gate ratio, dose resolution floor, …).

## §Record

- 2026-12-30: author chose option B and Astra xhigh (A1, A2). Read-only Codex calls fail on this machine with v0.180.0
  (AGENTS.Planning correction 2026-12-30), so audit turns run `danger-full-access` with the guard block. Probe call:
  `model: gpt-6.3-astra`, `reasoning effort: xhigh` confirmed.

### a0 pipeline — judged 2026-12-30 (Codex `01a2c4b5-48d9…`, 11:09–11:23; log audit clean, worktree clean)

Family verdicts (auditor): run_seeds, provenance, cascade_fit, manifests, Stat, Rigs *conditional*; aggregate.py *hard
to trust*; seeds.json *trustworthy*. Ledger: 21 mutations (14 killed, 7 survived; aggregate.py and cascade_fit.py have
no test); axis ③ 21,877 cross-file comparisons, 0 mismatches; 11 numbers *source not found* (8 of them the full-row
cascade fit, whose 896-row input is not retained).

| ID | Auditor grade | Planner verdict | Finding | Conclusion changes? |
|---|---|---|---|---|
| a0-01 | FATAL | CONFIRMED, **MAJOR** | EV-15 calls the `mixediso` scene "co-located"; the code places Cs at (4, 0), Co at (−5, 3) — the same separated scene (`IsotopeCommands.cs` 146–151). The 8.75 mm / 57 of 64 numbers match that scene | no — the preceding sentence already states the loss at Co × 8 for the separated scene; relabel |
| a0-02 | MAJOR | CONFIRMED | `aggregate.py` 211–214 parses the description line "(Co ACTIVITY ×8)" as a match error → spurious `mixediso/match1/error` = 8 over 64 seeds | no (not quoted; match7 is) |
| a0-03 | MAJOR | CONFIRMED | sub-mm gate `v < 1` applied to RMS printed with `F3`; one seed at 100 counts reads 1.000 → 99 or 100 of 128 | no (99/128 vs 100/128; ~250-count conclusion stands) |
| a0-04 | MAJOR | CONFIRMED | `Ensemble.add` drops non-numeric / non-finite values and overwrites duplicates with no exclusion count (9 metrics with reduced N, e.g. RTL GAGG FWHM 101 of 128) | no headline reversal; ledger missing |
| a0-05 | MAJOR | CONFIRMED | `sd()` returns 0.0 for N ≤ 1 (six SD fields at N = 1 shown as 0) | no |
| a0-06 | MAJOR | CONFIRMED | `--write-results` with `--family` skips the missing-quoted-keys refusal and still overwrites the shared results | no (committed set complete: 90 quoted keys, 3,539 rows) |
| a0-07 | MAJOR | CONFIRMED | `jobs_for` slices without checking N distinct seeds (oversized N silently truncated) | no (all 147 definitions select N distinct) |
| a0-08 | MAJOR | CONFIRMED | EV-35 rerun blocked: the background-shape recipes compare the whole `seeds.json` hash (now `e418ea…`) with the v1 pin `1de7a0…` | no (historical evidence intact; reproduce path broken) |
| a0-09 | MAJOR | CONFIRMED, **MINOR** | driver verifies scenario pins for `cli` families only; the two Ir-192 pins differ from current bytes by LF ↔ CRLF only | no |
| a0-10 | MAJOR | CONFIRMED | `cascade_fit.poisson_fit` returns after 100 iterations without a convergence status or refusal | no (pooled fit reproduced exactly) |
| a0-11 | MINOR | CONFIRMED | no known-answer test for `aggregate.py` or `cascade_fit.py` | — |
| a0-12 | MINOR | CONFIRMED | `Stat.cs` mutations M11–M13 survive (one-sided z, binomial ×n, population variance) | — |
| a0-13 | MINOR | CONFIRMED | survivors M05 (provenance seed check), M10 (F128 list), M18 (Rigs photon budget) | — |
| a0-14 | MINOR | CONFIRMED | `Rigs.Lab` summary says "12×12 GAGG"; `scenario.json` uses the default ideal detector | — |

### a1 imaging — judged 2026-12-30 (Codex `01a2c4b5-515f…`, 11:09–11:32; log audit clean, worktree clean)

Family verdicts (auditor): `bias` *trustworthy*; `thickness_wide`, `scanextra`, `fov` *hard to trust*; the other 26
*conditional*. Ledger: 26 mutations (13 killed, 13 survived — angular RMS denominator, assignment radius, intensity ratio,
false-split export, vertical FWHM among the survivors); 680 document-number comparisons (629 match, 24 mismatch, 27
source not found). Planner spot checks: EV text and `samples/scan.csv`, EV-04 / ThicknessStudy, EV-02 table and
`fov/1000/45/…` rows, `scenario_handheld.json` (no decoder section, default `Cyclic = true`), `samples/subcell.csv`,
`array/…/rms_mm`, the turn-8 ambient `WithinRate` values.

| ID | Auditor grade | Planner verdict | Finding | Conclusion changes? |
|---|---|---|---|---|
| a1-01 | FATAL | CONFIRMED, FATAL | EV-03 "every rank ≥ 13 at D = 20–80 mm is at most 0.29 usable" (2 mm cells): the full scan has rank 13 / 2 mm / D 25 at 0.339; the 32-seed probe sampled only D 20/30/40/60/80 | the bound does; the collapse and the rank-11 pick do not |
| a1-02 | FATAL | CONFIRMED, **MAJOR** | EV-04 "2–4 mm localise nothing at the field edge (32 / 32)": the study records only a consecutive-prefix radius (0 for 2–4 mm), never the edge outcome | no — reword to "usable radius 0"; the 10 mm pick (21 / 32) stands |
| a1-03 | FATAL | CONFIRMED, **MAJOR** (symmetry part WEAK) | EV-02 "past ~14° nothing gives the direction" holds along x; on the diagonal the side cue reaches 18.5–19° (N0 5000). Only +x and +diagonal are sampled; "±" assumes the array's symmetry — state it as an assumption | x-axis numbers stand; the general sentence and ± need scoping |
| a1-04 | MAJOR | CONFIRMED | FOV flag / unflagged rates are per acquisition; some prose reads them as per wrong answer | qualitative no |
| a1-05 | MAJOR | CONFIRMED | ±21.6 mm is an area-equivalent half-width; the CLI's BEST line ranks by area, the 90 % gate is a later selection step | no (rank-11 pick stands); wording |
| a1-06 | MAJOR | CONFIRMED, **MINOR** | array study fixes emitted photons, not detected counts; "finer helps only marginally" while 30 × 30 is 0.49 mm vs 0.96 at 16 | 16 vs 12 stands; wording |
| a1-07 | MAJOR | CONFIRMED | legacy hand-held precision (0.25 mm) ran cyclic + Tent — the adopted concept decodes non-cyclically | no (angular figures of D-49 stand); label |
| a1-08 | MAJOR | CONFIRMED | = a0-03 (sub-mm gate after `F3` rounding) | no |
| a1-09 | MAJOR | CONFIRMED | EV-08 "RMS = step/√12": measured argmax RMS is 0.35 at 0.6 mm (floor 0.17) | no (tent gain at every step); the law is a comparison, not a description |
| a1-10 | MAJOR | CONFIRMED | "shape-only failed every 1 : 4 pair" — the edge placements pass | the floor's reason stands for on-axis pairs |
| a1-11 | MAJOR | CONFIRMED | "1 : 1 unchanged" under the hypothesis-free floor fails in two cells; `FloorHypothesisFree` overwritten in the output | primary 1.25-element result stands |
| a1-12 | MAJOR | CONFIRMED | the angular ladder's first step changes several conditions at once ("one change per step") | old near-field figure still withdrawn; attribution qualified |
| a1-13 | MAJOR | CONFIRMED | EV-34 additions: "never within 3 mm" (nonzero rates 1–2 in 19,200 exist), "within 0.4 positions" (0.48–0.49), "at most one 0.5° step" (two), centre floor 0.20–0.22 mm is the median not the mean, "trusted and within one element" for ideal gates | background-sensitivity conclusion stands; absolute wordings change |
| a1-14 | MAJOR | CONFIRMED | = a0-04 / a0-09 (silent drops; probe pins unchecked) | no |
| a1-15 | MAJOR | CONFIRMED | angular evidence instruments: six surviving mutations; Python shape check pools pass counts only | recomputed decisions stand |
| a1-16 … a1-20 | MINOR | CONFIRMED | EV-09 signed-y from argmax; FOV frequencies not unanimous / rounding; open-fraction denominators; CLI labels; missing known-answer tests in most ordinary studies | — |

### a2 reconstruction and depth — judged 2026-12-30 (Codex `01a2c4c3-6589…`, 11:24–11:41; log audit clean, worktree clean)

Family verdicts (auditor): `doi`, `depth`, `depthlik` (historical coverage / bias) *hard to trust*; the other eight
*conditional*. Ledger: 27 mutations (12 killed, 15 survived). Planner checks: `DoiParallaxStudy.Deposit`, every other
truncating `(int)` position cast in `src/` (ComptonCrystalDetector checks lateral bounds at entry and before each
interaction; MaskScatter, MlemStudy, FiniteSource, AngularResolution check bounds or aim inside the face — **only DOI
deposits a displaced point unchecked**), `aggregate.py` depth width and `samples/depth.csv`, viewer rows in
`aggregate.csv`.

| ID | Auditor grade | Planner verdict | Finding | Conclusion changes? |
|---|---|---|---|---|
| a2-01 | FATAL | CONFIRMED, FATAL | `DoiParallaxStudy.Deposit` truncates toward zero, so a DOI-displaced deposit just past the negative edge lands in pixel 0 instead of being dropped; with `Math.Floor` the existing test's 30 mm shift goes from +0.299 to −18.128 mm (a branch change; ~+0.54 mm modulo one period) | yes — EV-13's "shift stays below the grid step" no longer rests on a valid instrument; needs a corrected rerun |
| a2-02 | FATAL | CONFIRMED, FATAL (number) | EV-33's 240 mm depth "width" at S = 200 mm spans disconnected above-half samples (20 mm and 125–260 mm); the connected width is 135 mm | the far-field censoring conclusion stands; the width number and "plateau fills the window" change |
| a2-03 | MAJOR | CONFIRMED | Findings 62 coverage 0.633 / 0.934 excludes the 300 mm all-events fits without saying so; all fits give 0.595 / 0.889 | no (Studio estimator kept) |
| a2-04 | MAJOR | CONFIRMED | "mean error at most 0.64 × spread" omits 300 mm / 30 mrad (0.91) | no (gate stays closed) |
| a2-05 | MAJOR | CONFIRMED | EV-33 viewer bias "−24 to −44 mm at 15–30 mrad": at 300 mm / 15 mrad all 32 seeds give +50.7 mm | no (biased, no fusion verdict) |
| a2-06 | MAJOR | CONFIRMED | `DepthDesignStudy` effective range returns the first threshold crossing on a non-monotonic curve; CLI prints rank-13→29 endpoints with no rank-29 result | EV-33's sharp-optics range stands |
| a2-07 | MAJOR | CONFIRMED | Findings 62 "7 / 1024 wrong maxima (6 at 10 s)": 5 at 10 s, 2 at 60 s | no |
| a2-08 | MAJOR | CONFIRMED | depth-likelihood ratios can be negative (profile not a global maximum) and count as covered; 45 / 190 at 60 s | no (already acknowledged; default kept) |
| a2-09 | MAJOR | CONFIRMED | EV-11 "pass within 1.4 points with or without background": ideal vs bare differs by 3.0–4.5 points | no resolved separation changes |
| a2-10, a2-11 | MINOR | CONFIRMED | = a0-02, a0-01 | — |
| a2-12 … a2-18 | MINOR | CONFIRMED | MLEM study comment misstates the generator / inverse relation; silent metric drops; rounded errors cannot prove identical cells; depth3d wording; EV-11 rounding / scope; test gaps (MLEM threshold 0.25→0.40 survives and would flip both headline classifications; mixed-field distance halving; DOI sign; depth scale / sign; design width; service normalisation) | — |

### a3 spectra, isotopes, detector, dose — judged 2026-12-30 (Codex `01a2c4ca-98dc…`, 11:32–11:55; log audit clean, worktree clean)

Family verdicts (auditor): `cascade`, `materials` *trustworthy*; `compton-strip`, `dose` *hard to trust*; the other ten
*conditional*. Ledger: 36 mutations (12 killed, 24 survived); 407 numbers compared (355 match, 30 mismatch, 22 source not
found). Planner checks: `ComptonStudy.RunContamination`, the `compton-strip` CLI, PRS PR-NRG-04, `DoseStudy.OverRange`,
EV-23 table and the `dose_overrange` rows (53,660 true cps per mSv/h → live fraction 10⁻³ at 128.7 mSv/h).

| ID | Auditor grade | Planner verdict | Finding | Conclusion changes? |
|---|---|---|---|---|
| a3-01 | FATAL | CONFIRMED, **MAJOR** | EV-15 / PRS call the 55 % contamination an "equal-photon-budget demonstration"; the code gives Cs one budget and **each** Co line one budget (2 : 1 photons, i.e. about equal decays). Equal total photons would give ~38 % | the "majority" reading holds for about equal activity, not for equal photons; relabel the set-up |
| a3-02 | FATAL | CONFIRMED, MAJOR | = a0-01 | — |
| a3-03 | FATAL | CONFIRMED, **MAJOR** | the `compton-strip` CLI prints R of the **separated** scene only (`scenes[0].R`); PRS PR-NRG-04 attaches R = 0.469 to the co-located recovery, whose R is not recorded. The oracle strip recovers the aggregate Cs count algebraically; the residual comes from the zero floor | co-located recovery (+0.49 % from the saved grids) stands; R's attribution changes |
| a3-04 | FATAL | CONFIRMED, FATAL (number) | EV-23 "live-time corrected … fails past ~150 mSv/h": with the measured 53,660 cps per mSv/h the live fraction reaches 10⁻³ at ~129 mSv/h; at 150 mSv/h the corrected response is ~0.29, not 0.91. No alarm decision is simulated, so over-range coverage of PR-SENS-05 is not shown | D-37 (separate dose counter) stands; the limit and the over-range sentence change |
| a3-05 | MAJOR | CONFIRMED | `aggregate_csco.py` counts the nine empty zero-Co configurations as passing (144 / 144 instead of 135 / 135); the calibration record already excludes them | no |
| a3-06 | MAJOR | CONFIRMED | raw-window false-trust ranges (92–100 %, 46–99 %) omit the five-element scene (75.6 % / 29.2 % low ends) | no (raw gate still unsafe) |
| a3-07 | MAJOR | CONFIRMED | = a0-04 / a0-02 plus study-side silent skips (DeadTime empty stream, Uniformity NaN, NonProportionality zero) | no for present outputs |
| a3-08 | MAJOR | CONFIRMED, MINOR | = a0-09 (LF / CRLF only) | — |
| a3-09 | MAJOR | CONFIRMED | `mixedstrip`'s covering test uses the 1173 keV reference and never calls `RunMixedStrip`; CLI text ("coded decode already splits them", "±few %") contradicts its own ×8 result; old +223 % annotation | EV-15's current numbers stand |
| a3-10 | MAJOR | CONFIRMED | the uniformity "uniform" baseline keeps a 30 % per-channel resolution spread | robustness to added gain spread stands, conditional on that pattern |
| a3-11 … a3-18 | MINOR | CONFIRMED | dead-time "within 1/nTrue" overstated; dose SD and 10° extrema slightly outside quoted bounds, "1 m" imprecise; Cs-under-Co table rounding / direction label; ambient separation universal bound; gap light not conserved at the array edge; cascade docs describe an older emission / footprint; non-proportionality ranges; asymmetric-test gaps | — |

### a4 background — judged 2026-12-30 (Codex `01a2c4d3-4ed3…`, 11:41–12:01; log audit clean, worktree clean)

Family verdicts (auditor): ambient EV-01 sweep / decoder pull and ambient EV-02 FOV *hard to trust*; the other nine
*conditional*. Ledger: 33 mutations (14 killed, 19 survived). Planner checks: EV-34 text, `bias_baseline.py`, the turn-8
report's own qualification ("the 377 conditions whose ideal pull is below 1 mm"), which EV-34 dropped.

| ID | Auditor grade | Planner verdict | Finding | Conclusion changes? |
|---|---|---|---|---|
| a4-01 | FATAL | CONFIRMED, FATAL (bound) | EV-34 "in the 662 keV window and the front-only bound the excess pull is at most 0.73 mm, and ≤ 0.1 mm wherever B/S < 0.1": over the stated population the maximum is 3.11 mm (hand-held 8 mm edge) and 36 conditions exceed 0.1 mm at B/S < 0.1; even with the turn-8 report's dropped "ideal pull < 1 mm" restriction (339 conditions, not 377) five exceed 0.1 mm (max 0.17). "Below B/S ≈ 0.5 the pull stays at the ideal floor" fails at the hand-held edge (B/S 0.39: 0.55 → 5.8 mm) | yes for the bounds and the onset sentence; the source records, PR-SENS-02's false-trust result and EV-35's scoped verdicts stand |
| a4-02 | FATAL | CONFIRMED, **MAJOR** | = a1-13c on the diagonal: summary "at most one 0.5° step", "flag works at every level", "≤ 0.28" hold along x; EV-02's own detailed table already shows 2.5° → 1.5° | x-axis results stand; the general summary changes |
| a4-03 | FATAL | CONFIRMED, **MAJOR** | Findings 64 "of 448 gate entries 438 identical" counts 32 absent ideal trust fields as agreements; measured: 406 / 416 | no (EV-34 gate table and PR-SENS-02 stand) |
| a4-04 | MAJOR | CONFIRMED | = a0-08 (whole-file seed hash blocks the EV-35 rerun) | no |
| a4-05 | MAJOR | CONFIRMED | the gate null thresholds were calibrated with cyclic decoding (default) but the background-shape probe reuses them for non-cyclic searches (39 of 75 regimes); the threshold key has no decoder mode; mean Z differs (e.g. 5.09 vs 3.97) | 75 / 75 under the stated transfer stands; the false-trust limit is not independently shown for non-cyclic searches |
| a4-06 | MAJOR | CONFIRMED | the shield parser zips knees positionally — a "NO useful thickness" line shifts later energies into the wrong slot (latent; all 128 × 3 present) | no |
| a4-07 | MAJOR | CONFIRMED | = a0-04 plus the ambient / gate / background-shape aggregators' unledgered drops | no |
| a4-08 | MAJOR | CONFIRMED | relative antimask study normalises each half-exposure to 200 counts separately; the absolute recipe uses equal live time | ranking and D-19 stand |
| a4-09 | MAJOR | CONFIRMED | "displaced toward its strong side" — BackgroundStudy stores only the unsigned distance | high-background degradation stands; direction unsupported |
| a4-10 | MAJOR | CONFIRMED | "the search statistic is not pulled" — AddGate keeps only booleans, no signed displacement | gate success stands; "no pull" unsupported |
| a4-11 | MAJOR | CONFIRMED | EV-35 RMS is √(mean seed MSE), EV-34's is mean seed RMS; the evidence ran MLEM at 400 iterations while the calibrated factory's default is 120 | EV-35 applies to the 400-iteration variant |
| a4-12 … a4-16 | MINOR | CONFIRMED | ambient RNG stream keys overlap across scenarios; compact EV-34 descriptions (two-step gate move at the edge, 7.0 vs 7.1, 5 m activities, pixel-centre MLEM, zero-field ambiguity); stale historical single-run values; provenance does not bind nested inputs / threshold hash; 19 surviving mutations | — |

### a5 tolerances, thermal and analytic entries — judged 2026-12-30 (Codex, 11:55–12:08; log audit clean, worktree clean)

Family verdicts (auditor): EV-26, EV-27 *trustworthy*; maskfab, align, defects, thermal, EV-24, EV-28 *conditional*.
0 FATAL, 4 MAJOR, 9 MINOR. Planner checks: `MaskFabricationStudy` row construction (`BlockedProb(σ) · 100`, the eff0
guard), `DetectorDefectStudy` row construction (first column = requested percentage).

| ID | Auditor grade | Planner verdict | Finding | Conclusion changes? |
|---|---|---|---|---|
| a5-01 | MAJOR | CONFIRMED | EV-32 "up to 8 % bad pixels" is the requested probability; the eight fixed maps hold 7.12 % on average (7–13 pixels of 144, three maps above 8 %), reused by all 64 seeds | no (repair 1.15 → 0.51 mm stands for those maps); the percentage is nominal |
| a5-02 | MAJOR | CONFIRMED | mask "blocked %" column is the input probability σ/4000; realised blockage is 0.17–3.6 % | no (the gate uses RMS) |
| a5-03 | MAJOR | CONFIRMED | = a0-04 for these families (study NaN / empty paths, no exclusion ledger) | no |
| a5-04 | MAJOR | CONFIRMED | maskfab relative efficiency depends on sweep order despite the comment's promise (latent; the CLI sweep starts at 0) | no |
| a5-05 … a5-13 | MINOR | CONFIRMED | EV-30 common "± 0.06" (true SDs 0.03 / 0.03 / 0.02); no numerical oracle for the mask RMS average / PSR / gate (per-seed-ratio mean 1.277 would fail 1.25 — D-39's ratio of means 1.130 is the right one, but nothing executes it); alignment sign / vector untested; CLI "almost 1 : 1" vs 2.66×; defect y-axis mutation survives; thermal scale mutations survive; thermal doc overstates ambient uniformity; historical single-run CSVs differ from the ensemble (121 of 246 cells); theme-22 secondary figures (79 % vs 78 %, ~30 g vs 68 g, 1.32× / 2.35×) and EV-28's −1.8 vs −1.95 %/°C | — |

### a6 RTL front end — judged 2026-12-30 (Codex, 12:01–12:18; log audit clean, worktree clean)

Family verdicts (auditor): `rtl_multi` *hard to trust*; `rtl_material`, `rtl_peak`, `rtl_pixel`, `rtl_frontend`
*conditional*. All 43 primary evidence numbers match their published precision; the findings are about what the
instruments measure. Planner checks: EV-16 text (it prints 15.9 → 16.3 % yet says "unhurt"), PR-NRG-01 ("without
degrading the 122 keV line").

| ID | Auditor grade | Planner verdict | Finding | Conclusion changes? |
|---|---|---|---|---|
| a6-01 | FATAL | CONFIRMED, **MAJOR** | EV-16 / PR-NRG-01 "without degrading the 122 keV line": the paired width change is +0.37 ± 0.14 pp, worse in 32 / 32 seeds (2.35 % relative); the study's verdict string follows ADC headroom only | the numbers are already printed; the wording "unhurt" / "without degrading" needs an allowance or must say "+0.4 pp"; one-gain headroom stands |
| a6-02 | MAJOR | CONFIRMED | the 122 keV "FWHM" is 2.355 σ of energies in a fixed ±18 keV window that also holds Co-57's 136 keV line; at 662 keV the window is narrower than the injected 7 % FWHM | direction of a6-01 stands, magnitude is not a line FWHM |
| a6-03 | MAJOR | CONFIRMED | the pixel-uniformity raw width uses a fixed 560–760 keV window; five of 25 fixed channels sit outside it (fixture gain SD 13 %, not 15 %) | calibration's improvement (32 / 32) stands; 18.4 % is a window statistic |
| a6-06 | MAJOR | CONFIRMED | the front-end evidence runs at 100 MSPS although the preset is the 125 MSPS AD9648; the shaper comparison runs float CR-RC⁴, not `Waveform.CrrcInt` or the RTL | 6.2 % and the cusp ranking stand for the run set-up |
| a6-07 | MAJOR | CONFIRMED | "intrinsic" / "electronic" runs do not isolate components (ADC noise stays on) | intrinsic broadening still dominant |
| a6-08 | MAJOR | CONFIRMED | 2 Mcps "within 5 %" divides by selected true-photopeak events, not the stream | ordering stands; not throughput |
| a6-09 | MAJOR | CONFIRMED | ADC utilisation "33 %" uses the pulse coefficient; the sampled peak is 0.535 × that → ~18 % | noise budget stands |
| a6-10 | MAJOR | CONFIRMED | `tau_rise_study` asserts an aliasing boundary (< 0.6 samples, 39 MHz) it never measures | measured widths stand |
| a6-11 | MAJOR | CONFIRMED | the historical baseline walk (−42,050 ADC on the retained fixture) comes from cumulative right-shift rounding, not the coefficient approximation alone | local baseline subtraction still justified |
| a6-12 | MAJOR | CONFIRMED | = a0-04 for RTL (GAGG FWHM over 101 of 128); testbench input-open failure exits cleanly and can read as zero detections | recovery efficiencies stand |
| a6-04, a6-05, a6-13 … a6-16 | MINOR | CONFIRMED | pixel plot adds σ and FWHM in quadrature; EV-18 "uniform" keeps resolution spread (= a3-10); arrival quantisation (2 Mcps → 1.98) and greedy timing match, ~1 Mcps limit without a crossing criterion; historical fixtures for reproduce commands; C# test gaps; RTL equivalence records do not validate the Python study instruments, Fmax values are literals without retained STA reports | — |

### a7 readout — judged 2026-12-30 (Codex, 12:09–12:27; log audit clean, worktree clean)

Family verdicts (auditor): studio-readout v1 … v5 *hard to trust*; lab selection / validation / pitch confirmation,
offer-cost reduction, readout-field v1 / v2 *conditional*; the Findings 71 comparison pilot *trustworthy*. Ledger: 29
mutations (18 killed, 11 survived). Planner checks: `DefaultRandom.Key` (seed in the high word) and the probes'
`int Seed(...) => unchecked((int)DefaultRandom.Key(seed, …))` in `probe/`, `probe-v4/`, `probe-v5/`; EV-36's result text.

| ID | Auditor grade | Planner verdict | Finding | Conclusion changes? |
|---|---|---|---|---|
| a7-01 | FATAL | CONFIRMED, FATAL | the Studio readout probes (v1 … v5 and both budget probes) derive integer seeds by truncating the 64-bit key to its low word — the **outer seed is discarded**: every outer seed uses the same optical table (seed 1), calibration transport (102), held-out transport (110) and imaging-trial seeds; only the full-key `Rng` streams vary. The lab `ReadoutStudy` mixes the full key and is unaffected | yes — the "independent 32-seed qualification" and the eight-cluster imaging uncertainty behind the Studio offers are not what EV-36 / Findings 69 / rule-v2 describe; the eight offers and four refusals reproduce from the retained data, whether any would change is unknown; DirectCrystal stays the default |
| a7-02 | FATAL | CONFIRMED, **MAJOR** | EV-36 "36 % of 662 keV photopeak events are placed at the light centroid of a multi-crystal history": the instrument measures disagreement with the direct assignment over all in-window events (35.9 %); the joint "multi-crystal and at the light centroid" is never counted | the 36 % disagreement stands; reword the attribution |
| a7-03 | MAJOR | CONFIRMED | pile-up mispositioning (1.6 % / 4.3 %) is a product of two rates with different denominators and an event-level SE | Sum50 selection stands |
| a7-04 | MAJOR | CONFIRMED | the lab aggregator / confirmation can publish a shortened population under the full family identity; missing metric SE read as 0 | committed decision stands (16 / 32 / 32 complete) |
| a7-05 | MAJOR | CONFIRMED | the field recipes use consecutive outer seeds with stream offsets that overlap across purposes (80 assignments, 20 distinct seeds) | count identities and checks stand; independence argument incomplete |
| a7-06 | MAJOR | CONFIRMED | Studio diagnostic aggregation does not reconcile its populations; a declared unavailable cost can block an otherwise valid offer record | no current offer changes |
| a7-07 … a7-12 | MINOR | CONFIRMED | Findings 70 BSR ratio aggregation unit; EV-36 "fixed before the data" omits amendment A1; lab vs Studio full-energy definitions differ; diffuse-0.96 numbers not retained; 11 surviving mutations; tie-break by sorted order | — |

### Follow-ups — progress

- 2026-12-30 **F2 + F3 done** (uncommitted): EV-01 … EV-04, EV-07 … EV-09, EV-11, EV-12, EV-15 … EV-18, EV-23, EV-32 … EV-36
  corrected; PR-NRG-01 (measured value + allowance open), PR-NRG-04, PR-IMG-08, PR-SENS-05; LIM-01, LIM-02, LIM-08;
  Overview; D-60 and the open PR-NRG-01 allowance in Decisions; Evidence §9 row and the 2026-12-30 change table;
  Findings theme 72 and in-place markers (themes 9-adjacent depth, 27, 30, 50, 54, 56, 62, 64). Calibration records
  `--check` passes; no VV → AGENTS / PLAN links.
- 2026-12-30 **F1 DOI done** (implementer: the session — cause known, small; red-before test + one mutation, as the
  rule asks): `DoiParallaxStudy.TryPixel` floors instead of truncating; the cyclic shift is taken modulo one period.
  New test `TryPixel_DropsPointsOutsideEitherEdge_AndKeepsTheEdgePixels` red before the fix (point at −6.3 mm landed in
  pixel 0), green after; mutation "remove the period wrap" → existing test red (30 mm shift −18.128). Re-measured `doi`
  over 64 seeds (12:46:43–12:47:12, 64 / 64 ok, dirty tree recorded in provenance) → `results/doi-v2-summary.json`;
  `samples/doi.csv` regenerated. 9 mm: 0.159 / 0.301 / 0.540 / 0.539 mm (5 / 10 / 20 / 30 mm) — EV-13's "below the grid
  step" no longer holds. The 6 mm row moves in decoder steps (0 / 0 / 0.856 / 0.877), as it did before the fix.
- Studio readout (a7-01): rerun cost not yet measured.

### F4 + F5 — specification for the implementer (Codex, worktree `C:\gw\gcam-f4`, branch `todo56-f4`)

Implementer: Codex (several files, the evidence pipeline — maker and checker separated). Turn 1 = F4, turn 2 = F5, one
conversation. Items cite the judged findings above.

**F4 — pipeline (no change to any committed result file):**

| # | File | Change | Finding |
|---|---|---|---|
| 1 | `samples/evidence/aggregate.py` `parse_cli` mixedfield / mixediso | parse only the result table's rows (after its header line), never the scene description line | a0-02 |
| 2 | `NoiseStudy.ToCsv` + `aggregate.py` sub-mm gate | gate on an unrounded RMS: write `rms_error_mm` round-trip (`R`); for legacy 3-decimal runs a value within half a unit of the threshold is counted under `noise/submm_ambiguous/<n>`, not as pass or fail | a0-03 |
| 3 | `aggregate.py` `Ensemble.add` | record exclusions by reason (unparseable, non-finite) per key; identical duplicates counted, conflicting duplicates refused; the ledger goes into the `--json` summary and, with `--write-results`, a new `results/aggregate_exclusions.csv` | a0-04 |
| 4 | `aggregate.py` `summarise` | SD (and half-sample SDs) empty, not 0, when N ≤ 1 | a0-05 |
| 5 | `aggregate.py` `main` | `--write-results` together with `--family` is refused | a0-06 |
| 6 | `run_seeds.py` `jobs_for`, `aggregate.py` `check_complete` | refuse a slice with fewer than N seeds or duplicate seeds | a0-07 |
| 7 | `aggregate.py` shield | parse each knee with its energy label; "NO useful thickness" becomes an exclusion for that energy; a NaN directional knee likewise | a4-06 |
| 8 | `cascade_fit.py` `poisson_fit` | refuse an all-zero response; report non-convergence after the iteration limit as an error, never a result | a0-10 |
| 9 | `ambient/aggregate_csco.py` | count `PassesOnePercent` over informative configurations only and print both counts | a3-05 |
| 10 | `run_seeds.py` | verify the manifest's configuration hashes for probe families too; a mismatch that disappears under LF ↔ CRLF normalisation is reported as line-ending-only, not refused | a0-09 |
| 11 | background-shape probes | accept the current `seeds.json` when the seed lists the probe uses match a canonical hash pinned in a new sidecar `background-shape/pinned-v1-seedlists.json`, computed from `git show 41009d4:samples/evidence/seeds.json`; the whole-file check stays the first test | a0-08 |
| 12 | `MaskFabricationStudy` | the relative efficiency uses the σ = 0 row wherever it sits in the sweep, and refuses a sweep without it | a5-04 |
| 13 | `DepthDesignStudy.EffectiveRangeMm` + `depthdesign` CLI | document and name what it returns (the first crossing; flag a non-monotonic curve); print the rank-13 → 29 comparison only when a rank-29 result exists | a2-06 |

Not in F4: the readout-preset probes (frozen recipes; a fixed seed derivation belongs to a new probe version if the
re-qualification is run).

**F5 — known-answer tests (asymmetric, oracle outside the code; each must fail under the named mutation):**
`aggregate.py` parsers, derived gates, `summarise`, the exclusion ledger (a0-11); `cascade_fit.poisson_fit` on a
synthetic Poisson set with a known slope (a0-11); `Stat.cs` against M11–M13 (a0-12); MLEM resolution threshold 0.25 →
0.40 and peak-width scale (a2-17); mixed-field match distance and one-to-one matching (a2-17); angular-resolution point
RMS denominator, both axes, assignment radius, intensity ratio, vertical FWHM (a1-15); maskfab gate as the ratio of
seed means with the 40 µm case (a5-06); dose live-fraction resolution floor 10⁻³ (a3-04 M19–M22); alignment sign and
vector norm (a5-07); the detector-defect radial RMS with both axes (a5-09).
- 2026-12-30 **F4 + F5 done** (implementer Codex `gpt-6.1-sol`, one conversation `01a2c512-9bc3-…`, three turns in
  `C:\gw\gcam-f4`; log audits clean). Turn 1: F4 items 1–13 with red-before evidence each. Turn 2: F5 known-answer
  tests (29 mutation runs, all caught) and item 14, the stop file. Turn 3: the three pytest modules converted to stdlib
  unittest (CI has no pytest). Planner verification: a smoke run of mixediso / mixedfield / shield / noise with the
  turn-1 build (table rows match7 / match8 only, knees per energy, gate and ledger correct); planner mutations SD 0 at
  N ≤ 1, stop check disabled, legacy-gate disabled — each turned tests red; 29 xUnit + 27 unittest pass on the merged
  tree; catalog 260 units; calibration records pass. Planner changes on top: the tests' temp folders use the platform
  temp directory (Linux CI has no TEMP) and are removed at exit; catalog entries; a CI job `evidence-pipeline` (NumPy
  only); `samples/evidence/README.md`. Codex commit `f26d5d5` (trailer Codex). No recorded number changed.

