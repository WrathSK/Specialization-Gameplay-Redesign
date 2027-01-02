INSERT INTO LocalizedText (Language,Tag,Text)
SELECT Language,Tag,Text FROM
 (SELECT 'en_US' AS Language UNION ALL SELECT 'zh_Hans_CN') CROSS JOIN
 (SELECT 'LOC_SPC_CIV_NAME' AS Tag,'Scotland (Specialization Test)' AS Text
 UNION ALL SELECT 'LOC_SPC_LEADER_NAME','Robert the Bruce (Test)'
 UNION ALL SELECT 'LOC_SPC_ADJECTIVE','Scottish (Test)'
 UNION ALL SELECT 'LOC_SPC_ABILITY_NAME','Specialization Test: P0'
 UNION ALL SELECT 'LOC_SPC_ABILITY_DESCRIPTION','Specialization Test: diagnostic identity only. No Scottish abilities. Specialization gameplay is not yet enabled.'
 UNION ALL SELECT 'LOC_SPC_LOADING','Specialization Test: P0. Independent civilization; Scotland presentation only. USER_GAME_TEST_REQUIRED.'
 UNION ALL SELECT 'LOC_SPC_CITY_STIRLING','Stirling (Test)'
 UNION ALL SELECT 'LOC_SPC_CITY_EDINBURGH','Edinburgh (Test)'
 UNION ALL SELECT 'LOC_SPC_CITY_ABERDEEN','Aberdeen (Test)');

INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('en_US','LOC_UNIT_SPC_CREW_250_NAME','一级施工队'),
('en_US','LOC_UNIT_SPC_CREW_250_DESCRIPTION','施工队拥有1点劳动力。可消耗1点劳动力，在区域、建筑或奇观所在的单元格进行施工，为其提供生产力。[NEWLINE]• 一级施工队可提供260点生产力。[NEWLINE]• 超出当前建造项目剩余需求的生产力将被浪费。'),
('zh_Hans_CN','LOC_UNIT_SPC_CREW_250_NAME','一级施工队'),
('zh_Hans_CN','LOC_UNIT_SPC_CREW_250_DESCRIPTION','施工队拥有1点劳动力。可消耗1点劳动力，在区域、建筑或奇观所在的单元格进行施工，为其提供生产力。[NEWLINE]• 一级施工队可提供260点生产力。[NEWLINE]• 超出当前建造项目剩余需求的生产力将被浪费。');

INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_UNIT_SPC_CREW_250_NAME','Tier 1 Construction Crew');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_UNIT_SPC_CREW_250_DESCRIPTION','施工队拥有1点劳动力。可消耗1点劳动力，在区域、建筑或奇观所在的单元格进行施工，为其提供生产力。[NEWLINE]• 一级施工队可提供260点生产力。[NEWLINE]• 超出当前建造项目剩余需求的生产力将被浪费。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_PROJECT_SPC_CREW_250_NAME','Form Tier 1 Construction Crew');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_PROJECT_SPC_CREW_250_DESCRIPTION','Industry ACTIVE III. Standard speed: 390 Production creates one 260-Production Crew. Both cost and output scale with game speed.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_UNIT_SPC_CREW_250_NAME','一级施工队');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_UNIT_SPC_CREW_250_DESCRIPTION','施工队拥有1点劳动力。可消耗1点劳动力，在区域、建筑或奇观所在的单元格进行施工，为其提供生产力。[NEWLINE]• 一级施工队可提供260点生产力。[NEWLINE]• 超出当前建造项目剩余需求的生产力将被浪费。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_PROJECT_SPC_CREW_250_NAME','组建一级施工队');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_PROJECT_SPC_CREW_250_DESCRIPTION','工业ACTIVE III开放。标准速度：基础成本390生产力，生成1支260生产力的施工队。成本与生产力随游戏速度同比缩放。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_UNIT_SPC_CREW_420_NAME','Tier 2 Construction Crew');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_UNIT_SPC_CREW_420_DESCRIPTION','施工队拥有1点劳动力。可消耗1点劳动力，在区域、建筑或奇观所在的单元格进行施工，为其提供生产力。[NEWLINE]• 二级施工队可提供420点生产力。[NEWLINE]• 超出当前建造项目剩余需求的生产力将被浪费。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_PROJECT_SPC_CREW_420_NAME','Form Tier 2 Construction Crew');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_PROJECT_SPC_CREW_420_DESCRIPTION','Industry Lv1. Standard speed: 460 Production creates one 420-Production Crew. Both cost and output scale with game speed.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_UNIT_SPC_CREW_420_NAME','二级施工队');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_UNIT_SPC_CREW_420_DESCRIPTION','施工队拥有1点劳动力。可消耗1点劳动力，在区域、建筑或奇观所在的单元格进行施工，为其提供生产力。[NEWLINE]• 二级施工队可提供420点生产力。[NEWLINE]• 超出当前建造项目剩余需求的生产力将被浪费。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_PROJECT_SPC_CREW_420_NAME','组建二级施工队');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_PROJECT_SPC_CREW_420_DESCRIPTION','工业专业Lv1开放。标准速度：成本460生产力，生成1支420生产力的施工队。成本与生产力随游戏速度同比缩放。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_UNIT_SPC_CREW_750_NAME','Tier 3 Construction Crew');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_UNIT_SPC_CREW_750_DESCRIPTION','施工队拥有1点劳动力。可消耗1点劳动力，在区域、建筑或奇观所在的单元格进行施工，为其提供生产力。[NEWLINE]• 三级施工队可提供750点生产力。[NEWLINE]• 超出当前建造项目剩余需求的生产力将被浪费。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_PROJECT_SPC_CREW_750_NAME','Form Tier 3 Construction Crew');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_PROJECT_SPC_CREW_750_DESCRIPTION','Industry Lv1. Standard speed: 820 Production creates one 750-Production Crew. Both cost and output scale with game speed.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_UNIT_SPC_CREW_750_NAME','三级施工队');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_UNIT_SPC_CREW_750_DESCRIPTION','施工队拥有1点劳动力。可消耗1点劳动力，在区域、建筑或奇观所在的单元格进行施工，为其提供生产力。[NEWLINE]• 三级施工队可提供750点生产力。[NEWLINE]• 超出当前建造项目剩余需求的生产力将被浪费。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_PROJECT_SPC_CREW_750_NAME','组建三级施工队');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_PROJECT_SPC_CREW_750_DESCRIPTION','工业专业Lv1开放。标准速度：成本820生产力，生成1支750生产力的施工队。成本与生产力随游戏速度同比缩放。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_UNIT_SPC_CREW_1000_NAME','Tier 4 Construction Crew');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_UNIT_SPC_CREW_1000_DESCRIPTION','施工队拥有1点劳动力。可消耗1点劳动力，在区域、建筑或奇观所在的单元格进行施工，为其提供生产力。[NEWLINE]• 四级施工队可提供1000点生产力。[NEWLINE]• 超出当前建造项目剩余需求的生产力将被浪费。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_PROJECT_SPC_CREW_1000_NAME','Form Tier 4 Construction Crew');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_PROJECT_SPC_CREW_1000_DESCRIPTION','Industry Lv1. Standard speed: 1100 Production creates one 1000-Production Crew. Both cost and output scale with game speed.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_UNIT_SPC_CREW_1000_NAME','四级施工队');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_UNIT_SPC_CREW_1000_DESCRIPTION','施工队拥有1点劳动力。可消耗1点劳动力，在区域、建筑或奇观所在的单元格进行施工，为其提供生产力。[NEWLINE]• 四级施工队可提供1000点生产力。[NEWLINE]• 超出当前建造项目剩余需求的生产力将被浪费。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_PROJECT_SPC_CREW_1000_NAME','组建四级施工队');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_PROJECT_SPC_CREW_1000_DESCRIPTION','工业专业Lv1开放。标准速度：成本1100生产力，生成1支1000生产力的施工队。成本与生产力随游戏速度同比缩放。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_UNIT_SPC_CREW_1360_NAME','Tier 5 Construction Crew');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_UNIT_SPC_CREW_1360_DESCRIPTION','施工队拥有1点劳动力。可消耗1点劳动力，在区域、建筑或奇观所在的单元格进行施工，为其提供生产力。[NEWLINE]• 五级施工队可提供1360点生产力。[NEWLINE]• 超出当前建造项目剩余需求的生产力将被浪费。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_PROJECT_SPC_CREW_1360_NAME','Form Tier 5 Construction Crew');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_PROJECT_SPC_CREW_1360_DESCRIPTION','Industry Lv1. Standard speed: 1500 Production creates one 1360-Production Crew. Both cost and output scale with game speed.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_UNIT_SPC_CREW_1360_NAME','五级施工队');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_UNIT_SPC_CREW_1360_DESCRIPTION','施工队拥有1点劳动力。可消耗1点劳动力，在区域、建筑或奇观所在的单元格进行施工，为其提供生产力。[NEWLINE]• 五级施工队可提供1360点生产力。[NEWLINE]• 超出当前建造项目剩余需求的生产力将被浪费。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_PROJECT_SPC_CREW_1360_NAME','组建五级施工队');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_PROJECT_SPC_CREW_1360_DESCRIPTION','工业专业Lv1开放。标准速度：成本1500生产力，生成1支1360生产力的施工队。成本与生产力随游戏速度同比缩放。');

INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_LV4_RESEARCH_PERCENT_NAME','Level 4 Specialist Science Bonus');

INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_LV4_RESEARCH_PERCENT_NAME','四级专业专家科技加成');

INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_LV4_CULTURE_PERCENT_NAME','Level 4 Specialist Culture Bonus');

INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_LV4_CULTURE_PERCENT_NAME','四级专业专家文化加成');

-- B118 experiment labels, not formal Culture project localization.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_PROJECT_SPC_OVERFLOW_SINK_TEST_NAME','溢出承接实验（无收益）'),
('zh_Hans_CN','LOC_PROJECT_SPC_OVERFLOW_SINK_TEST_DESCRIPTION','仅独立测试存档。选为唯一当前生产目标后自动计时，正常经过一个回合后完成，无奖励。本批仅单城；读档不续算，需重新选择。进入本项目会放弃原有溢出生产力；砍树/收获隔离仍待专项验证。'),
('en_US','LOC_PROJECT_SPC_OVERFLOW_SINK_TEST_NAME','Overflow sink experiment (no reward)'),
('en_US','LOC_PROJECT_SPC_OVERFLOW_SINK_TEST_DESCRIPTION','Test save only. Select as the sole current production target to start automatically; completes after one normal turn, with no reward. Single city, no timer persistence across reload. Existing overflow is forfeited; chop/harvest isolation remains unverified.');

-- Institution list UI labels; no gameplay/localized name changes.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSTITUTIONS_HEADER','专业机构');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSTITUTION_CURRENT','当前');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSTITUTION_ENABLED','已激活');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSTITUTION_INACTIVE','未激活');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSTITUTION_UNKNOWN','待确认');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSTITUTIONS_HEADER','Institutions');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSTITUTION_CURRENT','Current');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSTITUTION_ENABLED','Active');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSTITUTION_INACTIVE','Inactive');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSTITUTION_UNKNOWN','Pending');

-- D0080 professional network section and city actions.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_HEADER','专业网络');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_RESEARCH','科研网络');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_INDUSTRY','工业网络');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_CULTURE','文化网络');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_HUB','贸易中心');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_STATE_PENDING','待确认');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_STATE_HUB','可供接收的网络：{1}类');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_RESEARCH_SOURCE','本城无需消耗宜居度即可享有{1}级“科研指导”，并可通过贸易中心向其他城市提供科研网络。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_EXCHANGE','另有{1}座城市接收本城的科研网络，学院基础设施深度合计为{2}。“学术协作”使本城每回合+{3} [ICON_GreatScientist] 大科学家点数。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_RESEARCH_RECEIVER','来源：{1}[NEWLINE]“科研指导”取最高等级（{2}级）。等级不超过{2}级的学院建筑，每级+1 [ICON_Science] 科技值。本城共{3}座建筑获得加成，合计+{4} [ICON_Science] 科技值。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_CULTURE_SOURCE','本城文化激活等级达到4级。已集齐的文化见闻对本城生效，也可通过文化网络与其他城市共享。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_CULTURE_RECEIVER','来源：{1}[NEWLINE]已集齐{2}个文明的3类见闻。本城当前专业的每名在岗专家+{2} [ICON_Culture] 文化值。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_INDUSTRY_SOURCE','本城工业激活等级为{1}级，可与其他城市共享已掌握的模板。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_INDUSTRY_RECEIVER','来源：{1}[NEWLINE]本城可享受“标准化”建造加成的建筑和区域共{2}项。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_HUB_HELP','首都和商业专业城市是贸易中心。本城无需消耗宜居度即可享有{1}。其他己方城市建立通往本城的贸易路线并开启接收后，也可获得这些网络。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_NONE','无');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_PENDING_HELP','专业网络正在更新，当前显示上次确认的结果。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_ERROR_HELP','部分效果暂时无法确认。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_HEADER','Specialization Networks');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_RESEARCH','Research Network');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_INDUSTRY','Industry Network');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_CULTURE','Culture Network');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_HUB','Trade Hub');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_STATE_PENDING','Pending');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_STATE_HUB','Network types offered: {1}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_RESEARCH_SOURCE','This city benefits from Level {1} Research Guidance at no cost in Amenities and can share it through a Trade Hub.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_EXCHANGE','Other cities receiving this Research network: {1}. Their combined Campus infrastructure depth is {2}. Academic Exchange grants this city +{3} [ICON_GreatScientist] Great Scientist points per turn.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_RESEARCH_RECEIVER','Sources: {1}[NEWLINE]Research Guidance uses the highest available level ({2}). Campus buildings up to tier {2} gain +1 [ICON_Science] Science per building tier. Eligible buildings: {3}. Total: +{4} [ICON_Science] Science.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_CULTURE_SOURCE','With Culture active at Level IV, this city benefits from its complete sets of Cultural Insights and can share them through the Culture network.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_CULTURE_RECEIVER','Sources: {1}[NEWLINE]All 3 types of Insight collected for {2} civilizations. Each working specialist in this city’s specialization gains +{2} [ICON_Culture] Culture.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_INDUSTRY_SOURCE','With Industry active at Level {1}, this city can share its Standardization templates.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_INDUSTRY_RECEIVER','Sources: {1}[NEWLINE]Buildings and districts in this city eligible for the Standardization Production bonus: {2}.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_HUB_HELP','Your Capital and Commerce cities are Trade Hubs. This city benefits from {1} at no cost in Amenities. Your other cities with a Trade Route here can opt in to receive these networks.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_NONE','none');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_PENDING_HELP','The network is updating. Figures reflect the last confirmed results.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_ERROR_HELP','Some effects are awaiting confirmation.');

-- P0-K read-only fact diagnostic.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_GREAT_WORK_FACTS','巨作事实'),
('en_US','LOC_SPC_GREAT_WORK_FACTS','Great Work facts');

-- P0-L1 ability/diagnostic label.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_CULTURE_AESTHETIC','风雅熏陶'),
('en_US','LOC_SPC_CULTURE_AESTHETIC','Aesthetic influence');

-- Previous object definitions remain available for exact withdrawal.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_MEANING_PROBE_CARRIER','意义延展验证载体'),
('en_US','LOC_SPC_MEANING_PROBE_CARRIER','Meaning probe carrier');

INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_CULTURE_MEANING_AUTO','意义延展'),
('zh_Hans_CN','LOC_SPC_MEANING_WORK','[COLOR:ResCultureLabelCS]意义延展 · {1_City}[ENDCOLOR]'),
('en_US','LOC_SPC_MEANING_WORK','[COLOR:ResCultureLabelCS]Meaning Extension · {1_City}[ENDCOLOR]'),
('zh_Hans_CN','LOC_SPC_MEANING_SOURCE','+{1_Amount} {2_Icon} {3_Yield}（{4_Source}）'),
('en_US','LOC_SPC_MEANING_SOURCE','+{1_Amount} {2_Icon} {3_Yield} ({4_Source})'),
('zh_Hans_CN','LOC_SPC_MEANING_JOIN','{1_First}、{2_Second}'),
('en_US','LOC_SPC_MEANING_JOIN','{1_First} and {2_Second}'),
('zh_Hans_CN','LOC_SPC_MEANING_THEME','已计入+{1_Bonus}%主题化加成'),
('en_US','LOC_SPC_MEANING_THEME','Includes a +{1_Bonus}% theming bonus'),
('zh_Hans_CN','LOC_SPC_MEANING_SUBTOTAL','{1_Yield}[NEWLINE]其中“意义延展”提供+{2_Amount}'),
('en_US','LOC_SPC_MEANING_SUBTOTAL','{1_Yield}[NEWLINE]Includes +{2_Amount} from Meaning Extension'),
('en_US','LOC_SPC_CULTURE_MEANING_AUTO','Meaning Extension'),
('zh_Hans_CN','LOC_SPC_CULTURE_MEANING_AUTO_HINT','文化专业启用至 IV 级时，本城合格巨作获得额外产出。市政广场和外交区分别计算，每 2 点基础设施深度为每件作品提供 +1 [ICON_Culture] 文化值。可在巨作界面查看每件作品的加成。'),
('en_US','LOC_SPC_CULTURE_MEANING_AUTO_HINT','At Culture level IV, eligible Great Works in this city gain extra yields. The Government Plaza and Diplomatic Quarter each grant +1 [ICON_Culture] Culture per work for every 2 points of infrastructure depth. See the Great Works screen for details.');

-- B167 L3-A native precision gate.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_TITLE','巨作启迪：小数伟人点数测试');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_TITLE','Inspiration: fractional GPP test');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_BUTTON','巨作启迪测试');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_BUTTON','Inspiration test');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_BUTTON_HINT','左键：基线→+0.1→+0.3→+0.6→+1→结束。右键：刷新读数和原生实例诊断。仅测试选中城市的科学家基础点数。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_BUTTON_HINT','Left: baseline, +0.1, +0.3, +0.6, +1, then end. Right: rates and native instance diagnostics. Selected city Scientist base points only.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_END_BUTTON','结束启迪测试');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_END_BUTTON','End Inspiration test');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_BUSY','测试处理中，请稍后读取。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_BUSY','Test busy; read again shortly.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_STAGE','阶段{1_Num}：配置新增基础科学家点数 +{2_Num}/回合');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_STAGE','Stage {1_Num}: configured added Scientist base points +{2_Num}/turn');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_OFF','已关闭；未启用正式巨作启迪能力。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_OFF','Off; the full Inspiration ability is not enabled.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_INSTANCES','本模块载体数：{1_Num}（基线/结束应为0，测试值应为1）');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_INSTANCES','Owned carriers: {1_Num} (baseline/end: 0; active value: 1)');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_CONTROL','这是固定值接口对照，不按当前D或作品数自动计算；+1是可选整数对照。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_CONTROL','Fixed-value interface control, not automatic D/work-count calculation. +1 is an optional integer control.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_NEXT_HELP','右键读取原生诊断；允许过回合后刷新。随时点右列“结束启迪测试”撤销。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_NEXT_HELP','Right-click for native diagnostics; a turn-boundary refresh may be needed. End Inspiration test in the right column withdraws at any stage.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_STOP','测试暂停：{1_Text}。不要继续切换；请保留本报告。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_STOP','Test paused: {1_Text}. Stop switching values and keep this report.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_READ_UNKNOWN','原生科学家点数暂不可读；配置成功不代表原生生效。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_READ_UNKNOWN','Native Scientist rate unavailable; configuration does not prove native effect.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_NATIVE','原生全国科学家点数：{1_Text}/回合');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_NATIVE','Native empire Scientist points: {1_Text}/turn');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_DELTA','相对本次同回合基线差值：{1_Text}/回合');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_DELTA','Difference from this same-turn baseline: {1_Text}/turn');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_NO_BASELINE','无有效同回合对照基线；全国读数不能当成本城增量。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_NO_BASELINE','No valid same-turn baseline; the empire rate is not a city increment.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_SCOPE','差值包含当前正常倍率。若其他城市、政策或总督同时变化，对照失效；不要把载体值当实测。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_SCOPE','The delta includes normal modifiers. Other city, policy or governor changes invalidate comparison; carrier configuration is not measured output.');

INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_TURN','读取回合：{1_Num}（可能延迟一回合刷新）'),('en_US','LOC_SPC_INSPIRE_TURN','Read turn: {1_Num} (a one-turn refresh delay is possible)');

INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_FINAL_HELP','已到整数+1档。再点一次左键即可结束，也可点右列“结束启迪测试”。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_FINAL_HELP','Integer +1 is the final stage. Left-click once more to end, or use End Inspiration test in the right column.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_OFF_HELP','测试已停止，配置载体应为0。右键可继续核对原生残留；结束操作本身不证明延迟读数已刷新。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_OFF_HELP','Test stopped; owned carriers should be zero. Right-click to inspect native residue; withdrawal alone does not prove delayed rates have refreshed.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_DIAG_TITLE','原生实例诊断（只读；参数不是最终收益）');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_DIAG_TITLE','Native instance diagnostics (read-only; arguments are not final yields)');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_DIAG_SCAN','定义读取：{1_Text}；本玩家匹配测试实例：{2_Num}；Owner玩家未知：{3_Num}。城市归属见明细。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_DIAG_SCAN','Definition read: {1_Text}; matching test instances for this player: {2_Num}; unknown owner player: {3_Num}. See city attribution below.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_DIAG_UNKNOWN','原生实例读取未完成：{1_Text}；不能据此认定零残留。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_DIAG_UNKNOWN','Native instance read incomplete: {1_Text}; this cannot establish zero residue.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_DIAG_PROBE','测试实例{1_Text}｜启用={2_Text}｜原生Amount={3_Text}｜定义Amount={4_Text}｜类别={5_Text}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_DIAG_PROBE','Test instance {1_Text} | Active={2_Text} | native Amount={3_Text} | DB Amount={4_Text} | class={5_Text}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_DIAG_PERCENT','倍率来源{1_Text}｜启用={2_Text}｜Amount={3_Text}｜类别={4_Text}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_DIAG_PERCENT','Percent source {1_Text} | Active={2_Text} | Amount={3_Text} | class={4_Text}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_DIAG_OWNER','Owner玩家={1_Text}｜{2_Text}｜{3_Text}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_DIAG_OWNER','Owner player={1_Text} | {2_Text} | {3_Text}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_DIAG_SUBJECT','接收对象{1_Num}｜玩家={2_Text}｜{3_Text}｜{4_Text}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_DIAG_SUBJECT','Subject {1_Num} | player={2_Text} | {3_Text} | {4_Text}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_DIAG_SUBJECTS','接收对象数：{1_Text}（最多展开2个；未核验格式不推断城市）');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_DIAG_SUBJECTS','Subjects: {1_Text} (up to two displayed; unverified formats do not establish a city)');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_DIAG_MULTIPLIER','有效总倍率：未确认。以下仅为相关原生来源，不求和或反推倍率。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_DIAG_MULTIPLIER','Effective total multiplier: unconfirmed. Related native sources below are not summed or used to infer a multiplier.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_DIAG_LIMIT','另有{1_Num}项未展开；不能把省略项当作不存在。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_DIAG_LIMIT','{1_Num} more entries not displayed; omission does not mean absence.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRE_DIAG_NONE','本次完整枚举在本玩家范围未观察到这四个测试ID；不是本城专属收益读数。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRE_DIAG_NONE','Complete enumeration found none of the four test IDs for this player; this is not a city-specific yield reading.');

-- B172: normal automatic Inspiration; old probe strings remain historical.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRATION_AUTO','巨作启迪');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRATION_AUTO','Great Works Inspiration');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRATION_BUTTON','巨作启迪报告');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRATION_BUTTON','Inspiration report');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRATION_HINT','自动生效，无需开关。左键：当前时代、倍率与全国点数；右键：原生实例明细。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRATION_HINT','Automatic ability; no enable switch. Left: eras, bonus and empire points. Right: native instance details.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRATION_PENDING','当前状态待核对；读取报告不会启用或重算能力。右键可查看原因。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRATION_PENDING','Current state needs review. Reading does not enable or recompute the ability; right-click for details.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRATION_INACTIVE','当前未生效：需要文化专业 Potential IV 且 ACTIVE IV。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRATION_INACTIVE','Inactive: Culture Potential IV and ACTIVE IV required.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRATION_CURRENT','当前馆藏：{1_Num}个不同合格时代；本城所有伟人点数 +{2_Num}%。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRATION_CURRENT','Current collection: {1_Num} distinct eligible eras; all city GPP +{2_Num}%.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRATION_NOTE','随当前馆藏和ACTIVE自动更新；上述为能力配置，不是实测点数增量。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRATION_NOTE','Updates automatically with current collection and ACTIVE. The bonus above is configuration, not a measured points increment.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRATION_READ_UNKNOWN','原生点数暂不可读，不能据此判断收益为零。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRATION_READ_UNKNOWN','Native points unavailable; this does not establish zero output.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRATION_NATIONAL','全国原生读数（回合{1_Num}，不是本城独占收益）');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRATION_NATIONAL','Native empire readings (turn {1_Num}; not this city alone)');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRATION_RATE','{1_Text}：{2_Text}/回合；当前累计 {3_Text}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRATION_RATE','{1_Text}: {2_Text}/turn; current total {3_Text}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRATION_ZERO','当前可读类别均为0。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRATION_ZERO','All readable categories currently show zero.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRATION_READ_NOTE','点数可能在过回合后刷新。全国读数包含其它城市与既有倍率；招募或赞助会改变累计值。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRATION_READ_NOTE','Points may refresh after a turn. Empire readings include other cities and existing bonuses; recruitment or patronage changes totals.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRATION_DIAG_SCAN','枚举：{1_Text}；本玩家本模块/旧测试实例：{2_Num}；Owner未知：{3_Num}。城市归属须看明细。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRATION_DIAG_SCAN','Enumeration: {1_Text}; owned/current or retired probe instances for this player: {2_Num}; unknown owner: {3_Num}. City attribution requires details.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRATION_DIAG_NONE','完整枚举未观察到本玩家的新能力或旧测试ID；这不是本城点数为零的证据。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRATION_DIAG_NONE','Complete enumeration found no current or retired owned IDs for this player; this does not prove zero city points.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRATION_DIAG_PROBE','{1_Text}｜启用={2_Text}｜原生Amount={3_Text}｜定义Amount={4_Text}｜类别={5_Text}；ERA为城市%，PROBE为旧基础点数');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSPIRATION_DIAG_PROBE','{1_Text} | Active={2_Text} | native Amount={3_Text} | DB Amount={4_Text} | class={5_Text}; ERA uses city %, PROBE uses retired base points');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSPIRATION_CLEANUP_PENDING','有{1_Num}座城市的旧载体清理未确认；相关城市暂停新投影，不能宣称已无残留。'),('en_US','LOC_SPC_INSPIRATION_CLEANUP_PENDING','Old-carrier cleanup is unconfirmed in {1_Num} cities. New projection is paused there; zero residue is not established.');

-- Culture uses the existing cumulative institution display; no new gameplay effects.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_CULTURE_INSIGHTS_BUTTON','文化见闻'),
('en_US','LOC_SPC_CULTURE_INSIGHTS_BUTTON','Cultural Insights'),
('zh_Hans_CN','LOC_SPC_CULTURE_INSIGHTS_TITLE','文化见闻'),
('en_US','LOC_SPC_CULTURE_INSIGHTS_TITLE','Cultural Insights'),
('zh_Hans_CN','LOC_SPC_CULTURE_INSIGHTS_TOOLTIP','查看所选己方城市的历史文化见闻与当前有效见闻。'),
('en_US','LOC_SPC_CULTURE_INSIGHTS_TOOLTIP','View recorded and currently effective Insights for the selected owned city. Citywide Tourism and network effects are not implemented yet.'),
('zh_Hans_CN','LOC_SPC_CULTURE_INSTITUTION_1','文艺同好会'),
('en_US','LOC_SPC_CULTURE_INSTITUTION_1','Arts Society'),
('zh_Hans_CN','LOC_SPC_CULTURE_INSTITUTION_2','赞助人行会'),
('en_US','LOC_SPC_CULTURE_INSTITUTION_2','Patrons’ Guild'),
('zh_Hans_CN','LOC_SPC_CULTURE_INSTITUTION_3','人文联合会'),
('en_US','LOC_SPC_CULTURE_INSTITUTION_3','Humanities Federation'),
('zh_Hans_CN','LOC_SPC_CULTURE_INSTITUTION_4','博雅总院'),
('en_US','LOC_SPC_CULTURE_INSTITUTION_4','Academy of the Liberal Arts'),
('zh_Hans_CN','LOC_SPC_CULTURE_INSTITUTION_1_HELP','诗人带来新作，乐师即席谱曲，邻里也来赴会。[NEWLINE][NEWLINE]基础专家支持：[NEWLINE][ICON_BULLET] 本城每名在岗文化专家+3 [ICON_Food] 食物、+3 [ICON_Production] 生产力。'),
('en_US','LOC_SPC_CULTURE_INSTITUTION_1_HELP','Poets bring new verses, musicians set them to music on the spot, and neighbors gather to listen.[NEWLINE][NEWLINE]Basic Specialist Support:[NEWLINE][ICON_BULLET] Each working Culture specialist in this city provides +3 [ICON_Food] Food and +3 [ICON_Production] Production.'),
('zh_Hans_CN','LOC_SPC_CULTURE_INSTITUTION_2_HELP','长期的资助和委托让作家、画家与乐师得以专心创作。[NEWLINE][NEWLINE]文艺赞助：[NEWLINE][ICON_BULLET] 本城剧院广场+1 [ICON_Housing] 住房。其中每座符合条件的普通建筑再提供1点住房，同级建筑分别计算。[NEWLINE][ICON_BULLET] 本城每名在岗文化专家额外提供以下基础伟人点数：+2 [ICON_GreatWriter] 大作家点数、+2 [ICON_GreatArtist] 大艺术家点数和+2 [ICON_GreatMusician] 大音乐家点数。'),
('en_US','LOC_SPC_CULTURE_INSTITUTION_2_HELP','Steady patronage and commissions give writers, artists, and musicians time to pursue their craft.[NEWLINE][NEWLINE]Arts Patronage:[NEWLINE][ICON_BULLET] The Theater Square provides +1 [ICON_Housing] Housing, plus 1 for each eligible ordinary building in it. Buildings of the same tier count separately.[NEWLINE][ICON_BULLET] Each working Culture specialist in this city provides +2 base [ICON_GreatWriter] Great Writer points, +2 base [ICON_GreatArtist] Great Artist points, and +2 base [ICON_GreatMusician] Great Musician points.'),
('zh_Hans_CN','LOC_SPC_CULTURE_INSTITUTION_3_HELP','旧时的诗篇配上新谱，又在城中传唱起来。[NEWLINE][NEWLINE]时代对话：[NEWLINE][ICON_BULLET] 此项目需要1个完整生产回合。每城每个游戏时代限完成1次，按项目开始时的时代计算。[NEWLINE][ICON_BULLET] 完成时，本城符合条件的巨作每涵盖1个不同时代，巨作本身的 [ICON_Tourism] 旅游业绩加成永久提高5个百分点。文化激活等级达到3级时生效。@SPC_METRIC@[NEWLINE][NEWLINE]风雅熏陶：[NEWLINE][ICON_BULLET] 本城当前的合格巨作每涵盖1个不同时代，本城每座符合条件且未遭掠夺的普通建筑+1 [ICON_Tourism] 旅游业绩。'),
('en_US','LOC_SPC_CULTURE_INSTITUTION_3_HELP','Set to a new melody, a poem from a bygone age is sung in the streets once more.[NEWLINE][NEWLINE]Dialogue of Eras:[NEWLINE][ICON_BULLET] This project takes 1 full turn of Production. Each city can complete it once per game era, counted in the era when the project began.[NEWLINE][ICON_BULLET] On completion, each distinct era represented by this city’s eligible Great Works permanently adds 5 percentage points to their [ICON_Tourism] Tourism bonus. The bonus applies while Culture is active at Level 3 or higher.@SPC_METRIC@[NEWLINE][NEWLINE]Cultivated Taste:[NEWLINE][ICON_BULLET] Each eligible, unpillaged ordinary building in this city gains +1 [ICON_Tourism] Tourism per distinct era represented by the city’s current collection of eligible Great Works.'),
('zh_Hans_CN','LOC_SPC_CULTURE_INSTITUTION_4_HELP','同一部游记，地理学家读的是山川，历史学家读的是世情。[NEWLINE][NEWLINE]意义延展：[NEWLINE][ICON_BULLET] 本城每件符合条件的巨作可从多个领域获得额外产出，按各领域的基础设施深度分别计算。市政广场和外交区各自提供 [ICON_Culture] 文化值。[NEWLINE][ICON_BULLET] 这些产出可享受主题化加成，不受“时代对话”影响。[NEWLINE][NEWLINE]巨作启迪：[NEWLINE][ICON_BULLET] 本城符合条件的巨作每涵盖1个不同时代，已有的各类 [ICON_GreatPerson] 伟人点数产出+3%，最多+24%。[NEWLINE][NEWLINE]人文考察团：[NEWLINE][ICON_BULLET] 可训练人文考察团，前往已遇见的其他主要文明开展考察。全国同时限1支。[NEWLINE][ICON_BULLET] 每类考察首次成功时，归档城市获得1份文化见闻。各归档城市对每个文明分别计算。每份有效见闻使该城+2% [ICON_Tourism] 旅游业绩。[NEWLINE][ICON_BULLET] 本城每集齐1个外国文明的3类见闻，本城每名在岗文化专家+1 [ICON_Culture] 文化值。接收本城文化网络的城市，其当前专业的在岗专家也获得此加成。同一文明只计1次。@SPC_METRIC@'),
('en_US','LOC_SPC_CULTURE_INSTITUTION_4_HELP','A geographer and a historian open the same travel journal. One traces the course of rivers, the other the customs of a people.[NEWLINE][NEWLINE]Meaning Extension:[NEWLINE][ICON_BULLET] Eligible Great Works in this city gain extra yields from several fields. Each field contributes according to its own infrastructure depth. The Government Plaza and Diplomatic Quarter each provide [ICON_Culture] Culture.[NEWLINE][ICON_BULLET] Theming bonuses apply to these extra yields. Dialogue of Eras has no effect on them.[NEWLINE][NEWLINE]Great Works Inspiration:[NEWLINE][ICON_BULLET] This city gains +3% [ICON_GreatPerson] Great Person points per distinct era represented by its eligible Great Works, up to +24%. Only types of points already generated here benefit.[NEWLINE][NEWLINE]Humanities Expedition:[NEWLINE][ICON_BULLET] Train a Humanities Expedition to visit other major civilizations you have met. Limit 1 Expedition at a time in your civilization.[NEWLINE][ICON_BULLET] The first success in each mission type earns the archive city 1 Cultural Insight. Each archive city counts each civilization separately. Each effective Insight grants that city +2% [ICON_Tourism] Tourism.[NEWLINE][ICON_BULLET] For each foreign civilization with all 3 types of Insight collected here, this city and those receiving its Culture network gain +1 [ICON_Culture] Culture per working specialist in their own specialization. Each civilization counts only once.@SPC_METRIC@');

-- B233: read-only Industry history/typed knowledge, no new gameplay effect.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('en_US','LOC_SPC_INDUSTRY_HISTORY_BUTTON','Industry History / Templates'),
('zh_Hans_CN','LOC_SPC_INDUSTRY_HISTORY_BUTTON','工业历史 / 模板'),
('en_US','LOC_SPC_INDUSTRY_HISTORY_HINT','Select one of your cities to see the Wonders it completed (N), the distinct eras of Wonders your civilization built (E) and its templates. Click again to page through buildings. Key results go to a limited log. Viewing the report creates no game records or rewards.'),
('zh_Hans_CN','LOC_SPC_INDUSTRY_HISTORY_HINT','选中己方城市，查看本城奇观N、本文明时代E及模板；重复点击翻建筑页。关键结果自动写入有界日志。只读，不初始化或发放收益。');

-- B236: accepted Industry institution names; display only.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_INDUSTRY_INSTITUTION_1','匠作坊'),
('zh_Hans_CN','LOC_SPC_INDUSTRY_INSTITUTION_1_HELP','师傅传下手艺，学徒在炉火旁练就本领。[NEWLINE][NEWLINE]基础专家支持：[NEWLINE][ICON_BULLET] 本城每名在岗工业专家+3 [ICON_Food] 食物，并额外提供相当于本城工业区基础相邻加成的 [ICON_Production] 生产力。政策等带来的相邻加成倍率不计入其中。'),
('en_US','LOC_SPC_INDUSTRY_INSTITUTION_1','Artisans’ Workshop'),
('en_US','LOC_SPC_INDUSTRY_INSTITUTION_1_HELP','At the forge, master artisans pass their skills on to a new generation of apprentices.[NEWLINE][NEWLINE]Basic Specialist Support:[NEWLINE][ICON_BULLET] Each working Industry specialist in this city provides +3 [ICON_Food] Food and extra [ICON_Production] Production equal to the Industrial Zone’s base adjacency bonus. Adjacency multipliers from policies and other sources do not count.'),
('zh_Hans_CN','LOC_SPC_INDUSTRY_INSTITUTION_2','百工会馆'),
('zh_Hans_CN','LOC_SPC_INDUSTRY_INSTITUTION_2_HELP','木匠、石匠和铁匠各有所长，也在同一座会馆里商议工事。[NEWLINE][NEWLINE]专业分工：[NEWLINE][ICON_BULLET] 本城工业区+1 [ICON_Housing] 住房。其中每座符合条件的普通建筑再提供1点住房，同级建筑分别计算。[NEWLINE][ICON_BULLET] 本城每名在岗工业专家+2 [ICON_GreatEngineer] 基础大工程师点数。'),
('en_US','LOC_SPC_INDUSTRY_INSTITUTION_2','Guildhall'),
('en_US','LOC_SPC_INDUSTRY_INSTITUTION_2_HELP','Carpenters, masons, and smiths practice different trades but meet in the same hall to plan their work.[NEWLINE][NEWLINE]Division of Labor:[NEWLINE][ICON_BULLET] The Industrial Zone provides +1 [ICON_Housing] Housing, plus 1 for each eligible ordinary building in it. Buildings of the same tier count separately.[NEWLINE][ICON_BULLET] Each working Industry specialist in this city provides +2 base [ICON_GreatEngineer] Great Engineer points.'),
('zh_Hans_CN','LOC_SPC_INDUSTRY_INSTITUTION_3','工程局'),
('zh_Hans_CN','LOC_SPC_INDUSTRY_INSTITUTION_3_HELP','工程师把工匠的经验编入营造规程，附上可供各地参照的图样。[NEWLINE][NEWLINE]标准化：[NEWLINE][ICON_BULLET] 建造符合模板的区域和普通建筑时，基础加成为+10% [ICON_Production] 生产力。模板可通过工业网络共享，每项模板的同类加成只取最高值。[NEWLINE][ICON_BULLET] 工业激活等级达到4级时，“工程传统”可提高建造加成，并降低用 [ICON_Gold] 金币或 [ICON_Faith] 信仰值购买相应普通建筑的费用。购买条件不变。@SPC_METRIC@[NEWLINE][NEWLINE]施工队：[NEWLINE][ICON_BULLET] 可组建1至3级施工队。工业激活等级为3级时，组建成本为基础施工力的150%。每位玩家同时最多可拥有2支由本城组建的施工队。[NEWLINE][ICON_BULLET] 消耗施工队可为正在建造的奇观提供 [ICON_Production] 生产力。多余的生产力不会结转。'),
('en_US','LOC_SPC_INDUSTRY_INSTITUTION_3','Engineering Bureau'),
('en_US','LOC_SPC_INDUSTRY_INSTITUTION_3_HELP','Engineers set down the builders’ methods in manuals, complete with drawings for use in other cities.[NEWLINE][NEWLINE]Standardization:[NEWLINE][ICON_BULLET] +10% [ICON_Production] Production toward districts and ordinary buildings that match a template. Cities can share templates through the Industry network. Only the highest bonus of each kind applies to each template.[NEWLINE][ICON_BULLET] With Industry active at Level 4, Engineering Tradition can raise the Production bonus and reduce the [ICON_Gold] Gold or [ICON_Faith] Faith cost of matching ordinary buildings. Purchase requirements are unchanged.@SPC_METRIC@[NEWLINE][NEWLINE]Construction Crews:[NEWLINE][ICON_BULLET] Unlocks tier 1–3 Construction Crews. With Industry active at Level 3, forming a Crew costs 150% of its base Production contribution. Each player can have up to 2 Crews from this city at a time.[NEWLINE][ICON_BULLET] Consume a Crew to contribute [ICON_Production] Production to a Wonder under construction. Excess Production does not carry over.'),
('zh_Hans_CN','LOC_SPC_INDUSTRY_INSTITUTION_4','土木工程总局'),
('zh_Hans_CN','LOC_SPC_INDUSTRY_INSTITUTION_4_HELP','营造新工程之前，工程师们先翻阅历代奇观的图纸和工事记录。[NEWLINE][NEWLINE]工程传统：[NEWLINE][ICON_BULLET] 本城可研习您的文明亲自建成的奇观。按奇观所属时代计算，每个时代可研习1次。每次研习需要1个完整生产回合。[NEWLINE][ICON_BULLET] 工业激活等级达到4级时，每完成1次研习，“标准化”的 [ICON_Production] 建造加成和合格建筑的购买折扣各提高2个百分点。@SPC_METRIC@[NEWLINE][NEWLINE]工程实践：[NEWLINE][ICON_BULLET] 可组建4级和5级施工队。本城累计建成1座、3座、6座奇观后，组建成本依次降至基础施工力的140%、130%、120%。[NEWLINE][NEWLINE]巨构工程学：[NEWLINE][ICON_BULLET] 建造比您的文明当前时代早1个、2个或至少3个时代的奇观时，分别获得+10%、+20%或+30% [ICON_Production] 生产力。施工队投入的生产力也享受此加成。'),
('en_US','LOC_SPC_INDUSTRY_INSTITUTION_4','Directorate of Civil Engineering'),
('en_US','LOC_SPC_INDUSTRY_INSTITUTION_4_HELP','Before breaking ground, engineers consult the plans and building records of ancient Wonders.[NEWLINE][NEWLINE]Engineering Tradition:[NEWLINE][ICON_BULLET] This city can complete 1 study per distinct era represented by Wonders your civilization has built. Use each Wonder’s own era. Each study takes 1 full turn of Production.[NEWLINE][ICON_BULLET] With Industry active at Level 4, each completed study raises both the Standardization [ICON_Production] Production bonus and the purchase discount for eligible buildings by 2 percentage points.@SPC_METRIC@[NEWLINE][NEWLINE]Engineering Practice:[NEWLINE][ICON_BULLET] Unlocks tier 4 and 5 Construction Crews. After this city builds 1, 3, and 6 Wonders, the cost of forming a Crew falls to 140%, 130%, and 120% of its base Production contribution, respectively.[NEWLINE][NEWLINE]Macro-Engineering:[NEWLINE][ICON_BULLET] Gain +10%, +20%, or +30% [ICON_Production] Production toward Wonders from 1, 2, or at least 3 eras before your civilization’s current era, respectively. This bonus also applies to Construction Crew contributions.');

-- B236 replaces old formation and general-construction wording exactly.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_UNIT_SPC_CREW_250_DESCRIPTION','移至正在建造的奇观所在单元格，消耗施工队为该奇观提供 [ICON_Production] 生产力。可享受适用的生产力加成。多余的生产力不会结转。[NEWLINE][NEWLINE]标准速度下，基础施工力为260点，随游戏速度调整，在组建完成时确定。同一玩家最多可拥有2支来自同一城市的施工队。来源城市易主或失去组建资格后，已组建的施工队仍可使用。'),
('zh_Hans_CN','LOC_PROJECT_SPC_CREW_250_DESCRIPTION','组建1支1级施工队。标准速度下，基础施工力为260点 [ICON_Production] 生产力。[NEWLINE][NEWLINE]本城工业激活等级须达到3级。组建成本在开工时确定，可通过“工程实践”降低。成本和基础施工力随游戏速度调整。[NEWLINE]本城同时有2个名额。您在本城组建且仍拥有的施工队和未完成的组建项目各占1个名额。'),
('en_US','LOC_UNIT_SPC_CREW_250_DESCRIPTION','Move to the tile of a Wonder under construction and consume this Crew to contribute [ICON_Production] Production. Applicable Production bonuses increase the contribution. Excess Production does not carry over.[NEWLINE][NEWLINE]The base contribution is 260 at Standard Speed. It scales with game speed and is set when the Crew forms. Each player can have up to 2 Crews from the same city at a time. Crews remain available if that city changes hands or loses eligibility.'),
('en_US','LOC_PROJECT_SPC_CREW_250_DESCRIPTION','Forms a Tier 1 Construction Crew that contributes 260 base [ICON_Production] Production at Standard Speed.[NEWLINE][NEWLINE]Requires Industry active at Level 3 or higher. The cost is set when work begins. Engineering Practice can lower it. Cost and base contribution scale with game speed.[NEWLINE]This city has 2 slots. Each of your existing Crews from this city and each unfinished Crew project here uses 1 slot.'),
('zh_Hans_CN','LOC_UNIT_SPC_CREW_420_DESCRIPTION','移至正在建造的奇观所在单元格，消耗施工队为该奇观提供 [ICON_Production] 生产力。可享受适用的生产力加成。多余的生产力不会结转。[NEWLINE][NEWLINE]标准速度下，基础施工力为420点，随游戏速度调整，在组建完成时确定。同一玩家最多可拥有2支来自同一城市的施工队。来源城市易主或失去组建资格后，已组建的施工队仍可使用。'),
('zh_Hans_CN','LOC_PROJECT_SPC_CREW_420_DESCRIPTION','组建1支2级施工队。标准速度下，基础施工力为420点 [ICON_Production] 生产力。[NEWLINE][NEWLINE]本城工业激活等级须达到3级。组建成本在开工时确定，可通过“工程实践”降低。成本和基础施工力随游戏速度调整。[NEWLINE]本城同时有2个名额。您在本城组建且仍拥有的施工队和未完成的组建项目各占1个名额。'),
('en_US','LOC_UNIT_SPC_CREW_420_DESCRIPTION','Move to the tile of a Wonder under construction and consume this Crew to contribute [ICON_Production] Production. Applicable Production bonuses increase the contribution. Excess Production does not carry over.[NEWLINE][NEWLINE]The base contribution is 420 at Standard Speed. It scales with game speed and is set when the Crew forms. Each player can have up to 2 Crews from the same city at a time. Crews remain available if that city changes hands or loses eligibility.'),
('en_US','LOC_PROJECT_SPC_CREW_420_DESCRIPTION','Forms a Tier 2 Construction Crew that contributes 420 base [ICON_Production] Production at Standard Speed.[NEWLINE][NEWLINE]Requires Industry active at Level 3 or higher. The cost is set when work begins. Engineering Practice can lower it. Cost and base contribution scale with game speed.[NEWLINE]This city has 2 slots. Each of your existing Crews from this city and each unfinished Crew project here uses 1 slot.'),
('zh_Hans_CN','LOC_UNIT_SPC_CREW_750_DESCRIPTION','移至正在建造的奇观所在单元格，消耗施工队为该奇观提供 [ICON_Production] 生产力。可享受适用的生产力加成。多余的生产力不会结转。[NEWLINE][NEWLINE]标准速度下，基础施工力为750点，随游戏速度调整，在组建完成时确定。同一玩家最多可拥有2支来自同一城市的施工队。来源城市易主或失去组建资格后，已组建的施工队仍可使用。'),
('zh_Hans_CN','LOC_PROJECT_SPC_CREW_750_DESCRIPTION','组建1支3级施工队。标准速度下，基础施工力为750点 [ICON_Production] 生产力。[NEWLINE][NEWLINE]本城工业激活等级须达到3级。组建成本在开工时确定，可通过“工程实践”降低。成本和基础施工力随游戏速度调整。[NEWLINE]本城同时有2个名额。您在本城组建且仍拥有的施工队和未完成的组建项目各占1个名额。'),
('en_US','LOC_UNIT_SPC_CREW_750_DESCRIPTION','Move to the tile of a Wonder under construction and consume this Crew to contribute [ICON_Production] Production. Applicable Production bonuses increase the contribution. Excess Production does not carry over.[NEWLINE][NEWLINE]The base contribution is 750 at Standard Speed. It scales with game speed and is set when the Crew forms. Each player can have up to 2 Crews from the same city at a time. Crews remain available if that city changes hands or loses eligibility.'),
('en_US','LOC_PROJECT_SPC_CREW_750_DESCRIPTION','Forms a Tier 3 Construction Crew that contributes 750 base [ICON_Production] Production at Standard Speed.[NEWLINE][NEWLINE]Requires Industry active at Level 3 or higher. The cost is set when work begins. Engineering Practice can lower it. Cost and base contribution scale with game speed.[NEWLINE]This city has 2 slots. Each of your existing Crews from this city and each unfinished Crew project here uses 1 slot.'),
('zh_Hans_CN','LOC_UNIT_SPC_CREW_1000_DESCRIPTION','移至正在建造的奇观所在单元格，消耗施工队为该奇观提供 [ICON_Production] 生产力。可享受适用的生产力加成。多余的生产力不会结转。[NEWLINE][NEWLINE]标准速度下，基础施工力为1000点，随游戏速度调整，在组建完成时确定。同一玩家最多可拥有2支来自同一城市的施工队。来源城市易主或失去组建资格后，已组建的施工队仍可使用。'),
('zh_Hans_CN','LOC_PROJECT_SPC_CREW_1000_DESCRIPTION','组建1支4级施工队。标准速度下，基础施工力为1000点 [ICON_Production] 生产力。[NEWLINE][NEWLINE]本城工业激活等级须达到4级。组建成本在开工时确定，可通过“工程实践”降低。成本和基础施工力随游戏速度调整。[NEWLINE]本城同时有2个名额。您在本城组建且仍拥有的施工队和未完成的组建项目各占1个名额。'),
('en_US','LOC_UNIT_SPC_CREW_1000_DESCRIPTION','Move to the tile of a Wonder under construction and consume this Crew to contribute [ICON_Production] Production. Applicable Production bonuses increase the contribution. Excess Production does not carry over.[NEWLINE][NEWLINE]The base contribution is 1000 at Standard Speed. It scales with game speed and is set when the Crew forms. Each player can have up to 2 Crews from the same city at a time. Crews remain available if that city changes hands or loses eligibility.'),
('en_US','LOC_PROJECT_SPC_CREW_1000_DESCRIPTION','Forms a Tier 4 Construction Crew that contributes 1000 base [ICON_Production] Production at Standard Speed.[NEWLINE][NEWLINE]Requires Industry active at Level 4. The cost is set when work begins. Engineering Practice can lower it. Cost and base contribution scale with game speed.[NEWLINE]This city has 2 slots. Each of your existing Crews from this city and each unfinished Crew project here uses 1 slot.'),
('zh_Hans_CN','LOC_UNIT_SPC_CREW_1360_DESCRIPTION','移至正在建造的奇观所在单元格，消耗施工队为该奇观提供 [ICON_Production] 生产力。可享受适用的生产力加成。多余的生产力不会结转。[NEWLINE][NEWLINE]标准速度下，基础施工力为1360点，随游戏速度调整，在组建完成时确定。同一玩家最多可拥有2支来自同一城市的施工队。来源城市易主或失去组建资格后，已组建的施工队仍可使用。'),
('zh_Hans_CN','LOC_PROJECT_SPC_CREW_1360_DESCRIPTION','组建1支5级施工队。标准速度下，基础施工力为1360点 [ICON_Production] 生产力。[NEWLINE][NEWLINE]本城工业激活等级须达到4级。组建成本在开工时确定，可通过“工程实践”降低。成本和基础施工力随游戏速度调整。[NEWLINE]本城同时有2个名额。您在本城组建且仍拥有的施工队和未完成的组建项目各占1个名额。'),
('en_US','LOC_UNIT_SPC_CREW_1360_DESCRIPTION','Move to the tile of a Wonder under construction and consume this Crew to contribute [ICON_Production] Production. Applicable Production bonuses increase the contribution. Excess Production does not carry over.[NEWLINE][NEWLINE]The base contribution is 1360 at Standard Speed. It scales with game speed and is set when the Crew forms. Each player can have up to 2 Crews from the same city at a time. Crews remain available if that city changes hands or loses eligibility.'),
('en_US','LOC_PROJECT_SPC_CREW_1360_DESCRIPTION','Forms a Tier 5 Construction Crew that contributes 1360 base [ICON_Production] Production at Standard Speed.[NEWLINE][NEWLINE]Requires Industry active at Level 4. The cost is set when work begins. Engineering Practice can lower it. Cost and base contribution scale with game speed.[NEWLINE]This city has 2 slots. Each of your existing Crews from this city and each unfinished Crew project here uses 1 slot.'),
('zh_Hans_CN','LOC_SPC_CREW_FORMATION_HELP','本次开工锁价。同一玩家从每座来源城市最多保有2支存活施工队；队列中的施工队会预留名额。仅用于奇观，剩余施工力不结转。'),
('en_US','LOC_SPC_CREW_FORMATION_HELP','Price locks when ordered. Each player may have two surviving Crews from a source city; queued orders reserve capacity. Wonders only; unused transfer Production is discarded.');

INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_CREW_FORMATION_ERROR','尚未确认施工队是否开始组建。请先核对本城的生产队列。[NEWLINE]{1}'),
('en_US','LOC_SPC_CREW_FORMATION_ERROR','Could not confirm whether Crew formation started. Check this city’s Production queue.[NEWLINE]{1}');

-- B237 continuation labels; B238/D0053 base-input presentation below.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_CREW_RESUME_NAME','{1_Name}（续建）'),
('en_US','LOC_SPC_CREW_RESUME_NAME','{1_Name} (resume)'),
('zh_Hans_CN','LOC_SPC_CREW_LOCKED_PRICE','开工成本：{1_Cost} [ICON_Production] 生产力。续建时保留原有进度。'),
('en_US','LOC_SPC_CREW_LOCKED_PRICE','Cost set at the start: {1_Cost} [ICON_Production] Production. The project resumes with its previous progress.');

INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_CREW_BASE_PREVIEW','基础施工力：{1_Capacity}[NEWLINE]本次投入：{2_Input}　未使用：{3_Unused}[NEWLINE]生产力加成另计。未使用的施工力不会结转。'),
('en_US','LOC_SPC_CREW_BASE_PREVIEW','Base capacity: {1_Capacity} [ICON_Production] Production[NEWLINE]Contribution: {2_Input} · Unused: {3_Unused}[NEWLINE]Applicable Production bonuses are added separately. Unused capacity does not carry over.'),
('zh_Hans_CN','LOC_SPC_CREW_BASE_CONFIRM','消耗此施工队，为正在建造的奇观投入{1_Input}点基础生产力。生产力加成另计。[NEWLINE]此操作无法撤销。'),
('en_US','LOC_SPC_CREW_BASE_CONFIRM','Consume this Crew to contribute {1_Input} base [ICON_Production] Production to the current Wonder. Applicable Production bonuses are added separately.[NEWLINE]This cannot be undone.'),
('zh_Hans_CN','LOC_SPC_CREW_BASE_READY','基础施工力：{1_Capacity}，生产力加成另计。[NEWLINE]查看预览后再确认施工。'),
('en_US','LOC_SPC_CREW_BASE_READY','Base capacity: {1_Capacity} [ICON_Production] Production, before applicable bonuses.[NEWLINE]Preview the contribution before confirming.');

-- B239: unfinished paid formation retains capacity.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_CREW_OCCUPANCY','本城名额：已组建{1}支，组建中{2}支（其中{3}支已暂停）。'),
('zh_Hans_CN','LOC_SPC_CREW_RESUME_CAPACITY_HELD','施工队名额已满。开工成本和进度已保留，有空余名额时可继续组建。'),
('zh_Hans_CN','LOC_SPC_CREW_FORMATION_HELP','现有施工队和未完成的组建项目共用本城名额。续建时保留原有成本和进度。'),
('en_US','LOC_SPC_CREW_OCCUPANCY','Slots in this city: {1} existing Crews, {2} unfinished projects ({3} paused).'),
('en_US','LOC_SPC_CREW_RESUME_CAPACITY_HELD','Crew slots are full. Cost and progress are saved. Resume when a slot opens.'),
('en_US','LOC_SPC_CREW_FORMATION_HELP','Existing Crews and unfinished Crew projects share this city’s slots. Resuming a project preserves its original cost and progress.');

-- B251 institution preview and bounded live summaries.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INSTITUTION_PREVIEW','尚未建立');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INSTITUTION_PREVIEW','Not yet established');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_TRADITION','学术传统');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_TRADITION','Academic Tradition');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_REPUTATION','商业信誉');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_REPUTATION','Commercial Reputation');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_DIALOGUE','时代对话');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_DIALOGUE','Dialogue of Eras');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_EXPEDITION','人文考察团');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_EXPEDITION','Humanities Expedition');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_ENGINEERING','工程传统');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_ENGINEERING','Engineering Tradition');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_STANDARDIZATION','标准化');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_STANDARDIZATION','Standardization');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_PENDING','当前数值待确认');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_PENDING','Value awaiting confirmation');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_PENDING_SHORT','待确认');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_PENDING_SHORT','Pending');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_NOT_STARTED','尚未开始积累');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_NOT_STARTED','Accumulation has not started');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_TRADITION_VALUE','已累计{1}回合[NEWLINE]科研激活等级达到4级时，本城+{2}% [ICON_Science] 科技值。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_TRADITION_VALUE','Turns accumulated: {1}[NEWLINE]With Research active at Level 4, this city gains +{2}% [ICON_Science] Science.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_TRADITION_NEXT','再累计{1}回合可提高加成。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_TRADITION_NEXT','Turns needed for the next increase: {1}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_ACCUMULATION_PAUSED','积累已暂停，已有进度保留。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_ACCUMULATION_PAUSED','Progress paused. Previous gains are preserved.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_REPUTATION_VALUE','商业信誉：{1}/40[NEWLINE]商业激活等级达到4级时，商业化的基础 [ICON_Gold] 金币收益在取整前提高{2}%。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_REPUTATION_VALUE','Commercial Reputation: {1}/40[NEWLINE]With Commerce active at Level 4, base [ICON_Gold] Gold from Commercialization increases by {2}% before rounding.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_DIALOGUE_VALUE','巨作 [ICON_Tourism] 旅游业绩累计加成：+{1}%。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_DIALOGUE_VALUE','Accumulated bonus: +{1}% [ICON_Tourism] Tourism from Great Works.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_INSIGHTS_VALUE','文化见闻：{1}份。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_INSIGHTS_VALUE','Cultural Insights: {1}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_ENGINEERING_VALUE','已完成{1}次研习。[NEWLINE]工业激活等级达到4级时，“标准化”的 [ICON_Production] 建造加成和合格建筑的购买折扣各提高{2}个百分点。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_ENGINEERING_VALUE','Studies completed: {1}[NEWLINE]With Industry active at Level 4, Standardization’s [ICON_Production] Production bonus and its discount on eligible building purchases each rise by {2} percentage points.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_INSIGHT','洞见突破');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_INSIGHT','Insight Breakthrough');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_INSIGHT_PREPARED','本城：已准备');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_INSIGHT_PREPARED','This city is Prepared.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_INSIGHT_NOT_PREPARED','本城：未准备');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_INSIGHT_NOT_PREPARED','This city is not Prepared.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_INSIGHT_MANUSCRIPTS','全国共有{1}份手稿，其中{2}份已预定。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_INSIGHT_MANUSCRIPTS','Manuscripts across your empire: {1} total, {2} reserved');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_TEMPLATES_VALUE','本城已掌握的模板[NEWLINE]建筑：{1}　区域：{2}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_TEMPLATES_VALUE','Templates in this city[NEWLINE]Buildings: {1} · Districts: {2}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_STANDARDIZATION_VALUE','本城提供的加成：建造符合模板的区域和建筑时，+{1}% [ICON_Production] 生产力。[NEWLINE]用 [ICON_Gold] 金币或 [ICON_Faith] 信仰值购买符合模板的建筑时，费用降低{2}%。购买条件不变。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_STANDARDIZATION_VALUE','This city provides +{1}% [ICON_Production] Production toward matching districts and buildings.[NEWLINE]Receive a {2}% discount on eligible [ICON_Gold] Gold or [ICON_Faith] Faith purchases of matching buildings. Purchase requirements are unchanged.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_STANDARDIZATION_PAUSED','本城已掌握的模板仍然保留，暂不提供标准化加成。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_STANDARDIZATION_PAUSED','This city keeps its templates but currently provides no Standardization bonuses.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_ACTIVE_PENDING','激活等级待确认。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_ACTIVE_PENDING','Active Level pending.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_LEGACY_HELP','本城曾建立此机构。改为其他专业后，该机构不再提供能力。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_LEGACY_HELP','This city established the institution under a former specialization. Its abilities are now inactive.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_PREVIEW_HELP','专业潜力达到{1}级时建立。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_PREVIEW_HELP','Established when the city reaches Potential Level {1}.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_ACTIVE_HELP','已激活。部分能力另有生效条件。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_ACTIVE_HELP','Active. Some abilities have additional requirements.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_INST_INACTIVE_HELP','机构已建立，本级能力尚未激活。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_INST_INACTIVE_HELP','This institution is established, but its abilities are not yet active.');

-- B264: native-style institution presentation; no gameplay definitions.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_INST_LEVEL_1','一'),
('en_US','LOC_SPC_INST_LEVEL_1','1'),
('zh_Hans_CN','LOC_SPC_INST_LEVEL_2','二'),
('en_US','LOC_SPC_INST_LEVEL_2','2'),
('zh_Hans_CN','LOC_SPC_INST_LEVEL_3','三'),
('en_US','LOC_SPC_INST_LEVEL_3','3'),
('zh_Hans_CN','LOC_SPC_INST_LEVEL_4','四'),
('en_US','LOC_SPC_INST_LEVEL_4','4'),
('zh_Hans_CN','LOC_SPC_INST_CATEGORY','{1}专业 · {2}级机构'),
('en_US','LOC_SPC_INST_CATEGORY','{1} Specialization · Level {2} Institution'),
('zh_Hans_CN','LOC_SPC_INST_REQUIREMENT','所需激活等级：{1}专业{2}级'),
('en_US','LOC_SPC_INST_REQUIREMENT','Requires {1} active at Level {2}.'),
('zh_Hans_CN','LOC_SPC_INST_STATE','当前状态：{1}'),
('en_US','LOC_SPC_INST_STATE','Current status: {1}'),
('zh_Hans_CN','LOC_SPC_INST_RESEARCH','科研'),
('en_US','LOC_SPC_INST_RESEARCH','Research'),
('zh_Hans_CN','LOC_SPC_INST_CULTURE','文化'),
('en_US','LOC_SPC_INST_CULTURE','Culture'),
('zh_Hans_CN','LOC_SPC_INST_INDUSTRY','工业'),
('en_US','LOC_SPC_INST_INDUSTRY','Industry'),
('zh_Hans_CN','LOC_SPC_INST_COMMERCE','商业'),
('en_US','LOC_SPC_INST_COMMERCE','Commerce'),
('zh_Hans_CN','LOC_SPC_RESEARCH_INSTITUTION_1','学者结社'),
('en_US','LOC_SPC_RESEARCH_INSTITUTION_1','Scholarly Circle'),
('zh_Hans_CN','LOC_SPC_RESEARCH_INSTITUTION_1_HELP','学者们定期聚会，宣读新作，交流各自的发现。[NEWLINE][NEWLINE]基础专家支持：[NEWLINE][ICON_BULLET] 本城每名在岗科研专家+3 [ICON_Food] 食物、+3 [ICON_Production] 生产力。[NEWLINE][NEWLINE]科研指导（科研网络）：[NEWLINE][ICON_BULLET] 本城和接收本城科研网络的城市均可获得科研指导。指导等级取所有来源中最高的科研激活等级。[NEWLINE][ICON_BULLET] 学院中的普通建筑按自身等级每级+1 [ICON_Science] 基础科技值。建筑等级高于指导等级时，不获得此加成。'),
('en_US','LOC_SPC_RESEARCH_INSTITUTION_1_HELP','Scholars meet here to read their latest papers aloud and compare discoveries.[NEWLINE][NEWLINE]Basic Specialist Support:[NEWLINE][ICON_BULLET] Each working Research specialist in this city provides +3 [ICON_Food] Food and +3 [ICON_Production] Production.[NEWLINE][NEWLINE]Research Guidance (Research network):[NEWLINE][ICON_BULLET] This city and cities receiving its Research network benefit from Research Guidance. The highest Active Level of Research among all sources determines the level of Guidance.[NEWLINE][ICON_BULLET] Each ordinary Campus building at or below that level gains +1 base [ICON_Science] Science per tier of the building. Higher-tier buildings gain no bonus.'),
('zh_Hans_CN','LOC_SPC_RESEARCH_INSTITUTION_2','研修院'),
('en_US','LOC_SPC_RESEARCH_INSTITUTION_2','Institute of Inquiry'),
('zh_Hans_CN','LOC_SPC_RESEARCH_INSTITUTION_2_HELP','学者在此开课授业，年轻的学生也有机会参与研究。[NEWLINE][NEWLINE]人才培养：[NEWLINE][ICON_BULLET] 本城每名在岗科研专家+2 [ICON_GreatScientist] 基础大科学家点数。[NEWLINE][ICON_BULLET] 本城学院+1 [ICON_Housing] 住房。其中每座符合条件的普通建筑再提供1点住房，同级建筑分别计算。'),
('en_US','LOC_SPC_RESEARCH_INSTITUTION_2_HELP','Scholars give lectures here and invite their students to join in the research.[NEWLINE][NEWLINE]Scholarly Training:[NEWLINE][ICON_BULLET] Each working Research specialist in this city provides +2 base [ICON_GreatScientist] Great Scientist points.[NEWLINE][ICON_BULLET] The Campus provides +1 [ICON_Housing] Housing, plus 1 for each eligible ordinary building in it. Buildings of the same tier count separately.'),
('zh_Hans_CN','LOC_SPC_RESEARCH_INSTITUTION_3','学术联合会'),
('en_US','LOC_SPC_RESEARCH_INSTITUTION_3','Research Consortium'),
('zh_Hans_CN','LOC_SPC_RESEARCH_INSTITUTION_3_HELP','天文学家向工匠订制仪器，工匠也从学者手中学会了新的测量方法。[NEWLINE][NEWLINE]跨学科研究：[NEWLINE][ICON_BULLET] 本城学院额外获得的 [ICON_Science] 科技值相当于其他符合条件的专业区域基础相邻产出总和的50%（向下取整）。只计算已建成且未遭掠夺的区域。[NEWLINE][NEWLINE]学以致用：[NEWLINE][ICON_BULLET] 本城每名在岗科研专家可从其他符合条件的领域获得额外产出，按各领域的基础设施深度分别计算。'),
('en_US','LOC_SPC_RESEARCH_INSTITUTION_3_HELP','Astronomers commission new instruments from local artisans, who learn new ways to measure the heavens.[NEWLINE][NEWLINE]Interdisciplinary Research:[NEWLINE][ICON_BULLET] The Campus gains [ICON_Science] Science equal to 50% of the combined base adjacency yields of this city’s other eligible specialty districts, rounded down. Only completed, unpillaged districts count.[NEWLINE][NEWLINE]Applied Learning:[NEWLINE][ICON_BULLET] Each working Research specialist in this city gains extra yields from other eligible fields. Each field contributes according to its own infrastructure depth.'),
('zh_Hans_CN','LOC_SPC_RESEARCH_INSTITUTION_4','学术总署'),
('en_US','LOC_SPC_RESEARCH_INSTITUTION_4','Academic Directorate'),
('zh_Hans_CN','LOC_SPC_RESEARCH_INSTITUTION_4_HELP','一代学者留下的手稿，往往是下一代人着手研究的起点。[NEWLINE][NEWLINE]科研基础设施：[NEWLINE][ICON_BULLET] 本城每名在岗科研专家+4 [ICON_Science] 基础科技值。学院基础设施深度每增加1点，每人再提供1点，最多再提供10点。[NEWLINE][NEWLINE]学术协作（科研网络）：[NEWLINE][ICON_BULLET] 其他城市接收本城的科研网络时，将这些城市的学院基础设施深度相加。总和每满2点，本城每回合+1 [ICON_GreatScientist] 基础大科学家点数。接收城市的收益不变。[NEWLINE][NEWLINE]学术传统：[NEWLINE][ICON_BULLET] 科研潜力达到4级后开始积累，暂未激活4级也可继续积累。失去科研专业时暂停，恢复科研专业后继续。[NEWLINE][ICON_BULLET] 科研激活等级达到4级时，本城+5% [ICON_Science] 科技值。标准速度下，每累计10回合再提高5个百分点，最多+25%。@SPC_METRIC@[NEWLINE][NEWLINE]洞见突破：[NEWLINE][ICON_BULLET] 每次激活大科学家（包括“隐退”），您的文明获得1份手稿。[NEWLINE][ICON_BULLET] 科研激活等级达到4级时，可进行为期1回合的“研究手稿”项目。开始时预定1份手稿，完成时消耗该手稿，本城进入“已准备”状态。每座城市只能保留1次准备。[NEWLINE][ICON_BULLET] 准备就绪后，每当您完成1项科技，若有符合条件的直接后续科技，便随机完成其中1项，消耗最早的1次准备。后续科技须已触发尤里卡、满足所有前置条件且当前可研究。每完成1项科技最多触发1次突破。[NEWLINE][ICON_BULLET] 城市易主、失去科研专业或科研激活等级降至4级以下时，本城的准备失效。@SPC_METRIC_INSIGHT@'),
('en_US','LOC_SPC_RESEARCH_INSTITUTION_4_HELP','One generation of scholars begins its work in the margins of another’s manuscripts.[NEWLINE][NEWLINE]Research Infrastructure:[NEWLINE][ICON_BULLET] Each working Research specialist in this city provides +4 base [ICON_Science] Science, plus 1 per point of Campus infrastructure depth, up to 10 additional Science.[NEWLINE][NEWLINE]Academic Exchange (Research network):[NEWLINE][ICON_BULLET] Add up the Campus infrastructure depth of all other cities receiving this city’s Research network. Each turn this city gains base [ICON_GreatScientist] Great Scientist points equal to half that total, rounded down. The other cities keep their yields.[NEWLINE][NEWLINE]Academic Tradition:[NEWLINE][ICON_BULLET] Progress begins at Research Potential Level 4 and continues even when Level 4 is inactive. It pauses if the city leaves Research and resumes if it returns.[NEWLINE][ICON_BULLET] With Research active at Level 4, this city gains +5% [ICON_Science] Science. At Standard Speed, this bonus rises by 5 percentage points every 10 accumulated turns, up to +25%.@SPC_METRIC@[NEWLINE][NEWLINE]Insight Breakthrough:[NEWLINE][ICON_BULLET] Each Great Scientist activation, including Retire, grants your civilization 1 manuscript.[NEWLINE][ICON_BULLET] With Research active at Level 4, this city can undertake the 1-turn Research Manuscript project. Starting the project reserves 1 manuscript. Completing it consumes that manuscript and makes the city Prepared. A city can hold only 1 preparation at a time.[NEWLINE][ICON_BULLET] While a city is Prepared, completing a technology also completes 1 eligible direct successor at random, if available. It must have its Eureka triggered, meet all prerequisites, and be available to research. A breakthrough uses the oldest preparation. Each completed technology can trigger at most 1 breakthrough.[NEWLINE][ICON_BULLET] The city loses its preparation if it changes hands, leaves Research, or falls below Active Level 4.@SPC_METRIC_INSIGHT@');

-- B265: native city-panel shortcut; the badge numeral always represents ACTIVE.
INSERT OR REPLACE INTO LocalizedText (Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_CITY_INSTITUTION_SHORTCUT','{1}专业 · 激活等级 {2}[NEWLINE]查看机构、区域、建筑与奇观。'),
('en_US','LOC_SPC_CITY_INSTITUTION_SHORTCUT','{1} Specialization · Active Level {2}[NEWLINE]View institutions, districts, buildings, and Wonders.');

-- Production queue status labels and explanations.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_LABEL_UNAVAILABLE','暂不可用'),
('en_US','LOC_SPC_TIMED_QUEUE_LABEL_UNAVAILABLE','Unavailable'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_LABEL_WAITING_TO_QUEUE','待入队'),
('en_US','LOC_SPC_TIMED_QUEUE_LABEL_WAITING_TO_QUEUE','Awaiting queue'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_LABEL_INELIGIBLE','不可开始'),
('en_US','LOC_SPC_TIMED_QUEUE_LABEL_INELIGIBLE','Unavailable'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_LABEL_VERIFYING','待确认'),
('en_US','LOC_SPC_TIMED_QUEUE_LABEL_VERIFYING','Awaiting confirmation'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_LABEL_PAUSED','已暂停'),
('en_US','LOC_SPC_TIMED_QUEUE_LABEL_PAUSED','Paused'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_LABEL_ALREADY_QUEUED','已排队'),
('en_US','LOC_SPC_TIMED_QUEUE_LABEL_ALREADY_QUEUED','Queued'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_LABEL_UNCONFIRMED','待确认'),
('en_US','LOC_SPC_TIMED_QUEUE_LABEL_UNCONFIRMED','Awaiting confirmation'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_LABEL_QUEUED','排队中'),
('en_US','LOC_SPC_TIMED_QUEUE_LABEL_QUEUED','Queued'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_LABEL_WAITING_TO_START','待开始'),
('en_US','LOC_SPC_TIMED_QUEUE_LABEL_WAITING_TO_START','Awaiting start'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_LABEL_CONFIRMING','确认中'),
('en_US','LOC_SPC_TIMED_QUEUE_LABEL_CONFIRMING','Confirming'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_HELP_CANDIDATE_LIMIT','等待确认的项目已达上限。请先核对生产队列，建议截屏保留此提示。'),
('en_US','LOC_SPC_TIMED_QUEUE_HELP_CANDIDATE_LIMIT','Too many projects await confirmation. Check the Production queue and take a screenshot of this message.'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_HELP_STUDY_KNOWLEDGE_REACHED','本城已研习所有可用的奇观时代。若生产队列中仍有此项目，请将其移除。'),
('en_US','LOC_SPC_TIMED_QUEUE_HELP_STUDY_KNOWLEDGE_REACHED','All available studies are complete. Remove this project if it is still queued.'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_HELP_DIALOGUE_ERA_USED','本时代的“时代对话”已完成。若生产队列中仍有此项目，请将其移除。'),
('en_US','LOC_SPC_TIMED_QUEUE_HELP_DIALOGUE_ERA_USED','Dialogue of Eras is complete for this era. Remove this project if it is still queued.'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_HELP_INELIGIBLE','本城暂不满足项目条件。项目不会计时，也不会产生收益。'),
('en_US','LOC_SPC_TIMED_QUEUE_HELP_INELIGIBLE','This city does not meet the requirements. The timer will not start and the project grants no benefits.'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_HELP_QUEUE_REQUEST_PENDING','正在等待生产队列更新。项目不会重复加入。'),
('en_US','LOC_SPC_TIMED_QUEUE_HELP_QUEUE_REQUEST_PENDING','Waiting for the Production queue to update. The project will not be added twice.'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_HELP_CANNOT_CONFIRM_SELECTION','尚未确认生产队列，请稍后重新选择。项目不会重复加入。'),
('en_US','LOC_SPC_TIMED_QUEUE_HELP_CANNOT_CONFIRM_SELECTION','The Production queue is unconfirmed. Select the project again later. It will not be added twice.'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_HELP_DUPLICATE_PROJECT','生产队列中有重复项目，请只保留1项。收益不会重复发放。'),
('en_US','LOC_SPC_TIMED_QUEUE_HELP_DUPLICATE_PROJECT','This project appears more than once in the Production queue. Keep only 1 copy. The reward will not be granted twice.'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_HELP_ALREADY_QUEUED','此项目已在生产队列中，不会重复加入。队列中只剩此项目时才开始计时。'),
('en_US','LOC_SPC_TIMED_QUEUE_HELP_ALREADY_QUEUED','Already queued. The timer starts when this is the only item in the Production queue.'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_HELP_QUEUE_INSERT_PENDING','正在确认项目是否已加入生产队列，尚未开始计时。'),
('en_US','LOC_SPC_TIMED_QUEUE_HELP_QUEUE_INSERT_PENDING','Waiting for the project to appear in the Production queue. The timer has not started.'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_HELP_ALREADY_COMPLETED_THIS_TURN','本回合已完成过此项目，无法确认是否再次开始。请重新选择项目。'),
('en_US','LOC_SPC_TIMED_QUEUE_HELP_ALREADY_COMPLETED_THIS_TURN','This project was completed earlier this turn. Select it again to confirm a new attempt.'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_HELP_QUEUE_UNCONFIRMED','生产队列待确认，项目暂不结算。'),
('en_US','LOC_SPC_TIMED_QUEUE_HELP_QUEUE_UNCONFIRMED','Waiting to confirm the Production queue. The project cannot complete yet.'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_HELP_REQUIRES_SOLE_ENTRY','请在生产队列中只保留此项目。移除其他项目后将自动核对计时。'),
('en_US','LOC_SPC_TIMED_QUEUE_HELP_REQUIRES_SOLE_ENTRY','Remove the other items from the Production queue so the game can check the timer again.'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_HELP_WAITS_TURN_IN_QUEUE','生产队列中还有其他项目，暂不计时。轮到此项目时将自动核对条件。'),
('en_US','LOC_SPC_TIMED_QUEUE_HELP_WAITS_TURN_IN_QUEUE','Timing has not started. Requirements will be checked once this is the only item in the Production queue.'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_HELP_WAITING_FOR_NEXT_TURN','本回合已结束。下回合确认满足条件后才开始计时。'),
('en_US','LOC_SPC_TIMED_QUEUE_HELP_WAITING_FOR_NEXT_TURN','Timing can start when your next turn is available.'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_HELP_WAITING_FOR_ACTIVE_TURN','请等到您的回合开始且可以操作时再查看。排队时间不计入项目。'),
('en_US','LOC_SPC_TIMED_QUEUE_HELP_WAITING_FOR_ACTIVE_TURN','Timing can begin once you can act on your turn. Time spent in the queue does not count.'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_HELP_CONFIRMING_FULL_TURN','正在确认是否开始计时。此项目需要1个完整回合，请勿重复操作。'),
('en_US','LOC_SPC_TIMED_QUEUE_HELP_CONFIRMING_FULL_TURN','Confirming the start of the 1-turn timer.'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_HELP_START_REQUEST_UNCONFIRMED','项目是否开始尚待确认。请勿重复操作，建议截屏保留此提示。'),
('en_US','LOC_SPC_TIMED_QUEUE_HELP_START_REQUEST_UNCONFIRMED','The project start is unconfirmed. Do not repeat the action. Take a screenshot of this message.'),
('zh_Hans_CN','LOC_SPC_TIMED_QUEUE_HELP_AWAITING_PROJECT_FACTS','正在核对项目条件和计时状态。'),
('en_US','LOC_SPC_TIMED_QUEUE_HELP_AWAITING_PROJECT_FACTS','Waiting to confirm eligibility and the project timer.');

-- Timed project previews, current status and production progress text.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_CLAIM_PREVIEW','此项目须持续1个完整回合，完成后才确定本城的专业。未分配的生产力和项目期间获得的生产力均不结转。'),
('en_US','LOC_SPC_TIMED_PROJECT_CLAIM_PREVIEW','Complete 1 full turn to establish the specialization. Unassigned Production and Production earned during this project do not carry over.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_CLAIM_START_PENDING','项目状态待确认。若长时间未更新，请查看当前项目的提示。'),
('en_US','LOC_SPC_TIMED_PROJECT_CLAIM_START_PENDING','Waiting to confirm the start. If this persists, check the current project’s tooltip.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_DIALOGUE_PREVIEW','“时代对话”需要1个完整生产回合。完成时，本城符合条件的巨作每涵盖1个不同时代，巨作本身的 [ICON_Tourism] 旅游业绩加成永久提高5个百分点。文化激活等级达到3级时生效。'),
('en_US','LOC_SPC_TIMED_PROJECT_DIALOGUE_PREVIEW','Dialogue of Eras takes 1 full turn of Production. Each distinct era represented by this city’s eligible Great Works on completion permanently adds 5 percentage points to their own [ICON_Tourism] Tourism bonus. The bonus applies while Culture is active at Level 3 or higher.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_DIALOGUE_TIMER_PENDING','待计时'),
('en_US','LOC_SPC_TIMED_PROJECT_DIALOGUE_TIMER_PENDING','Awaiting start'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_DIALOGUE_START_PENDING','此项目须作为生产队列中的唯一项目持续1个完整回合。确认计时前，项目无法完成。'),
('en_US','LOC_SPC_TIMED_PROJECT_DIALOGUE_START_PENDING','Keep Dialogue of Eras alone in the Production queue for 1 full turn. The project cannot finish until timing is confirmed.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_STUDY_ACTIVE','“工程传统研习”需要1个完整生产回合。完成后，本城的研习次数永久增加1次。'),
('en_US','LOC_SPC_TIMED_PROJECT_STUDY_ACTIVE','Complete 1 full turn of Production to permanently add 1 study to this city’s total.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_STUDY_COMPLETION_PENDING','研习结果待确认，不会重复计算研习次数。'),
('en_US','LOC_SPC_TIMED_PROJECT_STUDY_COMPLETION_PENDING','Completion is unconfirmed. This study will not be counted twice.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_STUDY_REQUIRES_SOLE_ENTRY','请在生产队列中只保留“工程传统研习”。移除其他项目后将自动核对计时。'),
('en_US','LOC_SPC_TIMED_PROJECT_STUDY_REQUIRES_SOLE_ENTRY','Keep only Engineering Tradition Study in the Production queue. The timer will be checked again when you remove the other items.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_STUDY_PAUSED','研习结果尚待确认。可在本城“土木工程总局”查看已完成的研习次数。'),
('en_US','LOC_SPC_TIMED_PROJECT_STUDY_PAUSED','Study unconfirmed. Check this city’s completed studies in the Directorate of Civil Engineering.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_STUDY_START_PENDING','请将“工程传统研习”设为生产队列中的唯一项目。中断后须重新选择。'),
('en_US','LOC_SPC_TIMED_PROJECT_STUDY_START_PENDING','Keep this project alone in the Production queue. Select it again after an interruption.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_STUDY_PREVIEW','本城工业激活等级须达到4级。已完成的研习次数须少于您的文明亲自建成的奇观所涵盖的时代数。中断项目会取消本次研习。'),
('en_US','LOC_SPC_TIMED_PROJECT_STUDY_PREVIEW','Requires Industry active at Level 4. This city must have completed fewer studies than the number of distinct eras represented by Wonders your civilization has built. An interruption cancels the current study.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_MANUSCRIPT_ACTIVE','“研究手稿”需要1个完整生产回合。完成时消耗预定的手稿，本城进入“已准备”状态。'),
('en_US','LOC_SPC_TIMED_PROJECT_MANUSCRIPT_ACTIVE','After 1 full turn of Production, Research Manuscript consumes the reserved manuscript and makes this city Prepared.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_MANUSCRIPT_COMPLETION_PENDING','“研究手稿”的完成情况尚待确认，不会重复扣除手稿。'),
('en_US','LOC_SPC_TIMED_PROJECT_MANUSCRIPT_COMPLETION_PENDING','Completion of Research Manuscript is unconfirmed. The manuscript will not be spent twice.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_MANUSCRIPT_REQUIRES_SOLE_ENTRY','请在生产队列中只保留“研究手稿”。移除其他项目后将自动核对计时。'),
('en_US','LOC_SPC_TIMED_PROJECT_MANUSCRIPT_REQUIRES_SOLE_ENTRY','Keep only Research Manuscript in the Production queue. The timer will be checked again when you remove the other items.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_MANUSCRIPT_PAUSED','研究结果尚待确认。可在本城的科研机构中查看“洞见突破”的准备情况。'),
('en_US','LOC_SPC_TIMED_PROJECT_MANUSCRIPT_PAUSED','Study unconfirmed. Check Insight Breakthrough in this city’s Research institution.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_MANUSCRIPT_START_PENDING','请将“研究手稿”设为生产队列中的唯一项目。中断后须重新选择。'),
('en_US','LOC_SPC_TIMED_PROJECT_MANUSCRIPT_START_PENDING','Keep this project alone in the Production queue. Select it again after an interruption.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_MANUSCRIPT_PREVIEW','本城科研激活等级须达到4级，尚未准备，且有可用的手稿。开始时预定1份手稿，中断项目会解除预定。'),
('en_US','LOC_SPC_TIMED_PROJECT_MANUSCRIPT_PREVIEW','Requires Research active at Level 4, a city that is not already Prepared, and an available manuscript. Starting reserves 1 manuscript. Interrupting the project releases it.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_TIMER_ACTIVE','正在计时：1回合'),
('en_US','LOC_SPC_TIMED_PROJECT_TIMER_ACTIVE','Timer started: 1 turn'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_TIMER_STATUS','计时：{1}'),
('en_US','LOC_SPC_TIMED_PROJECT_TIMER_STATUS','Timer: {1}');

-- Construction Crew and Settler action tooltips.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_UNIT_CREW_PREVIEW','施工预览[NEWLINE]奇观：{1_Wonder}[NEWLINE]建造进度：{2_Progress}/{3_Cost}[NEWLINE]{4_Preview}'),
('en_US','LOC_SPC_UNIT_CREW_PREVIEW','Construction Preview[NEWLINE]Current Wonder: {1_Wonder}[NEWLINE]Progress: {2_Progress} / {3_Cost}[NEWLINE]{4_Preview}'),
('zh_Hans_CN','LOC_SPC_UNIT_CREW_CONFIRM','确认施工[NEWLINE]{1_Confirmation}'),
('en_US','LOC_SPC_UNIT_CREW_CONFIRM','Confirm Construction[NEWLINE]{1_Confirmation}'),
('zh_Hans_CN','LOC_SPC_UNIT_CREW_CONFIRM_TITLE','确认施工'),
('en_US','LOC_SPC_UNIT_CREW_CONFIRM_TITLE','Confirm Construction'),
('zh_Hans_CN','LOC_SPC_UNIT_CREW_READY','施工[NEWLINE]{1_Ready}'),
('en_US','LOC_SPC_UNIT_CREW_READY','Construct[NEWLINE]{1_Ready}'),
('zh_Hans_CN','LOC_SPC_UNIT_CREW_SITE','施工[NEWLINE]将施工队移至正在建造的奇观所在单元格，即可查看施工预览。'),
('en_US','LOC_SPC_UNIT_CREW_SITE','Construct[NEWLINE]Move the Crew to the tile of the Wonder the city is building to preview its contribution.'),
('zh_Hans_CN','LOC_SPC_UNIT_INVEST_PREVIEW','专业投资预览[NEWLINE]当前专业：{1_Profession}[NEWLINE]专业潜力：{2_Potential}级[NEWLINE]投资后：{3_Next}级[NEWLINE]消耗：1个开拓者[NEWLINE][NEWLINE]激活更高等级的能力，还需相应的专业管理容量到位。'),
('en_US','LOC_SPC_UNIT_INVEST_PREVIEW','Specialization Investment Preview[NEWLINE]Current specialization: {1_Profession}[NEWLINE]Current Potential: Level {2_Potential}[NEWLINE]Potential after investment: Level {3_Next}[NEWLINE]Cost: 1 Settler[NEWLINE][NEWLINE]Higher-level abilities become active only when enough Specialization Capacity has arrived.'),
('zh_Hans_CN','LOC_SPC_UNIT_INVEST_CONFIRM','确认专业投资[NEWLINE]消耗此开拓者，将本城的专业潜力永久提升至{1_Next}级。[NEWLINE]此操作无法撤销。'),
('en_US','LOC_SPC_UNIT_INVEST_CONFIRM','Confirm Specialization Investment[NEWLINE]Consume this Settler to permanently increase this city’s Potential to Level {1_Next}.[NEWLINE]This cannot be undone.'),
('zh_Hans_CN','LOC_SPC_UNIT_INVEST_CONFIRM_TITLE','确认投资'),
('en_US','LOC_SPC_UNIT_INVEST_CONFIRM_TITLE','Confirm Investment'),
('zh_Hans_CN','LOC_SPC_UNIT_INVEST_READY','投资专业化[NEWLINE]消耗1个开拓者，将本城的专业潜力从{1_Potential}级永久提升至{2_Next}级。[NEWLINE]查看预览后再确认投资。'),
('en_US','LOC_SPC_UNIT_INVEST_READY','Invest in Specialization[NEWLINE]Consume 1 Settler to permanently raise this city’s Potential from Level {1_Potential} to Level {2_Next}.[NEWLINE]Preview the investment before confirming.'),
('zh_Hans_CN','LOC_SPC_UNIT_INVEST_FULL','投资专业化[NEWLINE]专业潜力已达4级，无法继续投资。'),
('en_US','LOC_SPC_UNIT_INVEST_FULL','Invest in Specialization[NEWLINE]This city has reached Potential Level 4.'),
('zh_Hans_CN','LOC_SPC_UNIT_INVEST_PENDING','投资专业化[NEWLINE]上次投资结果尚未确认，暂时无法再次投资。'),
('en_US','LOC_SPC_UNIT_INVEST_PENDING','Invest in Specialization[NEWLINE]The previous investment is awaiting confirmation.'),
('zh_Hans_CN','LOC_SPC_UNIT_INVEST_SITE','投资专业化[NEWLINE]将开拓者移至本城当前专业对应的区域，即可查看投资预览。'),
('en_US','LOC_SPC_UNIT_INVEST_SITE','Invest in Specialization[NEWLINE]Move a Settler to the district matching this city’s specialization to preview the investment.'),
('zh_Hans_CN','LOC_SPC_UNIT_INVEST_GOVERNMENT','政府'),
('en_US','LOC_SPC_UNIT_INVEST_GOVERNMENT','Government'),
('zh_Hans_CN','LOC_SPC_UNIT_INVEST_MILITARY','军事'),
('en_US','LOC_SPC_UNIT_INVEST_MILITARY','Military');

-- Timed project captions in the native city panel.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_CITY_PANEL_TURNS','回合后完成'),
('en_US','LOC_SPC_TIMED_PROJECT_CITY_PANEL_TURNS','turn remaining'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_CITY_PANEL_TITLE','计时项目'),
('en_US','LOC_SPC_TIMED_PROJECT_CITY_PANEL_TITLE','Project Timer');

-- Existing Claim and Era Dialogue notes, translated when displayed.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_CURRENT_PRODUCTION_UNKNOWN','当前生产目标待确认。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_CURRENT_PRODUCTION_UNKNOWN','Waiting to confirm the current production target.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_ACTIVE','需要1个完整回合。读档时若仍满足条件，计时继续。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_ACTIVE','1 full turn. An eligible saved timer can resume after loading.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_SWITCHED','生产目标已变。重新选择本项目后，须再持续1个完整回合。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_SWITCHED','Production changed. Select the project again for 1 full turn.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_QUEUE_UNKNOWN','生产队列待确认，项目暂时无法完成。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_QUEUE_UNKNOWN','Waiting to confirm the Production queue. The project cannot complete yet.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_WINDOW_MISSED','已无法计满1个完整回合，请重新选择项目。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_WINDOW_MISSED','Too little time remains for a full turn. Select the project again.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_QUEUE_FACT_REQUIRED','生产队列待确认，项目暂时无法完成。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_QUEUE_FACT_REQUIRED','Waiting to confirm the Production queue. The project cannot complete yet.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_NO_TIMER','尚未开始计时。请先改选普通生产目标，再重新选择专业认定项目，持续1个完整回合。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_NO_TIMER','The timer has not started. Choose a regular production target, then select the claim project again for 1 full turn.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_DIFFERENT_CLAIM','已改选另一项专业认定。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_DIFFERENT_CLAIM','Another claim project was selected.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_TARGET_CHANGED','生产目标已变。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_TARGET_CHANGED','The current production target changed.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_FULL_TURN_UNCONFIRMED','未能确认项目已持续1个完整生产回合，请重新选择。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_FULL_TURN_UNCONFIRMED','A full turn of production could not be confirmed. Select the project again.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_COMPLETION_PENDING','专业认定结果待确认，请勿重复操作。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_COMPLETION_PENDING','Waiting to confirm the specialization. Do not repeat the action.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_RESTART','生产目标已变。重新选择本项目后，须再持续1个完整回合。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_RESTART','The production target changed. Select the project again to start a full turn.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_DISTRICT_UNAVAILABLE','未找到所需的已建成区域，专业认定已暂停。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_DISTRICT_UNAVAILABLE','Claim paused. Could not find the required completed district.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_SOLE_QUEUE','请将专业认定项目设为生产队列中的唯一项目。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_SOLE_QUEUE','Select the claim project as the only item in the Production queue.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_TARGET_PENDING','正在确认所选生产目标。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_TARGET_PENDING','Waiting to confirm the production target.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_RELOAD_PENDING','正在核对读档后的项目状态，不会自动重新开始。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_RELOAD_PENDING','Waiting to verify the project after loading.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_START_TIMEOUT','项目开始时间未能及时确认，请重新选择项目。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_START_TIMEOUT','The project start was not confirmed. Select it again.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_DIALOGUE_ACTIVE','正在计时，需1个完整回合。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_DIALOGUE_ACTIVE','The 1-turn timer has started.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_DIALOGUE_SOLE_QUEUE','请将“时代对话”设为生产队列中的唯一项目。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_DIALOGUE_SOLE_QUEUE','Keep Dialogue of Eras alone in the Production queue.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_DIALOGUE_ELIGIBILITY_UNKNOWN','项目条件待确认，暂时无法完成。已积累的加成仍然保留。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_DIALOGUE_ELIGIBILITY_UNKNOWN','The project cannot finish until eligibility is confirmed. Accumulated bonuses are preserved.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_DIALOGUE_FACT_REQUIRED','项目条件或生产状态待确认，项目暂时无法完成。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_DIALOGUE_FACT_REQUIRED','Waiting to confirm eligibility or production. The project cannot complete yet.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_DIALOGUE_COMPLETION_PENDING','“时代对话”的完成情况待确认，请勿重复操作。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_DIALOGUE_COMPLETION_PENDING','Waiting to confirm completion of Dialogue of Eras. Do not repeat the action.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_DIALOGUE_COMPLETION_SOURCE_UNKNOWN','未能确认本次“时代对话”是否完成。此后不会按新的馆藏重新计算。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_DIALOGUE_COMPLETION_SOURCE_UNKNOWN','Could not confirm completion. The collection will not be checked again for this attempt.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_DIALOGUE_COLLECTION_UNKNOWN','未能确认项目完成时的馆藏。此后馆藏的变化不计入本次“时代对话”。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_DIALOGUE_COLLECTION_UNKNOWN','The collection at completion could not be confirmed. Later changes will not count toward this Dialogue of Eras.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_SOLE_QUEUE_COUNT','生产队列中有{1}项。请只保留专业认定项目。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_SOLE_QUEUE_COUNT','Items in the Production queue: {1}. Keep only the claim project.'),
('zh_Hans_CN','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_QUEUE_COUNT_PENDING','正在确认生产队列。队列中有{1}项。'),
('en_US','LOC_SPC_TIMED_PROJECT_REASON_CLAIM_QUEUE_COUNT_PENDING','Waiting for the Production queue. Items queued: {1}');

INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('en_US','LOC_SPC_UNIT_ACTION_CONFIRM_LABEL','Confirm'),
('zh_Hans_CN','LOC_SPC_UNIT_ACTION_CONFIRM_LABEL','确认');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_ON','接收已开启');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_ON','Reception on');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_OFF','已暂停接收');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_OFF','Paused');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_PRICE','{1} [ICON_Amenities] 宜居度');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_PRICE','{1} [ICON_Amenities] Amenities');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_PAID','额外接收此类网络，-1 [ICON_Amenities] 宜居度。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_PAID','Receiving this additional network costs 1 [ICON_Amenities] Amenity.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_ENABLE','开始接收专业网络');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_ENABLE','Start Receiving Specialization Networks');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_DISABLE','暂停接收专业网络');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_DISABLE','Pause Receiving Specialization Networks');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_OFFER','将接收{1}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_OFFER','Start receiving {1}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_ACTION','沿本城发往己方首都或商业专业城市的贸易路线，接收对方提供的专业网络。[NEWLINE]每额外接收1类网络，-1 [ICON_Amenities] 宜居度。同类网络只计1次。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_ACTION','Receive the networks offered by your Capital or Commerce cities along Trade Routes from this city.[NEWLINE]Each additional network type costs 1 [ICON_Amenities] Amenity, regardless of how many sources provide it.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_CHECKING','贸易路线正在更新，暂时无法预估效果和宜居度变化。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_CHECKING','Trade Routes are updating. Effects and changes to Amenities cannot be previewed yet.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_HUB_EMPTY','首都和商业专业城市是贸易中心。本城暂时没有可供其他城市接收的网络。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_HUB_EMPTY','Your Capital and Commerce cities are Trade Hubs. This city has no networks to share yet.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_RESEARCH_NONE','本城暂无享受“科研指导”加成的学院建筑。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_RESEARCH_NONE','No Campus buildings in this city currently benefit from Research Guidance.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_RECEIVING','正在接收');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_RECEIVING','Receiving');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_PRICE_SHORT','{1} [ICON_Amenities]');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_PRICE_SHORT','{1} [ICON_Amenities]');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_STOP','将暂停接收{1}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_STOP','Stop receiving {1}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_NO_EXTRA','当前没有额外接收的网络');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_NO_EXTRA','No additional networks are being received.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_NO_OFFER','当前没有可新增的网络');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_NO_OFFER','No additional networks are available.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_PAUSE_HELP','暂停接收后，本城仍可向其他城市提供网络。本城自有的网络和其他城市直接贡献的网络仍然生效。');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_PAUSE_HELP','This city will still share its network. Its own network and direct contributions from other cities will remain in effect.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_PAIR','{1}、{2}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_PAIR','{1}, {2}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_LOCAL','本城');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_LOCAL','This city');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_UNKNOWN_SOURCE','城市待确认');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_UNKNOWN_SOURCE','City unconfirmed');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_LEVEL','等级 {1}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_LEVEL','Level {1}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_NO_ROUTE','暂无通往己方贸易中心的贸易路线');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_NO_ROUTE','No Trade Route from this city to one of your Trade Hubs.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_EMPTY','当前未接收专业网络');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_EMPTY','No networks received.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_CONTRIBUTION','本城贡献');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_CONTRIBUTION','Contribution');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_PROVIDE','向{1}提供{2}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_PROVIDE','Shares the {2} with {1}');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_UPDATING','贸易路线更新中');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_UPDATING','Trade Routes updating');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_RETAINED','显示上次确认的效果和宜居度消耗');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_RETAINED','Showing the last confirmed effects and Amenity cost.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_UNCONFIRMED','效果和宜居度消耗待确认');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_UNCONFIRMED','Effects and Amenity cost pending.');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_PRICE_ONE','{1} [ICON_Amenities] 宜居度');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_PRICE_ONE','{1} [ICON_Amenities] Amenity');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('zh_Hans_CN','LOC_SPC_NETWORK_VERIFYING','效果待确认');
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES ('en_US','LOC_SPC_NETWORK_VERIFYING','Effects pending');

-- Player-facing action feedback remains available without the developer panels.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_UNIT_ACTION_MOVE_TO_LEGAL_TARGET','请将开拓者移至本城当前专业对应的区域，或将施工队移至正在建造的奇观所在单元格。'),
('en_US','LOC_SPC_UNIT_ACTION_MOVE_TO_LEGAL_TARGET','Move the Settler to the district matching this city’s specialization, or the Crew to the Wonder under construction.'),
('zh_Hans_CN','LOC_SPC_UNIT_ACTION_MOVE_SETTLER_TO_IDENTITY_DISTRICT','请将开拓者移至本城当前专业对应的区域。'),
('en_US','LOC_SPC_UNIT_ACTION_MOVE_SETTLER_TO_IDENTITY_DISTRICT','Move the Settler to the district that defines this city’s specialization.'),
('zh_Hans_CN','LOC_SPC_UNIT_ACTION_POTENTIAL_CAP_4','专业潜力已达4级，无法继续投资。'),
('en_US','LOC_SPC_UNIT_ACTION_POTENTIAL_CAP_4','This city has reached Potential Level 4. No further investment is possible.'),
('zh_Hans_CN','LOC_SPC_UNIT_ACTION_PREPARE_THIS_UNIT_FIRST','请先查看该单位的操作预览。'),
('en_US','LOC_SPC_UNIT_ACTION_PREPARE_THIS_UNIT_FIRST','Preview the selected unit’s action first.'),
('zh_Hans_CN','LOC_SPC_UNIT_ACTION_PREVIEW_TOKEN_CHANGED','预览内容已变，请重新查看。'),
('en_US','LOC_SPC_UNIT_ACTION_PREVIEW_TOKEN_CHANGED','The preview has changed. Review it again before confirming.'),
('zh_Hans_CN','LOC_SPC_UNIT_ACTION_TARGET_CHANGED_PREPARE_AGAIN','施工目标或进度已变，请重新查看预览。'),
('en_US','LOC_SPC_UNIT_ACTION_TARGET_CHANGED_PREPARE_AGAIN','The construction target or progress has changed. Preview the contribution again.'),
('zh_Hans_CN','LOC_SPC_UNIT_ACTION_CREW_SOURCE_UNAVAILABLE','无法确认施工队的来源城市。请暂停操作，建议截屏保留此提示。'),
('en_US','LOC_SPC_UNIT_ACTION_CREW_SOURCE_UNAVAILABLE','This Crew’s city of origin could not be confirmed. Stop here and take a screenshot of this message.'),
('zh_Hans_CN','LOC_SPC_UNIT_ACTION_CREW_WONDER_REQUIRED','施工队只能用于当前正在建造的奇观。'),
('en_US','LOC_SPC_UNIT_ACTION_CREW_WONDER_REQUIRED','The Crew can only work on a Wonder that is under construction.'),
('zh_Hans_CN','LOC_SPC_UNIT_ACTION_CREW_PAID_FORMATION_REQUIRED','请在工业专业城市的生产列表中选择组建施工队。'),
('en_US','LOC_SPC_UNIT_ACTION_CREW_PAID_FORMATION_REQUIRED','Form a Construction Crew from the Production list of a city specializing in Industry.'),
('zh_Hans_CN','LOC_SPC_UNIT_ACTION_CREW_REQUIRES_EXACTLY_ONE_CHARGE','施工队的可用次数异常。请暂停操作，建议截屏保留此提示。'),
('en_US','LOC_SPC_UNIT_ACTION_CREW_REQUIRES_EXACTLY_ONE_CHARGE','This Crew has an unexpected number of charges. Stop here and take a screenshot of this message.'),
('zh_Hans_CN','LOC_SPC_UNIT_ACTION_MOVE_CIVILIAN_OFF_CITY_CENTER','请先将平民单位移出市中心。'),
('en_US','LOC_SPC_UNIT_ACTION_MOVE_CIVILIAN_OFF_CITY_CENTER','Move the civilian unit out of the City Center first.'),
('zh_Hans_CN','LOC_SPC_UNIT_ACTION_ACTION_REJECTED','当前无法执行此操作。请核对单位和城市状态。'),
('en_US','LOC_SPC_UNIT_ACTION_ACTION_REJECTED','This action is unavailable. Check the unit and city.'),
('zh_Hans_CN','LOC_SPC_PRODUCTION_UNAVAILABLE','此项专业化操作暂不可用。建议截屏保留此提示。'),
('en_US','LOC_SPC_PRODUCTION_UNAVAILABLE','This specialization action is unavailable. Take a screenshot of this message.'),
('zh_Hans_CN','LOC_SPC_UNIT_ACTION_BUSY','正在处理上一次操作，请稍候。'),
('en_US','LOC_SPC_UNIT_ACTION_BUSY','The previous action is still in progress. Please wait.'),
('zh_Hans_CN','LOC_SPC_UNIT_ACTION_NOT_SENT','暂时无法执行单位操作，本次操作未发送。'),
('en_US','LOC_SPC_UNIT_ACTION_NOT_SENT','Unit actions are unavailable. No request was sent.'),
('zh_Hans_CN','LOC_SPC_UNIT_ACTION_UNCONFIRMED','操作结果尚未确认。请核对单位和城市状态，切勿重复操作。'),
('en_US','LOC_SPC_UNIT_ACTION_UNCONFIRMED','The action is unconfirmed. Check the unit and city. Do not repeat the action.'),
('zh_Hans_CN','LOC_SPC_UNIT_ACTION_TIMEOUT','等待操作结果超时。请核对单位和城市状态，切勿重复操作。'),
('en_US','LOC_SPC_UNIT_ACTION_TIMEOUT','The action timed out. Check the unit and city. Do not repeat the action.'),
('zh_Hans_CN','LOC_SPC_UNIT_ACTION_PROCESSING','正在处理单位操作，请稍候。'),
('en_US','LOC_SPC_UNIT_ACTION_PROCESSING','Processing unit action…'),
('zh_Hans_CN','LOC_SPC_UNIT_ACTION_DISMISS','关闭'),
('en_US','LOC_SPC_UNIT_ACTION_DISMISS','Close');
