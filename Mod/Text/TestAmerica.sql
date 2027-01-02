-- Front-end selection, loading and Civilopedia copy for the test civilization.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text) VALUES
('zh_Hans_CN','LOC_SPC_AMERICA_NAME','美国（专业测试）'),
('zh_Hans_CN','LOC_SPC_AMERICA_DESCRIPTION','美国（专业测试）'),
('zh_Hans_CN','LOC_SPC_AMERICA_ADJECTIVE','美国'),
('zh_Hans_CN','LOC_SPC_ROOSEVELT_NAME','罗斯福（进步党·专业测试）'),
('zh_Hans_CN','LOC_SPC_SYSTEM_NAME','城市专业化'),
('zh_Hans_CN','LOC_SPC_SYSTEM_DESCRIPTION','城市可发展科研、文化、商业或工业专业。建立专业机构，培养专家，并通过国内贸易路线与其他城市共享专业网络。'),
('zh_Hans_CN','LOC_SPC_BLANK_LEADER_NAME','专业测试领袖'),
('zh_Hans_CN','LOC_SPC_BLANK_LEADER_DESCRIPTION','采用罗斯福（进步党）的外观与人物介绍，不拥有美国或罗斯福的特色能力、特色单位和特色建筑。'),
('zh_Hans_CN','LOC_SPC_ABILITY_NAME','城市专业化'),
('zh_Hans_CN','LOC_SPC_ABILITY_DESCRIPTION','城市可发展科研、文化、商业或工业专业。建立专业机构，培养专家，并通过国内贸易路线与其他城市共享专业网络。'),
('en_US','LOC_SPC_AMERICA_NAME','America (Specialization Test)'),
('en_US','LOC_SPC_AMERICA_DESCRIPTION','America (Specialization Test)'),
('en_US','LOC_SPC_AMERICA_ADJECTIVE','American'),
('en_US','LOC_SPC_ROOSEVELT_NAME','Teddy Roosevelt (Bull Moose, Specialization Test)'),
('en_US','LOC_SPC_SYSTEM_NAME','City Specialization'),
('en_US','LOC_SPC_SYSTEM_DESCRIPTION','Cities can specialize in Research, Culture, Commerce, or Industry. Establish institutions, train specialists, and share specialization networks through domestic Trade Routes.'),
('en_US','LOC_SPC_BLANK_LEADER_NAME','Specialization Test Leader'),
('en_US','LOC_SPC_BLANK_LEADER_DESCRIPTION','Uses the appearance and biography of Teddy Roosevelt (Bull Moose). America’s and Roosevelt’s unique abilities, units, and buildings are disabled.'),
('en_US','LOC_SPC_ABILITY_NAME','City Specialization'),
('en_US','LOC_SPC_ABILITY_DESCRIPTION','Cities can specialize in Research, Culture, Commerce, or Industry. Establish institutions, train specialists, and share specialization networks through domestic Trade Routes.'),
('zh_Hans_CN','LOC_PEDIA_LEADERS_PAGE_LEADER_SPC_T_ROOSEVELT_TITLE','罗斯福（进步党·专业测试）'),
('zh_Hans_CN','LOC_PEDIA_LEADERS_PAGE_LEADER_SPC_T_ROOSEVELT_CHAPTER_CAPSULE_BODY','罗斯福（进步党）的城市专业化测试版本。'),
('zh_Hans_CN','LOC_PEDIA_LEADERS_PAGE_LEADER_SPC_T_ROOSEVELT_CHAPTER_DETAILED_BODY','此测试领袖的城市可发展科研、文化、商业或工业专业，建立专业机构，并通过国内贸易路线共享专业网络。此领袖没有美国或罗斯福的特色能力、特色单位和特色建筑。'),
('zh_Hans_CN','LOC_PEDIA_CIVILIZATIONS_PAGE_CIVILIZATION_SPC_AMERICA_TITLE','美国（专业测试）'),
('en_US','LOC_PEDIA_LEADERS_PAGE_LEADER_SPC_T_ROOSEVELT_TITLE','Teddy Roosevelt (Bull Moose, Specialization Test)'),
('en_US','LOC_PEDIA_LEADERS_PAGE_LEADER_SPC_T_ROOSEVELT_CHAPTER_CAPSULE_BODY','A city specialization test version of Teddy Roosevelt (Bull Moose).'),
('en_US','LOC_PEDIA_LEADERS_PAGE_LEADER_SPC_T_ROOSEVELT_CHAPTER_DETAILED_BODY','Cities under this test leader can specialize in Research, Culture, Commerce, or Industry, establish institutions, and share specialization networks through domestic Trade Routes. This leader has none of America’s or Roosevelt’s unique abilities, units, or buildings.'),
('en_US','LOC_PEDIA_CIVILIZATIONS_PAGE_CIVILIZATION_SPC_AMERICA_TITLE','America (Specialization Test)');

-- Use each installed language's historical biography in the corresponding locale.
-- Native strategy text remains with the original leader and civilization.
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text)
SELECT Language,REPLACE(Tag,'LEADER_T_ROOSEVELT','LEADER_SPC_T_ROOSEVELT'),Text
FROM LocalizedText
WHERE Language IN ('en_US','zh_Hans_CN')
 AND Tag GLOB 'LOC_PEDIA_LEADERS_PAGE_LEADER_T_ROOSEVELT_CHAPTER_HISTORY_*';
INSERT OR REPLACE INTO LocalizedText(Language,Tag,Text)
SELECT Language,REPLACE(Tag,'CIVILIZATION_AMERICA','CIVILIZATION_SPC_AMERICA'),Text
FROM LocalizedText
WHERE Language IN ('en_US','zh_Hans_CN')
 AND Tag GLOB 'LOC_PEDIA_CIVILIZATIONS_PAGE_CIVILIZATION_AMERICA_CHAPTER_HISTORY_*';
