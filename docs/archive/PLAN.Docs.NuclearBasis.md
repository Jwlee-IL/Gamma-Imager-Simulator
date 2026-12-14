# PLAN.Docs.NuclearBasis — software records on an IEC/IEEE 60880 basis, and the repository's new name

Scope: TODO-55. Re-base the GCAM Studio software records (SRS, SDS, V&V) from IEC 62304, the medical-device software
standard, to IEC/IEEE 60880:2026, the nuclear one, and rename the GitHub repository to `Gamma-Imager-Simulator`.
Not covered: the engine, the RTL, product code, and any claim of compliance.

Status: **done 2026-12-14.** The author accepted P1–P5 ("수용. 진행해") and approved the commit, the new edition, the push
and the GitHub rename ("포트폴리오 수정은 별도로. 1,2 승인."). Documents `41b3f3f`, software-set edition `2026-12-13-1`
(`0f7ad65`, `check` passing, CI green); the author renamed the repository to `Gamma-Imager-Simulator` on GitHub, and the
README badges and the `origin` URL followed. Step 6 (portfolio) is outside this repository and handled separately.

## The author's decisions (2026-12-12)

| Question | Decision | Reason |
|---|---|---|
| Standard | IEC 62304 → IEC 60880 | none stated |
| Edition | IEC/IEEE 60880:2026 (Edition 1.0, 2026-10), which cancels and replaces IEC 60880:2006 | recommendation accepted ("셋 다 수용.") |
| Repository name | `Gamma-Imager-Simulator` | recommendation accepted: "gamma camera" reads as a hospital scanner; a standard's number in the name would read as a certification |
| Application | GCAM Studio only, as today | recommendation accepted: the engine would need its own SRS and SDS |

**No purchase is planned.** The author questioned paying for the standard and then supplied the free EVS preview. The
preview gives the full contents list, the introduction and the start of the scope; **the requirement text was not read**.
The documents say so, and nothing in them may state what a clause requires beyond its title and the published scope. The
preview is copyrighted: it is not committed, and only clause numbers and titles are cited.

## What exists (checked in the files)

- IEC 62304 is named on 10 lines of 6 living documents: `README.md`, `AGENTS.md`, `VV.Gcam.Overview`, `VV.Studio` (4),
  `VV.Studio.SRS` (2), `VV.Studio.SDS` (1).
- 14 headings carry 62304 clause numbers (6 in the SDS, 7 in the SRS, 1 in VV.Studio), and 5 links target anchors
  built from them (`VV.Studio.SDS` 561, `VV.Studio.SRS` 27 and 284, `VV.Studio` 174 and 183).
- Safety class B, with a note that the demo itself would be class A, is in `VV.Studio` §1 and the SRS at-a-glance.
- The SDS §4 SOUP table had no row for PDFsharp-WPF 6.2.4, which `src/Gcam.Studio` references: an existing gap.
- `samples/docs/software_model.py` reads the SRS, SDS, VV.Studio and four annexes by file name. No test of the generator
  pins a 62304 heading.
- `software_set.py check` already refuses edition `2026-10-23-1` as stale, because `ee6c14d` edited `VV.Studio.md` after
  it. It is not a CI check; an edition records its own date.
- The repository name appears in living files only in the two badge links of `README.md` (lines 3–4).

## Clause map (titles from the 2026 contents list)

| IEC 62304 today | IEC/IEEE 60880:2026 | Where | Work |
|---|---|---|---|
| Safety class B | Scope: category A, assigned by IEC 61226 | VV.Studio §1 | rewrite (P1) |
| §5.2 requirements | 5 Software requirements definition | SRS | re-map |
| §5.3, §5.4 design | 6 Software design and implementation; Annex A | SDS | re-map |
| §5.5 unit verification | 7 Software verification | VV.Studio §4 | re-map |
| §5.6 integration | 8 Software aspects of system integration | VV.Studio §4 | re-map |
| §5.7 system testing | 9 Software aspects of system validation testing | VV.Studio §4, §5 | re-map |
| SOUP | 14 Qualification of pre-developed software (PDS) | SDS §4 | rename; add PDFsharp; state what was and was not evaluated |
| §7 risk management | no clause of its own; system level is IEC 61513 | VV.Studio §6, SRS §6 | keep the table as the project's own hazard input |
| §9 problem resolution | 8.5, 9.3 Fault resolution procedures; 11.4 Anomaly reporting | VV.Studio §6 | re-map |
| — | 4.3–4.6 approach, management, quality assurance plan, configuration management | new | write from existing practice |
| — | 7.2.1, 8.2, 9.1 verification, integration, validation plans | new | write from existing practice |
| — | 5.2 Self-supervision, 5.3 Periodic testing | SRS | state what exists, otherwise a gap |
| — | 10 System installation | new | not applicable: no installer, no site |
| — | 11.1–11.3 Software modification | new | describe the commit and re-verification rules |
| — | 12 Defences against common cause failure | new | not applicable: no redundant safety channel |
| — | 13 Acceptance of software tools | new | list the tools, AI coding agents included, and how each output is checked |

Outside the standard, by its own introduction or scope: programmable logic (IEC 62566, IEC 62566-2), so the RTL stays
out; cybersecurity (IEC 62645), so `SR-SEC` is mapped to no 60880 clause.

## Decisions on the form (proposed by the planner, accepted by the author 2026-12-12)

| # | Question | Decision |
|---|---|---|
| P1 | How is the category stated? | "No category is assigned: GCAM Studio performs no nuclear-plant safety function. The category A standard is used as a structural reference only. No compliance is claimed." Class B and its argument go |
| P2 | Where do clause numbers live? | in one clause map in `VV.Studio`; headings lose them, so the next change of basis breaks no anchor |
| P3 | Where does the new content go? | one new document, `VV.Studio.Plan.md`, with a deviations table |
| P4 | Is it in the generated document set? | yes, as a further annex of the VVR; a small generator change with its test |
| P5 | Is the README title changed? | "gamma camera" → "gamma imager" in the title, first paragraph and GitHub description; `Gcam` and GCAM Studio stay |

Deviations known now, to be stated rather than explained away: one author, so no independent verification team; records
written after the code; requirement text not read; pre-developed software and tools used without a qualification.

## Steps

1. **Re-map** the six living documents: terms, clause map, headings, the five links, the PDFsharp row.
2. **Write** `VV.Studio.Plan.md` from what the repository does today. A missing practice is a gap, never a new claim. Being
   a `VV.*` document it links no `AGENTS.*` page (D-35).
3. **Record** D-59 in `VV.Gcam.Decisions`; index the new document in `AGENTS.md`, `README.md` and the Overview.
4. **Generator** (P4), then a new software-set edition from a clean tree, reusing milestone M4. No desktop run.
5. **Rename**, on the author's go at that moment: the GitHub repository, then the README badges and the `origin` URL in one
   sitting. The local folder and the `Gcam.*` code names stay, because worktrees and session memory hold the folder path.
   The owner part of the URL is unchanged, so the per-account git identity rule still matches.
6. **Outside this repository**, each on the author's go: portfolio links (`_data/portfolio.yml` 198, `_data/resume.yml` 110)
   and its PDF. The IEC 62304 entries there describe other work and stay.

## Done when

- No living document names IEC 62304 except D-59 and this task's records; every relative link and anchor in the changed
  documents resolves.
- Every clause number used matches the 2026 contents list, and no text claims compliance or states an unread requirement.
- `SR-`, `SU-`, `VAL-` and `AN-` IDs are unchanged; `check-catalog`, `check --archives` and the generator's tests pass.
- The new edition passes `check`; CI and both badges work under the new name.

## Not here

- Committed editions, milestones M1–M4, `VV.Studio.History` and `docs/archive` keep their IEC 62304 wording: they record
  what was true then.
- A category B / C mapping (IEC 62138), engine records, and any change to product code or tests of Studio.
