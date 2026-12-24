-- B579 (D0076 NET-007): one city amenity per network type received by switch.
-- One carrier per type, each with its own Modifier; presence is the cost.
CREATE TABLE SPC_NetworkReceptionCost(Kind TEXT PRIMARY KEY,BuildingType TEXT NOT NULL UNIQUE);
INSERT INTO SPC_NetworkReceptionCost VALUES
 ('RESEARCH','BUILDING_SPC_NETWORK_COST_RESEARCH'),
 ('CULTURE','BUILDING_SPC_NETWORK_COST_CULTURE'),
 ('INDUSTRY','BUILDING_SPC_NETWORK_COST_INDUSTRY');
INSERT INTO Types(Type,Kind) SELECT BuildingType,'KIND_BUILDING' FROM SPC_NetworkReceptionCost;
INSERT INTO Buildings(BuildingType,Name,Cost,PrereqDistrict,InternalOnly,CitizenSlots,Housing)
 SELECT BuildingType,'Network reception cost (internal)',1,'DISTRICT_CITY_CENTER',1,0,0 FROM SPC_NetworkReceptionCost;
INSERT INTO Modifiers(ModifierId,ModifierType) SELECT BuildingType,'MODIFIER_SINGLE_CITY_ADJUST_ENTERTAINMENT' FROM SPC_NetworkReceptionCost;
INSERT INTO ModifierArguments(ModifierId,Name,Value) SELECT BuildingType,'Amount',-1 FROM SPC_NetworkReceptionCost;
INSERT INTO BuildingModifiers(BuildingType,ModifierId) SELECT BuildingType,BuildingType FROM SPC_NetworkReceptionCost;

-- B579.607 experiment B only. Never attach the group A modifiers to these rows.
INSERT INTO Types(Type,Kind)
 SELECT 'BUILDING_SPC_AMENITY_TEST_' || Kind,'KIND_BUILDING' FROM SPC_NetworkReceptionCost;
INSERT INTO Buildings(BuildingType,Name,Cost,PrereqDistrict,InternalOnly,CitizenSlots,Housing,Entertainment)
 SELECT 'BUILDING_SPC_AMENITY_TEST_' || Kind,'Amenity B (test)',1,'DISTRICT_CITY_CENTER',1,0,0,-1
 FROM SPC_NetworkReceptionCost;
