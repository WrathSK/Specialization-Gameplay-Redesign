# Specialization P0 Status

Document Owner: Codex
Status Revision: S1199
Implementation Build: develop B561.588 / modinfo588. Installed temporary B561.588 / modinfo588. Stable B528.555 / modinfo555.
Architecture Revision Reviewed: A0192
Design Revision Reviewed: D0072
Latest Accepted Design Revision: D0072
Design Sync State: D0069_D0070_D0072_SYNCED_LOCAL
Work State: MANAGEMENT_CAPACITY_LAYOUT_PREVIEW

## CURRENT AUTHORITATIVE STATE

| Area | Current state |
|---|---|
| Source and installation | Develop B561.588 / modinfo588 [报错位置链拆分](#error-position-chain-split--s1198)，基于 B560.587 [退出报错原文诊断](#exit-error-text-diagnostics--s1196)，基于 B559.586 [易主诊断批次](#ownership-diagnostics-batch--s1194)，基于 B558.585 [城市易主情形补全](#city-ownership-case-handling--s1190)，基于 B557.584 [科研网络批次](#research-network-batch--s1188)，含 [B556.583 平衡、住房与商路方向](#balance-housing-and-route-direction-batch--s1187)（洞见突破见 [S1181](#insight-breakthrough-batch-2-automatic-breakthrough--s1181)）。本机已[临时安装 B561.588](#error-position-chain-split-installed--s1199)；main 稳定包是 B528.555。 |
| Recovery | 本次临时安装回执绑定了已核对的 B528.555 原包。更早的 B489、B527 回退凭据见[稳定版部署记录](#b528555-stable-playtest-package-deployed--s1123)。 |
| Validation | B560.587 复测（[S1198](#error-position-chain-split--s1198)）：NetworkBridge 退出在 `prune` 内的运行时错误，报错正文被调用位置链挤出 100 字上限。B559.586 易主复测（[S1196](#exit-error-text-diagnostics--s1196)）：多次易主收回仍失败，定位到 NetworkBridge 退出每跳 3 次运行时失败（报错原文未输出）；攻占后夷平、隔回合原址重建通过。B558.585 易主实机短测（[S1193](#b558-ownership-native-smoke--s1193)）：同回合夷平并原址重建、确立商业专业通过；多次易主后收回失败（`RETURN_WITHDRAWAL_UNCONFIRMED`，未完成的退出模块未知），探针未记下易主事件；隔回合原址重建未测。B557.584（含 B556.583）合并实机短测通过（[S1191](#b556b557-combined-native-smoke--s1191)）：连续突破通知、二级住房、科研基础设施、科研指导、学术协作、商业化、资本投资、发展投资，采集日志无 `[SPC][ERR]`。B554.581 洞见突破第一批实机短测通过（[S1179](#insight-breakthrough-batch-1-native-smoke--s1179)）：大科学家激活得手稿、单份手稿只容一城开工、一回合后已准备、读档保持，采集日志无 `[SPC][ERR]`。B553 城市名修正随本次人工检查通过。容量窗口徽章与标题仍待复验；考察团归档沿用[先前的证据边界](#expedition-archive-city-choice--s1138)。 |
| Next action | B561.588 已临时安装。Owner 读同一自动存档（日本持有 (29,20)），结束一回合，日志写出位置链与报错正文（`USER_GAME_TEST_REQUIRED`；旧存档可用）；据此提出修复方案。卡住的 `HELD_TRANSFER` 记录按 Owner 决定保持 fail-fast。 |

Use [Authority](../Workflow/Authority.json) for the active task and version pointers and the [resumption guide](../Workflow/README.md#action-scoped-reading-and-interruption-recovery) when picking up after a pause.

2026-11-05 Owner明确授权按现行统一计划持续推进，普通片段完成后不再逐片请求授权；遇到规定的外部审计检查点、新的玩法／核心职责／保存或不可逆操作取舍、无法安全解决的问题或现有明确门禁时停止并报告。每片保留定域调查、Runtime Impact Contract、本地验证、独立commit/push develop和当前状态记录。此授权不自动部署、不晋升main、不启动游戏，也不把本地结果当实机通过。

## Recent checkpoints

### Error position chain split installed — S1199

B561.588 / modinfo588 temporary, 313/313 MATCH at 652ff8d28c609dd33a031b336693d24f837d96cfe38a25e0ae74ee17090d936b. Receipt B561.588-797b1d8-playtest.json DEVELOP_ACTIVE. Stable B528.555 backup verified. 安装源码 797b1d8bc59895d43b0dc1241ee6ad3dddf340dd。按 B560 回执先还原 B528.555 原包（哈希与回执一致，移除 16 个 develop 文件），再安装 B561.588；包文件 313 个，稳定包中 13 个 develop 已删除的旧文件按与 B557–B560 相同的清单显式移除，事务标记已清除，`deploy.py` 核对 identical。实机复测待 Owner（`USER_GAME_TEST_REQUIRED`，旧存档可用）。

### Error position chain split — S1198

**B560 实机复测**：Owner 2026-12-07 读日本持有 (29,20) 的自动存档，采集会话 `local/diagnostics/B205/session-20261207T191654Z-acf81a`（T36–T39，全部 P0-B-560.587）。NetworkBridge 退出失败 6 次（T37 读档时连续 3 次，之后 T37–T39 各 1 次），`failureText` 均为 `NetworkBridge.lua:1110:CityProgressionStore.lua:1343:CityProgressionStore.lua:1324:CityProgressionSt…`。原生报错在正文前带调用位置链（由内到外：NetworkBridge 1110 重新抛出 `prune` 的错误 ← Store 1343 调用退出 ← Store 1324 退出重试），正文被截掉。网络输入版本保持 1，说明错误发生在提交前。

**B561.588**（Owner 批准“批准 B561”，只改诊断，不改玩法）：

- 失败原因的内存保留上限 180 → 1000 字（不进存档）。
- 原因不含代码时，探针把开头的 `文件.lua:行号:` 链压缩为 `NB1110|CPS1343|…`（文件名取大写字母），以 `failureSite`／`failureSiteMore` 各 100 字输出；`failureText` 只输出链后的正文。B205 记录器新增两个字段。

本地验证（`LOCAL_SIMULATION_PASS`）：`test_city_ownership_cases` 19/19（新增原生位置链 1 项）。按 Owner 指示，探针批次只跑定向测试，不跑全量；以实机一跑为准。旧存档可用。

### Exit error text diagnostics installed — S1197

B560.587 / modinfo587 temporary, 313/313 MATCH at 4fb901af69b427cfa21f5defa2a4926fcc4f5a282e77ae11ba77550e9f7493b7. Receipt B560.587-78717e6-playtest.json DEVELOP_ACTIVE. Stable B528.555 backup verified. 安装源码 78717e646c1dcdd1466905220b193718a5b33d5d。按 B559 回执先还原 B528.555 原包（哈希与回执一致，移除 16 个 develop 文件），再安装 B560.587；包文件 313 个，稳定包中 13 个 develop 已删除的旧文件按与 B557–B559 相同的清单显式移除，事务标记已清除，`deploy.py` 核对 identical。诊断实机复测待 Owner（`USER_GAME_TEST_REQUIRED`，旧存档可用）。

### Exit error text diagnostics — S1196

**B559 实机复测**：Owner 2026-12-07 在已安装的 B559.586 上测试，采集会话 `local/diagnostics/B205/session-20261207T183222Z-5b69b0`（T20–T41，无读档信号；全部记录为 P0-B-559.586），无 `[SPC][ERR]`。

- 探针门禁由 `TURN_ACTIVATED` 打开，挂接 11 个、无缺失；记下 57 条易主事件与 12 条失败（`LOAD_SCREEN_CLOSE` 仍未出现）。
- 多次易主（Owner 工业城赠予德国 → 忠诚转为自由城市 T28 → 忠诚转为日本 T37 → Owner T39 攻占）：`USER_GAME_TEST_FAIL`。两次转手（原因值 -738490196，均带 `CulturalIdentityCityConverted`）被接受。31 个退出中 30 个完成，NetworkBridge 每一跳都失败 3 次（T20–22、T28–30、T37–39，`EXIT … NetworkBridge:1..3`），之后不再尝试；T39 收回 `RETURN_WITHDRAWAL_UNCONFIRMED 30of31|NetworkBridge:3`，随之 `ADMISSION ACQUISITION_TRANSFER_TYPE_UNCONFIRMED` 与 `DESTROY DESTROY_SUCCESSOR_TRANSFERRED`。失败原因不含代码（探针记为 `UNPARSED`），即运行时报错，原文未输出。
- 名古屋 (26,22)：T40 攻占（原因值 -1173539618，有 `CityConquered`）并夷平，T41 原址建城，得工业专业与一次潜力投资，无拒绝记录：`USER_GAME_TEST_PASS`（隔回合原址重建）。
- 本地用真实 NetworkBridge 和已证实的商路网络模拟丢城，该退出成功（`LOCAL_SIMULATION_PASS`）；每次重试都在提交改动之前失败，代码上有多个候选，不能静态确定。
- B558 时 T21 (58,25) 的同样三条失败，Owner 未识别为另一座城；不单独追查。

**Owner 决定**（2026-12-07）：收回被拒后的 `HELD_TRANSFER` 记录保持卡住，不做隔离或自动恢复，让问题暴露。

**B560.587**（Owner 批准“批准 B560”，只改诊断，不改玩法）：

- 失败记录的原因文本去掉目录路径（`[string "…/X.lua"]` 与开头的 `…/X.lua:行号:`），保留 `文件:行号: 报错`，仍限 180 字。
- 原因不含代码时，探针另以 `failureText` 输出原文（不允许的字符换成 `_`，限 100 字）；B205 记录器新增该字段。

本地验证（`LOCAL_SIMULATION_PASS`）：`test_city_ownership_cases` 18/18（新增运行时报错原文 1 项）；全量 499 个模块与 B559.586 基线比较无新增失败（只有本文件测试数 17→18）；CurrentGameplay 42/42。旧存档可用。

### Ownership diagnostics installed — S1195

B559.586 / modinfo586 temporary, 313/313 MATCH at f2bb55e7fca5afa97dc25470ef833efdd2f9be3431392afe8021e5b4200c7c76. Receipt B559.586-9cbd623-playtest.json DEVELOP_ACTIVE. Stable B528.555 backup verified. 安装源码 9cbd62362a841822839813a568fb48a6762ea5cd。按 B558 回执先还原 B528.555 原包（哈希与回执一致，移除 16 个 develop 文件），再安装 B559.586；包文件 313 个，稳定包中 13 个 develop 已删除的旧文件按与 B557／B558 相同的清单显式移除，事务标记已清除，`deploy.py` 核对 identical。诊断实机复测待 Owner（`USER_GAME_TEST_REQUIRED`，旧存档可用）。

### Ownership diagnostics batch — S1194

B559.586 / modinfo586 按 Owner 2026-12-07 批准（“批准诊断批次”）只加诊断，不改玩法：

- 探针门禁：B558 实机中探针只记下失败、没有任何易主事件，推测是它的读档完成监听没有生效（同样晚注册的 PlaytestBoundary `LOAD_CLOSE` 点也从未出现，但未证实）。现在第一次回合激活也会打开门禁，并记录 `OWNERSHIP_PROBE GATE_OPEN`（来源 `LOAD_SCREEN_CLOSE` 或 `TURN_ACTIVATED`）；启动时记录 `OWNERSHIP_PROBE HOOKS`（挂接数，缺失事件名）。
- 退出留证：失败记录新增可选 `detail`。收回因 `RETURN_WITHDRAWAL_UNCONFIRMED` 被拒时写“已完成of总数|模块:尝试次数…”（只列未完成的；尝试 0 表示从未执行）。每次退出失败另写一行 `EXIT`（原因码，模块:尝试次数；运行时失败为 `RUNTIME`）。探针以 `failureDetail` 输出；B205 记录器新增该字段。
- 用全部约 30 个真实退出模块在本地重现多次易主不可行（无同时载入全部模块的夹具，失败可能取决于原生建筑移除），由实机证据定位。

本地验证（`LOCAL_SIMULATION_PASS`）：`test_city_ownership_cases` 17/17（新增门禁与退出留证 2 项）；全量 499 个模块与 B558.585 基线比较无新增失败（只有本文件测试数 15→17）；CurrentGameplay 42/42。旧存档可用（只新增内存与日志字段）。

### B558 ownership native smoke — S1193

Owner 2026-12-07 在已安装的 B558.585 上测试，采集会话 `local/diagnostics/B205/session-20261207T062113Z-c6b1ac`（T20–T40，一次读档，全部记录为 P0-B-558.585），`error_prints: 0`。

- 攻占他人所建城市后立即夷平、同回合原址建城并确立商业专业：`USER_GAME_TEST_PASS`。隔回合原址重建未测。
- 多次易主（Owner 建城赠予 A；忠诚丧失成自由城市；B 的压力转入 B；Owner 宣战收回，各持有者约 8–10 回合，B 约 2 回合）：`USER_GAME_TEST_FAIL`，收回前确立的工业专业未恢复，无认领项目。T38 (29,20) 记录 `ADMISSION ACQUISITION_TRANSFER_TYPE_UNCONFIRMED`、`RETURN RETURN_WITHDRAWAL_UNCONFIRMED`、`DESTROY DESTROY_SUCCESSOR_TRANSFERRED`。按代码，收回检查走到退出确认，说明两次转手已被接受；转手保留已完成的退出，因此有某个退出模块在长时间持有中一直未完成，具体模块未记录。被拒后记录停在 `HELD_TRANSFER`，城市在原玩家手中不再重试，同一城又按新取得登记失败。
- T21 (58,25) 出现同样三条，对应城市经历待 Owner 确认。
- 探针只记下 6 条失败，没有任何易主事件（记录序号连续，无丢失）。

### City ownership batch installed — S1192

B558.585 / modinfo585 temporary, 313/313 MATCH at 9f11f4b202be14354a9a4e3ca728dd2519ba5c2805e02dbacf78e9f48105c740. Receipt B558.585-3bfc517-playtest.json DEVELOP_ACTIVE. Stable B528.555 backup verified. 安装源码 3bfc51739b0d6cd9bf06cbbb5acfc9a2da5866eb（运行包与 85d26c43 相同）。按 B557 回执先还原 B528.555 原包（哈希与回执一致，移除 15 个 develop 文件），再安装 B558.585；包文件 313 个，稳定包中 13 个 develop 已删除的旧文件按与 B557 相同的清单显式移除，事务标记已清除。易主实机短测待 Owner（`USER_GAME_TEST_REQUIRED`，需要新开局）。

### B556/B557 combined native smoke — S1191

Owner 2026-12-06 在已安装的 B557.584 上完成合并短测，人工检查全部正确（`USER_GAME_TEST_PASS`，限下列范围）：连续突破通知、二级住房（逐建筑）、科研基础设施（4＋D）、科研指导、学术协作、商业化（时代项）、资本投资（新报价）、发展投资（任意方向商路签约）。采集会话 `local/diagnostics/B205/session-20261207T053411Z-4f72ef`（T9–T20，全部记录为 P0-B-557.584），`error_prints: 0`：

- T10 两座城各记一次 `RESEARCH_BREAKTHROUGH`，均为 `writeStatus=NOTIFIED`，连续突破第二条通知已出现（S1185 推断的修正得到原生确认）。
- T20 `DEVELOPMENT_SIGNED`（学院领域，本金 270，`actualDelta=-270`），资本投资报价 `READY／canSign`。
- 文化大人物点数两次 `GPP_FAILED`（`FOUNDATION_EVIDENCE_PENDING`）均在同回合随即 `GPP_APPLIED`；该瞬时状态在 11-07 起的多次会话已出现，非本批引入。`READINESS_NOT_READY`（TPR|DP）同样为既有现象。
- 内存与此前会话同量级（进程增量约 585 MB，Gameplay 堆 307→393 MiB），未作内存结论。

### City ownership case handling — S1190

B558.585 按 Owner 2026-12-05 决定（方案 3、4 驳回，继续 fail-fast；方案 1、2 批准；夷平按“同回合有无 CityTransfered”区分；“先这样实施吧”）补全城市易主未处理情形。完整情形表见[报告](../Reports/Technical/City_Ownership_Case_Handling.md)（[中文阅读版](../Reports/Technical/City_Ownership_Case_Handling_zh.md)）。

- 多次易主后收回：外国之间转手时，若同回合 Removed→Added→Initialized 链完整、转移类型可确认、`GetOriginalOwner()` 与记录建城者一致，则把 `loss.target` 移到新持有者，旧终点记入 `loss.hops`；已完成的退出保持完成，未完成的对新终点重试。之后由原玩家收回按原有规则恢复。
- 夷平与重建：城市移除后，在回合开始、读档完成或测试玩家在该格建城时结算。地块已无城市 → `DESTROYED`（`REMOVED+EMPTY_SITE`）；同格有新建城（未经转移、建城者即主人）→ `DESTROYED`（`REMOVED+FOUNDED_SUCCESSOR`）。新城按普通建城另行登记，旧记录释放位置。经转移到达的城市、读档后才看到的继任城等仍 fail-fast 并给出原因。
- 取得城市时记录原生建城者（`acquisition.founder`）。
- 失败留证：每次拒绝写入共享失败记录（CHAIN／RETURN／HOP／DESTROY／ADMISSION，最多 32 行）。独立探针 `OwnershipDiagnostics.lua` 把易主事件（参数、地块城市、建城者、`Plot:IsCity()`）与失败原因写入采集日志；删除探针不改变业务。失败记录不读取回合时钟，以免改变既有时序门禁。

存档新增字段均为可选（`loss.hops`、`loss.removed`、`acquisition.founder`、`destroyed`、阶段 `DESTROYED`），旧存档可用；但 B558 之前取得的城市没有建城者记录，其多次易主会以 `HOP_FOUNDER_UNKNOWN` 失败，因此易主短测需要新开局。

验证 `LOCAL_SIMULATION_PASS`：新增 `test_city_ownership_cases`（15 项）与 `test_b557_research_network.OwnershipChange`（3 项）；全量 499 模块与 B557.584 基线比较无新增失败；CurrentGameplay 42/42。旧测试夹具补 `GetOriginalOwner`／`Map.GetPlot`，来源归因测试剥离新增 `founder` 字段，启动顺序测试追加探针。未安装。原生事件顺序待实机（`USER_GAME_TEST_REQUIRED`，新开局一次）：玩家→A→B→玩家多次易主收回；攻占后立即夷平；同回合与隔回合在原址重建。

### Research network batch installed — S1189

B557.584 / modinfo584 temporary, 312/312 MATCH at fc2a333e0efa9d3d91d05de3dc9afafaa4363878878e5da5d6f0239e67d444b9. Receipt B557.584-60e573c-playtest.json DEVELOP_ACTIVE. Stable B528.555 backup verified. 安装源码 60e573cf5d994fbeac57b689704ea403401d05e1。先按 B555 回执还原 B528.555 原包，再安装 B557（包含 B556.583）；包文件 312 个，稳定包中 13 个 develop 已删除的旧文件按清单显式移除，事务标记已清除。合并实机短测待 Owner（`USER_GAME_TEST_REQUIRED`）。

### Research network batch — S1188

B557.584 按已批准计划（“批准，按推荐”）实现 D0069／D0072 科研网络：

- 科研基础设施：每名工作科研专家 `4＋D` 基础科技（原 `D`），载体仍为 4 位（最大 4＋10＝14）。
- 科研指导（取代学术主持，内部名 ResearchChair）：本城接收的科研网络来源中最高 ACTIVE 记为 L；学院中每座合格普通建筑若 Tier≤L 得 +Tier 基础科技。不再读取工人数或 D。来源城 ACTIVE／身份变化时，同时重算其接收城（按上次已配置来源与当前网络），不做全玩家扫描。网络待确认时保留上次配置；但本城学院已确认缺失、未完成或被掠夺时照常撤回。
- 学术协作（新，内部名 ResearchExchange）：每个 ACTIVE 四级科研来源城获得 `floor(0.5×ΣD)` 基础大科学家点数，ΣD 为当前接收它网络的其他城市学院 D 之和；10 个二进制载体。原生基础点数只支持整数，半点向下取整。接收城不扣减。
- 网络桥新增科研批量读取（接收关系、来源 ACTIVE、角色待确认城市）；面板按钮改为“科研网络”，说明合并显示两项。四级、一级帮助文本与二级住房（逐建筑）文本同步。

验证 `LOCAL_SIMULATION_PASS`：新增 `test_b557_research_network`（15 项：指导表 +1/+3/+6/+10、协作表与取整、载体 SQL、4＋D 表、网络桥批量、来源→接收城重算）；全量 497 模块与 B556 基线比较无新增失败；CurrentGameplay 42/42。旧测试中按工人数计算学术主持的期望改为 Tier 规则；冻结基线回放套用已接受的 4＋D 差异，学术主持已整体替换，退出冻结对照。存档形状不变（只新增载体），旧存档可用。

### Balance, housing and route direction batch — S1187

Owner 2026-12-05 批准合并实施计划（“批准，按推荐”），分 B556.583 与 B557.584 两批。B556.583 源码：

- 二级住房按 D0069 逐座计算：本专业区域 1 ＋ 每座合格普通建筑各 1（同 Tier 分别计算），载体 8→16 个（每个 +1 住房）。
- 学以致用 K＝1（原 0.5）。
- 商业化每领域 `Floor((5×E＋0.05×D×X)×M)`，E＝玩家当前时代＋1（远古＝1），说明行显示时代项。
- 资本投资新报价 `r＝(0.25＋0.01×D×S)×C`；已签合同按签约值结算。
- 发展投资签约改为来源城与目标城之间任意方向的直接国内商路（D0072）。
- 洞见突破通知带城市坐标发送，修正连续突破第二条不出现（S1185 推断，`USER_GAME_TEST_REQUIRED`）。

验证 `LOCAL_SIMULATION_PASS`：新增 `test_b556_balance` 覆盖上述公式；全量 496 模块与 HEAD 基线比较，462 相同，其余 34 个仅为 `test_refactor_s7e` 的“Mod/Data 无未提交差异”检查（提交后消除）；CurrentGameplay 42/42。旧测试中硬编码商业金币的夹具把时代固定为 E＝0 以隔离新加项，冻结基线回放套用已接受的 K、利率与时代参数差异，其余逐行比较不变。存档形状不变，旧存档可用；未安装，B555.582 仍为本机临时包。

### Research network and route direction design accepted — S1186

Owner 2026-12-05 以设计交接确定 D0072（[接受记录](../Design/Design_ChangeLog.md#accepted-d0072--2026-12-05)）：科研网络改为科研指导与学术协作（均为工作名），取代 RES-005 隔离的鼓舞网络；发展投资签约改为任意方向直接国内商路；新增商路方向三类用途原则 NET-006；港口四项与外交任务两项加方向复核标记。Research、Commerce、Harbor 内容更新为 D0072。仅文档，运行包不变；Owner 要求与 D0069／D0070 合并为一个实施计划审核。

### Shared reference alignment and notification follow-up — S1185

Owner 2026-12-05 批准 D0069、D0070、D0071，并要求按 D0071 修正共同合同引用（[接受记录](../Design/Design_ChangeLog.md#accepted-d0071--2026-12-05)）：科研、工业、文化、商业、军事、港口现行内容的 `shared_contract_ref` 统一指向 Shared D0069，军事、港口住房直接引用 `lv2_housing`，玩法不变。实施计划待 Owner 审核，批准设计不等于开始实施。

Owner 补充：连续突破时右键关掉第一条通知后没有第二条，即第二条不是叠放，S1184 的叠放判断不成立。原生面板代码仍按类型合并（`STATIC_CONFIRMED`），但两条都发送时第二条未出现。官方脚本给城市类通知都带 X／Y 坐标（如黑死病剧本 `SendNotification(pid, type, msg, sum, x, y)`），本 Mod 只传类型与文字、无坐标；推测引擎把同类型、同（无）位置的第二条视为重复而丢弃。修正方向：按城市坐标发送，并入下一实施批次，实机确认（`USER_GAME_TEST_REQUIRED`）。

### Insight Breakthrough batch 2 Owner smoke — S1184

Owner 2026-12-05 在 B555.582 旧存档上短测（collector `session-20261205T183125Z-249029`）：

- `USER_GAME_TEST_PASS`：取消研究手稿项目后手稿可再用；一份手稿两座城、一座已占用时使用大科学家后第二座城出现项目并可研究；砌砖触发后接连完成建造与马镫；前置已完成但尤里卡未触发、尤里卡已触发但其它前置未完成都不触发；突破后城市回到可准备状态，已准备时不能再开研究手稿项目；单次突破通知正常；科技立即完成，不等其它时机。
- 连续突破 Owner 只看到第一条通知。日志第 10 回合两次 `RESEARCH_BREAKTHROUGH` 均为 `writeStatus=NOTIFIED`（科技 17 与 23，两座城），即两次都已发送。原生 `NotificationPanel.lua` 按通知类型合并为一个图标，数量≥2 时显示数字角标并点击轮换（`STATIC_CONFIRMED`）；因此判断第二条被叠放而非丢失，待 Owner 下次查看角标确认（`USER_GAME_TEST_REQUIRED`），不改代码。
- Owner 确认商业化 E 取玩家自己的当前时代，与 D0070 现行文字一致，无需修订。

### Commerce balance and housing for all specializations design accepted — S1183

Owner 2026-12-05 以设计交接确定商业平衡调整，并决定所有专业按新的二级住房规则处理，记为 D0070（[接受记录](../Design/Design_ChangeLog.md#accepted-d0070--2026-12-05)）：

- 商业化每个合法开启领域 `Floor((5×E＋0.05×D×X)×M)`，E 为玩家当前时代序号（远古＝1）。
- 资本投资 `r＝(0.25＋0.01×max(1,D)×max(1,S))×C`，同时用于稳健与风险两种模式。两项均为初测平衡值。
- 逐座二级住房扩展到军事行伍编制、港口船员编制（数值仍待平衡）与宗教圣地阅读页。Commerce、Military、Harbor 内容更新为 D0070。

仅文档：运行包仍是 B555.582 的旧商业公式与旧住房规则，未授权实施或部署。

### Insight Breakthrough batch 2 installed — S1182

B555.582 / modinfo582 temporary, 310/310 MATCH at 1c1e5ffb9a1e16fbbf743ce441921c77b32379335855d10f2dc6bcdab1cbbebc. Receipt B555.582-5fc8707-playtest.json DEVELOP_ACTIVE. Stable B528.555 backup verified. 安装源码 5fc8707ca4b0c8c78c30cc3390d76ad42418bebd。先按 B554 回执还原 B528.555 原包，再安装 B555；包文件 310 个，事务标记已清除。实机短测待 Owner（`USER_GAME_TEST_REQUIRED`）。

### Insight Breakthrough batch 2: automatic breakthrough — S1181

Owner 2026-12-05 批准第二批计划及三个默认处理。B555.582 / modinfo582 实现[洞见突破](../Design/Research.md#洞见突破)的等待、自动完成、消耗顺序与通知（D0068，规则不变）。

- **触发**：测试玩家的 `ResearchCompleted`（忽略已取消）对完成的科技 A 检查直接后续 B：A 为直接前置、其它前置已完成、尤里卡已触发、B 未完成且 `CanResearch`。前置表开局一次建自 `TechnologyPrereqs`。
- **完成**：多项时按科技编号排序后 `Game.GetRandNum` 抽一项。先把最早（顺序号最小）的已准备城写为 `RMS_BREAKTHROUGH`，再 `SetResearchProgress(B, GetResearchCost(B))`。连续突破进队列逐个处理，不嵌套；一次完成最多一次突破。
- **保护**：同一 A 的重复事件忽略；B 设满后尚未原生完成期间不会被再次选中；两者均为内存表，不存档。确认失格的已准备城作废并跳过，资格暂不明的照常有效。设进度出错时准备不退还，错误进 `SafeCallbacks` 与日志。
- **通知**：本 Mod 自有 `NOTIFICATION_SPC_INSIGHT_BREAKTHROUGH`（MID，回合末消失），摘要“{城市}的准备完成了{科技}”，城市与科技名本地化。
- **日志**：沿用可删除的 `ResearchManuscriptDiagnostics` 轻接口，新增 `RESEARCH_BREAKTHROUGH_CHECK`、`RESEARCH_BREAKTHROUGH`（含 B 是否立即完成、通知结果）、`RESEARCH_BREAKTHROUGH_DUPLICATE`、`RESEARCH_BREAKTHROUGH_FAILED`。
- **存档**：形状不变，仅新增原因值 `RMS_BREAKTHROUGH`；旧存档可用。

本地证据（LOCAL_SIMULATION_PASS）：`test_research_manuscript` 18 项（新增 8 项：单候选、无候选／无准备、其它前置、随机择一、先准备先消耗与连锁、重复与已取消事件、确认失格跳过、模型消耗；去掉 B 待完成保护时对应测试失败）；CurrentGameplay 42/42，PASS_NO_NEW_ALARMS；496 个测试模块与 HEAD 对比无新增失败（只读引擎副本检查读工作区，提交后通过；`test_b244_capital_storage` 原有的随机错误数波动）。全套对比查出文本 SQL 少一个括号，已修正，并在本批测试里加入真实执行两份 SQL 的检查。实机待测（USER_GAME_TEST_REQUIRED）：设进度即完成的时机、事件次数、通知显示。

### Housing, Applied Research and Research IV design accepted — S1180

Owner 2026-12-05 以设计交接确定三项调整，记为 D0069（[接受记录](../Design/Design_ChangeLog.md#accepted-d0069--2026-12-05)）：

- 共同二级住房：区域本体+1，区域内每座合格普通建筑+1，同Tier多座分别计算，取消Tier去重；建筑资格与D不变。Shared、科研、工业、文化、商业内容同步为 D0069。
- 学以致用 K 由 0.5 上调至 1.0，其余计算不变。
- 科研四级合并科研基础设施与学术主持：每名工作专家 4＋D 基础科技，学院建筑不再因专家获得额外科技；沿用 RES_L4_INFRA，工作名“科研基础设施”，最终名称待定；RES_L4_CHAIR 退役。

仅文档：运行包仍是 B554.581 的旧规则（Tier 存在性住房、K=0.5、两项分开的四级能力），Design 领先运行包，未授权实施或部署。洞见突破仍按 D0068，第二批实施不受影响。

### Insight Breakthrough batch 1 native smoke — S1179

Owner 2026-12-05 在 B554.581 上用旧存档完成短测，人工检查全部正常（`USER_GAME_TEST_PASS`，限下列范围）。采集会话 `local/diagnostics/B205/session-20261205T172540Z-44775a` 与读档后的 `session-20261205T173349Z-07b872`，`error_prints: 0`：

- T8 两座城达到研究 ACTIVE IV 后为 `RMS_NO_MANUSCRIPT`；一次大科学家激活记 `RESEARCH_MANUSCRIPT_EARNED`，两城转为 `AVAILABLE`。
- 一城开工后预留 1，另一城回到 `RMS_NO_MANUSCRIPT`；T9 该城经 `CALLING` 完成为 `RESEARCH_MANUSCRIPT_PREPARED`（completed=1），之后为 `RMS_ALREADY_PREPARED`。
- 读档后同城仍为 `RMS_ALREADY_PREPARED`，账本 earned=1/spent=1 保持。
- 旧存档（B553 前）直接加载可用，与代码检查一致。
- `READINESS_NOT_READY`（TPR|DP 为 UNKNOWN）在 11-18、12-02 的会话中已出现，非本批引入。

未覆盖：多次使用的大科学家逐次计数（本次只有一次激活）、失城/易主/降级丢失已准备、取消释放预留的实机路径；这些由本地模拟覆盖。

### Insight Breakthrough batch 1 installed — S1178

B554.581 / modinfo581 temporary, 310/310 MATCH at 3d04814cc65270d97983118ecf0dc40eef3c0d678a159f7b27ea39e339027c25. Receipt B554.581-58775bb-playtest.json DEVELOP_ACTIVE. Stable B528.555 backup verified. 安装源码 58775bb20400a27a67567828df06e844edc12bec。先按 B553 回执还原 B528.555 原包，再安装 B554；包文件 310 个，事务标记已清除。实机短测待 Owner（`USER_GAME_TEST_REQUIRED`）。

### Insight Breakthrough batch 1: manuscripts and preparation — S1177

Owner 2026-12-01 批准实施计划（含“探针与日志须与生产模块隔离、可直接删除”）。B554.581 / modinfo581 实现[洞见突破](../Design/Research.md#洞见突破)的准备部分；科技完成时的自动突破与通知留给第二批，本批不完成任何科技。

- **手稿**：测试玩家每次大科学家激活（`UnitGreatPersonActivated`，大科学家类别）记 +1。手稿账本是玩家级 Game 属性 `SPC_RESEARCH_MANUSCRIPTS_V1_<玩家>`，只记获得数与已花数。
- **研究手稿项目**：沿用工程研习的一回合项目框架（隐藏准入建筑、完整一回合、`FinishProgress`）。准入要求本城科研 ACTIVE 至少四级、尚未准备，且可预定手稿＞0；可预定＝获得数－已花数－正在进行项目的城市数。开始即预定，其他城的准入随之关闭；取消、改换生产或失去城市即释放。
- **结算**：先扣账本，再把本城写为“已准备”；已花数即准备顺序号（FIFO，供第二批按先后消耗）。
- **失效**：城市易主、身份退出由 Store 清除；ACTIVE 低于四级或失去科研身份时由本模块清除，不退还手稿。
- **显示**：科研四级机构说明加入洞见突破全文；能力下方显示本城是否已准备、手稿数与已预定数。
- **存储**：城市状态是 Store 新子记录 `manuscript`（隔离、易主取消、延迟恢复与校验码均按工程研习登记）。手稿账本的 Game 属性写入作为新的属性归属告警，已登记为审阅变更。
- **诊断**：`ResearchManuscriptDiagnostics.lua` 只经 `pcall` 调用，生产代码不读回；删除该文件与 modinfo 两处条目即可移除。记录沿用 B205 采集行，角色为 `RESEARCH_MANUSCRIPT`。

测试：新增 `test_research_manuscript.py`（10 项：获得、预定开关、FIFO、失效、读档、模型、诊断隔离、双语与显示槽位）。全量 495 个测试模块与 HEAD 逐项比较：除工作区未提交时 `git diff -- Mod/Data` 非空这一项外，没有新增失败。为新模块更新的历史固定断言：启动顺序链、Store 子记录数（九→十）、计时项目适配器数（三→四）、两个禁用 include 的界面夹具，以及容量预览中科研四级能力数（3→4，符合 D0068）。CurrentGameplay 42/42 `LOCAL_SIMULATION_PASS`（`local/refactor/CurrentGameplay-7dc08860912c44c9ba60fccfccef269f`，源码快照 `d188a201…`），无新告警；178 个 Lua 文件编译通过。

实机待 Owner（`USER_GAME_TEST_REQUIRED`）：激活大科学家后手稿数增加；单份手稿时一城开始项目，另一城准入关闭；一回合后本城显示已准备；存档读档后状态不变。一次激活给几份、宾根的希尔德加德两次激活各记一份，均待实机确认。

### Insight Breakthrough supplementary decisions — S1176

Owner 2026-12-01 补充：准备项目名“研究手稿”；开始时预定1份手稿，无可预定手稿不能开始；状态显示在本城科研机构的洞见突破下方（[科研规则](../Design/Research.md#洞见突破)）。沿用 D0068。Owner 决定先实现洞见突破；科研基础设施与学术主持的合并已决定、暂缓写入，存于[合并候选](../Design/Candidates/Research_IV_Consolidation_Candidate.md)。实施计划待 Owner 审核。

### Insight Breakthrough design accepted — S1175

Owner 2026-12-01 要求把洞见突破写入 Design，记为 D0068（[接受记录](../Design/Design_ChangeLog.md#accepted-d0068--2026-12-01)，[科研规则](../Design/Research.md#洞见突破)，[Research D0068](../Design/Content/Research_D0068.json)）。科研四级新增第四项能力：大科学家每次激活给1份手稿；ACTIVE四级科研城以一回合项目消耗手稿进入“已准备”；之后每次科技完成检查直接后续科技，满足条件自动完成一项并按先准备先消耗。规则逐条来自 Owner 本轮决定；技术可行性见[调查报告](../Reports/Technical/Investigations/Insight_Breakthrough/Feasibility_Report.md)。

仅文档：运行包不变，未授权实施。待定：准备项目名、多城共用最后一份手稿时的结算、手稿与已准备状态的显示位置；随机择一为暂定。B553.580 城市名修正按 Owner 决定随以后的实机测试一并查看。

### Report city names installed — S1174

B553.580 / modinfo580 temporary, 304/304 MATCH at 715deb5d2a08b4b037b7303f66eaffa009f75bead01a00889519b361d1551aa3. Receipt B553.580-7a3cde4-playtest.json DEVELOP_ACTIVE. Stable B528.555 backup verified. 安装源码 7a3cde4e6721fb0f1a9edfe1c7885f7e6011dc41。先按 B552 回执还原 B528.555 原包，再安装 B553；已退役开发版路径按既有清单移除，包文件仍为 304 个，事务标记已清除。实机短测待 Owner（`USER_GAME_TEST_REQUIRED`）。

### Report city names localized — S1173

Owner 2026-12-01 批准修正 S1172 短测发现的显示问题。B553.580 / modinfo580：时代对话报告标题和工业标准化报告的三处标题改为 `Locale.Lookup(c:GetName())`，城市名显示为本地化名称（如“华盛顿”），不再显示 `LOC_CITY_NAME_*` 原始键。玩法不变。

测试：新增 `test_report_city_names.py`（静态）；对话项目与工业标准化相关 12 个测试模块与 HEAD 逐项比较，失败项完全相同；CurrentGameplay 42/42 `LOCAL_SIMULATION_PASS`（`local/refactor/CurrentGameplay-94d02374520a4492a908ce502627813e`，源码快照 `c8ed3139…`）；174 个 Lua 文件编译通过，modinfo 解析通过。实机待 Owner（`USER_GAME_TEST_REQUIRED`）。

### Diagnostic display path native smoke — S1172

Owner 2026-12-01 在已安装的 B552.579 上完成短测：新开一局，进行到第 6 回合，存档读档一次；华盛顿先为非文化城，后经测试面板升到文化 ACTIVE 4 并放入两件巨作。FireTuner 采集会话 `local/diagnostics/B205/session-20261202T014538Z-6c9f57`，运行版本 `P0-B-552.579`；截图 5 张已归档到 `local/legacy-workspace/Specialization/Status/Validation/Evidence/B552_Diagnostic_Display_Retirement_20261201/`（manifest 含 SHA256）。

- **时代对话报告**：非文化 ACTIVE 0、文化 ACTIVE 4 无馆藏、ACTIVE 4 一个馆藏时代三种状态下，报告正文正常，末尾不再出现旧巨作实验段。
- **意义延展报告**：0 件和 2 件合格巨作时均正常显示；本城没有已映射领域设施，各项追加为 0，符合设计。
- **无错误日志**：`error_prints: 0`，没有 `[SPC][ERR]`。
- **已知瞬时状态，均已恢复**：新城登记前一次 `GPP_FAILED`（`FOUNDATION_EVIDENCE_PENDING`），随后 `GPP_APPLIED`；一次 `INDUSTRY_TEMPLATES_HELD`。`READINESS_NOT_READY modules=TPR|DP` 与 S1167 相同。
- **旧显示缺陷（非本次引入）**：时代对话报告标题的城市名显示原始键 `LOC_CITY_NAME_WASHINGTON`，来自 B175 起 `DialogueProjects.lua` 直接拼接 `GetName()`。

结论：`USER_GAME_TEST_PASS`，范围限于本次短测（单城、两份报告、一次存档读档）。

### Diagnostic display path installed — S1171

B552.579 / modinfo579 temporary, 304/304 MATCH at 46ba9592ebe939750f81c95f999f22ecab78c64985f1d543dad6895c98d299a7. Receipt B552.579-629fe91-playtest.json DEVELOP_ACTIVE. Stable B528.555 backup verified. 安装源码 629fe914575621e5a900781a9155e3d7d15bfc85。先按 B551 回执还原 B528.555 原包，再安装 B552；已退役开发版路径按既有清单移除，另加 `UI/BoostGreatWorkRead.lua`，包文件由 305 个变为 304 个，事务标记已清除。实机短测待 Owner（`USER_GAME_TEST_REQUIRED`）。

### Diagnostic display path retired — S1170

Owner 2026-11-27 批准删除诊断显示路径（契约审计 CA-C03 旁注、CA-D15 的 `UI/BoostGreatWorkRead` 部分）。旧代码保留在 Git 历史。

静态核对（`STATIC_CONFIRMED`）：

- `Boost` 只服务两个隐藏按钮（尤里卡/鼓舞基线），Gameplay 对这两个请求只回固定文字。
- `Meaning`、`ProductionDiagnostic`、`Modifiers`、`ModifierSummary`、`ModifierDetails` 依赖 `CultureMeaningView`；意义延展模块存在时 Gameplay 先清空该视图并返回，后面的实验分支所需的 `shared.CultureMeaningProbe` 没有任何生产代码创建，所以这些函数走不到。
- `Works` 的“记录巨作基线”入口是隐藏按钮；它唯一在生产中运行的地方，是每次点“对话项目”时在报告末尾追加一段旧巨作实验数据（本实验合格件数、作品文化/旅游、事件后台、主题化建筑），与对话项目无关。
- `Data/CultureMeaningProbe.sql` 定义的是意义延展正式效果载体，生产在用，不在本批范围。

B552.579 实施内容：

- 删除 `Mod/UI/BoostGreatWorkRead.lua` 及 modinfo 中两处引用。
- P0 面板：去掉 include、Boost/意义延展实验视图/巨作追加三个显示分支、只为它们服务的状态与清理调用、复制按钮的意义延展诊断分支，以及三个隐藏按钮（`BoostReadButton`、`BoostBaseButton`、`GWBaselineButton`）的回调、标题和界面控件。意义延展与对话项目报告照常显示 Gameplay 返回的正文。
- Gameplay：删除 L2 意义延展探针请求块和收藏确认后通知探针的分支（对话样本配对确认仍照常调用），删除 `BOOST_READ`/`BOOST_BASELINE`、`GW_READ`/`GW_BASELINE` 请求处理。意义延展模块未加载时统一显示“意义延展：当前城市暂不可读。”
- 运行时影响：只删除，不新增自动依赖；生产写入、存档与事件不涉及。`CultureMeaning.Start` 中对探针冲突的断言未动。

测试：

- 新增 `DevelopmentTests/test_diagnostic_display_retirement.py`（3 项）。
- 删除只测已删代码的 `test_modifier_read.py`（诊断读取器）与 `test_culture_meaning_diagnostic.py`（实验诊断显示）。
- 意义延展历史测试中删除改动后新失败的用例（这些用例经已删的 Gameplay 探针请求块或读取器驱动旧探针）：`test_culture_meaning_probe` 11 项、`test_culture_meaning_l2c` 8 项、`test_culture_meaning_final_yields` 4 项、`test_culture_meaning_cleanup` 1 项、`test_culture_meaning_single_value` 1 项；`final_yields` 的包语法清单去掉已删文件。这些文件中其余失败与 HEAD 完全相同。
- `test_o7_legacy_panel_cleanup` 把三个按钮登记为本批退役，保留请求对比时不再比较随点击序号变化的令牌；`test_network_boost_retirement` 去掉对已删 `BOOST_*` 回复文字的断言。

本地验证（`LOCAL_SIMULATION_PASS`）：

- 五批专项与本批退役测试通过；面板布局、对话项目界面相关模块结果与 HEAD 相同。
- `CurrentGameplay` 固定 HD 数据库 42 项通过，记录 `local/refactor/CurrentGameplay-7e1fb81d93a94a24be1603c87d3de7ab/closure.json`，SHA256 `34a1c047ca46886cc013fce00e8fa46cdf6547b2e84e5e0682284fad68f78cdf`，已测源码快照 `e84cf0904ed922e9210e5056e8ab359be30f854404b5794b3690cd0895543b83`。
- 174 份 Lua 编译、26 份 XML 解析、303 个包文件引用检查通过。
- 与 HEAD 全量逐模块对比（496 个测试模块，两侧同一固定数据库配置）：**零新增失败**。487 个一致；其余 9 个为两个删除的文件、新增退役测试、上述五个删减用例的文件（失败数与 HEAD 相同），以及时好时坏的 `test_b244_capital_storage`。

实机：`USER_GAME_TEST_REQUIRED`。短测：点“对话项目”，报告末尾不再出现巨作实验段、正文不变；点“意义延展”，报告正常显示。

### Fixture-double migration installed — S1169

B551.578 / modinfo578 temporary, 305/305 MATCH at 013122c5e94392e69d2255e93cca8725cd9db1257dba20c412075dc52cbfc242. Receipt B551.578-033dee3-playtest.json DEVELOP_ACTIVE. Stable B528.555 backup verified. 安装源码 033dee36064bde67857ae8283409e7f9c477b2b5。先按 B550 回执还原 B528.555 原包，再安装 B551；包文件仍为 305 个，12 个已退役开发版路径按既有清单移除，事务标记已清除。生产行为不变，无需实机测试。

### Fixture-double migration — S1168

Owner 2026-11-26 批准夹具替身迁移。B551.578 删除第 4 批（S1163）保留的四处只服务夹具的回退：`CityReference.Read` 的无存储分支、运行工作的 `NewReader`/`Inspect` 回退、CurrentSpecializationFacts 的无 `Inspect` 分支、区域完整度的 `facts.Version` 回退。生产行为不变。

测试夹具（只改夹具，不改断言）：

- 41 个文件中的有效事实与存储替身字面量统一套上一层补齐包装：有效事实缺 `WithPhase`/`Inspect`/`NewReader`/`DistrictWriteVersion` 时补上转调 `Read`/`Version` 的实现；存储缺 `ReferenceToken`/`ExitCompleted` 时补上返回城市令牌属性与 `true` 的实现，行为与被删的回退一致；已显式定义的方法不受影响。
- 没有存储的根夹具补最小存储替身（`ReferenceToken` 及空的 `RegisterExit`/`RegisterReturn`）：`test_arch_v2_c2` FIX、`test_refactor_s5d1.research`、`test_scoped_depth_write`、`test_refactor_s5d2`、`test_refactor_s7e`、`test_refactor_baseline` T06、`test_shared_d_fact_read` 冻结重放（两侧同一替身）。
- `test_scoped_depth_write` 原先把真实有效事实的 `Inspect` 置空以走回退，改为转调夹具 `Read` 的 `Inspect`；`test_b239_commerce_integration` 的城市替身补上坐标。

本地验证（`LOCAL_SIMULATION_PASS`）：

- 退役测试改为断言四处回退已删除；五批专项 30 项通过。
- `CurrentGameplay` 固定 HD 数据库 42 项通过，记录 `local/refactor/CurrentGameplay-4ee0dc5a11aa42fcabe311642b4ae315/closure.json`，SHA256 `f058db60e2a1c3c0a83cc5a42bee9ee4da4ba48d3e044576e5b8ee4be9eff2a0`，已测源码快照 `4257b9ed82da786c2fe1c68a77c4abcf8482548fec5b7f202882c9f42a8d165c`。
- 175 份 Lua 编译、26 份 XML 解析、304 个包文件引用检查通过。
- 与 HEAD 全量逐模块对比（495 个测试模块，两侧同一固定数据库配置）：**零新增失败**；460 个一致，其余改善——第 4 批登记的“替身缺 `ExitCompleted`”类用例（s8c4 及 s8/s9 累积套件）恢复通过；`test_b244_capital_storage` 的不稳定用例除外。

实机：生产行为不变，无需测试。

### Contract audit batches 2–5 native smoke — S1167

Owner 2026-11-26 在已安装的 B550.577（含契约审计第 2–5 批）上完成短测：新开一局、建城、投资一次、存档后读档。FireTuner 采集两次会话（`local/diagnostics/B205/session-20261127T004126Z-343d82`、`session-20261127T004452Z-a7f952`），运行版本均为 `P0-B-550.577`。

- **无错误日志**：两次会话 `error_prints: 0`，没有 `[SPC][ERR]`。探针打印能否进入被动采集仍无正面证据（本次没有错误可打印），保持待观察。
- **建城与投资**：城市 65536 从无专业变为文化、潜力 1、ACTIVE 1；读档后为文化、潜力 2、ACTIVE 1（`activeStatus=KNOWN`），投资结果跨存档保留，ACTIVE 受总督上限约束。工业历史读档后为 `INDUSTRY_HISTORY_RESTORED`。
- **已知的瞬时状态，均已恢复**：新城登记完成前一次 `GPP_FAILED`（`FOUNDATION_EVIDENCE_PENDING`），约 30 秒后同城 `GPP_APPLIED`；同时一次 `INDUSTRY_TEMPLATES_HELD`（事实未就绪）；读档后标准化一次 `NETWORK_REFRESH_PENDING`，随后 `NETWORK_VERIFIED`。这三类在 11-15、11-18 的采集里同样出现，不是本次改动引入。
- **原有状态**：`READINESS_NOT_READY modules=TPR|DP` 与 11-18 采集相同。

结论：`USER_GAME_TEST_PASS`，范围限于本次短测（单城、一次投资、一次存档读档）；未覆盖易主、商业/资本/发展交易、考察团与网络效果。

### Contract audit batch 5 installed — S1166

B550.577 / modinfo577 temporary, 305/305 MATCH at 8f4c1479ba839275cdb4f3812e2f25ae31b1e252f1ec1656166d6c3c876124c1. Receipt B550.577-78fa192-playtest.json DEVELOP_ACTIVE. Stable B528.555 backup verified. 安装源码 78fa192c390a8c52cd70749c8959f352f81916b2。先按 B549 回执还原 B528.555 原包，再安装 B550；包文件仍为 305 个，12 个已退役开发版路径按既有清单移除，事务标记已清除。玩法不变；B547 起的短测仍待做（`USER_GAME_TEST_REQUIRED`）。

### Contract audit batch 5: own payloads not re-validated — S1165

Owner 2026-11-26 批准第 5 批计划。原则：自产数据只在存档边界（存储写入与读档）校验一次；保留新鲜度、身份、引擎读数和读档校验。

B550.577 实施内容：

- **CA-A03**：存储的训练观察只核对发起会话身份，不再复查序号、状态、输入长度与令牌长度。
- **CA-A07**：区域采样的跨界面缓存只在计数器未发布时跳过，不再复查自家行与计数器类型；来自引擎的区域类型和产出索引保留标量检查。运行期回收不再复查自家界面的开关与令牌参数。
- **CA-A09**：考察见闻存储写入时不再重新校验 `Read` 已校验的旧值，不再判断 `Game`/`P.SetProperty` 是否存在；候选值在存档边界校验一次。
- **CA-C02**：资本、发展、对话、工程研习模型不再校验所拷贝的存档旧值，只校验新结果；商业模型七个状态转换同样处理；商业信誉用途只在 ACTIVE 真未知时给“未知”；网络桥去掉 `RouteSignalRevision or 0`、`P.RouteUnitRelevant` 与 `NetworkCityGeneration` 存在判断和来源等级的类型复查；网络输入直接使用 BoostConfig；运行工作遇到畸形转移范围报错（`RUNTIME_TRANSFER_SCOPE_INVALID`），不再扩大成全量审计。
- **CA-B11、D02、D10、D15（部分）**：机构展示、城市潜力、视图观察器、商业界面可用判断、发展投资与标准化效果的界面读数、计时项目客户端、对话刷新，只保留身份与新鲜度检查。

**未改**：D15 的 `UI/BoostGreatWorkRead`——它读取的 `totalScience` 等字段在生产代码中没有产出方，这条诊断显示路径疑似只服务夹具，与诊断路径去留一并决定。

实施中发现并修复了一个本批自己引入的问题：计时项目客户端一行末尾的注释吞掉了计数器写回，已在提交前修正，相关 s7d3b 用例恢复与 HEAD 一致。

本地验证（`LOCAL_SIMULATION_PASS`）：

- 新增 `DevelopmentTests/test_contract_batch5_own_payloads.py`，5 项通过；前四批专项 25 项仍通过。
- `CurrentGameplay` 固定 HD 数据库 42 项通过，记录 `local/refactor/CurrentGameplay-28a7f51387bc4dc3a2564472a5d1d120/closure.json`，SHA256 `d33f1a1998c15e991f07434120e5c52139a37b4f3565d143dd146ca026386806`，已测源码快照 `9fe5f6399dd2642021822599c78840b78fc574c23b937998ecaebd208e0543c7`。
- 175 份 Lua 编译、26 份 XML 解析、304 个包文件引用检查通过。
- 与 HEAD 全量逐模块对比（495 个测试模块，两侧同一固定数据库配置）：451 个一致。修正后剩下的新增失败均属以下几类，按 DevelopmentTests README 保留原断言并登记为“已被 B550 取代”：
  - 专测本批删除的复查：考察见闻存储传入非法旧值（expedition_spy_store、s7b1 及累积套件）、有效事实给出畸形 ACTIVE/潜力（pu06b）、发展投资界面读数的协议/世代号（s9d1b）、商业模型对被改坏的内存状态调用不产生新状态的 `EffectiveSelections`（s8b7a 及累积套件）、有效事实读取返回 nil（s4a 一个子例）。
  - 夹具没有加载 BoostConfig（s9e3 1 项）。
  - `test_b244_capital_storage` 的一个用例在 HEAD 上同样时好时坏，不计为回归；`test_refactor_s9e6` 一个用例在 HEAD 上已失败，只是失败形式改变。

实机：正常情况下行为不变，无需专门测试；B547 起的短测仍待做（`USER_GAME_TEST_REQUIRED`）。

### Contract audit batch 4 installed — S1164

B549.576 / modinfo576 temporary, 305/305 MATCH at 91c748df944791c9cb8c7d5452bfde119b4ef640ad3c2a71b0a88a506d82cea3. Receipt B549.576-3a272e7-playtest.json DEVELOP_ACTIVE. Stable B528.555 backup verified. 安装源码 3a272e7f5aa1e40f2d3f6308fc73b39eea3fa743。先按 B548 回执还原 B528.555 原包，再安装 B549；包文件仍为 305 个，12 个已退役开发版路径按既有清单移除，事务标记已清除。玩法不变；B547 起的短测仍待做（`USER_GAME_TEST_REQUIRED`）。

### Contract audit batch 4: dead checks removed — S1163

Owner 2026-11-26 批准第 4 批计划，含 CA-D14。原则：启动失败的模块不导出 `shared.X`，声明依赖它的模块会被跳过，所以对已声明依赖、已 include 模块和必有方法的存在性检查永远不会失败，予以删除；对非声明依赖的检查是真实的可用性判断，保留（例如 GreatWorkFacts 对存储、DevelopmentInvestment 对商业）。

B549.576 实施内容：

- **CA-D05**：商业、资本投资、发展投资、施工队、行业历史、投资动作、标准化、标准化效果、文化启发、考察训练、资产重组中约 25 处对已声明依赖的检查改为直接调用；`if shared.FactChanges then 注册` 不再悄悄跳过注册。
- **CA-D01**：投资动作、单位动作、单位目标去掉 “UnitSiteFacts 不存在” 分支；引擎读取失败时的全量扫描保留。
- **CA-D04、D12、B02、B09（部分）、A04**：Gameplay 接线直接调用导出方法；GreatWorkFacts 不再关闭不可能存在的旧实例；有效事实去掉事实世代和写入栅栏周围的冗余检查；存储的 `publishFact` 去掉走不到的回退记录，登记时不再重新校验内存索引。
- **CA-A06（部分）**：延迟生命周期恢复不再断言存储必定 include 的模型。重复 `Validate` 未改。
- **CA-C04（部分）**：运行工作去掉 `P.Count`/`P.Observe`/`SPCRuntimeComposition` 存在判断和“存储前夹具”退出确认分支，并显式 include `RuntimeComposition`；“legacy” 注释改正。
- **CA-D06、D09、D03、C03、D11、D14**：商业/发展投资直接用 `Inspect` 和 `CurrentEffectPartners`；文化网络去掉永不成立的兼容条件；三个投资界面适配器要求观察者；文化意义模型删除 `bitParts`、`DiagnosticParts` 和无用参数；五个模块直接 include 训练诊断；考察训练删除读取前后的模块/方法替换检查。

**保留（代码中已注明，留作“夹具替身迁移”后续项）**：`CityReference.Read` 的无存储分支、运行工作的 `NewReader`/`Inspect` 回退——几十个夹具替身没有 `ReferenceToken` 或只定义 `Read`；CA-B07 与区域完整度的 `facts.Version` 回退——当前玩法用例 `test_shared_d_fact_read` 用冻结的旧版有效事实重放。

测试夹具（只改夹具，不改断言）：共享存储夹具启动 `FactChanges`；商业、资本、组合、标准化、文化网络夹具的替身补上真实模块必有的方法（`WithPhase`/`Inspect`/`NewReader`、`TransactionCurrent`、`ProofRevision`、`HistoryStartStatus`）；`test_pu04_negative`、`test_b239_commerce` 在启动前创建 `FactChanges`；`test_refactor_s5d4c5` 一个用例补上空存储。

本地验证（`LOCAL_SIMULATION_PASS`）：

- 新增 `DevelopmentTests/test_dead_checks_retirement.py`，5 项通过；前三批专项 20 项仍通过。
- `CurrentGameplay` 固定 HD 数据库 42 项通过，记录 `local/refactor/CurrentGameplay-74f5df76b4ed431fae5c2d5214a21096/closure.json`，SHA256 `709cfbea6a909bd1215542ceaa158099db0be4935473e46546252e04d6b63055`，已测源码快照 `e3c71d7b0b3d0c4085192e9f042c88006ff18f3a5cca6ffa0e2aa2cbedabe744`。
- 175 份 Lua 编译、26 份 XML 解析、304 个包文件引用检查通过。
- 与 HEAD 全量逐模块对比（494 个测试模块，两侧同一固定数据库配置）：438 个一致。夹具修正后剩下的新增失败用例（去重约 22 个，另有 s8/s9 累积套件重复计入）均属以下几类，按 DevelopmentTests README 保留原断言并登记为“已被 B549 取代”：
  - 夹具替身缺少生产必有的方法：`P.Count`/`P.Observe`（文化启发/意义探针、attribution、s5d4c2 的跨城转移用例）、`ExitCompleted`（s7a6、s8c4、s8c5c 的 B339 用例）。并入夹具替身迁移后续项。
  - 专测本批删除的路径：训练诊断文件缺失（o7 商业/网络追踪 4 项）、同一会话重启 GreatWorkFacts（great_work_notifications、p0_k）、无观察者构造界面适配器（b239/b241/b246 界面与 s9a2）、读取中替换方法（s9d1b 1 项）。
  - 用历史探针源码重放诊断阶段（culture_meaning_diagnostic 等，调用已删的 `DiagnosticParts`）。

实机：正常情况下行为不变，无需专门测试；B547 起的短测仍待做（`USER_GAME_TEST_REQUIRED`）。

### Contract audit batch 3 installed — S1162

B548.575 / modinfo575 temporary, 305/305 MATCH at ff70ebe4b8e9dd1a7190b3b83d7fb54150067e8c90e3b144ac664e3cda91a837. Receipt B548.575-940dec6-playtest.json DEVELOP_ACTIVE. Stable B528.555 backup verified. 安装源码 940dec6cf9503af4cc505f153670d065ff686575。先按 B547 回执还原 B528.555 原包，再安装 B548；包文件仍为 305 个，12 个已退役开发版路径按既有清单移除，事务标记已清除。合法状态下玩法不变；B547 起的短测仍待做（`USER_GAME_TEST_REQUIRED`）。

### Contract audit batch 3: internal asserts — S1161

Owner 2026-11-26 批准第 3 批计划。B548.575 实施内容：

- **CA-B03 有效事实**：总督状态为“已确认”时，城市与 1–4 级上限是 `Probe.GovernorGate` 的约定，违约就报错（`GOVERNOR_GATE_CONTRACT`）；状态不是已确认时仍记为 `UNKNOWN_GOVERNOR`。
- **CA-B05 事实传播绑定**：目标模块启动失败或不存在时仍然跳过；模块存在但缺少声明的方法时报错（`FACT_BINDING_METHOD_MISSING`），错误进入现有绑定错误记录。网络桥直接调用 `RoleFactsChanged`，不再依次尝试三个名字。
- **CA-B06 事实用途投影**：保留未就绪、ACTIVE 未知、投资挂起、深度错误（未审核等级）这些真实“未知”；身份、ACTIVE、深度值、锚点字段形状不对时报错（`FACT_USE_*_CONTRACT`）。
- **CA-B08 反向依赖索引**：非法城市编号、来源或参数直接报错；只有超出容量才关闭索引，调用方按原设计回退全量重算。
- **CA-B10 区域完整度**：计算时目录查不到建筑改为断言（`DC_CATALOG_ENTRY_MISSING`）；采集时已检查过的布尔值不再在计算里复查；只给夹具用的 `unplaced` 输入删除。

测试夹具（只改夹具，不改断言）：共享存储夹具的总督替身改为与真实 Probe 相同的约定（只有 1–4 才回报已确认）；`test_refactor_s5propagation` 的网络桥替身改名为 `RoleFactsChanged`；`test_shared_d_fact_read` 的纯计算用例改用真实的场外建筑观察输入。

本地验证（`LOCAL_SIMULATION_PASS`）：

- 新增 `DevelopmentTests/test_contract_batch3_asserts.py`，6 项通过；第 1、2 批专项 14 项仍通过。
- `CurrentGameplay` 固定 HD 数据库 42 项通过，记录 `local/refactor/CurrentGameplay-77537c85130949d299860b4b276cafd6/closure.json`，SHA256 `53e4dfe084f84b20f47321af6a9817ff6986b12871d0dc4df66413726339c5c8`，已测源码快照 `3bdc25cded9e23b838265dc3c816c46348e99ce56d07564d7b7e0d77e33bc2cf`。
- 175 份 Lua 编译、26 份 XML 解析、304 个包文件引用检查通过。
- 与 HEAD 全量逐模块对比（493 个测试模块，两侧同一固定数据库配置）：夹具修正后，只剩 5 个用例新增失败，均为本批有意改变的行为，按 DevelopmentTests README 保留原断言并登记为“已被 B548 取代”：`test_refactor_s6d` 与 `test_refactor_s6g` 各 2 项（断言非法输入会关闭索引），`test_pu01_fact_use` 1 项（人为把深度值改成 NaN 来模拟“未知”）。

实机：正常情况下行为不变，无需专门测试；日常游戏顺带观察采集日志有无新的 `[SPC][ERR]` 或绑定错误。B547 短测仍待做（`USER_GAME_TEST_REQUIRED`）。

### Contract audit batch 2 installed — S1160

B547.574 / modinfo574 temporary, 305/305 MATCH at baae506a3539c9a2cc104c77d9d64f4c813a30a98e1fd962287c4b714cd7df54. Receipt B547.574-fde6902-playtest.json DEVELOP_ACTIVE. Stable B528.555 backup verified. 安装源码 fde69022d7626833139860aed59dcfb65a8e2f69。先按 B546 回执还原 B528.555 原包，再安装 B547；包文件仍为 305 个，12 个已退役开发版路径按既有清单移除，事务标记已清除。新游戏玩法不变；旧版本存档不再支持。实机短测待做（`USER_GAME_TEST_REQUIRED`）。

### Contract audit batch 2: legacy compatibility retired — S1159

Owner 2026-11-26 批准第 2 批计划，并同意 CA-A05 一起退役。依据是 2026-11-25 的决定：发布前不做任何旧版本或旧存档兼容。

B547.574 实施内容（旧代码保留在 Git 历史）：

- **CA-A01 城市进度存储**：删除 `StartLegacyTest` 双记录测试模式及全部 `legacyTest`/`modern` 分支、`UsesNewAuthority`、双城上限、旧版描述文本；删除 schema 1 / PREPARED 记录形状、旧进度导入（`Import`）、`BlocksLegacy` 和 `BindingProbe` 分配分支。生产入口只有 `Start(P,shared)`。
- **CA-D13 投资动作**：删除城市属性上的第二套投资账本、按玩家分桶和走不到的写入通知；账本只认存储。启动恢复只扫描已登记城市，避免对登记中的城市误报。
- **CA-B01 有效事实**：删除 `CityFlowProbe` 分支和属性账本回退，读取前断言城市归存储管理。
- **CA-C06 网络输入**：删除“未跟踪城市”分支。
- **连带**：商业来源判定对未登记城市直接给 `COMMERCE_SOURCE_UNADMITTED`；标准化模板账本只走存储；学术传统效果始终使用严格载体引用；ReadFailure 名单去掉两个已不存在的模块名。`CityReference` 与 `RuntimeWork` 只删掉 `UsesNewAuthority` 断言，给假存储夹具用的回退留到“存在性检查”批次。
- **CA-A06（schema 1 部分）**：延迟生命周期父记录不再接受 schema 1。
- **CA-A08**：区域采样直接调用 `FindID` 与 `Map.GetAdjacentPlot`，不再回退全量重扫。
- **CA-A05**：删除读档时的三个重建器（已知标记、模板元数据、已完成认领计时器）及其报告文本。子记录异常时的隔离（SAFE-004）保留。Architecture 已注明 SAFE-004 的重建在同版本下没有可作用的形状。

测试夹具迁移（只改夹具，不改断言）：`test_store_write_boundaries` 共享存储夹具不再启动已退役探针；`test_pu01_fact_use`、`test_pu04_negative`、`test_refactor_s5b`、`test_refactor_s6b`、`test_refactor_s6c`、`test_refactor_s6f` 的假存储补上 `Base`/`Investment`；`test_investment_update_propagation` 增加存储接口替身；`test_arch_v2_c2` 的模拟对象补上 `FindID` 与 `GetAdjacentPlot`。

本地验证（`LOCAL_SIMULATION_PASS`）：

- 新增 `DevelopmentTests/test_legacy_compat_retirement.py`，6 项通过；第 1 批专项 8 项仍通过。
- `CurrentGameplay` 固定 HD 数据库 42 项通过，记录 `local/refactor/CurrentGameplay-402fcacd37924724b7ef12ea8d74ac18/closure.json`，SHA256 `cc9a29a29cb842e1b019f2b94e79200042dfccb4dbb0c5b2f03a234e10ea84df`，已测源码快照 `2e70ef4280e3bb9605924f1be10d472e5f97150931c932a38b03b9fff15e5ead`。
- 175 份 Lua 编译、26 份 XML 解析、304 个包文件引用检查通过。
- 与 HEAD 全量逐模块对比（492 个测试模块）。初跑有差异的 116 个模块在两侧使用同一固定数据库配置后重跑：60 个与 HEAD 一致，其余经夹具迁移后剩下的新增失败用例均为以下几类，按 DevelopmentTests README 保留历史阶段原断言，登记为“已被 B547 取代”：
  - 专测已退役路径或字段：A05 已知标记与模板元数据重建（s8b1、s8b9 及包含它们的 s8/s9 累积套件、pu06b、pu09、s8a 的模板隔离字段）、`UsesNewAuthority` 断言（s7f、s8c1、o7 四个退役测试共用的冷加载夹具）、无存储旧流程（s5b、s6b 各 1 项）、`BlocksLegacy` 排除（s9e6）、无 `Map` 的采样器（s9e2 1 项）。
  - 用冻结旧版本源码重放（git 基线的存储/模块配当前子记录模块）：s9g3、s9f4、pu06a、b245、b398 的基线反例。
  - 夹具仍以 `CityFlowProbe` 供给事实：culture_meaning_probe 1 项。

实机：`USER_GAME_TEST_REQUIRED`。新游戏和同版本读档的行为应不变；旧版本存档不支持，读到会直接报错。建议一次短测：建一座城、投资一次、存档后读档，确认采集日志里没有 `[SPC][ERR]`。

### Contract audit batch 1 installed — S1158

B546.573 / modinfo573 temporary, 305/305 MATCH at d46d6b2fb3adbbd99852d5156bd3e4cd54f71acfe62710710f6b83a5ab52aaaa. Receipt B546.573-43120e1-playtest.json DEVELOP_ACTIVE. Stable B528.555 backup verified. 安装源码 43120e16d5434a5777edd4ebcbc2ce696309a526。先按 B545 回执还原 B528.555 原包，再安装 B546；新增错误探针使包文件增至 305 个，12 个已退役开发版路径按既有清单移除，事务标记已清除。玩法数值不变；探针输出能否进入 FireTuner 采集待日常游戏顺带观察。

### Contract audit batch 1: visible errors — S1157

Owner 2026-11-25 读完[契约与快速失败审计](../Reports/Technical/Contract_Audit/Contract_FailFast_Audit_2026-11-25.md)后决定：

- **工程原则**：不过度防御，自己代码之间违约就直接报错（“炸了说明有 bug”）；同时要有足够的探针和错误日志查根因。探针必须与生产模块隔离，可以直接删除而不影响生产。
- **兼容**：发布前不做任何旧版本或存档兼容。
- **CA-C05**：采用方案甲，删除回复的格式复查。
- **CA-A01、CA-D13**：退役。按不做兼容的原则，CA-A05、CA-A06 的 schema-1 部分和 CA-A08 并入同一退役批，尚未实施。
- **第 1 批**：Owner 授权按计划实施。

B546.573 实施内容：

- **错误日志**：新增 `SPCSafeCallbacks.Record`（`Mod/SafeCallbacks.lua`），把生产代码接住的错误写进 `shared.ErrorLog`。日志最多 32 条，相同标签和文本只计数不新增，文本截断到 400 字，不影响执行流程。
- **独立探针**：新增 `Mod/UI/ErrorProbe.lua/.xml`，只读取该日志，用 `[SPC][ERR]` 前缀打印新条目。生产代码不引用它，删除其 modinfo 条目和这两个文件即可移除。FireTuner 采集脚本已加入该前缀的允许名单。
- **CA-A02**：Store 的商业信誉和学术传统回合推进、事实发布观察者、训练引用观察者，接住错误后改为写入错误日志。原先没人读的 `commerceError`/`traditionError` 字段已删除；测试仍读取的两个字段保留。
- **CA-C01**：非隔离记录的信誉校验不再包保护，失败直接报错，由上层原有保护挂起城市并记录原因。
- **CA-D07**：商业、标准化、施工队、资产重组、发展投资五处原因映射，遇到未编码的错误时写入原始文本。资产重组不再把任意大写单词当作原因。
- **CA-C05**：回复发布只检查请求身份与传输上限，格式错误直接抛出。Gameplay 四个回复点在失败时记录具体原因。

本地验证（`LOCAL_SIMULATION_PASS`）：

- 新增 `DevelopmentTests/test_contract_batch1_errors.py`，8 项通过。
- `CurrentGameplay` 固定 HD 数据库 42 项通过，记录 `local/refactor/CurrentGameplay-d29f8a723ce4487e8cd214c563df9ca7/closure.json`，SHA256 `b1ed4ec128198fdb5ae0788cb6f385826208b1c32e166ae63cfea182c98ac5d7`，已测源码快照 `80a2be80f9771046ef691a5c1dbce3807cc1165711c60a0b0a999f7f701cabd1`。
- 175 份 Lua 编译、26 份 XML 解析、304 个包文件引用检查通过。
- 与 HEAD 逐模块对比 27 个相关测试模块：其余结果不变。s9c 系列历史阶段测试（在 HEAD 已大面积失败）新增 6 个失败，全部是专门断言被删格式检查的用例（表代替字符串、`legal=1`、元表、NaN 等）。按 DevelopmentTests README 保留历史阶段测试原断言，未修改它们；身份检查与传输上限用例仍拒绝。

实机：探针打印能否进入 FireTuner 被动输出尚未在原生环境确认（`USER_GAME_TEST_REQUIRED`，可在日常游戏中顺带观察）。玩法数值不变。

### Management capacity title badges installed — S1156

B545.572 / modinfo572 temporary, 303/303 MATCH at 60ba588e917acda985fbe0c5658b3f9e3c4a8d4e35c06767d2620d6c49ddd89b. Receipt B545.572-03cc09c-playtest.json DEVELOP_ACTIVE. Stable B528.555 backup verified. 安装源码 03cc09c25109068395008110dcbb28ff033430c2。先按 B544 回执还原 B528.555 原包，再安装 B545；新增 24 像素等级徽章图集使包文件增至 303 个，12 个已退役开发版路径按既有清单移除，事务标记已清除。实机外观待复验。

### Management capacity title badges — S1155

B544 实机截图已归档至 `local/legacy-workspace/Specialization/Status/Validation/Evidence/B544_Capacity_Level_Titles_20261125/`，移动前后 SHA256 一致（城市面板参考图 `d0d8618b…`，容量窗口 `4d89ae97…`），附 manifest。

Owner 2026-11-25 对 B544 的意见：激活状态颜色与窗口宽度没问题；标题图标应改用城市面板里带专业底色的等级徽章；部分标题（如金色的“学者结社”）偏上。Owner 同时决定：本轮修好后容量窗口界面暂停，除非之后发现大问题，打磨挂到[发布前润色待办](Playtest_Backlog.md#pre-release-polish)。

截图测量：标题带占格子顶部约 0–30 单位。文字比深色标题带中心高约 0.8 单位；金色状态的顶部金边约占 3 单位，文字比可见区中心高约 1.9 单位；图标居中。B545 将标题文字整体下移 1 单位，已激活（金色）格的标题容器再下移 1 单位。图标改用 `ICON_SPC_LEVEL_<专业>_<等级>`，与城市面板相同。

Owner 批准新增一张图集 `Mod/Textures/SPC_Level_Icons_24.dds`：由已审核的 B254 64 像素等级图集逐格缩放（预乘 alpha Lanczos），无损 BGRA8，96x96，36992 字节，SHA256 `f6ce8291cff46e88b3e227bf534a18d43d39a11cb5b926384fd7b16f6f524158`。按一次性二进制发布例外单独提交，见[机构美术说明](../../Art/Institutions/README.md#b545-capacity-title-badges)。B544 的 `SPC_Institutions_24.dds` 不再使用，留待发布前润色时退役。

本地验证（`LOCAL_SIMULATION_PASS`）：专项 5 项及 B251 机构图集 19 项通过；`CurrentGameplay` 固定 HD 数据库 42 项通过，记录 `local/refactor/CurrentGameplay-f058c91dca7c4adaa6704df297621b9b/closure.json`，SHA256 `dc5a6dede06dcb8dcd9df33dc91a6a8c11657bd8bcce3e595e3773c6a5ef60bf`，已测源码快照 `f49e89b3762ba93240a724cb4a11e33a5ed38081c63b1ae0880e150a97868a14`。174 份 Lua 编译、25 份 XML 解析、302 个包文件引用检查通过。

### Management capacity gold means active installed — S1154

B544.571 / modinfo571 temporary, 302/302 MATCH at 44a9f9e228ddb559c688bb4b3d70312e6317611043c855328c33bce8b8865eb7. Receipt B544.571-464efa5-playtest.json DEVELOP_ACTIVE. Stable B528.555 backup verified. 安装源码 464efa5aa73eff56da7ee7e32a66f28a81738e03。先按 B543 回执还原 B528.555 原包，再安装 B544；新增 24 像素图集使包文件增至 302 个，12 个已退役开发版路径按既有清单移除，事务标记已清除。实机外观待复验。

### Management capacity gold means active — S1153

B542 与 B543 实机截图已归档至 `local/legacy-workspace/Specialization/Status/Validation/Evidence/B542_Capacity_Governor_Tree_20261125/` 和 `B543_Capacity_Institution_Slots_20261125/`，移动前后 SHA256 一致（`b81bea71…`、`10e0589c…`），各附 manifest。截图显示晋升格的普通、获得、选中三种状态在原生渲染中都是金色，只有不可取得是深色。

Owner 2026-11-25 指出 B543 的问题：机构图标越过标题带分隔线，标题文字没有垂直居中，“容量已到位但机构未建立”不清楚，选中状态让未建立的待到位等级也呈金色，窗口左右空白过多。Owner 同意 B544 的方案：金色只表示已激活，其余等级一律深色，标题右侧注明“[回合图标] N 回合”“容量已到位”或“确认后撤回”，能力列写已激活、未激活或未建立；机构未建立且未分配的等级另加总督界面未任命时用的暗化遮罩。标题放进 26 单位高的居中容器，机构图标改用 24 像素。窗口宽度贴合行宽加 64（最小 1024，不超过屏宽）。

Owner 同时批准新增一张图集 `Mod/Textures/SPC_Institutions_24.dds`：由已审核的 64 像素机构图集逐格缩放（Lanczos），无损 BGRA8，96x96，36992 字节，SHA256 `8cba53829ee7265d85fd9da83ed65b0df1af5aaba4af77d908235c8a040d4a93`。该文件按一次性二进制发布例外单独提交，32 和 64 像素图集不变，记录见 [机构美术说明](../../Art/Institutions/README.md#b544-capacity-title-size)。

本地验证（`LOCAL_SIMULATION_PASS`）：专项 5 项及 B251 机构图集 19 项通过；`CurrentGameplay` 固定 HD 数据库 42 项通过，记录 `local/refactor/CurrentGameplay-e16e80a913224c328c6d43222f08f9b0/closure.json`，SHA256 `eddf19622eb54c8cf2b79537db2b172d5a109243122a0e0d7340bf464a52cf2b`，已测源码快照 `e267a101e922518cdbf05666bf9cce91987b94e88c5f48e517eae8b87d55674a`。174 份 Lua 编译、25 份 XML 解析、301 个包文件引用检查通过。

### Management capacity institution slots installed — S1152

B543.570 / modinfo570 temporary, 301/301 MATCH at 1fc9908a589cdd642c1d084dedd7af037d80d380ec6dc1c0100fef0b08ac258a. Receipt B543.570-15bf669-playtest.json DEVELOP_ACTIVE. Stable B528.555 backup verified. 安装源码 15bf669e4b2892e1f981837dc285c4bf494cd61a。先按 B542 回执还原 B528.555 原包，再安装 B543；12 个已退役开发版路径按既有清单移除，事务标记已清除。实机外观待复验。

### Management capacity institution slots — S1151

B542 实机调配行为正常。Owner 2026-11-25 提出外观修改：连接线伸进城市卡，城市卡拥挤；等级格标题改为该级机构图标和名称，到位回合放在标题右侧；格内列出该级能力及激活状态。Owner 同时确认面向玩家的说法：潜力是内部工作名，玩家看到的是该级机构是否“建立”，激活看容量是否到位。

B543 窗口改用原版宽窗口的满屏宽度（最小 1024）。屏宽 1280 以上时城市卡 300、机构格 204（原版晋升格宽度），较窄时缩到 240 和 174；连接线只画在间隙里。城市卡分四行：区域图标、城名与右上角调配框，“某专业”，“已建立 N 级机构 · 已激活 N 级”，容量状态。机构格标题为机构图标与名称，右侧显示“[回合图标] N 回合”或“确认后撤回”，机构名按右侧宽度截断。格内每项能力右侧显示已激活、未激活或未建立；未建立的格子用原版不可取得外观并调暗图标。能力名直接取自各机构说明文本中的小标题，16 个机构 1～3 项，中英文一致；鼠标提示显示完整机构说明。仍是界面内示例数据。

本地验证（`LOCAL_SIMULATION_PASS`）：专项 5 项通过，使用真实中文机构文本，覆盖四个专业的能力数、各等级状态、到位与撤回提示、标题截断，以及 1512 与 1024 两种屏宽下连接线不与卡片或格子重叠。`CurrentGameplay` 固定 HD 数据库（d483b5f2）42 项通过，记录 `local/refactor/CurrentGameplay-e85c0cd7618f43d7aa0ce6e759a56b90/closure.json`，SHA256 `856bd9be4af0ec8fade47cf6958c2a0c7b1d2ee4ad4a277a5a51de95b2089f9e`，已测源码快照 `aad55d6633a40cbd3380cf7df1dcdb8762b503985f7dc50232dae69ede717f90`。174 份 Lua 编译、25 份 XML 解析、300 个包文件引用检查通过。原生贴图与字宽只能实机确认。

### Management capacity Governor tree installed — S1150

B542.569 / modinfo569 temporary, 301/301 MATCH at 2a39b1b9fda847af7f3547ac831e2985b97763f5dbf7d8233e11e26a91d3a6fb. Receipt B542.569-dd37d33-playtest.json DEVELOP_ACTIVE. Stable B528.555 backup verified. 安装源码 dd37d331405568a3bde02c2ac87a6c1e5655602c。先按 B541 回执还原 B528.555 原包，再安装 B542；12 个已退役开发版路径按既有清单移除，事务标记已清除。实机排版待复验。

### Management capacity Governor tree layout — S1149

Owner 2026-11-25 确认 B541 的层级和底纹正确，要求重做中部并参考市政树、科技树和总督界面。B542 每座城市占一行：左侧城市卡显示区域图标、城名、专业与潜力、当前启用等级，以及外交交易界面的左右箭头调配框（0～4 点）。右侧一至四级用总督晋升格表现，按科技树虚线相连。四种外观分别对应已启用（晋升完成）、已分配待到位（选中并显示到位回合）、未分配，以及潜力未达且未分配（不可取得）。容量到位但潜力不足的等级和确认后撤回的等级另有文字说明。底栏改用总督详情页的装饰与原版主按钮、确认按钮。仍是界面内示例数据，不接入回合或保存。

本地验证（`LOCAL_SIMULATION_PASS`）使用 Python 3.14、Lupa 2.8 的 Lua 5.1。专项 4 项通过，覆盖四种等级状态、到位回合、撤回、潜力未达、额度上限、撤销、确认与关闭复原。`run_refactor.py --stage CurrentGameplay` 使用固定 HD 数据库（SHA256 前缀 d483b5f2）42 项通过，记录 `local/refactor/CurrentGameplay-a9cefce854c44dad87aa4eba8f1de79d/closure.json`，SHA256 `16745ed2ab8a4d749c789e56dd0e9148dbff4b742babfb0c9ce27b28962f2674`，已测源码快照 `583110ca68d43c23e4cf3a4448a7113555f6885c736bf59cfa6fe7135337e367`。174 份 Lua 编译、25 份 XML 解析、300 个包文件引用检查通过。原版贴图状态与排版只能实机确认。

### Management capacity native screen installed — S1148

B541.568 / modinfo568 temporary, 301/301 MATCH at 1ac8ff78dd2b0ee87f8fab59d31229bdb4c4aa45f64159bb29af60a7996b72b5. Receipt B541.568-9c62772-playtest.json DEVELOP_ACTIVE. Stable B528.555 backup verified. 安装源码 9c62772b3d96ee91d67d0e925cec625cdc0fb9c2。实机窗口样式与关闭行为待复验。

### Management capacity preview screen layer — S1147

B540 实机层级通过。快速交易使用原版 ModalScreenWide，奇观提醒复用原版外框但使用自己的背景贴图。B541 使用 ModalScreenWide 及其原版标题和关闭控件，底纹取原版总督页。四项专项 Lua 5.1 检查通过，实机渲染待复验。

### Management capacity native screen installed — S1146

B540.567 / modinfo567 temporary, 301/301 MATCH at 172264a4985511cdfc4746dcc5ac662579f3cb8ca4bc66852c5ee7d51fcc20c5. Receipt B540.567-adc6b64-playtest.json DEVELOP_ACTIVE. Stable B528.555 backup verified. 安装源码 adc6b64637821f39feeb8f4c141681e236b27028。实机层级与关闭行为待复验。

### Management capacity preview screen layer — S1145

B539 实机确认开启面板和顶栏试调更新。用户以总督和世界气候页说明目标层级。B540 将预览挂至原生 Screens 父节点，使用与总督页相同的弹窗队列参数及原生暗幕，内容居中并支持 Esc 和关闭按钮。试调使用独立示例数据，真实回合推进属后续容量实施。四项专项 Lua 5.1 检查通过，含挂载、队列、暗幕、关闭重开、示例数据与包引用。原生层级待复验。

### Management capacity click preview installed — S1144

B539.566 / modinfo566 temporary, 301/301 MATCH at 2d03822eee842e8f5051ecc91e6d98b640c8661430f3be6389345c4629fd068b. Receipt B539.566-9de3f36-playtest.json DEVELOP_ACTIVE. B528.555 backup verified. 安装来源 9de3f36cc3b24b57fdd264b218a3aca32ec9e72a。游戏内点击待复验。
### Management capacity preview panel opening — S1143

B538 实机显示两处入口，点击下排按钮时没有面板。原回调只显示子窗口，挂载时也没有显式显示其原 UI 上下文。B539 挂载和打开时均显式显示该上下文，关闭通过子窗口完成。Lua 5.1 夹具以隐藏父界面复现，覆盖点击及重复开启。实机显示待复验。
### Management capacity preview installed — S1142

开发包 B538.565 / modinfo565 已临时安装。安装包 301 个文件与源码 `b33e7284bb68dfe756e723ae81b2ce4acb446e8b` 一致，SHA256 `46faf4af6eb94d54381266e79316db7e1a9fdc15be27d245cf0471e5239da952`。回执 `B538.565-b33e728-playtest.json` 记录了本次换包、12 个先前已退役的开发版路径及可还原的 B528.555 原包（310 个文件，SHA256 `1722ed6e5e93b4d320345248cb29778c1a108e3fc51b515ad2eff3aef0cb3095`）。事务标记已清除。游戏内显示由负责人接下来核对。

### Management capacity layout preview — S1141

顶端商路名额旁显示示例用量 6/10。下排使用原版启动栏按钮打开专业管理侧栏，四座示例城市允许试调、撤销和确认。徽记暂用原版市政广场图案。调配只存在于界面内存，重载后回到示例。真实容量授点、城市数据、回合和保存均未接入。玩法继续采用当前总督门槛。[设计规则](../Design/Shared.md#开拓者投资与专业管理容量)

运行影响限于受支持玩家的界面。读档界面完成时挂载两个控件，同一界面的重复加载通知不会增加控件，卸载时归还顶栏与启动栏空间。四行固定示例与按钮响应没有城市扫描或持续轮询。

本地验证（`LOCAL_SIMULATION_PASS`）使用 Python 3.14 和 Lupa 2.8 的 Lua 5.1。运行 `python3.14 -B -m unittest discover -s DevelopmentTests -p test_management_capacity_preview.py`，4 项通过，覆盖控件位置、重复挂载、卸载、测试文明范围、试调与双语装配。按现行固定 HD 数据库输入运行 `python3.14 -B DevelopmentTests/run_refactor.py --stage CurrentGameplay`，42 项通过。174 份 Lua 编译、25 份 XML 解析及 301 文件包的清单引用检查通过。实机排版待负责人查看。

完整本地回归记录 `local/refactor/CurrentGameplay-939a9ae40dcd440d97bad570618cf2cf/closure.json`，SHA256 `89e664d42e4b9c1e08f4434730684bf714c01f15b7a75de4586c0b1ab6251701`。已测源码快照 `98671372481c0a1372c20b7ec0c49d77692fba03041c29ab26467314eb9a54f4`。

### Expedition archive city choice — S1138

归档城确认易主后，原主人选中存续的人文考察团，可从行动栏选择新的己方文化城。目的地可以没有总督。旧见闻留在原城，未完成任务结束，下一次任务按新城自己的见闻名额判断。没有合格城市时，保留原团与全国名额。[玩家规则](../Design/Culture.md#来源易主与重新挂靠) · [城市和单位各自的责任](../Architecture/Specialization_v0.1_Architecture.md#已成团的考察团更换归档城)

**运行影响。** 复用已有的交割退出回调和单位存储。确认同一归档城时写一次单位记录。只在玩家打开选择器时遍历本方城市，确认时重读选中的城市与单位。单城读数不可用时提示列表可能不完整。保留现有到达与活动释放协议，旧请求不能代另一支团或替已经易主的城市确认。没有新增引擎监听、轮询、保存字段或玩家付款。

**本地验证。** Python 3.14、Lupa 2.8。运行 `python3.14 -B DevelopmentTests/run_refactor.py --stage CurrentGameplay`，42 项通过。定域套件 183 项通过，与前者有重叠。新加的 9 项以 Lua 5.1 测试真实城市存储交割、同构建冷读、原团身份、无总督与低潜力、未决城市、失效的选择、任务取消与名额、已派遣单位到达及行动栏。原行动栏夹具补载随界面使用的重组助手，任务图标断言对齐已发布的素材，两种 Lua 测试环境各自加载隔离的作品读取器。173 份 Lua 在 5.1 编译通过，24 份 XML 解析通过，298 个包文件的清单引用可解析，新增 7 个文本键均有简体中文与英文。

定域复现时在 `DevelopmentTests` 下运行 `python3.14 -B -m unittest test_expedition_archive test_expedition_spy_actions_ui test_expedition_spy_sidebar_ui test_expedition_training_source_loss test_expedition_missions.Missions test_expedition_spy_binding test_expedition_spy_store test_expedition_spy_recovery_activity test_expedition_spy_auto_open test_expedition_spy_selection_ui test_b414_crew_unit_panel`。外部数据库及依赖配置见[测试环境](../../DevelopmentTests/README.md#environment-and-dependencies)。

本地完整运行记录位于 `local/refactor/CurrentGameplay-3c4aff7191f84a139c6e477df0c5517a/closure.json`，SHA256 `87ceb9af3f9ea1719c35b163ad54fc77b5cede8b51e0d5fbbeb0df7f8763848a`。输入文件摘要为 `160f7438b90a2fbc60e51daf540a3d724d5adb10a14ee8e3fd76aa745bf45fbe`。

**实机范围。** 本地通过（`LOCAL_SIMULATION_PASS`）。归档城交割的原生事件顺序与原版／HD 界面仍待实机。永久毁城的独立证据入口和边境位移沿用现有待办。安装仍为稳定 B528.555。

### B528.555 stable playtest package deployed — S1123

On 2026-11-18 the Owner approved the bilingual README and the promotion of B528.555, then separately authorized stable installation. [PR #9](https://github.com/WrathSK/Specialization-Gameplay-Redesign/pull/9) merged at `0beca3138b58595bfa02749e4f5ba3662736b9e9`. Its parents are prior main `8a6aaa29` and approved head `e82f20bb`. Its tree matches the reviewed head and its Mod files match B528 source `e42caca0`.

**STATIC_CONFIRMED deployment.** With the game closed, the B527 receipt `B527.554-1495cbd-playtest.json` reached `STABLE_RESTORED` before local main advanced. The stable tool then deployed the 310-file B528 package with the 29 reviewed outgoing paths. All installed files match main at SHA256 `1722ed6e5e93b4d320345248cb29778c1a108e3fc51b515ad2eff3aef0cb3095`. Receipt `.SpecializationP0-backup-f1x7zfau.receipt.json` reached `DEPLOYED`. The retained B489 rollback package matches its original 337 files at `fe601208d9fcdc359c3f8b46a017f5caa19b1284f952c9f7b60e986899b6de30`, and the outgoing B527 matches its 314 files. The final check found no pending transaction.

**Playtest scope.** [B489](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Status/Specialization_P0_Status.md#b489-two-profile-native-acceptance-complete--s1047) covers the recorded HD and official Gathering Storm scenarios. The official game used two testing aids. [B527 HD](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Status/Specialization_P0_Status.md#b527-hd-great-work-and-cold-load-evidence-reviewed--s1091) covers city-local Great Works and cold loading. The positive [B527 no-HD Culture Network observation](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Status/Specialization_P0_Status.md#b527-no-hd-culture-network-and-load-readiness-verified--s1093) used 69 loaded targets. The pinned 28-target B527 cold check, continuation across reload after that positive benefit, and the precise HD Study uplift remain open. The B528 cleanup has 35 recorded local checks and inherits native evidence only in its prior scopes. This release ran no new game test. Supported saves start and reload on the same build.

[历史全文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Status/Specialization_P0_Status.md)
