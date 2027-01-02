# Native Engine Observations

Reference only, no Design or Architecture authority. Maintainer: Primary. Started 2026-12-07.

This file collects Civilization VI engine behaviour that this project has seen in real game runs. It is a lookup library: a short statement, the evidence level, the source and its limits. It does not repeat project rules, bug histories or implementation. Source and community evidence lives in [Engine Reference](Engine_Reference.md). City transfer evidence from earlier runs (gift order, the gift reason value, ID change on recapture, no raze event) stays in [ER09](Engine_Reference.md#er09--城市换手身份与永久毁城); this file adds what later runs showed.

**Environment.** macOS Steam/Aspyr Gathering Storm 1.4.6 (bundle 376653.178), mostly with the HD profile. Values such as event hash numbers are only known for this build.

**Evidence labels.** `UGTP`/`UGTF` = USER_GAME_TEST_PASS/FAIL. `NATIVE-LOG` = records from the Owner-run collector. `USER-REPORTED` = the Owner's statement during a native run. Static or community-only claims are not listed here.

**Interpreting a trace.** Match the build, observer, context and sampling window to the claim. Verify registration, limits and gaps before using a missing row as evidence. Keep UI observations, Gameplay reads and settlement distinct. A simulated sequence belongs in its local result. See [W0004 trigger evidence](../../Workflow/README.md#audit-findings-and-trigger-evidence).

**Adding entries.** When a native run shows a new engine behaviour, add one row to the matching section in the same batch that records the result in Status. Cite the result file, the Status permalink or the collector session (`local/diagnostics/B205/<session>`, local only). Keep "cause unknown" and single-sample limits visible. When later evidence contradicts a row, keep the row and add the contradiction to it.

Paths: `R/` = [`Status/Validation/Results/`](../../Status/Validation/Results/), `T/` = this folder.

## 1. Events and event order

### City ownership

Collector sessions for B559–B563 (2026-12-07): `session-20261207T183222Z-5b69b0`, `…191654Z-acf81a`, `…200817Z-3daacd`, `…201836Z-07456e`. One campaign; local player 0, AI majors 1–5, Free City player 62.

| Behaviour | Evidence | Source | Limits |
|---|---|---|---|
| **Conquest order:** `GameEvents.CityBuilt(new owner, new ID)` → `GameEvents.CityConquered(newOwner, oldOwner, newCityID, x, y)` → `CityRemovedFromMap(old owner, old ID)` → `CityAddedToMap` → `CityInitialized` → `CityTransfered(newOwner, newCityID, oldOwner, reason)`. | NATIVE-LOG ×3 (two recaptures of (29,20), one capture of Nagoya); UGTP earlier for the conquest-before-removal part | B559/B563 sessions; [R/B103](../../Status/Validation/Results/Specialization_B103_E2_Recapture_Pass.md) | Player conquering an AI only. |
| **Loyalty flip order:** `CityBuilt` → `CityRemovedFromMap(old)` → `CityAddedToMap` → `CityInitialized` → `CulturalIdentityCityConverted(newOwner, newCityID, oldOwner)` → `CityTransfered`. No `CityConquered`. | NATIVE-LOG ×2 (Germany → Free City, Free City → Japan) | B559 session | B559 covered AI-to-AI only. The player return below extends this evidence. |
| **Loyalty return to the player.** At (61,27) Vietnam → Free Cities → original player on turns 22 and 31 followed the same order, ending in `CulturalIdentityCityConverted` and `CityTransfered` with reason −738490196. The player acquired ID 458756. | NATIVE-LOG | [B632.660](../../Status/Specialization_P0_Status.md#b632-observations), 1841–1848 and 2256–2283, with Cultural_Identity.csv | A previously registered Commerce city. The combat branch was a separate reload. |
| **`CityTransfered` reason values:** conquest `-1173539618`, loyalty `-738490196`, gift `-1821839791` (ER09). Stable across runs and cities. | NATIVE-LOG | B559/B563 sessions; [T/City_Ownership_Case_Handling.md](City_Ownership_Case_Handling.md) §9 | Conquest and loyalty are matched to `BY_COMBAT`/`BY_CULTURAL_IDENTITY` by context, not read from the enum. Compare by enum name in code. Liberation not observed. |
| **`GameEvents.CityBuilt` fires on every ownership change**, first in the chain, with the new owner and new ID. | NATIVE-LOG | B559/B563 sessions | A `CityBuilt` alone does not mean a city was founded. |
| **Settler founding:** `CityBuilt` → `CityAddedToMap` → `CityInitialized` → `Events.UnitActivate(owner, unitID, x, y, FOUND_CITY)`. The ID is the Settler's, not the city's. A gift produced no such activation. | UGTP; NATIVE-LOG (many AI foundings, one player founding) | [R/B106](../../Status/Validation/Results/Specialization_B106_E2_Found_City_Pass.md); B559 session | Order relative to `Initialized` is observed, not guaranteed. |
| **City IDs are per player and change on every hop.** (29,20) was `65536` (Free City), `262147` (Japan), `458757` (player). ID `196610` existed at the same time for players 2, 3, 4 and 5. | NATIVE-LOG | B559/B563 sessions | Owner + ID identifies a city only within one ownership. |
| **Same-turn recapture.** The player's city list included `327681` and omitted `131073`. The old key still passed the capacity owner's lookup and owner check on subsequent turns. | NATIVE-LOG and static reconstruction | [B621–B628 observations](../../Status/Specialization_P0_Status.md#b630-capacity) | One Cheat Panel transfer and its save line. The trace did not record the object returned by `FindID` or that object's ID. |
| **Tile reads during the chain:** from the first `CityBuilt` of a hop, a read at the tile already returns the new owner's city and ID; the original founder stays the same through all hops. `CityRemovedFromMap` carries only owner and old ID. | NATIVE-LOG | B559/B563 sessions | Event-time reads only; cold load not covered. |
| **Raze after conquest:** the full conquest chain, then a later `CityRemovedFromMap(conqueror, new ID)` with nothing else. Settling the tile next turn gave the normal founding chain with a new ID. | NATIVE-LOG ×1 (Nagoya, turns 40–41) | B559 session | Same-turn raze and refound passed in B558 but its events were not captured. |

### Turn and load timing

| Behaviour | Evidence | Source | Limits |
|---|---|---|---|
| When Culture IV became effective on turn 10, Oxford and city yields rose immediately. The progress and stored Food credited into turn 10 still matched turn 9. The first higher credit appeared on turn 11. | NATIVE-LOG, screenshots and saves | [B640.668](../../Status/Specialization_P0_Status.md#b640-observations), 2193, 2211–2222, 2240 and images 8–22 | One themed pair. Establishes the settlement that used the bonus, without identifying the internal sampling instruction. |
| City production is applied between `PlayerTurnStarted` and `PlayerTurnActivated` (progress 7 at Started, 15 at Activated). | UGTP | [T/Project_Action_Interception](Specialization_Project_Action_Interception_and_Full_Turn.md) "B120 native observation acceptance" | One city, one turn. |
| Ordinary per-turn Gold posts between `PlayerTurnStarted` and `PlayerTurnActivated`; the amount equals Yield − Maintenance. A further +41 (+52 on another turn) appears before `PlayerTurnStarted`; its source is unknown. Mod Treasury credits made at turn start land after the ordinary net. | NATIVE-LOG with exact balances | [R/B399](../../Status/Validation/Results/Specialization_B399_Fifth_Playtest_20261101.md) "Treasury probe"; [R/B271](../../Status/Validation/Results/Specialization_B271_Turn_Timing_Carrier_Pillage.md) | Unknown pre-turn amount (PT017). |
| **A Gameplay listener can miss `Events.LoadScreenClose`.** Services whose only ready signal was this event stayed unready in both new and loaded games (B249). The ownership probe, installed at the end of `Gameplay.lua`, never received it on four loads (B559–B563) while the readiness listener near the top of the same file did; its gate opened on the first `PlayerTurnActivated`. | NATIVE-LOG | [R/B249](../../Status/Validation/Results/Specialization_B249_Restructuring_Startup.md); B559–B563 sessions; `Mod/RuntimeGC.lua` (B139 note) | **Contradiction:** other sessions do log the event ([R/B177](../../Status/Validation/Results/Specialization_B177_Dialogue_Cumulative_Native_Result.md) and B395/B397). Cause unknown (registration order or timing). Late listeners should also accept the first `PlayerTurnActivated`. |
| `GameEvents.OnCityPopulationChanged` is synchronous. For one trained unit the deferred `Events` queue published `UnitAddedToMap` → `CityPopulationChanged` → `CityProductionCompleted` → `CityPopulationChanged` → turn begin. | NATIVE-LOG | [R/B205](../../Status/Validation/Results/Specialization_B205_Expedition_Reload_Diagnostics_Local.md) "B206 collector session" | Old, faulty save; order inferred from the queue. |
| `GameCoreEventPublishComplete` can fall inside a lifecycle chain. UI callbacks keep firing heavily while idle (about 5,750 suppressed in about 100 s). | UGTP (counters) | [R/B076](../../Status/Validation/Results/Specialization_B076_Runtime_Milestone_20260915.md) | Events behind the idle count not identified. |
| In hidden InGame UI contexts, frame- or refresh-driven callbacks (`ContextPtr:SetUpdate`, `RequestRefresh`/`SetRefreshHandler`) did not advance work; event-driven work did. | Native symptom + local reproduction | [R/B203 native review](../../Status/Validation/Results/Specialization_B203_Expedition_Name_Recovery_Native_Review.md); [R/B227](../../Status/Validation/Results/Specialization_B227_Event_Activity.md) | Root cause not proven. |

### Governor points

Collector sessions for B565 (2026-12-08 UTC): `session-20261208T003738Z-66f5fe` (turns 41–42) and `…004022Z-41db6d` (reload of the turn-42 save, turns 42–43). Local player 0. The probe read the same values in the Gameplay script context and in the `ManagementCapacityPreview` UI context.

| Behaviour | Evidence | Source | Limits |
|---|---|---|---|
| **`Players[p]:GetGovernors()` with `GetGovernorPoints()` and `GetGovernorPointsSpent()` work in Gameplay script context**, not only in UI. Both returned numbers on every read in both contexts, and the values were identical. | NATIVE-LOG | B565 sessions above | Only the local human player was read. |
| **`GetGovernorPoints()` is the total earned, not the unspent balance.** Earning one point raised it 16 → 17 and left spent unchanged. Appointing or promoting raised `GetGovernorPointsSpent()` by one and left the total unchanged. Unspent = total − spent. | NATIVE-LOG | same | Points from a civic only. Whether any game effect can lower the total was not seen. |
| **`Events.GovernorPointsChanged(playerID, delta)` fires in both contexts** when a point is earned, with `delta = 1`. It did not fire for appointment or promotion, and not on load. | NATIVE-LOG | same | One earning event observed. |
| **Appointing a new governor fires `GovernorPromoted` first, then `GovernorAppointed`**, and spends one point; spent had already risen when `GovernorPromoted` arrived. A later promotion fired `GovernorPromoted` alone. | NATIVE-LOG | same | One appointment, two promotions. |
| **Governor point values survive save and reload unchanged** (17 earned / 16 spent before and after). On load the Gameplay probe received `LoadGameViewStateDone` but not `LoadScreenClose`; the UI probe received both. Same late-listener pattern as [Turn and load timing](#turn-and-load-timing). | NATIVE-LOG | same | The Gameplay probe is installed late in `Gameplay.lua`. |

## 2. Lua runtime

| Behaviour | Evidence | Source | Limits |
|---|---|---|---|
| **`assert(v, msg)` raises `bad argument #2 to 'assert' (string expected, got X)` even when `v` is true, if `msg` is not a string, number or nil.** Seen with a table (B213) and a boolean (B562: `assert(true,false)` after a pcall whose function returned `false`). Standard Lua 5.1 (lupa, used by local tests) checks the message only on failure. | UGTF ×2, fixed and re-verified | [R/B213](../../Status/Validation/Results/Specialization_B213_Expedition_Repair_Culture_UI.md) "Native failure review"; B562 session `…200817Z-3daacd`, fix `6ef3f10a` | Never pass a value that may be a boolean or table as the second argument. Tests that need this emulate it (`test_network_city_registration.NativeAssert`). |
| Runtime version string `2013.2.0 r13768` (HavokScript). `collectgarbage("count")` and `("collect")` work; `"isrunning"` gives no boolean. | UGTP | [T/B129](Specialization_B129_Event_Memory_Investigation.md) "B134/B135 native GC" | Not a standard Lua version; GC budget unknown. |
| Error text: the message first, then `stack traceback:` and lines `…/Mods/SpecializationP0/File.lua:N: in function 'name'` with absolute macOS paths. A rethrown error carries a chain of `file:line:` prefixes. | NATIVE-LOG | B560–B562 sessions; [T/City_Ownership_Case_Handling.md](City_Ownership_Case_Handling.md) §10 | A short text cap or an anchored path-strip can drop the message itself (B560–B561). |
| Gameplay `city:GetDistricts()` has no `:Members()`; use `GetNumDistricts()` with `GetDistrictByIndex(i)`. | UGTF | [R/B110](../../Status/Validation/Results/Specialization_B110_E2_District_Enumeration_Failure.md) | `player:GetCities():Members()` does exist. |
| The `GameCore_Tuner` context has no `rawget`. | Native (Tuner reply) | [R/B205](../../Status/Validation/Results/Specialization_B205_Expedition_Reload_Diagnostics_Local.md) "Checkpoint A" | Absence in Gameplay inferred, not observed. |
| A file listed in modinfo `<Files>` but missing from the InGameActions `ImportFiles` could not be `include`d. | UGTF symptom | [R/B150](../../Status/Validation/Results/Specialization_B150_P0L2A_Entry_Blocked.md); [R/B151](../../Status/Validation/Results/Specialization_B151_P0L2A_Entry_Repair.md) | Failing native line not captured. |

## 3. Save and load

| Behaviour | Evidence | Source | Limits |
|---|---|---|---|
| **Numeric `SetProperty`/`GetProperty` round-trips through binary32:** 4670.0276245117193 read back as 4670.02783203125. A 17-digit decimal string round-trips exactly. | NATIVE-LOG | [R/B243](../../Status/Validation/Results/Specialization_B243_Native_Review.md) | Game/city Properties only. |
| Modifiers carried by hidden buildings persist in the save and return on load; Lua session state does not (an OFF-state carrier was still active after a restart). | UGTF, then UGTP cleanup | [R/B161](../../Status/Validation/Results/Specialization_B161_Production_Single_Value_Native.md); [R/B162](../../Status/Validation/Results/Specialization_B162_Meaning_Load_Cleanup_Native.md) | — |
| **Adding unit types mid-campaign breaks old saves:** wrong first unit cost after load (1, then 75), population jumps of +2430 or +193189 on creating the new unit, and memory runaway. A new campaign is clean. | NATIVE-LOG + save decoding | [R/B205](../../Status/Validation/Results/Specialization_B205_Expedition_Reload_Diagnostics_Local.md) "B206" to "New-campaign check" | Mechanism (per-city arrays sized at founding) is an inference. Basis of the "same-build new game" rule. |
| The Tuner socket refuses connections for about 2–3 minutes during in-game loads; collector ring data survived same-process reloads. | Native | same, "FireTuner read path" | Survival of `ExposedMembers` inferred. |

## 4. Modifiers, yields and properties

| Behaviour | Evidence | Source | Limits |
|---|---|---|---|
| City percentage yield modifiers add (20% + 10% = 30%), they do not multiply. | UGTP | [R/B144](../../Status/Validation/Results/Specialization_B144_F2_Pass.md); [R/B165](../../Status/Validation/Results/Specialization_B165_Positive_Auto_Production_Native.md) | Displayed precision. |
| **Great Work flat bonuses (`EFFECT_ADJUST_CITY_GREATWORK_YIELD`) are inconsistent:** Science, Gold and Production flats applied per work; a flat Culture +3 did not apply. `ScalingFactor=100` did not help. | UGTP and UGTF | [R/B155 Single3](../../Status/Validation/Results/Specialization_B155_P0L2B_Single3_Native_Stopped.md); [R/B156](../../Status/Validation/Results/Specialization_B156_Modifier_Native_Read.md); [R/B157](../../Status/Validation/Results/Specialization_B157_Modifier_Comparison_Native.md) | Cause unknown. |
| Two Writings with HD Science and Faith flats stayed at 4 Science and 8 Faith combined through III → IV → III → IV. After reload without those flats the same sequence produced 0/0 → 6/6 → 0/0 → 6/6. This narrows the earlier Culture finding to a shared stacking issue. | UGTF for addition, UGTP for the control, NATIVE-LOG for levels | [B621 New Orleans](../../Status/Specialization_P0_Status.md#b621-meaning-hd) · [Engine reading](Engine_Reference.md#great-work-flat-selection) | Great Works screen, two different host arrangements. No live carrier order, equal-value removal or isolated settlement measurement. |
| A Great Work Culture percentage multiplies the work's base plus building flats ((5+4)×1/2/3). A Tourism percentage adds base × p to the existing subtotal. | UGTP | [R/B176](../../Status/Validation/Results/Specialization_B176_Dialogue_Carrier_Native_Result.md); [R/B176 clarification](../../Status/Validation/Results/Specialization_B176_Acceptance_Clarification.md) | Two Writing works, no theming. |
| Great Work percentage bonuses are floored per work and per yield, not on the sum. Theming doubles Culture but adds flat Tourism. | UGTP | [R/B059 82%](../../Status/Validation/Results/Specialization_B059_82_Percent_User_Result.md); [R/B059 theming](../../Status/Validation/Results/Specialization_B059_Theming_User_Result.md) | The model fits; not proven unique. |
| The UI context can list Modifier instances with definition, arguments, owner and `Active`. Building-attached Great Work modifiers are owned by a District object. | UGTP | [R/B156](../../Status/Validation/Results/Specialization_B156_Modifier_Native_Read.md) | `Active=true` does not prove the yield was credited. |
| Tourism accumulates exactly at the current rate. The top-bar value can dip during turn processing and recover. | UGTP + USER-REPORTED | [R/B149](../../Status/Validation/Results/Specialization_B149_P0L1_Settlement_Pass.md) | Dip cause unknown. |
| Percentage construction acceleration is floored. | USER-REPORTED | [R/B234](../../Status/Validation/Results/Specialization_B234_Native_Review.md) | Not quantified. |
| Tech/civic boost amounts fit no simple floor model (Humanism 498 against 511/512 predicted). | Native, unresolved | [R/B055](../../Status/Validation/Results/Specialization_B055_GW_Stable_User_Result.md) "Boost" | Formula open. |
| Per-specialist yields from `Building_CitizenYieldChanges` scale with actual specialists. | UGTP | [R/B395](../../Status/Validation/Results/Specialization_B395_Culture_Research_Playtest_20261029.md) | HD content data. |

## 5. UI context and refresh

| Behaviour | Evidence | Source | Limits |
|---|---|---|---|
| A read sent on UI `LocalPlayerTurnBegin` returned successfully before the Gameplay `PlayerTurnActivated` capacity tick. The city list still showed 0 effective after the HUD received the new summary. | NATIVE-LOG and UGTF | [B640.668](../../Status/Specialization_P0_Status.md#b640-observations), 209–230, 251 and images 2–4 | One held-open window. No timeout. A successful reply alone cannot establish post-tick state. |
| **Turn-boundary requests.** Four UI reads using `EXECUTE_SCRIPT` after local deactivation and before the next player turn returned from the protected call, then timed out. All 13 in-turn reads yielded results. | NATIVE-LOG and UGTF | [B632.660](../../Status/Specialization_P0_Status.md#b632-observations), capacity window | The trace observes the protected call and Gameplay result, without an engine admission receipt. It cannot determine where the four requests stopped. |
| B579.606 T9: after successive hidden building additions, counts 1/2/3 gave UI CityGrowth entertainment and total 1/0/−1 (baseline 1). Reload with 3 gave −2. Full removal returned 1. | NATIVE-LOG | B205 sessions `session-20261224T175002Z-0a4064`, `session-20261224T175552Z-0b0eb6` | Two sequences, one city. No T10 sample. Cause, Gameplay timing, settlement and single withdrawal unknown. |
| B579.607 A: Gameplay total followed all six Modifier writes immediately (1→0→−1→−2→−1→0→1), mood changed on the second addition. UI additions lagged one step until T9 end. Gameplay entertainment breakdown stayed 1. B: three direct negative Entertainment buildings left both totals at 1 through T12 start. | NATIVE-LOG, UGTP A / UGTF B for immediate cost | B205 `session-20261224T180922Z-1c042a`, seq 110–336 | One city. Total and mood are distinct from breakdown, UI refresh and final settlement. No B reload sample or proof of engine internals. |
| `city:GetYield` follows specialist changes at once; the city panel lags until an action refreshes it. | UGTP | [R/B038](../../Status/Validation/Results/Specialization_B038_Population_User_Result.md) | — |
| Within one turn, `GetYield(Culture)` did not follow changes in `GetBuildingYieldFromGreatWorks`. | UGTP (accepted discrepancy) | [R/B176](../../Status/Validation/Results/Specialization_B176_Dialogue_Carrier_Native_Result.md) §6 | Getters differ; compare with the row above. |
| After a cold load the city banner showed a stale project state until the production list was opened. | UGTP observation | [R/B126](../../Status/Validation/Results/Specialization_B126_Claim_Core_Pass.md) | Cause not located. |
| Great Work slot/type readers exist on UI building objects, not Gameplay ones. Unit activity, Spy operation and open-border getters are unavailable in Gameplay. | UGTF; NATIVE-LOG | [R/B224](../../Status/Validation/Results/Specialization_B224_Current_Works_Idle_Repair.md); [R/B399](../../Status/Validation/Results/Specialization_B399_Fifth_Playtest_20261101.md) | — |
| Purchase quotes after a percentage discount equal 5 × floor(price × (1 − d) / 5) (800 at 2% → 780, at 4% → 765). | UGTP | [R/B235](../../Status/Validation/Results/Specialization_B235_Native_Review.md) | Quotes only; no debit observed. |

## 6. Treasury

| Behaviour | Evidence | Source | Limits |
|---|---|---|---|
| `ChangeGoldBalance` results are quantized below a cent: a 4501.2314453125 debit took 4501.234375. | NATIVE-LOG | [R/B245](../../Status/Validation/Results/Specialization_B245_Capital_Receipts_Local.md) (quotes B244) | The project uses a ≤0.01 per-call tolerance; the engine unit is not established. |

## 7. Units, spies and production

| Behaviour | Evidence | Source | Limits |
|---|---|---|---|
| In HD, completion of the Chancery (375) was immediately followed by the birth of the custom Spy-type Expedition (376). The unit was unbound. | NATIVE-LOG | [B628, turn 4](../../Status/Specialization_P0_Status.md#b628-paused) | One sample. Both units shared the Spy promotion class. The trace does not identify the invoking effect or its selection rule. |
| In HD, three Chancery completions were each followed by one ordinary Spy with the Expedition outside the Spy promotion class. | NATIVE-LOG | [B632.660](../../Status/Specialization_P0_Status.md#b632-observations), 236–237, 2076–2077, 2089–2090 | Same campaign, three cities. The trace does not identify the native grant algorithm. |
| The trained Expedition arrived at (19,11) and all 22 subsequent turn samples through turn 33 gave the same position. The Owner observed no displacement at border closure. | NATIVE-LOG and USER-REPORTED | [B632.660](../../Status/Specialization_P0_Status.md#b632-observations), 896 and turns 12–33 | The exact border event was not sampled. This does not exclude the separate B399 teleport. |
| **Spy travel replaces the unit:** off-map while travelling, a new unit ID on arrival (3276829 → 3342365), same name. A unit Property set before departure was gone. | UGTP | [R/B201 native review](../../Status/Validation/Results/Specialization_B201_Expedition_Persistence_Native_Review.md) | Custom Spy-type unit. |
| A unit put to sleep before departure arrives awake with full moves. | NATIVE-LOG | [R/B224](../../Status/Validation/Results/Specialization_B224_Current_Works_Idle_Repair.md) | — |
| With Sleep already observed on an idle Expedition, the mission began in the same turn without requesting another Sleep or acquiring ownership of it. | NATIVE-LOG | [B640.668](../../Status/Specialization_P0_Status.md#b640-observations), later session 763, 766, 770 | Turn 47 after travel. The earlier rebind attempt on turn 34 has no captured activity response. |
| `CanStartOperation(SLEEP)` is sometimes denied for an awake, ready Spy-type unit at a foreign city centre. | NATIVE-LOG | [R/B229](../../Status/Validation/Results/Specialization_B229_Retained_Diagnostics.md); [R/B230](../../Status/Validation/Results/Specialization_B230_Culture_Network_Readiness.md) | Not deterministic; cause unknown. |
| A Spy-type unit at a foreign city received `UnitTeleported` and moved one tile. | NATIVE-LOG | [R/B399](../../Status/Validation/Results/Specialization_B399_Fifth_Playtest_20261101.md) | Mechanism unknown (PT018). |
| Placing a district replaces the queued unit in the production queue, bypassing the production panel's insert hook. | UGTF | [R/B205](../../Status/Validation/Results/Specialization_B205_Expedition_Reload_Diagnostics_Local.md) "B209 user test failure" | — |
| `AddProgress(-1000)` on an empty queue creates negative production carried to later targets (−992, then −984); no clamp. | UGTF | [T/Project_Action_Interception](Specialization_Project_Action_Interception_and_Full_Turn.md) "B117 native result" | Debt is saved. |
| `BuildQueue:FinishProgress()` completes the current project at once; the next turn is normal. | UGTP | same, "B119 native acceptance" | Chop/harvest/reload untested. |
| Production read in the same call stack right after adding progress returns the old value. | Native | same, "B118"; [R/B397](../../Status/Validation/Results/Specialization_B397_Industry_Playtest_20261031.md) | — |
| A chop into a very expensive project neither completed it nor spilled into the next target. | USER-REPORTED | [R/B123](../../Status/Validation/Results/Specialization_B123_Project_Pass.md) | One chop. |
| On an empty queue Gameplay reports the current production as the NONE value. | UGTP | [T/Project_Action_Interception](Specialization_Project_Action_Interception_and_Full_Turn.md) "B115/B116" | — |

## 8. Native logs

| Behaviour | Evidence | Source | Limits |
|---|---|---|---|
| Usable native log files: `City_BuildQueue.csv`, `Player_Stats.csv`, `Game_TradeManager.csv`, `DiplomacyDeals.log`, `DiplomacyManager.csv`, `UserInterface.log`, `Modding.log`. Only the latest files are kept. | Native | [R/B205](../../Status/Validation/Results/Specialization_B205_Expedition_Reload_Diagnostics_Local.md); [R/B399](../../Status/Validation/Results/Specialization_B399_Fifth_Playtest_20261101.md) | No complete Lua error channel on macOS. |

Sweep scope (2026-12-07): all native, result and review files in `R/`, the top level of `T/`, and the B559–B563 collector sessions. Native reviews that never entered `R/` (for example B112–B120, B186, B216, B244) are cited through the documents that quote them; their originals may add detail.
