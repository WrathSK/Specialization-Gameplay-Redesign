-- One production service table per Gameplay or UI context.
-- The native accessors and write fences share this table with EffectiveFacts.
SPCP0 = {}
local P = SPCP0
P.VERSION = "P0-B-626.654"
-- B626 development trial. Both contexts select the same protocol and writer
-- at composition time. Never switch projections on a read or write failure.
P.MeaningByWork = true
P.Families = {DISTRICT_CAMPUS="RESEARCH", DISTRICT_THEATER="CULTURE",
  DISTRICT_INDUSTRIAL_ZONE="INDUSTRY", DISTRICT_COMMERCIAL_HUB="COMMERCE"}
P.Specs = {{id=250,cost=390,charge=260},{cost=630,charge=420},{cost=1125,charge=750},
  {cost=1500,charge=1000},{cost=2040,charge=1360}}
-- D0012: shared denomination catalog; floor speed-scaled Crew Production for display and execution.
function P.CrewBase(kind)
 for _,s in ipairs(P.Specs) do if kind=='UNIT_SPC_CREW_'..(s.id or s.charge) then return s.charge end end
end
function P.CrewAmount(kind)
 local base=P.CrewBase(kind);assert(base,'CREW_TYPE_UNKNOWN')
 local speed=GameInfo.GameSpeeds[GameConfiguration.GetGameSpeedType()]
 local n=speed and speed.CostMultiplier
 assert(type(n)=='number' and n>0 and n<math.huge,'GAME_SPEED_UNKNOWN')
 return math.floor(base*n/100)
end
P.Discounts = {10,20,30,40}

-- Do not traverse engine tables, invoke __tostring, or print unbounded values.
function P.Scalar(value)
  local kind=type(value)
  if kind=="string" then return value:sub(1,512) end
  if kind=="nil" or kind=="boolean" or kind=="number" then return tostring(value) end
  return "<"..kind..":not-inspected>"
end

-- Player.IsHuman is available in Gameplay and UI; configuration methods differ by context.
-- IDs identify players, not human status: never infer eligibility from playerID == 0.
function P.IsTestPlayer(playerID)
  local config=PlayerConfigurations and PlayerConfigurations[playerID]
  local ok,civ=P.Call(config,"GetCivilizationTypeName")
  local leaderOK,leader=P.Call(config,"GetLeaderTypeName")
  if not ok or not leaderOK then return false,"玩家配置暂不可读","UNKNOWN" end
  -- B263: exact identity pairs; legacy pair remains valid for preserved saves.
  local matched=(civ=="CIVILIZATION_SPC_AMERICA" and leader=="LEADER_SPC_T_ROOSEVELT")
    or (civ=="CIVILIZATION_SPC_TEST" and leader=="LEADER_SPC_TEST")
  if not matched then
    local known=type(civ)=="string" and #civ>0 and type(leader)=="string" and #leader>0
    return false,"非测试文明或领袖",known and "INELIGIBLE" or "UNKNOWN"
  end
  local humanOK,human=P.Call(Players and Players[playerID],"IsHuman")
  if not humanOK or type(human)~="boolean" then return false,"玩家人类身份暂不可读（Player.IsHuman）","UNKNOWN" end
  if not human then return false,"AI玩家未启用","INELIGIBLE" end
  local modeOK,multi=pcall(function() return GameConfiguration.IsAnyMultiplayer() end)
  if not modeOK or type(multi)~="boolean" then return false,"单人模式暂不可读（IsAnyMultiplayer）","UNKNOWN" end
  if multi then return false,"多人模式未支持","INELIGIBLE" end
  return true,nil,"ELIGIBLE"
end

function P.Field(object, key)
  if object == nil then return nil end
  local ok, value = pcall(function() return object[key] end)
  if ok then return value end
end
function P.Call(object, method, ...)
  local f = P.Field(object, method)
  if type(f) ~= "function" then return false, "ABSENT" end
  return pcall(f, object, ...)
end
function P.Rows(name)
  local info = P.Field(GameInfo, name)
  if info == nil then return nil, "TABLE_ABSENT" end
  local rows = {}
  local ok, err = pcall(function() for row in info() do rows[#rows+1] = row end end)
  if not ok then return nil, tostring(err) end
  return rows
end
function P.Info(name, key) return P.Field(P.Field(GameInfo, name), key) end

function P.Family(districtType)
  -- Direct families already won before replacement traversal; avoid allocating
  -- the replacement table for that common, fully determined result.
  if districtType and P.Families[districtType] then return P.Families[districtType] end
  local seen = {}
  local replacements = P.Rows("DistrictReplaces") or {}
  while districtType and not seen[districtType] do
    if P.Families[districtType] then return P.Families[districtType] end
    seen[districtType] = true
    local nextType
    for _,r in ipairs(replacements) do
      if r.CivUniqueDistrictType == districtType then nextType=r.ReplacesDistrictType; break end
    end
    districtType = nextType
  end
end

function P.HasBuilding(object,id) P.Count('building_check');return object:HasBuilding(id) end
-- Native mutations can reenter or apply and then throw. Both boundaries invalidate read windows.
local function factWrite(carrier,fn,...)
 local service=P.FactReadService;local ticket=service and service.BeginWrite('NATIVE_MUTATION',carrier)
 local function pack(...)return {n=select('#',...),...}end
 local result=pack(pcall(fn,...))
 if ticket then service.EndWrite(ticket)end
 if not result[1]then error(result[2],0)end
 ExposedMembers.SPC_RuntimeUIRevision=(ExposedMembers.SPC_RuntimeUIRevision or 0)+1
 return unpack(result,2,result.n)
end
local function carrierScope(id,witness)
 if not witness or witness.index~=id then return end
 local row=P.Info('Buildings',id)
 if row and row.Index==id and (row.InternalOnly==true or row.InternalOnly==1)
  and type(row.BuildingType)=='string' and row.BuildingType:match('^BUILDING_SPC_')then return witness end
end
function P.CreateBuilding(object,id,witness)
 P.Count('building_create');return factWrite(carrierScope(id,witness),object.CreateBuilding,object,id)
end
function P.RemoveBuilding(object,id,witness)
 P.Count('building_remove');return factWrite(carrierScope(id,witness),object.RemoveBuilding,object,id)
end
function P.SetProperty(object,key,value)
 P.Count('property_write');return factWrite(nil,object.SetProperty,object,key,value)
end

-- A live non-trader is a reliable negative. Missing/removed/unknown unit is not.
function P.RouteUnitRelevant(pid,id,acceptedTraders)
 if type(pid)~='number' or type(id)~='number' then return true end
 -- Removed units cannot be classified from FindID. A complete accepted snapshot,
 -- including the empty set, is routing evidence only; it grants no route facts.
 -- Use only for removal, since a newly starting trader may not be in that set.
 if type(acceptedTraders)=='table' then return acceptedTraders[id]~=nil end
 local player=Players and Players[pid]
 if not player then return true end
 local ok,u=pcall(function() return player:GetUnits():FindID(id) end)
 if not ok or not u then return true end
 local good,info=pcall(function() return P.Info('Units',u:GetType()) end)
 if not good or not info or info.MakeTradeRoute==nil then return true end
 return info.MakeTradeRoute==true or info.MakeTradeRoute==1
end

-- Attach once per Lua context. Protect only the optional scalar notification,
-- never the native read, write, or consumer that follows it.
local function noObservation()end
local function tap(fn)
 if not fn then return noObservation end
 return function(key,value)pcall(fn,key,value)end
end
P.Count,P.Observe=noObservation,noObservation
pcall(function()
 include('PerformanceCounters')
 local m=SPCPerformance
 if m then P.Count,P.Observe=tap(m.Count),tap(m.Observe) end
end)
