# Specialization P0 Status

Document Owner: Codex
Status Revision: S1213
Implementation Build: develop B566.593 / modinfo593. Installed temporary B566.593 / modinfo593. Stable B528.555 / modinfo555.
Architecture Revision Reviewed: A0192
Design Revision Reviewed: D0073
Latest Accepted Design Revision: D0073
Design Sync State: D0067_D0073_SYNCED_LOCAL
Work State: MANAGEMENT_CAPACITY_CUTOVER_LOCAL

## CURRENT AUTHORITATIVE STATE

| Area | Current state |
|---|---|
| Source and installation | Develop B566.593 / modinfo593：B557.584 [科研网络](../Design/Research.md)（含 B556.583 平衡、住房与商路方向）＋ B558.585 [城市易主情形补全](../Reports/Technical/City_Ownership_Case_Handling.md) ＋ B563 [NetworkBridge 退出修复](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/f687349d2be5edf555a34098eb895bfc9dfd4854/Specialization/Status/Specialization_P0_Status.md#city-ownership-return-diagnostics) ＋ B564 撤除 B559–B562 诊断改动 ＋ B566 [专业管理容量替代总督门槛](#management-capacity)（B565 探针已撤除）。本机临时安装 B566.593；main 稳定包 B528.555。 |
| Recovery | 临时安装回执 `B566.593-062fd82-playtest.json` 绑定已核对的 B528.555 原包；每次换装先按上一回执还原。B489、B527 回退凭据见[稳定版部署记录](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/4e592a8593c3b9938de99b805f9c5d327a12f2b0/Specialization/Status/Specialization_P0_Status.md#b528555-stable-playtest-package-deployed--s1123)。 |
| Validation | 易主：同回合与隔回合夷平后原址重建 `USER_GAME_TEST_PASS`；多次易主后收回 B563 `USER_GAME_TEST_PASS`（[记录](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/f687349d2be5edf555a34098eb895bfc9dfd4854/Specialization/Status/Specialization_P0_Status.md#city-ownership-return-diagnostics)）。B557.584（含 B556.583）合并短测 `USER_GAME_TEST_PASS`（[S1191](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/4e592a8593c3b9938de99b805f9c5d327a12f2b0/Specialization/Status/Specialization_P0_Status.md#b556b557-combined-native-smoke--s1191)）。洞见突破第一批 `USER_GAME_TEST_PASS`（[S1179](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/4e592a8593c3b9938de99b805f9c5d327a12f2b0/Specialization/Status/Specialization_P0_Status.md#insight-breakthrough-batch-1-native-smoke--s1179)）。B566 容量切换 `LOCAL_SIMULATION_PASS`，`USER_GAME_TEST_REQUIRED`（需要新开局）；容量窗口外观冻结于 B545，发布前打磨；考察团归档沿用[本地证据边界](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/4e592a8593c3b9938de99b805f9c5d327a12f2b0/Specialization/Status/Specialization_P0_Status.md#expedition-archive-city-choice--s1138)。其余待实机项见 [Playtest Backlog](Playtest_Backlog.md)。 |
| Next action | B566.593 已安装，Owner 新开局实测[专业管理容量](#management-capacity)：分配并确认、逐回合到位、撤回与再分配、失城与夺回。之后 D0074 Design 措辞清理。 |

Use [Authority](../Workflow/Authority.json) for the active task and version pointers and the [resumption guide](../Workflow/README.md#action-scoped-reading-and-interruption-recovery) when picking up after a pause.

2026-11-05 Owner明确授权按现行统一计划持续推进，普通片段完成后不再逐片请求授权；遇到规定的外部审计检查点、新的玩法／核心职责／保存或不可逆操作取舍、无法安全解决的问题或现有明确门禁时停止并报告。每片保留定域调查、Runtime Impact Contract、本地验证、独立commit/push develop和当前状态记录。此授权不自动部署、不晋升main、不启动游戏，也不把本地结果当实机通过。

## Recent checkpoints

维护约定（Owner 2026-12-07）：CURRENT 只写当前事实，覆盖而不叠加；每条进行中的工作线只保留一条滚动记录，安装并入其中；工作线结束后记录退出本文件，从下方 Git 链接取回。

### Management capacity

滚动记录，最近修订 S1213。D0067 专业管理容量已接受，窗口外观冻结于 B545；B566 起运行时按容量计算等级，不再读总督门槛。Owner 2026-12-07 参照总督撤离后势力逐渐下降，确定 D0073 撤回余温（内部工作名，不向玩家显示；[接受记录](../Design/Design_ChangeLog.md#accepted-d0073--2026-12-07)）：撤走的已生效容量转为本城余温、每回合减 1 点，分回本城时余温部分当回合生效；撤回仍当回合降低 ACTIVE 并触发相应规则；易主清零。B566 实施。

**替代总督门槛计划**（Owner 2026-12-07 批准）：B565 总督点探针 → B566 运行时与界面一次切换（容量记录、每回合到位与余温、ACTIVE 改为潜力与已生效容量取低、容量变化替代总督事件触发重算、分配请求、易主处理、真实容量窗口、移除总督门槛与 `GovernorProbe.sql`、约 38 个测试改写，L3 全量回归，需要新开局）→ D0074 Design 措辞清理（旧"总督离开"类表述，不改玩法）。Owner 决定：
- 失去城市时其分配立即退回全国额度，夺回后分配从 0 开始。
- Gameplay 读不到总督点时停下回报，再定办法。
- 界面沿用工作名“专业管理容量”；商业面板“容量”（专家数）命名冲突留待界面打磨。
- 界面草稿与正式分配分离：调整过程中不生效，类似调整政策卡，只有玩家点确认才一次提交生效；关闭或取消即丢弃草稿。

**B565 总督点探针与实机结果**（S1209–S1211，B566 已撤除）：Gameplay 与界面都能读 `GetGovernors():GetGovernorPoints()`（累计获得数）与 `GetGovernorPointsSpent()`；`GovernorPointsChanged` 只在获得时触发，读档前后数值不变。细节见[引擎资料库](../Reports/Technical/Native_Engine_Observations.md#governor-points)；探针原文见 `5bc67937`。

**B566.593 容量切换**（S1212，`LOCAL_SIMULATION_PASS`，`USER_GAME_TEST_REQUIRED`，**需要新开局**：删除了总督门槛的 SQL 修改器并新增容量存档记录）：
- 新模块 `ManagementCapacity.lua` 是每位玩家容量记录 `SPC_P0_MANAGEMENT_CAPACITY_<pid>` 的唯一写者：全国额度＝`GetGovernorPoints()`；每城分配 0–4，每回合到位 1 点；撤回立即生效，已到位部分转为余温（上限 4、每回合减 1），再分配时余温部分当回合恢复；整份草稿一次校验、全部生效或全部拒绝（城市不属于玩家、超出额度）。记录按城市 ID 存，失去的城市在下次写入时丢弃，夺回（新 ID）从 0 开始。每回合开始补算漏掉的回合（最多 4 步）。
- ACTIVE＝min(潜力, 已到位容量)，不再有 1 级保底；`EffectiveFacts` 去掉总督门槛与其缓存见证。容量变化先使事实缓存失效，再经 `NativeFacts.Capacity` 按城发出 ACTIVE（原因 `CAPACITY_CHANGED`）并通知 `OnCapacity` 监听者（工程研习、研究手稿、对话、重组）；界面监听 `LuaEvents.SPC_ManagementCapacityChanged`（城市面板、单位面板、考察团生产顺序、对话刷新）。网络复用路径的见证改为读已到位容量（原读总督门槛），容量变化不会复用旧 ACTIVE。
- 容量窗口改为真实窗口：打开时向 Gameplay 读取（`CAPACITY_READ`），调整只改草稿，点确认才发送变化的城市（`CAPACITY_SET`），10 秒无回应提示；未专业化城市显示但不可分配；顶部额度读 Gameplay 发布的摘要。
- 移除：`P.GovernorGate` 与六项总督属性读取、`Data/GovernorProbe.sql`、B565 探针、P0 面板总督按钮与 `GOVERNOR` 请求、各模块的原生总督事件钩子。原生总督本身仍影响产出，故产出采样与性能计数里的总督钩子保留。
- 遗留不可达代码（留待后续清理，不影响行为）：`CurrentSpecializationFacts`、`Commerce`、`ResearchChair`、`DialogueEffects`、`DialogueRefresh`、`ResearchTraditionEffects` 中的 `UNKNOWN_GOVERNOR`／`ACTIVE_UNAVAILABLE` 分支。行为变化：容量记录损坏时整次事实读取失败（保持原效果、不撤回），旧版“总督未知时确认的负面结果仍撤回”不再适用。

Runtime Impact Contract：生产者为 `ManagementCapacity`（新增 Game 属性，每玩家一条）与 `NativeFacts.Capacity`；消费者为 `EffectiveFacts` 及其全部 ACTIVE 读者、四个 `OnCapacity` 模块、四个界面上下文与 `NetworkInput` 复用见证。工作量：每回合每玩家一次记录读取，无到位变化时不写；分配只在玩家确认时写。新增静态告警两条已登记于 `refactor_selection.json`。验证：新增容量测试 9/9、容量窗口 6/6；全部 500 个测试文件与 HEAD 逐项对比，原先通过的测试无一失败（5048 项通过）；41 个测试文件改写为容量语义，只测旧总督门槛的 22 项退役并逐项注明，B565 探针测试随探针删除；`CurrentGameplay` 42/42 `LOCAL_SIMULATION_PASS`。S1213 已安装：先按 B565 回执还原 B528.555 原包，再装 `062fd82a`（313/313 一致，版本 593；新增核准移除旧 `Data/GovernorProbe.sql`），回执 `B566.593-062fd82-playtest.json`。

已结束的工作线：易主收回诊断与修复（B558–B564，S1192–S1207），全文见下方 S1200–S1206 链接。

[S1200–S1206 全文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/f687349d2be5edf555a34098eb895bfc9dfd4854/Specialization/Status/Specialization_P0_Status.md) · [S1142–S1199 全文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/4e592a8593c3b9938de99b805f9c5d327a12f2b0/Specialization/Status/Specialization_P0_Status.md) · [更早全文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Status/Specialization_P0_Status.md)
