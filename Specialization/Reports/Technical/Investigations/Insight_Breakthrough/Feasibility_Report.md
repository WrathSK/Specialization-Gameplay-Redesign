# Insight Breakthrough (洞见突破) — technical feasibility

Investigation / Non-authoritative / No design decision implied

Status: Stable

Maintainer: Primary, by explicit Owner handoff on 2026-11-27.

Revision 2026-12-01: Owner decisions replace the first draft's player choice with an automatic trigger on a waiting Prepared state, withdraw rule 7 and settle Prepared order, capacity, loss, project and manuscript. The current candidate rules are listed after the first draft; sections 4, 5, state and Handoff follow them.

Scope: native support for the Owner's first-draft rules (below). Excluded: final gameplay design, project cost, usage limits, the manuscript requirement, implementation, prototypes and native tests.

Basis:

- Repository: develop `346239a5abd3f318a6be438437dbee736529af56` (clean; B552.579 installed). Design: D0067, which contains no 洞见突破 text.
- Database: the configured `debug_gameplay_db`, the pinned B413 HD baseline, SHA256 `d483b5f2848907329b8439dc257c061ea285c4b90a88c22bdb792f0e4ab42439`, read-only. It also contains this mod's own rows; every count below excludes `SPC_*` rows.
- External sources, cited by label:
  - `<Civ6 Assets>`: the installed game's `Assets` directory (base game and DLC).
  - `<HD>`: Harmony in Diversity, Steam Workshop item 2465378070, modinfo version 2.2.
  - `<Workshop N>`: other locally installed Workshop items, by item ID.

Evidence labels: STATIC_CONFIRMED means code or database evidence. USER_GAME_TEST_PASS means a scenario the Owner tested in game. USER_GAME_TEST_REQUIRED means still untested in game.

## Summary

**Feasible. Nothing blocks it.** Each of the five questions has a native or HD precedent:

| Question | Answer | Main limit |
|---|---|---|
| Detect tech completion | Yes: `Events.ResearchCompleted` | The payload carries no completion source |
| Query prerequisites and Eureka state | Yes: `TechnologyPrereqs`, `HasBoostBeenTriggered`, `HasTech`, `CanResearch` | None found |
| Complete the qualifying tech immediately | Yes: `SetResearchProgress(tech, GetResearchCost(tech))`, which HD's free tech uses | Timing and event order not yet seen in game |
| One breakthrough per Prepared | Yes: our own code starts the completion, so it consumes Prepared first | Consume before the completion call |
| Player selection | No longer needed: completion is automatic (2026-12-01) | A notification only; see section 5 |

Three facts need one short native check (see the last section). The open design questions are listed under Handoff.

## The first draft under investigation

As the Owner supplied it on 2026-11-27 (not Design):

1. A Research IV city completes a dedicated project and becomes Prepared.
2. When the civilization completes Technology A, its direct successors are inspected.
3. Technology B qualifies when all of these hold:
   - A is a direct prerequisite of B;
   - every other prerequisite of B is complete;
   - B's Eureka has triggered;
   - B is not complete and can be researched now.
4. If candidates exist, the player may pick one, and it completes immediately.
5. A successful breakthrough consumes the Prepared state.
6. With no candidate, the Prepared state stays.
7. ~~A tech completed by a breakthrough cannot trigger another breakthrough.~~ Withdrawn 2026-12-01 (see below).

The original candidate also needed one unredeemed Great Scientist manuscript per breakthrough.

**Owner decision, 2026-11-27:** the prerequisite check does not distinguish how a technology was completed.

## Current candidate rules (Owner decisions to 2026-12-01; not Design)

1. **Manuscripts.** The player gains one Great Scientist manuscript each time the player loses a Great Scientist through any action: activation, retirement or any other action that removes it. The manuscript is not an existing mechanism: `Research.md` (D0067) lists it only as a future candidate, and no mod code implements it.
2. **Preparation.** A Research ACTIVE IV city runs a standard one-turn project. When the project resolves, one manuscript is spent and the city becomes Prepared. A city holds at most one Prepared state.
3. **Waiting trigger.** Prepared is a waiting state. Only technology completions after the city became Prepared matter; earlier completions are irrelevant.
4. **Check on every completion.** Each time the civilization completes a technology A, by any means, the game checks A's direct successors against first-draft rule 3 (A is a direct prerequisite; B's other prerequisites complete by any means; B's Eureka triggered; B incomplete and researchable).
5. **Automatic completion.** If a successor qualifies, it completes automatically and one Prepared state is consumed. If several qualify, one is chosen at random (provisional). One completion triggers at most one breakthrough. There is no selection window. With no qualifying successor, Prepared stays and waits.
6. **Consumption order.** With several Prepared cities, the earliest-Prepared city is consumed first (FIFO).
7. **Consecutive breakthroughs.** A breakthrough-completed technology is an ordinary A (first-draft rule 7 withdrawn). Each breakthrough consumes its own Prepared state, so one Prepared state never yields more than one breakthrough, but several Prepared cities can break through B and then C at once.
8. **Loss.** A city's Prepared state is lost when the city is lost or drops below ACTIVE IV.
9. **Notice.** Each breakthrough raises a native notification bubble (the right-side stack used for goody huts, governor arrival or foreign wonders).
10. **No further limits.** The manuscript and the one-turn project are the only costs.

## Confirmed facts and evidence

### 1. Detecting completion

- **The event exists and carries three arguments** (STATIC_CONFIRMED). `Events.ResearchCompleted(player, tech, isCanceled)`. Source: `<Civ6 Assets>/Base/Assets/UI/WorldViewIconsManager.lua:395`; other base UI handlers take the first two arguments only.
- **It works in Gameplay context** (STATIC_CONFIRMED). This mod already listens to it in production: `Mod/Commerce.lua:703` and `Mod/SampleLifecycle.lua:210`.
- **It has no source field.** Normal research, goody huts, Oxford University, HD free tech and Great Person grants all raise the same event. Under the Owner decision above this does not matter: any completed tech counts.
- **`isCanceled=true` should be ignored.** What it means is not documented.

### 2. Prerequisites and Eureka state

- **Prerequisites** (STATIC_CONFIRMED). The `TechnologyPrereqs(Technology, PrereqTech)` table holds 167 rows for 99 technologies. One technology has at most 6 prerequisites (`TECH_OFFWORLD_MISSION`), and 103 technologies act as a prerequisite of something. Finding A's direct successors is one small scan of this table.
- **The query methods run in Gameplay context** (STATIC_CONFIRMED). `<HD>` Gameplay scripts call them:

| Method | Where HD calls it |
|---|---|
| `HasBoostBeenTriggered` | `Gameplay/Boosts.lua:34` |
| `TriggerBoost` | `Gameplay/Boosts.lua:40` |
| `HasTech` | `Gameplay/GreatPersons.lua:39` |
| `GetResearchCost` | `Gameplay/GreatPersons.lua:69` |

  `CanResearch` runs in a Gameplay script at `<Workshop 2772516161>/Gameplay/OverflowBugFixGameplay.lua:9`.
- **Eureka coverage** (STATIC_CONFIRMED). 104 technologies; 99 have a `Boosts` row, all at `Boost=34`. The five without one are `TECH_ANIMAL_HUSBANDRY`, `TECH_MINING`, `TECH_POTTERY`, `TECH_FUTURE_TECH` and `TECH_FAKE_TECH`. Under rule 3 these five can never be candidates. That is a property of the rule, not a defect.

### 3. Completing a qualifying technology

- **Recommended: set progress to full cost** (STATIC_CONFIRMED precedent). `<HD>/Gameplay/Misc.lua:172–180` implements HD's free tech. A tech-tree click calls `GameEvents.HD_FreeTechSwitch`. The Gameplay handler decrements the `HD_FREE_TECH` player property and calls `SetResearchProgress(techId, GetResearchCost(techId))`. The base Napoleon scenario does the same in `<Civ6 Assets>/Base/Assets/Scenarios/NapoleonScenario/NapoleonScenario_StartScript.lua:15`.
- **Not seen in our own game** (USER_GAME_TEST_REQUIRED):
  - whether completion happens at once or at the next turn processing;
  - whether `ResearchCompleted` fires exactly once, and when;
  - whether it behaves the same on a technology that is not the current research.

  HD's working feature is strong supporting evidence, not a test of ours.
- **Possible interaction with another mod.** The pinned database contains `TECH_FAKE_TECH`. That comes from `<Workshop 2772516161>` (Science/Civic overflow fix), which temporarily switches current research to a fake technology (`OverflowBugFixGameplay.lua:1–23`). The native check should confirm the two do not conflict.

Alternatives considered:

| Mechanism | Evidence | Verdict |
|---|---|---|
| `MODIFIER_PLAYER_GRANT_SPECIFIC_TECHNOLOGY` (`TechType` argument) | 6 non-mod uses, e.g. `TRAIT_MAORI_MANA_SAILING` | Needs one modifier, and in practice one carrier, per technology (about 99). B534 retired 1,126 similar hidden buildings because they made every city query them on load. Not recommended |
| `SetTech(index, true)` | DLC scenarios only, e.g. `<Civ6 Assets>/DLC/NubiaScenario/Scripts/NubiaScenario.lua:228` | Unknown whether it runs the normal completion pipeline (event, era score, unlocks). Not recommended |
| `ChangeCurrentResearchProgress` | Several Workshop scripts | Only affects the current research; we would have to change the player's research target. Not recommended |
| `TriggerBoost` | `<HD>/Gameplay/Boosts.lua:40` | Grants a Eureka, not a completion. Not applicable |
| `MODIFIER_PLAYER_GRANT_RANDOM_TECHNOLOGY` | Goody huts, Oxford | Random choice, so the player cannot pick. Not applicable |

### 4. Automatic completion and one breakthrough per Prepared state

- **Trigger point.** The `ResearchCompleted` handler is the whole trigger: no stored opportunity exists. If no city is Prepared, the handler returns at once.
- **Consume before completing.** The handler consumes the oldest Prepared state, then calls `SetResearchProgress` on B. B's own completion then runs the same handler like any other completion and may consume the next Prepared state.
- **Why the order matters.** If `ResearchCompleted` fires synchronously inside the call, the nested check must not see the Prepared state just spent on B. Consuming first rules that out without a marker. A synchronous chain is bounded by the number of Prepared cities.
- **Double events.** If the native check shows the event can fire twice for one completion, the second check finds B already complete and A's successors unchanged; a repeat could still consume a second Prepared state on another qualifying successor. The native check decides whether a per-turn guard keyed by A is needed.

### 5. Player-facing notice

- **No selection window.** Automatic completion removes the request path, the candidate window and its re-check.
- **Native notification bubble (Owner decision).** The notice uses the right-side notification stack. Not yet checked in this investigation: the Gameplay-side call (`NotificationManager.SendNotification` is the usual route in mods), the notification type to use and whether HD alters the stack. This mod has no existing notification call.
- **Do not replace the tech tree.** `<HD>/UI/Replacement/DL_TechTree.lua:16–31` already replaces `TechTree.lua`. Not needed now in any case.
- **Reusing the `HD_FREE_TECH` counter is not recommended.** It lets the player spend a free tech on any researchable technology, shares a counter with HD's own grants and would make the ability depend on HD.

### 6. Several qualifying successors (STATIC_CONFIRMED, pinned database)

Counting only successors with a Eureka (the others can never qualify), the 104 technologies split as follows when used as A:

| Successors that can qualify | Technologies as A |
|---|---|
| 0 | 3 (`TECH_OFFWORLD_MISSION`, Future Tech, `TECH_FAKE_TECH`) |
| 1 | 49 |
| 2 | 40 |
| 3 | 12 |

So 52 technologies can, in principle, offer a random choice. Whether they do depends on the other prerequisites and Eureka state. Among those 52, 27 have no successor whose only prerequisite is A, so a tie needs other prerequisites already complete.

Examples (HD Chinese names; bracketed names are the other prerequisites):

- 采矿业 → 铸铜术 / 砌砖 / 轮子. All three need only 采矿业; three Eurekas triggered early means a three-way draw.
- 制陶术 → 灌溉 / 写作. Both need only 制陶术.
- 写作 → 历法 [+灌溉] / 货币 / 造纸术 [+轮子].
- 军事工程学 → 火药 [+城堡、马镫] / 战术 / 印刷术 [+机械].
- 卫生设备 → 生物 [+化学] / 化学 [+经济、地质学] / 钢铁 [+土木工程].
- 复合材料 → 纳米技术 [+激光、隐形技术] / 核聚变 / 机器人技术 [+制导系统、卫星].

The random choice should use the game's synchronized random source so a reload does not change it; which call to use is not yet checked.

### 7. Detecting Great Scientist loss

Not yet investigated. The manuscript rule needs an event or check that covers activation, retirement and any other removal, and must not count a unit that merely moves or is loaded. This is the main remaining technical question for the manuscript.

### Prior native evidence about boosts

From the retired Research network boost, B055–B058 (USER_GAME_TEST_PASS within those tests; it does not cover this ability):

- player-level boost-percentage modifiers work natively;
- HD's base Eureka is 34% of cost;
- extra percentage points are truncated to an integer before they affect progress;
- Eurekas already triggered are not re-granted.

The display-only HD property `HD_Player_Extra_Tech_Boost` mirrors such bonuses in tooltips (`<HD>/UI/Loaders/ToolTipLoader_TCP.lua:76`); the actual effect is `MODIFIER_PLAYER_ADJUST_TECHNOLOGY_BOOST`. The original records were retired with the Network boost carriers in B534 (`eab3968d`). The earlier Status history is at commit `36eceb2bf6d5d619783c02546a053a8c25896f33`, file `Specialization/Status/Specialization_P0_Status.md`.

## Minimal persistent state (inference)

One stored item, plus the manuscript count. The original outline's opportunity record and in-progress marker are no longer needed under the current rules.

| State | Scope | Why it must survive a save |
|---|---|---|
| Prepared | one entry per city, in the existing city progression Store, carrying its preparation order (for example the turn plus a per-player sequence number) | It is spent later, oldest first |
| Manuscripts | one count per player | Gained on Great Scientist use, spent when a preparation resolves |

Candidate lists are recomputed when the window opens and are never stored. The Prepared project can probably reuse the existing project infrastructure; that has not been checked in detail.

## Inferences, counter-evidence and unknowns

- **The free-tech precedent is behavioural, not measured.** That HD's free tech completes a technology is inferred from a shipped feature. It has not been observed in this mod's context.
- **`isCanceled` is undocumented.** Its meaning in the completion event is unknown.
- **Multiplayer and AI are out of scope.** The current player scope is single-player human only.
- **Overflow is untested.** Unknown whether completing a technology that is also the current research moves surplus science onto the next technology as normal.

## Minimal native check (suggestion, not a test result)

One short session with the test panel:

1. Choose a technology whose Eureka has triggered and that is not yet researched. Set its progress to full cost.
2. Record whether it completes at once, how many times `ResearchCompleted` fires and when, and whether current research is affected.
3. Save and reload, and confirm the result persists.

This answers the timing, event-order and overflow questions above. It is a suggestion only and authorizes no implementation.

## Read Ledger

- **Stage A:** `Specialization/Design/Research.md` (D0067; no 洞见突破 text); `local/config.json` for the pinned database; the Owner's first-draft rules.
- **Stage B, repository history:** retired boost work (`eab3968d`: the prior `Mod/Data/NetworkBoost.sql`) and the historical Status at `36eceb2b` (B055–B058 sections).
- **Stage B, database:** `DynamicModifiers`, `Modifiers` and `ModifierArguments` for tech, boost and science effects; `GlobalParameters`; `Boosts`; `Technologies`; `TechnologyPrereqs`.
- **Stage B, external:** `<Civ6 Assets>` and `<Workshop *>` Lua, searched only for the specific API names `TriggerBoost`, `SetResearchProgress`, `ChangeCurrentResearchProgress`, `SetTech`, `SetResearchingTech`, `HasBoostBeenTriggered`, `HasTech`, `CanResearch`, `GetResearchCost`, `ResearchCompleted`, `HD_FREE_TECH` and `HD_Player_Extra_Tech_Boost`. The matching definitions and call sites were then read in `<HD>/Gameplay/Misc.lua`, `<HD>/Gameplay/Boosts.lua`, `<HD>/UI/Replacement/DL_TechTree.lua` and `<Workshop 2772516161>/Gameplay/OverflowBugFixGameplay.lua`.
- **Not done:** recursive reading of HD or other mods; reading backups; native tests.

## Handoff

- **Completed scope:** the five feasibility questions, the alternative mechanisms and a minimal state outline.
- **Key limits:** completion timing and event order are untested in game; the event carries no source.
- **Owner decisions recorded:** see Current candidate rules.
- **Decisions for the Owner:** none open on the core rules. The random tie-break is provisional.
- **Technical questions left:** Great Scientist loss detection, the notification call, the random source, and the native completion check below.
- **Continuation:** after the design decisions and the native check, Primary may plan Design and implementation under separate authorization.
