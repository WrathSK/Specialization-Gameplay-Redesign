# City ownership changes: how every case is handled

Status: post-fix handling on develop B558.585, 2026-12-05. Investigation of `e19fe176` (B557.584) found the unhandled cases; section 7 records what B558 implemented and the test that covers each row. Local evidence only: native event order for hops, razing and same-turn refoundation is `USER_GAME_TEST_REQUIRED` (section 7.5). Community and engine evidence is in section 6.

Rules: [Shared — participation and ownership](../../Design/Shared.md#参与资格与城市易主), [D0061](../../Design/Design_ChangeLog.md#accepted-d0061--2026-11-20), [ownership rules draft](../Proposals/City_Ownership_Change_Rules_Draft.md). Engine evidence: [ER09](Engine_Reference.md#er09--城市换手身份与永久毁城). Prior findings: B528 audit A-01/A-02 (local Advisory area), Status S1125/S1128/S1129, [Playtest Backlog](../../Status/Playtest_Backlog.md#city-ownership-follow-up).

Scope: single-player, one local human test player. "Foreign" means any other player (AI major, city-state, Free Cities). A *record* is the per-city entry in `CityProgressionStore`.

## 1. Mechanisms

| Mechanism | Where | What it does |
|---|---|---|
| City record | [CityProgressionStore.lua](../../../Mod/CityProgressionStore.lua) | Created at founding (`Found`) or verified acquisition (`Acquire`), keyed by a token and indexed by the origin tile. Stages `ACTIVE`, `HELD_TRANSFER` and (B558) `DESTROYED`. |
| Loss | `reconcile` (~line 1425) | On `CityTransfered` with `oldOwner==origin.owner` and the city at the origin tile now foreign: stage → `HELD_TRANSFER`, `loss.target` = the current foreign endpoint (first the captor's; B558 moves it along verified hops, history in `loss.hops`). Terminates Capital/Development contracts, cancels Dialogue/Engineering Study/Manuscript rounds, discards an in-flight restructuring, clears Commerce configuration, pauses Research Tradition. |
| Exit callbacks | `ExitConfirmed` (~line 1270) | 29 registered owners remove their exact carrier IDs from the lost city while `IsExitTarget` matches `loss.target`. Up to 3 attempts, retried at the local player's turn start. NetworkBridge runs first. |
| Return | `recapture` (~line 1325) | Accepts only `newOwner==origin.owner` **and** `oldOwner==loss.target.owner` (the latest verified holder), all exits finished, no pending investment. City token present → direct; token missing → same-turn native chain (Removed → Added → Initialized → Transfer, optional conquest/Built) must be complete and fault-free. Rebinds the professional district; restores Identity/Potential/history; resumes Commerce and Tradition. |
| Incoming acquisition | `admit` (~line 1995) | Candidate per tile from Added/Initialized/Conquered/Transfer in one turn. Requires ordered evidence, a peaceful reason (`BY_GIFT`, `BY_LIBERATION`, `BY_CULTURAL_IDENTITY`) or a conquest, a non-human, non-test major / city-state / Free Cities source, and no record or legacy marker on the tile. Freezes completed qualifying districts once: non-empty → `LEGACY_CLAIM`, empty → `FIRST_COMPLETION`. |
| Per-target re-audit | `SPCRuntimeWork.NewTargets` | Six writers (ResearchSupport, ResearchInfrastructure, IndustrySupport, Lv2GPP, Lv2Housing, LegacyCleanup) remember written cities and re-audit them under the new owner; a non-participant yields zero, so carriers withdraw even without a record. |
| Hop (B558) | `hop` in the Store | A foreign→foreign `CityTransfered` on the site while `HELD`: needs the same-turn chain Removed(current endpoint) → Added → Initialized, a conquest marker or a peaceful reason, and `GetOriginalOwner()` equal to the record's founder. Then `loss.target` moves and unfinished exits retry on the new endpoint. |
| Destruction (B558) | `destroy` in the Store | After the record's city was removed (saved `loss.removed`, or `referenceInvalidated` for an own city), at the next `PlayerTurnActivated`/`LoadScreenClose`, or at a test player's founding on the site: empty site, or a successor that arrived with no `CityTransfered` and whose founder is its owner → `DESTROYED`, site released. |
| Failure evidence (B558) | `shared.OwnershipFailures`; [OwnershipDiagnostics.lua](../../../Mod/OwnershipDiagnostics.lua) | The Store appends each refusal (stage, reason, tile) to a plain bounded record without reading the turn clock; the probe stamps the turn when it emits the row. The isolated probe emits every ownership event (raw arguments, city by tile, founder, `Plot:IsCity()`) and each new failure into the B205 trace the collector reads. Deleting the probe changes nothing in production. |
| Network input | [NetworkInput.lua](../../../Mod/NetworkInput.lua) | Every own city must have confirmed facts. A city without a record reads `FOUNDATION_EVIDENCE_PENDING` → input `pending` → whole player `NEEDS_REVALIDATION` (blocks new contracts). |

## 2. Outgoing: a city leaves the player

| # | Case | Handling | Evidence |
|---|---|---|---|
| O1 | Conquered by a foreign player | Loss path; exits withdraw carriers; contracts end once | LOCAL_SIMULATION_PASS; native recapture scenario B103 |
| O2 | Gifted / traded / ceded | Same loss path (`BY_GIFT`) | Native event order observed twice (B105, B106) |
| O3 | Loyalty flip to Free Cities or another civ | Same loss path (any transfer reason) | STATIC_CONFIRMED; native order unobserved |
| O4 | Player liberates a city to its original owner | Same loss path | STATIC_CONFIRMED |
| O5 | Exit callback fails 3 times | Status `PARTIAL_HELD`; that owner's carriers stay on the foreign city | STATIC_CONFIRMED; pre-existing limit for exit-only writers |
| O6 | B557 科研指导 / 学术协作 source or receiver lost | Both register exits; the old owner's whole-player audit recomputes remaining receivers and the source sum | LOCAL_SIMULATION_PASS (B558 `test_b557_research_network.OwnershipChange`) |
| O7 | City without a record lost | No exit runs. Only reachable if admission had failed (I4); such cities hold no carriers because effects need facts | STATIC_CONFIRMED |

## 3. Incoming: a city reaches the player

| # | Case | Handling | Evidence |
|---|---|---|---|
| I1 | Conquest of a never-registered AI / city-state city | Admitted; one-time district snapshot; Claim or first completion | Native B111 (two cities) |
| I2 | Conquest of a Free City | Admitted (B531) | LOCAL_SIMULATION_PASS |
| I3 | Gift, trade, cession, Free City joining, liberation delivered to the player | Admitted with the peaceful reason (B529) | LOCAL_SIMULATION_PASS; incoming native order unobserved |
| I4 | Admission evidence incomplete (unexpected order, cross-turn, unknown transfer reason, missing hook, ineligible source) | Stays fail-fast by Owner decision: the city stays unregistered and the player's network input pending (A-02). B558 records the reason (`ADMISSION`) and the probe traces the events, so the root cause can be read | STATIC_CONFIRMED; evidence path LOCAL_SIMULATION_PASS |
| I5 | Tile holds a record | A live record (`ACTIVE`/`HELD` with its city present) still refuses the site. A `DESTROYED` record no longer holds it, so a founding or verified acquisition there is a new city. A record whose city was observed removed admits a test player's founding, which settles it first (D2) | LOCAL_SIMULATION_PASS |
| I6 | Liberated by the player to a third party | Recipient is not the player; nothing granted | LOCAL_SIMULATION_PASS |

## 4. Return: the player's own lost city comes back

| # | Case | Handling | Evidence |
|---|---|---|---|
| R1 | Direct return from the first captor, token present | Record restored | Native B103 |
| R2 | Direct return, token missing, complete same-turn chain | Record restored (`NATIVE_TRANSITION_V1`; peaceful early-Built v3) | LOCAL_SIMULATION_PASS |
| R3 | Unassigned (Claim) city returned | Original mode and candidates kept | Native Claim reload (earlier B129 scenario) |
| R4 | Target of an in-flight restructuring returned | Discarded transaction; Claim from districts present at return | LOCAL_SIMULATION_PASS |
| R5 | Return through another holder (player → A → B/Free City → player) | Each verified hop moves the endpoint; return from the latest holder restores the record; a return from a former holder is ignored. An unverified hop leaves the endpoint and names the reason (`HOP_*`) | LOCAL_SIMULATION_PASS |
| R6 | Return with an incomplete chain (token missing and chain faulted or unobserved) | Stays fail-fast by Owner decision; B558 records the chain fault (`CHAIN`) or rejection (`RETURN`) with the trace | STATIC_CONFIRMED; evidence path LOCAL_SIMULATION_PASS |
| R7 | Return attempted while an investment is pending or exits unfinished | Refused until satisfied; retried on the next matching transfer only | STATIC_CONFIRMED |

## 5. Destruction and refoundation

| # | Case | Handling | Evidence |
|---|---|---|---|
| D1 | Lost city razed by its holder | Removal saved; at the next turn activation (or load) an empty site makes the record `DESTROYED` (`REMOVED+EMPTY_SITE`); history kept, site released; contracts ended at loss are not ended again | LOCAL_SIMULATION_PASS |
| D2 | Resettling the razed site | Later turn: the site is already released, founding is ordinary. Same turn: a test player's founding settles the old record first; an AI founding is settled at the next turn activation (`REMOVED+FOUNDED_SUCCESSOR`). A successor that arrived by transfer, or one seen only after a reload, fails fast with a named reason | LOCAL_SIMULATION_PASS |
| D4 | Player razes a city it holds (only cities it did not found can be razed) | The `ACTIVE` record's removal is already saved; at the next turn activation an empty site makes it `DESTROYED` and ends its tenure once (`*_CITY_DESTROYED`) | LOCAL_SIMULATION_PASS |
| D3 | Original owner eliminated without key-city evidence; development target becomes invalid | Deferred by D0061 | Out of scope |

## 6. Community and engine evidence (2026-12-05)

Sources: installed game and Workshop scripts (read-only), cru121's binary-derived API reference (its "Where" column gives the Lua state a method is registered in), CivFanatics threads and mod repositories. Labels: SOURCE = seen in code or binary tables; OBSERVED = author tested; CLAIM = statement without evidence.

| Evidence | Lua state | Strength | What it gives us |
|---|---|---|---|
| Same-turn, same-tile chain `CityRemovedFromMap(old)` → `CityAddedToMap`/`CityInitialized(new)` → `CityTransfered(new owner, new ID, old owner, type)` | Gameplay | OBSERVED: our B105/B106 gifts, Gedemon's capture log | The two endpoints of one hop. `CityTransfered` has no old city ID; removal supplies it. Already used for direct return. |
| `CityTransferTypes` values `BY_COMBAT`, `BY_GIFT`, `BY_LIBERATION`, `BY_CULTURAL_IDENTITY` | Gameplay enum | OBSERVED (LeeS dump); hashes, compare by name | Reason of each hop. |
| `GameEvents.CityConquered(newOwner, oldOwner, newCityID, x, y)` | Gameplay | SOURCE: many HD Gameplay handlers | Conquest marker with tile; fires before removal (CLAIM, LeeS). Not for gift/loyalty. |
| `City:GetOriginalOwner()` = founder | Gameplay and UI (cru121); used in HD Gameplay `CivilizationTraits.lua:345` and Pacal | SOURCE | Stays the founder across hops. A city re-founded on the tile by someone else shows a different founder. |
| `Plot:IsCity()`, `Plot:GetDistrictType()` | Gameplay | SOURCE (cru121) | Tile emptiness after a removal. |
| `Plot:SetProperty/GetProperty` | Gameplay only | SOURCE; survival across conquest strongly implied by HD `Misc.lua:754-760` and the once-per-capital guard `CivilizationTraits.lua:355-356` | A tag that follows the tile through owners. Survival through razing is unknown. |
| `GetJustConqueredFrom`, `GetLastTransferType`, `GetOwnerBeforeOccupation`, `IsOriginalCapital`, all cultural-identity getters | UI cache only | SOURCE (cru121); `GetLastTransferType` UI-only OBSERVED (LeeS) | Not usable by our Gameplay owner. |
| Raze / destroy event | none exists | SOURCE: no `CityRazed`/`CityDestroyed` in the GameCore event list; `CityCommandStarted` hides the directive | Razing must be inferred. |
| Razing is immediate; districts and wonders are removed; original capitals cannot be razed | — | CLAIM, consistent across threads | Raze = removal with no successor on the tile. |
| Keep/raze prompt also follows a ceded city (`Deal::Item::Cities::Enact`) | — | SOURCE (binary notification emitters) | A peace-deal handover can also end in a raze. |

Community practice: no mod keeps a persistent city identity across several owners or across raze/refound. GCO correlates by tile and same turn and checks `GetOriginalOwner()` against the removed owner, which fails when the founder is not the previous holder. HD Assyria and the Magnús raze mod infer a raze from a same-turn removal with no city left on the tile. HD tags tiles with plot properties for once-per-city effects.

## 7. B558 implementation (approved 2026-12-05)

Owner decisions on 2026-12-05: proposals 3 and 4 (isolating unconfirmed cities) rejected, failures stay fail-fast; multi-hop return and destruction approved after the evidence review, including the same-turn refoundation rule.

**7.1 Multi-hop return (R5).** As proposed, with two simplifications. The latest verified endpoint is `loss.target` itself, so exits and return need no second field; earlier endpoints are kept in `loss.hops` (from, to, turn, evidence). The founder is `origin.owner` for a founded record and `acquisition.founder` (read with `GetOriginalOwner()` at admission) for an acquired one; admissions made before B558 have none, so their hops fail with `HOP_FOUNDER_UNKNOWN`. Finished exits stay finished; unfinished ones retry on the new endpoint.

**7.2 Destruction (D1, D2, D4, I5).** Classification runs at the next `PlayerTurnActivated` or `LoadScreenClose`, and at a test player's own founding on the site (positive `FOUND_CITY` evidence), not at "the next unrelated event". The removal itself is saved (`loss.removed`; `referenceInvalidated` for an own city), so an empty site stays provable after a reload; a successor city needs the in-session chain and otherwise fails with `DESTROY_SUCCESSOR_UNOBSERVED`. A chain that received `CityTransfered` is never a founding (`DESTROY_SUCCESSOR_TRANSFERRED`). D4 (the player razing a city it holds) was found during implementation and uses the same rule plus a one-time tenure end.

**7.3 Failure evidence (I4, R6 and all new refusals).** Refusals keep their behaviour. The Store appends `CHAIN`, `RETURN`, `HOP`, `DESTROY` and `ADMISSION` rows to `shared.OwnershipFailures` (last 32). The probe starts after load, emits at most 256 `OWNERSHIP_EVENT` rows per session plus every new `OWNERSHIP_FAILURE`, and stops cleanly; the logger key list gained `originalOwner`.

**7.4 Tests (LOCAL_SIMULATION_PASS).**

| Rows | Test |
|---|---|
| R5 gift, conquest and two-hop returns; token-less return by native chain after reload | `test_city_ownership_cases.MultiHopReturn` |
| Missing chain, unknown type, combat without conquest, founder mismatch, cross-turn hop; return from a former holder | same class |
| Acquired city hop with the native founder | `MultiHopReturn.test_admitted_city_hop_uses_native_founder` |
| D1 raze, D2 later-turn and same-turn refounding (AI and player), D4, reload after removal, transferred successor, live site still refused, sibling unchanged | `test_city_ownership_cases.Destruction` |
| Probe output and identical Store result with or without the probe | `test_city_ownership_cases.Evidence` |
| O6 科研指导 source and receiver loss, 学术协作 exit IDs | `test_b557_research_network.OwnershipChange` |

Full suite: all 499 modules compared with the B557.584 baseline show no new failure (the 40 modules whose output differed were re-run after the fixes; the remaining differences are timing only, and `test_b244_capital_storage` keeps its pre-existing order-dependent float flake). CurrentGameplay 42/42. `LOCAL_SIMULATION_PASS`.

**7.5 Native observation still needed** (`USER_GAME_TEST_REQUIRED`, one short session in a new game): one hop player → A → B → player; one capture followed by an immediate raze; one refoundation on that site in the same turn and one on a later turn. The probe records event order, IDs and founders for each.

Save shape: new fields are optional (`loss.hops`, `loss.removed`, `acquisition.founder`, `destroyed`, stage `DESTROYED`). Old saves load; only hops of cities admitted before B558 need the founder and fail fast.

## 8. B558 native result and B559 diagnostics (2026-12-07)

**Native result** (Status S1193). The same-turn raze and refoundation passed (`USER_GAME_TEST_PASS`). The multi-hop return failed (`USER_GAME_TEST_FAIL`): player → A → free city → B, each holder about 8–10 turns (B 2 turns), then recapture by war. The Store refused the return with `RETURN_WITHDRAWAL_UNCONFIRMED`. Reaching that check means both hops were accepted. A hop keeps finished exits, so at least one exit module never confirmed over the long holds; which one was not recorded. After the refusal the record stays `HELD_TRANSFER` with the city back in the player's hands, and nothing retries it. The probe recorded the six failures but no ownership event.

**B559.586 diagnostics** (approved 2026-12-07; no gameplay change):

- Probe gate: the first turn activation also opens the gate. The probe emits `OWNERSHIP_PROBE GATE_OPEN` with its source (`LOAD_SCREEN_CLOSE` or `TURN_ACTIVATED`) and, at start, `OWNERSHIP_PROBE HOOKS` (hook count, missing event names). The load listener not firing natively is suspected, not proven.
- Failure rows gain an optional `detail`:
  - A `RETURN_WITHDRAWAL_UNCONFIRMED` refusal writes `<done>of<total>|<module>:<attempts>…`, listing only unfinished exits. Zero attempts means the exit never ran.
  - Each failed exit attempt writes an `EXIT` row with the reason code and `<module>:<attempts>`, or `RUNTIME` for a failure of the whole pass.
  - The probe emits the detail as `failureDetail`, a new B205 logger key.
- A local reproduction with all ~30 real exit modules is not practical: no fixture loads them together, and the failure may depend on native building removal. Native evidence identifies the module.

Tests: `test_city_ownership_cases` 17/17 (two new: gate opening and exit evidence). The full 499-module suite shows no new failure against B558.585; CurrentGameplay 42/42. `LOCAL_SIMULATION_PASS`. Old saves stay usable: only in-memory and log fields were added.

The fix for the stuck `HELD_TRANSFER` record waits for this evidence and the Owner's decision.

## 9. B559 native result and B560 diagnostics (2026-12-07)

**Native result** (Status S1196, session T20–T41). The probe gate opened on `TURN_ACTIVATED` with all 11 hooks, and it recorded 57 ownership events and 12 failures.

- The multi-hop return failed again (`USER_GAME_TEST_FAIL`). Path: player industry city gifted to Germany, then to a free city by loyalty at T28, then to Japan by loyalty at T37, then the player captured it at T39.
  - Both hops were accepted. Each carried reason value -738490196 and a `CulturalIdentityCityConverted` event.
  - 30 of 31 exits finished. NetworkBridge failed three times after each hop (T20–22, T28–30, T37–39) and then stopped.
  - At T39 the return was refused with `30of31|NetworkBridge:3`. The admission and destroy refusals that followed are consequences of that refusal.
  - The failure reason carries no code, so it is a runtime error. Its text was not emitted.
- Nagoya passed (`USER_GAME_TEST_PASS`): captured (reason value -1173539618, with `CityConquered`) and razed at T40, refounded at T41. The new city got its specialization and one potential investment, with no refusal.
- A local run with the real NetworkBridge and a proven route network loses the city cleanly (`LOCAL_SIMULATION_PASS`). Every native retry fails before any commit. Static reading leaves several candidates.

**Owner decision.** A refused return keeps the record in `HELD_TRANSFER`. There is no isolation or automatic recovery, so the problem stays visible.

**B560.587 diagnostics** (approved 2026-12-07; no gameplay change):

- Failure reasons drop directory paths (`[string "…/X.lua"]` and a leading `…/X.lua:<line>:`), keeping `file:line: message` within 180 characters.
- When a reason has no code, the probe also emits `failureText`: the sanitized text, at most 100 characters. This is a new B205 logger key.

Tests: `test_city_ownership_cases` 18/18; the full 499-module suite shows no new failure against B559.586; CurrentGameplay 42/42. Old saves stay usable.

Next native step: load an autosave from while Japan holds (29,20) (T37 or T38) and end one turn. The retry logs the NetworkBridge error text.

## 10. B560 native result and B561 diagnostics (2026-12-07)

**Native result** (Status S1198). The NetworkBridge exit failed six times with the same text: `NetworkBridge.lua:1110:CityProgressionStore.lua:1343:CityProgressionStore.lua:1324:CityProgressionSt…`. Native errors are prefixed with a `file:line:` chain from innermost to outermost. Here: NetworkBridge 1110 rethrows the error of `prune`; Store 1343 calls the exit; Store 1324 is the retry pass. The chain filled the 100-character field before the message. The network input revision stays at 1, so the error happens before `prune` commits.

**B561.588 diagnostics** (approved 2026-12-07; no gameplay change):

- Failure reasons are kept in memory up to 1000 characters (was 180).
- For a codeless reason, the probe compresses the leading chain to `NB1110|CPS1343|…` (the file name's capitals plus the line) and emits it as `failureSite` / `failureSiteMore`, 100 characters each. `failureText` now holds only the message after the chain. Both are new B205 keys.

Tests: `test_city_ownership_cases` 19/19. Probe-only batch: targeted test only, by Owner direction; the native run is the check. Old saves stay usable.
