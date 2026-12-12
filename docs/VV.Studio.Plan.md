# VV.Studio.Plan — how GCAM Studio is developed, verified and changed

Scope: the project plans of GCAM Studio — development approach, quality assurance, configuration management,
verification planning, modification, tools — as the repository works today, and where that differs from the reference
standard. Not covered: what Studio must do ([SRS](VV.Studio.SRS.md)), its design ([SDS](VV.Studio.SDS.md)), the
results ([VV.Studio](VV.Studio.md)), the simulation engine and the RTL.

**At a glance**
- The reference standard is IEC/IEEE 60880:2026; the [clause map](VV.Studio.md#clause-map) ties it to these records.
  **No compliance is claimed**, and its requirement text was not read.
- One author decides and accepts; AI coding agents plan, write and check. There is **no independent verification team**.
- Every behaviour change carries its requirement, design allocation, trace row and test in one commit.
- Formal test results come only from retained runner records of one named commit, archived as a milestone.
- Tools and pre-developed software are used **without a qualification**; §8 says how each output is checked instead.
- §10 lists every known deviation in one table.

## 1. Purpose and status

This page was written on 2026-12-12, after the software and after most of its records. It describes practice that can be
seen in the repository; it does not introduce a new one. A practice that is missing is written as missing (§10).

## 2. Development approach

Work is done in tasks, one purpose each. A task that changes behaviour normally goes through these stages:

| Stage | Output | Check before the next stage |
|---|---|---|
| Plan | a written plan: what exists in the code, decisions, steps, done-criteria | statements about the code are read in the code |
| Plan review | a written review by a second agent | corrections adopted, or rejected with a reason |
| Requirements and design | SRS rows, SDS allocation | each requirement has a unit that meets it |
| Implementation | code and unit tests | build and tests pass |
| Verification | re-run by the planner, not only by the implementer; the trace row | §6 |
| Record | results and anomalies in the V&V pages | the author's word to commit |

Small corrections skip the separate plan and review. The first requirements were written after the code
([SRS §8](VV.Studio.SRS.md#8-re-evaluation)), so the order above describes later work, not the origin.

## 3. Project management

| Role | Who | Does |
|---|---|---|
| Author | one person, the repository owner | sets priorities, takes product decisions ([decision log](VV.Gcam.Decisions.md)), allows each desktop run, says when to commit and publish |
| Planner | an AI coding agent | writes plans and records, reviews the implementation, re-runs the verification |
| Implementer | a second AI coding agent, or a separate session of the first | reviews the plan, writes code and tests, reports results |

The planner and the implementer check each other, but both work for the same author and may share the same blind
spots. Their agreement is not independent verification. There is no schedule, budget or training plan.

## 4. Quality assurance

| Rule | How it is enforced |
|---|---|
| Layering: logic without a UI stack, one entry point to the engine | by the compiler, through target frameworks and project references (SR-ARCH-01, -02, -04; exception AN-08) |
| Requirement, design allocation, trace row and test change in one commit | by review |
| IDs (`SR-`, `SU-`, `VAL-`, `AN-`, `D-`) are never reused or renumbered | by review |
| Every test class states its purpose, oracle and tolerance in the [test catalog](VV.Tests.md) | by a check in continuous integration (CI): a class without an entry fails |
| Archived test records replay to the same bytes | by a check in CI |
| Build warnings are counted and published | visible in a badge; a warning does not fail the build |

There is no separate quality assurance function, no audit and no measured code coverage target.

## 5. Configuration management

| Item | How it is identified |
|---|---|
| Source, requirements, design and records | one git repository; a commit names a state of all of them |
| Built application | a SHA-256 fingerprint of the deployed files; builds do not embed the commit, so an unchanged source in the same folder gives the same fingerprint |
| Shipped model inputs (ambient spectrum, readout offer record) | by SHA-256, compiled into the application |
| Test results | a milestone folder with runner output, hashes and the commit tested |
| Manual and document editions | dated folders that are never changed after publication; a correction is a new edition |
| Third-party packages | exact direct versions in the project files ([SDS §4](VV.Studio.SDS.md#4-pre-developed-software-and-required-platform)) |

Larger tasks are developed on a branch and merged; small ones are committed to the main branch. The main branch is not
protected on the server: CI runs after a push and reports, it does not prevent the push. There is no release
number, no tagged release and no installer. The .NET SDK version and indirect packages are not pinned.

## 6. Verification, integration and validation

| Level | Plan | Passes when | Runs |
|---|---|---|---|
| Unit verification | each rule of a unit tested alone, with fakes | exact or stated tolerance from the catalog | every CI run |
| Integration | view models together; Studio services against the real engine | the same; a physics tolerance follows from the counting statistics where that is possible | every CI run; long numerical checks are opt-in |
| Offscreen rendering | views drawn without a window, in both themes | layout assertions pass; images are looked at | opt-in |
| System validation | the running application driven with real pointer and key input, scenarios in [VV.Studio §5](VV.Studio.md#5-validation) | the result equals a value computed independently of the application, and the run's video passes its machine check | opt-in, on a free desktop, allowed by the author each time |

Integration is incremental: every push to the main branch builds the whole solution, so there is no separate integration phase and no
separate integration report. The reports are [VV.Tests.Results](VV.Tests.Results.md) (generated from the newest
milestone) and the dated records in [VV.Studio.History](VV.Studio.History.md). A test that did not run is
reported as not executed, never as passed. Validation uses simulated sources only; no measurement with a real
detector exists.

## 7. Modification and anomalies

- **Request.** The author asks for a change, or a failed check or a review finding raises it. There is no separate
  request form; the task's plan holds the reason and the scope.
- **Impact.** The plan names the requirements and units touched. A withdrawn requirement keeps its row.
- **Re-verification.** The whole automated suite runs again; desktop scenarios are re-run for the parts affected.
- **Anomalies.** A problem found during verification gets an `AN-` ID in
  [VV.Studio §6](VV.Studio.md#anomalies-and-gaps) with its effect and plan, and stays there after it is closed.
- **Failed results stay.** A failed test in an archived milestone is not replaced by a later pass; AN-18 is an example.
- **Field reports.** None: no user outside the project reports problems through a defined channel.

## 8. Tools

No tool has been qualified. The last column says what would reveal a wrong output.

| Tool | Used for | How its output is checked |
|---|---|---|
| .NET SDK and C# compiler | building the application | the test suites run the built code |
| xUnit, .NET test SDK | running C# tests | counts are reconciled with the catalog, so a class that silently stops running is found |
| AI coding agents (Claude, Codex) | plans, code, tests, documents | build and tests, review by the other agent, the author's acceptance; errors common to both agents can remain |
| UI test harness (own code) | desktop scenarios, video recording and checks | its oracles have their own tests; a deliberately corrupted expectation must fail |
| Test-record scripts (own Python code) | collecting and reporting results | unit tests and a self-test with planted defects |
| Document and manual generators (own Python code) | Word, PDF and HTML editions | the text of every block is compared with its source |
| Microsoft Edge, Mermaid 11.4.1 | printing PDF, drawing diagrams | the PDF text is read back; the script is fixed by hash |
| git, GitHub Actions | history and CI | none beyond their own integrity checks |

## 9. Clauses without a counterpart

| Subject | Why there is none |
|---|---|
| System installation | Studio is started from its build output. There is no installer, no plant and no site to install on |
| Defences against common cause failure | there are no redundant channels: one program, one computer, no protective action |
| Periodic testing in operation | Studio has no operating duty between sessions ([SRS](VV.Studio.SRS.md#self-supervision-and-periodic-testing)) |

## 10. Deviations from the reference standard

A deviation here is a known distance from the subject a clause covers, judged by its title; the clause numbers are
in the [clause map](VV.Studio.md#clause-map). The requirement text was not read, so this list cannot be complete.

| Subject | State in this project |
|---|---|
| Whole standard | only the contents list, introduction and scope were read |
| Development approach | the first requirements and design records were written after the code |
| Project management | one author in every deciding role; no schedule or resource plan |
| Quality assurance | no separate function, no audit |
| Configuration management | main branch not protected, no numbered release, SDK and indirect packages not pinned |
| Self-supervision | failed runs and wrong model inputs are caught; no watchdog or integrity monitoring |
| Design and implementation | Annex A was not compared with the code |
| Verification | no independent verification team; no structural coverage measured |
| System integration | no separate integration report |
| System validation | simulated data only; VAL-07 and VAL-08 open, VAL-05 partial |
| Tools | none qualified |
| Pre-developed software | none qualified; suppliers' quality and operating experience not evaluated |
