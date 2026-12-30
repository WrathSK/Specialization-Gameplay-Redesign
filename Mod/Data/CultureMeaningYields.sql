-- Integer city additions for the confirmed works in each city. Existing Great Work effects
-- and the legacy carriers retain their own definitions and ownership.
CREATE TEMP TABLE SPC_MeaningParts (
  Carrier TEXT PRIMARY KEY, YieldType TEXT NOT NULL, Amount INTEGER NOT NULL
);
WITH RECURSIVE
  Widths(Y, N) AS (VALUES ('SCIENCE',16),('PRODUCTION',17),('GOLD',19),
                           ('FOOD',16),('FAITH',16),('CULTURE',17)),
  Bits(Bit,Amount) AS (SELECT 0,1 UNION ALL SELECT Bit+1,Amount*2 FROM Bits WHERE Bit<18)
INSERT INTO SPC_MeaningParts
  SELECT 'BUILDING_SPC_MEANING_CITY_'||Y||'_'||Bit,'YIELD_'||Y,Amount
  FROM Widths CROSS JOIN Bits WHERE Bit<N;
INSERT INTO Types(Type,Kind) SELECT Carrier,'KIND_BUILDING' FROM SPC_MeaningParts;
INSERT INTO Buildings(BuildingType,Name,Cost,PrereqDistrict,InternalOnly,CitizenSlots,Housing)
  SELECT Carrier,'LOC_SPC_CULTURE_MEANING_AUTO',1,'DISTRICT_CITY_CENTER',1,0,0 FROM SPC_MeaningParts;
INSERT INTO Modifiers(ModifierId,ModifierType)
  SELECT Carrier,'MODIFIER_SINGLE_CITY_ADJUST_YIELD_CHANGE' FROM SPC_MeaningParts;
INSERT INTO ModifierArguments(ModifierId,Name,Value)
  SELECT Carrier,'YieldType',YieldType FROM SPC_MeaningParts;
INSERT INTO ModifierArguments(ModifierId,Name,Value)
  SELECT Carrier,'Amount',Amount FROM SPC_MeaningParts;
INSERT INTO BuildingModifiers(BuildingType,ModifierId)
  SELECT Carrier,Carrier FROM SPC_MeaningParts;
DROP TABLE SPC_MeaningParts;
