# Specialization P0 Status

Document Owner: Codex
Status Revision: S1211
Implementation Build: develop B565.592 / modinfo592. Installed temporary B565.592 / modinfo592. Stable B528.555 / modinfo555.
Architecture Revision Reviewed: A0192
Design Revision Reviewed: D0073
Latest Accepted Design Revision: D0073
Design Sync State: D0073_DESIGN_AHEAD_OF_RUNTIME
Work State: MANAGEMENT_CAPACITY_LAYOUT_PREVIEW

## CURRENT AUTHORITATIVE STATE

| Area | Current state |
|---|---|
| Source and installation | Develop B565.592 / modinfo592：B557.584 [科研网络](../Design/Research.md)（含 B556.583 平衡、住房与商路方向）＋ B558.585 [城市易主情形补全](../Reports/Technical/City_Ownership_Case_Handling.md) ＋ B563 [NetworkBridge 退出修复](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/f687349d2be5edf555a34098eb895bfc9dfd4854/Specialization/Status/Specialization_P0_Status.md#city-ownership-return-diagnostics) ＋ B564 撤除 B559–B562 诊断改动 ＋ B565 [总督点探针](#management-capacity)（只加诊断）。本机临时安装 B565.592；main 稳定包 B528.555。 |
| Recovery | 临时安装回执 `B565.592-f591428-playtest.json` 绑定已核对的 B528.555 原包；每次换装先按上一回执还原。B489、B527 回退凭据见[稳定版部署记录](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/4e592a8593c3b9938de99b805f9c5d327a12f2b0/Specialization/Status/Specialization_P0_Status.md#b528555-stable-playtest-package-deployed--s1123)。 |
| Validation | 易主：同回合与隔回合夷平后原址重建 `USER_GAME_TEST_PASS`；多次易主后收回 B563 `USER_GAME_TEST_PASS`（[记录](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/f687349d2be5edf555a34098eb895bfc9dfd4854/Specialization/Status/Specialization_P0_Status.md#city-ownership-return-diagnostics)）。B557.584（含 B556.583）合并短测 `USER_GAME_TEST_PASS`（[S1191](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/4e592a8593c3b9938de99b805f9c5d327a12f2b0/Specialization/Status/Specialization_P0_Status.md#b556b557-combined-native-smoke--s1191)）。洞见突破第一批 `USER_GAME_TEST_PASS`（[S1179](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/4e592a8593c3b9938de99b805f9c5d327a12f2b0/Specialization/Status/Specialization_P0_Status.md#insight-breakthrough-batch-1-native-smoke--s1179)）。容量窗口外观冻结于 B545，发布前打磨；考察团归档沿用[本地证据边界](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/4e592a8593c3b9938de99b805f9c5d327a12f2b0/Specialization/Status/Specialization_P0_Status.md#expedition-archive-city-choice--s1138)。其余待实机项见 [Playtest Backlog](Playtest_Backlog.md)。 |
| Next action | [专业管理容量](#management-capacity)替代总督门槛：B565 探针实机结果已读（Gameplay 可读总督点，取累计获得数）；下一步 B566 运行时与界面一次切换，按已批准计划实施。 |

Use [Authority](../Workflow/Authority.json) for the active task and version pointers and the [resumption guide](../Workflow/README.md#action-scoped-reading-and-interruption-recovery) when picking up after a pause.

2026-11-05 Owner明确授权按现行统一计划持续推进，普通片段完成后不再逐片请求授权；遇到规定的外部审计检查点、新的玩法／核心职责／保存或不可逆操作取舍、无法安全解决的问题或现有明确门禁时停止并报告。每片保留定域调查、Runtime Impact Contract、本地验证、独立commit/push develop和当前状态记录。此授权不自动部署、不晋升main、不启动游戏，也不把本地结果当实机通过。

## Recent checkpoints

维护约定（Owner 2026-12-07）：CURRENT 只写当前事实，覆盖而不叠加；每条进行中的工作线只保留一条滚动记录，安装并入其中；工作线结束后记录退出本文件，从下方 Git 链接取回。

### Management capacity

滚动记录，最近修订 S1211。D0067 专业管理容量已接受，窗口外观冻结于 B545，仍是示例数据预览，运行时仍按总督门槛计算等级。Owner 2026-12-07 参照总督撤离后势力逐渐下降，确定 D0073 撤回余温（内部工作名，不向玩家显示；[接受记录](../Design/Design_ChangeLog.md#accepted-d0073--2026-12-07)）：撤走的已生效容量转为本城余温、每回合减 1 点，分回本城时余温部分当回合生效；撤回仍当回合降低 ACTIVE 并触发相应规则；易主清零。只改 Design，未实施。

**替代总督门槛计划**（Owner 2026-12-07 批准）：B565 总督点探针 → B566 运行时与界面一次切换（容量记录、每回合到位与余温、ACTIVE 改为潜力与已生效容量取低、容量变化替代总督事件触发重算、分配请求、易主处理、真实容量窗口、移除总督门槛与 `GovernorProbe.sql`、约 38 个测试改写，L3 全量回归，需要新开局）→ D0074 Design 措辞清理（旧"总督离开"类表述，不改玩法）。Owner 决定：
- 失去城市时其分配立即退回全国额度，夺回后分配从 0 开始。
- Gameplay 读不到总督点时停下回报，再定办法。
- 界面沿用工作名“专业管理容量”；商业面板“容量”（专家数）命名冲突留待界面打磨。
- 界面草稿与正式分配分离：调整过程中不生效，类似调整政策卡，只有玩家点确认才一次提交生效；关闭或取消即丢弃草稿。

**B565.592 总督点探针**（只加诊断，可整体删除）：Gameplay 与容量窗口界面两个环境各自读取 `GetGovernors():GetGovernorPoints()`／`GetGovernorPointsSpent()`，并记录 `GovernorPointsChanged`（含增量）、`GovernorAppointed`、`GovernorPromoted`、读档与每回合首次激活；缺失的事件与方法照实记录，不抛错。记录器新增 `governorPoints`、`governorPointsSpent`、`eventDelta` 三个字段。定向测试：探针 3/3、容量窗口 5/5、记录器 29/29、易主 16/16（L1，`LOCAL_SIMULATION_PASS`）。S1210 已安装（先按 B564 回执还原 B528.555 原包，再装 `f591428f`，314/314 一致，回执 `B565.592-f591428-playtest.json`）。

**B565 实机结果**（S1211，`NATIVE-LOG`，会话 `session-20261208T003738Z-66f5fe`、`…004022Z-41db6d`，第 41–43 回合并读档一次）：Gameplay 与界面两个环境都能读到总督点，数值一致。`GetGovernorPoints()` 是累计获得数（获得一点 16→17，花费不变），`GetGovernorPointsSpent()` 是已花费数（任命、晋升各 +1）。`GovernorPointsChanged` 在获得时触发、增量 1，任命／晋升与读档时不触发；读档前后数值不变。因此 B566 的全国容量直接读 `GetGovernorPoints()`，以每回合开始与 `GovernorPointsChanged` 为重算时机；总督任命与花费不影响容量。细节见[引擎资料库](../Reports/Technical/Native_Engine_Observations.md#governor-points)。探针在 B566 中随总督门槛一并撤除。

已结束的工作线：易主收回诊断与修复（B558–B564，S1192–S1207），全文见下方 S1200–S1206 链接。

[S1200–S1206 全文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/f687349d2be5edf555a34098eb895bfc9dfd4854/Specialization/Status/Specialization_P0_Status.md) · [S1142–S1199 全文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/4e592a8593c3b9938de99b805f9c5d327a12f2b0/Specialization/Status/Specialization_P0_Status.md) · [更早全文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Status/Specialization_P0_Status.md)
