-- P0-A shared read-only fact owner. Lazy scoped refresh; no effect/persistence writes.
SPCDistrictCompleteness={}
local M=SPCDistrictCompleteness
local DEPTH_CAP=10
local TIER_WEIGHT={[0]=0,1,2,3,4,5}
local function clone(v)
 if type(v)~='table' then return v end
 local t={};for k,x in pairs(v) do t[k]=clone(x) end;return t
end
local function same(a,b)
 if type(a)~=type(b) then return false end
 if type(a)~='table' then return a==b end
 for k,v in pairs(a) do if not same(v,b[k]) then return false end end
 for k in pairs(b) do if a[k]==nil then return false end end
 return true
end
local function bool(v,code) assert(type(v)=='boolean',code);return v end
-- Pure calculation consumes a complete native sample and reviewed catalog only.
-- The capture below already checked every boolean and only visits catalogue
-- buildings, so a missing entry here is a bug, not an unreviewed building.
function M.Calculate(catalog,raw,detail)
 detail=detail~=false
 local out={districts={},domains={},catalogRevision=catalog.revision}
 if detail then out.excluded={} end
 local seen={}
 table.sort(raw.districts,function(a,b) return a.id<b.id end)
 for _,d in ipairs(raw.districts) do
  assert(not seen[d.id],'DC_DUPLICATE_DISTRICT');seen[d.id]=true
  local domain=catalog.Domain(d.type)
  local r={id=d.id,type=d.type,plot=d.plot,domain=domain,baseDistrict=catalog.District and catalog.District(d.type) or domain,complete=d.complete,pillaged=d.pillaged,buildings={},uncapped=0}
  for _,b in ipairs(d.buildings) do
   local c=assert(catalog.buildings[b.index],'DC_CATALOG_ENTRY_MISSING')
   local v={type=c.type,name=detail and c.name or nil,tier=c.tier,tierSource=detail and c.tierSource or nil,ordinary=c.ordinary==true,
    complete=b.complete,pillaged=b.pillaged,contribution=0,reason=c.reason,
    ordinaryReason=c.ordinaryReason,ordinaryDistrict=c.ordinaryDistrict,depthEligible=c.depthEligible~=false}
   if not b.complete then v.reason='UNDER_CONSTRUCTION'
   elseif not c.ordinary or c.depthEligible==false then -- preserve classification
   elseif not domain then v.reason='DOMAIN_UNMAPPED'
   elseif not d.complete then v.reason='DISTRICT_UNFINISHED'
   elseif d.pillaged then v.reason='DISTRICT_PILLAGED'
   elseif b.pillaged then v.reason='BUILDING_PILLAGED'
   elseif c.domain~=domain then
    v.reason='BUILDING_LOCATION_DOMAIN_CONFLICT';r.depthError=v.reason
   elseif c.tier==nil or TIER_WEIGHT[c.tier]==nil then
    v.reason=c.tier==nil and (c.reason or 'TIER_INPUT_MISSING')or 'TIER_WEIGHT_UNSUPPORTED'
    r.depthError=v.reason
   else
    v.contribution=TIER_WEIGHT[c.tier];v.reason=c.tier==0 and 'ORDINARY_TIER_ZERO' or 'INCLUDED'
   end
   r.uncapped=r.uncapped+v.contribution;r.buildings[#r.buildings+1]=v
  end
  table.sort(r.buildings,function(a,b) return a.type<b.type end)
  if not r.depthError then r.value=math.min(DEPTH_CAP,r.uncapped)end
  out.districts[#out.districts+1]=r
  if domain and d.complete and not d.pillaged then
   local previous=out.domains[domain]
   -- The maximum is unknown if any eligible district is incomplete as evidence.
   -- Keep other domains available, and retain the smallest district ID on ties.
   if not previous or (not previous.depthError and (r.depthError or r.value>previous.value))then
    out.domains[domain]={value=r.value,districtID=r.id,depthError=r.depthError}
   end
  end
 end
 if detail then
  -- These small native observations belong to the same confirmed capture;
  -- names/reasons/excluded display rows are materialized only on explicit Read.
  for _,b in ipairs(raw.observations or {}) do
   local entry=assert(catalog.buildings[b.index],'DC_CATALOG_ENTRY_MISSING')
   out.excluded[#out.excluded+1]={type=entry.type,reason=entry.reason or 'UNREVIEWED_BUILDING',
    contribution=0,pillaged=b.pillaged,plot=b.plot}
  end
  if raw.queued then
   out.excluded[#out.excluded+1]={type=raw.queued,reason='UNDER_CONSTRUCTION',contribution=0,pillaged=false}
  end
 end
 return out
end
function M.Start(P,shared)
 local cache,reports,catalog,buildingOrder={},{},nil,nil
 local businessCount,reportCount=0,0
 local clock,revision,epoch=0,0,1
 local inFlight={}
 local BUSINESS_LIMIT,REPORT_LIMIT,CAPTURE_LIMIT=2048,8,8
 local data={};shared.DistrictCompleteness=data
 function data.RegisterConsumer(name,fn)
  assert(shared.FactChanges,'DC_FACT_REGISTRY_UNAVAILABLE')
  return shared.FactChanges.RegisterConsumer('DC_'..name,fn,{kinds={'D'}})
 end
 local function count(n) P.Count('dc_'..n) end
 local function key(pid,cid) return tostring(pid)..':'..tostring(cid) end
 local function ref(pid,c,token)
  assert(c:GetOwner()==pid,'DC_OWNER_CHANGED')
  return {owner=pid,id=c:GetID(),x=c:GetX(),y=c:GetY(),token=token}
 end
 local function failure(err)
  local ok,message=pcall(tostring,err)
  return ok and message:sub(1,180)or 'DC_CAPTURE_FAILED'
 end
 local function queuedBuilding(c,buildings,seen)
  local current=c:GetBuildQueue():CurrentlyBuilding();local row=P.Info('Buildings',current)
  if row and not seen[row.Index]and not buildings:HasBuilding(row.Index)then return row.BuildingType end
 end
 local function capture(pid,c)
  count('capture')
  if not catalog then
   -- Reuse the already-reviewed static definitions; native city presence is
   -- still read each capture. Never omit non-ordinary diagnostic exclusions.
   local nextCatalog=SPCOrdinaryBuildingCatalog.Read(P);local order={}
   for index,entry in pairs(nextCatalog.buildings) do
    if type(index)=='number' then order[#order+1]=entry end
   end
   table.sort(order,function(a,b)return a.index<b.index end)
   catalog=nextCatalog;buildingOrder=order
  end
  -- A load can retire these definitions during a native getter. Finish
  -- against the captured pair. The epoch fence rejects the retired sample.
  local definitions,order=catalog,buildingOrder
  local buildings=c:GetBuildings();local districts=c:GetDistricts()
  local raw={districts={}};local seen={};local byPlot={}
  -- Use indexed Gameplay CityDistricts and Gameplay building locations, not UI enumeration.
  local n=districts:GetNumDistricts()
  assert(type(n)=='number' and n>=0 and n%1==0,'DC_DISTRICT_COUNT_UNAVAILABLE')
  for i=0,n-1 do
   local d=assert(districts:GetDistrictByIndex(i),'DC_DISTRICT_ENTRY_UNAVAILABLE')
   P.Count('district_scan')
   local plot=assert(Map.GetPlot(d:GetX(),d:GetY()),'DC_PLOT_UNAVAILABLE')
   local row=assert(P.Info('Districts',d:GetType()),'DC_DISTRICT_TYPE_UNKNOWN')
   local rec={id=d:GetID(),type=row.DistrictType,plot=plot:GetIndex(),
    complete=bool(d:IsComplete(),'DC_COMPLETION_UNKNOWN'),pillaged=bool(d:IsPillaged(),'DC_DISTRICT_PILLAGE_UNKNOWN'),buildings={}}
   assert(not byPlot[rec.plot],'DC_DUPLICATE_DISTRICT_LOCATION')
   byPlot[rec.plot]=rec;raw.districts[#raw.districts+1]=rec
  end
  -- One cached definition pass for this selected city, not one pass per district/player.
  -- Retain even non-ordinary checks: failures are still availability evidence.
  for _,entry in ipairs(order) do
   local index=entry.index;P.Count('building_check')
   if bool(buildings:HasBuilding(index),'DC_BUILDING_COMPLETION_UNKNOWN') then
    seen[index]=true
    local location=buildings:GetBuildingLocation(index)
    local located=type(location)=='number' and location>=0
    assert(located or not entry.ordinary,'DC_BUILDING_LOCATION_UNAVAILABLE')
    local pillaged=bool(buildings:IsPillaged(index),'DC_BUILDING_PILLAGE_UNKNOWN')
    local rec=located and byPlot[location]
    if rec then
     rec.buildings[#rec.buildings+1]={index=index,complete=true,pillaged=pillaged}
    else
     -- Wonders/internal objects can live off district plots. Never drop a known
     -- ordinary building silently: that would publish an incomplete D as zero.
     assert(not entry.ordinary,'DC_ORDINARY_LOCATION_UNRESOLVED')
     raw.observations=raw.observations or {}
     raw.observations[#raw.observations+1]={index=index,pillaged=pillaged,plot=location}
    end
   end
  end
  -- Keep queue evidence with the raw report. Its availability cannot hold
  -- the compact facts about completed buildings.
  local ok,queued=pcall(queuedBuilding,c,buildings,seen)
  if ok then raw.queued=queued else raw.queueError=failure(queued)end
  assert(c:GetOwner()==pid,'DC_OWNER_CHANGED_DURING_READ')
  return M.Calculate(definitions,raw,false),raw
 end
 local function valid(v)return type(v)=='number' and v>=0 and v<2147483648 and v%1==0 end
 local function markScope(pid,cid)
  local marked={}
  local function mark(e)
   if not e or marked[e]then return end
   marked[e]=true;e.invalidation=(e.invalidation or 0)+1
   if not e.dirty and not e.report then count('dirty')end
   e.dirty=true
  end
  local function invalidate(entries)
   if pid~=nil and cid~=nil then mark(entries[key(pid,cid)])
   else for _,e in pairs(entries)do if pid==nil or e.ref.owner==pid then mark(e)end end end
  end
  invalidate(cache);invalidate(reports)
  -- Uncached overflow reads still need the same synchronous invalidation proof.
  for _,e in ipairs(inFlight)do
   if (pid==nil or e.ref.owner==pid)and(cid==nil or e.ref.id==cid)then mark(e)end
  end
 end
 function data.FenceCarrierWrite(pid,cid)
  assert(valid(pid)and valid(cid),'DC_CARRIER_WRITE_SCOPE_UNKNOWN')
  markScope(pid,cid) -- a physical carrier changed, not a new ordinary-D notification
 end
 function data.MarkDirty(pid,cid,cause,transfer,eventName)
  if not valid(pid)then pid=nil;cid=nil elseif not valid(cid)then cid=nil end
  if pid~=nil and not P.IsTestPlayer(pid)then return end
  local changes,kinds=shared.FactChanges,{'D'}
  if changes then changes.InvalidateCommitted(pid,cid,kinds)end
  markScope(pid,cid)
  if changes then changes.Emit({owner=pid,cityID=cid,kinds=kinds,cause=cause or 'DISTRICT_FACTS_DIRTY',transfer=transfer,
   districtEvent=pid==nil and eventName or nil})end
 end
 local function forget(k)
  if cache[k]then cache[k]=nil;businessCount=businessCount-1 end
  if reports[k]then reports[k]=nil;reportCount=reportCount-1 end
 end
 local function retainReport(k,row)
  clock=clock+1
  if not reports[k]then reportCount=reportCount+1 end
  row.report=true;row.used=clock;reports[k]=row
  if reportCount>REPORT_LIMIT then
   local oldest,oldKey
   for rk,row in pairs(reports)do
    if rk~=k and(not oldest or row.used<oldest)then oldest=row.used;oldKey=rk end
   end
   reports[oldKey]=nil;reportCount=reportCount-1
  end
 end
 local function writeVersion(pid,cid)
  local facts=shared.EffectiveFacts -- not a declared dependency: absence is real
  if facts then return facts.DistrictWriteVersion(pid,cid)end
  return nil,nil,false
 end
 local function response(current,e,err,value)
  return {schema=1,epoch=epoch,reference=clone(current),validity=e and e.value and 'VERIFIED'or 'UNKNOWN',
   availability=err and 'TEMPORARILY_UNAVAILABLE'or 'READY',error=err,
   revision=e and e.revision,value=value and clone(value)or nil}
 end
 local function due(e,turn,version)return e.dirty or e.turn~=turn or e.writeVersion~=version end
 local function read(pid,c,token,report)
  count('read');assert(P.IsTestPlayer(pid),'DC_OWNER_NOT_ENABLED')
  local current=ref(pid,c,token);local k=key(pid,current.id);local turn=Game.GetCurrentGameTurn()
  local detail=report=='DETAIL'
  for _,active in ipairs(inFlight)do
   -- A report may not block a production reader. A nested production
   -- capture supersedes any in-flight report for the same city.
   if (report or not active.report)and same(active.ref,current)then
    return response(current,active,'DC_CAPTURE_IN_PROGRESS',not detail and active.value)
   end
  end
  local business=cache[k]
  if business and not same(business.ref,current)then business=nil end
  local currentWrite,barrier,writing=writeVersion(pid,current.id)
  if writing then return response(current,business,'DC_WRITE_IN_PROGRESS',not detail and business and business.value)end
  -- A warm summary needs no raw observation. A failed business capture
  -- continues to hold until its own cause, even if the user opens a report.
  local published=report and business and not due(business,turn,currentWrite)and business or nil
  if published and (not detail or published.error)then
   count('hit');return response(current,published,published.error,not detail and published.value)
  end
  local entries=report and reports or cache
  local e=business
  if report then
   e=reports[k]
   if e and not same(e.ref,current)then e=nil end
  end
  if not e then
   e={ref=current,dirty=true}
   if report then
    retainReport(k,e)
   else
    if cache[k]then forget(k)end
    -- Overflow stays readable without evicting the supported business set.
    if businessCount<BUSINESS_LIMIT then cache[k]=e;businessCount=businessCount+1 end
   end
  end
  if due(e,turn,currentWrite)then
   local retained=entries[k]==e
   e.dirty=false;e.turn=turn;local ticket=e.invalidation or 0
   local readEpoch=epoch;local before=currentWrite
   e.writeVersion=before
   if #inFlight<CAPTURE_LIMIT then
    inFlight[#inFlight+1]=e
    local ok,value,raw=pcall(capture,pid,c)
    local refOK,finalRef=pcall(ref,pid,c,token)
    local versionOK,after,endBarrier,endWriting=pcall(writeVersion,pid,current.id)
    inFlight[#inFlight]=nil
    local unchanged=ticket==(e.invalidation or 0)and readEpoch==epoch and(not retained or entries[k]==e)
    local stableWrite=versionOK and not endWriting and before==after and barrier==endBarrier
    if versionOK then e.writeVersion=after end
    if ok and refOK and stableWrite and same(current,finalRef)and unchanged then
     if report then
      -- Only matching published facts can lend a revision to a report.
      e.revision=published and same(published.value,value)and published.revision or nil
      e.raw=raw;e.detail=nil
     else
      if not e.value or not same(e.value,value)then revision=revision+1;e.revision=revision;count('publish')end
      retainReport(k,{ref=current,turn=turn,writeVersion=after,value=value,revision=e.revision,raw=raw})
     end
     e.value=value;e.error=nil
    else
     if not ok then e.error=failure(value)
     elseif not unchanged then e.error='DC_CHANGED_DURING_CAPTURE'
     elseif not stableWrite then e.error='DC_WRITE_DURING_CAPTURE'
     else e.error='DC_REFERENCE_CHANGED'end
     count('failure')
    end
   else e.error='DC_CAPTURE_REENTRY_LIMIT';count('failure')end
  else count('hit')end
  if report then clock=clock+1;e.used=clock end
  if not detail then return response(current,e,e.error,e.value)end
  if e.error or e.raw.queueError then return response(current,e,e.error or e.raw.queueError)end
  if not e.detail then e.detail=M.Calculate(catalog,e.raw)end
  return response(current,e,nil,e.detail)
 end
 function data.ReadFacts(pid,c,token)return read(pid,c,token)end
 function data.ReadSummary(pid,c,token)return read(pid,c,token,'SUMMARY')end
 function data.Read(pid,c,token)return read(pid,c,token,'DETAIL')end
 function data.CacheSize()return reportCount end -- compatibility: raw/detail LRU remains eight
 function data.BusinessCacheSize()return businessCount end
 local function hook(source,name,fn)
  local event=P.Field(source,name);if event and event.Add then event.Add(fn) end
 end
 -- Verified player/district/city forms; one normalized scope drives cache and consumers.
 local function nativeDirty(name,pid,cid)
  data.MarkDirty(pid,cid,nil,nil,name)
 end
 local function dirtyTransfer(t)
  -- Both sides carry the original detached routing hint. A foreign destination
  -- is still meaningful to the supported former owner's cleanup candidates.
  local ok,why=pcall(data.MarkDirty,t.owner,t.city,'NATIVE_CITY_TRANSFERRED',t)
  local good,err=pcall(data.MarkDirty,t.oldOwner,nil,'NATIVE_CITY_TRANSFERRED',t)
  if not ok or not good then
   local safe,text=pcall(tostring,not ok and why or err)
   data.transferError=safe and text:sub(1,180) or 'DISTRICT_TRANSFER_MARK_FAILED'
  end
 end
 for _,name in ipairs({'DistrictAddedToMap','DistrictBuildProgressChanged','DistrictPillaged','DistrictRemovedFromMap'})do
  hook(Events,name,function(pid,did,cid)nativeDirty(name,pid,cid)end)
 end
 hook(Events,'CityRemovedFromMap',function(pid,cid)
  if valid(pid)and valid(cid)and P.IsTestPlayer(pid)then forget(key(pid,cid))end
  nativeDirty('CityRemovedFromMap',pid,cid)
 end)
 hook(Events,'CityTransfered',function(owner,cid,oldOwner)
  if valid(owner) and valid(cid) and valid(oldOwner)then dirtyTransfer({owner=owner,city=cid,oldOwner=oldOwner})
  else nativeDirty('CityTransfered')end
 end)
 local function internal(index)
  local ok,row=pcall(P.Info,'Buildings',index)
  return ok and row and type(row.BuildingType)=='string' and row.BuildingType:match('^BUILDING_SPC_')~=nil
 end
 for _,name in ipairs({'BuildingConstructed','BuildingPillageStateChanged'})do
  hook(GameEvents,name,function(pid,cid,index)if not internal(index)then nativeDirty(name,pid,cid)end end)
 end
 hook(GameEvents,'CityBuilt',function(pid,cid)nativeDirty('CityBuilt',pid,cid)end)
 hook(GameEvents,'OnDistrictConstructed',function(pid)nativeDirty('OnDistrictConstructed',pid)end) -- type/x/y are not cityID
 hook(GameEvents,'OnPillage',function(actor,unit,improvement,building,district,plotId)
  -- This action can carry both building and district metadata; do not infer
  -- an unchanged district from an internal building field.
  local ok,owner=pcall(function()return Map.GetPlotByIndex(plotId):GetOwner()end)
  nativeDirty('OnPillage',ok and owner or nil) -- actor may be a foreign raider
 end)
 hook(Events,'LoadScreenClose',function()cache={};reports={};businessCount=0;reportCount=0;catalog=nil;buildingOrder=nil;epoch=epoch+1 end)
 for _,name in ipairs({'BuildingAddedToMap','BuildingRemovedFromMap'}) do
  hook(Events,name,function(x,y,id,owner)
   if internal(id)then return end
   local ok,c=pcall(function()
    local d=CityManager and CityManager.GetDistrictAt and CityManager.GetDistrictAt(x,y)
    return d and d:GetCity() or CityManager and CityManager.GetCityAt and CityManager.GetCityAt(x,y)
   end)
   if ok and c then
    local good,pid,cid=pcall(function()return c:GetOwner(),c:GetID()end)
    if good and valid(pid) and valid(cid) and (not valid(owner) or owner==pid)then
     nativeDirty(name,pid,cid);return
    end
    -- Transfer/rebinding can resolve a different current city. The reliable
    -- event owner wins; its former city ID cannot be inferred from that city.
   end
   nativeDirty(name,owner) -- reliable owner or conservative UNKNOWN; never guess zero
  end)
 end
 -- Missed native events: next explicit read in a new turn reconciles once.
 if shared.CityProgressionStore then shared.CityProgressionStore.RegisterReturn('DistrictCompleteness',function(pid,c)
  -- Store confirmed a return. The old ID may differ; only the same physical
  -- location under the original owner identifies stale compact cache entries.
  if c then
   local ok,x,y=pcall(function()return c:GetX(),c:GetY()end)
   if ok then
    local stale={};for k,e in pairs(cache)do if e.ref.owner==pid and e.ref.x==x and e.ref.y==y then stale[#stale+1]=k end end
    for _,k in ipairs(stale)do forget(k)end
    for k,e in pairs(reports)do
     if e.ref.owner==pid and e.ref.x==x and e.ref.y==y then reports[k]=nil;reportCount=reportCount-1 end
    end
   end
  end
  data.MarkDirty(pid,c and c:GetID()or nil)
 end)end

end
M.Clone=clone
