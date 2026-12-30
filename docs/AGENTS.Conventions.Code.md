# AGENTS.Conventions.Code — C#, XAML, test and commit conventions

Scope: all C# and XAML in `src/` and `tests/`; the test, harness and probe rules below apply to any language and
location (scripts, `samples/`, scratch probes); commit conventions. Engine-specific rules (e.g. cloning configs) stay in
[AGENTS.md](../AGENTS.md#notes--gotchas); Studio layering rules are in [DESIGN.Architecture](DESIGN.Architecture.md).

## Naming: the same dotted hierarchy everywhere

Documents (`DESIGN.Typography`), resource keys (`Brush.Bg.Canvas`, `Text.Label`) and projects
(`Gcam.Studio.Core`) all read **general → specific, separated by `.`**:

| Thing | Pattern | Examples |
|---|---|---|
| Project / assembly / namespace | `Gcam.<Area>[.<Layer>]` | `Gcam.Simulation`, `Gcam.Studio.Core`, `Gcam.Studio.Core.ViewModels` |
| XAML resource key | `<Kind>.<Group>[.<Variant>]` | `Brush.Accent.Hover`, `Color.Bg.Surface`, `Pad.Panel`, `Gap.Field`, `Size.Control`, `Text.PanelTitle`, `Button.Primary` |
| Document | `KEYWORD.Section[.Sub].md` | see [AGENTS.Conventions.Docs](AGENTS.Conventions.Docs.md) |

Resource key kinds: `Color`, `Brush`, `Space`, `Pad` (padding), `Gap` (margin), `Size`, `Radius`, `Border`,
`Font`, `FontSize`, `Text` (text roles), and the control name for keyed control styles (`Button.Icon`).

## C#

| Topic | Convention |
|---|---|
| Files | one top-level type per file, file name = type name; **file-scoped namespaces**; nullable and implicit usings on (`Directory.Build.props`) |
| Names | PascalCase types / members / constants; `_camelCase` private fields; `I` prefix for interfaces; `Async` suffix on awaitable methods (except generated command methods) |
| Types | `sealed` by default; `record` / `record struct` for immutable data (`ImagingResult`, `Vec2`); primary constructors for small private types |
| Units | in the name when not obvious: `DistanceMm`, `ActivityUCi`, `EnergyKeV`, `ReconStepMm` |
| Members | expression bodies for one-liners; guard clauses (`ArgumentNullException.ThrowIfNull`) at public entry points |
| Async | pass `CancellationToken` through; CPU-bound work via `Task.Run` in a **service**, never in a ViewModel; report progress with `IProgress<T>` |
| Errors | throw for programmer errors; catch at the boundary that can show them (the ViewModel turns failures into `State = Failed`) |
| Comments | explain **why**, not what; XML `<summary>` on public types and non-obvious members; keep the physics reasoning next to the code it justifies |
| Literals | no magic numbers without a name or a comment (`CheckInterval = 4096 // photons between progress checks`) |

## MVVM (Studio)

- ViewModels use CommunityToolkit.Mvvm source generators: `[ObservableProperty] private T _name;`,
  `[RelayCommand]` on a private method, `[NotifyPropertyChangedFor]` / `[NotifyCanExecuteChangedFor]` for
  dependents, `partial void On<Name>Changed` for clamping.
- Commands that can be cancelled use `[RelayCommand(IncludeCancelCommand = true)]` and take a
  `CancellationToken`.
- ViewModels depend on **contracts** (`IAcquisitionService`, `IThemeService`) injected through the constructor;
  no `new` of services, no static singletons.
- Nothing in `Gcam.Studio.Core` may reference WPF (enforced: it targets plain `net9.0`).

## XAML

- Views: code-behind contains only `InitializeComponent()` — see [DESIGN.ViewLayer](DESIGN.ViewLayer.md#view-vs-code-behind).
- No literal colours, sizes, paddings or margins in views; colours via `DynamicResource Brush.*`, everything
  else via `StaticResource` keys from `Themes/`.
- Text through a role style (`Style="{StaticResource Text.Label}"`).
- `x:Name` only when something references the element (`ElementName` bindings, code).
- Every interactive element has an accessible name that **contains its visible label** (WCAG 2.5.3). Set
  `AutomationProperties.Name` only where the content can't serve — icon glyphs ("+", "−") and custom surfaces;
  custom surfaces also get `HelpText`. Reasons for this and every other rule: [AGENTS.Rationale](AGENTS.Rationale.md).
- Anything a UI test drives or reads gets `AutomationProperties.AutomationId` — PascalCase, by meaning
  (`StartAcquisition`, `ResetAcquisition`, `ToolDistance`, `FloodView`), unique in the window. Tests select by ID, never by name.
- Don't set `AutomationProperties.Name` on a text element (`TextBlock`): its text *is* its name, and a fixed name
  hides it from screen readers. List rows get their name from the item (`ItemContainerStyle`), or a reader hears
  the ViewModel's type name.
- Attribute order: `x:Name` / `Grid.*` / `DockPanel.Dock` → content & bindings → style → layout (size, margin)
  → automation. Long elements wrap one logical group per line.

## Tests (xUnit)

| Topic | Convention |
|---|---|
| Method name | `Subject_ExpectedBehaviour[_Condition]` in PascalCase segments: `ZoomAt_KeepsAnchorPointFixed`, `Stop_KeepsAcquiredData_ReenablesEditing` |
| Class | `<TypeUnderTest>Tests`, one file per class under test |
| Doubles | hand-written fakes for contracts (`FakeSimulation`, `FakeTheme`), no mocking library |
| Physics tests | assert invariants with tolerances that are justified in a comment, and seed every RNG; statistical tolerances use the k·σ helpers in `tests/Gcam.Tests/Harness/Stat.cs` so they follow the sample size, and shared geometries come from `Harness/Rigs.cs` (loaded from `samples/`) |
| Layers | `Gcam.Studio.Tests` references `Gcam.Studio.Core` only — if a test needs WPF, the logic is in the wrong layer. `Gcam.Studio.Services.Tests` tests the service against the real engine, still without WPF |
| Desktop UI tests | `tests/Gcam.Studio.UiTests`: `[DesktopFact]`, skipped unless `GCAM_UI_TESTS=1`; their oracles have plain `[Fact]` tests that always run ([AGENTS.UiAutomation](AGENTS.UiAutomation.md)) |
| Measurement code | studies, evidence probes, aggregators and the oracles that judge numbers follow [AGENTS.Conventions.Measurement](AGENTS.Conventions.Measurement.md) (count ledger, asymmetric oracle, one mutation tried) |
| Skips are not passes | a run that reports only skipped cases, or zero cases, has not passed; count case outcomes, not a runner's summary counters |
| Clean-up | a failure in clean-up (`finally`, `Dispose`, fixture teardown) never hides the body's failure, and state left over after clean-up fails the test that left it — otherwise the next test fails on someone else's state |
| A mutation check | when a check is broken on purpose (a reverted fix, `GCAM_UI_BREAK_VERDICT=1`, an instrument mutation), first assert that the breakage was applied, then that the test went red at the corrupted assertion (not by a timeout); undo it from a copy taken before, never by `git checkout` over another session's uncommitted changes |
| Flaky or "pre-existing" | "load", "intermittent" and "already failing on main" are hypotheses: judge them only after the failure rate on the same build is measured by repetition, conditions are compared with the reference run, or a bisect has run — one probe never decides "product defect" vs "test defect" (AN-18 was a fixture-only race in the test, fixed by running those tests on one thread). "It passed before" is evidence only after the earlier build's failure rate is known |
| Comparing two trees | to decide "did this change break or slow it" by running two worktrees side by side, add a **control** worktree whose code equals the base and interleave the order — folders differ in speed, and a timing-sensitive test can split on the folder alone |

### Which tests earn their place

Before writing or running a test, a guard, a harness or a probe, answer four questions; one "no" means it is not
written or not run (the same rule as for measurements: ask which decision it can change).

| # | Question | Example of a "no" |
|---|---|---|
| 1 | **What does it protect?** — can you name the requirement (SR / PR), the physics invariant or the rule it guards | an instrument built only to run another instrument |
| 2 | **Is it the only thing that catches it?** — not already caught by the compiler, a layer boundary or another feature test | a second test of an input format the feature test's refusal table already covers |
| 3 | **Is a red result readable?** — does a failure read at once as "this guarantee is gone", without breaking on every refactor | an assertion on how many times a log line was written |
| 4 | **Is the cost proportionate?** — run time (desktop, full engine, long seeds) and upkeep against what it guards | a desktop scenario for logic a ViewModel test already pins |

**Size and lifetime of the harness.**
- **One layer per guarantee.** A guarantee is tested at the lowest layer that catches it — engine / Core unit < service
  against the real engine < offscreen render < desktop UI. A test in a higher layer exists only for a defect visible only
  there (threading, layout, the real window); when the same assertion sits in two layers, the higher one goes.
- **Size signal (not a gate).** When closing a task, the plan's record states the growth of product lines and of test
  lines; if test growth exceeds **1.5×** product growth, one line says why.
- **Lifetime.** A one-off probe or measurement script lives outside the repository (the task's scratch folder), not in
  `tests/` or `samples/`. A harness whose study is closed leaves the regular run (CI, `dotnet test`) and is deleted unless
  its plan names a condition for reopening it.
- **Shrinking.** Existing tests are never deleted wholesale by this rule: the task that edits a file re-asks the four
  questions for it, or a clean-up task the author sets chooses by evidence (static candidates, covered lines, mutations,
  layer duplicates) and writes each removal's reason in its plan. A test guarding a physics invariant is removed only
  after a mutation shows another test still catches it.

## Commits

- Subject: `<Area>: <imperative summary>` ≤ 72 chars — areas used so far: `Studio`, `Docs`, `WPF`, `Backlog`,
  `Polish`, or a theme/feature name.
- Body: what changed and **why**, wrapped at ~80; note bugs found along the way and how they were verified;
  end with the test totals when tests changed.
- Docs that describe the change go in the same commit ([AGENTS.Conventions.Docs](AGENTS.Conventions.Docs.md#keeping-docs-in-sync)).
- Author identity is the repository's public GitHub identity (repo-local `user.email`, a `noreply` address).
- **Trailers name the agents that actually wrote the commit's content** (author, 2026-12-30): who made a change and who
  verified it is what an independent-verification claim rests on.
  - written by Claude (the planner or a substitute implementer): `Co-Authored-By: Claude <model> <noreply@anthropic.com>`
    (the model that wrote it);
  - written by Codex: `Co-Authored-By: Codex (gpt-6.3-astra)` (the model that wrote it — earlier commits name `gpt-6.1-sol`);
  - written by both: both lines. Never put another agent's trailer on its behalf.
- No "verified" trailer: verification results go into the plan's record (with the commit hash once committed), and a
  later independent review is recorded there too. History is not rewritten to fix trailers.
- No claude.ai session or conversation URL (no `Claude-Session:` line) in a commit, PR or file — the repository is public.
