# v0.1 Playtest Backlog

Document Owner: Codex

## Current playtest

A cold check in the pinned 28-target official profile and a reload after positive Culture Network benefit remain unobserved. The precise HD Engineering Study uplift also remains open. See the [accepted closeout](../Reports/Proposals/Architecture_Convergence_Closeout_Review.md#结项后继续保留的事项) for the remaining scoped limits.

### City ownership follow-up

Use [Status CURRENT](Specialization_P0_Status.md#current-authoritative-state) for the installed package and the next requested test. B529.556 (`e2ae2ae4`) covered initial peaceful acquisition and direct return in [109 scoped local checks](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Status/Specialization_P0_Status.md#peaceful-city-acquisition-and-direct-return--s1125), including 15 new cases. The Owner paused that work on 2026-11-21 and resumed it on 2026-12-05 with B558. See the [subsequent return evidence](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/f687349d2be5edf555a34098eb895bfc9dfd4854/Specialization/Status/Specialization_P0_Status.md#city-ownership-return-diagnostics) and the separate scenarios below.

**Existing Expedition loses its archive.** If a supported handover arises during ordinary play, select the surviving team and choose an owned Culture city. Check that the first new Insight belongs to that city. This is an incidental native observation after a future deployment. The [B537 local result](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/4e592a8593c3b9938de99b805f9c5d327a12f2b0/Specialization/Status/Specialization_P0_Status.md#expedition-archive-city-choice--s1138) includes keeping the unit with no eligible city and using a new archive after a cold load.

**Incoming acquisition — USER_GAME_TEST_REQUIRED.** When testing resumes, in a new campaign on the agreed develop build containing the B529 acquisition change, accept a non-capital AI city with a finished Campus and no specialization history. After the deal, confirm Research is available to Claim and the city has no professional benefits yet. Save and reload on the same build, then complete the Claim once. If returning a previously owned city, check its original Potential/investment or frozen candidates. Record which way the city changed hands and the turn; the exact callback order needs a scoped trace. B563 native conquest order was `CityBuilt→CityConquered→CityAddedToMap→CityInitialized→CityTransfered`, and the new-city admission logged `ACQUISITION_TRANSFER_TYPE_UNCONFIRMED` for a returning city (harmless there); a conquered foreign major city with no history is therefore unverified. Free City joining, liberation to its actual recipient, intervening owners and razing/refoundation have independent evidence limits. A simple gift exercises the first path only. [Evidence and source](../Reports/Technical/Engine_Reference.md#er09--城市换手身份与永久毁城) · [Develop result](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Status/Specialization_P0_Status.md#peaceful-city-acquisition-and-direct-return--s1125)

- **Expedition training-city loss — native order unobserved.** When a future develop game naturally transfers a city with an unfinished, confirmed Expedition order, note the turn, whether a team appeared, and whether another Culture IV city can train after the transfer or a same-build reload. A living team or an unidentified off-map spy still reserves the place. [Local reproduction](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Status/Specialization_P0_Status.md#expedition-training-city-transfer--s1135)
- **Conquest of a Free City — locally verified, native observation open.** If one is taken in a future same-build campaign containing the B531 fix, check that its completed districts become Claim choices and existing domestic routes can qualify new investments after network verification. [B530 reproduction](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Status/Specialization_P0_Status.md#city-registration-and-the-network-contract-gate--s1128) · [B531 result](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Status/Specialization_P0_Status.md#verified-conquest-of-a-free-city--s1129)
- **Return through another owner — native PASS (B563).** After the B563 NetworkBridge exit fix, recapturing a city that passed through Germany, a Free City and Japan restored its Industry specialization at once. See [Status](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/f687349d2be5edf555a34098eb895bfc9dfd4854/Specialization/Status/Specialization_P0_Status.md#city-ownership-return-diagnostics).
- **Razing and refoundation — native PASS.** Same-turn (B558) and later-turn (B559) refoundation after a raze passed.

## v0.1 public release checklist

On 2026-12-24 the Owner decided that v0.1 will be released publicly to players. Scope stays Research, Culture, Commerce and Industry, playable only with the dedicated civilization (Owner, 2026-12-24); the player guide states this limit. The order below is a proposal; each batch still needs its own plan and approval. Batch numbers after B580 are assigned when planned.

1. **Network rules.** The Owner selected A in B579.607. [B580](Specialization_P0_Status.md#b580-plan) integrates D0076–D0078 and removes both comparison probes. The integrated switch, benefits, costs, reload and withdrawal still need an Owner test.
2. **Rule decisions, then one balance and rules batch.** `DESIGN_DECISION_REQUIRED`:
   - 意义延展: Design lists nine domains; the runtime counts seven, without Government Plaza and Diplomatic Quarter Culture. Implement them, or record seven for v0.1.
   - Which first-test values (Commerce era base, capital profit rate, crew strength, 时代对话) are tuned before release.
   - 洞见突破: the random pick among several eligible technologies is still provisional.
3. **Player-facing cleanup.**
   - Hide or remove the 专业化诊断 panel and the Expedition test window behind it; decide what happens to development logging.
   - Give every reachable text real English: 73 `en_US` rows contain Chinese (69 in `Text/ExpeditionGate.sql`, some only for the test window). Official English names for 科研指导 and 学术协作 are open.
   - Replace the test title “City Specialization (Bull Moose Test)” and the author “Local development”.
   - Review each experiment and its actual production duties. Before release, apply the [diagnostic isolation check](../Architecture/Specialization_v0.1_Architecture.md#diagnostic-isolation) to the actual candidate with optional modules and dedicated registrations removed. Keep required gameplay services and error information. [B582 D1](Specialization_P0_Status.md#b582-d1) removed the capital formatter dependency. [B585 D2](Specialization_P0_Status.md#d2-isolation) verifies the shared observer removal locally. [B588 D3](Specialization_P0_Status.md#d3-isolation) separates RuntimeCore and selected-city reports from Probe and tests joint removal locally. The release candidate still needs its own check.
   - Finish the [polish items](#pre-release-polish) below.
4. **Release documents.** Player guide with supported scope (Gathering Storm, single player, dedicated civilization, Commerce investments at Standard speed only, new game per version), known limits, a refreshed README roadmap, and a license choice (the repository has none).
5. **Release candidate.** Follow the [build and acceptance boundaries](../Workflow/README.md#build-and-acceptance-scope). Full regression with the known unstable `test_b244_capital_storage` case explained, a cold start in the official environment and in HD, one complete Owner game, then promotion to `main`. Publishing to a public platform is the Owner's own step.

Checks to make during ordinary play: network section rows; capacity HUD after losing a city; no network hold alert in normal play; the counter on stacked 洞见突破 notifications; Expedition training in a returned Culture city; Claim after peaceful acquisition or Free City conquest; the exact HD Engineering Study uplift; reload after positive Culture Network benefit.

After v0.1: support for other civilizations (its own work line), seven deferred performance simplifications, the optional city-card emblem, other game speeds for Commerce investments.

## Pre-release polish

**Management capacity window (专业管理容量) — appearance frozen at B545, polish before release.** On 2026-11-25 the Owner accepted the active colour and window width and closed this UI round after the B545 fixes. Further appearance work waits for a pre-release polish pass unless the Owner reports a major problem. Since B566 the window shows real capacity and commits confirmed drafts. In the polish pass, also re-check title centring across UI scales, how readable the dark-state notes are, and retire the unused B544 `SPC_Institutions_24.dds` atlas, which B545 replaced with the coloured `SPC_Level_Icons_24.dds`.

**[Amenity comparison](Specialization_P0_Status.md#amenity-comparison) closed.** Use A. No repeat needed. B580 still needs integrated withdrawal and ownership testing.

**Network section (D0075, B578.605, installed with B579.606).** The Owner placed network abilities in a new section under the I–IV institutions of city details (working names “xx网络”, a “贸易中心” row for Commerce hubs). Open a Research source, a Research receiver, a Culture or Industry receiver and a Commerce hub and check that the rows and tooltips match. See [Status](Specialization_P0_Status.md#network-section-d0075).

**Optional, not scheduled: city-card emblem.** The city card currently shows the native district icon (Campus, Theater Square and so on). Possible alternatives are the emblem from the city banner, or the ordinary profession level badge for the city's current level. Recorded on 2026-11-25 as an option for the polish pass. Nothing has changed yet.

[历史全文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Status/Playtest_Backlog.md)
