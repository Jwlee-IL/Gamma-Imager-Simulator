# docs — which document to read first

Every document here is named `KEYWORD.Section.md`, and the keyword says what kind of document it is. This page only
points the way; nothing is moved.

| You are | Start with | Then |
|---|---|---|
| Reviewing the project quickly (recruiter, hiring manager) | the repository [README](../README.md) — what it is, the headline results, a 10-minute tour | [VV.Gcam.Overview](VV.Gcam.Overview.md) |
| A physics or instrumentation specialist | [PAPER.ko.md](PAPER.ko.md) — the physics write-up (Korean, expert and plain tiers) | [VV.Gcam.Evidence](VV.Gcam.Evidence.md) — every simulated number with its conditions and reproduce command |
| A software developer | [DESIGN.Architecture](DESIGN.Architecture.md) — the viewer's layers | [AGENTS.md](../AGENTS.md) — the engine's pipeline and solution layout |
| An FPGA / RTL developer | [rtl/README.md](../rtl/README.md) — the SystemVerilog front end and its cocotb benches | [VV.Gcam.Evidence](VV.Gcam.Evidence.md) EV-16 … EV-21 |
| Quality / verification | [VV.Gcam.Overview](VV.Gcam.Overview.md) — the requirement set on one page | the [software documentation set](deliverables/software/2026-12-13-1/INDEX.md) and [VV.Tests](VV.Tests.md) |
| A user of the viewer | [MANUAL.Studio](manual/editions/2026-10-17-1/MANUAL.Studio.md) (also PDF / Word) | [VV.Gcam.Limitations](VV.Gcam.Limitations.md) — what the concept cannot do |
| A contributor or a coding agent | [AGENTS.md](../AGENTS.md) — the index of every working document | [AGENTS.Conventions.Docs](AGENTS.Conventions.Docs.md), [AGENTS.Planning](AGENTS.Planning.md) |

## What the keywords mean

| Keyword | Kind | Example |
|---|---|---|
| `VV` | verification and validation: user and product requirements, evidence, decisions, limitations, the viewer's software records, tests — self-contained, written for a reviewer | [VV.Gcam.PRS](VV.Gcam.PRS.md) |
| `DESIGN` | how the viewer is designed | [DESIGN.Controls](DESIGN.Controls.md) |
| `HW` | the readout electronics the simulator models (illustrative) | [HW.Readout](HW.Readout.md) |
| `MANUAL` | the generated user manual (in `manual/editions/<id>/`) | — |
| `PAPER` | write-ups for readers | [PAPER.ko.md](PAPER.ko.md) |
| `AGENTS` | how work is done here: conventions, results log, task lists — for contributors and coding agents | [AGENTS.Findings](AGENTS.Findings.md) |
| `PLAN` | plans of open tasks; finished ones in [archive/](archive/README.md) | — |

Generated deliverables (the software documentation set, manual editions) are committed whole and never edited by hand;
a correction is a new edition.
