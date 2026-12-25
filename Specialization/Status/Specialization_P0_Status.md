# Specialization P0 Status

Document Owner: Codex
Status Revision: S1261
Implementation Build: develop B588.616 / modinfo616. Installed temporary B580.608 / modinfo608. Stable B528.555 / modinfo555.
Architecture Revision Reviewed: A0203
Design Revision Reviewed: D0078
Latest Accepted Design Revision: D0078
Design Sync State: D0078_SOURCE_SELF_EFFECT_ACCEPTED
Work State: NETWORK_RECEIPTS_AUTHORIZED

## CURRENT AUTHORITATIVE STATE

| Area | Current state |
|---|---|
| Objective | [4A and 4B](#network-research-receipts) cover network waiting and completion of research updates after [D3](#d3-isolation). |
| Source and installation | Develop B588.616 / modinfo616 is **not deployed**. The last verified temporary installation remains B580.608 / modinfo608 from [bf187b47](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/bf187b471bc1935b3fc53285d87167a5a730f697). Stable main B528.555 / modinfo555. |
| Recovery | Active receipt at installation was `B580.608-bf187b4-playtest.json` (`DEVELOP_ACTIVE`). Recheck live bytes and the stable backup before any authorized change. [Installation record](#b580-plan) · [Restore procedure](../Architecture/Playtest_Workflow.md#temporary-development-deployment-and-restoration) |
| Owner test | No immediate Owner action for 4A or 4B. The installed build still awaits the [B580 reception test](#b580-plan). [A was selected](#amenity-comparison). C2 and D1 through D3 have local evidence only. The [C2 native check](#b581-c2) requires a build containing the fix. |
| Other observations | During ordinary play, note [network rows](#network-section-d0075), capacity HUD refresh, an overdue network hold or Expedition training after return. See [open checks](Playtest_Backlog.md#current-playtest), [capacity](#management-capacity), [audit follow-up](#b566-audit-follow-up) and [previous evidence by build](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/88f5e73dcf3291655d55c76732ddbd7cfd3a25b9/Specialization/Status/Specialization_P0_Status.md#current-authoritative-state). |
| Current boundary | 4A baseline recorded. Implement the approved 4B research delivery repair, verify and publish on develop, then stop before 4C. No deployment, game launch or main action. [Authority](../Workflow/Authority.json) · [Manifest](../Workflow/P0-H.json) |

## Recent checkpoints

维护约定（Owner 2026-12-07）：CURRENT 只写当前事实，覆盖而不叠加；每条进行中的工作线只保留一条滚动记录，安装并入其中；工作线结束后记录退出本文件，从下方 Git 链接取回。

<a id="network-research-receipts"></a>
### 4A and 4B · Network research delivery and proof recovery

**Approval (S1261).** The Owner approved 4A and 4B on [B588.616](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/d96fc195acd3ec94ce798c70a3fbcd73e309e96d). Publish the Lua 5.1 counterexamples and controls first, then repair the ordered research deliveries. Stop before 4C. The timing of cost and benefit withdrawals, native UI refresh, save shape, deployment and main remain outside this approval.

**Runtime impact (L3, T01/T02/T04/T05/T06/T08).** A route signal invalidates strict use immediately. NetworkBridge owns proof status, publication and reference identity. FactChanges and FactConsumerBindings route each registered cause to the existing writers. ResearchChair reconciles receiving cities and ResearchExchange reconciles contributing sources. A pure warm waiting notice alone requires neither research writer. A switch, source change, district change or confirmed loss still reaches its owners. Preserve installed passive effects, separate transaction checks, unconfirmed writes, former holders and all receipt duties outside this pair.

Use the existing synchronous proof and audit. A renewed proof with identical values can cover earlier city work, only for the same owner, consumer, matching reference and prior generation after successful coverage. Preserve the next same-turn change, failed sibling and uncovered work. Bound processing by outstanding delivery slots and the existing relevant city traversal. No extra player audit, sampling request, saved projection, native-object retention, observer dependency, timer or idle retry. Check a fresh VM and mixed local/network restoration, duplicate routes, independent free access, strict use during a hold, physical effects, write and audit counts, failure isolation, reference changes and reentrancy. Local event ordering and injected failures give no evidence of native timing or actual settlement.

**4A baseline on B588.616 · BASELINE_RECORDED_WITH_OPEN_GATES.** Run `DevelopmentTests/run_refactor.py --stage NetworkResearchReceipts` under CPython 3.14.8, Lupa 2.8 and Lua 5.1 with the configured read-only HD input. [The 15 cases](../../DevelopmentTests/test_network_research_receipts.py) use the real UI action, reception store methods, bridge, ordered delivery and both research writers. City facts, Campus depth, routes, transport, building methods and unrelated services are doubles. The fixture delays delivery until the route operation returns. Measured outputs are installed test carriers.

8 controls passed. 7 registered counterexamples remain open. A pure pending notice added four error occurrences. Renewal left two city receipts after switching on, switching off, a source downgrade or a district change, and six after three cities changed. Under injected failed removal, Chair kept its two duties and the successful Exchange also kept one. Same-turn reentry, a replaced city and an old reference are independent controls. During a warm pending switch-off the fixture observed zero cost, guidance 7 and both source point amounts 4. Cold mixed outputs remained at 14 industrial or 2 cultural until renewal restored 12 or 1 respectively. These interim observations are reserved for 4C. There is no native timing or payout claim.

The unchanged CurrentGameplay selection passed 241/241. Runner and evidence checks passed 25/25. Input SHA256 `17061cf5e38f6da2e637169f8ceee35911b2f04a5ec01065f95b8ede6a1a42c1`. Local artifacts `NetworkResearchReceipts-aff1b1f1f3724b2fbe92b829c076edc3` and `CurrentGameplay-7c9a6a9a687644bf95da062a012837da`. No production source or installed bytes changed in 4A.

<a id="d3-isolation"></a>
### D3 · Production services and optional diagnostics

**Approval (S1257).** The Owner approved D3.1, D3.2 and D3.3 in sequence on [B585.613](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/6399cc47f0012177f49a829b1347c17bad33bc6c). Verify and publish each step to develop. D3.1 covers performance observations, network metrics and GC independence. D3.2 covers GPP and Dialogue UI logging. D3.3 separates production services from Probe, updates the 19 import sites and tests joint removal. Stop there. Leave B580, main and the game untouched.

**Runtime impact (L3, P08–P10, T01/T02/T04/T05/T06/T08).** Retain event causes, worker scopes and ordered deliveries. NetworkSender owns requests, NetworkBridge owns publication and confirmations, RuntimeGC owns scheduling. Counters can observe scalar progress at existing sites. Keep the current turn hold and confirmed exits, request depth, flight guard, GC budgets, native mutation tickets on both sides of a write, exact returns, history receipts and UI revision. No additional retries, scheduled work, gameplay reads, general dispatcher, save fields or compatibility path. Bound diagnostic work to each existing observation or manual request. Only isolate observer attachment and delivery. Keep first causes and required feedback with production. Preserve specialist and insight requests, response tokens and unknown data.

**Proof required.** Compare actual Gameplay and UI entry points with observers active, disabled, failing and omitted from the package and registration. Exercise both missing include outcomes, startup records, continuous changes, a real write failure and subsequent work. Retain all 221 baseline CurrentGameplay cases and add targeted Lua 5.1 controls. Artificial observer failures demonstrate a dependency under injection only. They do not establish native occurrence or explain UI lag. No release or game acceptance is implied.

**B586.614 (S1258) · D3.1 · LOCAL_SIMULATION_PASS.** The [counter cases](../../DevelopmentTests/test_runtime_isolation.py) reproduce 14 failing subcases on B585 under injected errors, including an unsent packet marked in flight, two missed city changes and unavailable wonder history after reload. With optional callbacks isolated, a single packet reaches confirmation with no replay in 100 idle pulses. Two same-turn city notifications retain their scopes. Wonder history stays complete. A genuine applied-then-thrown test write still invalidates on both boundaries and returns its original error. The GC control maintains the same deferred assessment and budget with counters enabled, disabled, absent (both loaders) or failing. Added monitoring cost is a protected call per attached observation, with no additional gameplay scan or retained business data.

Additional checks ran `test_o7_runtime_gc`, `test_pu11_package_absence.ActualTransport`, `test_b397_network_transport`, `test_b269_memory.LuaTests`, `test_refactor_lua` and `test_refactor_evidence`. 72 of 73 methods passed. The historical B447 GC comparison retains four failing subcases. Replaying all four scripts with the B447, B585 and candidate packages found the same GC decisions, native read counts and stop latches. The enabled B447 rows differ from B585 in work_scope_events, work_scope_dispatch, work_scope_player and work_scope_player_signature. All B585 and candidate results and rows match with counting on and off. The historical assertion remains unchanged.

Lua 5.1 on [base 6399cc47](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/6399cc47f0012177f49a829b1347c17bad33bc6c) with the reviewed changes. Python 3.14.8 and Lupa 2.8. Run `DevelopmentTests/run_refactor.py --stage RuntimeIsolation` and `--stage CurrentGameplay` with the existing read-only input. CurrentGameplay 229/229 including RuntimeIsolation 8/8. All 221 B585 tests retained. No skips, open cases or widened static alarms. Tested input SHA256 `5476f8b061a4509a3e40a2eaf20d09946fdff794a20e9bba7d93801782439b2e`. Local artifacts `RuntimeIsolation-edb497e722174a4193c9858c2966824f` and `CurrentGameplay-93a3e4dac83b4a02989fe5c47eaf417a`. No deployment or new native result.

**B587.615 (S1259) · D3.2 · LOCAL_SIMULATION_PASS.** On B586 a throwing missing import blocked both UI contexts. A failing log factory also blocked startup, and a logging exception escaped both UI failure paths. The [UI log checks](../../DevelopmentTests/test_runtime_isolation.py) now retain the originating failure with logging active, disabled, absent (both loaders) and failing. Three failed GPP attempts preserve the original city and token. A new city merges the outstanding scope, then a successful send restores narrow delivery. A reentrant event also survives logging failure. The Dialogue collector recovers on a fresh input, and missing acknowledgements still yield exactly two retries over 1,000 idle pulses. No new polling, persistent state or engine reads for diagnosis.

The S5d4b2 worker fixture now runs the actual UI entry with native doubles. The same 39 additional checks on B586 and this candidate passed 37 each (`test_refactor_s5d4b2.UIRecovery`, `test_p0_k.ProducerTests`, `test_b224_current_facts`, `test_great_work_notifications.NotificationTests`). Both retain the old modinfo 254 pin and the GreatWorkFacts reset/replacement assertion failure. Neither assertion was changed.

Lua 5.1 on [base e029a170](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/e029a170f9a39a49492c2907d5cdb8de557ed79b) with the reviewed changes. Python 3.14.8 and Lupa 2.8. Run `DevelopmentTests/run_refactor.py --stage RuntimeIsolation` and `--stage CurrentGameplay` with the existing read-only input. CurrentGameplay 233/233 including RuntimeIsolation 12/12. All 221 B585 tests retained. No skips, open cases or widened static alarms. Tested input SHA256 `8ad16886bda49be9a61732be6b2540fd4144dbbcf6589bd60afe4673f57ffb8b`. Local artifacts `RuntimeIsolation-b44b20166ae4493396d278d7f1b91c85` and `CurrentGameplay-1721a89e82d84c5db7ba6a1d6b2e79a9`. No deployment or new native result.

**B588.616 (S1260) · D3.3 · LOCAL_SIMULATION_PASS.** [RuntimeCore](../../Mod/RuntimeCore.lua) now supplies SPCP0 to Gameplay and 18 UI roots. [SelectedCityReports](../../Mod/SelectedCityReports.lua) handles the two required manual reads. [Probe](../../Mod/Probe.lua) owns optional developer tools and log delivery. The one property writer alarm follows the unchanged P.SetProperty fence into RuntimeCore. No new writer or exemption. Compiled 186 Lua files and verified 319 listed files and 209 imports without duplicates.

**Removal and delivery.** The [D3 fixture](../../DevelopmentTests/test_runtime_isolation.py) removes Probe alone, including a file-only control. Its joint package removes Probe, PerformanceCounters, DiagnosticLog, ExpeditionTrainingDiagnostics, ReadinessSummary, CarrierHealthTrace, CapitalInvestmentDiagnostics, EventTimingDiagnostics, CultureDiagnostics, ResearchManuscriptDiagnostics, PlaytestBoundaryDiagnostics, OwnershipDiagnostics, CrewCompletionDiagnostics and RuntimeAuditCore. It also removes both Lua/XML pairs and the AddUserInterfaces actions for RuntimeAudit and ErrorProbe. This leaves 301 listed files and 191 imports. Both simulated missing loaders retain 63 successful Gameplay startups, the same route acknowledgement and two distinct worker deliveries, the native write failure and subsequent success, and the original GC decision. All affected UI roots load. HD, stock and Heroes production wrappers lose exactly the one publish listener also lost when removing CrewCompletionDiagnostics alone. Each invokes its base shutdown once.

**Selected city.** Real panel callbacks and Gameplay handlers exchange scalar requests and replies over simulated synchronous transport. Seven successive clicks cover specialists, pending and confirmed culture data, a worker read failure, the next valid read, unavailable history and failed lookup. Throwing observers and a failing output sink preserve the same visible responses and tokens. An unreadable history stays unknown. A failed worker read retains BEFORE_GetWorkerCount and its cause without a success token. The next request succeeds. The original district filter, six-row display and 512-district scan bounds remain in force.

**Comparison.** Replayed the B587 Git package and B588 with the same inputs. After normalizing build IDs and source line locations, the startup records, actions across 20 UI paths, seven responses, request tokens, worker and history read counts and stage ring match, as do the 15 enabled insight log lines. The joint profile emits none of those lines. All eight B585 GC replays still match. Separate panel tests using pinned official callback fragments pass 6/6 with and without the observers. The additional mixed historical sample on the same Git history and read-only inputs passes 203/278 on both B587 and B588. All 75 failing methods and 83 failure details match after path and line normalization. These include the retired NetworkBoost reference, incomplete RuntimeWork and IdentityEqual fixtures and older scope assertions. No historical assertion was relaxed. Logs are local in `local/refactor/d3-compare3-{baseline,current}.log`. This closes D3 locally. Engine timing, the installed B580 test and [actual release candidate checks](Playtest_Backlog.md#v01-public-release-checklist) remain separate.

Lua 5.1 on [base 0b32709a](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/0b32709acbd4c38537ab9e881a503851184a99bb) with the reviewed changes. Python 3.14.8 and Lupa 2.8. Run `DevelopmentTests/run_refactor.py --stage RuntimeIsolation` and `--stage CurrentGameplay` with the existing read-only input. CurrentGameplay 241/241 including RuntimeIsolation 20/20. All 221 B585 tests retained. No skips, open cases or widened static alarms. Tested input SHA256 `564b699e2f8e709d5bff4c781f4efc2b233494496066115e5259063ab989ada1`. Local artifacts `RuntimeIsolation-5599af518fdf486b90688270a7eb9032` and `CurrentGameplay-6abb7d0fdb834e9ea6bf5cc63d7e7eaa`. No deployment or new native result.

<a id="d2-isolation"></a>
### D2 · Shared diagnostic isolation

**Approval (S1253).** The Owner approved three steps on develop against [B582.610](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/3f9ba70c8ca79683c9cca598e6b8677338655406). Verify and publish each in order. D2.1 covers industry, Crew and restructuring. D2.2 covers the network, Commerce, Development Investment and management capacity. D2.3 covers Expedition, affected UI, final composition and removal checks. Preserve the B580 installation. Mixed Probe duties, gameplay rules, persistent schema, deployment and main are outside this scope.

**Runtime impact (L3, P09, T01/T04/T05/T06/T08).** Keep existing event causes, native reads for decisions, ownership, irreversible receipts, confirmed withdrawals and the same turn's next change. Preserve the network hold rules and fresh transaction checks. Keep error information and required feedback with each business owner. Optional observations must not join a transaction's error path. Share only detached results or a bounded synchronous read. Do not retain engine objects, add new recovery, widen update scope or introduce a general dispatcher. Remove observation-only scans when the observer is absent. Keep enabled trace precision, bounded costs and early observations.

**D2.3 UI failure ownership (L3, P09).** CityPotential and ManagementCapacityPreview reuse the packaged ReadFailure classifier at the existing callback or send failure. Keep one bounded scalar result for the affected UI context, including the request identity where available. The optional trace receives only a separate projection. No gameplay write, reply, retry, polling, broader invalidation or inferred transaction outcome follows from the record. Check current-source startup and shutdown, independent error records with both import behaviors, one valid change after the failure and no requests on unchanged publications. Keep the existing capacity timeout and native lifecycle assumptions.

**Required proof.** Exercise actual Gameplay and UI entries with the shared file omitted, including throwing and silent imports, and without its dedicated registration. Compare enabled, disabled, factory, recording and formatting failures against the same inputs. Check initialization, publication, load and exit, exact saved histories, no duplicate payments or deliveries, first causes and later valid work. Keep genuine storage and native failures distinct. Include CurrentGameplay with its original 189 tests and focused tests. All injected cases are local contract tests. They establish neither native loader behavior nor frequency of a failure.

**B583.611 (S1254) · D2.1 · LOCAL_SIMULATION_PASS.** In the B582 fixture a single thrown record after a confirmed wonder write could mark coverage unavailable and prevent the next completion, including after reload. B583 keeps both receipts through a fresh VM. A dropped write still protects history. The first failure identifies the event being consumed. Eight owners start independently of the observer. Study completions, Crew grants and restructuring consumption remain single. Check template maxima and exits, wonder effects, production samples and the next valid change after failed marker readback. A throwing missing import can still stop NetworkBridge and skip StandardizationEffects at the package entry until D2.2. The isolated effect fixture runs in both cases. All exceptional sequences are simulated.

Lua 5.1 on [base 3f9ba70c](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/3f9ba70c8ca79683c9cca598e6b8677338655406) with the reviewed changes. [SharedDiagnostics](../../DevelopmentTests/test_shared_diagnostics.py) 13/13, CapitalIsolation 20/20, NetworkReceptionCapital 15/15 and CurrentGameplay 202/202 including those cases. No skips or new static alarms. Stable input SHA256 `afdafb006ac7f96384ff91db3283fef99c2c9ef8a9a4732fd857ac1eaf71c40d`. Local artifacts `SharedDiagnostics-548be2b3596a47299b290a295b0090ab` and `CurrentGameplay-c5b17a3a02c142a6832bcb25d6dc4655`. Runner self-checks 25/25. Separate mixed Lua historical sample against B582 (D2-base1-qh46svf4 and D2-verified1-8qrqop50) retains the same 244 passes, 96 failing methods and 18 skips across 358 tests. The same 130 failure detail IDs remain. Excluded the older test_industry_support fixture with its unavailable inferred database path. Use the current two-producer fixture for specialist support.

**B584.612 (S1255) · D2.2 · LOCAL_SIMULATION_PASS.** Gameplay supplies optional listeners. Network and Culture keep first causes, overdue warnings and the player report if a listener mutates its input and throws. Current receivers send routes to the hub. In a controlled commercial sample the pending interval retains 15 Gold of installed carriers with transactions unavailable, confirmed empty routes reduce the result to 6, and fresh routes restore 15. These values describe carrier totals only. The optional turn sampler makes no scan with the observer removed or disabled. A failed intent readback makes no debit. An error after balance movement preserves the observed delta and never repeats the debit. An applied capacity draft survives a failed view, ticks once and withdraws on city loss. A failed city presentation does not block the next request.

Lua 5.1 on [base 6cd54b58](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/6cd54b58d35253b1ff2c65ba73a905eb9d9e7ae9) with the reviewed changes. [SharedDiagnostics](../../DevelopmentTests/test_shared_diagnostics.py) 20/20, CapitalIsolation 20/20, NetworkReceptionCapital 15/15 and CurrentGameplay 209/209 including those cases. No skips or new static alarms. Stable input SHA256 `a38575b89bce4d41aa82b88a6870d98335dfe582f988c2c62187248c6aacbed4`. Local artifacts `SharedDiagnostics-55caccb971d74dc0be55c81a759fef32` and `CurrentGameplay-cd18f0e04ffe4070bb6958cb0bbcc869`. Runner self-checks 25/25. The separate mixed Lua comparison against B582 (D2-base2-31b_wyrk and D2-verified2-ytsao3gg) improves from 132 to 135 passes across 172 tests. Three failed methods now pass including Gameplay and UI acknowledgement with the file absent. No new failures. 36 B246 cases and one B450 comparison with its historical route direction remain failing. A separate seven-case B267 sample retains its single historical network event failure. Native timing and settlement remain unverified.

**B585.613 (S1256) · D2.3 · LOCAL_SIMULATION_PASS.** With the shared observer omitted, both missing-import simulations retain the same 63 successful production startup records. The same holds after removing ReadinessSummary, CarrierHealthTrace, CapitalInvestmentDiagnostics and EventTimingDiagnostics from both package lists. Exercise the real Gameplay entry with simulated native inputs and the seven affected UI entry scripts with native and panel doubles. Independent fixtures omit the observer binding entirely. A held off-map reservation waits for new evidence. Both birth and completion orders reach NAMING with the same five writes and the same saved record after duplicate notifications and reload. A conflicting source retains its reason and an eligible second city can train. The optional population sampler never loads the Gate. Production orders, travel, naming, sleep and release each deliver once. Check city send and layout failures, a capacity request with an uncertain result, the next valid change and shutdown. The real route pair sends one packet and receives a matching confirmation. A deliberately mismatched fingerprint remains unconfirmed.

Lua 5.1 on [base 84fceaf6](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/84fceaf61aed6181ea12f58505338a7feace7610) with the reviewed changes. [SharedDiagnostics](../../DevelopmentTests/test_shared_diagnostics.py) 32/32, CapitalIsolation 20/20, NetworkReceptionCapital 15/15 and CurrentGameplay 221/221 including those cases. No skips or new static alarms. Stable input SHA256 `abf174f9c51b30c2c7dfbcdaed9d9eee032f9f281fc15401a68eca893d471b24`. Local artifacts `SharedDiagnostics-ac37ba87cf8a4b4fa87e265b76493241` and `CurrentGameplay-9055ab387d964c5e886e609eef33c480`. Runner self-checks 25/25. The current list preserves the 189 B582 cases in order. Three separate mixed Lua samples against the same B582 controls (local D2-closed1-1pev_hu9, D2-closed2-exchxasi, D2-closed3-7den_m_x) cover 709 tests. Passed 554, failed 137 and skipped 18. Three methods now pass with no new failing or skipped IDs. The 96 Industry group failures, 37 network group failures and four Expedition budget or ring failures remain historical comparisons. The separate S5C2 sender example fails both before and after because the wire reverses two routes from its fingerprint. Preserve that assertion. The current test covers both directions and a send exception. A separate 600-case Lua 5.1 differential against B584 retains the same transport sends, wait flags and counters with a throwing result listener (local D2-sender-crem_545). These controls do not certify engine behavior, timing or release readiness.

<a id="b582-d1"></a>
### B582 · Capital diagnostic isolation

**D1 approval (S1251).** The Owner approved only Capital Investment, its optional observation and local verification through publication on develop. Base [7fe035c8](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/7fe035c8e781fc4e3f30b75d8912871c50305aaa). Leave B580 installed. Shared trace removal from other owners, mixed Probe responsibilities, deployment, launch and main are outside D1.

**Runtime impact (L3, P09, T04/T05/T06/T08).** Keep the current Gameplay request, turn, transfer and load paths. Capital owns first-cause classification, phase, relevant player/city/domain, Store readback status, money outcome, busy release and paused feedback. Store owns exact Property comparisons and saved contracts. Treasury owns balances. Keep confirmed exits, independent cities, three domains, existing INTENT/CALLING barriers and actual receipts. No schema, rolling, pricing, UNKNOWN, polling or retry change. Only the optional observer should format differences and send traces. Consume existing evidence once, with bounded detached data and no new native reads, held objects or transaction authority.

**B582.610 (S1252) · LOCAL_SIMULATION_PASS for D1.** [CapitalInvestment](../../Mod/CapitalInvestment.lua) no longer imports either observer. After production startup [Gameplay](../../Mod/Gameplay.lua) can attach the [detail observer](../../Mod/CapitalInvestmentDiagnostics.lua). The [A0197 contract](../Architecture/Specialization_v0.1_Architecture.md#diagnostic-isolation) separates first causes, payment and readback evidence from optional formatting. The existing Store, UI, terms, saved format and event subscriptions are unchanged.

- With B581 production sources, two controls passed and four of the first six cases failed (`CapitalIsolation-05975d0869b24349ba97c4b9eaab9613`). A throwing loader blocked startup. With an injected Store visit error and an absent or throwing formatter, only one of three reconciliation attempts reached Store. B582 visits three times, retains the original reason, and permits the next valid signature. These are controlled injections. They establish a dependency and its consequences under those inputs, without estimating native frequency.
- [D1](../../DevelopmentTests/test_capital_isolation.py) runs the real Gameplay entry with an empty catalogue and a disposable manifest excluding the dedicated file. Startup status, properties, load and next turn agree with the control. The populated service and Store fixture also removes both files and their registration. Eight observer configurations agree on published views, revisions, history and money. One venture through settlement uses 14 Property reads, 7 writes, two transfers and one roll. The actual panel reports a paused request without the observer. In 1,000 held refreshes there are no new writes, transfers or rolls.
- Failure cases cover a stale or unreadable Property, refused writes, Treasury exceptions before and after mutation, failed balance reads and failed receipt writes. A new Lua VM reads SETTLED or holds the unconfirmed credit without paying again. Confirmed source loss terminates the contract. An independent city can still sign. A pending domain keeps its cause until the next valid quote. A refresh exception cannot reverse the transaction or replace its error. Native calls, city facts, event delivery, storage and control inputs are simulated.
- Python 3.14.8 / Lupa 2.8. [Runner](../../DevelopmentTests/README.md#capital-diagnostic-isolation) stages `CapitalIsolation` 20/20 and `NetworkReceptionCapital` 15/15 are included in `CurrentGameplay` 189/189 with 268 Lua 5.1 instances. No skips, open cases or new static alarms. Input SHA256 `95f5108d7ffd0c877b126071ffb1e6d2d5b153a0a4c48bf765ecc70c7d2ca13a`. Local artifacts `CapitalIsolation-7b146e9c945745b3855704628b1e5a79`, `NetworkReceptionCapital-b22184773fe7403cbcb2c18125f5d06b`, `CurrentGameplay-8138f99e0b084f059d00f392bbc9110c`. Runner and evidence checks 24/24. Four changed Lua scripts compile under 5.1. All 317 referenced package files resolve. Probe and modinfo changed only their versions.
- **Separate comparisons with B581.** Lua 5.1 caller checks (O7 commercial, S6e, PU06c, S9e8, S9f4 Capital recovery and five S7b2 classes) passed 140/151 in each build with the same 11 failing methods. The two throwing-loader cases now reach DevelopmentInvestment before the missing shared logger stops them (`D1Comparison-6291ab6l`, `D1Comparison-5o0b5rbc`). Other failures concern older model inputs, quote availability and iteration order. Unfiltered B241–B245 tests under Lua 5.5 passed 101/130 on both sides with the same 29 failing methods, including older UI, source, formula and log-limit expectations (`D1Legacy-hcxym8t6`, `D1Legacy-qptkyser`). In `D1Ordering-bckv4r8t` both versions matched payment order and exact receipts 24/24. Three of six summation orders differ by 3.64 × 10⁻¹² on both versions. The historical unordered comparison remains sensitive to iteration order. No tolerance was added.

**Boundary.** No deployment or native acceptance. The full package still needs its shared trace for other services under a throwing loader. [Remaining isolation work](Playtest_Backlog.md#v01-public-release-checklist) and any change to the B580 installation require separate scope.

<a id="b581-c2"></a>
### B581 · Domestic route proof and capital quotes

**Owner approval (S1249).** Correct C2 on develop and publish after local verification. On [0706227b](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/0706227bd24ab1be38a7ad82f3ab9a8119fee5de), switching an unrelated city on or back off leaves the network verified, the commercial carrier at 18 and all three offers blocked by `CAPITAL_COMMERCE_PENDING`. The five-case Lua 5.1 baseline has two registered failures and three passing controls.

**Runtime impact (L3, T01/T02/T08).** NetworkBridge owns proof publication. Keep the full event sequence. Advance a separate per-player domestic revision before registration except on single-city reception switches and content comparisons. A superseded undelivered intent keeps player scope. Retrying one intent consumes no new revision. Commerce samples and rechecks the domestic revision alongside its existing owner, source and write barriers. Retain real yield and building updates, the ordered delivery budget and confirmed exits. Capital still reads the current receiver set and rechecks terms and cash at confirmation. Development still needs a direct domestic pair in either direction. D0059 holds installed passive effects and matching costs during normal uncertainty and blocks new transactions. One scalar per player per Gameplay session, constant work per publication, no saved fields, new scans, fallback, timer or expanded exception. Test both C2 failures, two commercial cities, content, changed sources, pending and confirmed loss, failed delivery, reload and ownership.

**B581.609 (S1250) · LOCAL_SIMULATION_PASS for C2.** [NetworkBridge](../../Mod/NetworkBridge.lua) and [FactConsumerBindings](../../Mod/FactConsumerBindings.lua) share one classification. [Commerce](../../Mod/Commerce.lua) checks the full event number for pending delivery and consecutive domestic numbers for retaining a current view without sampling. See [A0196](../Architecture/Specialization_v0.1_Architecture.md#commerce-and-irreversible-actions).

- [C2](../../DevelopmentTests/test_reception_capital.py) used the production network, commercial and capital services, UI actions and panel, plus Gameplay and Store publication fragments. Engine objects, delivery order, controls, storage and treasury were simulated. The B580 expanded baseline had 7 failures in 13 cases (`NetworkReceptionCapital-8e0f800cff784e3ebf5000b44589c871`). The final 15 include mixed worker loss and multi-city content. Opening and reverting an unrelated switch advanced the full revision from 1 to 2 to 3 while the domestic and commercial revisions stayed at 1. All three quotes remained available, with zero additional Commerce audits, route scans or building writes for either switch.
- A changed capital source rejected the old terms. Delayed route confirmation retained the commercial carrier at 18 and both existing costs. Confirmed loss reduced the carrier to 13 and removed only the lost Culture cost. The stale confirmation spent nothing. The subsequent valid contract debited 250 once. Registration refusals, delivery order and delay were injected. These checks do not establish native timing, amenity readback or income posting.
- Python 3.14 / Lupa 2.8, [runner](../../DevelopmentTests/README.md#reception-and-capital-investment) stages `NetworkReceptionCapital` 15/15 and `CurrentGameplay` 169/169 including those 15, 187 Lua 5.1 instances. No open cases, skips or new static alarms. Input SHA256 `69b2b386d3813786fb5478c7876533d9ece2e51a4d2fbcc00109b99eded37d6a`. Local artifacts `NetworkReceptionCapital-949bd1ae4f334a6d8cc1cbb32802e869` and `CurrentGameplay-7309a43d5c784f6da0d5581d77419ebe`. Runner/evidence tests 23/23. Four changed scripts compiled in Lua 5.1. All 317 referenced files resolved. Only the package and runtime version identifiers changed outside the three production modules.
- **Separate historical comparisons** against a Git archive of 0706227b used identical test names and Lua 5.1 on each side. Both had 212/220 passes (`C2Comparison-yoxi17uj`) and 34/36 passes (`C2Comparison-0lyfn6dg`, current fixture constructors). The same ten failures remain open. Two route fixtures reverse two routes relative to the initial fingerprint, three depend on retired Inspect fallbacks or CommerceConvergence, one injects NaN into a required integer, one counts 13 recipients after a 14th was added, and one expects retired isolation requests. Independent controls with matching routes preserved the input version and completed acknowledgment. With 14 recipients, 2,048 scopes delivered all 28,672 receipts. The other two cases check historical include counts and [observer absence](../../DevelopmentTests/test_o7_network_trace.py). With a throwing loader, removing ExpeditionTrainingDiagnostics prevents NetworkBridge startup (`PACKAGE_ABSENT`) in both builds. Keep this [isolation gap](Playtest_Backlog.md#v01-public-release-checklist) open. No observer repair or release claim in C2.

**待实机（仅限已包含 C2 的构建）。** 标准速度下，选择一座有三个可报价领域的商业城，左键打开「资本投资」并记录报价。在另一座没有相关商路的城市左键点击「接收网络 · 点击开启」，同回合回到商业城重新打开「资本投资」。再点击「接收网络 · 点击关闭」并复核。其它条件不变时三项报价均应保留，无需过回合。如果选择签约，核对只扣一次本金。B580 不能验证本次修复。

<a id="b580-plan"></a>

### B580 接收开关（S1244，已安装，待实机）

负责人批准 [S1241 计划](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/ffff9777c5cf0753efe3b28aeb921661c408d623/Specialization/Status/Specialization_P0_Status.md#b580-plan)（S1242）。按 [D0076–D0078](../Design/Network.md) 采用 A 组。三项工作同包交付。

1. **接收关系。** 核对 NetworkInput、NetworkBridge.derive、受影响城市推导、科研目标及文化反向索引，替换旧中心→目的城分发。每条合格城市→中心路线自动贡献，中心免费接收，首都天然接入。来源城无路线也免费享有自身效果。开关只沿本城发往中心的有效路线整包接收，排除本城回流与二次转发。保留独立国内连接用途。
2. **收益和代价。** 比较免费持有内容和开关新增内容，科研取最高 ACTIVE，文化取完整考察文明并集，工业按模板和效率择优。已有同类且无新增时不算开关接收，未持有时不能因暂时用不上便免收。学术协作排除自身及不成立的开关资格。多路径按类去重，保留独立有效资格。每类最多一个原 A 载体，移除 B 实验数据及两组探针、按钮、专用日志与接线。
3. **操作与生命周期。** 城市项目列表即时切换，默认关闭，不入队；预览种类与代价，城市详情展示开关、接收和已确认代价，替换旧分发措辞。Gameplay 核对当前所有者与城市引用，保存开关，易主清除，收回不恢复。断路、降级、来源变更及读档按有效事实对账。

**Runtime Impact Contract（L3）**：Gameplay 持有开关，网络桥发布已确认关系，专业模块提供新增判定，专用写入方独占 A 三个 ID。点击只处理本城接收及受影响来源；路线、资格、内容变化沿旧新关联传播，覆盖原持有者退出。沿用后台桥与待确认保留规则，UNKNOWN 不造资格、不凭旧结果准入新交易。首个可消费快照重算，明确退出优先。按事件处理，不新增轮询。按受影响城市和关联路线计量，每城最多三类差异写入，写后重新核对，无变化零写入。UI 只读已发布结果。核查探针残留和存档影响，不用实验副本继续正式游戏。

**存储和范围**　CityProgressionStore 使用独立 Game 属性 `SPC_NETWORK_RECEPTION_<owner>_<Store token>`，开启时存当前城市 ID，关闭或确认失城后清除，缺值即关闭。失城按稳定记录标识清除，覆盖收回后 ID 变化。写入通过既有屏障并核对读回，不改永久成果和索引，不保存派生网络。生产面板通过 SafeAdapters 添加即时操作，不注册原生可入队项目。NetworkBridge 复用当前有效拓扑，比较相同类型时仅读取相关来源的专业内容。模板、研习及见闻变化要唤醒相应比较，避免“无新增”漏掉后续变化。核对资本投资、双向商业关系及城市呈现回复。每个输入最多 512 座城，代价固定三项，保留共享桥既有所有者级拓扑发布与冷加载边界。

**验证范围**　T01/T02/T06/T08 覆盖同回合连续开关、多来源重叠及无新增、仅来源自身、禁止转发、易主与收回、待确认后恢复或撤销、断路、读档、旧读数不重复写入。检查各专业消费者、旧方向残留、SQL 和面板接线，运行 CurrentGameplay。实机检查项目入口、收益与扣减、逐类退出、保存读档和易主；不要求原生面板同步重绘，不扩大 B579 结论到正式网络。

**S1243 本地结果**　B580.608 / modinfo608，`LOCAL_SIMULATION_PASS`，`USER_GAME_TEST_REQUIRED`。

- 仅改接收开关时，桥在已接受的路线和专业比较上更新本城，按城市投递。科研指导、文化、标准化和代价按目标处理，学术协作复核旧、新相关科研四级来源。独立国内商路关系不随开关改变。网络内容变化仍走现有历史通知，包含先前无新增的比较来源。已确认断路可撤回明确失效的项目，未确认的内容和冷启动混合结果保留到可核对时。无新轮询。
- 生产面板仅增加展示操作行；脚本请求核对玩家、城市、坐标、token、版本、会话和回合。网络详情及 P0「网络概况」读取已发布结果。原有 `NETWORK_PUBLIC` 记录开关、已核对的代价、种类和待确认状态，不触发重算。B579 两组实验入口及专用记录已退出。
- `DevelopmentTests/run_refactor.py --stage CurrentGameplay` 153/153，含 B580 新增 14 项。静态审查无新增告警。测试输入 SHA256 `c67de34462796aa22aca1a8f6aff5d6ed7367bef881d633e16db9b4102dc93a4`，本地结果 `CurrentGameplay-2dae1bbf9bc84a57846ab8b9e045bcb7`。19 个变更 Lua 文件通过 5.1 解析。只读 B413 HD、B434 / B435 官方快照的内存副本装配新增 SQL，每份均为三个独立 −1 修正、禁止掠夺、无新增外键问题。中英文网络文本各 32 条。
- 定向回归 220/220（与上组重叠）。实际桥、Gameplay 接收、科研指导和学术协作、文化、标准化、Store 偏好接口、事实投递及原版／英雄模式／HD 面板适配，城市、事件、队列与存读接口为夹具。另用独立检出的 ffff9777 对照 189 项较早回归，旧版 58 项、本版 57 项未通过，未新增失败用例，保留原断言，不把历史未通过计为 PASS。临时基线初次调用的 Git 环境设置已弃用，独立检出复测，核对分支和工作区配置未变。
- **实机短测**　使用未做探针对照的干净存档副本或新局。来源城 S 和接收城 D 各向同一己方中心 H 派商路。检查 S 自身和 H 免费，D 默认关闭。D 在项目列表悬停「接收网络 · 点击开启」看类别与代价，点击后核对队列不变、收益出现，每个新增类别宜居度 −1。P0 点「网络概况」留记录，同回合关闭再核对。开启时保存读档、断一条商路，核对只撤失去的类别；易主后收回应关闭。允许原生界面滞后，不从面板缓存推算补扣。

**S1244 安装**　2026-12-24 已确认游戏退出。按 B579.607 回执还原 B528.555 后，使用 `temporary_playtest.py` 临时安装 [bf187b47](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/bf187b471bc1935b3fc53285d87167a5a730f697)。回执 `B580.608-bf187b4-playtest.json` 为 `DEVELOP_ACTIVE`。审核相对稳定包移除的 15 个路径。开发包 318/318 文件与已提交源码一致，摘要 `8830778ec8cc4b31da49f1018cdcc8bce46bc26b1b676ab0c853309daa4df63b`。稳定包回退副本 310/310 一致，无待处理事务。未启动游戏，正式开关待实机。

### Management capacity

滚动记录，最近修订 S1218。D0067 专业管理容量已接受，窗口外观冻结于 B545；B566 起运行时按容量计算等级，不再读总督门槛。Owner 2026-12-07 参照总督撤离后势力逐渐下降，确定 D0073 撤回余温（内部工作名，不向玩家显示；[接受记录](../Design/Design_ChangeLog.md#accepted-d0073--2026-12-07)）：撤走的已生效容量转为本城余温、每回合减 1 点，分回本城时余温部分当回合生效；撤回仍当回合降低 ACTIVE 并触发相应规则；易主清零。B566 实施。

**替代总督门槛计划**（Owner 2026-12-07 批准）：B565 总督点探针 → B566 运行时与界面一次切换（容量记录、每回合到位与余温、ACTIVE 改为潜力与已生效容量取低、容量变化替代总督事件触发重算、分配请求、易主处理、真实容量窗口、移除总督门槛与 `GovernorProbe.sql`、约 38 个测试改写，L3 全量回归，需要新开局）→ D0074 Design 措辞清理（旧"总督离开"类表述，不改玩法）。Owner 决定：
- 失去城市时其分配立即退回全国额度，夺回后分配从 0 开始。
- Gameplay 读不到总督点时停下回报，再定办法。
- 界面沿用工作名“专业管理容量”；商业面板“容量”（专家数）命名冲突留待界面打磨。
- 界面草稿与正式分配分离：调整过程中不生效，类似调整政策卡，只有玩家点确认才一次提交生效；关闭或取消即丢弃草稿。

**B565 总督点探针与实机结果**（S1209–S1211，B566 已撤除）：Gameplay 与界面都能读 `GetGovernors():GetGovernorPoints()`（累计获得数）与 `GetGovernorPointsSpent()`；`GovernorPointsChanged` 只在获得时触发，读档前后数值不变。细节见[引擎资料库](../Reports/Technical/Native_Engine_Observations.md#governor-points)；探针原文见 `5bc67937`。

**B566.593 容量切换**（S1212，`LOCAL_SIMULATION_PASS`，`USER_GAME_TEST_REQUIRED`，**需要新开局**：删除了总督门槛的 SQL 修改器并新增容量存档记录）：
- 新模块 `ManagementCapacity.lua` 是每位玩家容量记录 `SPC_P0_MANAGEMENT_CAPACITY_<pid>` 的唯一写者：全国额度＝`GetGovernorPoints()`；每城分配 0–4，每回合到位 1 点；撤回立即生效，已到位部分转为余温（上限 4、每回合减 1），再分配时余温部分当回合恢复；整份草稿一次校验、全部生效或全部拒绝（城市不属于玩家、超出额度）。记录按城市 ID 存，失去的城市在下次写入时丢弃，夺回（新 ID）从 0 开始。每回合开始补算漏掉的回合（最多 4 步）。
- ACTIVE＝min(潜力, 已到位容量)，不再有 1 级保底；`EffectiveFacts` 去掉总督门槛与其缓存见证。容量变化先使事实缓存失效，再经 `NativeFacts.Capacity` 按城发出 ACTIVE（原因 `CAPACITY_CHANGED`）并通知 `OnCapacity` 监听者（工程研习、研究手稿、对话、重组）；界面监听 `LuaEvents.SPC_ManagementCapacityChanged`（城市面板、单位面板、考察团生产顺序、对话刷新）。网络复用路径的见证改为读已到位容量（原读总督门槛），容量变化不会复用旧 ACTIVE。
- 容量窗口改为真实窗口：打开时向 Gameplay 读取（`CAPACITY_READ`），调整只改草稿，点确认才发送变化的城市（`CAPACITY_SET`），10 秒无回应提示；未专业化城市也可预先分配（尚无等级可显示，专业化后按已到位容量激活；S1214 更正 S1212 的“不可分配”误记）；顶部额度读 Gameplay 发布的摘要。
- 移除：`P.GovernorGate` 与六项总督属性读取、`Data/GovernorProbe.sql`、B565 探针、P0 面板总督按钮与 `GOVERNOR` 请求、各模块的原生总督事件钩子。原生总督本身仍影响产出，故产出采样与性能计数里的总督钩子保留。
- 遗留不可达代码（留待后续清理，不影响行为）：`CurrentSpecializationFacts`、`Commerce`、`ResearchChair`、`DialogueEffects`、`DialogueRefresh`、`ResearchTraditionEffects` 中的 `UNKNOWN_GOVERNOR`／`ACTIVE_UNAVAILABLE` 分支。行为变化：容量记录损坏时整次事实读取失败（保持原效果、不撤回），旧版“总督未知时确认的负面结果仍撤回”不再适用。

Runtime Impact Contract：生产者为 `ManagementCapacity`（新增 Game 属性，每玩家一条）与 `NativeFacts.Capacity`；消费者为 `EffectiveFacts` 及其全部 ACTIVE 读者、四个 `OnCapacity` 模块、四个界面上下文与 `NetworkInput` 复用见证。工作量：每回合每玩家一次记录读取；已有容量记录时每回合写一次以推进记录中的回合（S1214 更正 S1212 的“无到位变化时不写”），无到位变化时不发出 ACTIVE；分配只在玩家确认时写。新增静态告警两条已登记于 `refactor_selection.json`。验证：新增容量测试 9/9、容量窗口 6/6；全部 500 个测试文件与 HEAD 逐项对比，原先通过的测试无一失败（5048 项通过）；41 个测试文件改写为容量语义，只测旧总督门槛的 22 项退役并逐项注明，B565 探针测试随探针删除；`CurrentGameplay` 42/42 `LOCAL_SIMULATION_PASS`。S1213 已安装：先按 B565 回执还原 B528.555 原包，再装 `062fd82a`（313/313 一致，版本 593；新增核准移除旧 `Data/GovernorProbe.sql`），回执 `B566.593-062fd82-playtest.json`。

**Owner 实机结果**（S1216，2026-12-17 新开局，B567.594）：分配与确认、逐回合到位、撤回立即降级、同回合分回立即恢复、未专业化城市预分配、失城与夺回、学以致用金币（商业中心＋港口深度合计超过 10）全部 `USER_GAME_TEST_PASS`。另测余温：已生效 4 点全部撤回，下回合重新分配立即生效 3 点，再过一回合到位 4 点，符合 D0073。发现一处显示延迟：已分配 4 点的城市经作弊面板转为自由城市后，容量窗口可用额度正确（22−4），顶部信息栏仍显示 8/22，下回合才更新。B205 采集记录无错误，但当时没有容量记录。

**B568.595 顶栏刷新与容量开发日志**（S1216，`LOCAL_SIMULATION_PASS`；旧存档可用）：
- 原因（STATIC_CONFIRMED）：顶栏读 Gameplay 发布的容量摘要，摘要只在确认分配、回合开始和总督点变化时重发；城市离开玩家不在其中。窗口打开时自行读取，所以正确。
- 修正：`ManagementCapacity` 监听原生 `CityRemovedFromMap`，原主人为测试玩家时立即重发摘要。占领、文化反叛、转自由城市都会对原主人触发该事件（[引擎资料库](../Reports/Technical/Native_Engine_Observations.md)）。只重算摘要，不写容量记录；失去城市的条目仍在下次写入时丢弃。
- 开发日志（Owner 要求开发阶段尽量全面）：容量模块、Gameplay `CAPACITY_*` 请求与容量窗口写入 B205 记录环，由现有采集器收取：`CAPACITY_SET_CITY`、`CAPACITY_TICK`／`_TICK_CITY`、`CAPACITY_ACTIVE_CHANGED`、`CAPACITY_VIEW`／`_VIEW_CITY`、`CAPACITY_PUBLISH`（原因 SET／TICK／GOVERNOR_POINTS／CITY_REMOVED）、`CAPACITY_CITY_REMOVED`、`CAPACITY_REQUEST`、界面 `CAPACITY_HUD`、`CAPACITY_UI_SEND`、`CAPACITY_UI_REPLY`。各条带分配、到位、余温的前后值，失败只记错误代码。纯诊断，不改变控制流，可随 `note(...)` 调用整体移除。
- 测试：容量测试新增易主重发摘要（其他玩家忽略、不写记录、下回合丢弃条目）与日志覆盖（各阶段字段，且全部在 B205 字段白名单内，界面字段静态核对），3 项纳入 `CurrentGameplay`。

Runtime Impact Contract：新增一个自动依赖：Gameplay 监听 `Events.CityRemovedFromMap`，只对测试玩家重算一次本方城市摘要（一次记录读取，不写入、不触发 ACTIVE）。日志在既有 B205 记录环内，每回合每角色 512 条上限不变。消费者：顶栏容量显示与采集器。验证：`CurrentGameplay` 61/61 `LOCAL_SIMULATION_PASS`；全量 501 个测试文件与改动前 HEAD 逐项对比，唯一新增失败是容量窗口测试夹具只允许载入 `Probe`，已改为载入真实日志模块，并新增一项记录进入 B205 记录环的端到端测试（窗口测试 7/7）；其余无新增失败。S1217 已安装：先按 B567 回执还原 B528.555 原包，再装 `43bfe3fe`（313/313 一致，版本 595），回执 `B568.595-43bfe3f-playtest.json`。首次激活因 Advisor 区域有未跟踪文件被安装工具拒绝，Advisor 将其移出仓库后完成，期间游戏保持稳定版。

**D0074 Design 措辞整理**（S1218，Owner 2026-12-17 批准，玩法不变，Design only）：Shared 写明草稿确认、尚未专业化城市预先分配、易主退回额度三项 B566 已实施的决定；各专业正文、Spec 与 Shared／科研／文化／商业／工业／港口当前内容（新版 D0074）把“总督离开／调走”类旧说法改为专业管理容量，商业字段 `governor_active` 改名 `capacity_active`（无代码或测试读取）。原生总督点、总督头衔、Neutralize Governor 与否定句保留。另在 [Playtest Backlog](Playtest_Backlog.md) 记入 Owner 发现：科研网络在机构面板与容量窗口等级卡片中都没有显示位置，放置方式待 Owner 决定。

### B566 audit follow-up

滚动记录，最近修订 S1229。Advisor 对 B566 的契约与快速失败审计（`Reports/Advisory/Architecture_Engineering_Audit/Contract_Audit_B566.md` 及两份附录，本地报告，不构成 Design 接受或实施授权）列出 C0–C7 结果问题与 S1–S12 简化项；Primary 已核对 C0、C5 与两处 Status 误记属实。Owner 2026-12-12 选择先做 B567 小批，再与 B566 一起新开局实测。

**B567.594 审计修正**（S1214，`LOCAL_SIMULATION_PASS`，`USER_GAME_TEST_REQUIRED`，**需要新开局**：新增一个内部建筑，数据库变化）：
- C0 学以致用金币编码：商业中心与港口各按 3×深度给金币、先合并再取整，两区深度各 10 时每名专家 60；原金币载体只有 1–16 五档（上限 31），超过即整座城该能力五种产出都拒绝更新（自 B556 系数 K 0.5→1 起存在）。新增金币第六档（32），每种产出按各自位数编码，超范围仍拒绝、不截断，配置与规则不变。
- C5 容量窗口回复：`CAPACITY_SET` 已写入后若刷新视图失败，回复仍算“已生效”，另报刷新失败原因（“调配已生效，但窗口刷新失败”）；某城事实读取失败显示“专业信息暂不可读”，不再显示成“尚未专业化”。
- 测试：新增 `test_research_apply_gold_range`（真实 SQL＋写入器，两区深度合计 10/11/12/20 及超范围拒绝）；容量测试新增回复 3 项与一条真实链路（分配→逐回合到位→ACTIVE→容量通知→重组入口标记，撤回立即生效、同回合分回立即恢复）。两套容量测试与新测试纳入 `CurrentGameplay`。两条冻结源对照测试（S7a4、S7a6）按既有做法给旧 `ResearchApply` 套用 B567 位数差异；邻里深度目录测试的内部载体数 25→26。

Runtime Impact Contract：生产者 `ResearchApply`（多一个金币载体：每次核对多读一次，只在金币系数 ≥32 时创建）与 Gameplay `CAPACITY_*` 回复；消费者为原生城市专家产出与容量窗口。无新增自动依赖、钩子或存档字段。验证：`CurrentGameplay` 58/58 `LOCAL_SIMULATION_PASS`；全量 501 个测试文件与 B566 基线（缺基线的 27 个在 HEAD 重跑）逐项对比，无新增失败。S1215 已安装：先按 B566 回执还原 B528.555 原包，再装 `9cc13e86`（313/313 一致，版本 594），回执 `B567.594-9cc13e8-playtest.json`。

**后续顺序**（Owner 2026-12-17 批准；Primary 核对审计所指代码自 B566 起未改，C1–C4、C6、C7 与 S1–S12 仍成立）：B569 C2 研究手稿 → B570 C1 商业暂缓增量被当作基准 → B571 C4 科研指导冷读档误撤 → B572 S2 总督残留分支＋S1 旧 Store 显示＋S3 测试替身改真实接口＋S6 商业多余捕获 → 之后 C6 回归文化城训练、C3/C7 先验证时序、S4/S5/S7、S8–S12 先测量。每批单独计划与提交。

**B569.596 洞见突破的最早准备城市须已确认合格**（S1219，`LOCAL_SIMULATION_PASS`；旧存档可用；正常游戏触发不到，不安排实测）：
- 问题（C2，STATIC_CONFIRMED，测试复现）：选最早准备城市时，确认失去资格的会取消准备，但等级读不出或投资待定的城市仍参与先到先得，可能被选中后消耗准备、抽随机数并授予科技，而没有确认它仍是科研 IV 级。
- 修正：最早准备的城市必须已确认合格才消耗。它无法判定时，本次突破不发生（Owner 2026-12-17 决定：丢失，不记录补发），不消耗、不抽取、不授予，它和后面城市的准备都保留，也不跳过它改用第二座城；记录 `RESEARCH_BREAKTHROUGH_CHECK` 原因 `RMS_HEAD_UNDECIDED` 及读取状态，读取异常另记入错误日志。确认失去资格仍照旧取消。
- 科技前置表：缺表（`RMS_TECH_CATALOG_UNAVAILABLE`）或有行无法解析（`RMS_TECH_CATALOG_UNRESOLVED`）时模块启动直接失败，不再静默当成“没有后续科技”；真正没有后续科技仍是正常情况。
- 未改：先消耗再授予、同一科技完成只触发一次、授予后立即读 `HasTech` 为假仍发通知（审计提示原生完成可能延迟，未验证前不改）。
- 测试：`test_research_manuscript.UndecidedHead` 5 项（头城读不出、投资待定、后城读不出不影响已确认头城、确认失格先取消、前置表缺失与无法解析），纳入 `CurrentGameplay`。

Runtime Impact Contract：生产者 `ResearchManuscriptProjects`（科技完成事件内的选城）；消费者为原生科技进度与洞见突破通知。无新增依赖、钩子、存档字段或读取：仍是每座已准备城市一次事实读取。新增的启动失败只在科技目录损坏时出现。验证：`CurrentGameplay` 66/66 `LOCAL_SIMULATION_PASS`；全量 501 个测试文件与 B568 全量结果逐项对比，除新增 5 项外无变化（临时 HEAD 工作树缺本机忽略文件，15 个文件无法载入，故改用 B568 结果作对照）。`test_b244_capital_storage` 中 `test_three_domain_slots_stable_and_both_venture_outcomes` 在未改动的 HEAD 上同样时过时不过（6 次中 3 次失败），属既有不稳定测试，与本批无关，未处理。未安装：随下一次安装一起装入。

**B570.597 商路待确认期间商业化不加钱**（S1220，`LOCAL_SIMULATION_PASS`；旧存档可用；正常游戏难以凑出“商路待确认时跨时代”，不安排实测）：
- 问题（C1，STATIC_CONFIRMED，测试复现）：商路待确认时重算商业化，深度与信誉取上次与当前较低值，时代却用当前值。进入新时代后算出的金币高于实际发放，增加部分被暂缓不发，但窗口与记录显示这个更高的数，下一次比较又拿它当基准。测试夹具中：发放 21 → 待确认中进入新时代，仍发 21 但显示 26 → 深度 3→1，按“低于 26”当作减少写入，实际发放反而升到 22。
- 修正：待确认期间时代也冻结在上次实际结算的值（Commerce.md 待确认保持上次实际金币载体、Network.md 待确认不部分重算），只有确认的减少会生效。同一例改为 21 → 21 → 17，商路确认后正常结算为 22；窗口显示始终等于实际发放。待确认期间：算出的数低于已发放金币（或上次金币未知而算出 0）即确认减少，照常撤减，即使上次写入未确认；与已发放相同则不写（不在待确认期间补修载体，原有规则）；高于已发放视为程序错误（`COMMERCE_CONTINUITY_INCREASE`），保留已发放金币；上次结算缺时代（`COMMERCE_CONTINUITY_BASIS_UNKNOWN`）、上次写入未确认或上次金币未知且不是减少时整体保持。原“暂缓增加并显示候选值”的分支删除。网络桥自身报告的仅连续性路径（商路移除、证据检查）同样适用。
- 未改：冷读档整体保留、来源城市读不出时沿用上次贡献、确认失去资格撤除、资本／发展投资交易规则。
- 测试：新增 `test_commerce_held_increase` 3 项（时代上升不显示也不发放、之后确认减少不加钱、商路确认后正常结算），纳入 `CurrentGameplay`。

Runtime Impact Contract：生产者 `Commerce`（待确认期间的计算与写入）；消费者为商业化金币载体与商业窗口、资本／发展投资读取的商业视图。无新增依赖、钩子、存档字段或读取。验证：`CurrentGameplay` 69/69 `LOCAL_SIMULATION_PASS`；全量 502 个测试文件与 B569 结果逐项对比，无新增失败。首版实现在全量中暴露 3 项回归（待确认期间金币不变时不补修载体；上次写入未确认时确认减少仍撤减），已按原有规则修正后重跑。未安装：随下一次安装一起装入。

**B571.598 科研指导来源等级不可读时不误撤**（S1221，`LOCAL_SIMULATION_PASS`；旧存档可用；需冷读档恰好读不出来源城市的启用等级，不安排实测）：
- 问题（C4，STATIC_CONFIRMED，测试复现）：读档后商路已确认、某座科研来源城的专业身份可从存档读出但启用等级读不出时，`NetworkInput` 把该城记为 UNKNOWN、等级填数字 0，网络仍可用；科研指导把这个 0 当成确认的 0 级，接收城最高等级变 0，存档恢复的科研指导载体被撤除（违反 NET-005：未知不等于确认，冷读档无可靠见证时保留，首个完整快照再对账）。
- 修正：`NetworkBridge.CurrentResearchBatch` 另列 `levelUnknown`（本会话从未确认过等级的科研来源）；科研指导的接收城只要有一个这样的来源，就报“来源启用等级暂不可读”并保留上次配置。只影响该来源的接收城；其它接收城照常更新。会话内曾确认、现暂不可读（RETAINED）的来源沿用上次等级；确认的 0 级、商路确认结束、本城学院确认缺失照常撤除。`levels` 原样（nil 仍表示不是科研来源）；学以致用读来源城自身等级，不受影响。
- 测试：新增 `test_research_guidance_unknown_source` 8 项，真实网络桥＋真实科研指导写入器同一运行（冷读档未知来源保留、无关接收城更新、恢复后对账、商路结束撤除、学院缺失撤除、确认 0 级撤除、会话内沿用等级），修复前 4 项失败；纳入 `CurrentGameplay`。

Runtime Impact Contract：生产者 `NetworkBridge`（科研批次多一个只读字段）；消费者科研指导（使用）、学以致用（不读）。无新增依赖、钩子、存档字段或读取。验证：`CurrentGameplay` 77/77 `LOCAL_SIMULATION_PASS`；全量 503 个测试文件与 B570 结果逐项对比，除新增 8 项外无变化（含旧式脚本测试输出逐一比对）。未安装：随下一次安装一起装入。

**Owner 决定 2026-12-18（NET05 正常初始化窗口）**：网络保留（整体待确认或单城来源事实未确认）持续一个完整回合即超出 NET-005 的“正常初始化窗口”：第 T 回合开始的保留，第 T+1 回合整回合未恢复，第 T+2 回合开始时报严重错误。依据：实机 B234 中 42 次标准化待确认与 11 次网络重新确认均在同一回合恢复；B232、B528 曾出现保留长期不结束、只在城市报告可见。B572 只做暴露（日志、原生通知、网络概况严重错误行），不改玩法。

**B572.599 网络保留超时提示**（S1222，`LOCAL_SIMULATION_PASS`，`USER_GAME_TEST_REQUIRED` 顺带观察；旧存档可用：新增一个通知类型，存档形状不变，同 B555 洞见突破通知先例）：
- 背景：NET-005 要求超出正常初始化窗口仍不可恢复时显示严重错误，此前未实现，卡住的保留只在城市报告写“待确认”。窗口按 Owner 2026-12-18 决定为一个完整回合。
- 实现：`NetworkBridge` 按玩家记录每个网络保留（整个网络待确认／仅连续性／排队；或单城事实 UNKNOWN、RETAINED、身份待确认），只存在当前会话、不写存档，不改变任何效果。每个保留的开始与结束写 `NETWORK_HOLD_START`／`NETWORK_HOLD_END` 日志，带起始回合、持续回合数与读取失败代码（`NetworkInput` 来源记录多一个仅诊断用的 `readError`，不进入任何签名）。第 T 回合开始的保留在第 T+2 回合开始时仍在，写 `NETWORK_HOLD_OVERDUE`，发一次原生通知“专业网络长时间未确认”（定位到该城，整网保留定位到首都；同回合多项合并为一条），网络概况报告顶部加严重错误行（对象、起始回合、中文原因，标明加成为上次结果、未对账）。恢复后清零，再次卡住重新计时并再次通知。
- 不在范围：只属于单个能力的事实（如学院建筑读不到）仍只在城市报告显示。读档后计时从读档回合重新开始。可能的正常来源：城市取得登记长期未完成时该城事实读不出，也会报出——按 Network.md 这本身就应查清。
- 测试：新增 `test_network_hold_overdue` 6 项（健康网络无提示、同回合恢复只记日志、T+1 不报、满一回合报一次并定位到城市且概况有严重行、恢复后重新计时、整网保留定位到首都），纳入 `CurrentGameplay`。已有测试中两处场景本就让网络保留跨过完整回合，现会发出提示：`test_network_turn_recovery_boundary`（负向保留持续 3 回合）补通知替身并断言恰好提示一次、商路恢复后严重行消失；`test_o7_runtime_gc` 的读档无商路与慢回收场景补通知替身。检查放在原有回合入口内（刷新失败也执行），不新增事件处理器，o7 工作计数不变。

Runtime Impact Contract：生产者 `NetworkBridge`（会话内保留计时、已有 `PlayerTurnActivated` 钩子上的检查、网络概况报告一行）与 `NetworkInput`（诊断字段）；新增数据库通知类型 `NOTIFICATION_SPC_NETWORK_HOLD_OVERDUE` 及文本。各网络消费方不变；无新事件、轮询或存档字段。验证：`CurrentGameplay` 83/83 `LOCAL_SIMULATION_PASS`；全量 504 个测试文件与 B571 结果逐项对比（含子测试与旧式脚本输出），除新增 6 项外无变化；`test_b244_capital_storage` 既有不稳定项本次通过。未安装：随下一次安装一起装入。

**B573.600 审计低风险清理 S2/S1/S3/S6**（S1223，`LOCAL_SIMULATION_PASS`；旧存档可用；正常结果不变，不安排实测）：
- S2 总督残留：ACTIVE 读取成功即为已知 0–4，`UNKNOWN_GOVERNOR` 已不再产生。删去 `CurrentSpecializationFacts` 的负向锚点阶段与 `AnchorUnavailable`，以及科研指导兜底、学以致用、跨区、学术交流、学术基建和商业的对应分支；投资待定、读取失败、学院确实缺失照旧。`activeStatus=='KNOWN'` 检查保留（投资待定仍需要该字段）。
- S2 专家支持顺序：已确认 ACTIVE 为 0 时，在读区域之前直接撤除支持；此前区域读取出错会把已确认的撤除变成保留。ACTIVE 为正仍须锚点证据（D0067：ACTIVE 0 无支持，规则未变）。
- S1：城市记录只有 schema 2/3，`NativeDescribe` 一律转 `Describe`；删去走不到的旧 E2 往返报告与“旧City账本冻结”迁移文字，以及只供其显示的 `exitReads`、`eventNames`。`nativeEvents`（首次失败记录仍用）、退出确认与 `[SPC][E2_NATIVE]` 打印保留。
- S3：`UnitSiteFacts.TargetCity` 只调用真实接口 `ReadAtSite`，删去退回全局 `Refresh` 快照的路径；6 个测试替身补上 `ReadAtSite`，无兼容垫片。
- S6：商业 `set()` 去掉“捕获后立即重抛”的包装（错误原样交给外层）。专业重组单位事件改用 `teamUnit` 过滤：已移除或其他类型单位正常忽略，查询故障与异常结果直接报错；团队指令的严格检查与回合末清除未配对事件不变。
- 测试：新增 `test_contract_cleanup_b573` 13 项（专家支持 4、目标城市 3、重组事件 4、商业写入失败与恢复 2），纳入 `CurrentGameplay`；其中 3 项在旧代码上失败（ACTIVE 0 先撤除、只认 `ReadAtSite`、查询故障暴露）。

Runtime Impact Contract：生产者 `EffectiveFacts` 不变；消费者只删去不可达分支，另有专家支持读取顺序与重组事件过滤方式两处变化。无新增自动依赖、钩子、数据库内容或存档字段；ACTIVE 为 0 时少读一次区域。验证：`CurrentGameplay` 96/96；全量回归与 B572 逐项（含子测试）对比，505 个测试文件中原有的失败项完全相同（3342＝3342），无新增失败，脚本式输出一致。

**B574.601 收回的文化城可训练人文考察团**（S1224，`LOCAL_SIMULATION_PASS`；旧存档可用；随易主实测顺带）：
- 问题（C6，STATIC_CONFIRMED，测试复现）：文化城失而复得后，若原生身份标记属性已不在，Store 凭完整收回证据按原城恢复（城市易主情形 R2／赠送 v3），恢复到 ACTIVE IV 后考察团训练资格、预留与创建却直接读属性并要求等于原凭据，于是资格查询显示不可训练、预留报 `SOURCE_REFERENCE_UNKNOWN`。原生 B103 直接夺回时属性仍在；属性缺失的收回目前只有本地模拟。
- 修正：`SPCExpeditionSpyGate.SourceReference` 统一使用 Store 已证实的身份（`HistoricalReference`：属性一致，或收回证据完整且属性缺失），生成与普通城市相同格式的来源引用。训练资格、精确查找、预留、创建及确认前复核与来源校验都改用它；资格检查中重复的被动观察 `finalBinding` 移除（Store 读取本身记录这次观察）。属性冲突（`PROGRESSION_BINDING_CONFLICT`）、同址新城（`PROGRESSION_REFERENCE_CHANGED`）、城市变化与确认前检查照旧拒绝；普通城市引用不变，不补写属性，不重新挂靠身份不明的单位。资格查询被拒时诊断另记具体原因代码（`readErrorCode`）。
- 测试：新增 `test_expedition_returned_source` 7 项（真实 Store、考察团与训练模块＋赠送收回：训练到出生且来源引用为 Store 凭据、创建通过身份检查、属性冲突拒绝、同址新城无身份、普通城市引用不变、预留后来源变化仍中止、资格查询原因代码），纳入 `CurrentGameplay`；其中训练、创建与原因代码 3 项在旧代码上复现失败。考察团测试替身（`test_expedition_spy_gate`、`test_expedition_training_ui`）补上真实 Store 接口 `HistoricalReference`；`test_expedition_spy_persistence` 的无效引用注入改到 `ReferenceParts`；`test_refactor_s9a3d` 的读取计数按新身份读取更新（城市标量读取 3→14 次，属性读取、事实采样与单位遍历不变）。`ExpeditionSpyGate` 自行引入 `NetworkInput`，不再依赖其它模块先载入。

Runtime Impact Contract：生产者 `CityProgressionStore.HistoricalReference` 不变（只读）；消费者 `ExpeditionTraining`、`ExpeditionSpyGate` 的身份检查改走同一 Store 核验：资格查询多 11 次城市标量读取（owner/ID/坐标），原生属性读取、事实采样与单位遍历不增加。无新增钩子、数据库内容或存档字段。验证：`CurrentGameplay` 103/103；全量回归与 B573 逐项（含子测试）对比无新增失败（基线因临时目录清空在导出的 B573 源码上重跑；仅基线环境下的打包类测试出现差异，`test_o8_integration_candidate` 在 B573 源码上同样失败）。

**B575.602 降级取消不受事件时机与入口读取故障影响**（S1225，`LOCAL_SIMULATION_PASS`；旧存档可用；不安排实测）：
- 问题 C3（STATIC_CONFIRMED，测试复现；原生时机未证实）：专业管理容量变化时，进行中的“研究手稿”当场复查，“已准备”城市只是标记，等下一次事件发布才检查。若同一城在两次发布之间 IV→III→IV，检查时只见 IV，“已准备”被保留并可在洞见突破中消耗，违反[研究手稿](../Design/Research.md)失效规则与 D0073“恢复不撤销后果”。两次容量确认之间原生是否必然发布一次事件尚无证据。
- 问题 C7（STATIC_CONFIRMED，测试复现）：时代对话与研究手稿的核对先读写入口标记，再处理“资格已失效”。资格已确认降级时若入口标记读取出错，整次核对中止，本轮不取消而是挂起，资格恢复后可能续跑。
- 修正：资格已确认失去时，先提交取消（时代对话本轮、研究手稿进行中的一轮或“已准备”），再处理入口标记与时代读取；入口故障照常报错，但不再挡住已确认的取消。容量变化通知带有变化城市列表，研究手稿对其中持有“已准备”的城市当场复查一次资格（与进行中一轮同一路径）。资格本身不可读时仍保留，不取消；不记录等级历史，不重放，不改洞见突破消耗顺序（B569）。新增诊断点 `RESEARCH_MANUSCRIPT_LOSS_FIRST`、`RESEARCH_MANUSCRIPT_PREPARED_CAPACITY`、`DIALOGUE_LOSS_FIRST`。
- 测试：新增 `test_qualification_loss_ordering` 7 项（真实研究手稿／时代对话模块与 Store），纳入 `CurrentGameplay`：已准备城 IV→III→IV 有／无中间发布均失效且无关城市不受影响、等级不可读时保留、时代对话与研究手稿（进行中及已准备）在入口读取失败时仍取消、时代对话等级不可读时保留；其中无中间发布与三项入口故障共 4 项在旧代码上复现失败，其余 3 项为对照。

Runtime Impact Contract：生产者 `ManagementCapacity` → `NativeFacts.Capacity(pid,changed)` 不变；消费者 `ResearchManuscriptProjects`（容量通知中对变化城市读取一次手稿状态，持有“已准备”者复查资格；已确认失去先取消）、`DialogueProjects`（已确认失去先取消）。容量变化仅由玩家操作触发，额外开销为变化城市各一次状态读取。无新增钩子、数据库内容或存档字段；正常结果不变。验证：`CurrentGameplay` 110/110；全量回归与 B574 逐项（含子测试）对比完全一致（3342 项失败／错误记录相同，新增测试文件全部通过）。

**B576.603 审计残留撤除与首个错误原因保留**（S1226，`LOCAL_SIMULATION_PASS`；旧存档可用；不安排实测）：
- S4 撤除（STATIC_CONFIRMED，正式代码无调用者）：人文考察团移动实验的锁定开关与两个探针函数（锁定后会暂停正常请求、回合与易主处理），以及无脚本、无文字的界面 `UI/ExpeditionMovementProbe.xml` 与其 modinfo 条目；历史测试 `test_expedition_movement_probe` 一并撤除，README 指向 B575 源码（`149334cc`）。`NetworkBridge` 只看出发方向的国内商路查询 `CurrentOutgoingDomestic` 及其构建撤除（开发投资已用双向查询）；借它检查有效性的测试改用 `CurrentDomesticPartners`，依赖单向结果的断言按双向更新（`test_b246_development`、`test_refactor_s5c2`、`test_o7_route_observer_retirement`、`test_network_turn_recovery_boundary`）。
- S5（STATIC_CONFIRMED，测试复现）：时代对话、研究手稿、工程研习与重组在启动完成前注册容量监听，后续启动失败时监听仍会运行；启动守卫现按 `OnCapacity(fn)` 自身签名纳入，失败模块的监听被调用即报 `STARTUP_FAILED_*`、不执行业务。事实分发（`FactConsumerBindings`）、事实投递（`FactChanges`，每张票据首次失败）与原生事实标记／容量监听（`NativeFacts`）在原有接住点把原始错误记入现有错误日志（`SafeCallbacks.Record`），后来的成功或别的失败不再盖掉第一次原因；隔离、按票据处理与唤醒不变，无重试。
- S7：`ExpeditionTrainingDiagnostics` 是 35 个文件共用的开发日志，保留。核对结论：`Failure` 只在 `Gameplay` 的诊断记录块内使用、`Report` 只供考察团窗口显示，都不决定玩法流程；`Failure` 是三项观察者隔离测试有意让其抛错的观察点，故计划中“改为直接调用分类函数”不做。考察团任务事实读取与杰作槽位读取遇程序错误（非 `MISSION_*` 原生不可读）时，把第一条原始错误随样本带回并记入错误日志；证据不确定时仍不发奖励。
- 测试：新增 `test_audit_residue_b576` 6 项，纳入 `CurrentGameplay`；6 项在旧代码上均失败（启动失败后监听仍运行、后来的监听或成功盖掉第一次原因为行为复现）。

Runtime Impact Contract：`ExpeditionSpyGate`（撤除锁；任务读取记录原因）、`ExpeditionSpyRead`（样本带首个内部错误）、`NetworkBridge`（撤除单向投影）、`RuntimeComposition`（守卫 `OnCapacity`）、`FactConsumerBindings`／`FactChanges`／`NativeFacts`（只增加错误记录）；modinfo 少一个界面文件。无新增钩子、数据库内容或存档字段；正常结果不变。验证：`CurrentGameplay` 116/116；全量回归与 B575 逐项（含子测试）对比：除上述有意改写外无新增失败；首轮发现考察团测试替身未载入 `SafeCallbacks`（`test_expedition_spy_gate` 夹具补载后任务相关 15 项恢复通过），`test_b244_capital_storage` 的 `test_three_domain_slots_stable_and_both_venture_outcomes` 为已登记的不稳定测试（B573 基线同样出现）。

**B577.604 正常流程少做重复工作**（S1227，`LOCAL_SIMULATION_PASS`；旧存档可用；不安排实测）：
- S10：事实分发每次都翻找所有保留投递寻找可重试项；现在以已有的精确计数 `retryReady` 为 0 时跳过（非 0 时顺序、重入、关闭与唤醒规则不变）。
- S8：同一次只读事实阶段内，专业管理容量记录每位玩家只读取并校验一次（`EffectiveFacts.PhaseToken` 提供阶段与代数）；容量写入、事实失效、写入窗口或阶段结束即作废，阶段外照旧逐次读取，无长期缓存。容量写入逻辑不变：审计所引“无到位变化时不写”已于 S1214 更正为“每回合写一次以推进记录回合”，该回合参与新分配的到账计算，不省略。
- S9：容量变化通知带变化城市列表时，时代对话、工程研习、研究手稿只复查这些城市（进行中一轮当场复查；研究手稿另查“已准备”）；预定释放、学分、时代变化等全国性后果仍在各自提交处唤醒全玩家；无列表的调用照旧。重组的团队范围检查不变。
- 测试：新增 `test_success_path_work_b577` 5 项，纳入 `CurrentGameplay`：零重试不翻找、有重试照常投递、一阶段一次读取且写入／代数／新阶段后重读、只复查变化城市、释放预定仍唤醒其它城；前三项在旧代码上失败，后两项为对照。
- 登记待办（无实测开销前不做）：S10 学术交流按批合并、未用事件字段（transfers、revisions）删除、商路伙伴结果少复制；S8 Store 基础值与投资值合并读取；S11 标准化只排队真正收件城、开发投资少重建与少复制；S12 界面列表少深复制、考察团目标少重复选择。

Runtime Impact Contract：`FactChanges`（零重试跳过翻找）、`EffectiveFacts`（新增只读 `PhaseToken`）、`ManagementCapacity`（阶段内共用一次记录读取）、`DialogueProjects`／`EngineeringStudyProjects`／`ResearchManuscriptProjects`（容量监听只复查变化城市）。无新增钩子、数据库内容或存档字段；正常结果不变。验证：`CurrentGameplay` 121/121；全量回归与 B576 逐项（含子测试）对比无新增失败（B576 首轮因考察团夹具未载入 `SafeCallbacks` 的 15 项现均通过；对 B575 仅多出已登记不稳定的 `test_b244_capital_storage` 一项）。

安装（S1228，2026-12-19）：按 B568 回执还原 B528.555 原包（`STABLE_RESTORED`）后以 `temporary_playtest.py activate` 装入 B577.604（`DEVELOP_ACTIVE`，回执 `B577.604-2781fde-playtest.json`），运行时 314/314 与源码一致 `edf09e8e3f16087df5f873c9e730516a8d402e69313b26e9b30f1020df9e886c`；审核删除 15 项（B568 已审 14 项＋B576 退役的 `UI/ExpeditionMovementProbe.xml`）。旧存档可用。

Git 元数据事故（已修复）：B574 前的 B573 基线回归以 `GIT_DIR`／`GIT_WORK_TREE` 环境变量运行全量测试，`test_temporary_playtest` 在临时目录执行的 `git init`／`git config` 因环境变量覆盖 `-C` 写入了共享 `.git/config`（`core.worktree` 指向草稿目录、本地 `user.name`/`user.email` 为测试身份）。后果：B574–B577 四个已推送提交作者显示为 `Fixture`，main 工作区一度显示为全部改动；无额外提交、分支或文件改动。S1228 已删除这三项配置，main 工作区恢复干净。Owner 2026-12-19 授权改写作者：B574–B577 与安装记录提交以原树、原信息、原时间重建，仅作者改为 Owner 身份，`--force-with-lease` 推送；新旧对应 ddb3d0b6→e9bc200c（B574）、149334cc→688635d5（B575）、2f1680f0→55217972（B576）、2781fdee→82cfd81b（B577）、df213016→8f3569ec（S1228 安装记录）。安装回执 `B577.604-2781fde-playtest.json` 内记录的是旧提交号，回执冻结不改；其源码哈希不变。以后基线对比改用独立检出目录，不再导出 git 环境变量。

### Network section (D0075)

B578–B579 历史证据。当前角色与界面见 [B580](#b580-plan)。Owner 2026-12-20 确认科研中文名（科研基础设施、科研指导、学术协作）并决定网络能力的显示位置（[D0075](../Design/Design_ChangeLog.md#accepted-d0075--2026-12-20)，S1230）。

**B578.605 城市详情网络小节**（S1231，`LOCAL_SIMULATION_PASS`，`USER_GAME_TEST_REQUIRED` 顺带查看；旧存档可用：只新增界面读取，存档形状不变）：
- 城市详情的专业机构列表下方新增“网络”小节，按本城实际参与的网络列行：科研网络、工业网络、文化网络（工作名），商业城另有“贸易中心”一行。行内只显示来源／接收（科研带等级）／分发 N 类／待确认，悬停说明给本城数字：科研指导来源城、最高等级、合格建筑数与合计科技；四级来源的学术协作点数；文化网络完整文明数与每名专家加成；工业网络模板来源与匹配项数；贸易中心正在分发的网络。没参与任何网络的城市不显示小节。
- 来源行按 Design 输出门槛：科研 ACTIVE I、工业 III、文化 IV，且已接入贸易中心；接收行要求本城确有生效结果（首都的自身接入也算接收）。网络正在确认时显示待确认并沿用上次结果；某一网络模块读不出时只有那一行待确认。
- 实现：`NetworkBridge.CitySummary` 只读已接受视图中本城的角色（不刷新、不推导、不复制整表）；`ResearchChair`、`ResearchExchange`、`CultureNetwork`、`StandardizationEffects` 各自记下上次实际写入的结果并新增只读 `Summary`；新模块 `NetworkPresentation` 组装行，城市展示读取在保护调用里附上，失败只清空网络小节；回复服务按字段白名单复制（最多 4 行、每行最多 64 个 ID）；界面 `Institutions` 新增小节与行，图标暂用原生区域图标。
- 测试：新增 `test_network_section_b578` 18 项纳入 `CurrentGameplay`：网络桥角色与不推导、来源门槛、无效果不显示、待确认沿用、单模块失败隔离、科研摘要为副本、界面行与说明、回复复制与上限、首都自身接入。
- 顺带修正：`CurrentGameplay` 要求登记方法名，B573–B577 登记的是类名，stage 一直报 `FAIL`（测试本身全部通过，此前汇报为通过有误）；现已展开为方法名，stage 为 `LOCAL_SIMULATION_PASS` 139/139。新测试借用的科研夹具会替换全局 Lua 运行时，已在调用后还原。

**D0076 网络接收开关**（S1232，仅 Design）：负责人决定每条到贸易中心的商路都贡献，城市级接收开关取代中心→目的城分发接收，经开关接收的每类网络宜居度−1（本城已持有且不增加任何东西时不计）；入口为城市项目列表即时切换（参照商业化项目，不用HD徭役式政策建筑）。[接受记录](../Design/Design_ChangeLog.md#accepted-d0076--2026-12-20)。B578 的“分发”显示随 B580 改写。B579 为独立可删的宜居度探针，验证 `MODIFIER_SINGLE_CITY_ADJUST_ENTERTAINMENT` −1 的挂上、撤下、叠加、读档与易主。负责人 2026-12-21 决定（[D0077](../Design/Design_ChangeLog.md#accepted-d0077--2026-12-21)，S1233）：免代价同类在任何用途上都不算经开关接收，不计入学术协作接收城；D0076 再无未决项。负责人 2026-12-22 新增（[D0078](../Design/Design_ChangeLog.md#accepted-d0078--2026-12-22)，S1234）：达到来源资格的城市免费获得自身网络效果，不需商路；科研城不计作自身学术协作接收城。随 B580 实施，当前代码只有首都自身接入（工业三级使用自身模板除外）。

**B579.606 宜居度探针**（S1235，`LOCAL_SIMULATION_PASS`，`USER_GAME_TEST_REQUIRED`；旧存档可用，但请用副本，测后不继续）：
- 新增三个内部载体 `BUILDING_SPC_NETWORK_COST_RESEARCH／CULTURE／INDUSTRY`（`Data/NetworkReceptionCost.sql`），各带一个 `MODIFIER_SINGLE_CITY_ADJUST_ENTERTAINMENT` −1；实测通过后由 B580 沿用。
- 诊断面板临时按钮“宜居度探针”：左键使选中城市在 0→−1→−2→−3→0 间循环，右键只读对比；中文简报列出预期与实测、需求、满意度、各来源变化和其他城市变化（观察奢侈品是否重新分配）。
- 短测步骤：连点三次；停在 −3 过一回合看右键简报；存档读档确认仍为 −3；第四次点击归零并过一回合。易主改在 B580 验收（负责人 2026-12-22 批准），因撤除由 B580 的正式生命周期代码负责。
- 验证：`test_network_amenity_probe` 8 项；真实游戏数据库副本试装三个载体；面板相关模块与 B578 基线逐项一致；`CurrentGameplay` 139/139。按探针批次政策不跑全量。
- Runtime Impact Contract：仅在点击时写入所选城市的载体。城市带有载体或本次会话测试过时，回合开始与读档完成各读取一次己方城市宜居度并写日志；否则只检查载体是否存在。无玩法规则读取本探针；启动或运行失败不影响面板其它功能。
- 安装（S1236，2026-12-22）：按 B577 回执还原稳定包后装入 B579.606（`DEVELOP_ACTIVE`，回执 `B579.606-c43243a-playtest.json`），318 个文件与源码一致 `97b6088ac0c7f5dd9fc70bc380a787503261d2e1adfe615a0fefec91d4e92895`；审核删除 15 项与上次相同。

**B579.606 实测（S1239）**：见[原生记录 §5](../Reports/Technical/Native_Engine_Observations.md)。两次三连加的 UI 原生娱乐与总量均落后一步，读档后 3 项合计 −3、全部撤除回到基线均已观察。未见 T10，不能推出 Gameplay 或实际结算时机。原四步短测由下列实验取代。

<a id="amenity-comparison"></a>

#### B579.607 宜居度对照试验（S1239，负责人批准）
- Runtime Impact Contract（L2，T01/T02/T06/T08）：仅同一测试城手动操作，A 原 Modifier、B 建筑 Entertainment=-1，互斥。Gameplay 以六个建筑的实际存在状态决定唯一一次增删，经 Probe 写屏障和新鲜回读；失败停止，不重放。没有网络消费者、补算、持久字段或其它规则变化。仅用存档副本。
- Gameplay 点击前后、测试玩家回合结束/开始只读该测试城；UI 点击前后、右键、读档、回合开始/结束按原探针比较本地城市（奢侈品可能跨城调整），每次每城最多六个存在检查和一组原生读数，未激活结束事件不扫描。仅保留标量与最近城市快照，日志沿用 B205 限额。失主不写，读不到记未知，禁用/移除探针不影响正式网络。核对面板生命周期、两组逐个撤除、外部玩家、读数滞后、同回合变化及真实 SQL 组装。实机须分别比较娱乐、总值、满意度及增长与产出修正，区分回合前后、读档和实际结算，不能从建筑存在推断立即生效。
- LOCAL_SIMULATION_PASS：test_network_amenity_probe 13/13（含真实 B205 日志格式、打断与无重放），test_p0_panel_current_layout 11/11，CurrentGameplay 139/139。只读打开配置的 HD 数据库，在内存副本按既有 Make_Hash 测试替身试装 SQL，A 三行各带一个 Modifier、B 三行 Entertainment=-1 无 Modifier。不能证明原生引擎接受负值。
- S1240：按 B579.606 回执还原稳定版后临时安装 B579.607 / modinfo607，源码 ec8578bf，318/318 MATCH，672048ac8f633d50f0791c4283b0213ee40a6fc82d5c03a77a35917f7b8013ac，`B579.607-ec8578b-playtest.json` DEVELOP_ACTIVE，B528.555 备份 310/310 MATCH。
- 原测试步骤（已结束）：从无载体副本选同一座城，A 左键三次（逐次等简报），过回合右键，左键三次逐项撤回，右键。B 同样操作，在三项时另存副本读档再撤。采集保持到最后一次右键后。若两组互斥提示，先撤原组。核对前后日志，NA 为未读到。易主仍留 B580。
- S1241 实测：本地 B205 会话 `session-20261224T180922Z-1c042a`，71 条探针记录，T9–13。A 组 Gameplay（seq 112/119/126/169/176/183）从 1 依次变为 0、−1、−2、−1、0、1，满意度在第二项加入时变档，T9 结束和 T10 开始仍为 −2。UI 添加时落后一步，T9 结束已一致。Gameplay 娱乐分项恒为 1，不能据此判断总量。增长与非食物修正仅 UI 可读，未独立测最终结算。读档保持另见 B579.606。B 组（seq 221–306）三项实际存在，双侧总量含跨回合均为 1，无第二次加载样本。T13 最后读取无载体。采集以 INTERRUPTED 结束，不补推未测项。
- 负责人决定：正式采用 A（每类独立 Modifier），淘汰 B。效果已正确生效时，原生城市面板及其它游戏界面的刷新延迟不阻塞验收，不强刷、不以 UI 读数驱动补写。该口径不豁免真实漏扣、重复扣减、撤回失败或本 Mod 的错误呈现。B579.607 含两组探针，正式开关另见 [B580](#b580-plan)。

Runtime Impact Contract（B578）：新增一个自动依赖——城市展示读取（打开或刷新城市详情时）读取网络桥本城角色与四个网络模块的只读摘要。不写入、不新增每回合工作、无新事件；四个模块只在已有写入路径上多记一份本城结果（会话内，不入存档）。展示签名加入网络字段，网络结果变化后面板重建，未变化不重建。验证：`CurrentGameplay` 139/139 `LOCAL_SIMULATION_PASS`；全量回归与 B577 逐项对比无新增失败。

已结束的工作线：易主收回诊断与修复（B558–B564，S1192–S1207），全文见下方 S1200–S1206 链接。

[S1200–S1206 全文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/f687349d2be5edf555a34098eb895bfc9dfd4854/Specialization/Status/Specialization_P0_Status.md) · [S1142–S1199 全文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/4e592a8593c3b9938de99b805f9c5d327a12f2b0/Specialization/Status/Specialization_P0_Status.md) · [更早全文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Status/Specialization_P0_Status.md)
