INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_UNIT','考察团 #{1_ID}：己方，位置 ({2_X}, {3_Y})。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_OPEN','人文考察·验证'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_TITLE','人文考察团：Spy=0 派遣与共存验证'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_CLOSE','关闭'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_INTRO','独立容量与来源绑定；只通过本窗口派遣。等待期间暂留原地，到期尝试抵达外国城中心；无任务奖励。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_CREATE','① 创建原型'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_REFRESH','刷新报告'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_TRAVEL','② 检查原生接口'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_ARM','③ 开始独立派遣'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_END','结束并移除验证团'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_END_HINT','只移除本验证团，不影响其它单位。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_NO_TARGET','当前没有可用的目的地。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_INITIAL','选中己方文化 ACTIVE IV 城市后创建。可在城中心保留一个普通平民，观察是否能共存。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_OWN_CITY','请先在地图上选中己方城市。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_CULTURE_IV','创建验证团需要当前文化 ACTIVE IV，且没有待确认投资。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_OCCUPIED','城中心已有平民单位，请先移开。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_CAP','已有验证团，不能再创建。点击刷新查看；完成后可结束验证。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_HELD','原型已暂停，不能继续派遣或重复创建。请回传报告；不会补造、撤退或猜测单位位置。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_TEAM_CHANGED','验证团不可用或已变化。请先刷新；不要用其它单位替代。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_END_FAILED','移除未得到确认。请停止并回传报告。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_DB','验证单位数据库未加载或不符合保护配置，请停止并回传报告。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_ERROR','当前操作未完成：{1_Reason}。请停止并回传报告。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_COUNT','验证团：{1_Count}／1（免费原型，不是正式训练）。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_ENDED','验证团已移除。本批没有写入城市历史或发放收益。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_MISSING','原单位不再属于原Owner或类型已变。测试停止，不创建替代单位。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_WATCH','标记单位 #{1_ID} 仍属于原Owner：标记位置 ({2_X}, {3_Y}) → 当前 ({4_X}, {5_Y})。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_WATCH_NOTE','位置变化不自动证明撤退，需结合实际操作判断。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_CAPACITY','间谍容量：创建前 {1_Before} → 当前 {2_After}（?＝未读到）。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_TIMING','目标：{1_City}；原生旅行 {2_Travel} 回合，建立 {3_Establish} 回合，合计 {4_Total}。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_TIMING_SCOPE','第 {1_Turn} 回合读数；实际派遣由本 Mod 计时，不提交原生间谍操作。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_TIMING_UNKNOWN','耗时接口未确认：{1_Reason}。停止此路径并回传；不会改走原生间谍操作或自行编造回合数。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_STOP_HINT','创建/到达后检查双方单位是否仍在原位；接敌仍需观察。若位移、消失、捕获或暂停，请停止。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_WAIT','正在等待本次请求结果，请勿重复点击。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_TIMEOUT','等待结果超时。请点击刷新核对单位；不会自动重发创建请求。'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_SEND_ERROR','请求未确认：{1_Error}。先刷新核对，不自动重发。'),
('en_US','LOC_SPC_EXPEDITION_GATE_UNIT','Your Expedition #{1_ID} is at ({2_X}, {3_Y}).'),
('en_US','LOC_SPC_EXPEDITION_GATE_OPEN','Expedition Verification'),
('en_US','LOC_SPC_EXPEDITION_GATE_TITLE','Expedition (Spy=0) — Dispatch and Coexistence'),
('en_US','LOC_SPC_EXPEDITION_GATE_CLOSE','Close'),
('en_US','LOC_SPC_EXPEDITION_GATE_INTRO','The Expedition has its own slot and home city. Dispatch it here. It waits in place until the turn it tries to enter a foreign City Center. No rewards.'),
('en_US','LOC_SPC_EXPEDITION_GATE_CREATE','① Create Prototype'),
('en_US','LOC_SPC_EXPEDITION_GATE_REFRESH','Refresh Report'),
('en_US','LOC_SPC_EXPEDITION_GATE_TRAVEL','② Check Engine Travel Options'),
('en_US','LOC_SPC_EXPEDITION_GATE_ARM','③ Start Independent Dispatch'),
('en_US','LOC_SPC_EXPEDITION_GATE_END','End Test and Remove Expedition'),
('en_US','LOC_SPC_EXPEDITION_GATE_END_HINT','Removes only this test Expedition.'),
('en_US','LOC_SPC_EXPEDITION_GATE_NO_TARGET','No destinations available.'),
('en_US','LOC_SPC_EXPEDITION_GATE_INITIAL','Select one of your cities with Culture active at Level 4. To test whether units can share a tile, leave a civilian in the City Center before creating the prototype.'),
('en_US','LOC_SPC_EXPEDITION_GATE_OWN_CITY','Select one of your cities on the map first.'),
('en_US','LOC_SPC_EXPEDITION_GATE_CULTURE_IV','Select a city with Culture active at Level 4 and no investment awaiting confirmation.'),
('en_US','LOC_SPC_EXPEDITION_GATE_OCCUPIED','Move the civilian unit out of the City Center first.'),
('en_US','LOC_SPC_EXPEDITION_GATE_CAP','A test Expedition already exists. Refresh the report to see it. End the test before creating another.'),
('en_US','LOC_SPC_EXPEDITION_GATE_HELD','Test paused. Send the report. Dispatch and creation are disabled. The test will not replace the unit, make it retreat or guess its location.'),
('en_US','LOC_SPC_EXPEDITION_GATE_TEAM_CHANGED','The test Expedition is unavailable or has changed. Refresh first. Do not substitute another unit.'),
('en_US','LOC_SPC_EXPEDITION_GATE_END_FAILED','Removal could not be confirmed. Stop and send the report.'),
('en_US','LOC_SPC_EXPEDITION_GATE_DB','The test unit is missing or its protection settings do not match. Stop and send the report.'),
('en_US','LOC_SPC_EXPEDITION_GATE_ERROR','Action incomplete ({1_Reason}). Stop and send the report.'),
('en_US','LOC_SPC_EXPEDITION_GATE_COUNT','Test Expeditions ({1_Count}/1). This prototype is free and does not use normal training.'),
('en_US','LOC_SPC_EXPEDITION_GATE_ENDED','Test Expedition removed. This test recorded no city history and granted no rewards.'),
('en_US','LOC_SPC_EXPEDITION_GATE_MISSING','The unit changed owners or type, or is missing. The test has stopped. No replacement will be created.'),
('en_US','LOC_SPC_EXPEDITION_GATE_WATCH','Unit #{1_ID} still belongs to its original owner. Recorded position ({2_X}, {3_Y}) → current position ({4_X}, {5_Y}).'),
('en_US','LOC_SPC_EXPEDITION_GATE_WATCH_NOTE','A change of position alone does not prove retreat. Check what happened during play.'),
('en_US','LOC_SPC_EXPEDITION_GATE_CAPACITY','Spy capacity went from {1_Before} to {2_After} (? means unknown).'),
('en_US','LOC_SPC_EXPEDITION_GATE_TIMING','{1_City} — {2_Travel} turns to travel and {3_Establish} to establish a presence ({4_Total} total).'),
('en_US','LOC_SPC_EXPEDITION_GATE_TIMING_SCOPE','Engine estimate on turn {1_Turn}. The mod handles timing and sends no Spy travel order.'),
('en_US','LOC_SPC_EXPEDITION_GATE_TIMING_UNKNOWN','Could not confirm travel time ({1_Reason}). Stop and send the report. No Spy order will be sent and no travel time will be assumed.'),
('en_US','LOC_SPC_EXPEDITION_GATE_STOP_HINT','After creation and arrival, check that units on both sides are still in place. Watch for enemy contact. Stop if a unit moves, disappears or is captured, or if the test pauses.'),
('en_US','LOC_SPC_EXPEDITION_GATE_WAIT','Waiting for a reply. Do not click again.'),
('en_US','LOC_SPC_EXPEDITION_GATE_TIMEOUT','No reply in time. Refresh to check the unit. Creation will not be retried automatically.'),
('en_US','LOC_SPC_EXPEDITION_GATE_SEND_ERROR','Request unconfirmed ({1_Error}). Refresh to check. The request will not be sent again automatically.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_UNIT_NAME','人文考察团（验证）'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_DESCRIPTION','N1技术验证单位：非间谍，采用原生被捕撤退标志。免费测试创建；不提供正式任务或收益。'),
('en_US','LOC_SPC_EXPEDITION_GATE_UNIT_NAME','Humanities Expedition (Test)'),
('en_US','LOC_SPC_EXPEDITION_GATE_DESCRIPTION','N1 test unit with the native retreat-on-capture flag. This free prototype is not a Spy and grants no missions or rewards.');

-- B179: P0 entry and readable unavailable state; Chinese remains the UI language.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_UI_UNAVAILABLE','人文考察验证窗口尚未就绪（{1_Version}）。请停止并回传此提示；本次没有创建单位。'),
('en_US','LOC_SPC_EXPEDITION_GATE_UI_UNAVAILABLE','The Expedition test window is not ready ({1_Version}). Stop and send this message. No unit was created.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_PANEL_HINT','选中城市后查看专业与文化报告。人文考察团测试请点击右下方“人文考察·验证”。[NEWLINE]已完成阶段的诊断入口暂时隐藏，相关能力仍正常运行。'),
('en_US','LOC_SPC_EXPEDITION_GATE_PANEL_HINT','Select a city to view its specialization and Culture reports. To test a Humanities Expedition, choose “Expedition Verification” at the bottom right.[NEWLINE]Diagnostics for completed tests are temporarily hidden. Their features remain active.');

INSERT OR REPLACE INTO LocalizedText (Language, Tag, Text) VALUES
('zh_Hans_CN', 'LOC_SPC_EXPEDITION_GATE_UI_OPEN_FAILED', '人文考察验证窗口未能打开，当前面板已保留。请截图此提示并暂停本项测试；不要重复点击创建单位。'),
('en_US', 'LOC_SPC_EXPEDITION_GATE_UI_OPEN_FAILED', 'The Expedition test window could not open. This panel remains open. Take a screenshot and pause the test. Do not click Create again.');

-- B181: readable target navigation; no glyph-only arrows.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_PREVIOUS','上一目标'),
('en_US','LOC_SPC_EXPEDITION_GATE_PREVIOUS','Previous'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_NEXT','下一目标'),
('en_US','LOC_SPC_EXPEDITION_GATE_NEXT','Next');

-- B182: narrow independent dispatch diagnostics.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_LEGACY','这是旧撤退原型。请先“结束并移除验证团”，再创建 Spy=0 新原型。'),
('en_US','LOC_SPC_EXPEDITION_GATE_LEGACY','This is the old retreat prototype. Choose “End Test and Remove Expedition” before creating a new Spy=0 prototype.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_UNBOUND','此团没有本次会话的可靠来源绑定（如读档后）。仍占容量，只能显式结束；不会猜测恢复。'),
('en_US','LOC_SPC_EXPEDITION_GATE_UNBOUND','This Expedition has no verified home city in this session, as can happen after loading. It still uses a slot. End the test to release it.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_SOURCE','来源：{1_City}（城市 #{2_ID}）；绑定保持，不随当前选城改变。'),
('en_US','LOC_SPC_EXPEDITION_GATE_SOURCE','Home city — {1_City} (#{2_ID}). Selecting another city does not change this assignment.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_JOURNEY','派遣中 → {1_City}：预计第 {2_Due} 回合抵达，剩余 {3_Left} 回合。原型等待期间留在出发地。'),
('en_US','LOC_SPC_EXPEDITION_GATE_JOURNEY','En route to {1_City}. Arrival due on turn {2_Due} ({3_Left} turns left). The prototype waits at its point of departure.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_ARRIVED','已精确抵达 {1_City}；到达时检查了 {2_Count} 个原有单位，未发现位移或消失。'),
('en_US','LOC_SPC_EXPEDITION_GATE_ARRIVED','Arrived at {1_City}. All {2_Count} units checked on arrival are still in place.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_READY','单位已绑定。请检查右键不能步行，再选择目标并开始独立派遣。'),
('en_US','LOC_SPC_EXPEDITION_GATE_READY','Home city recorded. Check that right-clicking cannot move the unit. Then select a destination and dispatch it.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_COLOCATED','当前同格其它单位：{1_Count}。同格读数本身不证明接敌免疫。'),
('en_US','LOC_SPC_EXPEDITION_GATE_COLOCATED','{1_Count} other units share this tile. That alone does not prove immunity to enemy contact.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_NATIVE_UNKNOWN','原生间谍旅行操作：无法读取资格；不会提交该操作。'),
('en_US','LOC_SPC_EXPEDITION_GATE_NATIVE_UNKNOWN','Could not check Spy travel eligibility. No order will be sent.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_NATIVE_ALLOWED','原生间谍旅行操作：资格查询允许；尚未执行，不能据此判定安全。'),
('en_US','LOC_SPC_EXPEDITION_GATE_NATIVE_ALLOWED','The engine allows Spy travel. No order was sent, so its safety is still unverified.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_NATIVE_REJECTED','原生间谍旅行操作：资格查询拒绝。原因未由引擎说明；独立派遣仍可测试。'),
('en_US','LOC_SPC_EXPEDITION_GATE_NATIVE_REJECTED','The engine refused Spy travel without giving a reason. You can still test independent dispatch.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_ZERO_NAME','人文考察团（Spy=0原型）'),
('en_US','LOC_SPC_EXPEDITION_ZERO_NAME','Humanities Expedition (Spy=0 Prototype)'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_ZERO_DESCRIPTION','独立派遣与共存测试；不参加间谍任务，不发放奖励。'),
('en_US','LOC_SPC_EXPEDITION_ZERO_DESCRIPTION','Tests independent dispatch and coexistence. This unit undertakes no Spy missions and earns no rewards.');

INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_OCCUPANCY_UNKNOWN','无法读取同格单位，不能判断共存结果。'),
('en_US','LOC_SPC_EXPEDITION_GATE_OCCUPANCY_UNKNOWN','Could not read the units on this tile. Coexistence is unconfirmed.');

-- B183: bounded failure details with reliable source/capacity readback.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_FAILURE_STEP','失败环节：{1_Step}。'),
('en_US','LOC_SPC_EXPEDITION_GATE_FAILURE_STEP','Failed during {1_Step}.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_FAILURE_DETAIL','技术详情：{1_Detail}'),
('en_US','LOC_SPC_EXPEDITION_GATE_FAILURE_DETAIL','Technical details — {1_Detail}'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_READBACK_UNKNOWN','单位与容量回读未确认；不能按0团处理。请停止并回传。'),
('en_US','LOC_SPC_EXPEDITION_GATE_READBACK_UNKNOWN','Could not confirm the unit or capacity. Do not assume the slot is empty. Stop and send the report.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_SOURCE_RECORDED','记录来源：{1_City}（城市 #{2_ID}）；当前已暂停，不代表来源核对通过或已重新绑定。'),
('en_US','LOC_SPC_EXPEDITION_GATE_SOURCE_RECORDED','Recorded home city — {1_City} (#{2_ID}). The test is paused. This record does not confirm or renew the assignment.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_STEP_REQUEST','请求检查'),
('en_US','LOC_SPC_EXPEDITION_GATE_STEP_REQUEST','request validation'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_STEP_READ','单位与来源回读'),
('en_US','LOC_SPC_EXPEDITION_GATE_STEP_READ','unit and home city verification'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_STEP_CREATE','创建原型'),
('en_US','LOC_SPC_EXPEDITION_GATE_STEP_CREATE','prototype creation'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_STEP_DISPATCH','启动独立派遣'),
('en_US','LOC_SPC_EXPEDITION_GATE_STEP_DISPATCH','independent dispatch'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_STEP_TARGET','目标资格核对'),
('en_US','LOC_SPC_EXPEDITION_GATE_STEP_TARGET','destination eligibility check'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_STEP_CAPITAL','目标首都核对（GetCapitalCity）'),
('en_US','LOC_SPC_EXPEDITION_GATE_STEP_CAPITAL','destination capital check (GetCapitalCity)'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_STEP_ARRIVAL_CHECK','到达前核对'),
('en_US','LOC_SPC_EXPEDITION_GATE_STEP_ARRIVAL_CHECK','pre-arrival checks'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_STEP_RESTORE_MOVEMENT','到达前恢复移动接口'),
('en_US','LOC_SPC_EXPEDITION_GATE_STEP_RESTORE_MOVEMENT','restoring movement before arrival'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_STEP_PLACE_UNIT','精确放置（PlaceUnit）'),
('en_US','LOC_SPC_EXPEDITION_GATE_STEP_PLACE_UNIT','exact placement (PlaceUnit)'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_STEP_ARRIVAL_VERIFY','到达位置与其它单位核对'),
('en_US','LOC_SPC_EXPEDITION_GATE_STEP_ARRIVAL_VERIFY','arrival and nearby unit checks'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_STEP_END','移除验证团'),
('en_US','LOC_SPC_EXPEDITION_GATE_STEP_END','test unit removal'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_STEP_TURN','回合核对'),
('en_US','LOC_SPC_EXPEDITION_GATE_STEP_TURN','turn check'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_GATE_STEP_REFERENCE','城市引用核对'),
('en_US','LOC_SPC_EXPEDITION_GATE_STEP_REFERENCE','city reference check');

-- B184 Spy=1 isolation prototype (old keys retained).
INSERT INTO LocalizedText(Language,Tag,Text) VALUES
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME','人文考察团'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NAME','Humanities Expedition'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_DESCRIPTION','派遣人文考察团前往已遇见的外国主要文明。每个来源城市在同一文明首次成功完成每类任务时，各获得 1 份文化见闻。[NEWLINE][NEWLINE]考察团占用 1 个间谍名额，只执行考察任务。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_DESCRIPTION','Send this unit to a foreign major civilization you have met. The first success of each mission type in that civilization earns 1 Cultural Insight for its source city.[NEWLINE][NEWLINE]Uses 1 Spy slot. The unit carries out expedition missions only.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_TITLE','人文考察·Spy=1隔离验证'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_TITLE','Expedition: Spy=1 isolation'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_INTRO','验证：派遣后绑定 → 独立2回合计时 → 无奖励。暂占1个原生间谍名额；仅新建验证团可测试。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_INTRO','Verify arrival binding, an independent two-turn timer and no reward. Temporarily uses one native Spy slot. Create a fresh probe.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_INITIAL','请选择文化IV来源城，创建一支验证团。旧验证团须先结束。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_INITIAL','Select a Culture IV source and create one probe. End any old probe first.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_CREATE','① 创建Spy验证团'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_CREATE','1. Create Spy probe'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_CHECK','② 读取派遣与情报隔离'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_CHECK','2. Read travel/source isolation'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_DISPATCH','③ 原生派遣'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_DISPATCH','3. Native dispatch'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_YES','是'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_YES','yes'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NO','否'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NO','no'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_RESERVED','途中/身份未确认：容量仍保留；当前可见验证团{1}支。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_RESERVED','Travelling/unconfirmed identity: capacity reserved; {1} visible probes.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_UNBOUND','旧团或未绑定团：只计入容量，可明确结束，不自动接回来源。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_UNBOUND','Old/unbound probe: counts against capacity; explicit END only, no automatic rebinding.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_JOURNEY','原生派遣至{1}；预计T{2}附近抵达，届时核对完整原生命名。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_JOURNEY','Native travel to {1}; expected near T{2}, followed by native-name verification.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_AUDIT','原生上限 {1}→{2}；普通间谍 {3}→{4}；来源城可训练普通间谍 {5}→{6}。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_AUDIT','Native maximum {1}→{2}; ordinary spies {3}→{4}; source can train ordinary Spy {5}→{6}.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_CLASSIFIED','原生Spy分类总数：{1}。隔离观察：{2}。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_CLASSIFIED','Native Spy-class count: {1}. Isolation observation: {2}.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_COMPARE_UNKNOWN','无法确认；仅为观察结果'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_COMPARE_UNKNOWN','unknown; diagnostic observation only'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_COMPARE_CHANGED','出现变化，需核对；不等于已证明干扰原因'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_COMPARE_CHANGED','changed; attribution requires review'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_COMPARE_SCOPED_UNCHANGED','上述可读项未变；不证明所有间谍名额完全隔离'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_COMPARE_SCOPED_UNCHANGED','readable fields unchanged; not proof of complete native slot isolation'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_COMPARE_PARTIAL','仅部分可读；训练名额是否受影响尚未证明'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_COMPARE_PARTIAL','partial; native training-slot isolation unproved'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_TIMING','派遣{1}T＋建立{2}T；原生允许派遣：{3}。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_TIMING','Travel {1}T + establish {2}T; native travel allowed: {3}.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_READ_ERROR','接口读取未确认：{1}'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_READ_ERROR','Unconfirmed API read: {1}'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_GAIN','目标情报源剩余：{1}T；任务可用：{2}；未察觉成功：{3}，暴露后逃离成功：{4}（原始概率）。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_GAIN','Target sources remaining: {1}T; eligible: {2}; undetected success: {3}, detected/escape success: {4} (raw probabilities).'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_GAIN_BLOCKED','获取情报源：禁止执行。原生情报状态与HD完成奖励尚无定域隔离证据；成功率100%不代表无副作用。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_GAIN_BLOCKED','Gain Sources: execution blocked. Native sources and HD completion rewards lack scoped isolation; 100% success is not absence of side effects.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_EVENTS','观察期间玩家级间谍完成事件：{1}；最近操作：{2}。归属未确认，不按名字猜测。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_EVENTS','Player-level Spy completion events during observation: {1}; latest operation: {2}. Attribution unknown; no name matching.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_STOP_HINT','出现暂停、原生任务弹窗或额外奖励请停止；旧/未绑定团只能明确结束。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_STOP_HINT','Stop on a hold, native mission popup or unexpected reward. Old/unbound probes allow explicit END only.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_BOUND_REQUIRED','考察团尚未确认绑定来源城市或已暂停，当前无法派遣。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_BOUND_REQUIRED','The source city is awaiting confirmation. Travel is unavailable.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_PHASE_IDLE','尚未创建本次验证团'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_PHASE_IDLE','No session probe yet'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_PHASE_CREATING','正在确认创建结果'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_PHASE_CREATING','Confirming creation'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_PHASE_CREATED','验证团已创建，可读取派遣条件'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_PHASE_CREATED','Probe created; read travel conditions'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_PHASE_TRAVELLING','原生派遣中，容量与来源记录保留'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_PHASE_TRAVELLING','Native travel in progress; capacity/source retained'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_PHASE_ARRIVED','已抵达；身份与原来源绑定已核对，可开始无奖励任务。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_PHASE_ARRIVED','Arrived; native name and original source verified. The no-reward task is available.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_PHASE_HELD','实验暂停；保留原单位/来源记录，不猜测恢复'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_PHASE_HELD','Probe held; unit/source record retained without guessed recovery'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_PHASE_ENDING','正在确认结束结果'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_PHASE_ENDING','Confirming END'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_PHASE_ENDED','本次验证团已结束'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_PHASE_ENDED','Probe ended');

-- B185 owned timer and exact-type native UI isolation.
INSERT INTO LocalizedText(Language,Tag,Text) VALUES
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_MANAGE','管理人文考察团：打开自有派遣/任务窗口'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_MANAGE','Manage Expedition'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_TASK','④ 无奖励任务（2回合）'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_TASK','4. No-reward task (two turns)'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_BOUND','原生命名核对成功；创建编号{1} → 当前编号{2}，原来源保留。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_BOUND','Native name verified; created ID {1} → current ID {2}, original source retained.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_TASK_PROGRESS','独立任务：T{1}开始，T{2}到期；完成次数{3}/1；奖励：无。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_TASK_PROGRESS','Own task: started T{1}, due T{2}; completions {3}/1; reward: none.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_TASK_ISOLATION','情报源剩余回合 {1}→{2}；当前原生任务 {3}（-1=无）；本玩家原生任务完成事件新增 {4}。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_TASK_ISOLATION','Source turns {1}→{2}; native operation {3} (-1=none); additional player-level native completion events: {4}.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_TASK_REQUIRES_ARRIVAL','考察团须先抵达目标城市并确认来源绑定，才能开始任务。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_TASK_REQUIRES_ARRIVAL','The Expedition must arrive and have a confirmed source city before starting a mission.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_TASK_NATIVE_NOT_IDLE','无法确认考察团当前空闲，任务未启动。请刷新报告并保留异常信息。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_TASK_NATIVE_NOT_IDLE','Could not confirm the Expedition is idle. The mission did not start.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_PHASE_TASK_RUNNING','无奖励任务计时中；窗口关闭也会继续计时。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_PHASE_TASK_RUNNING','Independent no-reward task running; closing this window does not stop it.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_PHASE_TASK_COMPLETE','无奖励任务完成；仅完成计时，没有发放任何奖励。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_PHASE_TASK_COMPLETE','No-reward task complete; only the timer completed, with no reward granted.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_COMPARE_SLOT_COST_ACCEPTED','原生名额/途中状态变化：暂接受；不代表原生容量独立'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_COMPARE_SLOT_COST_ACCEPTED','Native slot/travel-state change accepted temporarily; native capacity is not independent');

-- B186: bounded arrival identity diagnostics; no raw marker or state mutation.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_RETAINED_SOURCE','记录来源：{1}（城市 #{2}）；记录仍保留，但尚未确认与当前单位绑定。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_RETAINED_SOURCE','Recorded source: {1} (city #{2}); retained, but not verified as bound to the current unit.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_IDENTITY_SUMMARY','身份读取：可见标记={1}；精确查询标记={2}；地块枚举={3}；来源引用={4}。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_IDENTITY_SUMMARY','Identity read: visible marker={1}; exact-lookup marker={2}; plot membership={3}; source reference={4}.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_IDENTITY_IDS','创建/追踪/可见编号：{1} / {2} / {3}；验证团集合数量：{4}。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_IDENTITY_IDS','Created/tracked/observed IDs: {1} / {2} / {3}; prototype collection count: {4}.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_IDENTITY_LOOKUPS','旧编号查询→{1}（{2}）；追踪编号查询→{3}（{4}）；可见编号查询→{5}（{6}）。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_IDENTITY_LOOKUPS','Created-ID lookup→{1} ({2}); tracked-ID lookup→{3} ({4}); observed-ID lookup→{5} ({6}).'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_IDENTITY_TURN','本次读取T{1}；预计抵达T{2}。未确认身份时不会启动任务。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_IDENTITY_TURN','Read at T{1}; arrival expected T{2}. An unconfirmed identity cannot start a task.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_IDENTITY_MATCH','匹配'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_IDENTITY_MATCH','match'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_IDENTITY_ABSENT','未发现'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_IDENTITY_ABSENT','absent'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_IDENTITY_MISMATCH','不匹配'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_IDENTITY_MISMATCH','mismatch'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_IDENTITY_UNREADABLE','无法可靠读取'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_IDENTITY_UNREADABLE','unreadable'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_IDENTITY_NO_UNIT','没有可读对象'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_IDENTITY_NO_UNIT','no readable unit'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_IDENTITY_NO_SESSION','无本次身份记录'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_IDENTITY_NO_SESSION','no session identity'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_IDENTITY_WRONG_UNIT','Owner/类型不符'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_IDENTITY_WRONG_UNIT','wrong owner/type'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_IDENTITY_AMBIGUOUS','多个候选，停止绑定'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_IDENTITY_AMBIGUOUS','multiple candidates; no binding'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_IDENTITY_PRESENT','包含该单位'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_IDENTITY_PRESENT','includes unit'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_IDENTITY_OFF_MAP','原生途中/地图外'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_IDENTITY_OFF_MAP','native travel/off-map');

-- B187 native-name preparation and raw before/after readback.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_PREFIX','人文考察团·'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NAME_PREFIX','Expedition · '),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_PHASE_NAMING','正在准备名称；读回确认前不能派遣。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_PHASE_NAMING','Preparing the name; dispatch is blocked until readback matches.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_READBACK','预期名称：{1}[NEWLINE]实际名称：{2}[NEWLINE]派遣前确认：{3}'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NAME_READBACK','Expected name: {1}[NEWLINE]Observed name: {2}[NEWLINE]Pre-dispatch confirmation: {3}'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_VERIFIED','已确认；抵达后仍需重新匹配'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NAME_VERIFIED','verified; arrival must match again'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_WAITING','尚未确认'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NAME_WAITING','not yet verified'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_IDENTITY_SUMMARY','身份读取：可见名称={1}；精确查询名称={2}；地块枚举={3}；来源引用={4}。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_IDENTITY_SUMMARY','Identity read: visible name={1}; exact-lookup name={2}; plot membership={3}; source reference={4}.');

-- B188: separate UI publication readiness, native command and name confirmation.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_STAGE','名称准备：{1}[NEWLINE]读取详情：{2}'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NAME_STAGE','Name preparation: {1}[NEWLINE]Read detail: {2}'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_STAGE_READINESS','等待界面读到新考察团（最多10秒）'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NAME_STAGE_READINESS','waiting for the new unit in UI (up to 10 seconds)'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_STAGE_COMMAND','单位已核对；检查并提交一次改名'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NAME_STAGE_COMMAND','unit verified; checking and submitting one rename'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_STAGE_READBACK','已提交改名；等待名称读回（最多10秒）'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NAME_STAGE_READBACK','rename submitted; waiting for name readback (up to 10 seconds)'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_STAGE_GAMEPLAY','界面名称一致；等待游戏逻辑确认'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NAME_STAGE_GAMEPLAY','UI name matches; awaiting Gameplay confirmation'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_STAGE_CONFIRMED','已确认，可以派遣'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NAME_STAGE_CONFIRMED','confirmed; ready to dispatch');

INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_STAGE_CANCELLED','准备已因关闭窗口取消；不会自动重试。若仍未确认，请结束并移除验证团'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NAME_STAGE_CANCELLED','preparation cancelled on close; no automatic retry. If still unconfirmed, use END');

-- B189: native automatic naming; no NAME_UNIT command.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_PHASE_NAMING','等待原生姓名；尚不能派遣'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_PHASE_NAMING','Waiting for a native name; dispatch unavailable'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_STAGE_READING','观察引擎分配的姓名'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NAME_STAGE_READING','Observing the engine-assigned name'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_POOL','已加载姓名池：{1}，{2}个姓名。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NAME_POOL','Loaded name pool: {1}, {2} names.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_OBSERVATION','当前原生姓名：{1}；默认名：{2}；姓名池{3}条／途中间谍{4}。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NAME_OBSERVATION','Observed raw name: {1}; default: {2}; pool {3} / off-map spies {4}.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_READBACK','本次确认姓名：{1}[NEWLINE]当前读回：{2}[NEWLINE]姓名核对：{3}'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NAME_READBACK','Accepted session name: {1}[NEWLINE]Current readback: {2}[NEWLINE]Name check: {3}');


-- B190 task-owned native activity. Display only; Gameplay remains authoritative.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_PHASE_TASK_PREPARING','正在准备任务状态；确认后开始计时。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_PHASE_TASK_PREPARING','Preparing task activity; timing begins after confirmation.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ACTIVITY_SLEEP','正在让考察团进入任务状态，请稍候。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ACTIVITY_SLEEP','Entering task activity; please wait.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ACTIVITY_ASLEEP','任务进行中，请等待任务结束。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ACTIVITY_ASLEEP','Mission in progress. Wait for it to end before choosing the next action.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ACTIVITY_RELEASE','正在释放任务活动占用，请稍候。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ACTIVITY_RELEASE','Releasing task activity; please wait.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ACTIVITY_NONE','任务活动占用已释放。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ACTIVITY_NONE','Task activity released.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ACTIVITY_BLOCKED','任务状态异常，操作已暂停。请保留报告。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ACTIVITY_BLOCKED','The mission is paused. Keep the Expedition Verification report.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ACTIVITY_ERROR','任务状态异常：{1}'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ACTIVITY_ERROR','Task activity error: {1}'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ACTIVITY_WAIT','任务进行中或正在结束，请等待当前活动完成。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ACTIVITY_WAIT','Wait for the current mission to finish.');


-- B191: a held task does not by itself prove lost source identity.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_HELD_MATCH','本次读取确认：当前单位、姓名及来源引用仍匹配；任务已暂停，不代表绑定丢失。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_HELD_MATCH','This read confirms matching unit, name and source reference. The task is held; binding loss is not demonstrated.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_HELD_RECHECK','任务暂停；来源记录保留，当前绑定请刷新核对。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_HELD_RECHECK','Task held; source record retained. Refresh to verify the current binding.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_HELD_SOURCE','保留的来源记录：{1}（城市 #{2}）。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_HELD_SOURCE','Retained source record: {1} (city #{2}).');

INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ACTIVITY_FAILURE','任务状态异常：{1}[NEWLINE]错误代码：{2}'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ACTIVITY_FAILURE','Task activity error: {1}[NEWLINE]Error code: {2}'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ACTIVITY_CAUSE_DATA','任务活动所需的原生动作定义不可用。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ACTIVITY_CAUSE_DATA','A required native action definition is unavailable.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ACTIVITY_CAUSE_API','当前界面缺少所需的原生接口。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ACTIVITY_CAUSE_API','A required native API is unavailable in this UI context.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ACTIVITY_CAUSE_DENIED','原生引擎未允许或未接受本次活动操作。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ACTIVITY_CAUSE_DENIED','The native engine did not allow or accept this activity action.');


-- B192: read-only startup sample; this does not authorize an activity request.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_DIAGNOSTIC_HEADER','启动时活动诊断 · 回合 {1}（历史采样，非实时状态）'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_DIAGNOSTIC_HEADER','Startup activity diagnostic · turn {1} (historical sample, not live state)'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_DIAGNOSTIC_ACTIVITY','实际活动：{1}；待命就绪：{2}'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_DIAGNOSTIC_ACTIVITY','Actual activity: {1}; ready: {2}'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_DIAGNOSTIC_ENUM_A','活动枚举 AWAKE：{1}；HOLD：{2}'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_DIAGNOSTIC_ENUM_A','Activity enums AWAKE: {1}; HOLD: {2}'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_DIAGNOSTIC_ENUM_B','活动枚举 SLEEP：{1}；OPERATION：{2}'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_DIAGNOSTIC_ENUM_B','Activity enums SLEEP: {1}; OPERATION: {2}'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_DIAGNOSTIC_SPY','原生间谍任务：{1}；结束回合：{2}'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_DIAGNOSTIC_SPY','Native spy operation: {1}; end turn: {2}'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_DIAGNOSTIC_SLEEP_HASH','原生 SLEEP 动作 Hash：{1}'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_DIAGNOSTIC_SLEEP_HASH','Native SLEEP action Hash: {1}'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_DIAGNOSTIC_ELIGIBILITY','原生 SLEEP 资格：{1}；原始返回值：{2}'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_DIAGNOSTIC_ELIGIBILITY','Native SLEEP eligibility: {1}; raw return: {2}'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_DIAGNOSTIC_ALLOWED','允许'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_DIAGNOSTIC_ALLOWED','Allowed'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_DIAGNOSTIC_DENIED','不允许'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_DIAGNOSTIC_DENIED','Denied'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_DIAGNOSTIC_UNKNOWN','未知'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_DIAGNOSTIC_UNKNOWN','Unknown');


-- B193: exact failure-time guard sample, separate from the startup observation.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_HEADER','失败时活动诊断 · 回合 {1}（失败瞬间采样）'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_HEADER','Failure-time activity diagnostic · turn {1} (sample at failure)'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_PHASE','失败阶段：{1}；错误：{2}'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_PHASE','Failure phase: {1}; error: {2}'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_PHASE_PRE_REQUEST_GUARD','SLEEP 请求前的活动检查'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_PHASE_PRE_REQUEST_GUARD','activity guard before the SLEEP request'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_PHASE_POST_REQUEST_READBACK','SLEEP 请求后的活动读回'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_PHASE_POST_REQUEST_READBACK','activity readback after the SLEEP request'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_PHASE_UNKNOWN','未知'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_PHASE_UNKNOWN','unknown'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_ACTIVITY','失败时实际活动：{1}'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_ACTIVITY','Actual activity at failure: {1}'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_REQUEST','本次已请求 SLEEP：{1}；SLEEP 尝试标记：{2}（不代表引擎已接受）'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_REQUEST','SLEEP requested for this job: {1}; SLEEP attempt recorded: {2} (not proof of native acceptance)'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_EQUAL_A','精确相等 AWAKE：{1}；HOLD：{2}'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_EQUAL_A','Exact equality AWAKE: {1}; HOLD: {2}'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_EQUAL_B','精确相等 SLEEP：{1}；OPERATION：{2}'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_EQUAL_B','Exact equality SLEEP: {1}; OPERATION: {2}');


-- B194: timeout preserves the last valid activity read, not a new deadline query.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_TIMEOUT_HEADER','等待超时诊断 · 回合 {1}（活动取自最近有效读取，非超时瞬间新读取）'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_TIMEOUT_HEADER','Activity timeout diagnostic · turn {1} (last valid read, not a fresh query at timeout)'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_PHASE_PENDING_TIMEOUT','SLEEP 已请求，等待确认超时'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_PHASE_PENDING_TIMEOUT','SLEEP requested; confirmation wait timed out'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_TIMING','超时时已等待：{1}秒；最近有效读取：等待{2}秒时（回合{3}）'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_TIMING','Elapsed at timeout: {1}s; last valid read at {2}s (turn {3})'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_TIMEOUT_ACTIVITY','最近有效读取的活动：{1}'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_FAILURE_DIAGNOSTIC_TIMEOUT_ACTIVITY','Activity from the last valid read: {1}');

-- B196: explicit normal action views; diagnostic copy remains separate.
INSERT OR REPLACE INTO LocalizedText (Language, Tag, Text) VALUES
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ACTION_ARCHIVE','选择归档城市'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ACTION_ARCHIVE','Choose an Archive City'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ARCHIVE_HINT','将今后的见闻归入一座己方文化城市。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ARCHIVE_HINT','Choose one of your Culture cities to receive future Insights.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ARCHIVE_CONFIRM','确认挂靠'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ARCHIVE_CONFIRM','Assign Expedition'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ARCHIVE_CHOOSE','请选择归档城市'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ARCHIVE_CHOOSE','Select an archive city.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ARCHIVE_EMPTY','当前没有可挂靠的文化城市。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ARCHIVE_EMPTY','You have no eligible Culture city.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ARCHIVE_PARTIAL','部分城市的身份暂时无法确认。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ARCHIVE_PARTIAL','Some cities could not be checked.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ARCHIVE_CHANGED','城市或考察团状态已变。请重新打开城市列表。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ARCHIVE_CHANGED','The city or Expedition has changed. Reopen the list.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ACTION_TRAVEL','派遣到新城市'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ACTION_TRAVEL','Travel to a New City'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ACTION_TASK','任务'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ACTION_TASK','Tasks'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ACTION_UNAVAILABLE','当前无法执行此操作，请确认考察团状态与所选目标。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ACTION_UNAVAILABLE','This action is unavailable for the selected Expedition or destination.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_TRAVEL_INTRO','本批只列出已遇见外国主要文明的已揭示首都；确认时检查原生派遣条件。考察团容量与来源城绑定保持不变。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_TRAVEL_INTRO','This batch lists only revealed capitals of met foreign major civilizations. Confirmation checks native travel eligibility; expedition capacity and source-city binding stay unchanged.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_TASK_INTRO','当前原型仅提供一次无奖励的 2 回合任务。确认休眠后开始计时；关闭窗口不会中断任务。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_TASK_INTRO','This prototype offers one no-reward, two-turn task. Timing starts after SLEEP is confirmed; closing the window does not interrupt it.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_TRAVEL_CONFIRM','确认派遣'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_TRAVEL_CONFIRM','Confirm Travel'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_TASK_CONFIRM','开始无奖励任务（2回合）'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_TASK_CONFIRM','Start no-reward task (2 turns)'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_SELECTION_CHANGED','所选考察团正在核对。若已切换单位，请关闭窗口，从该团的按钮重新打开。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_SELECTION_CHANGED','Checking the selected Expedition. If you changed units, reopen this window from the new selection.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_TEAM','考察团：{1}'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_TEAM','Expedition: {1}'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_SOURCE','来源城市：{1}'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_SOURCE','Source city: {1}'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_DESTINATION','所在／目标城市：{1}'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_DESTINATION','Current city or destination: {1}'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_REMAINING','剩余：{1}回合'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_REMAINING','Turns remaining: {1}'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_NAME_UNKNOWN','尚未确认'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_NAME_UNKNOWN','Unconfirmed'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_ONE_SHOT','任务已结束。考察团恢复待命后，可在此城执行其他未完成的考察，或派遣至新城市。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_ONE_SHOT','The mission has ended. Once the Expedition is ready, choose another available mission here or travel to a new city.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_PHASE_CREATED','状态：待派遣'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_PHASE_CREATED','Status: Ready to travel'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_PHASE_ARRIVED','状态：已抵达，可以开始任务'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_PHASE_ARRIVED','Status: Arrived'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_PHASE_TRAVELLING','状态：派遣中'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_PHASE_TRAVELLING','Status: Traveling'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_PHASE_TASK_PREPARING','状态：任务准备中（尚未开始计时）'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_PHASE_TASK_PREPARING','Status: Preparing mission'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_PHASE_TASK_RUNNING','状态：任务进行中'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_PHASE_TASK_RUNNING','Status: Mission in progress'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_PHASE_TASK_COMPLETE','状态：考察任务已结束'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_PHASE_TASK_COMPLETE','Status: Mission ended'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_PHASE_HELD','状态：已暂停（状态待核对）'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_PHASE_HELD','Status: Paused, awaiting confirmation'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_PHASE_ENDING','状态：结束中'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_PHASE_ENDING','Status: Ending'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_PHASE_ENDED','状态：考察团已结束'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_PHASE_ENDED','Status: Expedition ended');

-- B197: native-style sidebar presentation, no new task or reward.
INSERT OR REPLACE INTO LocalizedText (Language,Tag,Text) VALUES
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_SIDEBAR_TRAVEL_HINT','请先选择目的地，再点击确认派遣。确认派遣前请核对行程耗时与目标城市的考察条件。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_SIDEBAR_TRAVEL_HINT','Select a destination. Check travel time and available missions before confirming.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_SIDEBAR_TASK_HINT','选择任务，使用下方按钮确认开始。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_SIDEBAR_TASK_HINT','Choose a mission, then select Start Mission.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_SIDEBAR_TASK_NAME','无奖励验证任务'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_SIDEBAR_TASK_NAME','No-reward test task'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_SIDEBAR_TASK_DETAILS','在当前城市停留2回合，不发放奖励。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_SIDEBAR_TASK_DETAILS','Remain in the current city for 2 turns without rewards.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_SIDEBAR_TASK_LOCATION','[ICON_LocationPip] 当前城市'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_SIDEBAR_TASK_LOCATION','[ICON_LocationPip] Current city'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_SIDEBAR_CIV_UNKNOWN','文明信息未知'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_SIDEBAR_CIV_UNKNOWN','Civilization unavailable');

-- B198: native-layout labels and readable scoped failure reasons.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_START_TASK','开始任务'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_START_TASK','Start Mission'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_TRAVEL_PREVIEW','派遣预览'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_TRAVEL_PREVIEW','Travel preview'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_TRAVEL_CARD','派遣至所选城市'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_TRAVEL_CARD','Travel to selected city'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_TRAVEL_DETAILS','抵达后可选择无奖励验证任务。此处显示预计派遣与建立联络的总回合数，确认时重新核对。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_TRAVEL_DETAILS','After arrival, select the no-reward test task. This preview shows travel plus establishment turns; confirmation checks them again.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_TIMING_UNKNOWN','预计时间暂时无法读取；确认时重新核对。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_TIMING_UNKNOWN','Travel time unavailable. It will be checked when you confirm.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_PREFLIGHT_UNKNOWN','考察团或目标的派遣条件尚未确认，未发送派遣请求。请重新打开。若仍失败，请查看 P0「人文考察·验证」报告。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_PREFLIGHT_UNKNOWN','The Expedition or destination could not be verified. No travel request was sent. Reopen the destination list.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_FAILURE_CREATION','准备考察团时普通间谍状态发生变化或无法读取，本团已暂停。请查看 P0「人文考察·验证」报告。结束本团后可重新训练。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_FAILURE_CREATION','The Expedition is paused because ordinary Spy status could not be verified. See Expedition Verification in P0.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_FAILURE_TARGET','目标城市已变化或无法确认，无法派遣。请重新打开目的地列表。详细原因见 P0 报告。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_FAILURE_TARGET','The destination changed or could not be confirmed. Open the destination list again.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_FAILURE_NATIVE','游戏未确认或拒绝派遣。请查看 P0「人文考察·验证」报告，不要连续重复提交。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_FAILURE_NATIVE','Travel was rejected or has not been confirmed. Do not submit again. See Expedition Verification in P0.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_FAILURE_UNKNOWN','考察团已暂停或操作失败。请保留 P0「人文考察·验证」报告中的错误信息。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_FAILURE_UNKNOWN','The Expedition is paused or the action failed. Keep the Expedition Verification report.');


-- B199: explicit choices and mission-only relocation preview.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_SELECT_CITY','请选择目的地'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_SELECT_CITY','Select a destination.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_SELECT_TASK','请选择任务，再确认开始。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_SELECT_TASK','Select a mission to start.'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_MISSION_PREVIEW','任务预览'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_MISSION_PREVIEW','Mission Preview'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_MISSION_PREVIEW_DETAILS','抵达后可开始一次2回合的无奖励任务。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_MISSION_PREVIEW_DETAILS','After arrival, start one two-turn task without rewards.');


-- B199: partial foreign location data is not a complete empty result.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_LOCATIONS_INCOMPLETE','地点信息未完整确认'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_LOCATIONS_INCOMPLETE','Locations awaiting confirmation'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NORMAL_LOCATIONS_INCOMPLETE_TT','仅显示已确认的地点；其余地点暂时无法完整读取，不代表不存在。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_NORMAL_LOCATIONS_INCOMPLETE_TT','Confirmed locations are shown here. Other locations are still being checked.');

-- B201: persistence and fresh activity recovery; no gameplay naming changes.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ACTIVITY_ARMED','任务开始请求已保存，等待单位进入休眠'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ACTIVITY_ARMED','Task request saved; waiting for native sleep'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ACTIVITY_RECOVER','正在核对读档后的单位活动，不重发原生指令'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ACTIVITY_RECOVER','Checking the Expedition after loading…'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_PERSISTENCE','考察团记录：{1}；记录代次：{2}'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_PERSISTENCE','Expedition record: {1}; generation: {2}'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_PERSISTENCE_ABSENT','无本批保存记录'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_PERSISTENCE_ABSENT','No saved batch record'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_PERSISTENCE_CONFIRMED','已保存并读回确认'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_PERSISTENCE_CONFIRMED','Saved and confirmed by readback'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_PERSISTENCE_RESTORED','已从存档恢复'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_PERSISTENCE_RESTORED','Restored from save'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_PERSISTENCE_UNAVAILABLE','无法可靠读取；容量保留，禁止新建'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_PERSISTENCE_UNAVAILABLE','Record unavailable; capacity reserved, creation blocked');

-- B202 normal training presentation.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_EXPEDITION_TRAINING_HELP','本城文化启用等级达到四级时可训练。全国同时最多 1 支，已排队的考察团也占名额。[NEWLINE][NEWLINE]训练成本沿用间谍公式，训练次数独立累计。来源城市确认后，可选择「派遣到新城市」或「任务」。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_PHASE_TRAINING','训练中（名额已保留）');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_EXPEDITION_TRAINING_HELP','Train a Humanities Expedition in a city with Culture active at Level 4. Your civilization can have 1 at a time, including queued Expeditions.[NEWLINE][NEWLINE]Training uses the Spy cost formula with a separate Expedition count. After the source city is confirmed, use Travel to a New City or Tasks.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_EXPEDITION_SPY_PHASE_TRAINING','In training (slot reserved)');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_TRAINING_ERROR','训练或自动登记未确认：{1_Reason}。请查看原因并保留报告；未确认的名额不会自动释放。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_EXPEDITION_SPY_TRAINING_ERROR','Training is awaiting confirmation: {1_Reason}. Keep the report. The slot remains reserved.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_EXPEDITION_TRAINING_NATIVE_DENIED','原生生产条件未满足（例如间谍名额不足）；训练未开始，已释放本次预留。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_EXPEDITION_TRAINING_NATIVE_DENIED','Training could not start. Check the Production requirements, including available Spy slots.');

-- B203: normal-training readiness, separate from free diagnostic creation.
INSERT OR REPLACE INTO LocalizedText (Language, Tag, Text) VALUES
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_TRAINED_COUNT','考察团：{1_Count}／1（城市训练）。'),
('en_US','LOC_SPC_EXPEDITION_SPY_TRAINED_COUNT','Trained Expeditions: {1_Count}/1'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_PENDING','正在确认考察团身份，请稍候；无需打开 P0 面板。'),
('en_US','LOC_SPC_EXPEDITION_SPY_NAME_PENDING','Confirming Expedition identity; please wait. Opening P0 is not required.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_WAITING','原生姓名暂未就绪。重新选择本团或下个玩家回合会有限重试；名额与来源保留。'),
('en_US','LOC_SPC_EXPEDITION_SPY_NAME_WAITING','Native name is not ready. Reselect the team or wait for the next player turn for a bounded retry. Capacity and source are retained.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_STOPPED','身份确认已暂停：{1_Reason}。请保留此信息；不要另建考察团。'),
('en_US','LOC_SPC_EXPEDITION_SPY_NAME_STOPPED','Identity could not be confirmed: {1_Reason}. Keep the report. The Expedition still occupies its slot.');

-- B204: one readable stage/reason, including absence of an initialized observer.
INSERT OR REPLACE INTO LocalizedText (Language, Tag, Text) VALUES
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_NOT_STARTED','身份确认服务尚未启动。请截图保留此状态；不必继续等待。'),
('en_US','LOC_SPC_EXPEDITION_SPY_NAME_NOT_STARTED','Could not start the Expedition’s identity check. Keep the report.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_NOT_OBSERVED','身份确认服务已启动，但尚未读取本团。请截图保留此状态。'),
('en_US','LOC_SPC_EXPEDITION_SPY_NAME_NOT_OBSERVED','The Expedition’s identity is awaiting confirmation.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_READING','正在读取本团的原生身份信息。'),
('en_US','LOC_SPC_EXPEDITION_SPY_NAME_READING','Checking the Expedition’s name…'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_PENDING','原生身份信息暂未就绪：{1_Reason}。名额与来源已保留。'),
('en_US','LOC_SPC_EXPEDITION_SPY_NAME_PENDING','Identity awaiting confirmation: {1_Reason}. The source and slot are reserved.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_CONFIRMING','原生姓名已核对，正在等待绑定确认。无需打开 P0 面板。'),
('en_US','LOC_SPC_EXPEDITION_SPY_NAME_CONFIRMING','Confirming the Expedition’s name and source city…'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_RETRY_WAIT','本次等待已结束：{1_Reason}。重新选择本团或下个玩家回合会有限重试；名额与来源保留。'),
('en_US','LOC_SPC_EXPEDITION_SPY_NAME_RETRY_WAIT','Identity awaiting confirmation: {1_Reason}. Reselect the Expedition or wait until next turn. The source and slot are reserved.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_REASON_UNASSIGNED','游戏尚未分配原生姓名'),
('en_US','LOC_SPC_EXPEDITION_SPY_NAME_REASON_UNASSIGNED','name not yet assigned'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_REASON_UNIT','新单位尚未出现在界面读取中'),
('en_US','LOC_SPC_EXPEDITION_SPY_NAME_REASON_UNIT','new Expedition not yet visible'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_REASON_OFFMAP','暂时无法核对在途间谍的重名情况'),
('en_US','LOC_SPC_EXPEDITION_SPY_NAME_REASON_OFFMAP','cannot check the names of Spies in transit'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_REASON_ACK','尚未收到可靠的绑定确认；不会重复提交'),
('en_US','LOC_SPC_EXPEDITION_SPY_NAME_REASON_ACK','source binding awaiting confirmation'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_REASON_RETRIES','本次会话的有限重试已用完'),
('en_US','LOC_SPC_EXPEDITION_SPY_NAME_REASON_RETRIES','identity check has stopped'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_REASON_READ','原生身份读取发生异常'),
('en_US','LOC_SPC_EXPEDITION_SPY_NAME_REASON_READ','could not read the Expedition’s name'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_NAME_REASON_OBSERVER','身份确认服务发生异常'),
('en_US','LOC_SPC_EXPEDITION_SPY_NAME_REASON_OBSERVER','identity check failed');

-- B205 bounded diagnostic trace; never gameplay state.
INSERT OR REPLACE INTO LocalizedText (Language, Tag, Text) VALUES
('zh_Hans_CN','LOC_SPC_EXPEDITION_TRAIN_DIAG_HEADER','训练诊断（仅记录，不修复）'),
('en_US','LOC_SPC_EXPEDITION_TRAIN_DIAG_HEADER','Training diagnostics (observation only)'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_TRAIN_DIAG_STATE','保留 {1} 条；限额抑制 {2}；记录异常 {3}；日志出口 {4}。下方 cost 为定义值/原生查询值。'),
('en_US','LOC_SPC_EXPEDITION_TRAIN_DIAG_STATE','Retained {1}; budget-suppressed {2}; record errors {3}; log sink {4}. Cost below: definition/native query.');

-- B212: Design mission names and tooltips (Culture D0049). English is a placeholder (Design has no en_US reference).
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_MISSION_PEOPLE_NAME','风土考察'),
('en_US','LOC_SPC_EXPEDITION_SPY_MISSION_PEOPLE_NAME','Survey Local Customs'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_MISSION_WORKS_NAME','艺文采撷'),
('en_US','LOC_SPC_EXPEDITION_SPY_MISSION_WORKS_NAME','Study Great Works'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_MISSION_PLACES_NAME','奇观巡礼'),
('en_US','LOC_SPC_EXPEDITION_SPY_MISSION_PLACES_NAME','Wonder Pilgrimage'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_MISSION_PEOPLE_TOOLTIP','考察该文明的社会生活与风俗。首次成功为来源城市取得 1 份文化见闻。[NEWLINE]目标须为该文明实际控制的现任首都。每个来源城市对该文明仅可成功一次。'),
('en_US','LOC_SPC_EXPEDITION_SPY_MISSION_PEOPLE_TOOLTIP','Study the civilization’s customs in its current capital under its control.[NEWLINE][NEWLINE]The first successful survey earns 1 Cultural Insight for the source city. Each source city can complete it once per civilization.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_MISSION_WORKS_TOOLTIP','品鉴该文明城市中的合格巨作，作品留在原处。[NEWLINE][NEWLINE]每个来源城市在同一文明首次成功采撷时，获得 1 份文化见闻。'),
('en_US','LOC_SPC_EXPEDITION_SPY_MISSION_WORKS_TOOLTIP','Visit a city of this civilization with an eligible Great Work. Its Great Works stay in place.[NEWLINE][NEWLINE]The first successful study earns 1 Cultural Insight for the source city. Each source city can complete it once per civilization.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_MISSION_PLACES_TOOLTIP','巡礼该文明城市中的一座已建成奇观。[NEWLINE][NEWLINE]每个来源城市在同一文明首次成功巡礼时，获得 1 份文化见闻。'),
('en_US','LOC_SPC_EXPEDITION_SPY_MISSION_PLACES_TOOLTIP','Survey a completed Wonder in a city of this civilization.[NEWLINE][NEWLINE]Each source city earns 1 Cultural Insight for its first successful pilgrimage in this civilization.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_MISSION_AVAILABLE','可执行 · 2回合'),
('en_US','LOC_SPC_EXPEDITION_SPY_MISSION_AVAILABLE','Available · 2 turns'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_MISSION_DONE','已完成（当前来源城对该文明已归档）'),
('en_US','LOC_SPC_EXPEDITION_SPY_MISSION_DONE','Already completed for this source city and civilization'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_MISSION_NO_TARGET','此城没有符合条件的目标'),
('en_US','LOC_SPC_EXPEDITION_SPY_MISSION_NO_TARGET','No eligible target in this city'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_MISSION_UNAVAILABLE','所选任务在此城不可执行或已完成。'),
('en_US','LOC_SPC_EXPEDITION_SPY_MISSION_UNAVAILABLE','This mission is unavailable here or has already been completed.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_INSIGHTS','文化见闻：历史累计 {1_History} ｜ 当前有效 {2_Effective}'),
('en_US','LOC_SPC_EXPEDITION_SPY_INSIGHTS','Cultural Insights: {1_History} recorded, {2_Effective} effective');

-- Explicit uncertainty is not cancellation or successful completion.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_MISSION_FACTS_UNKNOWN','目标条件等待确认。本次检查保留当前任务资格，尚未发放文化见闻。'),
('en_US','LOC_SPC_EXPEDITION_SPY_MISSION_FACTS_UNKNOWN','The mission target is awaiting confirmation. This check keeps its current status.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_MISSION_FACTS_DETAIL','诊断原因：{1_Reason}'),
('en_US','LOC_SPC_EXPEDITION_SPY_MISSION_FACTS_DETAIL','Diagnostic reason: {1_Reason}'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_MISSION_TARGET_UNKNOWN','目标信息待确认'),
('en_US','LOC_SPC_EXPEDITION_SPY_MISSION_TARGET_UNKNOWN','Target awaiting confirmation');

INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_INSIGHT_TOURISM_NAME','文化见闻旅游'),
('zh_Hans_CN','LOC_SPC_INSIGHT_TOURISM_CURRENT','本城旅游压力倍率：+{1_Percent}%（已配置；原生结算待本批验证）。'),
('zh_Hans_CN','LOC_SPC_INSIGHT_TOURISM_UNKNOWN','旅游倍率暂不可确认；未猜测见闻或资格。'),
('en_US','LOC_SPC_INSIGHT_TOURISM_NAME','Cultural Insight Tourism'),
('en_US','LOC_SPC_INSIGHT_TOURISM_CURRENT','City Tourism pressure modifier: +{1_Percent}% (configured; native settlement pending validation).'),
('en_US','LOC_SPC_INSIGHT_TOURISM_UNKNOWN','Tourism projection is unconfirmed; no history or eligibility was inferred.');

-- B219 isolated movement comparison; no gameplay naming change.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_MOVE_PROBE_TITLE','移动接口对照 · B219'),
('en_US','LOC_SPC_MOVE_PROBE_TITLE','Movement comparison · B219'),
('zh_Hans_CN','LOC_SPC_MOVE_PROBE_OPEN_HINT','左键：原有考察团验证。右键：B219 移动接口对照（测试副本，不运行任务）。'),
('en_US','LOC_SPC_MOVE_PROBE_OPEN_HINT','Left-click: Expedition diagnostics. Right-click: B219 disposable-save movement comparison.'),
('zh_Hans_CN','LOC_SPC_MOVE_PROBE_INTRO','仅使用测试副本。地图上先选中普通间谍或闲置考察团。[NEWLINE]鼠标移到有平民的目标地块，按 M 标记。[NEWLINE]本次会先移至相邻空地，再试所选接口。执行后读回基线，勿保存或过回合。'),
('en_US','LOC_SPC_MOVE_PROBE_INTRO','Use a disposable save. Select an idle Spy or bound Expedition first.[NEWLINE]Hover an occupied civilian plot and press M.[NEWLINE]Stages on an empty adjacent tile, then tries one interface. Reload the baseline afterwards; do not save or end the turn.'),
('zh_Hans_CN','LOC_SPC_MOVE_PROBE_MARK_HINT','鼠标停在目标地块上，按 M 标记。'),
('en_US','LOC_SPC_MOVE_PROBE_MARK_HINT','Hover the destination and press M.'),
('zh_Hans_CN','LOC_SPC_MOVE_PROBE_TARGET','目标地块：({1_X}, {2_Y})'),
('en_US','LOC_SPC_MOVE_PROBE_TARGET','Destination: ({1_X}, {2_Y})'),
('zh_Hans_CN','LOC_SPC_MOVE_PROBE_PLACE','PlaceUnit 对照'),
('en_US','LOC_SPC_MOVE_PROBE_PLACE','Compare PlaceUnit'),
('zh_Hans_CN','LOC_SPC_MOVE_PROBE_MOVE','MoveUnit 对照'),
('en_US','LOC_SPC_MOVE_PROBE_MOVE','Compare MoveUnit'),
('zh_Hans_CN','LOC_SPC_MOVE_PROBE_READ','读取结果（不重试）'),
('en_US','LOC_SPC_MOVE_PROBE_READ','Read result (no retry)'),
('zh_Hans_CN','LOC_SPC_MOVE_PROBE_SELECTED','测试单位：{1_Name} #{2_ID}'),
('en_US','LOC_SPC_MOVE_PROBE_SELECTED','Test unit: {1_Name} #{2_ID}'),
('zh_Hans_CN','LOC_SPC_MOVE_PROBE_SELECT_FIRST','先在地图选中己方普通间谍或闲置考察团，再右键进入；按 M 标记被平民占用的目标。'),
('en_US','LOC_SPC_MOVE_PROBE_SELECT_FIRST','Select an owned idle Spy or bound Expedition before opening; mark a civilian-occupied target with M.'),
('zh_Hans_CN','LOC_SPC_MOVE_PROBE_NO_PLOT','鼠标下没有可读取的地块。'),
('en_US','LOC_SPC_MOVE_PROBE_NO_PLOT','No readable plot under the cursor.'),
('zh_Hans_CN','LOC_SPC_MOVE_PROBE_CHANGED','所选单位已变化；未执行移动。'),
('en_US','LOC_SPC_MOVE_PROBE_CHANGED','Selected unit changed; no move requested.'),
('zh_Hans_CN','LOC_SPC_MOVE_PROBE_NOT_IDLE','原生任务状态不可读或不为空；未执行移动。'),
('en_US','LOC_SPC_MOVE_PROBE_NOT_IDLE','Native operation is active or unknown; no move requested.'),
('zh_Hans_CN','LOC_SPC_MOVE_PROBE_WAIT','已提交一次。等待事件回报；可点“读取结果”，不会再次移动。'),
('en_US','LOC_SPC_MOVE_PROBE_WAIT','Submitted once. Await event reply; Read result does not repeat movement.'),
('zh_Hans_CN','LOC_SPC_MOVE_PROBE_RESULT','结果：{1_Status} / {2_Reason}[NEWLINE]即时位置：({3_X}, {4_Y})；完整证据已写入日志。'),
('en_US','LOC_SPC_MOVE_PROBE_RESULT','Result: {1_Status} / {2_Reason}[NEWLINE]Immediate position: ({3_X}, {4_Y}); detailed evidence is logged.'),
('zh_Hans_CN','LOC_SPC_MOVE_PROBE_RELOAD','本轮已停止。请读回测试前基线；不要保存、继续任务或过回合。'),
('en_US','LOC_SPC_MOVE_PROBE_RELOAD','Trial stopped. Reload the baseline; do not save, continue missions or end the turn.'),
('zh_Hans_CN','LOC_SPC_MOVE_PROBE_RETRY','前置检查未通过，没有调用移动接口。修正准备后可再试。'),
('en_US','LOC_SPC_MOVE_PROBE_RETRY','Preflight stopped before movement. Correct preparation to try again.'),
('zh_Hans_CN','LOC_SPC_MOVE_PROBE_SEND_UNKNOWN','请求结果未知；不重复发送。'),
('en_US','LOC_SPC_MOVE_PROBE_SEND_UNKNOWN','Request outcome unknown; no resend.'),
('zh_Hans_CN','LOC_SPC_MOVE_PROBE_UNAVAILABLE','移动对照窗口尚未就绪；未关闭当前面板。'),
('en_US','LOC_SPC_MOVE_PROBE_UNAVAILABLE','Movement comparison UI is unavailable; current panel retained.');

INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_MOVE_PROBE_STATUS_EXACT','即时落点正确（仍需核对日志）'),
('en_US','LOC_SPC_MOVE_PROBE_STATUS_EXACT','Immediate position exact; review logs'),
('zh_Hans_CN','LOC_SPC_MOVE_PROBE_STATUS_NOT_EXACT','即时落点不符'),
('en_US','LOC_SPC_MOVE_PROBE_STATUS_NOT_EXACT','Immediate position differs'),
('zh_Hans_CN','LOC_SPC_MOVE_PROBE_STATUS_STOP','已停止；见原因代码'),
('en_US','LOC_SPC_MOVE_PROBE_STATUS_STOP','Stopped; see reason code');

-- B222: a clean pre-request denial leaves the team idle, not an accepted task.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ACTIVITY_START_EXPIRED', '任务未能确认启动，已撤销此次准备；未消耗名额或发放文化见闻。可以重新选择任务。'),
 ('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ACTIVITY_START_DECLINED','任务未开始：游戏当前不允许进入任务状态，未开始计时或发放见闻。请保留日志，不必反复尝试。'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ACTIVITY_START_EXPIRED', 'Task startup was not confirmed; preparation was cancelled without consuming a mission allowance or awarding Cultural Insight. Select a mission again.'),
 ('en_US','LOC_SPC_EXPEDITION_SPY_ACTIVITY_START_DECLINED','The Expedition could not enter its mission state. The mission did not start and no Cultural Insight was awarded.');

-- B224: idle controls remain visible when a fresh native query cannot enable them.
INSERT OR REPLACE INTO LocalizedText (Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_EXPEDITION_IDLE_DENIED','原生状态暂不允许此操作；状态更新后自动刷新。'),
('en_US','LOC_SPC_EXPEDITION_IDLE_DENIED','This action is currently unavailable.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_IDLE_UNAVAILABLE','单位操作状态尚未就绪；状态更新后自动刷新。'),
('en_US','LOC_SPC_EXPEDITION_IDLE_UNAVAILABLE','Waiting to confirm available actions.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_IDLE_READ_ERROR','暂时无法读取单位操作状态；状态更新后自动刷新。'),
('en_US','LOC_SPC_EXPEDITION_IDLE_READ_ERROR','Could not read available actions. Wait for the unit’s status to update.');

INSERT OR REPLACE INTO LocalizedText (Language,Tag,Text) VALUES
('en_US','LOC_SPC_EXPEDITION_SPY_ACTIVITY_START_EXPIRED','Mission start was not confirmed. No opportunity was used and no Cultural Insight was awarded. Select a mission again.'),
('zh_Hans_CN','LOC_SPC_EXPEDITION_SPY_ACTIVITY_START_EXPIRED','任务启动未获确认，本次准备已取消。未消耗任务次数或发放文化见闻。可重新选择任务。');
