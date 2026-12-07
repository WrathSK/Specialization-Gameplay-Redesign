# Specialization P0 Status

Document Owner: Codex
Status Revision: S1206
Implementation Build: develop B564.591 / modinfo591. Installed temporary B563.590 / modinfo590. Stable B528.555 / modinfo555.
Architecture Revision Reviewed: A0192
Design Revision Reviewed: D0072
Latest Accepted Design Revision: D0072
Design Sync State: D0069_D0070_D0072_SYNCED_LOCAL
Work State: MANAGEMENT_CAPACITY_LAYOUT_PREVIEW

## CURRENT AUTHORITATIVE STATE

| Area | Current state |
|---|---|
| Source and installation | Develop B564.591 / modinfo591：B557.584 [科研网络](../Design/Research.md)（含 B556.583 平衡、住房与商路方向）＋ B558.585 [城市易主情形补全](../Reports/Technical/City_Ownership_Case_Handling.md) ＋ B563 [NetworkBridge 退出修复](#city-ownership-return-diagnostics) ＋ B564 撤除 B559–B562 诊断改动。本机临时安装 B563.590（B564.591 未安装）；main 稳定包 B528.555。 |
| Recovery | 临时安装回执 `B563.590-6ef3f10-playtest.json` 绑定已核对的 B528.555 原包；每次换装先按上一回执还原。B489、B527 回退凭据见[稳定版部署记录](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/4e592a8593c3b9938de99b805f9c5d327a12f2b0/Specialization/Status/Specialization_P0_Status.md#b528555-stable-playtest-package-deployed--s1123)。 |
| Validation | 易主：同回合与隔回合夷平后原址重建 `USER_GAME_TEST_PASS`；多次易主后收回 B563 `USER_GAME_TEST_PASS`（[下方](#city-ownership-return-diagnostics)）。B557.584（含 B556.583）合并短测 `USER_GAME_TEST_PASS`（[S1191](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/4e592a8593c3b9938de99b805f9c5d327a12f2b0/Specialization/Status/Specialization_P0_Status.md#b556b557-combined-native-smoke--s1191)）。洞见突破第一批 `USER_GAME_TEST_PASS`（[S1179](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/4e592a8593c3b9938de99b805f9c5d327a12f2b0/Specialization/Status/Specialization_P0_Status.md#insight-breakthrough-batch-1-native-smoke--s1179)）。容量窗口外观冻结于 B545，发布前打磨；考察团归档沿用[本地证据边界](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/4e592a8593c3b9938de99b805f9c5d327a12f2b0/Specialization/Status/Specialization_P0_Status.md#expedition-archive-city-choice--s1138)。其余待实机项见 [Playtest Backlog](Playtest_Backlog.md)。 |
| Next action | 安装 B564.591；无专项实机测试，Owner 正常游戏即可。安装记录后本工作线结束，滚动记录移出 Status。 |

Use [Authority](../Workflow/Authority.json) for the active task and version pointers and the [resumption guide](../Workflow/README.md#action-scoped-reading-and-interruption-recovery) when picking up after a pause.

2026-11-05 Owner明确授权按现行统一计划持续推进，普通片段完成后不再逐片请求授权；遇到规定的外部审计检查点、新的玩法／核心职责／保存或不可逆操作取舍、无法安全解决的问题或现有明确门禁时停止并报告。每片保留定域调查、Runtime Impact Contract、本地验证、独立commit/push develop和当前状态记录。此授权不自动部署、不晋升main、不启动游戏，也不把本地结果当实机通过。

## Recent checkpoints

维护约定（Owner 2026-12-07）：CURRENT 只写当前事实，覆盖而不叠加；每条进行中的工作线只保留一条滚动记录，安装并入其中；工作线结束后记录退出本文件，从下方 Git 链接取回。

### City ownership return diagnostics

滚动记录，最近修订 S1206。B558.585 实施内容见[易主处理报告](../Reports/Technical/City_Ownership_Case_Handling.md)（[中文](../Reports/Technical/City_Ownership_Case_Handling_zh.md)）与[原记录](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/4e592a8593c3b9938de99b805f9c5d327a12f2b0/Specialization/Status/Specialization_P0_Status.md#city-ownership-case-handling--s1190)。

**实机结果**（采集会话均在 `local/diagnostics/B205/`）：

| 构建 | 会话 | 结果 |
|---|---|---|
| B558.585 | `session-20261207T062113Z-c6b1ac` | 同回合夷平并原址重建 PASS。多次易主（玩家→甲→自由城市→乙，长时间持有）收回被拒 `RETURN_WITHDRAWAL_UNCONFIRMED`；探针未记下易主事件。 |
| B559.586 | `session-20261207T183222Z-5b69b0` | 探针正常（11 个监听，回合激活开门）。玩家→德国（赠送）→自由城市（忠诚）→日本（忠诚）→玩家（攻占）：两次转手接受；31 个退出完成 30 个，NetworkBridge 每跳失败 3 次后停止，收回被拒 `30of31|NetworkBridge:3`。名古屋攻占夷平后隔回合原址重建 PASS。 |
| B560.587 | `session-20261207T191654Z-acf81a` | 读日本持有期自动存档：错误在 NetworkBridge `prune`（`NetworkBridge.lua:1110` 重新抛出），提交前失败；正文被原生位置链挤出 100 字。 |
| B562.589 | `session-20261207T200817Z-3daacd` | 完整报错：`bad argument #2 to 'assert' (string expected, got boolean)`，位于 `NetworkBridge.lua:1110` 的 `assert(ok,err)`。 |
| B563.590 | `session-20261207T201836Z-07456e` | **PASS**：读日本持有期自动存档，第 39 回合攻占 (29,20) 旧金山，当场恢复工业专业身份（Owner 目睹）；日志 `INDUSTRY_TEMPLATES_COMMITTED readStatus=FROM_IDENTITY`，无退出失败。另有一条新城登记层 `ADMISSION ACQUISITION_TRANSFER_TYPE_UNCONFIRMED`（见下）。 |
| B561.588 | `session-20261207T195532Z-0dd8d4` | 位置链：`NB1110←CPS1343←CPS1324←CPS1621／1317`（事件处理与回合重试两条路径）；正文只剩 `in function 'd.Handle'`／`'traditionTick'`，无原因。玩家网络 5 城不含 (29,20)，按代码 `prune` 应无改动直接返回。 |

本地：用真实 NetworkBridge 与已证实商路模拟丢城，该退出成功（`LOCAL_SIMULATION_PASS`），原生差异未知。

**诊断改动**（均不改玩法与存档形状，旧存档可用）：B559 探针在首次回合激活时开门并记录挂接；失败记录写明未完成的退出与尝试次数。B560 去目录路径并输出无代码报错原文。B561 失败原文内存保留 1000 字，探针拆分位置链与正文。B562 业务端不再改写失败原文；探针只去掉固定的 Mod 目录前缀，不做解析，整段输出 `failureText`（记录器为此字段放宽到 1000 字，其它字段仍 100 字）。验证：定向测试 `test_city_ownership_cases`（B562 时 18/18，B560／B561 两项合并为一项）与记录器 `test_b399_queue_boundaries` 29/29。B559–B560 曾按 L3 习惯跑全量 499 模块，不符合 W0004 对诊断批次的 L1 要求；之后只跑定向测试，以实机为准。

**根因**（B562 确认）：丢城期间玩家商路网络重新取样，该城已不在网络输入中，`prune` 返回 `false`（无事可做）；`pcall` 得到 `ok=true, err=false`，`assert(true,false)` 在原生 Lua 中因第二参数不是字符串而报错（标准 Lua 5.1 只在断言失败时检查，所以本地通过）。退出因此永远无法完成。B560 的去路径写法确实会删掉前置的报错正文，B562 已撤销。全库 64 处第二参数非字面字符串的 `assert` 逐一核对，只有此处会在通过时传入布尔值。

**B563.590 修复**（Owner 批准“批准 B563”）：该行改为只在 `pcall` 失败时重新抛出错误；`prune` 返回 `false` 即视为退出完成。回归测试 `test_network_city_registration.NativeAssert` 在测试中模拟原生严格 assert，丢一座已不在网络输入中的城：修复前复现同一报错，修复后退出 `WITHDRAWN`。相关测试：网络登记 11/11、易主 18/18、科研网络 18/18（`LOCAL_SIMULATION_PASS`）。旧存档可用。S1204 已安装（先按 B562 回执还原 B528.555 原包，再装 `6ef3f10a`，313/313 一致，回执 `B563.590-6ef3f10-playtest.json`）。

**附带观察**（不影响本次收回）：原生攻占的事件顺序为 `CityBuilt→CityConquered→CityAddedToMap→CityInitialized→CityTransfered`。新城登记路径在 `CityTransfered` 时没有看到攻占证据，记下 `ACQUISITION_TRANSFER_TYPE_UNCONFIRMED`。该城已有历史，本来就不走新城登记，所以无害。B558、B559 在同类时刻也出现过。攻占他国从未登记的城能否正确登记，原生尚未验证，并入 [Playtest Backlog](Playtest_Backlog.md) 的“Incoming acquisition”。

**B564.591 撤除诊断**（Owner 批准“批准 B564（方案甲）”）：撤除 B559–B562 加入的 `GATE_OPEN`／`HOOKS` 记录、退出失败记录与未完成退出明细、失败原文 1000 字保留及 `failureText` 输出、记录器的 `failureText` 1000 字例外；失败原因回到 180 字内存、只输出原因代码。保留 B559 探针开门修复（首次回合激活也开门）与 B563 修复及其回归测试。删除两项诊断测试，开门测试改为只验证开门。定向测试：易主 16/16、网络登记 11/11、记录器 29/29（L1，`LOCAL_SIMULATION_PASS`）。只改诊断，旧存档可用。

**Owner 决定**：收回被拒后记录保持 `HELD_TRANSFER`，不隔离、不自动恢复（2026-12-07）。

[S1142–S1199 全文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/4e592a8593c3b9938de99b805f9c5d327a12f2b0/Specialization/Status/Specialization_P0_Status.md) · [更早全文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Status/Specialization_P0_Status.md)
