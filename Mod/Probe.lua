-- Optional manual probes and diagnostic sinks. No production registration or writes.
SPCProbe={}
local M=SPCProbe
local P=SPCP0
M.WorkTypes = {GREATWORKOBJECT_WRITING=true, GREATWORKOBJECT_MUSIC=true,
  GREATWORKOBJECT_LANDSCAPE=true, GREATWORKOBJECT_PORTRAIT=true,
  GREATWORKOBJECT_RELIGIOUS=true, GREATWORKOBJECT_SCULPTURE=true,
  GREATWORKOBJECT_ARTIFACT=true}

function M.Summary(playerID,cityID)
  local out={}
  if not P.IsTestPlayer(playerID) then return "OUTSIDE_TEST_CIV" end
  local city=cityID and Players[playerID]:GetCities():FindID(cityID)
  if not city then return "Select an owned test-civilization city for compact comparison." end
  local function val(object,method,...)
    local ok,v=P.Call(object,method,...)
    return ok and (v==nil and "nil" or v) or "API_UNAVAILABLE"
  end
  local cfg=PlayerConfigurations[playerID]
  out[#out+1]="City="..tostring(cityID).." "..city:GetName().." | "
    ..cfg:GetCivilizationTypeName().." / "..cfg:GetLeaderTypeName()
  out[#out+1]="Marker="..tostring(val(city,"GetProperty","SPC_P0_MARKER")).." | Spec(test)="..tostring(val(city,"GetProperty","SPC_P0_FIRST_SPEC"))
  out[#out+1]="Potential/Active=NOT_IMPLEMENTED (no invented levels)"
  local enumOK,err=pcall(function()
    for _,d in city:GetDistricts():Members() do
      local info=P.Info("Districts",d:GetType())
      local plot=Map.GetPlot(d:GetX(),d:GetY())
      out[#out+1]=(info and info.DistrictType or tostring(d:GetType())).." workers="..tostring(val(plot,"GetWorkerCount"))
    end
  end)
  if not enumOK then out[#out+1]="DISTRICTS UNKNOWN: "..tostring(err) end
  return table.concat(out,"\n")
end

function M.Encode(v, seen)
  if type(v) ~= "table" then return tostring(v) end
  seen = seen or {}
  if seen[v] then return "<cycle>" end
  seen[v] = true
  local keys, out = {}, {}
  for k in pairs(v) do keys[#keys+1] = k end
  table.sort(keys, function(a,b) return tostring(a)<tostring(b) end)
  for _,k in ipairs(keys) do out[#out+1] = tostring(k).."="..M.Encode(v[k],seen) end
  seen[v] = nil
  return "{"..table.concat(out,",").."}"
end

-- Base-input oracle only; no injection or prediction of native modifiers/overflow.
function M.CrewPreview(charge, cost, progress, kind)
  if kind~="DISTRICT" and kind~="BUILDING" and kind~="WONDER" then return nil,"INVALID_TARGET" end
  local values={charge,cost,progress}
  for i=1,3 do
    local v=values[i]
    if type(v)~="number" or v~=v or v==math.huge or v==-math.huge then return nil,"INVALID_VALUE" end
  end
  if charge<=0 or cost<=0 or progress<0 or progress>=cost then return nil,"NO_REMAINING" end
  local applied=math.min(charge,cost-progress)
  return {applied=applied,wasted=charge-applied,nextTarget=0}
end

function M.Snapshot(context, playerID, reason, cityID)
  if not P.IsTestPlayer(playerID) then return "OUTSIDE_TEST_CIV: capture refused",false end
  local lines = {}
  local unavailable, traversalErrors = 0, 0
  local turn = Game and Game.GetCurrentGameTurn and Game.GetCurrentGameTurn() or "?"
  local function log(key, value)
    lines[#lines+1] = "[SPC]["..P.VERSION.."]["..context.."][turn="..tostring(turn)
      .."][player="..tostring(playerID).."] "..key.." "..M.Encode(value)
  end
  local function read(key, object, method, ...)
    local ok,v = P.Call(object,method,...)
    if not ok then unavailable=unavailable+1 end
    log(key,{method=method,call=ok and "CALL_OK" or "UNAVAILABLE",value=v,semantics="USER_GAME_TEST_REQUIRED"})
    if ok then return v end
  end
  local function members(key, object, fn)
    local ok,err = pcall(function() for _,item in object:Members() do fn(item) end end)
    if not ok then traversalErrors=traversalErrors+1; log(key,{status="USER_GAME_TEST_REQUIRED",error=tostring(err)}) end
  end
  log("BEGIN",{reason=reason,status="USER_GAME_TEST_REQUIRED",context=context})
  local ok, err = pcall(function()
    local player = Players[playerID]
    assert(player,"PLAYER_ABSENT")
    local cities = read("CITIES",player,"GetCities")
    local capital=read("CAPITAL",cities,"GetCapitalCity")
    if capital then log("CAPITAL_ID",capital:GetID()) end
    local governors = read("GOVERNORS",player,"GetGovernors")
    read("NATIONAL_TITLES_NOT_LOCAL",governors,"GetGovernorPointsSpent")
    read("PLAYER_ERA",player,"GetEra")
    local yields = assert(P.Rows("Yields"))
    for _,tableName in ipairs({"District_CitizenGreatPersonPoints","Building_CitizenYieldChanges",
      "Building_YieldDistrictCopies","Boosts"}) do
      local rows,errorText=P.Rows(tableName)
      if not rows then log("DB_"..tableName,{error=errorText})
      else
        log("DB_COUNT_"..tableName,#rows)
        for _,r in ipairs(rows) do
          if tableName=="Building_YieldDistrictCopies" or P.Families[r.DistrictType] then
            log("DB_"..tableName,r)
          end
        end
      end
    end
    for _,r in ipairs(P.Rows("Districts") or {}) do
      log("DISTRICT_CLASSIFICATION",{type=r.DistrictType,RequiresPopulation=r.RequiresPopulation,
        InternalOnly=r.InternalOnly,CityCenter=r.CityCenter,family=P.Family(r.DistrictType),
        classification="USER_GAME_TEST_REQUIRED_DO_NOT_INFER_FROM_ONE_FLAG"})
    end
    members("CITY_ENUMERATION",cities,function(city)
      if cityID~=nil and city:GetID()~=cityID then return end
      local id=city:GetID()
      local key="CITY:"..tostring(id)
      log(key,{name=city:GetName(),x=city:GetX(),y=city:GetY()})
      read(key.." POPULATION",city,"GetPopulation")
      read(key.." MARKER",city,"GetProperty","SPC_P0_MARKER")
      read(key.." FIRST_COMPLETION",city,"GetProperty","SPC_P0_FIRST_SPEC")
      read(key.." HISTORY_ELIGIBLE",city,"GetProperty","SPC_P0_FIRST_ELIGIBLE")
      local gov=read(key.." GOVERNOR",city,"GetAssignedGovernor")
      if gov then
        read(key.." ESTABLISHED",gov,"IsEstablished")
        local govType=read(key.." GOVERNOR_TYPE",gov,"GetType")
        local govInfo=P.Info("Governors",govType)
        for _,r in ipairs(P.Rows("GovernorPromotionSets") or {}) do
          if govInfo and r.GovernorType==govInfo.GovernorType then
            local promotion=P.Info("GovernorPromotions",r.GovernorPromotion)
            if promotion then
              local has=read(key.." PROMOTION:"..r.GovernorPromotion,gov,"HasPromotion",promotion.Hash)
              log(key.." PROMOTION_METADATA",{type=r.GovernorPromotion,has=has,
                BaseAbility=promotion.BaseAbility,Level=promotion.Level,Column=promotion.Column})
            end
          end
        end
      end
      local districts=read(key.." DISTRICTS",city,"GetDistricts")
      members(key.." DISTRICT_ENUMERATION",districts,function(d)
        local info=P.Info("Districts",d:GetType())
        local dk=key.." DISTRICT:"..tostring(d:GetID())..":"..tostring(info and info.DistrictType)
        local plot=Map.GetPlot(d:GetX(),d:GetY())
        read(dk.." COMPLETE",d,"IsComplete")
        read(dk.." WORKERS",plot,"GetWorkerCount")
        read(dk.." PILLAGED",districts,"IsPillaged",d:GetType(),plot:GetIndex())
        for _,y in ipairs(yields) do
          read(dk.." BASE_CANDIDATE:"..y.YieldType,plot,"GetAdjacencyYield",playerID,id,d:GetType(),y.Index)
          read(dk.." ACTUAL_CANDIDATE:"..y.YieldType,d,"GetAdjacencyYield",y.Index)
        end
      end)
      local trade=read(key.." TRADE",city,"GetTrade")
      read(key.." OUTGOING_RAW",trade,"GetOutgoingRoutes")
      read(key.." INCOMING_CROSSCHECK_ONLY",trade,"GetIncomingRoutes")
      local queue=read(key.." BUILDQUEUE",city,"GetBuildQueue")
      local current=read(key.." CURRENT_TARGET",queue,"CurrentlyBuilding")
      if current then
        local building=P.Info("Buildings",current)
        local district=P.Info("Districts",current)
        local row=building or district
        if row then
          local kind=building and (building.IsWonder and "WONDER" or "BUILDING") or "DISTRICT"
          local stem=building and "Building" or "District"
          local cost=read(key.." TARGET_COST",queue,"Get"..stem.."Cost",row.Index)
          local progress=read(key.." TARGET_PROGRESS",queue,"Get"..stem.."Progress",row.Index)
          for _,spec in ipairs(P.Specs) do
            local preview,status=M.CrewPreview(spec.charge,cost,progress,kind)
            log(key.." CREW_DRY_RUN",{kind=kind,spec=spec,result=preview,error=status,status="BASE_INPUT_ONLY_NO_NATIVE_PREDICTION"})
          end
        else log(key.." CREW_TARGET","INVALID_OR_UNRESOLVED_NO_INJECTION") end
      end
      local buildings=read(key.." BUILDINGS",city,"GetBuildings")
      local locations={}
      local plotsOK,cityPlots=pcall(function() return Map.GetCityPlots():GetPurchasedPlots(city) end)
      if plotsOK and type(cityPlots)=="table" then
        for _,plotID in pairs(cityPlots) do
          local at=read(key.." BUILDINGS_AT:"..tostring(plotID),buildings,"GetBuildingsAtLocation",plotID)
          if type(at)=="table" then for _,buildingID in pairs(at) do locations[buildingID]=plotID end end
        end
      else
        unavailable=unavailable+1
        log(key.." BUILDING_LOCATIONS",{status="USER_GAME_TEST_REQUIRED",error=tostring(cityPlots)})
      end
      for _,b in ipairs(P.Rows("Buildings") or {}) do
        local hasOK,has=P.Call(buildings,"HasBuilding",b.Index)
        if not hasOK then log(key.." BUILDING_ENUM",{status="USER_GAME_TEST_REQUIRED",reason=has}); break end
        if has then
          log(key.." BUILDING_PRESENT",{type=b.BuildingType,district=b.PrereqDistrict,IsWonder=b.IsWonder})
          local location=locations[b.Index]
          log(key.." BUILDING_LOCATION:"..b.BuildingType,{plot=location,status=location and "OBSERVED" or "USER_GAME_TEST_REQUIRED"})
          local slots=read(key.." WORK_SLOTS:"..b.BuildingType,buildings,"GetNumGreatWorkSlots",b.Index)
          if type(slots)=="number" then
            for slot=0,slots-1 do
              local instance=read(key.." WORK_SLOT",buildings,"GetGreatWorkInSlot",b.Index,slot)
              if type(instance)=="number" and instance>=0 then
                local typeID=read(key.." WORK_TYPE",buildings,"GetGreatWorkTypeFromIndex",instance)
                local work=P.Info("GreatWorks",typeID)
                log(key.." WORK",{instance=instance,typeID=typeID,type=work and work.GreatWorkType,
                  objectType=work and work.GreatWorkObjectType,era=work and work.EraType,slot=slot,
                  building=b.BuildingType,plot=location,standardCulture=work and M.WorkTypes[work.GreatWorkObjectType]==true})
                if work then
                  for _,yr in ipairs(P.Rows("GreatWork_YieldChanges") or {}) do
                    if yr.GreatWorkType==work.GreatWorkType then log(key.." WORK_INTRINSIC",yr) end
                  end
                end
              end
            end
          end
        end
      end
    end)
  end)
  if not ok then log("SNAPSHOT_ERROR",tostring(err)) end
  local complete=ok and traversalErrors==0 and unavailable==0
  log("END",{complete=complete,unavailableCalls=unavailable,traversalErrors=traversalErrors,semantics="USER_GAME_TEST_REQUIRED"})
  return table.concat(lines,"\n"),complete
end

-- Selected-city role facts only. No history reconstruction, defaults or writes.
function M.CityRoleFacts(city)
  local facts={status="PARTIAL_ROLE_FACTS",sourceContext="GAMEPLAY_PROBE",
    specializationStatus="UNKNOWN_NO_PERSISTENT_WRITER",potentialStatus="UNKNOWN_NO_PERSISTENT_WRITER",
    activeStatus="UNKNOWN_SPECIALIZATION_AND_POTENTIAL",capitalStatus="UNKNOWN",centerStatus="UNKNOWN"}
  local ok,owner=P.Call(city,"GetOwner")
  if not ok or not P.IsTestPlayer(owner) then facts.status="REJECTED_PLAYER";return facts end
  local idOK,id=P.Call(city,"GetID")
  if not idOK or type(id)~="number" then facts.status="UNKNOWN_CITY";return facts end
  facts.owner=owner;facts.cityID=id;facts.cityKey=owner..":"..id
  facts.identityKind="OWNER_CITY_ID_SNAPSHOT_ONLY"
  local function prop(key)
    local success,value=P.Call(city,"GetProperty",key)
    if not success then return false,nil end
    return true,value
  end
  -- Legacy diagnostic value is not a validated persistent specialization ledger.
  local legacyOK,legacy=prop("SPC_P0_FIRST_SPEC")
  facts.legacySpecDiagnostic=legacyOK and P.Scalar(legacy) or "GETTER_ERROR"
  local okCities,cities=P.Call(Players[owner],"GetCities")
  local okCapital,capital=false,nil
  if okCities then okCapital,capital=P.Call(cities,"GetCapitalCity") end
  if okCapital and capital then
    local a,capitalID=P.Call(capital,"GetID");local b,capitalOwner=P.Call(capital,"GetOwner")
    if a and b and type(capitalID)=="number" and capitalOwner==owner then
      facts.capitalStatus=capitalID==id and "YES" or "NO"
      if capitalID==id then facts.centerStatus="YES_CAPITAL" end
      -- A noncapital may be Commerce; unknown specialization must not become NO.
    end
  end
  return facts
end

function M.Stage(line)print(line)end
local function insight(line)print('[SPC][B191][N1_INSIGHT] '..line)end

-- Only validated scalar keys leave the selected-city report. Sort this detached list.
function M.History(pid,cid,own,effective,keys)
 if not keys then insight('status=UNKNOWN');return end
 table.sort(keys)
 insight('status=KNOWN owner='..pid..' city='..cid..' historical='..#keys..' effective='..effective)
 for _,key in ipairs(keys)do
  local civ,category=key:match('^([^:]+):(.+)$')
  insight('civ='..civ..' category='..category..' effective='..tostring(civ~=own))
 end
end

function M.Tourism(pid,cid,percent)
 insight('kind=TOURISM owner='..pid..' city='..cid..' status='..(percent~=nil and 'KNOWN' or 'UNKNOWN')..' percent='..tostring(percent))
end

function M.Network(pid,cid,n,workers)
 insight('kind=NETWORK owner='..pid..' city='..cid..' civilizations='..n..' workers='..workers..' expected='..n*workers)
end

function M.NetworkWait(v)
 local key=' owner='..v.owner..' city='..v.city
 insight('kind=NETWORK_WAIT'..key..' layer='..v.networkLayer..' reason='..v.reason
  ..' phase='..v.phase..' errorClass='..v.errorClass..' errorFile='..v.errorFile
  ..' errorLine='..tostring(v.errorLine or 'NONE')..' ready='..tostring(v.ready)..' bridgeReady='..tostring(v.bridgeReady))
 insight('kind=NETWORK_INPUT'..key..' validity='..v.networkValidity..' availability='..v.networkAvailability
  ..' inputRevision='..v.networkInputRevision..' derivedFor='..v.networkDerivedFor
  ..' revalidation='..v.networkRevalidation..' error='..v.networkError)
end
