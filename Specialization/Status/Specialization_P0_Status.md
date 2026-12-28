# Specialization P0 Status

Document Owner: Codex
Status Revision: S1283
Implementation Build: develop B609.637 / modinfo637. Installed temporary B580.608 / modinfo608. Stable B528.555 / modinfo555.
Architecture Revision Reviewed: A0220
Design Revision Reviewed: D0079
Latest Accepted Design Revision: D0079
Design Sync State: D0079_EXPEDITION_ORDER_ACCEPTED
Work State: AUDIT_REMAINDER_AUTHORIZED

## CURRENT AUTHORITATIVE STATE

| Area | Current state |
|---|---|
| Objective | [Finish sampler scheduling, reporting isolation and release review](#audit-remainder). |
| Source and installation | Develop B609.637 / modinfo637 is **not deployed**. The last verified temporary installation remains B580.608 / modinfo608 from [bf187b47](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/bf187b471bc1935b3fc53285d87167a5a730f697). Stable main B528.555 / modinfo555. |
| Recovery | Active receipt at installation was `B580.608-bf187b4-playtest.json` (`DEVELOP_ACTIVE`). Recheck live bytes and the stable backup before any authorized change. [Installation record](#b580-plan) · [Restore procedure](../Architecture/Playtest_Workflow.md#temporary-development-deployment-and-restoration) |
| Owner test | The installed build still awaits the [B580 reception test](#b580-plan). [A was selected](#amenity-comparison). C2, D1 through D3, 4B through [4E](#research-withdrawal), B591, 5B, 5C.1, 5C.2, [5D.1](#investment-destruction), [5D.2](#expedition-destruction), [5D.3](#restructuring-destruction), [5E](#wonder-practice), [6A](#fact-failures), [6A follow-up and 6B.1](#trusted-levels) and [6B.2](#culture-eligibility) have local evidence only. The [C2](#b581-c2), [5B](#city-return-admission), [5C.1](#expedition-departure) and [5C.2](#returned-city-exits) native checks require a build containing their fixes. |
| Other observations | During ordinary play, note [network rows](#network-section-d0075), capacity HUD refresh, an overdue network hold or Expedition training after return. See [open checks](Playtest_Backlog.md#current-playtest), [capacity](#management-capacity), [audit follow-up](#b566-audit-follow-up) and [previous evidence by build](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/88f5e73dcf3291655d55c76732ddbd7cfd3a25b9/Specialization/Status/Specialization_P0_Status.md#current-authoritative-state). |
| Current boundary | Continue part 7 sampling, then parts 8 and 9. Do not change gameplay, save authority, activation scope or public support. Preserve B580 for the Owner. No deployment, game launch, main change or release. [Authority](../Workflow/Authority.json) · [Manifest](../Workflow/P0-H.json) |

## Recent checkpoints

维护约定（Owner 2026-12-07）：CURRENT 只写当前事实，覆盖而不叠加；每条进行中的工作线只保留一条滚动记录，安装并入其中；工作线结束后记录退出本文件，从下方 Git 链接取回。

<a id="audit-remainder"></a>
### Remaining audit corrections · Owner delegation

The Owner authorized Primary to audit, correct and verify the rest of the existing nine-part review on develop, then return it for final Owner review. Baseline [1dc7cb0f](https://github.com/WrathSK/Specialization-Gameplay-Redesign/tree/1dc7cb0f4058ad8eac49da0511136baac1b671c9) covers parts 1–5 and the first steps of part 6. Continue through the independent work below. Stop an affected item for a new gameplay, persistent state, architectural or support decision.

| Part | Scope and checks |
|---|---|
| 6B.3b–d | Trust successful reads. Preserve warm and cold network evidence, strict transactions, confirmed losses and first causes without optional probes. |
| 6C–F | Check worker reads, Research Apply inputs, ledger authority and documentation against the accepted rules. Preserve transaction order and real history. |
| 7 | Measure and narrow repeated work in Research, Industry, restructuring, Great Works and sampling where the existing evidence permits. Check independent failures, same-turn changes and limits. |
| 8 | Separate report reads from authoritative caches, version changes and publication. Verify both read orders and ordinary invalidation. |
| 9 | Review historical test dispositions, localization, publication gaps and remaining technical limits. Preserve frozen evidence and deliver a reproducible local verification record. |

Runtime impact follows [P01–P10](../Architecture/Specialization_v0.1_Architecture.md#runtime-integration-contract--p01p10). Reuse existing writers, receipts and causes. No new polling, saved fields, effects or inferred native timings. The Owner retains deployment, promotion, gameplay decisions and native testing for this review.

**Runtime Impact Contract · 6E.** The Store validates live debits on the current ledger read. A failed read still leaves the independently readable foundation available. EffectiveFacts joins the live anchor to that ledger and uses its verified revision. InvestmentAction owns consumption and readback. On load its existing city callback can record failures through the production SafeCallbacks service already required by Store. Keep the existing 32-entry bound. Do not add a listener, retry, property write, probe import or native scan. Test isolated faults and both pending stages through actual Store and recovery reads.

**Runtime Impact Contract · 7A.** Exchange already traverses the player for ordinary city inputs. Only a successful full traversal may cover remaining district notices in the same collected group. Preserve each refusal, independent claim, switch, proof and subsequent event. Bridge projects potential Exchange dependencies only when Research roles are uncertain, using bounded domestic route passes. Preserve the negative-only path. Test distinct hubs, a possible shared receiver, real binding calls, same-turn changes and failed readback. Manuscript earn and spend must derive from the same snapshot used for the stale check. No permanent cache or new proof request.

**Runtime Impact Contract · 7B.** The official UI event names building plot coordinates and HD Gameplay uses the fourth argument as owner. Use the existing DistrictCompleteness location rule only when the district or city and event owner agree. Otherwise retain the original owner candidates. Standardization owns the bounded queue and learned history. Eligibility, current building evidence, Store write, compare and readback remain mandatory. Confirm one observation per queued acquisition, already learned history, event isolation, delayed visibility, native failures and idle work. Keep failures in the existing production error log.

Capacity changes keep the immediate marker update for every listed city and the separate ordered fact delivery. Team commands depend on unit, turn, Identity and Potential. Keep player-wide team inspection on activation and direct movement events. ManagementCapacity may reuse a verified ledger only while EffectiveFacts retains that phase. Check same-turn loss and restoration, the unchanged player-turn route, write invalidation and release after both kinds of phase exit.

**Runtime Impact Contract · 7C.** GreatWorkFacts owns the current accepted sequence independently of the transport ACK, the retired Dialogue pair and downstream yields. Reuse equal UI content only if Gameplay accepted it. Keep session fences, bounded transport and idle behavior. Aesthetic, Meaning, Inspiration and Dialogue Effects may return specific failed cities. Preserve whole-call failures, startup scope, superseding notices and the one catch-up bound. Keep the original exception available without observers. Inspiration reads level and collection diversity. Drop its unrelated D notification after checking its dedicated carrier health, level, load, turn and slot events. Exercise acceptance, rejection, known and unknown samples, same-content recovery, isolation, reentry and no-work gates with Lua 5.1.

#### Verification in develop

**S1283 · B609.637 · 7C** · [Previous source](https://github.com/WrathSK/Specialization-Gameplay-Redesign/tree/a92e67c862433fcd78ee16b4fdaa3cb688fa5042). Separate processed and accepted collections. Retain only failed city work and remove Inspiration from D delivery.

The real UI and request route processed a rejected city sample. A hundred idle pulses sent nothing. The next equal observation was accepted once. Accepted UNKNOWN still deduplicated. All four owners completed city two after an exception in city one and retried only city one. The earlier all-or-nothing counter now requires one retained failure with the correct cause and zero sibling re-reads. Startup, reentry, level, depth, health and exception records passed. The depth fixture now requires zero Inspiration visits and checks both cities. The common delivery test uses ACTIVE. The old startup double now asserts the actual dispatch via P.Observe. All 53 related checks passed. Separately, the same 35 of 37 earlier K checks passed on B608 and B609 with Lua 5.1. Two assume implicit replacement on a duplicate Start, retired by B549 and disallowed by RuntimeComposition. The explicit shutdown test released handlers across eight sessions. Native packet ordering remains unverified.

CurrentGameplay 430/430 in Lua 5.1 with no skips or new static alarms. Local input SHA256 `cdcb794384d8d178bbe4ab08452c32a256e145eb17c170d7d520fb87a5d5ff0d`. No native run.

**S1282 · B608.636 · 7B** · [Previous source](https://github.com/WrathSK/Specialization-Gameplay-Redesign/tree/01e2a076392d14d752e5be9ce86f471dfc467b8e). Limit building and capacity work to evidenced cities. Release phase references.

The two-city fixture dropped from 100 unrelated level reads and 200 template reads in 100 idle publications to zero. A queued acquisition read presence once, down from two. Delayed acquisition, expiry, lookup failure, foreign plots and preserved history passed. The three-city capacity burst withdrew and restored the marker immediately. Each transition read one city instead of three and skipped the unit traversal. The player turn still refreshed teams. Lua 5.1 collected the phase after both return and exception. The same 35/39 Industry and Wonder methods and 27/37 B248–249 methods passed on both revisions. Keep historical failures separate from the current gate.

CurrentGameplay 420/420 in Lua 5.1 with no skips or new static alarms. Local input SHA256 `445a9f7699f5e2965f78f520b611f3debff472c1b17a56725b45a4fcc7194d65`. No native run.

**S1281 · B607.635 · 7A** · [Previous source](https://github.com/WrathSK/Specialization-Gameplay-Redesign/tree/0c2d435453dd3418fceb2a65a00a212294b39f19). Bound Exchange delivery and use one Manuscript balance for each mutation.

For 1, 2, 3 and 5 ordinary D notices in one five-city batch, Exchange visits fell from 5/10/15/25 to 5 each and depth reads from 4/8/12/20 to 4 each, with no writes. The first failed delivery retained its ticket even after another succeeded. An event raised inside a visit ran next. A disconnected unreadable city no longer blocks 2 → 4 points. An uncertain hub and a paid receiver shared by two hubs still block the relevant sums. Across 60 graph and fault combinations, all 2,992 unblocked receiver comparisons matched the actual relation builder. Earn and spend used two pre-write reads including the comparison, down from three. A thrown initial read or missing comparison made no write. These are local operation counts and injected reader faults.

CurrentGameplay 412/412 in Lua 5.1 with no skips or new static alarms. Local input SHA256 `b54af33604f48d162ce097ec4f564e4fbf7ad08294d6c344bdb85a68a1abacc4`. No native run.

**S1280 · B606.634 · 6E–F** · [Previous source](https://github.com/WrathSK/Specialization-Gameplay-Redesign/tree/ecd64484a282b6d09d4a3cfe2b9d9422d6c7e1ae). Check pending debits at the Store read boundary. Use the verified revision for committed levels.

Ten malformed pending inputs reached the old Store reader. The reader now rejects each, retains the original record and exposes its foundation independently. Six committed receipt faults still stop the record. Intent granted no level. A confirmed consumption committed once across two loads. Joined anchors still have to match. Current gameplay tests include restructuring, same-turn changes and investment exits. These were controlled saves, with no assumption of player input between synchronous writes.

The [content index](../Design/Content/README.md#现行条款的取代关系与实现精度) identifies earlier wording for Inspiration, Development route direction and integer Exchange. Accepted JSON and version history are unchanged. Gameplay declares 32 exits, 24 returns and four destruction notices across 36 registrations. Prior observations of 31 exits describe an older build.

CurrentGameplay 403/403 in Lua 5.1 with no skips or new static alarms. Local input SHA256 `9f36b1b935c5a96b39830741fde03ea15596524772ef3cd1988213568592faec`. No native run.

**S1279 · B605.633 · 6C–D** · [Previous source](https://github.com/WrathSK/Specialization-Gameplay-Redesign/tree/6691101cb9393278f4a622bddca745b4325d0ae7). Check native worker counts in both paths and restrict Applied Research to its own inputs.

The same reader rejected seven invalid returns in shared, direct and write contexts. A valid zero remained cacheable and a thrown object survived unchanged. On B604 the unshared paths accepted malformed counts. A missing Library tier held Applied Research at 1 Production per specialist after the Industrial Zone rose from D1 to D3. The real writer now installs 3. Infrastructure still waits for Campus D. Missing Workshop D still holds Applied Research and pillage withdraws it. Tier and count faults were injected. Two three-writer controls passed including the three-to-one shared read. The historical S6b test that deletes the required FactStamp API failed on both B604 and B605. A new case covers absent API and unavailable stamp separately.

CurrentGameplay 398/398 in Lua 5.1 with no skips or new static alarms. Local input SHA256 `5493cce231d8dae50fb000b32bee326b11bfab07bb5868fd6f8ce0ef8c408d14`. No native run.

**S1278 · B604.632 · 6B.3b–d** · [Previous source](https://github.com/WrathSK/Specialization-Gameplay-Redesign/tree/1dc7cb0f4058ad8eac49da0511136baac1b671c9). Trust confirmed levels. Preserve network and Commerce read failures across recovery.

Four of five new tests failed against the B603 readers. The real bridge, writers and transaction gates now keep the committed level IV when the foundation still reports I. A different Store token with the same native city property cannot inherit that level. The Guidance fixture now supplies the token that Store.Base returns. Its warm, cold and loss assertions are unchanged. A retained sample blocks strict transactions. Failed source reads kept 15 Gold without another read in five idle publications. Confirmed identity loss reduced it to 6 during pending topology. Only fresh confirmation restored 15. The production log keeps both initial and fallback causes. Ordinary holds produce no error. The unavailable reads and changed token were injected. These tests establish contract behavior only.

CurrentGameplay 391/391 in Lua 5.1 with no skips or new static alarms. Local input SHA256 `417700d2404800c33e2e3340ead850e19c1550cf5a040f494a17fd143046bcc1`. No native run.

<a id="network-commerce-tests"></a>

### 6B.3a · Network reads and Commerce qualification tests

**S1277 · LOCAL_SIMULATION_PASS.** The Owner approved tests only. The [B603.631 runtime](https://github.com/WrathSK/Specialization-Gameplay-Redesign/tree/fe40f9e6081993a307ef00b410ce1981c36441f0/Mod), Design and Architecture are unchanged. Git retains the [previous test inputs](https://github.com/WrathSK/Specialization-Gameplay-Redesign/tree/fe40f9e6081993a307ef00b410ce1981c36441f0/DevelopmentTests).

- [Network delivery](../../DevelopmentTests/test_network_research_receipts.py) injects a failure at the chosen reader. All four combinations of network capture and Academic Exchange reads ran through the real bridge, bindings and writers. A retained network sample blocked strict use. Only a failed Exchange read left its two receipts outstanding. Guidance completed in all four cases. Idle publication produced no retry. The next relevant confirmation settled the work.
- [Qualification](../../DevelopmentTests/test_trusted_levels.py) checks 85 identity, Potential and capacity combinations. Six invalid capacity values and an unregistered city failed before projection. The two pending Store writes preserved known III but withheld eligibility until IV committed. This replaces the [consumer shape assertions](../../DevelopmentTests/test_contract_batch3_asserts.py). [Reputation](../../DevelopmentTests/test_contract_batch5_own_payloads.py) distinguishes usable history, unavailable history, the isolated zero policy and inapplicable levels.

**Validation.** The shared regression selection changed, so both named gates ran. Use CPython 3.14.8, Lupa 2.8, Lua 5.1, the configured read-only HD database and `DevelopmentTests` on the import path.

```sh
python3 -B DevelopmentTests/run_refactor.py --stage NetworkResearchReceipts
python3 -B DevelopmentTests/run_refactor.py --stage CurrentGameplay
python3 -B -m unittest test_contract_batch3_asserts test_contract_batch5_own_payloads test_trusted_levels
```

NetworkResearchReceipts passed 53/53 (previously 51/51, unchanged measurements). CurrentGameplay passed 386/386 including all 53. No skips or new static alarms. The three test files passed 15/15 separately. Both stage artifacts under `local/refactor/` identify input SHA256 `4dc36f19010de65b889965ebeeedfabf6624dcc9b4c49e78c198f0b9dc8a8627`.

**Controls and limits.** In memory, the tests rejected six deliberate errors involving strict use, failed Exchange acknowledgement, pending investment, history, fractional capacity and missing registration. A separate experiment removing redundant successful-read checks passed 185 selected current methods and two additional FactUse methods. Neither experiment changed the package. Injected failures and observed Store writes establish no native timing, incidence or player action window. [B580 reception](#b580-plan) remains the installed test.

<a id="culture-eligibility"></a>
### 6B.2 · Culture eligibility and Dialogue failures

**B603.631 · LOCAL_SIMULATION_PASS (S1276).** The Owner approved 6B.2a and 6B.2b. Both changes were verified independently against [B602](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/39409d032f5a3b3ac74347bd3325017452ffbfc4).

**Runtime impact (L2, T01/T04/T05/T06/T08).** The Store, Management Capacity and EffectiveFacts still supply levels. Each Culture reader now shares its model's [eligibility rule](../Architecture/Specialization_v0.1_Architecture.md#事实保存与当前资格). Aesthetic starts at Culture III. Meaning, Inspiration and Insights Tourism start at Culture IV. Collection, history, depth and live reference checks remain in place. [Dialogue Effects](../../Mod/DialogueEffects.lua) uses the existing [bounded error record](../Architecture/Specialization_v0.1_Architecture.md#diagnostic-isolation). [Dialogue Projects](../../Mod/DialogueProjects.lua) stops a failed qualification read at the existing city boundary. No change to subscriptions, retry rules, saved data, settlement, Dialogue level-status or pending investment branches, report wording or network continuity.

**6B.2a.** The [four Culture tests](../../DevelopmentTests/test_culture_eligibility.py) went from three to four passes. On B602 an unavailable Aesthetic read reached the model even though the report showed the correct warning. Summary and detail now stop before calculation, leaving the installed benefit intact and the production error record untouched. Eight scoped capacity notifications left the other city untouched. Insights history was read only at Culture IV. The city remained at Culture III through the intent and confirmed consumption stages of an investment. It reached IV when the investment committed.

The four models agreed with the existing thresholds across 85 legal Store and capacity states, each read outside and inside a shared phase. Sixteen same-turn withdrawals and restorations also passed.

**6B.2b.** The [four Dialogue tests](../../DevelopmentTests/test_dialogue_read_failures.py) went from zero to four passes. When current facts and history both failed to load, the error record kept both causes in order after recovery. We repeated the Gameplay check with observers present and with their files and dedicated registrations removed. The missing module either raised an error or returned nil. All three runs retained the original read and validation errors. Two withdrawals and two restorations left the saved total at five.

The capacity and history checks covered the existing benefit policy. An invalid capacity entry held the same city's confirmed benefit. An inconsistent history total or a changed reference withdrew it. A fresh notification restored delivery. Eight idle publications caused no retry.

On B602 a marker failure could replace the original capacity error in the project view. The failed read now leaves the round pending and stops before reading the era or marker. The production event after capacity recovery resumed that round. Confirmed loss still cancelled before a broken marker read. All 26 checks in the Dialogue comparison passed. They form part of the 100 checks below.

**Validation.** `python3 -B DevelopmentTests/run_refactor.py --stage CurrentGameplay` passed 381/381 including all eight new methods. No skips or new static alarms. CPython 3.14.8, Lupa 2.8, Lua 5.1, configured read-only HD database. Stable input SHA256 `40debfa77d47439b7e2bf441c1904b851dd00f4874388f4d77cede63402c9af6`.

**Separate comparison.** Both builds passed the same 96 of 100 related checks, including the 26 that overlap CurrentGameplay. The unchanged failures involve a [fixture missing P.Observe](../../DevelopmentTests/test_refactor_s5d4c5.py), a [return assertion before publication](../../DevelopmentTests/test_refactor_s5d4c6.py) and [two Great Work tests](../../DevelopmentTests/test_great_work_notifications.py) expecting immediate acknowledgement after a failed write or requiring Lua 5.5 and package 200. In separate in-memory controls, supplying the missing fixture method allowed startup, publication restored the returned city's effect and a fresh collection sample cleared the failed receipt. Both builds also passed three out of four additional legacy checks. All three Dialogue controls passed. The [Inspiration check](../../DevelopmentTests/test_culture_inspiration_automatic.py) rejects eight eras, which the [current contract tests](../../DevelopmentTests/test_refactor_a8.py) accept. The compared tests retain their original assertions.

**Limits.** These local tests use simulated engine objects. Injected faults and observed investment stages establish neither native incidence nor a player action window. B603 is undeployed. The [B580 reception test](#b580-plan) remains the installed task.

<a id="trusted-levels"></a>
### 6A follow-up and 6B.1 · Culture source errors and trusted levels

**B602.630 · LOCAL_SIMULATION_PASS (S1275).** [Culture Network](../../Mod/CultureNetwork.lua) now supplies `CN_SOURCE_UNKNOWN` when a receiver read fails and the network checks an established source for loss. On [B601](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/0640502cb5270d9e1f7dba7c701e4d893921cec8), a second read failure could lose its source city and cause. Both errors now reach the existing bounded production record. [Diagnostic contract](../Architecture/Specialization_v0.1_Architecture.md#diagnostic-isolation)

**Runtime impact (L2, T01/T04/T05/T08).** [Specialist Support](../../Mod/SpecialistSupport.lua), [Cross-disciplinary Research](../../Mod/ResearchCrossModel.lua), [Applied Research](../../Mod/ResearchApplyModel.lua) and [Research Infrastructure](../../Mod/ResearchInfrastructure.lua) rely on the [level contract](../Architecture/Specialization_v0.1_Architecture.md#事实保存与当前资格). The Store, Management Capacity and EffectiveFacts still own the evidence. Level I support, level II housing and GPP, and the Research effects retain their eligibility rules. Confirmed zero settles support before a district read. Ownership, first-district matching, completion, damage, depth, worker and reference checks remain in place. No change to notifications, receipts, network continuity, transaction gates or saves. No additional read, retry or observer dependency.

**Local evidence.** The changes were checked separately with simulated engine objects.

- [Culture](../../DevelopmentTests/test_fact_read_failures.py) passed three of four cases on B601 and all four after the one-argument correction. Only the combined failure changed. Each city was sampled once across eight idle drains. The double failure retained the existing benefit without a write. A confirmed source downgrade withdrew it despite receiver failure. The unaffected peer kept its benefit. A fresh source notice updated the benefit, and the next receiver notice discharged its outstanding obligation.
- [Levels](../../DevelopmentTests/test_trusted_levels.py) and the [Infrastructure writer](../../DevelopmentTests/test_fact_read_failures.py) passed before and after removing the repeated checks. The tests exercised the real Store and capacity ledger across 85 states both outside and inside a shared phase, 16 same-turn withdrawals and restorations, and six restructuring cases. Six invalid capacity inputs stopped both projections in the producer. The report retained `CAPACITY_ENTRY_INVALID`. Infrastructure read depth and workers only for eligible Research IV in the six transitions.
- A separate investment trace kept ACTIVE and Potential at III while the operation was pending, then advanced both to IV on commit. Qualification stayed unavailable until commit. This trace establishes no player interaction window.

`python3 -B DevelopmentTests/run_refactor.py --stage CurrentGameplay` passed 373/373, including all five new methods. No skips or new static alarms. CPython 3.14.8, Lupa 2.8, Lua 5.1, configured read-only HD database. Input SHA256 `d9157d385fcbe687bfebdc2c71d924dc7e0a4b499f360c3c2bc808f5b62dbe82`.

**Related checks.** Reading the seven changed runtime files from B601 and B602 with the same fixtures gave 57/68 and 58/68. Of those methods, 29 overlap CurrentGameplay. Two further [Industry support checks](../../DevelopmentTests/test_refactor_s5d4b1.py) passed on both builds, including withdrawal and recovery without a new sample.

The ten unchanged failures consist of five [support fixtures](../../DevelopmentTests/test_refactor_s5d4c2.py) loading the retired `Lv3Effects.lua`, three [consumer fixtures](../../DevelopmentTests/test_refactor_s6c.py) overriding the `audits` table with a function and two [Cross tests](../../DevelopmentTests/test_refactor_s5d4c1.py) expecting the former artificial damage policy. The [current damage, loss and recovery controls](../../DevelopmentTests/test_refactor_s7a3.py) passed. The first eight also ran successfully in separate in-memory experiments with the current support module, a Store double and distinct fixture names. These experiments do not change the original results.

**Limits.** The injected failures establish local behavior. Native occurrence and timing remain unverified. B602 is undeployed. The [B580 reception test](#b580-plan) remains the installed task.

<a id="fact-failures"></a>
### 6A · First failure of a fact read

**B601.629 · LOCAL_SIMULATION_PASS (S1274).** The approved 6A.1 and 6A.2 changes preserve the cause of a failed eligibility or worker read. On [B600](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/a5425af4363b45ee31c92f823861fb928b7f5638), a short effect code could hide an investment error, a bad district reference or an exception from the game interface. [A0212 contract](../Architecture/Specialization_v0.1_Architecture.md#diagnostic-isolation)

**Runtime impact (L2, T01/T04/T05/T08).** The five Culture effects use the [current facts](../../Mod/CurrentSpecializationFacts.lua) result before calculating benefits. Aesthetic, Meaning, Inspiration and Insights Tourism identify the affected city. [Culture Network](../../Mod/CultureNetwork.lua) identifies the failing source or receiver and shares the failed sample for the rest of that batch. [Research Infrastructure](../../Mod/ResearchInfrastructure.lua) and [Commercialization](../../Mod/Commerce.lua) stop the affected projection on a reader error. Production uses its existing bounded record. Notifications, delivery obligations, payment, history, confirmed withdrawal and pending network continuity keep their existing owners. No extra event, traversal, native read, retry, saved field or observer dependency.

**Local evidence.** The [eight methods](../../DevelopmentTests/test_fact_read_failures.py) passed 0/8 with the ten affected Lua modules read from B600 and 8/8 on B601. The same fixtures inject failures into the actual effect owners. Game objects and event delivery are simulated.

- A failed collection read kept the affected city's benefits. Its peer withdrew the confirmed loss. The two-city notification remained pending as a unit until the next sample. Insights history stayed unchanged. A network failure retained the receiver obligation through eight idle drains with one failed read. The next relevant notice reconciled it.
- An invalid Commerce anchor failed before any native worker read. A native exception kept the installed 15 Gold and blocked configuration. A confirmed zero withdrew the Gold and two workers restored it in the same turn. Research kept its coefficient of 7 through both reader failures, withdrew at zero and recovered at two. The standalone report preserved the native reason without retrying a supplied reader.
- Gameplay startup and two Aesthetic deliveries preserved the cause with observers present and with optional files and registrations removed under both missing-include behaviors. The successful delivery cleared the city error.

`python3 -B DevelopmentTests/run_refactor.py --stage CurrentGameplay` passed 368/368 including the eight methods and 30 RuntimeIsolation checks. No skips or new static alarms. CPython 3.14.8, Lupa 2.8, Lua 5.1, configured read-only HD database. Input SHA256 `6a475763bd5b1153a4eaf5ebd34542264069e59e9357809c590a52c71895014c`.

**Related checks.** With `DevelopmentTests` on the Python import path, both revisions passed 90/93. Three passing methods overlap CurrentGameplay.

```sh
python3 -B -m unittest -q \
  test_refactor_s5d4c4 test_refactor_s5d4c5 test_refactor_s5d4c6 \
  test_network_effect_fact_receipts test_refactor_s6b.RawFacts \
  test_pu01_fact_use.ActualInputs test_contract_batch3_asserts.FactUse \
  test_audit_residue_b576.FirstCause
```

The same three historical cases failed on both revisions. The Inspiration startup fixture omits `P.Observe`. The Insights return assertion runs before the queued publication. The legacy worker fixture removes `FactStamp`. Separate in-memory checks with the observer entry, the publish event and a callable stamp returning nil reproduced the expected single-city dispatch, restored benefit with unchanged history and two fresh reads. Original assertions and results are unchanged.

**Limits.** These faults establish the response to an injected failure. Their frequency and occurrence in native play remain unknown. B601 is undeployed. The [B580 reception test](#b580-plan) remains the installed task.

<a id="wonder-practice"></a>
### 5E · City Wonder practice, Crew prices and history notifications

**B600.628 · LOCAL_SIMULATION_PASS (S1273).** An Industry IV city completing its first Wonder should quote 364 Production for a new tier I Crew at standard speed. Under an injected city binding failure, [B599](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/9a0c7ac24293dc45d45636c00ecf53191e4c365a) could accept the old 390 using an earlier empty scan. An already started 390 order must keep that price. The same distinction applies at the third and sixth Wonders, where the new price falls to 338 and 312. [Industry rules](../Design/Content/Industry_D0074.json) · [A0211 contract](../Architecture/Specialization_v0.1_Architecture.md#industry-history-and-typed-knowledge-b233)

**Runtime impact (L3, T01/T02/T04/T05/T08).** [History](../../Mod/IndustryHistory.lua) keeps the actual completing player's credit independent of city practice. A receipt without a permanent token can identify a gap in the current city's evidence. Only confirmed local evidence closes it. History reports distinguish a lower bound from a failed reference read. A fresh IV quote needs usable practice. [Crew](../../Mod/CrewProjects.lua) checks again at reservation. III remains at 150%. Paid orders retain their places, price, capacity and progress under the existing queue and source checks. Completed Study levels are unchanged.

A new unbound receipt or the first failed quote read can request one local Wonder catalogue scan at an existing synchronization point. A negative result schedules no repeat. A local addition or restored quote wakes Crew for that city. Two cities changed in one flush shared one player inventory read. The existing native completion listener and national Study notice remain separate. A failed submission retains the original cause and committed history. Delivery may have occurred. No replay is attempted, so a consumer can stay stale until its next relevant update or load. A failed storage readback still holds history. No new native event, persistent field, save conversion or probe dependency.

**Local evidence.** The [14 methods](../../DevelopmentTests/test_wonder_practice.py) exercise 37 scenarios with the production Store, capacity, history, Standardization, Study, fact delivery and Crew modules. Cities, native queues, buildings and event inputs are simulated. Unrelated subscribers are stand-ins. The same scenarios passed 8/37 with the two B599 modules and 37/37 on B600. The six binding faults at the three price changes admitted the stale quote on B599. They now withhold both prices until proof. Controls include duplicate events, two gaps, a changed ID before Industry entry, same-site replacement, fresh Lua sessions, paid resumption, failed storage, submission faults on either side of enqueue, and absent or throwing observers.

`python3 -B DevelopmentTests/run_refactor.py --stage CurrentGameplay` passed 360/360 including those 14 methods, with no skips or new static alarms. CPython 3.14.8, Lupa 2.8, Lua 5.1, configured read-only HD database. Input SHA256 `3b98ba23cacefa8d0847a852cef806c184a19e34d8c040a8ef2b5f062e3cbce8`.

The following related checks passed 94/94 with `DevelopmentTests` on the Python import path and `SPC_OFFICIAL_ASSETS` pointing to the official Assets directory. Some checks overlap CurrentGameplay.

```sh
python3 -B -m unittest -q \
  test_shared_diagnostics.IndustryIsolation test_b237_crew_continuity.Continuity \
  test_b239_crew_occupancy.Occupancy test_b239_crew_occupancy.OccupancyUI \
  test_crew_cancel_receipts test_pu05a_receipts test_o4_crew_target_queue \
  test_o4_crew_wonder_site test_b236_crew_ui.CrewProductionUI
```

**Evidence limits.** A separate 99-method historical comparison passed 89 on both revisions. The same ten failures involve legacy Lua and event fixtures, retired probe paths and older report or layout expectations. Two other [historical scripts](../../DevelopmentTests/Test_Catalog.json) still require a retired game path. No legacy assertions were changed. The injected failures establish contract behavior only. No native incidence, Production debit or live UI timing is established. B600 is undeployed. The [B580 reception test](#b580-plan) remains the installed task.

<a id="restructuring-destruction"></a>
### 5D.3 · Bound restructuring team on permanent target destruction

**B599.627 · LOCAL_SIMULATION_PASS (S1272).** Under [D0061](../Design/Shared.md#和平受让多次转手与同址重建), destruction of a target before configuration ends its transaction and dissolves the bound team. On [B598](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/70e23def58eae015af857e0155b3cf4fe47eadd0), the Store discarded the transaction but left the surviving unit bound to the lost city. Losing only the training source still allows configuration at the original target.

**Runtime impact (L3, T01/T02/T04/T06/T08).** After verified destruction and site release, [Restructuring](../../Mod/Restructuring.lua) uses the existing notification to read a detached team reference by permanent target token from the [Store](../../Mod/CityProgressionStore.lua). A prior handover already ended local ownership. Unrelated and settled records need no unit lookup. The existing dismissal checks one live binding and confirms removal by ID. Errors stay with the named subscriber and token, independent of other exits and optional observers. No new event, scan, saved field, retry or repair of historical records.

**Verification.** The same [84-case comparison](../../DevelopmentTests/test_restructuring_destruction.py) passed 68 cases on B598 and all 84 on B599. The 16 direct target losses now dismiss the team exactly once. The 12 transfer cases and 56 training-source or unrelated-city controls still pass. All seven methods passed 110 cases in total, including separate Lua sessions, two losses in one turn, reused IDs and injected failures. The tests run the actual Store, capacity, restructuring and shared cleanup owners with simulated cities, units, properties and event delivery. [A0210 contract](../Architecture/Specialization_v0.1_Architecture.md#restructuring-teams-on-confirmed-target-destruction)

`python3 -B DevelopmentTests/run_refactor.py --stage CurrentGameplay` passed 346/346 with no skips or new static alarms. CPython 3.14.8, Lupa 2.8, Lua 5.1, configured read-only HD database. Input SHA256 `7551be0b303cff9b6ba4d941414c1c1617be3d365f00501ed9eeba23334c9b9f`.

The ownership, cleanup, investment, Expedition and restructuring checks passed 105/105. Some also run in CurrentGameplay. From the repository root, run

```sh
PYTHONPATH=DevelopmentTests python3 -B -m unittest -q \
  test_city_ownership_cases \
  test_city_peaceful_acquisition \
  test_restructuring_completion \
  test_pu08_cleanup \
  test_shared_diagnostics.IndustryIsolation \
  test_investment_destruction \
  test_expedition_destruction \
  test_b247_restructuring.Service.test_source_identity_exit_and_transfer_does_not_destroy_team \
  test_b247_restructuring.Service.test_target_transfer_destroys_bound_team_and_disruption_only \
  test_b247_restructuring.Service.test_full_command_flow_exact_consumption_no_timer \
  test_b247_restructuring.AdditionalStore.test_loss_after_consumed_receipt_before_finalization_discards
```

**Native limit.** [B559](../Reports/Technical/Native_Engine_Observations.md#city-ownership) recorded the player conquering and razing a city. Destruction during an unfinished restructuring remains a simulated trigger. No deployment or native acceptance. The [B580 reception test](#b580-plan) is unchanged.

<a id="expedition-destruction"></a>
### 5D.2 · Expedition orders and archives after confirmed destruction

**B598.626 · LOCAL_SIMULATION_PASS (S1271).** [D0079](../Design/Design_ChangeLog.md#accepted-d0079--2026-12-27) extends D0063 to confirmed permanent destruction of the training city. On [B597](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/08d34e26bab7c19716e8c4ea44a42a841f6f0137), destruction could leave an unfinished order holding the national place or a surviving team without a way to select another archive. The [Store](../../Mod/CityProgressionStore.lua) now supplies the old coordinates along with the last local owner, city ID and permanent token. Composition reserves Training alongside the two [investment owners](#investment-destruction). Destruction after a completed handover sends no second exit.

**Order and team.** [Training](../../Mod/ExpeditionTraining.lua) reads one player record and matches the saved reference. An unrelated notice needs no unit scan. A verified unfinished order uses the existing saved stop field with a distinct cause. The next stable publish or same-build load can release the place only after the receipt, off-map and roster checks. A changed sample or ambiguous evidence keeps the place reserved. Unchanged idle pulses do not repeat the scan. For a formed team, the [Gate](../../Mod/ExpeditionSpyGate.lua) matches its current archive even while abroad. It ends unfinished work without credit, releases only owned sleep and preserves naming, arrival and past Insights. No new save field, native subscription, retry or UI path. [Contract](../Architecture/Specialization_v0.1_Architecture.md#考察团训练期间失城)

**L3 verification (T01, T02, T04, T05, T06, T08).** The same [10 methods and 185 cases](../../DevelopmentTests/test_expedition_destruction.py) ran in separate processes with the B597 and B598 modules. B597 passed 108, B598 passed all 185. In the original 120-case comparison all 12 order and 12 team failures now pass. The 72 transfer and 24 unrelated controls stayed green. Additional checks cover in-flight ID replacement, task and history ownership, late receipts, reader replacement, 12 fresh Lua VM loads, absent optional observers and injected startup and write failures. The real Store, Training, Gate, save cell, UI queue reader and both investment owners ran with simulated native objects, events and property storage. A failed subscriber leaves the other exits independent.

`python3 -B DevelopmentTests/run_refactor.py --stage CurrentGameplay` passed 339/339 with no skips or new static alarms, including the ten methods above. CPython 3.14.8, Lupa 2.8, Lua 5.1, configured read-only HD database. Source input SHA256 `f7943920bd2d9bc870772dde183c10555d1cd55f60a8bbcc94dafdc96426e379`. Separate overlapping coverage passed 140/140 with `python3 -B -m unittest -q test_expedition_training test_expedition_training_source_loss test_expedition_archive test_expedition_returned_source test_expedition_training_trace_integration test_pu08_cleanup test_investment_destruction` with DevelopmentTests on PYTHONPATH.

**Test fixture.** The previous archive button assertion counted a routed event even when the Lua 5.1 [refresh double](../../DevelopmentTests/refresh_fixture.py) failed on `table.pack` before returning. The [button check](../../DevelopmentTests/test_expedition_archive.py) now requires a successful open and a balanced refresh depth. Local result packing preserves trailing nils in Lua 5.1 and 5.5 without adding global functions. The three related fixture suites passed 63/63 (`test_expedition_spy_task.UIIsolation`, `test_expedition_spy_activity_integration`, `test_expedition_spy_activity_ui`). Production UI is unchanged.

**Native limit.** [B559](../Reports/Technical/Native_Engine_Observations.md#city-ownership) observed conquest before razing. Direct destruction while training or maintaining a team archive is a simulated trigger. No native acceptance or deployment. The installed [B580 reception test](#b580-plan) remains separate.

<a id="investment-destruction"></a>
### 5D.1 · Investment contracts after confirmed destruction

**B597.625 · LOCAL_SIMULATION_PASS (S1270).** Under [D0061](../Design/Shared.md#和平受让多次转手与同址重建), either critical city can end an open contract. B596 treated an unchanged owner and a destroyed city as a broken reference. This could stall another domain in the same source or leave the surviving target accelerated and occupied. Team lifecycle, training, general exception policy and historical repairs stay outside this batch.

**Runtime impact (L3, T01/T02/T06/T08).** The [Store](../../Mod/CityProgressionStore.lua) confirms destruction at the existing turn, load or founding boundary. It verifies the saved record and releases the site. Only if destruction ended an active tenure does it notify both investment owners of the departing local endpoint and token. A previous handover already ended that tenure. Each owner reads committed references and limits changes to open contracts on the exact token. The change preserves normal load reconciliation, immutable payment evidence, confirmed withdrawal before reuse and independent failure reporting. No new native event, world scan, saved field, polling or diagnostic dependency.

**Work and recovery.** The [A0208 contract](../Architecture/Specialization_v0.1_Architecture.md#direct-destruction-of-an-investment-city) adds two reserved duties. Capital checks only session links for open S-backed contracts, visits matching Store sources and excludes unrelated domains from payment. Development follows the existing occupancy and source indexes, including a city serving both roles. Its usual index rebuild follows a write or withdrawal. A failed effect readback retains occupancy for ordinary reconciliation. Successful exits cannot reopen a closed contract. A missing or failed owner remains visible in the production error log.

**Verification.** Separate processes ran the [13 methods with 37 cases](../../DevelopmentTests/test_investment_destruction.py) against [B596](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/7b0f954096a0efbb667ae19ca510ada2b13b242a) and B597. Ten controls passed on both. The other 27 now pass, including immediate re-signing by another city, same-turn changes, multiple contracts, startup failure and fresh Lua sessions. The fixtures use actual Store, capacity, price reader and investment modules with simulated cities, routes, worker facts, buildings, Treasury and event delivery. An additional 144 local combinations covered three lost-city roles, direct loss or three transfer paths, stable or either venture outcome, and four confirmation or refounding schedules. All 96 key-city cases terminated once. All 48 unrelated losses preserved normal settlement and completion.

`python3 -B DevelopmentTests/run_refactor.py --stage CurrentGameplay` passed 328/328 with no skips or widened static alarms. CPython 3.14.8, Lupa 2.8, Lua 5.1, configured read-only HD database. Tested source SHA256 `9685a9c2309cabe4add57bcce3064619db807742d57e1188604293cf348f1400`. Separate overlapping comparisons of 280 tests retained the same 56 non-passes on both builds. B241/B246/B247 accounted for 4/38/6, S6f for 3 and Store write boundaries for 5. Reload between source removal and confirmation can log `Store:commerce-tick` / `COMMERCE_CITY_UNKNOWN` before settlement in both builds. Reputation timing is unchanged.

**Native limit.** [B559](../Reports/Technical/Native_Engine_Observations.md#city-ownership) recorded a conquest followed by razing. Direct destruction during a tenure with outstanding contracts is a simulated trigger only. No new game test or deployment. Keep the installed B580 reception test separate.

<a id="returned-city-exits"></a>
### 5C.2 · Claim and network records after a second loss

**B596.624 · LOCAL_SIMULATION_PASS (S1269).** When a city returned with a different ID and changed hands again, the four exit handlers removed the correct buildings but looked up local records by the first registered ID. An active Claim could still try to look up the departed city at the turn boundary. Research summaries and dependencies could still refer to the departed city, and the Culture source cache could keep an unused entry.

**Runtime impact (L3, T01/T02/T06/T08).** Under [D0061](../Design/Shared.md#和平受让多次转手与同址重建) and the [A0207 exit contract](../Architecture/Specialization_v0.1_Architecture.md#和平交割与城市身份), each handler uses the Store's existing fourth argument `departingCityID` after its own withdrawal succeeds. [ClaimProjects](../../Mod/ClaimProjects.lua) clears scheduled work, pending updates and the published view. [ResearchChair](../../Mod/ResearchChair.lua) and [ResearchExchange](../../Mod/ResearchExchange.lua) forget their local records. [CultureNetwork](../../Mod/CultureNetwork.lua) releases only the departing source sample and its count. Receiver cleanup still uses location. Original identity, permanent Insights, passive holds on uncertain network facts, costs and retry rules are unchanged. No new listeners, scans, engine reads, saved fields or repair of earlier exits.

**Regression.** Separate processes ran the [same 24 cases](../../DevelopmentTests/test_returned_city_exits.py) with [B595](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/8fb9c2843a158817b40c8d93d318ed5060f089df) and B596. All 12 unchanged-ID controls passed both times. The 8 Claim, 2 Research and 2 Culture cases with changed IDs failed before the fix and now pass. Restoring each old handler individually reproduced its failure. Claim uses Store dispatch. The network fixture supplies the exit arguments to production consumers and checks subsequent notices, surviving cities and a pending route change.

**Additional local controls.** Simulated transfers covered 128 Claim combinations, 256 network departures with Store dispatch, 32 repeated notification sequences and 64 cases with Insights written by the Store. Follow-up checks found no residual Claim work or Research lookups for the lost city. Temporary Culture samples cleared while permanent history survived. Injected marker removal failures held the affected exit until the existing retry succeeded.

**Verification.** `python3 -B DevelopmentTests/run_refactor.py --stage CurrentGameplay` passed 315/315 and `--stage NetworkResearchReceipts` passed 51/51 with no skips or new static alarms. The targeted ownership, cleanup, network and capacity regression passed 235/235. Suites overlap. CPython 3.14.8, Lupa 2.8, Lua 5.1 for both registered stages, configured read-only HD database. Input SHA256 `0afc5a1ccb9f5a25a53a99dc0e19840cae549d703f0a4b481ef453bdf37c51a7`. The separate legacy [Culture suite](../../DevelopmentTests/test_culture_network.py) using Lua 5.5 passed 20/26 on both builds with the same five assertion errors and one missing retired `NetworkIsolation.lua` file. Its direct exit case passed.

**Native limit.** [B103](Validation/Results/Specialization_B103_E2_Recapture_Pass.md#observed-facts) establishes that a recaptured city can receive a different ID. A second loss and these stale records were reproduced locally only. No additional B580 test, deployment or game launch.

<a id="expedition-departure"></a>
### 5C.1 · Expedition training after a city returns

**B595.623 · LOCAL_SIMULATION_PASS (S1268).** After a return with a new ID, [ExpeditionTraining](../../Mod/ExpeditionTraining.lua) compared an order placed in the returned city with the city's first registered ID. A second loss could leave the national place held as `TRAINING_SOURCE_CHANGED` despite a verified transfer, confirmed marker removal and no surviving unit.

**Runtime impact (L3, T01/T02/T06/T08).** The [Store](../../Mod/CityProgressionStore.lua) passes the last local city ID as the fourth argument to each direct exit callback after matching the foreign city. [RuntimeComposition](../../Mod/RuntimeComposition.lua) already forwards the arguments. Only training uses the new scalar. The [exit contract](../Architecture/Specialization_v0.1_Architecture.md#和平交割与城市身份) preserves the original loss record, tickets, foreign target, retry bounds and completed exits. The [training rule](../Design/Culture.md#四级人文考察团) still requires the exact order, binding, withdrawal and unit evidence. No new listener, engine query, scan, save field, retry or repair of past exits. Formed teams retain their archive rules.

**Regression.** Separate processes ran the same six suites on [B594](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/eafc20b4ffb86bda09d19976b26d5ee0de296ae6) and B595 using the current fixtures for PU08 cleanup, training source loss, returned sources, archives, city ownership and peaceful acquisition. The result went from 96/101 to 101/101 methods. The five added methods cover the following cases.

- [ReturnedTrainingExit](../../DevelopmentTests/test_expedition_returned_source.py) uses the production Store, capacity arrivals, Gate and Training with simulated native events. Of 80 combinations of city ID, return type, marker and event order, 24 previously kept a place occupied after an ID change. All 16 repeated-return cases also failed before the fix. They now allow another eligible city to reserve after confirmed absence, including across reloads. The six positive or ambiguous evidence cases kept the place in both builds and now report the correct reason. Simulated marker removal failure keeps the place until the existing turn retry succeeds and absence is confirmed.
- [StoreComposition](../../DevelopmentTests/test_pu08_cleanup.py) checks all 32 declared exits through the Store and RuntimeComposition using recording callbacks. Each receives its own ticket, the original identity and the correct departing ID on both losses. Separate registration and startup checks use the current 36 owners, 32 exits and 24 returns. The cleanup fixture uses RuntimeCore's observation function.

**Verification.** `python3 -B DevelopmentTests/run_refactor.py --stage CurrentGameplay` passed 312/312 with no skips or new static alarms. The suites overlap. CPython 3.14.8, Lupa 2.8, Lua 5.1, configured read-only HD database. Input SHA256 `7341eb842b83e9aeb2d53a8cabb2ba040d215015859d3525253797f0dd74eeba`.

**Additional local controls.** Ten fresh-VM reloads confirmed that another city could reserve. Sixteen cases preserved a different city's ongoing order without a team write during transfer. Sixteen failed withdrawals completed after restoring marker removal, with and without an intervening foreign transfer or reload. Eight formed-team checks preserved unit identity and prior Insights through archive reassignment.

**Native limit.** [B103](Validation/Results/Specialization_B103_E2_Recapture_Pass.md#observed-facts) documents a recapture with a changed ID and missing marker. The subsequent order and second loss were simulated. If this occurs during [ordinary play](Playtest_Backlog.md#current-playtest) on a build containing 5C.1, check that a second eligible city can train after confirmed absence and a same-build reload. No additional B580 test, deployment or game launch.

<a id="city-return-admission"></a>
### 5B · City return and same-site founding

**B594.622 · LOCAL_SIMULATION_PASS (S1267).** A city returning without its original marker could regain its saved record while a provisional founding candidate still intercepted completions and reports. B563 and B567 logged `ACQUISITION_TRANSFER_TYPE_UNCONFIRMED` after `CityTransfered` (B205 sessions ending `07456e`, lines 233–234, and `48432b`, lines 754–755). The missed specialization and blocked later settlement were reproduced locally. The native logs establish the event sequence and warning only.

**Runtime impact (L3, T01/T02/T06/T08).** Under [D0061](../Design/Shared.md#和平受让多次转手与同址重建) and [A0188](../Architecture/Specialization_v0.1_Architecture.md#和平交割与城市身份), the [Store](../../Mod/CityProgressionStore.lua) keeps a provisional candidate after removal because a settler can found a successor later that turn. On a matching transfer it uses the existing site index and removal fact to retire only that waiting candidate before classifying first acquisitions. The original record alone checks continuity, exits and the return write. A rejected return stays held. Existing candidate errors and founding evidence remain intact. No additional engine queries, listeners, sweeps, retries, saved fields or retrospective completion inference. Removal uses the existing bounded candidate list.

**Regression.** The four [ReturnAdmission tests](../../DevelopmentTests/test_city_ownership_cases.py) use the production Store, FactChanges and EffectiveFacts with ordered simulated events. Against [B593](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/3a741b11e1435c029fa88244afc80d02c6e3b2c5), 52 of 133 subcases failed. All 133 now pass.

- Across 64 returns, 16 missing-marker cases previously missed the first Campus and 16 others kept a false admission error. The Campus now commits Research once for both eligible histories. Fixed claims and existing Industry keep their histories.
- Across 64 subsequent losses and settlements, 16 previously failed without a reload. Both same-turn and next-turn founding now create one independent record after destruction.
- The two-city case keeps the other city's early completion and discards the pre-transfer buffer for the returning city. Three injected return failures retain their original causes. A conflicting candidate retains its own error.

**Verification.** `python3 -B DevelopmentTests/run_refactor.py --stage CurrentGameplay` passed 305/305 with no skips or widened static alarms. CPython 3.14.8, Lupa 2.8, Lua 5.1, configured read-only HD database. Input SHA256 `d5233de22b8eafd9d140730861db48f7222b0c195422ad74b27e2dea117f79f6`. Additional local controls passed in 32 fresh VMs across reloads before and after the Campus and 16 paired runs with and without the ownership probe. Replaying 16 B567 events passed eight variants. Marker availability, initial profession, publication timing and subsequent construction were simulated.

**Historical comparison.** Separate processes ran the same 119 methods with the B593 Store read from Git and the working Store. B594 passed 114. Both runs had the same five failures in [PU07a](../../DevelopmentTests/test_pu07a_completion_scope.py) around completions with no attributable source. [PU07](../../DevelopmentTests/test_pu07_source_attribution.py) checks the later [source attribution contract](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/f6767845336ff6c7e2d5f794bccb5de3d8676bfd) and passed 34/34. The other methods cover city ownership, peaceful acquisition, Expedition training source loss and returned sources. No historical assertion changed.

**Native limit.** On a build containing 5B, recover an unassigned city awaiting its first completion. Without reloading, finish a Campus and verify one Research identity at Potential 1. A later district and reload must preserve it. The installed B580 test is unchanged. No deployment or game launch.

<a id="b591-contracts"></a>
### B591 · Reception, Research and diagnostic boundaries

**Scope (S1264).** The Owner approved all four follow-ups to the [B590 review baseline](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/6e340fdb74c3e138887bbfed9bf63e304f278200). Distinguish an unavailable reception plan from an internal failure. Review why a completed Research audit needs transaction readiness to cover older work. Keep Insight validation with Store and preserve request failures. Rely on the protected RuntimeCore observation interface at the three redundant call sites.

**Runtime impact (L3, T01/T02/T04/T05/T06/T08).** NetworkBridge owns view availability and publication identity. NetworkReception reconciles the same three costs under the saved switch. Propagate failures to the existing city audit and delivery boundary. Only ResearchChair and ResearchExchange may cover older work through their existing owner traversal. Check the actual visit, Store identity, epoch, fresh publication and acceptance by each writer. Preserve independent transactions, real losses, cold hold, ownership, newer tickets and no idle work. No second pass or new recovery path. The manual report reads history once. Gameplay keeps the failure cause without an observer. No changes to passive formulas, permanent data, event sources, strict transactions or deployment.

**Gates.** Compare the B590 cases with the repair under Lua 5.1. Force a broken derived view separately from a legitimate wait. Compare older and fresh district tasks with mixed facts, a failed writer, a changed city and an intervening invalidation. Check real Gameplay and panel handlers with optional observers present, missing and failing. Run the affected NetworkResearchReceipts and RuntimeIsolation cases and CurrentGameplay for shared delivery and startup. Native player timing and settlement remain unverified.

**B591.619 · LOCAL_SIMULATION_PASS.** [Reception](../../Mod/NetworkReception.lua) keeps applied costs for an unavailable plan. Cold input and an invalidated generation return explicit wait reasons. Injecting a broken derived view left the saved choice intact, recorded the actual error for city 5 and held one cost delivery. Both Research writers completed separately. Five idle publications made no writes. The test restored the view and used the existing targeted wake. No production retry was added.

**Research receipts.** With Industry city 3 unreadable, the same district change in city 5 now completes on either side of a valid effect publication. Neither path requires a click during the wait. Two writers visited ten cities in total and checked the two held identities on that pass. Capital access stayed blocked. An unreadable Research source kept the Exchange deliveries open while Chair completed. Negative-only route evidence still leaves Research duties outstanding. This narrows the [4B](#network-research-receipts) publication requirement without changing [4C](#network-reception-hold) loss timing.

**Reports and observations.** The [Store](../../Mod/CityProgressionStore.lua) validates saved history. The [report](../../Mod/SelectedCityReports.lua) reads once. Empty and 192-entry histories displayed normally. Corrupt and 193-entry histories stayed isolated without repair writes. Unavailable history shows UNKNOWN. An injected internal error now fails the panel request with the original cause, stage and no success token. The next request succeeds. Worker and focus events and two consecutive audits passed with observers missing or throwing. Five old fixtures now provide the same no-op `Observe` interface as RuntimeCore without observers.

**Evidence.** Before these changes, the strengthened [network selection](../../DevelopmentTests/test_network_research_receipts.py) passed 29/34. The [report failure test](../../DevelopmentTests/test_runtime_isolation.py) failed in five observer profiles (20/21 methods passed). Removing redundant protection also exposed the incomplete test doubles in 31 methods. The final CurrentGameplay selection passed 286/286 including NetworkResearchReceipts 35/35 and RuntimeIsolation 30/30 with no skips or new static alarms. Run `python3 -B DevelopmentTests/run_refactor.py --stage CurrentGameplay` or substitute either focused stage. CPython 3.14.8, Lupa 2.8, Lua 5.1 and the configured read-only HD database. All three used input SHA256 `86c18471d6317303dd4247626ebb48d4cb246110acde3b0cfeefe4878df2edae`. Simulated timing, route loss and injected exceptions establish local behavior only. Player actions during a turn transition and native settlement remain unverified.

Local evidence under `local/refactor/` includes the earlier `NetworkResearchReceipts-cf792b4b79c7441f80c9c470cf4aba91`, `RuntimeIsolation-6fa8d541a6294b56bfc2625a3d3d3916` and `CurrentGameplay-1aa4188969a54c729bb157385b2e6e0b`. Final runs are `NetworkResearchReceipts-7c50238e861d4258997a1fc8a9bc3b5b`, `RuntimeIsolation-0e6f19e550ea41f185320adc4e0791cd` and `CurrentGameplay-79e965eecf354e2891c15d07fa035cc9`.

<a id="research-withdrawal"></a>
### 4A–4E · Network delivery, reception costs and confirmed withdrawals

**4E · Runtime impact (L3, T01/T02/T04/T06/T08).** The Owner approved a Research-only correction to the [4C observation](#network-reception-hold). NetworkBridge supplies the Store tokens from its existing Research projection. Keep the existing scoped notifications and separate audits. Each writer can subtract proved losses from its own last applied contributions for the same holder. Hold an unknown contribution, defer new grants and leave incomplete deliveries open. Only a current full effect publication can cover earlier work. Keep the current Campus and ownership exits, cost writer and strict transaction barrier.

**Work and verification.** Reuse the existing city traversal and bounded relationship sets. Keep scalar source levels and receiver depths per applied relation in the session only. Read back exact carrier writes before changing the applied record. No new event, scan of native routes, idle attempt, save data, diagnostic dependency or deployment. Check the B592 loss matrix, alternate paths, same-turn changes, cold load, unknowns, replacement, failure and confirmation with the two writers and real ordered delivery. Run NetworkResearchReceipts and CurrentGameplay because the projection feeds automatic cross-city writes. Native timing and settlement remain open.

**4E · B593.621 · LOCAL_SIMULATION_PASS (S1266).** In the four-trader fixture, the receiver's last connection to its hub disappeared while reception stayed on. With [B592](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/d5d39fefe6e33860d656fd228ba257386aac1c33), the three charges disappeared but Research Guidance stayed at 7 and Academic Collaboration at 4 until the next complete route publication. With B593, Guidance falls to 0 and Collaboration to 2 on the confirmed loss. The hub still contributes its own depth. Both Research deliveries remain open and transactions remain blocked. Confirmation closes them without another write.

**Applied contributions.** [Guidance](../../Mod/ResearchChair.lua) keeps the maximum of surviving applied source levels, capped by each current level. Applied building tiers distinguish a Tier III target from a two-point remainder after a failed removal. [Collaboration](../../Mod/ResearchExchange.lua) floors half the sum of surviving applied depths and drops lost members even if the rounded total stays equal. An injected failed creation during a 4 to 2 change keeps its original cause. Partial evidence cannot restore the missing points. Store tokens distinguish replacements even when the legacy property is identical. Confirmed transfer clears only the exiting holder's record. See the [hold contract](../Architecture/Specialization_v0.1_Architecture.md#network-pending-hold-and-confirmation-recovery).

**Controlled comparison.** Replaying the [49 selected methods](../../DevelopmentTests/test_network_research_receipts.py) with changed runtime files read in memory from B592 gave 34 passes. The remaining methods include the new projection contract and injected failures. Twelve of 15 nonempty loss sets exposed a Research discrepancy. B593 passed every set and all 24 same-turn orders, including each intermediate step. Further cases cover an alternate hub, equal and weaker sources, free self access, an unreadable survivor, a deferred increase, a cold aggregate without witnesses, independent write failures and 100 idle publications. Two writers visited ten cities per loss in the five-city retained-hub case with zero additional Store locator reads for held city work. The earlier native logs do not match a Research carrier and settlement to the loss window. No claim about native ordering, posting or player actions during a wait.

**Evidence.** CPython 3.14.8, Lupa 2.8, Lua 5.1 and the configured read-only HD database. `python3 -B DevelopmentTests/run_refactor.py --stage NetworkResearchReceipts` passed 49/49. Repeating with `--stage CurrentGameplay` passed 301/301 including those 49. No skips or new static alarms. Both used input SHA256 `830f60b0c7443ddb74704964644cebf5a76fd1637442c377a9a3b2841c57c744`. Local evidence under `local/refactor/` includes `RouteLoss4E-Audit-a37847210fcb4c48be1a1ed75d519065`, `RouteLoss4E-Before-e4e35f61f77b4ef1af8687f9732558bc`, `NetworkResearchReceipts-452286973f7d4838ae23d31fc9417397` and `CurrentGameplay-2d26e25c0e804ef1a2141d0c260d1f43`.

<a id="culture-write-failure"></a>

**4D · B592.620 · LOCAL_SIMULATION_PASS (S1265).** On [B591](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/5ddc8d7f4cb38fa85e80b01f04a15a7f79f6394f), a forced capacity change delivered separately before the first route sample left a city receipt held even after correct reconciliation. The three historical traces with capacity data showed a current ledger at load. Native occurrence and lost income remain unproved. The Owner approved only the independent failure reporting fix.

**Runtime impact.** [CultureNetwork](../../Mod/CultureNetwork.lua) retains the first operation, carrier ID and bounded reason in the existing receiver's unconfirmed write record. Further failures update the physical readback. The manual report preserves the current reason and can show the earlier failure for the matching reference. Successful reconciliation or confirmed exit retires the record. Delivery, pending holds, costs, writer ownership and saved data are unchanged. No new events, reads of native state, retries or observer dependency.

**Checks.** The strengthened [Lua 5.1 readback cases](../../DevelopmentTests/test_network_effect_write_boundary.py) exposed two failures before the fix and passed 6/6 after it. An injected refusal to remove left 3, a subsequent failed creation left 2 and route revalidation preserved both the initial removal error and the latest readback. The sibling reached 6 independently. Recovery required one write. All 24 comparisons across eight observer profiles agreed, including absent and throwing observers. Replaying 38 audit scenarios matched all 99 prior checkpoints for gameplay and delivery, allowing for the moved assertion line. Four injected failures now retain their original cause during a wait.

**Evidence.** CPython 3.14.8, Lupa 2.8, Lua 5.1 and the configured read-only HD database. Run `python3 -B -m unittest test_network_effect_write_boundary.CultureNetworkReadback` with `PYTHONPATH=DevelopmentTests` and `python3 -B DevelopmentTests/run_refactor.py --stage CurrentGameplay` (287/287, no new static alarms). Input SHA256 `def5c378f28fb0aef69c94e4ee16ec808b79a94771ac9917f149b729764cb2c7`. Local evidence under `local/refactor/` in `CurrentGameplay-d370d82415c841748c760f1ee0cc19a7` and `Culture4D-FirstFailure-2690118496f549818387d5c606d7d6b1`. No native or deployment claim.

<a id="network-reception-hold"></a>

**4C · B590.618 · LOCAL_SIMULATION_PASS (S1263).** The Owner approved a narrow correction under [NET-003 and NET-005](../Design/Network.md#未确认不等于失效). The fixture deliberately sends a switch request between invalidation and confirmation. Existing native evidence does not establish that a player can do this during a normal turn transition with the B580 switch, or that settlement is affected.

**Runtime impact (L3, T02/T05/T06/T08).** [Store](../../Mod/CityProgressionStore.lua) saves the choice immediately. [NetworkReception](../../Mod/NetworkReception.lua) reads the same three installed costs per visited city and changes none without a usable [Bridge plan](../../Mod/NetworkBridge.lua). The next ordered proof reconciles the saved choice even if the routes are unchanged. A pending offer comparison alone cannot block closing. Confirmed loss, ownership cleanup, strict transaction checks and all effect writers keep their existing rules. No new dependency, saved field, lock, poll, retry or observer.

**Before and after.** The [Lua 5.1 tests](../../DevelopmentTests/test_network_research_receipts.py) use the real action, Store methods, route bridge, ordered delivery and passive writers. Native routes, player timing, transport, city facts and building methods are simulated. On [B589](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/cbf2da3e688ecb059f3de682207408f8054a054f) the strengthened selection passed 26 of 30 methods. Four failed because closing cleared the cost before confirmation. In B590 all three examples below make zero carrier writes during the wait.

| Simulated close | B589 → B590 held cost count | Held output → first confirmation with reception off |
|---|---|---|
| Warm Research | 0 → 1 | Guidance 7 → 0 and both sources' points 4 → 2 |
| Reload with Industry and Research | 0 → 2 | Standardization 14 → 12 and Guidance 3 → 0 |
| Reload with Culture | 0 → 1 | Culture 2 → 1 |

Closing and reopening in the same turn preserves the applied cost. With route proof available and only a Culture comparison pending, closing removes the charge and extra Culture immediately. Confirmed loss of the Culture route after a pending close also removes both without replay on confirmation. Separate fixture checks reloaded the already closed preference during the wait and exercised confirmed ownership exit for all three examples.

**Evidence.** CPython 3.14.8, Lupa 2.8, Lua 5.1 and the configured read-only HD database. Run `python3 -B DevelopmentTests/run_refactor.py --stage NetworkResearchReceipts` and repeat with `--stage CurrentGameplay`. CurrentGameplay passed 271/271 including the 30/30 focused methods. No skips or new static alarms. Input SHA256 `96133391881c0e7b8f7e97724771431bb9ae976c5a07a92dd84ec3fe2fe2112d`. Local artifacts under `local/refactor/` are `NetworkResearchReceipts-3fb4d6c8ef774c469f5c571c04000d6e` (before), `NetworkResearchReceipts-84c1f63f49e24bc7b0cf2fd9da3a7673` and `CurrentGameplay-7accfb098780409f8d3cca441dde4517`.

**Separate observation.** With reception left on, removing traders 12 and 13 in the Research fixture produces the same result on B589 and B590. The last confirmed loss removes the charge under `RETAINED_NEGATIVE`. Guidance and source points remain at 7 and 4 until the route sample confirms 0 and 2. This is a distinct partial-proof path, observed locally only. Its withdrawal rules and the earlier Culture receipt observation remain outside 4C. Stop before 4D.

<a id="network-research-receipts"></a>
#### 4A and 4B · Network research delivery and proof recovery

**Approval (S1261).** The Owner approved 4A and 4B on [B588.616](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/d96fc195acd3ec94ce798c70a3fbcd73e309e96d). That approval covered publishing the Lua 5.1 counterexamples and controls first, then repairing ordered research deliveries. It excluded withdrawal timing, native UI refresh, save shape, deployment and main.

**Runtime impact (L3, T01/T02/T04/T05/T06/T08).** A route signal invalidates strict use immediately. NetworkBridge owns proof status, publication and reference identity. FactChanges and FactConsumerBindings route each registered cause to the existing writers. ResearchChair reconciles receiving cities and ResearchExchange reconciles contributing sources. A pure warm waiting notice alone requires neither research writer. A switch, source change, district change or confirmed loss still reaches its owners. Preserve installed passive effects, separate transaction checks, unconfirmed writes, former holders and all receipt duties outside this pair.

Use the existing synchronous proof and audit. A renewed proof with identical values can cover earlier city work, only for the same owner, consumer, matching reference and prior generation after successful coverage. Preserve the next same-turn change, failed sibling and uncovered work. Bound processing by outstanding delivery slots and the existing relevant city traversal. No extra player audit, sampling request, saved projection, native-object retention, observer dependency, timer or idle retry. Check a fresh VM and mixed local/network restoration, duplicate routes, independent free access, strict use during a hold, physical effects, write and audit counts, failure isolation, reference changes and reentrancy. Local event ordering and injected failures give no evidence of native timing or actual settlement.

**4A baseline on B588.616 · BASELINE_RECORDED_WITH_OPEN_GATES.** Run `DevelopmentTests/run_refactor.py --stage NetworkResearchReceipts` under CPython 3.14.8, Lupa 2.8 and Lua 5.1 with the configured read-only HD input. [The 15 cases](../../DevelopmentTests/test_network_research_receipts.py) use the real UI action, reception store methods, bridge, ordered delivery and both research writers. City facts, Campus depth, routes, transport, building methods and unrelated services are doubles. The fixture delays delivery until the route operation returns. Measured outputs are installed test carriers.

8 controls passed. 7 registered counterexamples were open on 4A. A pure pending notice added four error occurrences. Renewal left two city receipts after switching on, switching off, a source downgrade or a district change, and six after three cities changed. Under injected failed removal, Chair kept its two duties and the successful Exchange also kept one. Same-turn reentry, a replaced city and an old reference are independent controls. During a warm pending switch-off the fixture observed zero cost, guidance 7 and both source point amounts 4. Cold mixed outputs remained at 14 industrial or 2 cultural until renewal restored 12 or 1 respectively. These observations formed the [4C baseline](#network-reception-hold). There is no native timing or payout claim.

The unchanged CurrentGameplay selection passed 241/241. Runner and evidence checks passed 25/25. Input SHA256 `17061cf5e38f6da2e637169f8ceee35911b2f04a5ec01065f95b8ede6a1a42c1`. Local artifacts `NetworkResearchReceipts-aff1b1f1f3724b2fbe92b829c076edc3` and `CurrentGameplay-7c9a6a9a687644bf95da062a012837da`. No production source or installed bytes changed in 4A.

**4B · B589.617 · LOCAL_SIMULATION_PASS (S1262).** [4A baseline](https://github.com/WrathSK/Specialization-Gameplay-Redesign/commit/84526d554cb7b3c1f2f4cd4d415a936788f01c22) → [ordered registration](../../Mod/FactChanges.lua) → [bindings](../../Mod/FactConsumerBindings.lua) → [existing traversal](../../Mod/RuntimeWork.lua). A pure warm waiting notice now makes zero research calls and adds zero research errors. Mixed changes still run. The original switch, source and district cases now finish with zero held tickets. A refused Chair removal retains exactly its two duties while Exchange completes. Confirmed Campus loss still removes Guidance during a wait. Keep the first specific error when a later city merely refuses delivery.

Only Chair and Exchange opt in. Each writer with outstanding work can index its held tickets once per relevant drain, within the existing scope and receipt limits. A switch carries its holder token. For an id-only change, a refusal can capture the current Store token even before the first route sample. The existing traversal witnesses a matching city once per writer. [NetworkBridge](../../Mod/NetworkBridge.lua) checks the exact publication and current proof again at completion. An absent locator, old reference, partial input, failed registration or replaced ticket cannot release its prior duty. No additional audit, route request, idle retry, observer, saved field, transaction or effect-policy change.

**Local checks.** CPython 3.14.8, Lupa 2.8 and Lua 5.1 with the configured read-only HD input. Run `python3 -B DevelopmentTests/run_refactor.py --stage NetworkResearchReceipts` and repeat with `--stage CurrentGameplay`. 28/28 focused cases include the 15 unchanged 4A methods and 13 additional controls. All 7 counterexamples pass. CurrentGameplay 269/269 includes the original 241 and those 28. Runner and evidence tests 25/25. No new static alarms. Tested input SHA256 `53d74501139ddbc00fb0461df6eb55716702b5fb775d0693a6995d3a01ae1d0e`. Local artifacts `NetworkResearchReceipts-c8254d38d8dd4b2fb406cb5cacca04ff` and `CurrentGameplay-f8dc18c30abc47f7a593a32bc32f1173`.

Two writers made 10 visits in total in a five-city fixture. With 0, 1 or 3 held cities the writers read 0, 2 or 6 Store tokens during renewal. Three references for the same city used one read per writer and released only the matching pair. A separate registry fixture filled all 2,048 scopes with 32 players and 2,016 city scopes across two consumers. An irrelevant receipt released none of that consumer's old work. The 467-method historical comparison against 4A has the same 34 nonpassing methods on both sides, including old delivery expectations and references to the removed `Lv3Effects.lua`. See the B589.617 commit for the compared selection. These failures remain historical, outside the passing current selection.

**Evidence limits and follow-up.** Replaying `NativeFacts.Capacity` after load and before the first route sample in the Research and Culture fixtures left 3 and 2 receipts respectively on 4A after confirmation and 100 idle publications. On 4B each retained only the independent CultureNetwork receipt. The Culture city had its expected local value of 1. This simulated ordering gives no evidence of native frequency or missed settlement. Culture delivery remains outside 4B. All three interim 4A cost and benefit observations were unchanged in 4B. No native PASS or deployment.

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
