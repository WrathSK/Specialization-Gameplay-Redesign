# Specialization tests

Document Owner: Codex

## Select tests by task

1. Read [Authority](../Specialization/Workflow/Authority.json) → [Status CURRENT](../Specialization/Status/Specialization_P0_Status.md#current-authoritative-state) → the requested manifest → the relevant validation and exit contract. This is the maintained task-specific test entry; this README does not duplicate a changing build/test queue.
2. Prepare Python 3 and only the dependencies required by those tests. Use `PYTHONDONTWRITEBYTECODE=1`. New refactor simulations use `lupa.lua51.LuaRuntime`; retained historical suites may require `lupa.lua55.LuaRuntime`; workflow helper checks use standard library only.
3. Run targeted tests and relevant subsystem regressions at [W0004 risk depth](../Specialization/Workflow/README.md#w0004-v1--quota-efficient-validation-policy). Old broad wrappers are optional scoped regression, not the default suite.
4. [Test_Catalog.json](Test_Catalog.json) classifies retained legacy entry/support roles; it is not an exhaustive dynamic inventory. Current task manifests remain the test selection authority.

| Purpose | Selection and result |
|---|---|
| Current contract | Run the affected real modules and relevant tests. Use [CurrentGameplay](#current-gameplay-regression) for its named coverage. Report skips, failures and incomplete prerequisites explicitly. |
| Historical regression or counterexample | Keep the original assertions and identify the old contract, exact revision and fixture. Explain supersession and compare against the matching baseline before attributing a regression. Report historical non-passes separately. An unexplained new failure stays open. |
| Release acceptance | Verify the candidate package and approved profiles, player actions and saves under the [release scope](../Specialization/Workflow/README.md#build-and-acceptance-scope). A development run cannot certify a different package or a native outcome. |

Use [trigger evidence](../Specialization/Workflow/README.md#audit-findings-and-trigger-evidence) to record which modules ran, which native responses or orders were injected, and what was actually observed. Report each set of results separately and avoid adding overlapping checks. For example, [B580 at S1244](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/88f5e73dcf3291655d55c76732ddbd7cfd3a25b9/Specialization/Status/Specialization_P0_Status.md#b580-plan) records overlapping current and targeted checks, a separate historical comparison and pending native verification.

### Meaning on individual Great Works

Run `python3 -B -m unittest test_meaning_by_work` with the dependencies above, `DevelopmentTests` on `PYTHONPATH`, and the two pinned databases used in the candidate comparison. The [suite](test_meaning_by_work.py) exercises the production collection and city writer, separate Culture sources, same-count theme and slot changes, transfer, reload and all 92 old IDs. The gallery double checks both languages. It supplies the original Culture subtotal and verifies the visible total and each work's contribution through III and IV. Its Lua cases run in CurrentGameplay. The separate `Profiles` check verifies both databases. Only [in-game testing](../Specialization/Status/Playtest_Backlog.md#meaning-work-trial) can establish player settlement and actual rendering.

### Local candidate comparison

Use a Python environment with Lupa and Lua 5.1, the verified `SPC_OFFICIAL_DB` and `SPC_HD_DB` snapshots, and Git history containing `4f26050`. Run `python3 -B -m unittest DevelopmentTests.test_release_candidate` for the [package checks](test_release_candidate.py) and the [builder](../tools/README.md#local-cleanup-candidate) for the paired run. Run [CurrentGameplay](#current-gameplay-regression) separately on develop, including enabled, disabled and faulty observers.

The [comparison](release_profile.py) runs the same named tests in two fresh processes. One has the full physical package. The other has only the verified ZIP contents. The Research summary fixture reads two historical SQL definitions from Git. Both current packages use their own Lua, XML, SQL and modinfo. Production fixtures explicitly omit the log listener and diagnostic readout. The development-only trace assertion for the returned training source stays in CurrentGameplay.

The paired run checks load paths, every retained UI entry under its applicable simulated base, startup, first report failure and next request, placement and activity, network receipts, investment and same-build reload cases. It also checks both ordered localization tables and the official full and HD scoped SQL replays. The recorded IDs and results must match, with no skips. Actual rendering, engine timing, cold starts and Owner acceptance remain separate.

### Replaying historical audit cases

Use the original commit to reproduce a historical assertion. For the audit before [B604](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/6691101c), the comparison point is [1dc7cb0f](https://github.com/WrathSK/Specialization-Gameplay-Redesign/tree/1dc7cb0f4058ad8eac49da0511136baac1b671c9). Keep historical results separate from CurrentGameplay even when method names overlap.

| Earlier assumption | Current check |
|---|---|
| A successful level read could omit a value. The B557 Guidance model rejected levels outside 0–4 and PU06b sent an undefined ACTIVE to ReputationUse. | [Producer coverage](test_trusted_levels.py) and [Guidance delivery](test_research_guidance_unknown_source.py) exercise real read failures. [Commerce](test_network_commerce_contracts.py) holds the installed effect and blocks configuration before using reputation. The same suite checks the three independent Guidance building errors. |
| A partially filled level table represented an unreadable network role. | [Effect receipts](test_network_effect_fact_receipts.py) distinguish a thrown read with a known Store foundation from an unidentified role. [Repeated proof](test_pu03_delivery.py) establishes the same directed routes before comparing versions. |
| Research Infrastructure paid D per specialist. | [D0069](../Specialization/Design/Research.md#科研基础设施合并能力) pays 4 + D. [Ordered receipts](test_ordered_audit_receipts.py) require 7 → 10, three bit changes, two laboratory writes and no outstanding delivery. |
| One missing district source wrote a failure into multiple first histories. | [Source attribution](test_pu07_source_attribution.py) checks the session stop, unchanged city records, fixed Claim candidates and the unproven reload boundary. |
| A second Start silently replaced a running collection service. | [Runtime composition](../Mod/RuntimeComposition.lua) owns startup. End the old service before a new lifetime. [Collection reports](test_collection_reports.py) check that observation cannot retire a real ticket. |

For the [restructuring panel](test_pu02_restructuring_ui.py), the 18 Actions cases use simulated controls. To run the same cases with pinned panel fragments, set `SPC_UNIT_PANEL_LUA` to the official UnitPanel.lua beside UnitPanel.xml and `SPC_HD_UNIT_PANEL_LUA` to the HD DL_UnitPanel.lua. Run `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=DevelopmentTests python3 -m unittest test_pu02_restructuring_ui.Actions test_pu02_restructuring_ui.NativePanelFragments`. The fixture verifies all three hashes before using the external fragments. A skip leaves that profile unverified.

### Testing optional diagnostics

For a change to an observer dependency or removal, run the [isolation check](../Specialization/Architecture/Specialization_v0.1_Architecture.md#diagnostic-isolation) with the actual affected entry points. Omit the optional files and dedicated registrations in a disposable fixture. Do not edit production modules, the external installation or frozen inputs to make the comparison work. If a test loader models missing imports by raising or returning no module, identify which behaviors ran. Never count optional-off alone as removal. A mixed module with startup, reference, error or cleanup duties needs a responsibility review before removal.

### Tool checks

For context-helper maintenance: `PYTHONDONTWRITEBYTECODE=1 python3 DevelopmentTests/test_context_helper.py`, then `context.py check/self-test <active batch>` as relevant. These checks do not run gameplay tests.

For deployment-tool changes only, `test_deployment.py` exercises temporary directories, never live runtime. Deployment itself follows the separate authorized workflow.

## Current gameplay regression

From the repository root, run `PYTHONDONTWRITEBYTECODE=1 python3 DevelopmentTests/run_refactor.py --stage CurrentGameplay`. Use the Lupa 2.8 and read-only database setup under [Environment and dependencies](#environment-and-dependencies). The first reference run used the fixed B413 HD database.

The [Expedition training cases](test_expedition_training_source_loss.py) use the actual city Store, team save cell, training controller and production UI with two Culture IV cities. Run `python3 -m unittest test_expedition_training_source_loss` with DevelopmentTests on the import path. They distinguish a verified handover from a missing city, and absence of a team from an unreadable unit or unidentified off-map spy. Native handover timing remains a playtest observation.

The [investment notice cases](test_investment_network_notice.py) cover a mixed city, bounded transport failure, recovery, strict signatures and both localized panels. For the HD Harbor chain and official absence, also run `python3 -m unittest test_effective_building_tiers` with the two pinned databases specified in that module.

The [named cases](refactor_selection.json) exercise current city acquisition and Claim, Crew cancellation and one-time delivery, network and investment gates, contract settlement across reload, and representative Research, Culture and Industry effects. The selection requires every named case to actually pass. A skip, a duplicate selection, or a registered counterexample cannot satisfy this gate. Each run emits its source and input digests and the location of its local evidence. Use the subsystem tests for changes outside these paths.

Run each stage in a fresh Python process. The [Lua profile](refactor_lua.py) reads `_VERSION` at construction and records one entry per VM under `lua_versions_by_test`. The environment summary counts instances, so one test can contribute several. Only the named source, packaging and SQL checks in `current_non_lua` may run without a VM. Every other current case must create at least one Lua 5.1 VM. Unattributed, mixed or wrong-version executions fail this gate. Current fixtures select 5.1 at their own construction sites. Historical selections retain their own engines. Run `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=DevelopmentTests python3 -m unittest test_refactor_lua test_refactor_evidence` for the runner checks.

The [cold-load scenarios](test_current_cold_effects.py) require all six installed effects to match the saved values throughout a simulated same-build reload. They check the first load, idle events and the first reliable reconciliation, including zero unnecessary effect writes, confirmed exits and incomplete investment records. The B531 comparison and its earlier recovery-only gate are recorded in [Status](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Status/Specialization_P0_Status.md#same-build-cold-effect-continuity--s1131). Native timing and payouts require game evidence.

The [three-domain settlement test](test_capital_settlement.py) records each Treasury call, restores the signed contracts in a fresh Lua 5.1 VM and checks the exact debit and credit receipts against the quoted terms. It uses the B244 simulated binary32 Capital Property boundary. The [historical case](test_b244_capital_storage.py) still sums floating-point amounts in Lua table iteration order, which can differ from the observed payment order. Preserve that case for historical comparison. The current test uses no extra monetary tolerance.

Keep old stage selections with their original assertions. For example, the B126 Free City exclusion can be reproduced at `4dfa12b63322c074d00be34202b7e7d65878cc38`. Current conquest and Claim use the subsequently accepted ownership rules.

### Reception and capital investment

Run `PYTHONDONTWRITEBYTECODE=1 python3 DevelopmentTests/run_refactor.py --stage NetworkReceptionCapital` for the [C2 cases](test_reception_capital.py) alone. All 15 are required in `CurrentGameplay` too. Both selections require normal passes under Lua 5.1. The [B580 baseline](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/0706227bd24ab1be38a7ad82f3ab9a8119fee5de/DevelopmentTests/test_reception_capital.py) recorded two open failures and three controls. Its counterexample registrations retired with B581.

The cases exercise the production project-list action, Gameplay request and publication fragments, route sender, commercial effects and capital panel. A single-city switch or content comparison can advance the full network revision while Commerce retains the current domestic proof. Check unrelated quotes and work counts, mixed worker changes, a changed capital source, player-wide content changes, retained costs and effects, and exact debit receipts. City facts, controls, delivery, treasury and storage are doubles. The tests deliberately delay replies, interleave confirmation and refuse registration to check existing boundaries. They measure installed carriers and simulated payments. Native timing and settlement require game evidence.

### Network delivery and reception costs

Run `PYTHONDONTWRITEBYTECODE=1 python3 DevelopmentTests/run_refactor.py --stage NetworkResearchReceipts` for the [Research and reception cases](test_network_research_receipts.py). Compare the same district change before and after a publication with an unrelated Industry fact pending. Strict transactions must still wait. Only a successful Research writer that visited the original city on the current publication can cover its own earlier work. Repeat with an unreadable Research source, negative route evidence, a changed identity and an intervening invalidation.

Check cold and stale inputs separately from an injected broken view. The latter must leave an error and an outstanding cost delivery. The fixture explicitly wakes that delivery after restoring the view. It does not establish a native event order or the ability to click while waiting.

### Capital diagnostic isolation

Run `PYTHONDONTWRITEBYTECODE=1 python3 DevelopmentTests/run_refactor.py --stage CapitalIsolation` for the [D1 cases](test_capital_isolation.py). All 20 also run under Lua 5.1 in `CurrentGameplay`. The Gameplay check removes CapitalInvestmentDiagnostics from a temporary in-memory manifest and exercises both throwing and silent missing imports. The empty catalogue lets us compare startup status, load and the next turn. It cannot establish that every other service starts with a real game catalogue.

The populated Capital and Store fixture can omit both CapitalInvestmentDiagnostics and ExpeditionTrainingDiagnostics, including their registration. Compare the same operations with normal, disabled and faulty observers. Check views, first causes, actual transfers, saved history, no replay on reload and the panel's paused state. Cities, native calls, delivery and storage are simulated. Other owners still import the shared logger. Do not apply the two-file removal result to the whole package.

Older tests that inspect field differences now attach the observer and compare its entries with the separate business result. When loading a historical Capital service that calls the old formatter, use the formatter from the same revision. Keep the historical transaction assertions and exact Property checks intact.

### Shared diagnostic isolation

Run `PYTHONDONTWRITEBYTECODE=1 python3 DevelopmentTests/run_refactor.py --stage SharedDiagnostics` for the [D2 cases](test_shared_diagnostics.py). They also run under Lua 5.1 in `CurrentGameplay`. Build catalogue rows in memory from the configured read-only database. Omit the shared trace from the manifest in memory. Exercise both missing include outcomes at the package entry and omit registration in the service fixtures. Preserve the same business sources and inputs in each comparison.

Check Industry history across a fresh VM, templates and Study, Crew receipts, standardization, wonder effects, specialist support and restructuring. Compare a failing observer with a genuine failed ledger readback.

Use current routes for Network and Culture. In the queued sender test compare an exact receipt with a payload whose last two routes disagree with its advertised fingerprint. The historical S5C2 sender sample still pairs those reversed routes with the current fingerprint. Verify that a pending proof prevents new transactions, keeps already installed effects and yields to the next confirmed change. Check the overdue warning, commercial turn reads, capital and development receipts, capacity replies and presentation failure details separately. These are local contract and removal checks. They do not establish native timing or the frequency of any injected fault.

Exercise the actual Expedition, production panel, city presentation, capacity preview and background route entry scripts. Keep the native controls and HD adapters as explicit test doubles. Compare both birth and completion orders, queue output shape, source loss, cold read, one-time travel, sleep and release, drafts and shutdown. The observer may sample published training state but cannot initiate a load. Verify no population subscription without the observer and no automatic resend after uncertain delivery.

For the combined removal also omit ReadinessSummary, CarrierHealthTrace, CapitalInvestmentDiagnostics and EventTimingDiagnostics from both manifest lists. The 63 production startup records must stay identical. This check leaves the mixed duties in Probe intact. It proves the simulated package cases only.

### Production services and removable diagnostics

Run `PYTHONDONTWRITEBYTECODE=1 python3 DevelopmentTests/run_refactor.py --stage RuntimeIsolation` for the [D3 cases](test_runtime_isolation.py). The same cases are required in CurrentGameplay under Lua 5.1. Use the existing environment and read-only database instructions below.

Compare the real sender, receiver, event delivery, worker scopes, write invalidation and GC controls. Force a single error in the observer and separately exercise an engine write that applies and then throws. Check the original exception, revision and lock release, saved wonder history after reload, the next change and enabled metrics. The two missing import modes use a manifest with the optional file removed from both lists. Failure injection tests isolation, without estimating the probability of native errors.

For UI logs, exercise actual GPP and Dialogue initializers with logging enabled, disabled, omitted and failing at construction or emission. Check the original cause after recovery. Failed city deliveries keep their scope for the existing three attempts. A different city then merges with that work until a successful delivery. Dialogue retains its two retries and replaces a stale input on a new revision. The worker fixture loads the real package entry to cover the production failure formatter.

For the [production split](test_runtime_isolation.py), load [RuntimeCore](../Mod/RuntimeCore.lua) at the Gameplay entry and the 19 UI roots in `UI_ROOTS`, including the Great Works screen extension. Gameplay also loads [SelectedCityReports](../Mod/SelectedCityReports.lua). Test Probe alone, then remove every module in `OBSERVERS` from both manifest lists and both UI pairs in `DEDICATED` with their AddUserInterfaces actions. The package exists only in memory. Both missing import modes forbid preloaded replacements. Keep the production scripts identical across profiles.

Check all 63 startup records, route acknowledgement, consecutive worker changes, native write errors and GC. Compare production panel startup and shutdown under HD, stock and Heroes base doubles, including a control removing only CrewCompletionDiagnostics. Connect actual specialist and culture buttons to Gameplay with synchronous scalar transport. Compare tokens, visible replies, history reads, pending and confirmed data, a failed worker read and the next request. This covers the handlers with simulated native inputs. It leaves rendering, native timing, settlement and release packaging open.

[Insight report cases](test_culture_insights_report.py) in RuntimeIsolation and CurrentGameplay reload simulated saved records through the real Store. Check an authoritative empty history, 192 valid entries and isolation of a malformed or oversized record without writes. Compare an unavailable result with an injected internal failure through the panel. Exercise worker and focus delivery and consecutive audits with each optional observation failing at RuntimeCore.

## Narrow Pre-U5 review gate

**Historical selection.** Use this procedure for the named pre-U5 comparison with its matching source and fixtures. Current testing starts at [Select tests by task](#select-tests-by-task). The limits below describe that checkpoint.

Run `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<lupa-environment>:DevelopmentTests python3.14 DevelopmentTests/run_pre_u5_review.py` from the repository root. Lupa2.8 must provide Lua51 and Lua55;the runner uses Lua51 and verifies repository test-module origins. All execution/compatibility steps are versioned here;no ignored runner or external DB is required. The entry includes the affected S7c FrozenD6 and CommerceFallback regressions;it fails selection if the frozen-source case or current16→15 reputation assertion is omitted. It does not claim every reverse-index or historical test passes. The shared fixture conditionally exposes ReputationInput only when its actual current or frozen model provides that protocol;historical assertions are unchanged. The existing numeric Capital fixture adapter applies only to the explicitly listed B245 Receipts/Guards and PU06a MoneyReceipts;current protocol tests run without it. Original business assertions remain unchanged. `--before` requires eight defect counterexamples against fixed B412 `b862242` to fail;that result is a baseline characterization,not a gameplay PASS. Each invocation writes a unique ignored artifact with environment,commands,actual closure,raw failures,source digest and limitations. Original B245 historical whole-file/old-quote comparisons and its obsolete UI fixture remain NOT_PASS and are not covered by this gate;current PU06c UI/terms tests are selected. Native Crew attribution remains OPEN.

## Refactor program runner

`PYTHONDONTWRITEBYTECODE=1 python3 DevelopmentTests/run_refactor.py --stage S5d4d2` illustrates the runner with a historical stage. Use `--stage CurrentGameplay` for the current selection. It writes a unique complete artifact and stdout/stderr under ignored `local/refactor/<stage>-<run-id>/` and prints a compact review section; explicit `--output` must also stay in this ignored area and cannot overwrite prior evidence. `refactor_selection.json` still owns cases, reverse index, reviewed alarms and OPEN pre-refactor counterexamples. Unexpected failures, widened alarms, changed inputs during the run or an unretired now-passing counterexample fail the runner; do not weaken assertions or refresh the baseline to hide failure.

Git keeps the concise batch result required by [evidence policy](../Specialization/Workflow/README.md#verification-evidence-storage--accepted-2026-10-24), not the expanded inherited execution matrix. Use `python3 DevelopmentTests/refactor_evidence.py summary local/refactor/<run>/closure.json --baseline local/refactor/<prior>/closure.json` for changed measurements plus results/limits/artifact locator and hash. Verify a recoverable source binding after commit with `python3 DevelopmentTests/refactor_evidence.py source local/refactor/<run>/closure.json --commit HEAD`; the recorded Mod/DevelopmentTests/tools digest must match. Dirty parent HEAD alone is not the tested snapshot. The local manifest identifies those source bytes, not all external/environment inputs; neither it nor a hash is a permanent backup. Unique irreplaceable/long-lived evidence needs a separately identified durable archive. Full artifacts preserve actual executed versus observed/fragment/prefix boundaries and failure traces; completeness is not full function/path coverage.

[Historical Closure index](../Specialization/Status/Validation/Results/Refactor_Closure_History.md) preserves the approved31 original paths/commits/hashes and enumerates old frozen relative-link exceptions. `PYTHONDONTWRITEBYTECODE=1 python3 DevelopmentTests/refactor_evidence.py history` verifies original Git blobs; add `--extract <exact-filename>` to recover into ignored local history without overwriting. A shallow checkout may need the named historical objects first; the helper never fetches or changes history automatically. The deleted JSON files are evidence outputs, not current test/deployment/recovery inputs.

Evidence-tool checks only: `PYTHONDONTWRITEBYTECODE=1 python3 DevelopmentTests/test_refactor_evidence.py` (temporary fixture repositories; no gameplay/native/external DB/deployment tests). Current progress/results remain in Status.

## B234 Industry baseline and retirement

`test_b234_standardization.py` uses actual Lua and the configured read-only HD database copied into memory. It covers support readiness, self/network holders, typed targets, UNKNOWN/reference/exit, exact old-writer removal and failure isolation. Current inherited suites and the two excluded historical package-stamp checks are listed in the [B234 result](../Specialization/Status/Validation/Results/Specialization_B234_Industry_Standardization_Local.md). No whole-history runner or game launch; native construction remains a separate user gate. `context.py` registers `P0-H` as a task choice without changing selector/schema/check behavior.

## Environment and dependencies

Provide the external Civ VI/HD-generated database through `SPC_DEBUG_GAMEPLAY_DB` or ignored `local/config.json` (see root template). It is opened mode=ro and backed up into memory; never edited or copied into this repository. SQL integration checks require this external database; Lua-only model tests and deployment tests do not. Install Lupa into a local environment as needed; no game assets or Python environment is vendored. `requirements-test.txt` records the expected distribution (2.8 from the existing installation directory); existing package metadata is incomplete, so fresh installation is not claimed validated. Historical suites use lua55; the refactor profile verifies Lua5.1. A fresh temporary Lupa2.8 installation was verified for B272; no environment is vendored.

On this machine (2026-11-25): Lupa 2.8 from `requirements-test.txt` lives in the ignored `local/py314-lupa` environment, so run tests with `PATH=$PWD/local/py314-lupa/bin:$PATH`. Do not install it under `/private/tmp`, which macOS clears. Both checkouts' ignored `local/config.json` set `debug_gameplay_db` to the pinned HD regression database (SHA256 prefix `d483b5f2`) in the B413 evidence folder. The live game cache is rewritten on every launch with that session's mods and is used only when a check targets the current native assembly; pass it explicitly through `SPC_DEBUG_GAMEPLAY_DB`.

### 旧商路鼓舞的退出验证

`python3 -m unittest test_network_boost_retirement` 在 DevelopmentTests 导入路径下验证两端商路系数、巨作读档清理、城市退出与临时安装目录的换包／回滚。数据库用例使用本页环境装配所列的 `SPC_OFFICIAL_DB` 和 `SPC_HD_DB`，只写内存副本。官方环境对照两份完整 SQL 装配，HD 对照固定原生库与相关 SQL 重放。旧数据、生成器及只适用于旧包的测试可从 develop 提交 `ef7cbd44ddcd2148799d6a9a7c54d903316e07cf` 按原路径取回，例如 `git show ef7cbd44:Mod/Data/NetworkBoost.sql`。

### Eight retired import-only Lua scripts (B536)

The current Expedition, production UI and Great Work readers run without the old experiments. Run `python3 -m unittest test_import_only_retirement test_expedition_gate test_expedition_spy_gate test_p0_panel_current_layout test_o7_legacy_panel_cleanup.LegacyPanelCleanup` using the [local environment](#environment-and-dependencies). The B536 package transition test uses disposable install directories. It checks the exact eight removals, rejected shorter/longer lists and restoration. Run that version-specific comparison from the B536 source. CurrentGameplay also exercises the current Spy-based team with archived source loading forbidden.

All eight originals are retrievable at published develop commit `421e6f8828c8ed2cefca2b5fad189505f4fce363`. From the repository root, use `git show 421e6f8828c8ed2cefca2b5fad189505f4fce363:Mod/DistrictPrecisionProbe.lua`, substituting the appropriate original path from the table. Git can also export the whole matching package with `git archive 421e6f8828c8ed2cefca2b5fad189505f4fce363 Mod`.

| Experiment | Original paths under `Mod/` | Historical validation |
|---|---|---|
| District yield precision | `DistrictPrecisionProbe.lua`, `DistrictPrecisionRead.lua` | The [original precision script](test_district_precision_probe.py) checks a historical build stamp, controls, DB and a Git base. Use its B082 fix tree `8a163f2045c432f9c15877656187ba9a5eaeacea`. |
| Non-Spy Expedition gate/window | `ExpeditionGate.lua`, `UI/ExpeditionGateWindow.lua` | Historical Gate and window assertions retrieve their old code. Eight-art-unit and package-version assertions use their own B212 and B223 packages. The current Spy team uses only the shared simulation setup. |
| Expedition movement comparison | `ExpeditionMovementProbe.lua`, `UI/ExpeditionMovementProbe.lua`, `UI/ExpeditionMovementProbe.xml` | B576 retired the Gate lock, its probe methods and the orphan layout. The movement comparison `test_expedition_movement_probe.py` runs from the B575 tree `688635d565ab1ad3afcfcdd7404df9a5b324f09b` or earlier. |
| City identity observer | `UI/CityIdentityEvidence.lua` | The [old/new panel comparison](test_o7_legacy_panel_cleanup.py) installs the observer only on its historical side. The standalone [E1 experiment](test_p0_e1_experiment.py) belongs with its early city experiment and controls (published B092 tree `cbf99b38894621fa345d68bb2ae4ba7df2b409be`). |
| Per-work basis prototype | `UI/GreatWorkBasis.lua` | The [B058 basis script](test_b058_boost_gw_basis.py) also requires the former integer-boost generator and matching historical package. The B060 checkpoint `3382d7d9291052790a08e35b27e74c916316f17a` preserves the script, generator and source. |

The standalone B058, B082 and E1 scripts have additional historical inputs. Their original whole-stage runs are outside the B536 acceptance count.

## Historical tests and models

Other retained Python scripts are historical, version-specific regression evidence unless selected by the current task contract for a specific regression. Their original paths/assertions are preserved; some require external historical snapshots and old manifests and are not portable current entry points. Do not batch-run and rewrite them until green. Offline Lua models describe preparation, not implemented gameplay. `test_gpp.py`, `test_discovery.py`, `collect_gpp_log.py` belong to CityGPPProbe and are deliberately excluded.

The historical city registration scripts are available at published commit `ac7b0cf86c45c46d7c4160f8aedd42c8a3a4e5c4`. The shared Store fixture retrieves their exact bytes for the two-city adapter. For old standalone tests that read them from `Mod/`, use the original test baseline or that published tree when it matches the test's other prerequisites. Use the [historical retirement record](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Status/Specialization_P0_Status.md#retire-the-detached-city-registration-files--s1079) for the actual package absence and rollback evidence.

Results mean LOCAL_SIMULATION_PASS (local simulation), never USER_GAME_TEST_PASS. No game launch or GUI automation. Use no-bytecode mode. Deployment tests operate only in temporary directories and never touch the game runtime.

## Historical Architecture v2 Batch B (B071.98, develop only)

`PYTHONDONTWRITEBYTECODE=1 python3 DevelopmentTests/test_arch_v2_batch_b.py`

Requires Lupa lua55; this runner preserves A/B069 assertions with an in-memory manifest-stamp adaptation, runs actual Discount/Bridge/Counters, and compares 168 full output cases against both Git baselines (79281ff, d1ac666). Keep that history available; no network/game access or deployment. Covers cold/warm derives, unknown/withdrawal, reentry, mutation and player/epoch isolation. Standalone A test retains its historical modinfo97 assertion; use this B entry for that historical batch.

## Historical B072.99 instrumentation (develop, no deployment)

Run `python3 DevelopmentTests/test_runtime_audit.py` and `python3 DevelopmentTests/test_runtime_audit_regression.py` with the same no-bytecode/Lupa environment. File tests use TemporaryDirectory only. Regression wraps B/A/B069 version assertions for99 without changing historical tests. Covers1M increments,10k turns,8×4MiB ring, capability/failure gates, duplicate turns and real Network output/counter ON/OFF equivalence. Does not verify Civ VI exposes standard Lua io/os; native gate remains required before a long-play logging claim.

## Architecture v2 C2 — B075.102 (historical entry)

`test_arch_v2_c2.py`: actual Copy/Industry UI+Gameplay transport, pending10k, duplicate/stale/reference/load, bounded timeout/throwing transport, temporary hold/confirmed retirement; 63 B074 carrier-map comparisons including Industry Lv3; Copy precision unchanged. Includes D1/C1/A/B/B069 regression with in-memory build stamp adjustment only. Lupa lua55; no DB/game/deployment. Example local dependency: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/tmp/spc-b069-python /opt/homebrew/bin/python3.14 DevelopmentTests/test_arch_v2_c2.py`.

## Architecture v2 D1 — B074.101 (historical entry)

`test_arch_v2_d1.py`: Lupa lua55, actual Discount/Network/Standardization modules with mock native events. 10k generic pulses, 1/2/4/8 city scaling, 39 B073 output cases, C1 lifecycle and A/B/B069 network regression. C1 fixture explicit fact mutations are marked dirty for D1; historical B consumer count assertions run with the historical consumer. Historical test files remain unchanged. No deployment/DB, no memory-causation claim. See Architecture/v2/Batch_D1_Discount_Propagation.md for counter meanings and local interpreter command.

## Architecture v2 C1 — B073.100 (historical entry)

`PYTHONDONTWRITEBYTECODE=1 python3 DevelopmentTests/test_arch_v2_c1.py`

Requires Lupa lua55. Actual Discount UI/Gameplay mocked transport/native permissions,200k pending notifications,bounded retry/epoch/withdrawal and12 normal B071 comparisons. Runs A/B/B069 and runtime-audit equivalence via in-memory stamp-only adaptation to100; preserves historical tests. No DB/game/deployment. The local installed Lupa2.8 currently resides outside the repository; use an interpreter compatible with that installation. C1 does not optimize generic Audit/C² scans.

## Historical Architecture v2 D2 — B076.103

Run `PYTHONDONTWRITEBYTECODE=1 python3 DevelopmentTests/test_arch_v2_d2.py` with Lupa lua55 (local validated environment: `PYTHONPATH=/tmp/spc-b069-python /opt/homebrew/bin/python3.14`). At that checkpoint: actual Lua, 1728 B075 carrier maps, nonzero Commerce source changes, Great Work scenarios,10k idle/UI stress,1/2/4/8 scaling,30k published-view queries. Includes C2/C1/D1/A/B/B069; in-memory historical build/scheduling adaptations are explicit, frozen test files unchanged. Git baseline5dc6221 and older regression commits must remain available locally. No DB/game/network/deployment needed. LOCAL_SIMULATION_PASS only. See Architecture/v2/Batch_D2_Runtime_Propagation.md.

## P0-B2 Lv2 qualification

`test_p0_b2.py` actual Lua housing/GPP + P0-A capture/ontology, SQL41/48, four professions × ACTIVE/workers, catalog50, unknown/withdraw/load,10k idle/turn guards,1/2/4/8 scaling, combined read-only diagnostic. `test_p0_b2_regression.py` runs frozen B1/P0-A/A–D2 with explicit B2 version/byte/diagnostic-fixture adaptations; no historical assertions silently removed. Use the documented Lua55/Lupa environment. Native Housing/GPP/pillage timing remains user-game validation, not local PASS.

## B082 district precision native probe

`test_district_precision_probe.py` verifies isolated explicit control/cleanup, UI idle, SQL in read-only external DB's memory copy and exact runtime scope. `test_district_precision_regression.py` runs P0-C and earlier protected suites with explicit probe-file/version adaptations; historical tests remain unchanged. Native district decimal retention remains USER_GAME_TEST_REQUIRED, not inferred from SQLite or mock floats. Use the Lua55/Lupa environment above.

## Historical B051 wrapper / repository fixtures

`test_b051_all_districts.py` wraps `test_b051_background_fix.py` and `test_b051_copy_yields.py` with the historical version67 stamp. It is not today's default test entry; do not invoke old wrappers against a new version assuming compatibility. Seven byte-comparison baselines remain in `Fixtures/B051-before-copy/`, with provenance/hash; no DevelopmentBackups dependency for that historical wrapper. Historical tests and assertions are retained, not rewritten to make an all-history run green.

Missing dependencies are reported as NOT_RUN with the reason, never as PASS. External DB-dependent paths require the configured database; Git-baseline tests require their exact commits locally; Lupa-dependent tests require lua55. Do not weaken assertions or fetch/copy game assets to hide an unavailable prerequisite. Local simulation never certifies native engine behavior.

## Expedition suites (B202–B212 local environment)

The historical S0567 run used Python 3.14 and Lupa 2.8 (lua55) with a read-only `SPC_DEBUG_GAMEPLAY_DB`. For a comparable run, select the matching revision, configure the [local environment](#environment-and-dependencies) and run from `DevelopmentTests` with bytecode disabled.

`python3.14 -m unittest $(ls test_expedition_*.py | sed 's/\.py$//') test_dialogue_projects test_store_write_boundaries`

At S0567 this gave 783 PASS. Several legacy script-style suites (e.g. `test_b100`–`test_b127`, `test_b130`–`b133`, `test_b137`, `test_b144`, `test_p0_e2*`) already failed at that checkpoint. B212 left them unchanged. Compare against the exact baseline and fixtures before attributing a regression.



## B241 Capital Investment

`test_b241_capital.py` and `test_b241_capital_ui.py` exercise actual model/Store/service/network/UI with explicit Treasury/control doubles and the existing read-only DB fixture. Run together with the109 B239/B240 Commerce checks using the documented Lupa environment;155 distinct tests pass at this checkpoint. Fractional-double success is not native fractional-Gold evidence. The new normal production action and single midterm cold-load/settlement flow are in the [B241 result](../Specialization/Status/Validation/Results/Specialization_B241_Capital_Local.md). No full historical gameplay regression is required.

## B242 Capital failure diagnostics

`test_b242_capital_diagnostics.py` exercises actual Store/service failure stages, bounded readback projection, original code preservation, paused UI and unchanged collector parsing. Combine with B241 and the current B239/B240 modules plus17 applicable `StoreWriteBoundaries` cases:194 tests PASS. The historical `test_ordinary_age_write_cost_and_per_value_baseline` uses a pre-B169 schema and already fails four subcases on B241's institutionTurns; keep it unchanged, and use B242's explicit B241/current per-value and Property-count comparison for this delta. See [B242 result](../Specialization/Status/Validation/Results/Specialization_B242_Capital_Diagnostics_Local.md). No native precision, performance or signing claim.
