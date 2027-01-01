# Design ChangeLog

Document Owner: Codex
Design Authority: User
Latest Draft Design Revision: NONE
Latest Accepted Design Revision: D0082
Document State: ACCEPTED

## Accepted D0082 — 2027-01-01

负责人确认[标准化的目标范围](Industry.md#合法目标目录)。区域模板仅提供建造加成。普通建筑模板提供建造加成，并对原本允许的金币或信仰购买给予折扣。D0082 取代 D0045 中涉及区域购买折扣的范围及 D0053 的暂缓处理。区域购买折扣不再是后续实施项。模板目录、学习与传播、逐模板择优、研习数值、购买资格及其他来源的优惠均不变。

Accepted Spec SHA256: `7b63d9b502a242497e60ddbf22c59271cdc692c3332e3912bf37845bd5ba216e`
- [Industry D0082](Content/Industry_D0082.json) SHA256 `ca98399e9e81774361b51dabfc3169d276e02fe7dc00b5a8b94fbfe5d02ba4f9`

[上一版已接受规范](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/2eb05ae48a8d1c7480d9b1b92209618c8f46292a/Specialization/Design/Specialization_v0.1_Design_Spec.md) · [上一版工业内容](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/2eb05ae48a8d1c7480d9b1b92209618c8f46292a/Specialization/Design/Content/Industry_D0074.json)

## Accepted D0081 — 2027-01-01

负责人确认[洞见突破](Research.md#洞见突破)的多候选规则。若多项直接后续科技同时符合条件，游戏等概率随机完成其中一项。此次将 D0068 的暂定选择方式确认为正式规则。候选条件、每次最多突破一项、按准备先后消耗和连续突破均不变。

Accepted Spec SHA256: `808ad45427672100d4d1067bf2b03a0dd4a20f7c090bdde1ea1b20e474ddf165`
- [Research D0081](Content/Research_D0081.json) SHA256 `9da4fb18daa18ff6b3d418f7ef648c6156efbf27aefdab3905b47c1d756f87f2`

[上一版已接受规范](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/4ac1a40bde09b9394a6dd2ee6452c46b6f401ba6/Specialization/Design/Specialization_v0.1_Design_Spec.md)

## Accepted D0080 — 2026-12-29

负责人批准第一种分行方案。所有己方城市常驻[专业网络](Shared.md#机构与能力如何呈现)，开关状态和宜居度总变化并列。网络名称与该类代价同列，来源城和生效等级另起一行。本城贡献、贸易中心、无接收和待确认各自说明。城市项目与详情开关共用“开始接收专业网络”和“暂停接收专业网络”。仅更新展示和操作入口，沿用[既有玩法](Network.md)。

Accepted Spec SHA256: `69fd1ae3687dd040cb02037cdd29bd6cd8fe71d56488262107983cb6125ddeb1`
- [Shared D0080](Content/Shared_D0080.json) SHA256 `113e1d862efca52fc666332950d561f58af79fddd98e6ae0d1ea5687761a06b7`

[上一版已接受规范](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/fd6051352a623d61176191d872f854bf8bf00926/Specialization/Design/Specialization_v0.1_Design_Spec.md)

## Accepted D0079 — 2026-12-27

负责人确认将 D0063 适用于训练城永久毁灭的情况。只有该城已确认、尚未完成的考察团训练订单作废。原主人没有单位出生或生产完成凭据，且能够可靠排除仍有考察团时，其他文化四级城才可重新训练。单位去向不明时保留全国名额。

已成团的单位沿用 D0061 的永久毁城规则和 D0065 的重新挂靠规则。训练费用、全国上限、见闻及其成功额度归属均不变。见[人文考察团](Culture.md#四级人文考察团)。实施与验证范围见[5D.2](../Status/Specialization_P0_Status.md#expedition-destruction)。

Accepted Spec SHA256: `85d95d963d78a6a518e278fb6a94a8107017e0483d91fea28ca5d581f2e5d957`
- [Culture D0079](Content/Culture_D0079.json) SHA256 `72b7fb47d97cb7ac7136f1dfda2c208244033ff0c49ff85e787e016d2bd119ec`

[上一版已接受规范](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/08d34e26bab7c19716e8c4ea44a42a841f6f0137/Specialization/Design/Specialization_v0.1_Design_Spec.md)

## Accepted D0078 — 2026-12-22

负责人新增规则：

- 每座达到网络来源资格的专业城市，自动获得自身产生的网络效果，不要求商路，不消耗宜居度。
- 唯一例外：科研城享受自身的科研指导，但不将自己计入学术协作的接收城；学术协作强调跨城市的科研合作。

因此NET-007的例外现在有一致依据：来源城已免费享有同级效果，开关没有带来新东西时不计代价。首都仍独有“无需商路即可供其它城市接收”的自身接入。工业沿用三级使用自身模板，结果不变。未来军事网络的旧“不发明免费自接收”措辞被取代。公式与合并规则不变。

本修订不授权实施、部署或实机测试；随B580实施。[网络正文](Network.md#来源城的自身效果d0078)

Accepted Spec SHA256: `26ad9232595e8162a7ef25e7afdafe274231313b9b63a85ff1ab74278546fbab`
- [Shared D0078](Content/Shared_D0078.json) SHA256 `410bc973453a030b48af0e2db01d8e1bd297b778f7881c25ec9e658736e7576e`
- [Research D0078](Content/Research_D0078.json) SHA256 `f5f42fda6727a94769d17d742c78685a055237987eba0aa3b82ee70837c99d81`
- [Culture D0078](Content/Culture_D0078.json) SHA256 `ae947e75d6e67b2d020c1fd42e42770a610d5c703572615e5f23afcc630c5475`

[上一版已接受规范](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/be092f74d24e40f01a5ec0929a30306105360831/Specialization/Design/Specialization_v0.1_Design_Spec.md)

## Accepted D0077 — 2026-12-21

负责人决定D0076未决项：本城已作为来源或中心／首都持有某类网络、开关带回内容不增加任何东西而免代价时，该类在任何用途上都不算经开关接收；它不计作科研四级来源“学术协作”的接收城。其它规则不变。

本修订不授权实施、部署或实机测试；下一步仍为宜居度修改器原生探针（B579）。[网络正文](Network.md#接收代价宜居度d0076)

Accepted Spec SHA256: `1f459a8d21f2df98bdf46856c8e4d075ad0481bd80af37c2926fc6b6004f4f16`
- [Shared D0077](Content/Shared_D0077.json) SHA256 `0b157e1bb3d4b9363fdeb17b18a282865bd138820da4a123ccf36f016e308153`

[上一版已接受规范](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/39c95e318e625d1da89d5fa72774628a9a1b97e4/Specialization/Design/Specialization_v0.1_Design_Spec.md)

## Accepted D0076 — 2026-12-20

负责人决定共同网络改为“贡献＋接收开关”，取代贸易中心→目的城分发接收：

- 每条到贸易中心（首都或商业城）的有效国内商路都贡献，起点城达到该专业来源资格即可；中心被贡献、首都自身接入均免费接收。
- 城市级“接收网络”开关（工作名），默认关闭。打开后，本城发出的每条到中心的商路把该中心可供接收的网络整包带回本城；不含中心自己经开关收到的网络，本城自己的贡献不回到本城。切换即时，无冷却或费用，易主清除；入口在城市项目列表，不进生产队列。
- 经开关接收的每一类网络宜居度−1，按种类去重，即使无实际效果也计。本城已作为来源或中心／首都持有该类、且开关带回内容不增加任何东西（科研无更高来源等级，文化无新文明，工业无新模板或更高效率）时不计，并视为未经开关接收。
- 各专业网络强度公式与合并规则不变。未决：免代价同类是否计入科研学术协作接收城（`DESIGN_DECISION_REQUIRED`，B580前定）。

本修订不授权实施、部署或实机测试；下一步为宜居度修改器原生探针（B579）。[网络正文](Network.md#接收开关经由本城发出的商路接收d0076)

Accepted Spec SHA256: `25202704b2361cb6e73ee43f26301cf21a7f3a8a2ddcba73409ef6eb2a727537`
- [Shared D0076](Content/Shared_D0076.json) SHA256 `f1134e09b1f7bb2475759620bf63ca60af85b02f8f55f0733a9a6f79317f980c`
- [Culture D0076](Content/Culture_D0076.json) SHA256 `de2ca99f399175d76d9fe47c813bbeef076550e59640fb90297d95904c6c5928`

[上一版已接受规范](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/67b1e04dae6757b5724f309c5a1cddc8550f9210/Specialization/Design/Specialization_v0.1_Design_Spec.md)

## Accepted D0075 — 2026-12-20

负责人确认名称并决定网络能力的显示位置，玩法不变：

- 科研四级合并能力正式中文名为“科研基础设施”；科研网络两项效果正式中文名为“科研指导”“学术协作”。英文名仍为工作参考。
- 城市详情的机构列表在一至四级机构下方增设“网络”小节：按网络列出本城实际参与的网络（来源、接收或贸易中心分发），工作名“科研网络”“工业网络”“文化网络”；商业城不设“商业网络”，显示“贸易中心”一行。行内只放简短状态，数值放悬停说明；未参与网络的城市不显示该小节。不放进专业管理容量窗口，该窗口的等级位只用于分配容量。

本修订不授权部署或实机测试；网络小节的实施见 Status B578。[科研名称](Research.md#科研网络学术指导与协作) · [网络小节](Shared.md#机构与能力如何呈现)

Accepted Spec SHA256: `b1bd6b175100e6f7216cf8cac85c93dbc4ddde85afba145897206776d27704dc`
- [Research D0075](Content/Research_D0075.json) SHA256 `e87c80086f497a073cf1f1af8d0d2795090790031a6715b2878bcff7a9070892`

[上一版已接受规范](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/cbf8183be2b37d43d67c47d4defac384c5e39876/Specialization/Design/Specialization_v0.1_Design_Spec.md)

## Accepted D0074 — 2026-12-17

负责人批准专业管理容量的措辞整理，玩法不变：

- 写明三项 B566 实施时负责人已作的决定：界面调整只是草稿，确认后整份一次生效，超出额度或含非己方城市则整份不生效，关闭或撤销即丢弃；己方尚未专业化的城市也可预先分配，容量照常到位，取得专业后按已生效容量计算 ACTIVE；城市易主时原主人的分配立即退回全国额度、余温清零，重新取得后从零开始。
- 各专业正文、Spec 与当前内容中，把“总督离开／调走／不连续驻扎”作为等级下降原因或来源条件的旧措辞，改为专业管理容量撤回或调走。商业内容字段 `governor_active` 改名 `capacity_active`。
- 保留：原生总督点与任命、政府专业中的总督头衔、Neutralize Governor 间谍行动，以及“不按总督就任时间排序”等否定句。
- 军事内容无此类措辞，仍为 D0071。各专业内容的 `shared_contract_ref` 仍为 Shared D0069。

本修订不授权实施、部署或实机测试；运行时已按 B566 实施这些决定。[容量规则](Shared.md#开拓者投资与专业管理容量)

Accepted Spec SHA256: `c418d19854f9454259b928d64a40f5db06ba80052d3137e37f2b576560391a1f`
- [Shared D0074](Content/Shared_D0074.json) SHA256 `34f64d3b0588706c198a24cbc47c011bc2e5aec83ac7a34a600918333fae6c38`
- [Research D0074](Content/Research_D0074.json) SHA256 `796b3bee0fac17606ead954eb1856e6a7f126835632411ef27920dbb0402818e`
- [Culture D0074](Content/Culture_D0074.json) SHA256 `05d1d0ee0e0745dd934ec6919612558eea7194ede8e41ed8b5fde656aaad221f`
- [Commerce D0074](Content/Commerce_D0074.json) SHA256 `98d73e3b9782d2259183b9046b85be34c95149623a3dd5d67ec444b20c6c32de`
- [Industry D0074](Content/Industry_D0074.json) SHA256 `60764f18e7a69902e71d4f56e30309e5692555f3e524b9d2e1846d7fc14545d0`
- [Harbor D0074](Content/Harbor_D0074.json) SHA256 `0bd95de0a3ef2eddbd1f5f03ba5d545f6e9b12a1b5ac67052195821b8e312dbd`

[上一版已接受规范](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/4fd67d1d2de033952f87ffdfe68b27c8e2bf55e2/Specialization/Design/Specialization_v0.1_Design_Spec.md)

## Accepted D0073 — 2026-12-07

负责人参照总督撤离后势力逐渐下降的方式，确定专业管理容量的撤回余温（内部工作名）：

- 撤走的已生效容量转为本城余温，最多4点；撤走未生效的分配点不产生余温。
- 余温从玩家的下一回合起每回合减1点，与容量到位同一时点结算。
- 之后给本城增加分配时，余温内的部分当回合立即生效，其余仍从下一回合起逐回合到位。效果为离开几回合，就需几回合补回。
- 余温不计入ACTIVE，只属本城，不能带到其它城市。
- 撤回仍立即释放额度并当回合降低ACTIVE，由此触发的规则照常执行，余温恢复不撤销这些后果。
- 城市易主时余温清零，原主人重新取得也从零开始。
- 余温及其规则不向玩家显示。

其它容量规则不变。各专业内容的 `shared_contract_ref` 仍为 Shared D0069，其中与本次无关的定义两版相同。本修订不授权实施、部署或实机测试。[容量规则](Shared.md#开拓者投资与专业管理容量)

Accepted Spec SHA256: `bc92f4e78fac6135e8c1efd2f538af85d3d33878c73324d11bb252134011f005`
- [Shared D0073](Content/Shared_D0073.json) SHA256 `497a40c34e7b6f37edc2a88eaf1e4a129058f6ce7f83c3daa262c45a55c28fa3`

[上一版已接受规范](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/e7f14b4606ba218b28381837479d3abe1e929790/Specialization/Design/Specialization_v0.1_Design_Spec.md)

## Accepted D0072 — 2026-12-05

负责人以设计交接确定科研网络重设计与商路方向原则：

- **科研网络**：取代RES-005隔离的鼓舞网络与NET-RC科研公式。科研指导（工作名）：有效科研来源ACTIVE I起，接收城每座合格学院普通建筑Tier≤L时获得+Tier基础科技，L取该城可用最高有效来源ACTIVE，标准四级学院合计1／3／6／10，多来源不叠加。学术协作（工作名）：每个ACTIVE IV来源各自以其网络接收城（不含本城、去重）的学院D之和×0.5获得大科学家基础点数，不分摊、不扣接收城；小数点数实施时调查，不另建账本。保持方向拓扑，不新增永久历史，不随机触发或增加尤里卡；洞见突破仍独立。
- **发展投资**：签约改为来源与目标之间任意方向的有效直接国内商路，无需双向同时存在，间接网络不算；其它规则不变。商业化原有任意方向规则保留，资本投资不变。
- **方向原则**：双边经济关系资格一般任意方向；共同网络接入分发保持方向；改变商路产出的效果由各能力决定（NET-006）。
- **复核标记**：港口通商万邦、集货出洋、舶来采长、久航成业，外交任务商业代表团、海运贸易协定，加 `TRADE_ROUTE_DIRECTION_REVIEW_REQUIRED_BEFORE_IMPLEMENTATION`，分列关系资格、按方向选来源、受益路线；玩法与既有TBD不变。

两项网络能力的中英文正式名称待定（中文工作名为科研指导、学术协作；后者避开外交任务“学术交流”）。本修订不授权实施、部署或实机测试。[科研网络](Research.md#科研网络学术指导与协作)、[商路方向](Network.md#商路方向的三种用途d0072)

Accepted Spec SHA256: `90e9f2d18d98284ea0fa796d3dfb18687a6f2b1715ee208583ed78eabe1c8cee`
- [Research D0072](Content/Research_D0072.json) SHA256 `2d7a8b211b4b80639ab5911a5ec00c09dca4297306e43e30ab5e0672ed911d0d`
- [Commerce D0072](Content/Commerce_D0072.json) SHA256 `6def047776936f082bcf36e7e152f2e356b32514bdc11cc27007e7d3adbb4737`
- [Harbor D0072](Content/Harbor_D0072.json) SHA256 `231a506a9b2150e31c14d0903cbde9342792f1c0046ed39316db7ccf477a47e1`

[上一版已接受规范](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/79f74664280aa2f7aaa17cb88736eb9bbb6a7932/Specialization/Design/Specialization_v0.1_Design_Spec.md)

## Accepted D0071 — 2026-12-05

负责人批准修正共同合同引用：科研、工业、文化、商业、军事、港口现行内容原先的 `shared_contract_ref` 各自停在写成时的旧 Shared 版本（D0028至D0066），现统一指向现行 [Shared D0069](Content/Shared_D0069.json)。军事行伍编制与港口船员编制的二级住房改为直接引用 `lv2_housing`，不再各自重述；港口数值仍待平衡。宗教没有独立内容文件，直接适用共同规则。各内容正文中引用旧 Shared 版本的句子保留为规则来源记录。玩法与 D0070 相同，本修订不授权实施或部署。

Accepted Spec SHA256: `1ffbc55ce1744469ee63115b4df5b4fdaa0164fca86e740622812f4190503cf8`
- [Research D0071](Content/Research_D0071.json) SHA256 `151ffda5b24fa753e3764d46de6ed323996191ad4b02b346c20b549a3757fbc4`
- [Industry D0071](Content/Industry_D0071.json) SHA256 `bf7c9d0a00f3d93b0e36a0dfb0757d3330ee4797f19894380eb2563395941c6c`
- [Culture D0071](Content/Culture_D0071.json) SHA256 `00e40cf76bced44b82854f15663bb6e4b6e09aeb7a44eb1ebcf7311e625e3615`
- [Commerce D0071](Content/Commerce_D0071.json) SHA256 `35fb01299ef893cf1d59ffb576f0434fae9e72355b0c86e0fddbb472dfd7fe2d`
- [Military D0071](Content/Military_D0071.json) SHA256 `fec76e46031ce0d42f0542dd9078686ef20886163ab8b7d1fffc7dc71c50ebd8`
- [Harbor D0071](Content/Harbor_D0071.json) SHA256 `27a1b5a02e3ec8c35a994b7742a31a6b13e405bc64d0546f45c1b605353d39a0`

[上一版已接受规范](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/102fb1892fdb97a220fbf55aede3cc29c7fbd43f/Specialization/Design/Specialization_v0.1_Design_Spec.md)

## Accepted D0070 — 2026-12-05

负责人以设计交接确定商业平衡调整，作为初测平衡参数而非最终结论；并决定所有专业都按新的二级住房规则处理。

- **商业化**：每个合法开启领域 `Gold = Floor((5×E＋0.05×D×X)×M)`，E为玩家当前时代序号（远古＝1），M＝1＋0.005×有效信誉。时代基础按领域分别计入，仍在每领域Floor之内。领域映射与资格、外部来源身份、直接国内商路、最高来源、专家容量与开启顺序、K＝0.05及信誉资格与系数不变。
- **资本投资**：`r = (0.25＋0.01×max(1,D)×max(1,S))×C`，是10回合期限的净利润率，经现有返还公式用于稳健与风险两种模式。本金25%、10回合、稳健返还、风险成功3倍利润、失败返还与信誉、基础成功率、连续失败保护、来源选择、并行、锁定、结算与生命周期不变。后期资本累积在初测中接受，不加上限、递减、财富税或反复利机制。
- **住房**：D0069的逐座二级住房扩展到军事行伍编制、港口船员编制（数值仍待平衡）与宗教圣地阅读说明。

专家基础支持、二级大商人点数、发展投资、资产重组、商业信誉经复核不变。本修订不授权实施或部署。[商业规则](Commerce.md)、[共同二级结构](Shared.md#二级的共同结构)

Accepted Spec SHA256: `b3c0d56fefd9cda4546497358e958ee99a2e6edfebd1b3cbb9af703800ddd5ab`
- [Commerce D0070](Content/Commerce_D0070.json) SHA256 `c275beba235e9ec1918509947d71565ba407aca04460732202862016c41221c3`
- [Military D0070](Content/Military_D0070.json) SHA256 `7002641ab5c0f85bb51319d435c718661d8ca7f5fb549abd93bd91c12cc13be2`
- [Harbor D0070](Content/Harbor_D0070.json) SHA256 `f523039f4cf61d868d2aae302774d007f54f52b3af65381d9367a63846a3a384`

[上一版已接受规范](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36c115f91b1da22b4cd3538322efb47aa9557a51/Specialization/Design/Specialization_v0.1_Design_Spec.md)

## Accepted D0069 — 2026-12-05

负责人以设计交接确定三项调整：
- **共同二级住房**：对应专业区域本体+1住房，区域内每座合格普通建筑各+1住房，同Tier多座分别计算，取消按Tier去重。建筑资格、有效性和区域基础设施深度D不变。四个专业的内容同步。
- **学以致用**：K由0.5上调至1.0，使D1领域即可产出。领域资格、产出映射、D、份额换算（金币3、其它1）、按工作专家计算及合并取整顺序不变。
- **科研四级合并**：科研基础设施与学术主持合并为一项能力，每名工作科研专家4＋D基础科技（S×(4＋D)），学院建筑不再因专家获得额外科技，原生建筑产出不变。合并能力沿用RES_L4_INFRA，工作名“科研基础设施”，最终名称待定；RES_L4_CHAIR退役，四级为合并能力、学术传统、洞见突破三项。此前“待洞见突破实现无问题后再写入”的暂缓由本次交接取消。

洞见突破仍按D0068，本修订不改。跨学科研究K=0.5、学术传统、专家基础支持、工业专家相邻支持及共同二级伟人点数经复核不变。本修订不授权实施或部署。[科研规则](Research.md)、[共同二级结构](Shared.md#二级的共同结构)、[合并候选（已吸收）](Candidates/Research_IV_Consolidation_Candidate.md)

Accepted Spec SHA256: `90a05ad13fa5531b2909e5f067effa827b4788867116200f4e2ae111c0de6de2`
- [Shared D0069](Content/Shared_D0069.json) SHA256 `90cbb737328fa10f824f12747229f44329a0f7d014fa03251a76e95efe60d647`
- [Research D0069](Content/Research_D0069.json) SHA256 `a6f1aa817b2dfc30c4514d99856f9f69ebc2dd611ac1cd0390975739ddf5f701`
- [Industry D0069](Content/Industry_D0069.json) SHA256 `193fe050cfe19f00c5fb7ce531468b6b6824112a6201292607d5804fe321180a`
- [Culture D0069](Content/Culture_D0069.json) SHA256 `956240431d6be16d8c9c8b4ceeb96424d2b9e778c7f349d66aaf0164fb46dbbf`
- [Commerce D0069](Content/Commerce_D0069.json) SHA256 `dffbbcee434565b23084b214926e64893724313dc9bc18627dd063c2242d172f`

[上一版已接受规范](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/57982f9ee4fefdfe66f6b07d4450a0c43c9a1f1b/Specialization/Design/Specialization_v0.1_Design_Spec.md)

## Accepted D0068 — 2026-12-01

负责人确定科研四级第四项能力“洞见突破”。玩家每激活一次大科学家获得1份手稿，删除不给。ACTIVE四级科研城进行一回合准备项目，结算时消耗1份手稿并进入“已准备”，每城最多一份。此后每完成一项科技，检查其直接后续科技：其它前置已完成、尤里卡已触发、可以研究时，自动完成一项（多项随机，暂定）并消耗最早的一份准备。一次科技完成最多一次突破，突破完成的科技照常触发下一次检查。城市易主或ACTIVE低于四级时准备失效。每次突破发原生通知。项目名、手稿不足时的结算和显示位置待定。本修订不授权实施。[科研规则](Research.md#洞见突破)、[可行性调查](../Reports/Technical/Investigations/Insight_Breakthrough/Feasibility_Report.md)

Accepted Spec SHA256: `17a7521875a662e2a37a8bdbe0b8b4e3e89d37b67db30335602fac264aecb410`
[Research D0068](Content/Research_D0068.json) SHA256: `36fbfba07948dfc4dc809ac854e9af25adcbe774a5ef8ce28a1bf81d176b1ed5`
[上一版已接受规范](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/8b8a1dd7efa9149e9b152c602e534dc0a1d9411c/Specialization/Design/Specialization_v0.1_Design_Spec.md)

### 洞见突破补充决定 — 2026-12-01

负责人补充三项决定，沿用 D0068 修订号：准备项目名为“研究手稿”；开始项目时预定1份手稿，没有可预定的手稿就不能开始，取消或失去城市时预定自动解除；状态显示在本城科研机构的该能力下方。原列的三项待定由此关闭。负责人另已决定合并科研基础设施与学术主持，待洞见突破实现无问题后再写入，见[合并候选](Candidates/Research_IV_Consolidation_Candidate.md)。

- [Research D0068](Content/Research_D0068.json) SHA256 `d86ca979722d869f1b7cb791f1ad7276a411da2edd2ae573d9898aecb539c170`
- 规范未变，SHA256 仍为上方所列。

## Accepted D0067 — 2026-11-22

负责人确定“专业管理容量”（工作名）作为决定城市当前专业等级的全国资源。所有来源每授予一个总督点，就另给一点容量。每城可分 0～4 点，允许高于当前潜力预配并逐回合到位。调入从下一回合起每城每回合生效一点，撤回立即生效。当前等级取潜力与已到位容量的较低值，无点时为零级。界面形式待定。实施进度见[当前状态](../Status/Specialization_P0_Status.md#current-authoritative-state)。

Accepted Spec SHA256: `a27c2c90a2dcfec238beecc454320cfecb6f859f82e12aaf2bdd35397e6393c0`
[Shared D0067](Content/Shared_D0067.json) SHA256: `cdd8e0a5adf2021ef8b0cd45730d9b9f2c3c1bbb0b63aa075b146200dbf40d41`
[上一版已接受规范](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0066.md)

## Accepted D0066 — 2026-11-21

玩家败北时单人游戏结束。发展投资签约时目标城已有合格的建设对象，合同涵盖所选区域下一座合格建筑。“两城一直归玩家却永久失去所有合格建筑”没有对应的正常游戏场景。这两项移出合同待办。发展投资在合格建筑完工时正常结束。任一合同涉及的关键城易主或确认永久毁灭时，按原条款终止，后来夺回也不会恢复旧约。[发展投资](Commerce.md#效果与结束)

Accepted Spec SHA256: `43c3e483fb77b275f556aa7e0b57a4820e59873e01c32999c0727d088024f1b9`（[当时的规范原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/f17d8444117fe489e607223e73619cce0aac1eab/Specialization/Design/Specialization_v0.1_Design_Spec.md)）
[Shared D0066](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/f17d8444117fe489e607223e73619cce0aac1eab/Specialization/Design/Content/Shared_D0066.json) SHA256: `cd56809e65ec72e8c803f70c50014949161296b08d76eff39a8366309c207db7`
[Commerce D0066](Content/Commerce_D0066.json) SHA256: `d41bc608bf2381c9f75e0ea2884ca8d7a742a4a7c81194197e0a4de4ccea3a9c`
[上一版已接受规范](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0065.md)

### 施工队文案校正 — 2026-11-21

单人游戏到玩家败北时结束。施工队说明移除了败局后的处置待办，保留失城、夺回及永久毁城时的归属与名额规则。沿用现有设计修订号。此前验收记录中的哈希对应其链接所指的原文。

- [该次文案校正后的规范](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0066.md) SHA256 `a0afe8bfadc3de7c7136596160bcd91d8bf7c0dee47ccdc3adf55ad6124044e4`
- [工业内容](Content/Industry_D0061.json) SHA256 `262082c4f6cf5ab912cda5cd6808bb7540faff8e68fe98d3a01eeac8712d9557`
- [共同规则](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Shared_D0066.json) SHA256 `07576abc589472ff99fbd7ad3d47086533b9b6d9611717b2b7fab9e9de664849`

## Accepted D0065 — 2026-11-21

已成团且归档失效时，以“选择归档城市”取代派遣与任务。玩家选择一座己方文化城后确认。原有免费挂靠、全国名额和各城市分别保有见闻的规则继续适用。[文化规则](Culture.md#来源易主与重新挂靠)

Accepted Spec SHA256: `feea441aafe38687c38d55604ac27ef3c2b4433306e18afa6a51f4cb7ee30d15`
[Culture D0065](Content/Culture_D0065.json) SHA256: `26c1dae7af24111a0cfcfe11e742164beb770a075dfe5890a0fb10d8f4b62ed6`
[上一版已接受规范](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0064.md)

## Accepted D0064 — 2026-11-21

负责人确认五项玩家边界。新签约以该笔交易实际所需的可靠城市和商路事实为据。重组维持原队绑定与保护，意外失队应调查。离图间谍身份不明时不能认定有团，也不能贸然释放全国名额。首次定专业需要可归属的首个合格完工。市中心延建低价建筑以保留有利报价属允许的选择。

正常城市交割、单位生命周期及同构建恢复需要正确处理。可信的异常追查根因；人工反例保留为保护性证据。收窄保护须证明实际依赖与正常路径。该决定没有更改数值、合同或专业历史的归属。[按场景查看实际行为及证据](../Reports/Proposals/Player_Facing_Boundary_Review.md#五项裁定的技术依据)。

Accepted Spec SHA256: `e5b0ced4562c3037b6800e9df2ff45553c9f5eaffb7b01cd79201a9d7573a4aa`
[Shared D0064](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Shared_D0064.json) SHA256: `7c5f07f9ecbc990bc1c75d0f31ada4c50f1e6f68039c7ce892cc9294629634a5`
[Commerce D0064](Content/Commerce_D0064.json) SHA256: `a95d215e6402ad5d8067a2c4fed4cf4605a5247f5308964cf4c7efe3efa8f0ad`
[Culture D0064](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Culture_D0064.json) SHA256: `ce20dff4537e498673db9794e8a7b3cc0ba1d0e7aeeb04ed311ae2b5270eaa15`
[Frozen D0063 Spec](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0063.md) SHA256: `9030433e3cc78a6159164997becabe8865a54f0f1be5abe9b76fdc5d45c30e51`

## Accepted D0063 — 2026-11-21

训练城正式易主后，原主人在该城已确认、尚未完成的考察团训练订单作废。确认没有出生或生产完成凭据，并且能够可靠排除原主人仍有考察团时，其他文化四级城可重新训练。单位去向不明时继续占用全国名额。已成团的单位沿用存续与归档城规则。

Accepted Spec SHA256: `9030433e3cc78a6159164997becabe8865a54f0f1be5abe9b76fdc5d45c30e51`
[Culture D0063](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Culture_D0063.json) SHA256: `8ebb05f816c9cea25e494ea57f2729e7b57184ade092074f038ba8a89c7fb40d`
[Frozen D0062 Spec](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0062.md) SHA256: `5027051c4894ef30d67c9cbd7927ef0ce975ee2a2d1793e347fcf8c874cc9248`

## Accepted D0062 — 2026-11-21

用户确认渔业灯塔、渔市、离岸码头纳入普通港口建筑，共享事实按当前环境的升级链计算；固定 HD 配置中为 T1、T2、T3。D 的公式与上限、标准化模板、发展投资报价规则沿用原决定。官方环境没有这三座建筑。早期 B148 的普通建筑清单使用无 JNR 前缀的类型；B416 统一等级时保留了原有资格差异。本次决定覆盖这三项差异。

本次也对齐了三处已选用的实施范围：B177 仅放大巨作原生旅游业绩、B234 隔离科研网络鼓舞、专用文明已改用美国／罗斯福展示。完整设计目标和历史接受证据继续保留。

Accepted Spec SHA256: `5027051c4894ef30d67c9cbd7927ef0ce975ee2a2d1793e347fcf8c874cc9248`
[Shared D0062](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Shared_D0062.json) SHA256: `f5a7f167f56fcde3986368466beed8ae66c1bae93b2a8492e8e6320e4adf627f`
[Frozen D0061 Spec](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0061.md) SHA256: `52de79223fd0e6c8fcf6bf6aba2614d2fd0fb0f293a629208862a5211d871734`

## Accepted D0061 — 2026-11-20

用户认可[城市易主草案第三节](../Reports/Proposals/City_Ownership_Change_Rules_Draft.md)的三项裁定及实施顺序。城市的所有权真实转移后，和平取得与征服沿用同一分流。原有专业、投资和具名城市历史随可确认的同一城市，经过几个主人也一样。首次接手无专业历史城市，在交割时冻结已完工的合格区域，候选非空由玩家认领，空集等交割后的首次有效完工。已登记未认领城保留原模式与候选。只处理真正交割给各方的城市。城市经可靠事实确认永久消失时，终止该城的专业记录效力。同址新城获得独立身份，自建走首个区域完工，首次取得无历史外城走交割认领。原文明的奇观信用和已兑现成果保留。关键城毁灭使未结资本或发展投资按既有关键城易主后果只终止一次。原玩家仍存续时，存活施工队保留使用权且不占新城名额，考察团失去归档城可重新挂靠，进行中重组目标被毁则绑定团队解散。证据仅限已确认的同一城市、已经完成的交割或永久毁城。位置、城名、单个移除通知和暂时读不到记录均不足以继承或销毁。原主人灭亡但无可靠关键城转移或毁灭证据、发展目标建筑或区域本身失效，两项继续暂缓。

Accepted Spec SHA256: `52de79223fd0e6c8fcf6bf6aba2614d2fd0fb0f293a629208862a5211d871734`
Frozen D0060 Spec SHA256: `782d44e9b5b601ed26f110ea299506f256b87f8f2f7cb267b24632ee9ed7cf39`
[Shared D0061](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Shared_D0061.json) SHA256: `12cf3d8dbc86175aade322112421ce68b73a233d28f68167127d46f330e32dae`
[Commerce D0061](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Commerce_D0061.json) SHA256: `555e16d4e1d75ba68285496122a6b5799a84b8a1d8f76ba04c4e241946a73481`
[Industry D0061](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/33b7a8cf65f6b4cd16453117a5fafd52633c5dd8/Specialization/Design/Content/Industry_D0061.json) SHA256: `030fc379baacc519e7b6b0befa541b775b1657a1562d3b511695da9cff8e733c`（[现行文字校正](#施工队文案校正--2026-11-21)）

## Accepted D0060 — 2026-11-07

用户确认静修院（BUILDING_JNR_HOSPITIUM）和花园（BUILDING_JNR_GARDEN）为T4，作为有效升级链的两项明确例外。数据中心按实际链为T5，合格时贡献5点深度。区域基础设施深度仍封顶10，三层D6与四层D10规则保持。学术主持适用范围仍为T1–T4。

[Shared D0060](Content/Shared_D0060.json)记录这次增量，D0059各专业正文及旧Shared保留为相应版本。共同事实层负责解释升级链、例外、权重及D上限，能力消费已确认的D事实和各自所需的资格。用户批准首片环境装配及原版现代大商人美术替代。实现进度与实机门禁由Status记录。

Accepted Spec SHA256: `782d44e9b5b601ed26f110ea299506f256b87f8f2f7cb267b24632ee9ed7cf39`
Frozen D0059 Spec SHA256: `2ba50adf66bf9251430cec392480a23597848b899a4c785fb0d47d5a0f98ae4f`
Shared D0060 SHA256: `d4ba4cc8ab619cd0364253af3b727c00f592d574206aeebe5252b018695fc1ea`

## Accepted D0059 — 2026-11-04

用户接受Claude分范围复审、C1–C5计划闭合及N1–N3，并明确授权可靠发布→首次正式规范同步（含有限工作流／现行信息A集合）→仅PU01。必要候选及四份原审已发布于`fcf61e2bbbd74394490cbd40af033c3e3529bf3a`；独立远程重取19份内容的SHA256与字节数全部一致。发布／计划闭合不证明运行修复或实机通过。

本修订正式记录OD-1至4、ODP01=B／ODP02=A：正常同构建恢复和首个完整可消费事实幂等对账；会话有界来源见证取代派生网络保存接线及旧标准化冷例外A；可靠负事实先阻严格资格并登记整体对账责任；NET05为严重错误可见的临时no-write，未选择永久旧支付、K-only或清空政策。真实历史／延迟生命周期保护不撤销。

独立信誉叶的窄政策R0仅投影且来源可见，合法Commerce身份退出的信誉初始化与坏记录修复分开。明确取代D0058 SAFE-004一般不可恢复后初始基线许可：可靠确定性重建优先，否则显式阻止受影响不安全能力，有效兄弟继续；新损失／重建／不可逆结果政策另需用户决定。项目资格／结算独立，Crew唯一归因凭据与不重放保持。

Tier取当前环境真实同区域升级链位置；区外、虚拟或非升级门槛不自动递增，工业水磨坊为T1；真实缺链／循环／分支歧义不可静默T0/T1。HD旧Tier仅对照，不拟合旧cap/bump；撤回跨环境固定Tier表方向。D公式、权重、cap及三层D6／四层D10不变。四专业其它数值／公式／资格／归属、A8八时代、原GC保持；当前同步不实施Tier或HD解耦。

[Shared D0059](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Shared_D0059.json)、[Research D0059](Content/Research_D0059.json)、[Industry D0059](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Industry_D0059.json)、[Culture D0059](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Culture_D0059.json)、[Commerce D0059](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Commerce_D0059.json)是后继正文；D0058 Content原字节及[D0058 Spec](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0058.md)冻结。候选退出默认阅读，正式Markdown接管；代码／实机结果及下一授权边界只查Status。后续PU/O、U5、main、部署与历史删除均不在本次PU01授权内。

Accepted Spec SHA256: `2ba50adf66bf9251430cec392480a23597848b899a4c785fb0d47d5a0f98ae4f`
Frozen D0058 Spec SHA256: `da691d7797733f6b689012f0cf2e4721fd3fcf34580b44c1bede396ba0d7cc77`
Shared D0059 SHA256: `b8bdacc9d91b67fa9208a03528346197d6349916ccf026611f73ce5d16eda7b6`
Research D0059 SHA256: `ef438f18fcd15cc106f695b9f76e58b55de3f56a6b6b1dc712d41f0b5a43ebb9`
Industry D0059 SHA256: `e24317fb61ae2bbe77f844a4ac015c97d97dd3345e67ff71b2cc54791cc8b380`
Culture D0059 SHA256: `697b7db40881d8a4662b8160059563e3de4c916b42435a8c1cee374112dbdcd3`
Commerce D0059 SHA256: `adc54b97f7f2220a58275d05f2ae7bb6f7f8d9ea7671c94254858b325fd2acad`

## Accepted D0058 — 2026-10-24

用户U1 handoff明确接受D-1至D-15并修订原推荐值。网络PENDING／UNKNOWN保持已有物理载体，确认资格退出优先；拓扑确认后逐来源confirmed／retained／unknown，不能以旧输出批准新不可逆交易。标准化合并载体整体保持；冷加载不可拆分、部分来源失效而其它必要事实未知时，明确选择**例外A：暂留旧组合值，事实恢复后事件驱动重算／撤除**，接收城自身失效仍立即退出，不永久保留。

D-4保留三项目独立玩法，只抽公共技术机制；UNKNOWN不是取消／完成，不增加周期轮询、全城回合兜底或无变化重试。D-5施工队每次结算需唯一请求／单位／来源／完成凭据，累计差值仅发现遗漏。D-6未知间隔不补计、恢复续计；未知信誉只取消加成，不取消其它合法商业化。D-7单能力隔离，可靠事实确定性重建；已确认永久不可恢复且无其它可靠证据时回合法初始基线，不永久停用／要求玩家处理。实现前须有能力级判据，不凭UNKNOWN、一次异常、次数或时间覆盖原记录。

D-8至D-12及D-15按用户范围记录于A0182／Workflow。D-13改为本地工程检查点、必要原生问题才请求最小实机；无自动部署／main晋升。D-14先新增A8定域评估；评估后用户明确确认全部按8时代统一，原7为用户计数遗漏。启迪E0–8／最高24%，对话X0–8／单次最高40个百分点；扩对应校验／载体，作品池／自身时代／游戏时代额度／城市历史归属不变。城市易主玩法、考察团功能修复及其它排除项保持。S2–S10已授权按依赖顺序推进；Design接受不构成新实机PASS。

[Shared D0058](Content/Shared_D0058.json)、[Research D0058](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Research_D0058.json)、[Industry D0058](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Industry_D0058.json)、[Culture D0058](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Culture_D0058.json)、[Commerce D0058](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Commerce_D0058.json)与当前Spec／实际受影响阅读页同步。旧Content原字节及[D0057 Spec](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0057.md)保留；未列公式、数值、资格、A–G归属与未来范围不变。

Accepted Spec SHA256: `da691d7797733f6b689012f0cf2e4721fd3fcf34580b44c1bede396ba0d7cc77`
Frozen D0057 Spec SHA256: `f5a1f82d9bf7207e50672e3ea3ea108ddbd6527116d99259c81235109239dd1d`
Shared D0058 SHA256: `9423be2a2afd362d96e53c4820a8d0e7aa4fae9d9dd7db01b3bf50c6fe8ff865`
Research D0058 SHA256: `0638d016d3d7a58a8c5665137c118c738a69022ee71c7884ec3ca76a914eed90`
Industry D0058 SHA256: `0f951fb4782f0f1c0805d0abef5305bfd61593db31526c2d291ddc79482ff800`
Culture D0058 SHA256: `767b0ae62b9da92009bd7be9474d5d590f99f20e8ad90cddce6fa7208fdfd07e`
Commerce D0058 SHA256: `7a1bdee459a31910b5540f835069853eda1f435759d06a37c89dbd4fac545d66`

## Accepted D0057 — 2026-10-18

用户在B246实施中明确选择：**取合格候选中的最低理论购买价，界面明确列出报价依据。** 同一区域多个当前合格下一阶建筑不再假设同价；合同仍只绑定目标城市＋区域，完成下一座合格建筑即结束，不绑定报价建筑。

[Commerce D0057](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Commerce_D0057.json)、[商业阅读版](Commerce.md)及当前Spec同步。其它资格、15%费用、+50%加速、名额、完成／易主与暂缓边界保持。B246实现／部署／实机证据分别记录；本条不宣称原生报价或加成已验收。D0056结构化正文及本次冻结的[D0056 Spec](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0056.md)保留原字节。

Accepted Spec SHA256: `f5a1f82d9bf7207e50672e3ea3ea108ddbd6527116d99259c81235109239dd1d`
Commerce D0057 SHA256: `3729ed2a0c81eb5b20982a056f81f06d4e36e980d1358acc35ada4bf6967df19`
Frozen D0056 Spec SHA256: `7b0b1fe6bc8e19d8983201ef0799011636313261489cf1bbeb2c211f18e2c366`

## Accepted D0056 — 2026-10-18

用户明确确认：资本投资S仍使用最高当前有效ACTIVE；多个最高S同级时，优先选择最早建立对应永久机构等级的城市，不按ACTIVE首次达到／总督就任排序；再按稳定City ID／stable key。其它规则全部保留，包括锁定具体S来源、普通资格下降继续、关键合同城市易主异常终止。此澄清不取消来源绑定，不改变收益公式、期限、保护或其它专业。用户另明确授权B241实施；Design接受与本地／实机证据分别记录。

[Commerce D0056](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Commerce_D0056.json)、[商业阅读版](Commerce.md)与当前Spec已同步。D0055结构化原件及本次冻结的[D0055 Spec](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0055.md)保持原字节。

Accepted Spec SHA256: `7b0b1fe6bc8e19d8983201ef0799011636313261489cf1bbeb2c211f18e2c366`
Commerce D0056 SHA256: `8c56fdc71927359443e4a8cf5b423f7d1fec049046380010bf0f544fce39b6da`
Frozen D0055 Spec SHA256: `8548e2c69595a3e49058979968d35c506b2754e2f409ca7fd7fe14299ee4bbaf`

## Accepted D0055 — 2026-10-18

用户确认并授权正式同步附件“Commerce Design Handoff — Commercialization Source Eligibility & Harbor Yield”的两项决定：

1. 商业化来源为本城及任意方向有效直接国内商路连接、持有对应专业身份的其它己方城市。本城免身份要求但仍需本地区域；外部不要求最低ACTIVE、总督、Potential或对应区域，间接网络不算。取对应城市总产出最高者，不求和、不扣来源。
2. 港口商业化输入由Gold改为Food：城市总粮食、非余粮，输出仍为金币。本城港口仍可供源；不修改港口专业既有国际化机制与身份。

明确取代旧“外部来源无对应身份限制”和“Harbor→Gold”。ACTIVE III、专家名额、本地D、0.05系数、有效信誉及逐领域Floor后相加不变；其它商业合同保持。后续实现不应为旧金币输入保留循环拆装carrier、历史采样或通用递归求解；实现与性能验证须另行授权。

[Commerce D0055](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Commerce_D0055.json)、[商业阅读版](Commerce.md)与当前Spec已同步。[Commerce D0054](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Commerce_D0054.json)及[D0054 Spec冻结原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0054.md)保持原始字节。B239仍为旧实现，本轮不改代码、SQL、测试或部署；不宣称新规则实机通过。

Accepted Spec SHA256: `8548e2c69595a3e49058979968d35c506b2754e2f409ca7fd7fe14299ee4bbaf`
Commerce D0055 SHA256: `c2d772724b9efb779ab0fc3bef9b580ba5b97af869ea94a6c1f8dad06300681d`
Frozen D0054 Spec SHA256: `bb55a137c2974cfdc38abb7bdef63a934ef9570935c5c78d135cb7f379310859`

## Accepted D0054 — 2026-10-18

用户明确选择：**商业化每个领域分别Floor，再相加。** 每领域先计算0.05×本地D×最高合法城市总产出X×(1+0.005×有效信誉)，对该领域取Floor，最后合计金币。两个领域各原始2.7时结果为4，而非合计后Floor的5。保留各领域原始值以供解释；不改变D／X／来源／专家容量／信誉／生命周期，不新增额外上限，不将取整外推到资本本金、回款、发展投资报价或其它专业。

[Commerce D0054](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Commerce_D0054.json)、[商业阅读版](Commerce.md)和当前Spec同步；Commerce D0050及[D0053 Spec冻结原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0053.md)保持原样。该Design决定解决B239金币精度边界，不等于原生金币、来源排除或其它商业能力已通过实机。

Accepted Spec SHA256: `bb55a137c2974cfdc38abb7bdef63a934ef9570935c5c78d135cb7f379310859`
Commerce D0054 SHA256: `8da4f16d70a6a47441cfcdefcbe7d169254c08a6f33360c10c54e6e1b917a7b8`
Frozen D0053 Spec SHA256: `d5bdaab7e47155a66b7124cb145144aa25dc9f2233cbeca0fe66c98fd30c95f3`

## Accepted D0053 — 2026-10-18

用户暂行接受：**施工队的基础施工力可以受到适用的原生Production加成，不再要求隔离巨构工程学、奇观政策等倍率，不再阻碍开发。** 锁定的是基础施工力；原生实际进度不必等于该基础值。本次不确定新的叠加公式、不调数值。一级260、其它档位与组建成本、开工锁价、目标、来源／容量／生命周期及余量不结转规则不变。

综合倍率下的投入／产出强度作为未来需要实测的非阻塞平衡点；**未来平衡待办不进入游戏内UI**。界面只说明基础施工力可受适用加成，不再承诺固定最终进度。用户另明确：区域本体的模板购买折扣难以遇到，v0.1不以其实现／验收为门禁；保留Design规则，技术状态在Status记录，不扩大本次实现。

[Industry D0053](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Industry_D0053.json)、[工业阅读版](Industry.md)与当前Spec同步；旧Industry D0052、[D0052 Spec](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0052.md)及B236/B237原始结果保持原样。Design接受不改写以前的实机结果或宣称新包通过。

Accepted Spec SHA256: `d5bdaab7e47155a66b7124cb145144aa25dc9f2233cbeca0fe66c98fd30c95f3`
Industry D0053 SHA256: `7acc70dec753de348653c6ccfa918fb9596070f38dd3f5ff5f8e9e5b70eeac77`
Frozen D0052 Spec SHA256: `fee5f82512a7f37c6bf0d5b86173bcac8bf41bf63203bfe3e0bc1e8092f7602c`

## Accepted D0052 — 2026-10-18

用户批准B237并明确：**一级施工队基础施工力260，不是250；其它相关数值对应更新。** 标准速度150%／140%／130%／120%组建成本为390／364／338／312。II–V施工力420／750／1000／1360及其成本不变；开工锁价、速度／Floor、固定注入不受普通Production倍率放大、来源／容量／生命周期、名字与成熟度不变。

[Industry D0052](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Industry_D0052.json)、[工业阅读版](Industry.md)与当前Spec同步。旧[Industry D0045](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Industry_D0045.json)和[D0051 Spec](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0051.md)保持字节原样。B237实现结果和未解决的原生注入接口限制另见Status；不把技术阻塞写成新Gameplay规则。

Accepted Spec SHA256: `fee5f82512a7f37c6bf0d5b86173bcac8bf41bf63203bfe3e0bc1e8092f7602c`
Industry D0052 SHA256: `9f89e0a0ccaca6af88560e1e3ce3186baa495a951be9371790fe2572f8f55f44`
Frozen D0051 Spec SHA256: `01020901195455d07918b7d3f2ca0c3eb517ad051729640527b8322376db9f3e`

## Accepted Industry formation price clarification — 2026-10-17

用户明确选择：**开工时锁定本次成本，下一队使用新价。** 施工队组建期间N或ACTIVE改变，不重算这一队的成本。仅补齐成本取样时点，不改变D0045既定倍率／施工力／容量／归属，不新增Design版本；当前[Industry D0045](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Industry_D0045.json)、[工业阅读版](Industry.md)和Spec同步，旧冻结原件与历史hash不改。

本条是用户Design决定；B236实现和实机验证仍分别记录于Status。当前Industry Content SHA256：`3fdf0536e2c1d8b124834758f38534c7ce863e630dfd83033e5f7496b1f1375a`；当前Spec SHA256：`01020901195455d07918b7d3f2ca0c3eb517ad051729640527b8322376db9f3e`。

## Accepted D0051 — 2026-10-17

用户在B224实机反馈中明确接受：v0.1艺文采撷只要求目标城市当前仍有至少1件合格文化巨作；不再锁定某一件巨作、槽位、建筑或地块。原作品移动／出售／替换但城内仍有其它合格作品，任务继续；可靠确认全城没有合格作品时取消，不给见闻、不消耗成功机会。UNKNOWN不当作空城。

本条只取代下方2026-10-16具体对象锁定中的**艺文采撷**部分；奇观巡礼仍锁定选定奇观。作品池、任务时长、容量、来源绑定、奖励去重、其它外交失效与生命周期规则不变。已完成类别不应使整个任务面板不可打开；具体已完成条目继续受成功额度保护。

[Culture D0051](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Culture_D0051.json)、当前Spec及中文阅读版同步；[D0050 Spec冻结原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0050.md)和Culture D0049原文保留。本次接受不代表B224已实现新规则，也不授权下一Gameplay批次。

## Accepted target clarification and wording alignment — 2026-10-16

User authorized audit findings1–7 and explicitly selected cancellation when the concrete Expedition mission target becomes invalid. Current Culture D0049 now states: the selected work/wonder is not automatically replaced by another eligible object in the city; confirmed loss cancels without reward/quota, while unavailable evidence is not confirmed invalidation. The Culture reading page is synchronized. No other mission, cost, capacity or lifetime rule changes.

Commerce D0050 maintenance aligns secondary wording with already-accepted rules: lock a concrete S-source only when one exists; absent source remains explicit with S=1. Owner-scoped consecutive-failure protection is resolved, not TBD. No formula, number, maturity or contract-lifetime decision changes. No Commerce implementation authorization.

Current Culture Content SHA256: c8919270580fc785a39661f141d73f0664375c88deb3593377998cb2487a6a74
Current Commerce Content SHA256: 275d97483d96f6893275ce12472ff844343555f7c3071832d1f3467939a17691
Unchanged current Spec SHA256: dbe69006e1243ed6b1316f11faf4f358e4c899332111a2449c4b1148dc1b924e

Earlier acceptance entries/hashes and frozen revisions remain unchanged. This is a clarification and consistency repair, not a new complete Design revision or native acceptance.

## Accepted D0050 clarification — 2026-10-16

用户对D0050交接的四处解读作出确认：
- **资本投资可投领域不包括商业领域本身**；v0.1为科研、文化、工业，未来其它专业一旦实施即自动纳入（规则有意留出空间），未实施前不可投。
- **专业网络**即当前由商路连接形成的国内网络拓扑。
- 发展投资沿用D0045的出发商路、商业ACTIVE IV签约资格与每工作专家1名额，确认无误。
- 发展投资15%费用的**取整方式先标记，实施时决定**。

Current clarified Spec SHA256: dbe69006e1243ed6b1316f11faf4f358e4c899332111a2449c4b1148dc1b924e
Current clarified Commerce Content SHA256: 41bacacd5c8c7893c57526ca67a87ab8d617ba632ed431aa447b575ba07f8c4b

下方同日原接受记录及其hash保持原样，代表澄清前的接受证据；本条只澄清解读，不是新修订，不授权实现。

## Accepted D0050 — 2026-10-16

Acceptance: ACCEPTED / Commerce Design Talk handoff synchronization; implementation not authorized
Acceptance Evidence: 用户提交Commerce Design Handoff（D0045基础上的七项决定）及“发展投资使用理论金币购买价”补充说明，授权正式Design／阅读版／metadata同步及commit/push；不授权Gameplay、SQL、Lua、测试修改、部署或新实机测试。
Accepted Spec SHA256: a4b0bf6a3956723338bfcae4a475a2fc32448df31d6b9546b30eac4aee17643c
Canonical Commerce Content SHA256: a3da62da67e379ef44d3e8d767ef2263f67057ec5290420ac6917ae16d508eda
Previous Accepted Revision: D0049
Frozen D0049: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0049.md)
Frozen D0049 SHA256: 22a7d50b6539c4e3b7762f1a7d4287e64712b6d382b9cd14b5a14ba6b9ca25d6
Content: [Commerce D0050](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Commerce_D0050.json) / [商业阅读版](Commerce.md)

- **商业化：** 系数0.1→0.05，`G=0.05×D×X×M`；X为合法候选（本城及任意方向直接国内商路的本国城市）中该领域**城市总产出**最高者，各领域独立择优；不做区域／建筑／专家／改良／修正归因；商业化金币不递归进入X；与未来港口的相互作用暂缓，不建假想跨专业防御系统。
- **资本投资：** 可投领域为有对应已实施专业的领域（v0.1：科研、文化、商业、工业），不自动纳入宗教、港口等；来源城不需该领域区域；S读同一既有专业网络中该领域当前有效ACTIVE最高等级（非Potential），不新建连通模型；`D_eff=max(1,D)`、`S_eff=max(1,S)`，无来源时S=1，最低值不使未实施领域合格；同最高S的决胜规则保持；并发限制为每商业来源城每投资领域1笔，不同来源城可同域并存，无全国总数上限；本金、期限、收益与结算不变。
- **风险投资失败保护：** 只存连续失败次数n，`P=0.8−(0.8−P_base)×0.75^n`；失败n+1、成功清零、换领域或D／S变化保留n并按新基本面重算、同来源城各领域共享、离开商业身份清零；保护属于来源城及其主人，新主人不继承，原主人夺回时恢复（未因身份退出失效）；与运行合同分开，关键城易主终止合同时不制造失败。
- **发展投资（重大替换）：** 删除固定10回合、P_low／P_high／P_ref、劳动力优化、粮食供养定价模拟、历史生产记录与按生产力报价（仅在D0045追溯）；新机制为比直接购买更省金币但需等待的选择：目标城须有合格区域且下一级建筑当前可建；费用=15%×该建筑**理论金币购买价**（不要求可用金币购买，不以生产力成本替代；取整按现有规则或标出）；生效期间该区域类型建筑+50%建造生产力，持续到完成下一座合格建筑，无固定期限、无退款补偿；绑定目标城＋区域类型＋生效状态；每目标城最多1份（不分领域／来源）；来源每工作专家1名额、出发商路签约资格、与标准化加算、易主终止均保留。剧院广场（HD＋District Expansion）与社区建筑链为实施时检查。平衡说明`f=0.5/(1+b+0.5)`及示例表只作参考。
- **游戏速度：** 受影响的投资机制v0.1只支持标准速度；资本期限、发展定价、重组与信誉积累的其它速度缩放暂缓，不套用科研传承速度规则。
- **暂缓的生命周期边界：** 关键城市摧毁／永久移除；原主人在无可靠关键城转移证据时被消灭；发展投资签约后目标区域／建筑失效。暂缓到v0.1之后，运行时防损坏的保守处理只是技术保护。
- 交接未提及的商业机制、名称与参数全部保留（含资产重组、商业信誉、商业化配置生命周期、资本收益与确认顺序）。

## Accepted D0049 clarification — 2026-10-11

用户对人文考察团训练成本明确选择：**Use the same formula, counting Expeditions separately**。沿用加载规则中的间谍生产基础成本／递增公式，但普通间谍生产次数不计入考察团递增次数。该澄清取代“当前间谍成本”可能被误读为普通间谍下一份报价的解释，不另定固定数值／速度表，也不授权Gold/Faith购买。只澄清原有训练成本条款；其它能力、任务及生命周期规则不变。

Current clarified Spec SHA256: 22a7d50b6539c4e3b7762f1a7d4287e64712b6d382b9cd14b5a14ba6b9ca25d6
Current clarified Culture Content SHA256: 2c8ceaf48909de9e374178b4fbef5985ef8a546e449ee22be5f39806f6e218e0

下方2026-10-08原接受记录及其hash保持原样，代表澄清前的接受证据；本条不是重写旧冻结结果，也不宣称技术实现已通过实机。

## Accepted D0049 — 2026-10-08

Acceptance: ACCEPTED / Great Works Inspiration current-era city-wide GPP percentage; implementation/native validation pending
Acceptance Evidence: 用户本轮Design Handoff明确接受完整新机制，授权正式Design／阅读版／metadata同步及commit/push；不授权实现、原型、测试或部署。
Accepted Spec SHA256: b3feaf64de02bfd9310b60a91544d998c147a041f5e32515bac8a183e29cd22a
Canonical Culture Content SHA256: 3515cdb4c5639407222ebc09eb2271b8f5704893cfd356129a627f4440186ad1
Previous Accepted Revision: D0048
Frozen D0048: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0048.md)
Frozen D0048 SHA256: 2edf9900e847e36968b8bfb4ac7e5237718ea2c679bcd122913f7239ad8254e0
Content: [Culture D0049](Content/Culture_D0049.json) / [文化阅读版](Culture.md#巨作启迪)

- 本城当前不同合格巨作时代E=0–7，所有伟人类别+3%×E，0至21%；大作家／艺术家／音乐家不再排除。既有ACTIVE IV与作品池／时代定义保留，不按D／作品总量，不增加独立项目／计时器／永久积累或历史最高覆盖。
- 明确取代旧CUL_L4_INSPIRE、GPP_K0.1及其非文艺映射；旧方案的Floor备选不迁入新设计。既有调查及原生反证保留，小数基础写入不等于有效收益；新百分比也未获得技术PASS。
- 本城全类别承载、各类别覆盖、小数累计、现有倍率叠加、馆藏更新和失城／夺回／读档仍待验证；不假定同一加成池。+21%为用户有意选值，不擅改1%／2%或额外cap。
- 时代对话、风雅熏陶、意义延展、人文考察团及其它专业规则不改；v0.1优先级不变，投资提交更新传播计划仍未授权。旧D0048 Content及Spec原文保留；没有代码／测试／运行包／main／部署变更。

## Accepted D0048 — 2026-10-05

Acceptance: ACCEPTED / Meaning native theming provisionally allowed for v0.1; Balance pending
Acceptance Evidence: 用户B165反馈“主题化可以接受，先Mark，需实机Balance”，确认图5重新启用Meaning后拍摄，并明确“授权实施第一批”合同同步与证据收口。
Accepted Spec SHA256: 2edf9900e847e36968b8bfb4ac7e5237718ea2c679bcd122913f7239ad8254e0
Canonical Culture Content SHA256: 8df7841e42a686ab4ba737e17cb32dd00e3db2dbd9fc83d535ba7c579a9bbe9b
Previous Accepted Revision: D0047
Frozen D0047: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0047.md)
Frozen D0047 SHA256: 8b38c4f5d81a1b6d219fecc2e43e8dd6da6ed314d064953532447448f95d149c
Content: [Culture D0048](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Culture_D0048.json) / [文化阅读版](Culture.md)

只取代D0041／D0046中Meaning主题化排除：追加按原生主题化规则作用，v0.1暂行许可，Balance待实测。Dialogue仍只放大作品原生产出、不放大Meaning；K0.5、逐域Floor→同yield和→W作为主题化前基值，份额、九域六产出Design、作品资格、ACTIVE IV及城市历史不改。没有新倍率、cap、补偿或其它公共倍率豁免；B165所测×2不是普适固定公式。

原生文化平加运行隔离保持、Shared／其它专业Content不改，旧D0046与D0047 Spec原件冻结。同期B165第一批只复核生产读数与真实进度、不从110×1.2猜20%来源；剩余正旧AUTO／精确追加结算用既有包一次最小对照。没有Mod／tests／GC／main／部署或自动writer／M实施；新Design接受不提升未测native门禁。

## Accepted D0047 — 2026-10-04

Acceptance: ACCEPTED / Government current baseline and dedicated-blank-civilization scope
Acceptance Evidence: 用户完整市政Design Talk明确要求将本轮规则同步为当前Design Authority，替换旧Government，不实现／不扩展其它专业。
Accepted Spec SHA256: 8b38c4f5d81a1b6d219fecc2e43e8dd6da6ed314d064953532447448f95d149c
Canonical Government Content SHA256: d915e2d0c43f8c73e6d4a47f327d58df6ea68308efb3a7686b65a52296852fa4
Previous Accepted Revision: D0046
Frozen D0046: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0046.md)
Frozen D0046 SHA256: 3ed49ed7f047e7e02fd35d0bf1451fd6d75a41878349d4517c8c3cd10770cc09
Content: [Government D0047](Content/Government_D0047.json) / [市政完整阅读版](Government.md)

- 接受国家治理中枢定位，治所／内政司／典制院／国策府，基础市政支持／政令通达／兼采诸制／政制取鉴／多元统筹／因时制宜／治理效能七项能力。逐栋完整生产回合研习标准速度1／2／3T（补两栋2／4／6T、总12T），只吸收持续效果、不重复一次性奖励；Legacy最多1项，无槽、可重选、同政体／超Tier失效。
- 明确取代旧GOV-001自动免费同Tier另外两栋、GOV-002 Potential永久头衔、GOV-003 `W=min(ACTIVE,Government Tier)`、GOV-004 Loyalty网络及旧OPEN-03值。新槽位按当前不同非市政ACTIVE IV类型N；免费重配每回合首个主动完整配置一次，原生免费机会保持。
- 内政司／政制择用仍Placeholder；折扣未定，治理效能每Tier1个百分点为初测候选、非最终平衡。已完成制度学习不因临时Governor／ACTIVE清除；精确Identity／Owner／当前效力／未提交项目及Legacy配置生命周期保留TBD，不统一所有资产。All Yields精确范围及多市政来源组合等未声明处不猜。
- 与现行ELIG-001/002/006、ID-001、COMPAT-001的旧载体描述存在实质冲突，按本轮最新用户决定取代：**当前计划只向专用白板文明开放**，无需默认兼容所有原版／Mod文明与领袖能力叠加；未来AI／其它载体／多人可能性仍需单独授权，不构成当前支持承诺。enabled过滤与非支持Owner休眠不变。
- Government仍FUTURE／OUT_OF_V0.1；Research／Culture／Industry／Commerce当前实施范围不扩。独立Canal与国事访问未来交互不改，社区D／娱乐文化网络／海空军衔接未决不动。Culture D0046与其反证／技术门禁保留；导航原先残留D0045／七域文字纠正为已接受D0046，非再改Culture Gameplay。
- D0046 Spec逐字节冻结；其它Content与历史原件不改。只维护当前Authority／Status／manifest元数据及已审阅文档hash，不加入Government正文到文化任务默认context；B163.190原生待验／当前receipt／GC保持，无Implementation、部署或下一专业设计。

## Accepted D0046 — 2026-10-04

Acceptance: ACCEPTED / Meaning-only Culture domain restoration
Acceptance Evidence: 用户“把文化再加回来，然后授权实施”。仅恢复Government Plaza／Diplomatic Quarter→Culture；当前九域六产出，取代D0043暂排。
Accepted Spec SHA256: 3ed49ed7f047e7e02fd35d0bf1451fd6d75a41878349d4517c8c3cd10770cc09
Canonical Culture Content SHA256: ce8a1ec8b6cbef511d2ae88988bfa0c772f76d9c646ea1d6f32f02a9d279d4cc
Previous Accepted Revision: D0045
Frozen D0045: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0045.md)
Content: [Culture D0046](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Culture_D0046.json) / [文化阅读版](Culture.md)；其它专业、Shared原件不变。

K0.5首测、逐领域Floor→同yield相加→W、份额、作品资格、ACTIVE IV、Dialogue／主题化不放大追加均保持。用户同时授权单城六产出最终值原型；不等于正式全城cutover或原生收益已通过。[B155/B157文化反证](../Status/Validation/Results/Specialization_B157_Modifier_Comparison_Native.md)保留；多片Production失败不能证明Culture单片共存已解决，技术门禁独立记录于[当前切片](../Architecture/v2/P0_L2_Meaning.md#当前切片与停止点)。没有新名称、数值或其它玩法变化。

## Accepted D0045 — 2026-10-03

Acceptance: ACCEPTED / Industry source-bound efficiency and Culture first-test closure; original-capital reform Future only
Acceptance Evidence: 用户完整Industry／Culture／原始首都未来改制Design Talk，明确授权正式同步；D0044已应用职责保留，不Implementation、不部署、不修改main或冻结原件。
Accepted Spec SHA256: 667faae6365637e91211009fae42ba51149de0856ace74568425b28b42f2db00
Canonical Industry Content SHA256: 5619165405b68c84f19ee7d141d4b7eb967201c0be0fd86293778eec49b45e3b
Canonical Culture Content SHA256: 1ddff9df63abddccbbced9a30c326b5d1af9c29a7e02992fd1a22e9c73943a9c
Canonical Shared Content SHA256: 104f28e604d45330e676549e4ce8c54c75ab7ee7625c3802629a95c639775516
Canonical Commerce Content SHA256: 5f4857256c381212dbec391665ee0f200e9389f385c4821073e98230cb7d366f
Previous Accepted Revision: D0044
Frozen D0044: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0044.md)
Content: [Industry D0045](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Industry_D0045.json) / [Culture D0045](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Culture_D0045.json) / [Shared D0045](Content/Shared_D0045.json) / [Commerce D0045](Content/Commerce_D0045.json)
Review: [覆盖、六项旧规则取代与真实剩余](../Historical/Design/Reviews/Industry_Culture_Future_D0045_Review.md)

工业每模板只在实际持有它的有效来源中分别择最高建造／合法购买效率；Faith与Gold正式同等合法渠道，不新增购买权。研习明确与Dialogue同完整1T事务、以IV资格取消／重做，不清成功L；最终整数Production／Gold／Cost使用Floor，不外推Commerce或GPP。D0044全部职责与首测值保留：III10%／0、IV每L两项+2个百分点，III150%、IV按N1／3／6为140／130／120%；III I–III／IV IV–V无E门槛，巨构仅正常城市Production，固定施工力注入不受buff且不溢出。专业单位不可捕获／转Owner，保护回归原生接口仍Technical；专属事务退出优先。

文化对话无额外cap；考察成本等于当前Spy Production cost、全国现存最多1支，K_T=2个百分点／份仅来源城市整城Tourism；风雅1、Meaning0.5及Gold份额3、启迪0.1基础GPP（无Design逐项Floor）、标准任务2T／部署另算、K_C1保持。D0042城市见闻／有效自身文明过滤／任务取消及重挂靠完整保留；首测不等于最终平衡。

原始首都实体一次权利、三阶段各完整1T、第二阶段锁候选／第三阶段重验切Identity保留Potential并消费、普通中断前置保留与完成前易主全清，完整保存为FUTURE／DESIGN_RECORDED／NOT_V0.1_IMPLEMENTATION；外交暂排复审、Civic允许、名字占位。没有当前计划、milestone或runtime任务。

旧D0044／D0043／D0042 Content与Review原件不改，Research／Military／Harbor及其它未来未列规则不变。Authority／当前P0-L2C仅直接对象revalidation：Meaning能力／K／作品池／七域／倍率及四个Shared输入对象相等；Dialogue只改变accumulation无cap，B159固定诊断不消费新规则。B159.186／modinfo186及待验停止点保持，无新本地玩法／原生PASS，不部署、不授予下一Implementation。

## Accepted D0044 — 2026-10-03

Acceptance: ACCEPTED / Industry v0.1 responsibilities and initial test values; Design sync only
Acceptance Evidence: 用户Industry Design Talk及明确确认“保留四级门槛：三级150%，四级按奇观数折减”；要求同步当前Authority／阅读版，不实现。
Accepted Spec SHA256: c5e44a10015af9d0f390953479d376b1ffd5d9bcd01ed3821ccb83d6bd439010
Canonical Industry Content SHA256: 4381a35bc545d316a83fc62145d68c0e9d4859442e1da55a7cb4a6d7e9c15557
Canonical Shared Content SHA256: a39e938d128d6ef3531487902bdf213fd38696a52a3431f33218a3524a9089f7
Previous Accepted Revision: D0043
Frozen D0043: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0043.md)
Content: [Industry D0044](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Industry_D0044.json) / [Shared D0044](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Shared_D0044.json) / [工业阅读版](Industry.md)
Review: [覆盖、取代、保留与真实剩余](../Historical/Design/Reviews/Industry_D0044_Review.md)

三级标准化基础建造10%／Gold0%；四级文明工程传统E供本城完整1 Production Turn研习L，成功每层两项输出各增2个百分点。L属A城市历史，III保留但只输出基础，IV恢复全L，跨Owner E<L不回退，E只限制新增。工程实践仍IV，以N1／3／6降低组建成本倍率150／140／130／120%，不强化标准化；III I–III、IV额外IV–V，无E门槛。巨构只加速自行生产旧时代奇观，时代差1／2／3+首测10／20／30%封顶；施工队固定min(锁定施工力,剩余Production)，不受任何普通生产buff放大，余量不溢出。全部新数值为v0.1首测，名称候选／未提交研习／技术边界分开保留。

模板、网络并集与最高来源、容量2及来源易主／夺回、原速度／基础施工力Floor、商业发展投资百分比加算不变。Culture D0043／Commerce D0042／Research D0040／Military与Harbor D0037原件不变；当前B158.185及P0-L2C原生待验不变。本轮不Implementation、无Mod／GC／main／部署或玩法测试，不授予下一能力。

## Accepted D0043 — 2026-10-03

Acceptance: ACCEPTED / v0.1 Meaning-only scope deferral; Design sync and next-batch plan, no runtime implementation
Acceptance Evidence: 用户明确“暂时采用忽略市政/外交的方案，这些技术留着后面再实现，不阻碍v0.1”，要求记录并给下一步计划。
Accepted Spec SHA256: 46d1e7f17ade47da5f394e1cb0400a87ff22baf8ce225e29616517dddd4705cb
Canonical Culture Content SHA256: 748c816685e6258e025ea1dd0c31b16cef9eae7a84b37afa3ce52aaa347c1c37
Previous Accepted Revision: D0042
Frozen D0042: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0042.md)
Content: [Culture D0043](Content/Culture_D0043.json) / [文化阅读版](Culture.md)；Shared／Research／Industry／Commerce原件及其当前revision不变

意义延展仅暂排Government Plaza／Diplomatic Quarter，当前七域输出Science／Production／Gold／Faith／Food，无Culture或Tourism追加。Shared完整映射与其它consumer／专业规则不删；K0.5首版值、金币份额3、逐域换算后Floor→同yield相加→乘W、作品资格、ACTIVE IV、独立追加和D0042生命周期保持。

[B154/B155文化技术档案](../Reports/Technical/Specialization_B155_Meaning_Culture_Path.md)、[B157实例进入／退出PASS与Culture增量FAIL](../Status/Validation/Results/Specialization_B157_Modifier_Comparison_Native.md)保留原件。未来可靠路径再经用户确认恢复，不宣称Culture永久不可行，也不把排除两域当作其它五yield／recipient／倍率／结算已通过。只同步Design与[P0-L2C下一最小计划](../Architecture/v2/P0_L2_Meaning.md#下一批计划--p0-l2c-七域五产出门禁)，该计划仍PLANNED_NOT_AUTHORIZED；source/live B157不变、无Mod/GC/main/部署变化。

## Accepted D0042 — 2026-10-03

Acceptance: ACCEPTED / Named A–G lifecycle closure; Design sync only
Acceptance Evidence: 用户本轮E/F/G及A–D补充handoff，要求同步正式来源，不实现；用户继续B155实机测试。
Accepted Spec SHA256: 1bcb4310381236055a465b79d1344616c1306cebf53899694a12c396f8527311
Canonical Shared Content SHA256: f5250c5d160e992ec8049d99b70f67ed1e9e1cc09f04512ad086da3b6fc66ee1
Canonical Industry Content SHA256: 9548e7c079704f8f749f6f02863f074a1955befc217fb75a95e5e327e8f41845
Canonical Culture Content SHA256: 62351cb7ec167ff5b70ab6c1a637d616a41e58a267648320243c5bc3d3f3278f
Canonical Commerce Content SHA256: 8af0f3f8f774b6ba1aee3d270938bfe12b1f4c0d0bc8b51525cfe57cce664e1a
Previous Accepted Revision: D0041
Frozen D0041: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0041.md)
Content: [Shared](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Shared_D0042.json) / [Culture](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Culture_D0042.json) / [Industry](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Industry_D0042.json) / [Commerce](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Commerce_D0042.json)；Research D0040不变
Review: [接受、替代、T1–T11及真实剩余](../Historical/Design/Reviews/Long_Term_State_D0042_Review.md)

未提交Dialogue取消无历史／成功额度／半进度；考察团来源易主中止任务、原Owner保留并免费重挂靠。商业化选择栈容量不足暂停不删、恢复按顺序，身份退出或易主清空；纯派生当前重算。工业队来源易主存续、当前Owner容量2与夺回复计明确；重组队生命周期随目标事务，训练来源易主不终止。Settler确认视为原子完成，中间窗口是技术而非Gameplay TBD。

A–D重申、D0041固定追加与现有参数／名称成熟度保留。hidden protection本身跨Owner与基本面组合等真实剩余不类推。旧Content及D0041 Spec冻结原样；无Mod／runtime／GC／main／部署变化，不授予新实施，B155测试不扩成生命周期验收。

## Accepted D0041 — 2026-10-03

Acceptance: ACCEPTED / fixed Meaning additions; minimal technical prototype first
Acceptance Evidence: 用户最新明确“先测出技术原型，然后先按照都不放大来实施，但是保留技术档案供未来如果设计变化更改”；覆盖本轮较早主题化包含追加的建议。
Accepted Spec SHA256: c0f65456ccee1ed36f0f42a031652fbb6d931e2fdf0fd0df2a80a718a5492838
Canonical Culture Content SHA256: 6f93bce9213f854f89d234ae936c1e8809b167a62c1a72f9ebcf567d636ced64
Previous Accepted Revision: D0040
Frozen D0040: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0040.md)
Content: [Culture D0041](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Culture_D0041.json) / [文化阅读版](Culture.md)

意义延展追加按既有逐领域Floor／同yield相加／乘W固定计算，Dialogue与theming均不放大；市政／外交追加Culture也不是native来源。作品原生产出照常使用自身倍率。用户较早主题化包含追加的设想保留为未来选项，不与当前规则并存。其它公共倍率的豁免不自行推断。

不改系数／份额／领域／作品资格、D0040生命周期或其它专业。D0040原文与Culture原件冻结；授权先完成可撤销单城技术原型，native门禁仍独立，正式六yield／all-city／global旧GWA cutover未授权。[调查、原型及未来参考](../Architecture/v2/P0_L2_Meaning.md#平加共存与主题化技术原型)记录静态与实机边界，不以Design接受替代接口证据。

## Accepted D0040 — 2026-10-03

Acceptance: ACCEPTED / Long-term state lifecycle A–D; Design sync only
Acceptance Evidence: 用户确认附件Commerce / Long-Term State Lifecycle A–D Design Talk，要求正式同步具名城市／文明历史、信誉及合同主体断裂，不实施，不补E/F/G。
Accepted Spec SHA256: 596a96ed6d6cd103c68d4216bb4e0c01c0ff41942366bffe8228ea55f7dd066a
Canonical Shared Content SHA256: cee0bb6d4876ae9ddba5769bf1e23a8b3ef696ab059ff0427887c60d33c7fa4b
Canonical Research Content SHA256: 8eff5187204612bdc36f0294098bfa12f73b774b2c87e91133342bcd22f0c138
Canonical Industry Content SHA256: fac58b6ff3d5c6c3354a1345ecffcd7956d014a0583758d59504d192eab47d64
Canonical Culture Content SHA256: a3f58f2b2ca7e37e030a7cc6d014e15c3b058d4fedab8b010c3e0e08a2eb0b44
Canonical Commerce Content SHA256: 44f6ee424bb6454cf1fb06a540d6ee4a20067bf01923592138fcfeda71b70f8d
Previous Accepted Revision: D0039
Frozen D0039: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0039.md)
Content: [Shared](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Shared_D0040.json) / [Research](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Research_D0040.json) / [Industry](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Industry_D0040.json) / [Culture](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Culture_D0040.json) / [Commerce](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Commerce_D0040.json)
Review: [关闭项、替代与未讨论边界](../Historical/Design/Reviews/Long_Term_State_D0040_Review.md)

明确A城市历史随城、B实际完成文明信用不转移、C信誉依持续Commerce Identity且Owner无关、D合同关键城市易主异常终止。取代文化见闻原Owner分账及工程实践完成Owner限制；资本锁具体S来源、同S最早达级／稳定tie及UI。学术传统跨Owner随城决策关闭，D0036模板四分保护及D0039重组征服例外保留。

现有公式、数值、名称及未变对象保持原成熟度；城市消失／发展目标非法等本轮未讨论情况与E/F/G剩余边界不补。Military／Harbor、三处未衔接设计及当前四专业／单人范围保持。B154直接Meaning／Shared8个选中对象逐对象相同，当前原生待验与停止点不变；不改Mod、部署、GC或永久账本，不授予下一批实施。

## Accepted D0039 — 2026-10-02

Acceptance: ACCEPTED / Commerce v0.1 formula, initial balance and scoped Legacy closure; no implementation
Acceptance Evidence: 用户明确附件商业Design Talk收口作为新的Design Authority，要求沿用机构/能力与主体，只关闭本轮决定项，不补未定值、不倒改历史。
Accepted Spec SHA256: edf0d66fd0bb58ea5e6d51c2dc391ae0c5e32367c7795b98706a18dae5a43311
Canonical Commerce Content SHA256: 77f4206158e07d0c0df0444cc4cdc6f1289bc4ccb9b58207fe34ed580a105f92
Previous Accepted Revision: D0038
Frozen D0038: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0038.md)
Content: [Commerce D0039](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Commerce_D0039.json) / [商业阅读版](Commerce.md)
Review: [关闭与精确剩余边界](../Historical/Design/Reviews/Commerce_D0039_Review.md)

五领域商业化与0.1DX/信誉公式、资本本金25%/标准10T/DSC回报/风险概率及失败递推、信誉R0–40/身份消失清零、发展10T/+50%/地块参考报价/专家容量/目标域唯一/标准化加算、已签合同source资格下降连续执行、500P团队/保护败退/无删除与REALLOCATING征服半成品销毁已接受。首版数值可Balance调整，不等于最终平衡或原生接口通过。

Shared D0035、Research D0031、Culture D0038、Industry D0036、Military/Harbor D0037机制不改；Spec PROG-011只加入用户已确认的商业重组征服例外及正常继承引用。资本/S精确资格、同域并发作用域、变化基本面保护、X聚合、发展参考态与无解、其它速度及一般Ownership仍按content精确登记，不重新打开已定公式。当前B152文化L2B等待native不变；无运行代码、部署、main或后续Gameplay授权变化。

## Accepted D0038 — 2026-10-02

Acceptance: ACCEPTED / Culture Meaning Extension per-domain Floor amendment; implementation and balance validation pending
Acceptance Evidence: 用户明确“每领域分别floor，之后同yield相加，最后W”；仅意义延展采用此取整例外。
Accepted Spec SHA256: 128af123ee3c1ae0faf9a24d789fd602e886973868605f865afdd13de29bd8ab
Canonical Culture Content SHA256: 3296ddf8037f250fd46a51e00bf51f8d98e41cb7073db69fb2269e8faac4383e
Previous Accepted Revision: D0037
Frozen D0037: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0037.md)
Content: [Culture D0038](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Culture_D0038.json) / [文化阅读版](Culture.md)

每个合格领域先floor(0.5×D×该yield份额)，再合并同yield的每件追加量，最后乘合格巨作件数W。意义延展K0.5、金币份额3、领域/D/作品资格及原生产出倍率不放大追加值的合同保持；GPP与其它能力不继承此例外。D0029与D0037原件冻结保留，旧Shared引用不顺便改。没有接受其它primitive或宣称两个接口门禁通过；本记录不扩大已授权P0-L2B单城门禁原型，正式六yield/全局旧GWA切换仍未授权。

## Accepted D0037 — 2026-10-02

Acceptance: ACCEPTED / Harbor future baseline and Military naming-only amendment
Acceptance Evidence: 用户明确将完整Harbor Design Talk作为当前基线，要求替换旧条款并同步行伍编制/战地勤务；候选命名、Balance与Technical不擅自冻结。
Accepted Spec SHA256: 2108535871d901179fd82c1c296b66b93ec8f3f784617add4cc41057b7c8b1b9
Canonical Harbor Content SHA256: bb7e02bf42efd156a8f8f214e73f593ff72fe1a1ae09fbfed59fcdf750bab7d0
Canonical Military Content SHA256: 760c3a1cabd7d333a7a3d3c445695c8843eb175fcca01a7031736368eb2f98a7
Previous Accepted Revision: D0036
Frozen D0036: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0036.md)
Review: [接受、取代与未决边界](../Historical/Design/Reviews/Harbor_D0037_Review.md)

接受完整海运商业/海军双线及同级双机构、当前Military镜像；旧Actual出口、+15%XP、III领悟、驻扎和海军动员退出。不额外设Network；经营进度暂停而已得容量不因Governor/暂失ACTIVE撤回，其它Legacy不推断。Military仅两处正式改名，原D0034机制保持。当前v0.1仍仅四专业，B148文化待验及计划权限不变；未实现Harbor、未改运行包、未部署，未改写旧冻结原件。

## Accepted D0036 — 2026-09-30

Acceptance: ACCEPTED / Industry template city-experience reconciliation
Acceptance Evidence: 用户明确“可靠保存模板历史∪当前存在的合格建筑”，随后授权模板生命周期补齐；Codex记录，无自主Gameplay补全。
Accepted Spec SHA256: 8e2bbe116f4ce83583b456c61f0def2e3960abf0eb6f52c61926d08e7ecabb4c
Canonical Industry Content SHA256: a9b95d484528136bea8673d5ebc1236ab04634547b6521c61d5774f871d4bdac
Previous Accepted Revision: D0035
Frozen D0035: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0035.md)

新增IND-TEMPLATE-006：合法首次工业身份、确认同城夺回时局部同步；外方新增现存建筑可补录；可靠历史不反向删除；空账本≠缺失账本，缺失/损坏历史不得伪装首次初始化。不追溯未观察且已消失的外方建筑，不扩大AI职责、目录或效率参数。其它专业与Shared不变；D0032工业原件保留。实现/实机状态另见Status，Design接受不等于游戏验收。

## Accepted D0035 — 2026-09-20

Acceptance: ACCEPTED / Shared semantic clarification and consumer confirmation; no new Gameplay formula
Acceptance Evidence: 用户以D0034为基线确认Absolute Infrastructure Depth、不引入Relative Completeness、consumer矩阵与catalog分离，授权最小术语修订。
Accepted Spec SHA256: be4452d0c48d221da5097def108b830a2a252b55cf1b8d3702e20db45bd77ef5
Canonical Shared Content SHA256: f690053a45d54f702468180d0d957444b411c5f7ab7bd3656800e875c91b19a1
Previous Accepted Revision: D0034
Frozen D0034: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0034.md)
Review: [Shared语义与consumer审阅](../Historical/Design/Reviews/Shared_D0035_Review.md)

正式中文“区域基础设施深度”；公式min(10,ΣTier1/2/3/4)不变，三层D6与四层D10均为有意允许的结果。旧profession Shared_D0028引用按当前Spec语义覆盖，原文件及Military_D0034不改。Catalog缺口独立登记，既有P0-A PASS不扩展。未实现、未改runtime/main、未部署；不进入P0-B2。

## Accepted D0034 — 2026-09-20

Acceptance: ACCEPTED / Military comprehensive-training structural amendment; conversion details deferred
Acceptance Evidence: 用户F–F8确认Breadth→Quality和Depth→Training Efficiency，绝对D而非相对完成度；具体Production转换、汇总、cap、速度、兵种与购买适用未定。
Accepted Spec SHA256: 3554bb9b6ad956580db01e399f34bc9eb8992b754ad1dd5be2e58f1ee9d44fae
Canonical Military Content SHA256: 0c5ea293621f8cd22f6b3e14969801a65a65548bae49bd073a2d747bb0a845ad
Previous Accepted Revision: D0033
Frozen D0033: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0033.md)
Review: [综合训练双层结构](../Historical/Design/Reviews/Military_D0034_Review.md)

T1永久+1CS/领域且最多5不变；相同五领域的基础设施深度增加本城训练效率，T1-only无深度收益、T2阶段开始，三层D6和四层D10差异为预期。不新建Ability或Shared指标，不自动推导D>=3精确门槛/线性公式/购买折扣。其它Military规则、Shared、四专业及runtime不改。历史D0033保留。

## Accepted D0033 — 2026-09-20

Acceptance: ACCEPTED / Military DESIGN_FROZEN; Balance/Technical/Legacy pending
Acceptance Evidence: Military redesign brief and five user replies: land/provenance eligibility; permanent birth buffs and same-ability max; whole upgrade line; per-disconnected-network command; ACTIVE takeover events.
Accepted Spec SHA256: 5ea3f31eeaddbfdb9d14f1c063b6ed44362ad34eecf661182230b7d62aeeeb8f
Canonical Military Content SHA256: 8956f9230f20610cb7cc5953fbb90fefad132cb659e8f84437dbabc6105aff3d
Previous Accepted Revision: D0032
Frozen D0032: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0032.md)
Review: [Military freeze](../Historical/Design/Reviews/Military_D0033_Review.md)

旧II15%XP、III5F5P、驻扎训练与全国自动送兵pool退出当前Military；Insight旧算式保留但E改出生锁定，不再持续读取来源城。其它四专业、Shared与历史内容不改；不实现、不部署、不扩展P0。A0161尚未适配Military新设计；旧P0上下文显式标记待复核，不伪刷新hash。

## Accepted D0032 — 2026-09-18

Acceptance: ACCEPTED / Commerce DESIGN_FROZEN; explicit deferred items retained
Acceptance Evidence: 用户Commerce冻结正文及明确边界回复；Industry来源容量2、Culture Hybrid D批准。非用户接受的Red Team意见未采用。
Accepted Spec SHA256: d6abded36a2036b73d691ecdb5bf44432beb36875646a307ba25c117b98244b9
Canonical Commerce Content SHA256: deef125d3c12b25830fb6b1e9ce9c0a6ae510b7e5c143f03cf8b8c70c4d1ba75
Canonical Industry Content SHA256: 89c999ba46cbaea5282da6926ba9e83d4c7aabc4517d4ab3f404c63e19ae8510
Confirmed closures: 隐藏失败保护按Commerce来源城独立、同城所有风险领域共享；发展投资仅签约检查出发路线，之后断路不改变原期限/效果，无合格路线不能新签；易主/征服/Identity丧失仍后置。
Previous Accepted Revision: D0031
Frozen D0031: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0031.md)
Review: [Commerce freeze / cross-design review](../Historical/Design/Reviews/Commerce_D0032_Review.md)
Presentation: [Hybrid D approved](../Historical/Design/Records/Culture_Era_Presentation_D0032.md)

旧Commerce20%汇聚及III网络支持/5F5P退出，Trade Center及Lv1/Lv2基础保留。新能力合同、两种路线方向、锁定结果/pity、Production-only重组及REALLOCATING明确；未定数值/mapping/信誉细项/Legacy不擅填。Research_D0031、Culture_D0029、Shared_D0028、旧Industry_D0031及既有历史文件不改。Industry capacity open关闭但易主边界保留；Culture展示方向确认不改变Gameplay。源码、运行包、main、Architecture/Status均未修改；不tag、不部署。

## Accepted D0031 — 2026-09-17

Acceptance: ACCEPTED boundaries / implementation pending; UI direction recommendation unapproved
Acceptance Evidence: 用户复审仅确认有限施工队库存、Research身份离开暂停传统及Culture时代覆盖展示需求。
Accepted Spec SHA256: 48845fe2ccc53c57d8aca4439b6a3ad70ac22ac90b8c485e140d3d12bfb2b830
Canonical Research Content SHA256: 6253c4eff548394fd3ee351e6f02abd2665b468e6c46f30865352351177b6dc1
Canonical Industry Content SHA256: 4660d2146caff847979281f094c51a01175758a9b55dd65e41ff37555bb9a11a
Previous Accepted Revision: D0030
Frozen D0030: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0030.md)
Review: [边界审阅](../Historical/Design/Reviews/Boundary_D0031_Review.md)
Presentation: [需求及UI调查](../Historical/Design/Records/Culture_Era_Presentation_D0031.md)

Culture_D0029与Shared_D0028不变。容量具体规则仍待决；其它外部Reviewer意见不导入。UI建议非已批准Architecture；源码/运行包不变。

## Accepted D0030 — 2026-09-17

Acceptance: ACCEPTED / Research DESIGN_FROZEN; implementation and balance validation pending
Acceptance Evidence: 用户明确学以致用采用区域完善度，K暂定0.5，并要求审查科研/文化/工业其它类似机制。
Accepted Spec SHA256: 85ed1e4b8cf4a148dd06abbe69f6a358a0db5e966a59820b6ec17168c976c050
Canonical Research Content SHA256: 646abdbb4dcdc16a5f4a061ba6ac58184f0c663428dee157db7aa9f2c05e9e3e
Previous Accepted Revision: D0029
Frozen D0029: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0029.md)
Content: [Research D0030](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Research_D0030.json) / [三专业审查](../Historical/Design/Reviews/Research_D0030_Review.md)

仅RES_L3_APPLY从不同类型数X改各领域D，沿用既有领域/yield与Shared份额，K显式0.5；其余能力只审查不修改。Shared、Culture D0029、Industry D0027、源码/运行包不变；历史Research保留，不自行改精度。

## Accepted D0029 — 2026-09-17

Acceptance: ACCEPTED / Culture DESIGN_FROZEN; implementation and balance validation pending
Acceptance Evidence: 用户明确三组Culture边界及CUL-REVIEW-01至04状态；本轮不实现。
Accepted Spec SHA256: 89c3f72484555610512a932d7006cb6cf53946b5bf0a4d344aa983150941cc94
Canonical Culture Content SHA256: 00cd612e6765487c003083124b18d9429896f9c9568f01db5ffb4feec520541b
Previous Accepted Revision: D0028
Frozen D0028: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0028.md)
Content: [Culture D0029](Content/Culture_D0029.json) / [Review](../Historical/Design/Reviews/Culture_D0029_Review.md)

见闻original-owner/source-city scope正式确认且收回城市可恢复；Dialogue city scope保留倍率/启动时代额度；来源独立3/3集合先成立再并集；Major资格与战争不中断正式明确，City-State独立Future Candidate。旧D0028条文冻结，Shared/Research/Industry不改；没有数值、能力、Mission或实现变更。

## Accepted D0028 — 2026-09-16

Acceptance: ACCEPTED / Culture body DESIGN_FROZEN; Network merge explicitly deferred; implementation and balance validation pending
Acceptance Evidence: 用户逐项回答13组边界，明确Research改区域完善度，并确认考察成功保留单位继续考察。
Accepted Spec SHA256: 5490ac7ec699fe3ed9adc0f3850b8ab8268a0903c4a5dd850bcb0803de1ba5d2
Canonical Culture Content SHA256: ed16ada45442037207bd736f90b7ec00b293d29316f02382eab7662e4debabf2
Canonical Shared Content SHA256: 9ce20c5047d525321d5efc025f0578afac25a63f91b75acddefd631cc1f5d05a
Canonical Research Content SHA256: 372fdd5f6d6687935f8ddf906b6dd365ac7b1f79c72ebee21ba3e04401f4f2e4
Previous Accepted Revision: D0027
Frozen D0027: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0027.md)
Review: [Culture D0028](../Historical/Design/Reviews/Culture_D0028_Review.md)

Culture项目累积/建筑审美/完善度巨作产出与GPP/非敌对考察及国内见闻网络；原Owner记录等暂定标记保留。旧Culture Eureka退出，Research网络待重设计。Shared建筑掠夺默认排除、区域完善度cap10、产出份额独立权威；Research基础设施输入按用户新指令迁入cap10，历史D0026与Industry D0027内容不改。Architecture尚未sync、Mod不变，不将技术接口或多源合并宣称完成。

## Accepted D0027 — 2026-09-15

Acceptance: ACCEPTED / Industry DESIGN_FROZEN; implementation and balance validation pending
Acceptance Evidence: 用户Industry冻结授权及七项边界明确回复；指定暂沿用规则保持review markers，1360为第五档正确参考。
Accepted Spec SHA256: 8dc189f80c33c4edbf946869b7835c6473ff6a0be67ee6a01be620fa477c2746
Canonical Industry Content SHA256: 762648eb6e21edffb179b700451a15bbf25e6e7712d83ab1c616196c509387d0
Previous Accepted Revision: D0026
Frozen D0026: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0026.md)
Content: [Industry](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Industry_D0027.json) / [review](../Historical/Design/Reviews/Industry_D0027_Review.md)

Industry机构累计、Lv3标准化/工程动员、Lv4巨构工程学/实践/传统；旧低级网络折扣和IV直接产出、旧施工队范围/解锁被替代。两种效率与曲线/cap/传统门槛BALANCE_REQUIRED，未擅定数值；命名候选不升级。Research D0026原content保持不变，Architecture尚未sync，源码/运行包未改。

## Accepted D0026 — 2026-09-15

Acceptance: ACCEPTED / Research DESIGN_FROZEN; implementation and balance validation pending
Acceptance Evidence: 用户本轮冻结授权，并确认特色归一/完成未掠夺/未知类型默认排除、同yield相加、逐建筑计值、传统按速度缩放floor、全等级3F3P。
Accepted Spec SHA256: 1265719810ce087cca1c6ceb28cf7ad4bf2a5ae153c0c358b86af5a90c30996b
Canonical Research Content SHA256: 14cad8a62621baea8bcf6b5813f83d683aba2d4d18503606196cda2a99a952ff
Previous Accepted Revision: D0025
Frozen D0025: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0025.md)
Content: [Research](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Content/Research_D0026.json) / [schema](Content/README.md) / [review](../Historical/Design/Reviews/Research_D0026_Review.md)

仅Research本地等级更新；Network及其它专业不变。机构累计、6个阶段能力与统一领域映射；旧三级人口Science/5F5P与四级旧效果被替换。五组待决已关闭；英文TBD和社区Food候选不阻塞。Architecture仍synced D0025，需后续设计适配审查；本轮未实现、未部署，不升级任何游戏验证状态。

## Accepted D0025 — 2026-09-13

Acceptance: ACCEPTED
Acceptance Evidence: 用户明确要求时代对话从15%调整到25%，不需要验证。
Accepted Spec SHA256: 81dc772c1038718e567496cfdb165167e6090fae2b7b472b7301435d766d994b
Previous Accepted Revision: D0024
Frozen D0024: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0024.md)

仅GW-001系数改为25%×max(0,D−1)；作品分类、创作者时代/文物例外、原生theming、其它Culture IV能力不变。不新增实机测试，不将此决定冒充25%版本实机PASS。

## Accepted D0024 — 2026-09-13

Acceptance: ACCEPTED
Acceptance Evidence: 用户本轮GW002全部pass/小数截断不修复；商业四“最终汇聚收益向下取整，先做可玩版”；实际总产出备选来自此前明确条件授权，现因精确外来分解接口不可得而采用。
Accepted Spec SHA256: 4f7d0169a3a8abce67501010a9c8ca600e345ce8b1ae23f3af6c28be069144f1
Previous Accepted Revision: D0023
Frozen D0023: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0023.md)

GW002A记录原生逐件截断边界。COM006采用Actual总产出替代纯本地；COM009三类各自20%后floor一次、城市层绝对替换，不求和、不允许Commerce作源。未改Boost量化、Network拓扑或其它能力。三方间接反馈不声称已排除。

## Accepted D0023 — 2026-09-13

Acceptance: ACCEPTED
Acceptance Evidence: 用户“没错，然后推进到需要实机测试”确认此前三个GW002范围条目。
Accepted Spec SHA256: 6a4dfdeb4a2dc8abe736fa428b0640b7c1fa627ba01b0ef167a9378c6edf265a
Previous Accepted Revision: D0022
Frozen D0022: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0022.md)

GW002明确七类(含Artifact、不含Relic/Product)、全部已完成专业区域含Theater和特色替代、分别保留原yield的50%BASE。政策倍率/非相邻产出不计；不统一转Culture，不改GW001。原生半点精度等待实机，不擅自截断或改城市补贴。

## Accepted D0022 — 2026-09-13

Acceptance: ACCEPTED
Acceptance Evidence: 用户明确时代对话改15%×max(0,D−1) Culture/Tourism；D采用创作者时代，用户另明确接受文物历史时代例外。
Accepted Spec SHA256: 10e6d7d1b618f2fda3a745602a6a6413fa7773b8023075048520946352204557
Previous Accepted Revision: D0021
Frozen D0021: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0021.md)

GW-001/003和OPEN-08同步；退出D0021固定yield及固定旅游追加路线，不再逐件保值。不加cap，D7仅例子；作品数不决定百分比。Product/Relic排除，Artifact保留；GW002和其它CultureIV及Boost规则未改。原生theming实际叠加仍需实测。

## Accepted D0021 — 2026-09-13

Acceptance: ACCEPTED
Acceptance Evidence: 用户明确以“时代对话”替换逐件保值：D为不同创作时代数，每件k×max(0,D−1) Culture/Tourism，k=1；theming保留自然行为并报告。
Accepted Spec SHA256: 1a14fc5f98ea364706b20f8db5ecb957a0bf2bcbd6b7958acf184fbc32d2eb10
Previous Accepted Revision: D0020
Frozen D0020: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0020.md)

GW-001/003、CUL-004引用与OPEN-08同步。逐件补差/最高基础值及强制恢复所有倍率路线superseded；Product/Relic排除、Artifact保留、GW002及其它CultureIV、Boost规则不变。仅确认设计，不等于统一旅游业接口或theming已实机通过。

## Accepted D0020 — 2026-09-13

Acceptance: ACCEPTED
Acceptance Evidence: 用户将遗物与产品一样排除出巨作保值；本机遗物基础均4Faith/8Tourism，无保值差额。
Accepted Spec SHA256: 971fa1618e13362cf310efaec85400aa9c024cf4952dc814056a1d6829adad9f
Previous Accepted Revision: D0019
Frozen D0019: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0019.md)

仅修正GW-001/003与OPEN-08的遗物保值范围；文物ARTIFACT仍适用，Culture/Tourism逐项最大和作品倍率/主题化要求不变。其它Mod将来新增不同基础遗物，不会自行重新纳入；需用户另行授权。

## Accepted D0019 — 2026-09-13

Acceptance: ACCEPTED
Acceptance Evidence: 本轮用户回答：分别取最大；遗物补信仰和旅游业；作品专属倍率与主题化也必须适用。
Accepted Spec SHA256: 63948c5abf683d6e0340af47ae0121b8891188b427cd7245a4025fb763a9e8df
Previous Accepted Revision: D0018
Frozen D0018: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0018.md)

GW-001/003与OPEN-08同步。拒绝把普通城市补贴作为最终替代；实现需遵循倍率要求。未修改Boost契约或GW002范围。

## Accepted D0018 — 2026-09-13

Acceptance: ACCEPTED
Acceptance Evidence: 用户明确决定最终Boost接口floor(x+0.5)一次量化，并将巨作改为本城文化类/遗物分组最高基础值补齐；产品排除。
Accepted Spec SHA256: 398de69aea82c26e7993b423558645b1bfb15a596b833261d247f30a09b71610
Previous Accepted Revision: D0017
Frozen D0017: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0017.md)

NET-RC-005取代D0017舍去不修复策略；先验证明确整数写入，再正式集成，不改k/L/N/topology或Entertainment参数。GW-001/003取代时代曲线，未擅自确定不同yield排序、遗物yield维度或主题化倍率；OPEN-06/08同步。历史原文冻结，已通过的原生截断观察仍有效，但不再是目标实现契约。

## Accepted D0017 — 2026-09-13

Acceptance: ACCEPTED
Acceptance Evidence: 用户明确接受Boost引擎舍去小数时不修复，直接构建实测；首批临时权重1.1/2.2/3.3/4.5。
Accepted Spec SHA256: 5132c9a300853d0107ad84cf4adebadd5f7c173dbc0c72943a4b3e241deb2d06
Previous Accepted Revision: D0016
Frozen D0016: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0016.md)

仅NET-RC-005/OPEN-06的小数策略与测试配置；正式公式、max ACTIVE、recipient去重、k_R/k_C独立不变。最终封顶、GW时代曲线及未决类别不因此确定。开发接口实验不等于已完成GW玩法或实机通过。

## Accepted D0016 — 2026-09-13

Acceptance: ACCEPTED
Acceptance Evidence: 用户明确“如果想要排除信仰打折较难实现，那么也接受信仰打折”。
Accepted Spec SHA256: 2ddfffd482fff85b35fb82f06e902346e18501beb8c877a9fc674b2aba1b4759
Previous Accepted Revision: D0015
Frozen D0015: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0015.md)

IND-NET-002记录条件授权，003/005引用一致；不自动扩大目录或解锁购买。B053将调查实际货币效果，设计授权不等于实机通过。

## Accepted D0015 — 2026-09-12

Acceptance: ACCEPTED
Acceptance Evidence: 用户指定所有合格建筑记录模板，v0.1按区域与市中心三组开放原本合法Gold购买的标准化折扣，包含特色建筑并保留后续开放资格。
Accepted Spec SHA256: 9cf3eb5c57552e560fd61ba45160c92691b958a42598ba0b9abbc3a74ffa971e
Previous Accepted Revision: D0014
Frozen D0014: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0014.md)

更新IND-NET-004并新增IND-NET-005；规则只在Spec正文维护。目录/启用分离，Faith与购买资格不变。属于设计确认，未实现模板账本或折扣，不升级任何游戏验证状态。D0014科研复制与其它既定数值不变。

## Accepted D0014 — 2026-09-12

Acceptance: ACCEPTED
Acceptance Evidence: 用户本轮明确科研IV原设计不区分非学院区域类型，社区/娱乐等非专业化区域的实际产出也复制50%。
Accepted Spec SHA256: 759365dd68c3b4a166b0f05e250b72f14e33dcc145c3889f6afefa16f999005c
Previous Accepted Revision: D0013
Frozen D0013: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0013.md)

RES-004删除“合格专业区域”的窄范围歧义，采用所有非Campus区域Actual复制基数；不改变50%、ACTIVE门槛、学院专家百分比、工业输出、精度或标准化规则。按用户明确修正落盘，其它TBD保持。

## Accepted D0013 — 2026-09-12

Acceptance: ACCEPTED
Acceptance Evidence: 用户本轮明确确认IND-NET-004的四项学习规则。
Accepted Spec SHA256: abce0024d9a1003ef7f7ac5aa680da9643bbc7e9df346441b007aab7d5959569
Previous Accepted Revision: D0012
Frozen D0012: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0012.md)

新增IND-NET-004：任何合法获得/完成、首次Industry一次补录、后续事件增量、HD Tier+允许范围双门槛。没有改变等级、折扣、网络、永久继承、Crew或任何其它设计。用户未授权恢复实现；本轮仅文档同步。

## Accepted D0012 — 2026-09-12

Acceptance: ACCEPTED
Acceptance Evidence: 用户明确“接受，并且显示整数”，承接Crew按游戏速度缩放后向下取整提案。
Accepted Spec SHA256: 2ba726ffeceb70f73ee1951fbeefb9cc4913f9e3eec2f27e634f122d8582a551
Previous Accepted Revision: D0011
Frozen D0011: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0011.md)
Frozen D0011 SHA256: 29e3669f00c30eb72d6a986fd4b29500c7743b388d65f1d064ef5a562a91edd7

CREW-004与OPEN-09明确Crew=floor(标准金额×速度系数)，提示与执行统一整数；项目成本继续原生计算，基础数值和其它规则不变。每队不足1点的比例差异得到用户接受；不影响其它系统的小数产出。

## Accepted D0011 — 2026-09-12

Acceptance: ACCEPTED
Acceptance Evidence: 用户明确选择“五档从工业Lv1全部开放；项目成本与施工力均按游戏速度同比缩放”。
Accepted Spec SHA256: 29e3669f00c30eb72d6a986fd4b29500c7743b388d65f1d064ef5a562a91edd7
Previous Accepted Revision: D0010
Frozen D0010: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0010.md)

CREW-004确定全部五档的开放与双侧速度缩放，OPEN-09原设计问题关闭；五档基准数值不变，未新增档位。非整数引擎精度仍需技术验证，不授权静默取整。D0010其它设计、成熟度及征服规则保持。

## Accepted D0010 — 2026-09-12

Acceptance: ACCEPTED
Acceptance Evidence: 用户正式确认征服无Identity城市的Legacy Claim初始化与空集合普通完成模式，要求影响当前Development/Conquest测试的正常sync。
Accepted Spec SHA256: a8393b5fa879b060acfa3b89c8a3fc906a2d50849a1a83bcea193506ed9a12e2
Previous Accepted Revision: D0009
Frozen D0009: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0009.md)
Frozen D0009 SHA256: 07920f9e87bd7cb08089bdb5bfd1aa6f74ed6483a02fb6167db61cecd76c31d8

- PROG-006/007：ownership transition完成时只snapshot一次当时完整合法v0.1专业区域及正式replacement family。非空LegacySet冻结，项目仅在此集合选择；可永远不选，后续完成不增候选、不触发first-completion。
- PROG-008：Claim低成本/1-turn确认方向，精确成本TBD但不能让低生产城等多回合；选择后Identity锁定、Potential=1，其它Claim失效，进入已专业化状态。
- PROG-009：空LegacySet才进入普通first-completion，无Claim，从征服完成时起记录；两模式互斥，不随后续建设切换。
- PROG-001/004/005及ELIG-005修正旧笼统初始化表述。已有Identity/Potential直接继承，不进入Legacy Claim；永久成果与新Owner派生重算不变。
- OPEN-04保留独立old-save、技术识别/持久化/项目与模式边界审查及精确Claim成本；不把旧档与征服初始化自动等同。
- PROG-010列出A既有区域Claim、B无区域普通完成、已有Identity继承三种独立案例，并登记Development应审查的技术问题。本轮只更新Design文件并冻结D0009；随后通知现有Development任务正常sync与Conquest计划检查，不由Design调查或实现。

## Accepted D0009 — 2026-09-12

Acceptance: ACCEPTED
Acceptance Evidence: 用户明确要求同一Design Revision纠正Network direct接收并重做Commerce IV，20%为正式初始值。
Accepted Spec SHA256: 07920f9e87bd7cb08089bdb5bfd1aa6f74ed6483a02fb6167db61cecd76c31d8
Previous Accepted Revision: D0008
Frozen D0008: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0008.md)
Frozen D0008 SHA256: 3dca4434a468f81a8e203a7a19d8c87dff5b24170d0667f50283ed2a23bd761c

- NET-001/002/003、NET-RC-002：任一Trade Center直接接入网络即接收且可分发，包括首都天然自身专业连接；无需虚构self-route或Commerce IV，recipient按UID去重。仅收到distribution仍是receive-only，不得推导direct-source、递归relay或Convergence。
- 废弃旧COM-004免费自接收，新增COM-004至008 Convergence：Research/Science、Culture/Culture、Industry/Production分别取当前直接有效来源中eligible local对应yield最高者的20%；不求和、不按最高ACTIVE选取、不转Gold。Commerce I–III保持。
- Eligible Local Source Yield Basis排除其它Network输入、Convergence输入及其它跨城Specialization transfer/copy，防止重复复制和循环；不擅改为最终city yield。登记首都两条战略路线和样本平衡理由，样本不作为游戏规则。
- 删除当前首都source self-connection不能自然self-receive的限制；旧规则仅保留在冻结历史。当前没有独立“Commerce IV重做”OPEN，已定规则不新增为未决；COMPAT-002保留basis读取、动态刷新/撤销、精度及同回合时点的Development feasibility。
- 继承D0008其它成熟度，未变更Future专业或动员/外交候选。仅更新Design Spec/ChangeLog并冻结D0008；不修改Architecture/Status/Source/Tests，不调查getter/Modifier或启动游戏，不打断v0.1开发。Development后续自行读取新版作正式sync与冲突检查。

## Accepted D0008 — Design同步（各条成熟度独立保留）

Acceptance: ACCEPTED（登记及明确方向；不统一接受候选为最终玩法）
Acceptance Evidence: 用户要求同步Harbor Naval branch、Military Mobilization模型及外交任务，并严格保留各项成熟度；不得影响另一对话v0.1开发。
Accepted Spec SHA256: 3dca4434a468f81a8e203a7a19d8c87dff5b24170d0667f50283ed2a23bd761c
Previous Accepted Revision: D0007
Frozen D0007: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0007.md)
Frozen D0007 SHA256: 15e011b665c6a53232673f8195d88acca954f80aa0d18efcdd256d1995cd3d88

- HARB-005至009/MIL-013：海军平移为ACCEPTED DIRECTION，默认II每专家15%正常Combat XP、III实际晋升Insight、IV完整驻扎后+1训练及邻近海军带教；训练仅Harbor和可合法进入的本城City Center，不含Canal。海军资格、额外建筑互动、Naval Mobilization继续独立待定，商业/GPP不覆盖。
- MIL-004：PROVISIONAL BALANCE MODEL，全国共享pool，L最高有效ACTIVE、N实际recipient UID去重，每回合L√N，阈值100为PROVISIONAL BALANCE VALUE；合法最高近战陆军，建筑tier与正常解锁共同限制编制；最高ACTIVE源生成，军营优先/中心备选；tie-break及无位置处理留待后续，进度不丢。时间轴仅建模假设。
- DIP-MISSION-001至014：保留Spy/Diplomat框架，一域多任务、不强求和平逐一镜像；成功任务仍可无secondary reward。学院改为概率Eureka，剧院三任务，商业三任务及其它区域方向逐条记录；fallback不默认启用。
- 严格保留成熟度：公共外交PROVISIONAL REWARD；移民约10回合仅候选；Infrastructure Coordination为PREFERRED DESIGN CANDIDATE且技术待审；Civilian Conversion为THEME CANDIDATE ONLY；军演公式方向暂定；外交区/市政广场仍Future骨架；其它概率、倍率、资格等TBD。
- OPEN-10/11/13及跨系统说明按新内容更新，删除旧动员整体未定、海军位置完全未定及学术交流必定出Eureka等冲突描述。Community基础公式和PROVISIONAL状态保持，移民任务只修正目标盟友份额。
- 当前v0.1开发在另一对话继续；本次不要求暂停、重启或改变其工作。不修改Architecture/Status/Source/Tests，不开展技术调查、代码、性能/P0/游戏验证；技术疑问仅登记IMPLEMENTATION_FEASIBILITY_TO_BE_REVIEWED_BY_DEVELOPMENT。

## Accepted D0007 — 2026-09-11

Acceptance: ACCEPTED
Acceptance Evidence: 用户明确确认Universal System + Opt-in Player Eligibility、仅参与者运行成本、AI同规则资格及Conquest × Eligibility四种情形，并要求新Design Revision。
Accepted Spec SHA256: 15e011b665c6a53232673f8195d88acca954f80aa0d18efcdd256d1995cd3d88
Previous Accepted Revision: D0006
Frozen D0006: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0006.md)
Frozen D0006 SHA256: 666acc471f1f441b9987dab547afec2801d0c04fa5823c5e1706e60dd88b6f11

- 新增ELIG-001至006：只有明确enabled Player参与专业身份/投资/ACTIVE/网络/Local/Community/Military/Auxiliary等全系统；不是Human-only，不永久绑定测试文明或领袖。未启用者不建立或运行专业状态，已有永久成果可休眠保存。
- ELIG-002/ID-001：白板文明是当前无额外传统加成的载体和平衡基准，不是系统本体；保留原版/HD/Mod文明、多玩家、多人及通用模式复用可能，已有文明能力原则上可共存，不承诺本轮实现或兼容。
- ELIG-003/004：enabled AI可用同一套规则；无新增AI planner、隐藏补偿或为AI削弱机制。只对参与者承担系统运行/状态成本，不能因实现成本反向改为Human-only。
- ELIG-005/PROG-004：从未启用且无成果的征服城以未专业化进入；enabled城被未启用Owner取得保留永久成果、停止全部效果；再次由enabled取得恢复并重算；enabled之间征服保留成果、按新Owner重算。
- OPEN-04缩为Implementation/Future Compatibility：旧档初始化与永久UID技术事项仍保留。新增COMPAT-001登记多人确定性、AI行为、eligibility carrier/过滤技术事项，不把已确定资格和征服语义写成核心玩法未决。此前没有独立Human-only或test-hardcode OPEN行，本轮以ELIG明确排除这些限制。
- 不改变现有专业公式或平衡：Settler/Governor、网络、Industry、Research/Culture、Community、Military和辅助区域机制保持D0006；PROG仅增加Owner资格语义，永久成果定义不变。
- 仅更新Spec/ChangeLog并冻结D0006；既有接受记录原样保留，不修改Architecture/Status/Source/Tests或测试文明，不调查API、AI或性能，不恢复Development。

## Accepted D0006 — 2026-09-11

Acceptance: ACCEPTED
Acceptance Evidence: 用户明确确认Military IV Professional Standing Army / 职业常备军体系，要求登记新正式Design Revision。
Accepted Spec SHA256: 666acc471f1f441b9987dab547afec2801d0c04fa5823c5e1706e60dd88b6f11
Previous Accepted Revision: D0005
Frozen D0005: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0005.md)
Frozen D0005 SHA256: ca5af83f6ab722e80199c47add0dae781a1d06d34c74404a6666af08028c80a0

- MIL-003/009：Military IV城市的City Center、Encampment提供后方训练；合格己方陆地战斗单位连续完整驻扎周期后每有效回合+1独立Training XP。首次进入不奖励；离开清除连续状态，返回重新计周期；不受Combat XP modifiers放大。
- MIL-010：独立前线Mentorship，战斗时局部检查fighter周围1格合格己方陆军，取实际Promotions最多的mentor；奖励max(0, floor((P_mentor-P_fighter)/2))，不叠加导师、不设额外hard cap，不受Combat XP modifiers放大，不要求后方驻扎。
- MIL-010/011：实际Promotion包含合法合并继承及其它实际授予；保留Military III原公式，登记新兵/中级/老兵的Insight与Mentorship互补及典型例子。正常8 XP Combat cap不变。
- MIL-012：仅战斗局部一次判定，不要求全国持续扫描或关系维护；Military Academy无额外虚拟导师/专家或训练/带教奖励，Political Department不变。
- MIL-008/013/OPEN-10：移除Military IV训练频率/系数/上限整体未定描述，仅保留体系归属/持续资格、合格单位/战斗分类和精确快照口径等未明示边界。Harbor仅保留未来镜像参考，不锁定位置或分类；Mobilization和ENT未决不变。
- 冻结D0005原文与历史接受记录；本轮仅更新Design Spec/ChangeLog及新增D0005设计快照，不进行Architecture设计、实现、技术调查、性能测试、P0测试或游戏验证。

## Accepted D0005 — 2026-09-11

Acceptance: ACCEPTED
Acceptance Evidence: 用户明确将Industry多来源、Capital天然Trade Center自身专业自接入、Conquest继承登记为正式设计，并要求建立新revision。
Accepted Spec SHA256: ca5af83f6ab722e80199c47add0dae781a1d06d34c74404a6666af08028c80a0
Previous Accepted Revision: D0004
Frozen D0004: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0004.md)
Frozen D0004 SHA256: a3fd779fdcb166ecd3d39e1560fabe26ef3d26cb67c499ab632c9dac7eeebbab

- IND-004/IND-NET-001/003：Lv4生产力取有效来源实际output最大值；模板取当前有效来源并集；Gold折扣取有效来源最高值，模板与折扣允许不同源。保留10%/20%/30%/40%、Gold-only及来源自身永久模板，撤销失效来源当前网络贡献。
- NET-001/002：首都自身专业天然接入本Trade Center，无须商路；仅source self-connection，不自动授予recipient self-reception，不泛化到所有Trade Center。
- PROG-004：征服保留Identity、Potential、永久Settler投资及城市掌握的模板；ACTIVE与所有网络资格/当前收益依新Owner真实状态重算。跨owner/cityID识别只标IMPLEMENTATION_FEASIBILITY_TO_BE_REVIEWED_BY_DEVELOPMENT，不调查实现或改变继承设计。
- OPEN-05首都自接入、OPEN-07工业多源已关闭并从当前OPEN表移除；OPEN-04关闭征服继承，仍保留旧档初始化与Development永久UID识别审查事项。
- 当前基线已为D0004，故本次为D0005。用户表示同时完成可以保持OPEN，但其顺序在D0004/PROG-005已经接受；本轮沿用该规则，不重新开放或覆盖此前决定。
- 修正当前Spec结尾遗留的旧revision文字；冻结D0004原文，不回写历史。仅修改Design Spec/ChangeLog并新增D0004设计快照，未修改Architecture/Status/Source/Tests，未开展技术调查或任何P0工作。

## Accepted D0004 — 2026-09-11

Acceptance: ACCEPTED
Acceptance Evidence: 用户针对按有效完成通知先后锁定的建议明确答复“是的，你的建议没问题，继续”。
Accepted Spec SHA256: a3fd779fdcb166ecd3d39e1560fabe26ef3d26cb67c499ab632c9dac7eeebbab
Previous Accepted Revision: D0003
Frozen D0003: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0003.md)
Frozen D0003 SHA256: 0e2891b44ff507c5cb7fce32396bf9266020f3e275461352af7e378ca87d4fa6

- 新增PROG-005；PROG-004/OPEN-04移除同时完成顺序待决，旧档初始化和征服继承继续保留。
- 继承D0003 Community的PROVISIONAL BUT ACCEPTED FRAMEWORK；不扩大v0.1。
- 接受设计不是完成引擎接入或新增实机PASS。

## Accepted D0003 — 2026-09-11

Acceptance: ACCEPTED
Community Framework Status: PROVISIONAL BUT ACCEPTED FRAMEWORK
Acceptance Evidence: 用户明确要求登记Community / Metropolis新框架并建立下一版；接受框架不等于最终数值定稿。
Accepted Spec SHA256: 0e2891b44ff507c5cb7fce32396bf9266020f3e275461352af7e378ca87d4fa6
Previous Accepted Revision: D0002
Frozen D0002: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0002.md)
Frozen D0002 SHA256: 22c5023528aa1d0380ca96e89a8551d55d73d87bcfad8bb4a21e5ef29f4efa32

- COMM-002/003：循环改为Foreign World → Metropolis → Domestic Network → Empire；国际移民增帝国人口，国内网络仅分配现有人口，不扣具体外国城人口。旧国内Migration进度公式被取代。
- COMM-006：Lv1实际专家额外3F3P，Lv3提升至5F5P；明确Lv1–4暂定结构，不重复提供HD金币，不强加对称能力。
- COMM-007/008：第一版A=H+2M+D+2E，H取空余住房、M取非负正宜居度、D按已建建筑tier加权、E仅真实专家；每回合国际进度A*C_met，阈值100*C_map，入城+1人口并累计国际移民，扣阈值保留overflow。
- COMM-003/004/005：超过保护基盘且存在合法recipient时自动分发；保留低人口、住房和宜居度优先原则；Floor参考10/15/20仍不锁定，来源依据也TBD。
- COMM-009：登记开放大都会、限制入境、人口留存三个持续状态项目；限制入境保留进度、不累积、不补发，仍可国内疏散；不增第四模式。
- COMM-010：Lv4按成功吸引国际移民累计生成Settler，立即国内分发也计数；阈值8为PROVISIONAL BALANCE VALUE，扣除阈值保留overflow。
- OPEN-14/COMM-011：更新剩余TBD和第一版参数状态；ENT虚拟专家适用范围仍独立未决。未提供的精确边界仅登记TBD，不自行选取答案。
- 仅修改当前Spec、ChangeLog并冻结D0002原文；其它专业不变，不修改Architecture/Status/Source/Tests，不开展技术调查、实现、P0测试或游戏验证。

## Accepted D0002 — 2026-09-11

Acceptance: ACCEPTED
Acceptance Evidence: 用户明确要求将已确认的Military II / Military III经验体系登记为正式Design，不再作为balance candidate，并建立下一版Design revision。
Accepted Spec SHA256: 22c5023528aa1d0380ca96e89a8551d55d73d87bcfad8bb4a21e5ef29f4efa32
Previous Accepted Revision: D0001
Frozen D0001: [原文](https://github.com/WrathSK/Specialization-Gameplay-Redesign/blob/36eceb2bf6d5d619783c02546a053a8c25896f33/Specialization/Design/Revisions/Specialization_Design_Spec_D0001.md)
Frozen D0001 SHA256: 10323a0350ff5b97be179b25c1c315b42aa7c6a41cb4cf6d55b9c7a34aee2ae6

- MIL-001/005：每名实际工作军营专家+15% Combat XP正式接受；保留正常modifier叠加、政策互动与8 XP cap，明确人口/建筑/政策机会成本和无额外XP政策的主要平衡环境。
- MIL-002/007：Military III改为正式Insight XP体系，保留5F5P；登记用户原公式`min(E, floor(P / 2))`、晋升档位表和示例。E仅真实工作专家；P为战斗时实际拥有的Promotions，合法包括合并继承，不用XP level或累计XP推算。Insight在正常Combat XP之外独立追加，不修改正常8 XP cap。
- MIL-002上限边界已由用户明确澄清并关闭：原公式保持，无额外硬上限；档位修正为6–7对应+3、8–9对应+4，更高P继续按公式增长并受E限制。当前E≤4，实际最高天然为+4。
- MIL-006/008：否决Military Academy额外虚拟专家；保持HD三级建筑各自路线，不追求严格数学等价或50/50选率。ENT虚拟专家参与Military II/III仍独立未决。
- 删除当前Spec中MIL-005的BALANCE_CANDIDATE_NOT_ACCEPTED、MIL-001/006的+15%候选描述、OPEN-10的XP增幅和整条Lv3曲线未定描述。历史D0001及以下历史日志中的候选记录原样保留。
- Military I、III的5F5P、IV训练/带教、Mobilization、Harbor mirror、Aerodrome扩展保持；Military IV及Mobilization参数仍TBD，Future范围不变。
- 仅设计文档修订及D0001原文冻结；未修改Architecture、Status、Source或Tests，未开展技术调查或游戏验证。Insight仅标记IMPLEMENTATION_FEASIBILITY_TO_BE_REVIEWED_BY_DEVELOPMENT。

### D0002边界澄清 — ACCEPTED

Acceptance Evidence: 用户明确确认保持`Insight XP = min(E, floor(P / 2))`，不增加额外+3硬上限，并要求作为D0002边界澄清登记。
Clarification Previous Spec SHA256: 1a4fd1e72aebae441ca4d1fd97ac795c9ae17eb0a582c02dcdadb57afaed933c
Clarified Accepted Spec SHA256: 22c5023528aa1d0380ca96e89a8551d55d73d87bcfad8bb4a21e5ef29f4efa32

- 修正晋升档位：P=0–1/2–3/4–5/6–7/8–9分别对应理论Insight 0/+1/+2/+3/+4；更高P理论上继续增加，仍受E限制。
- 当前真实工作专家槽最多4个，E≤4，因此实际最高天然为+4；没有新增人工hard cap。
- 第四专家在P≥8时仍有Military III价值；普通6–7 Promotion老兵仍最多+3。当前极端情况8正常Combat XP+4独立Insight XP=12总XP正式接受，正常8 XP cap不变。
- P仍为实际Promotions（包括合法合并继承），E仍仅真实工作专家；Military Academy无额外虚拟专家。ENT适用范围及其它Military未决参数不变。
- 删除当前Spec冲突档位、公式上限待决段落和OPEN-10对应未决事项；仅修改Design Spec / Design ChangeLog，D0001冻结原文不变，不开展技术调查或实现。

## Accepted D0001 — 2026-09-11

Acceptance: ACCEPTED
Acceptance Evidence: 用户明确回复“D0001接受”
Accepted Spec SHA256: 10323a0350ff5b97be179b25c1c315b42aa7c6a41cb4cf6d55b9c7a34aee2ae6

接受包括最后确认的GOV-002永久Potential头衔规则。现有TBD、PROVISIONAL及BALANCE_CANDIDATE_NOT_ACCEPTED不因版本接受而变为确定规则。Architecture尚未正式同步，P0继续暂停；设计接受不等于实现或游戏验证通过。

以下Pending条目为接受前的过程记录，保留审计，不代表当前状态。

## Pending D0001 — 首次设计迁移

Acceptance: NOT_YET_ACCEPTED

由用户授权Codex从过渡Architecture及用户明确补充整理整个Specialization Gameplay Redesign的WHAT。此次记录不是ACCEPTED，尚无接受日期或接受凭据。

Rule families：SCOPE、ID/TERMS、PROG、SHARED、RES、CUL/GW、IND/IND-NET/CREW、COM、NET/NET-RC；Future LAND、REL、MIL、HARB、GOV、DIP/DIP-MISSION、COMM、ENT、AQ、DAM、CAN、AIR、SPACE。

范围区分CURRENT IMPLEMENTATION SCOPE v0.1与ACCEPTED FUTURE DESIGN OUT_OF_V0.1；后者保留此前用户确认的机制，不覆盖Community的PROVISIONAL或任何TBD/candidate。Landscape/Religion/Government既有设计已按用户补充恢复；未指定数值继续保留TBD。具体规则与未决项仅见Spec，不在ChangeLog重复。

协作调整：Codex为唯一本地文件维护者，用户为最终Design Authority；外部Design Chat仅proposal/review。此职责调整已由用户明确授权，不等于用户已接受本次D0001草案。

## Pending D0001 — 既有Future设计恢复（2026-09-11）

仍为DRAFT_PENDING_USER_ACCEPTANCE；本次不是正式接受，不建立accepted hash、不同步Architecture，也不恢复P0。

- Landscape：重写LAND-001/002资料占位，新增LAND-003至006，恢复Lv1–4与Network。OPEN-01缩为剩余参数，不再标SOURCE_DETAIL_REQUIRED。
- Religion：重写REL-001/002资料占位，新增REL-003至006，恢复Lv1–4与Network。OPEN-02缩为强度、宗教稳定和belief吸收边界，不再标SOURCE_DETAIL_REQUIRED。
- Government：按用户指定将原占位GOV-001/002改为同Tier建筑完成与永久Governor Titles规则，新增GOV-003/004。OPEN-03只保留永久授予语义及Loyalty参数；同Tier建筑实现可行性不改变WHAT。
- Military：修正MIL-001，OPEN-10不再列共同支持/住房/GPP资料缺口；MIL-005的+15%经验仍为BALANCE_CANDIDATE_NOT_ACCEPTED，其余经验/训练参数未定。
- 仅恢复Future范围；没有改动当前v0.1规则。规则正文与具体未决只以Spec为准；此前首轮审阅报告中的三个整套资料缺口现已被本次恢复取代。

## Pending D0001 — Government永久头衔授予依据确认

用户明确决定GOV-002绑定永久Potential投资：建立Government专业的Lv1及首次提升至Lv2/3/4时各永久授予1个Governor Title，累计最多4个；总督调离、未建立或ACTIVE下降均不收回。OPEN-03缩为Government Network Loyalty数值TBD，取代前次记录中的授予依据/收回语义未决。GOV-003仍使用`W = min(ACTIVE L, Government Tier)`，未改动。

D0001继续保持DRAFT_PENDING_USER_ACCEPTANCE；未自动接受，未进行Architecture sync或恢复P0。
