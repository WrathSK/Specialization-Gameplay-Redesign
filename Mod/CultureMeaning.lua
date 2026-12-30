include('RuntimeWork')
include('CultureMeaningModel')
include('GreatWorkCatalog')
include('CurrentSpecializationFacts')
include('SafeCallbacks')
include('NetworkInput')
if not SPCLegacyCleanupCatalog then include('LegacyCleanupCatalog')end
-- B166: current derived projection only. No saved ACTIVE/yield authority.
SPCCultureMeaning={}
function SPCCultureMeaning.Start(P,shared)
 assert(not shared.CultureMeaningProbe,'ME_PROBE_CONFLICT')
 local M=SPCCultureMeaningModel
 local d={ready=false,busy=false,records={},errors={},changes=0};shared.CultureMeaning=d
 local trial
 if P.MeaningByWork then
  trial=M.WorkProjection()
  d.gallery={revision=0,cities={},domains=trial.domains}
 end
 local ownedIndex={}
 local health=SPCRuntimeWork.NativeHealth(P,shared,d,function(id)return ownedIndex[id]==true end,function(scope)d.MarkAudit(scope)end)
 local ids,coverage;local cleanupPending={};local owned,all={},{}
 local live=trial and trial.live or M.Owned
 for _,name in ipairs(M.Owned)do owned[name]=true;all[#all+1]=name end
 if trial then for _,name in ipairs(live)do owned[name]=true;all[#all+1]=name end end
 function d.IsOwnedCarrier(name)return owned[name]==true end
 local function key(pid,cid)return tostring(pid)..':'..tostring(cid) end
 -- The UI observes the very plan that was applied. No separate calculation or
 -- authority. A retained physical benefit is not a fresh placement receipt.
 local function publish(k,p)
  if not trial then return end
  local view=d.gallery
  local old=view.cities[k]
  if p and not p.hosts then p=nil end
  view.cities[k]=p
  if old==p then return end
  if old and p and old.reference==p.reference and old.epoch==p.epoch and old.layout==p.layout then
   local same=true
   for _,domain in ipairs(trial.domains)do
    local name=domain[1]
    if old.domains[name].each~=p.domains[name].each then same=false;break end
   end
   if same then return end
  end
  view.revision=view.revision+1
 end
 local function validate()
  if ids then return end
  local nextIDs,nextOwned={},{}
  for _,name in ipairs(all)do
   local row=assert(P.Info('Buildings',name),'ME_DEFINITIONS_MISSING')
   assert((row.InternalOnly==1 or row.InternalOnly==true) and row.PrereqDistrict==(M.CarrierDistrict[name] or 'DISTRICT_CITY_CENTER') and row.CitizenSlots==0 and row.Housing==0,'ME_CARRIER_INVALID')
   nextIDs[name]=row.Index;nextOwned[row.Index]=true
  end
  ids=nextIDs;ownedIndex=nextOwned
 end
 local function installed(c,name)
  local has=P.HasBuilding(c:GetBuildings(),ids[name]);assert(type(has)=='boolean','ME_CARRIER_UNKNOWN');return has
 end
 local retired={}
 local current={}
 if not trial then
  for _,yieldType in ipairs(M.ActiveWriteYields)do
   for _,part in pairs(M.FinalValues[yieldType])do current[part.name]=true end
  end
 end
 for _,name in ipairs(M.Owned)do if not current[name]then retired[#retired+1]=name end end
 local function project(c,want,expected,removeFrom)
  validate();d.writing=key(c:GetOwner(),c:GetID())
  local ok,why=pcall(function()
   local failure
   -- Same exact removal-before-add algorithm as the native-tested probe.
   for _,name in ipairs(removeFrom or live)do
    local good,err=pcall(function()
     local has=installed(c,name);local damaged=false
     if has and want[name]then
      damaged=c:GetBuildings():IsPillaged(ids[name]);assert(type(damaged)=='boolean','ME_CARRIER_HEALTH_UNKNOWN')
     end
     if has and (not want[name] or damaged)then
      health.Remove(c,ids[name]);assert(not installed(c,name),'ME_REMOVE_UNCONFIRMED');d.changes=d.changes+1
     end
    end)
    if not good then failure=failure or err end
   end
   assert(not failure,failure) -- Never add after any unconfirmed withdrawal.
   local function currentOwner()
    if expected then assert(c:GetOwner()==expected.owner and P.IsTestPlayer(expected.owner)
     and SPCNetworkInput.Reference(c)==expected.reference,'ME_REFERENCE_CHANGED')end
   end
   for _,name in ipairs(live)do if want[name]then
    currentOwner()
    if not installed(c,name)then
     health.Create(c,ids[name]);currentOwner();assert(installed(c,name),'ME_CREATE_UNCONFIRMED');d.changes=d.changes+1
    end
   end end
   currentOwner()
  end)
  d.writing=nil;assert(ok,why)
 end
 -- Cold admission and the confirmed Store exit use the same exact ownership set.
 local legacyNames=SPCLegacyCleanupCatalog.Group('GreatWorkAdjacency').names
 local function retire(c)
  for _,name in ipairs(legacyNames)do
   local row=assert(P.Info('Buildings',name),'GWA_DATABASE_MISSING')
   assert(row.InternalOnly==1 or row.InternalOnly==true,'GWA_NON_INTERNAL')
   local buildings=c:GetBuildings()
   local has=P.HasBuilding(buildings,row.Index);assert(type(has)=='boolean','GWA_CARRIER_UNKNOWN')
   if has then
    P.RemoveBuilding(buildings,row.Index)
    assert(P.HasBuilding(buildings,row.Index)==false,'GWA_REMOVE_UNCONFIRMED')
   end
  end
 end
 local function prepare(c)
  retire(c)
  local _,_,eligibility=P.IsTestPlayer(c:GetOwner())
  project(c,{},nil,eligibility~='INELIGIBLE' and retired or all)
 end
 local function ready()
  if d.ready then return true end
  if d.initializing or d.startupFailed then return false end
  d.initializing=true
  local ok,result=pcall(function()
   validate()
   if trial then trial.load()end
   local cities={};local supported=false
   for _,player in pairs(Players)do local collection=player:GetCities();if collection then
    for _,c in collection:Members()do
     P.Count('city_scan');cities[#cities+1]=c;assert(#cities<=2048,'ME_CLEANUP_SCOPE_LIMIT')
     if P.IsTestPlayer(c:GetOwner())then supported=true end
    end
   end end
   if not supported then return false end -- Missed/early load is not an empty PASS.
   for _,c in ipairs(cities)do
    local good,err=pcall(prepare,c)
    if not good then local k=key(c:GetOwner(),c:GetID());d.errors[k]=tostring(err):sub(1,180);cleanupPending[k]=true end
   end
   -- Only a category-wide modifier needs proof about every loaded definition.
   if not trial then
    coverage=M.RecipientCoverage(P);d.recipientStatus=coverage.status;d.recipientCount=coverage.verified
   end
   d.ready=true;return true
  end)
  d.initializing=false
  if not ok then d.startupFailed=true;d.startupError=tostring(result):sub(1,180)end
  if ok and result then SPCRuntimeWork.WakeFactOwner(shared,'CultureMeaning')end
  return ok and result
 end
 local function reconcile(pid,c)
  assert(P.IsTestPlayer(pid) and c:GetOwner()==pid,'ME_OWNER_UNKNOWN')
  local k=key(pid,c:GetID());local reference=SPCNetworkInput.Reference(c);local old=d.records[k]
  -- A previously failed retirement is retried only for this affected city.
  if cleanupPending[k]then prepare(c);cleanupPending[k]=nil end
  local ok,p=pcall(function()
   local f=SPCCurrentSpecializationFacts.Read(P,shared,pid,c)
   SPCCurrentSpecializationFacts.Require(shared,f,'ME_FACT_UNKNOWN',k)
   local w
   if M.Eligible(f) then
    w=shared.GreatWorkFacts.Summary(pid,c:GetID(),P.MeaningByWork)
    if w then assert(w.reference==reference,'ME_WORKS_REFERENCE_CHANGED')end
   end
   local plan=M.Plan(f,w,nil,trial)
   if plan.status=='NEEDS_DEPTH'then
    if not trial then assert(coverage and coverage.status=='VERIFIED_LOADED_SET','ME_RECIPIENT_CATALOG_UNVERIFIED')end
    if plan.count==0 then plan.status='READY'
    else plan=M.Plan(f,w,shared.DistrictCompleteness.ReadFacts(pid,c,f.token),trial)end
    plan.epoch=shared.GreatWorkFacts.epoch
   end
   return plan
  end)
  if not ok then
   local code=tostring(p)
   if (old and old.reference~=reference) or code:find('ME_FIXTURE_UNSUPPORTED_WORK',1,true)
    or code:find('ME_RECIPIENT_',1,true)then
    project(c,{});d.records[k]=nil
   elseif not old then
    d.records[k]={owner=pid,reference=reference,x=c:GetX(),y=c:GetY()}
   end
   error(p)
  end
  assert(c:GetOwner()==pid and SPCNetworkInput.Reference(c)==reference,'ME_REFERENCE_CHANGED')
  local want={}
  if p.status=='READY' and p.count>0 then
   if trial then want=trial.carriers(p.credit)
   else
    for _,y in ipairs(M.ActiveWriteYields)do for _,name in ipairs(M.Parts(y,p.each[y]))do want[name]=true end end
   end
  end
  local written,why=pcall(project,c,want,{owner=pid,reference=reference})
  if not written then
   -- A partially failed new projection is never mixed with the old writer.
   local cleared,err=pcall(project,c,{})
   d.records[k]=nil;error(cleared and why or err)
  end
  p.reference=reference;p.owner=pid;p.cityID=c:GetID();p.x=c:GetX();p.y=c:GetY()
  d.records[k]=p;d.errors[k]=nil
  publish(k,p)
 end
 local function audit(scope,taking)
  local complete=true
  local ok,why=pcall(function()
   return SPCRuntimeWork.AuditOwners(P,scope,function(pid,player)
    local collection=player:GetCities();local present={}
    local function visit(c)
     present[key(pid,c:GetID())]=true;P.Count('city_scan')
     local good,err=pcall(reconcile,pid,c)
     if not good then
      local k=key(pid,c:GetID());publish(k,nil)
      d.errors[k]=tostring(err):sub(1,180);complete=false
     end
    end
    if scope and scope.city~=nil then
     local c=collection:FindID(scope.city);if c and SPCRuntimeWork.AuditCityOwned(c,pid,taking)then visit(c)end
    else
     for _,c in collection:Members()do if SPCRuntimeWork.AuditCityOwned(c,pid,taking)then visit(c)end end
     -- Completed/removed city session entries have no independent authority.
     for k,p in pairs(d.records)do if p.owner==pid and not present[k]then d.records[k]=nil;publish(k,nil)end end
     local prefix=pid..':'
     for k in pairs(d.errors)do if k:sub(1,#prefix)==prefix and not present[k]then d.errors[k]=nil;cleanupPending[k]=nil end end
    end
   end,taking)
  end)
  d.error=not ok and tostring(why):sub(1,180) or nil
  return ok and why and complete
 end
 local direct,mark,flush,accept=SPCRuntimeWork.NewAudit(P,shared,d,'CultureMeaning',audit,{receipts=true})
 d.MarkAudit=mark;d.FlushAudit=flush
 local function refresh(scope,taking)
  if d.initializing then if not taking then mark(scope)end;return false end
  if scope and scope.player~=nil then
   local eligible,_,status=P.IsTestPlayer(scope.player)
   if not eligible then return taking and status=='INELIGIBLE' or false end
  end
  if not d.ready then
   local ok,why=pcall(ready)
   if not ok or not why then d.error=not ok and tostring(why):sub(1,180) or d.startupError or 'ME_NOT_READY';return false end
  end
  if taking then return accept(scope)end
  return direct(scope)
 end
 function d.Audit(scope)return refresh(scope,false)end
 function d.AcceptFact(scope)return refresh(scope,true)end
 function d.CollectionConfirmed(pid)
  if not P.IsTestPlayer(pid)then return false end
  if not d.ready then return d.Audit({player=pid})end
  return true -- Changed current facts already notify the exact cities below.
 end
 function d.Describe(pid,c)
  local k=key(pid,c:GetID());local p=d.records[k];local err=d.errors[k] or d.startupError or d.error
  if p and p.reference~=SPCNetworkInput.Reference(c)then p=nil end
  local labels={SCIENCE='科技',PRODUCTION='生产力',GOLD='金币',FOOD='食物',FAITH='信仰',CULTURE='文化'}
  local lines={'意义延展｜自动生效（无需手动启用）'}
  if err then lines[#lines+1]='待复核：'..(err:match('ME_[A-Z_]+') or '当前事实未就绪')end
  if not p or not p.status then lines[#lines+1]='等待当前资格与馆藏确认。'
  elseif p.status=='INACTIVE'then lines[#lines+1]='当前未生效：需要文化身份、Potential IV及ACTIVE IV。'
  else
   lines[#lines+1]=string.format('合格巨作%d件｜ACTIVE %s',p.count,tostring(p.active))
   for _,y in ipairs(trial and M.WriteYields or M.ActiveWriteYields)do
    local line=string.format('%s：每件%d｜全城基值%d',labels[y],p.each[y],p.total[y])
    if p.credit then line=line..string.format('｜含主题化%d',p.credit[y])end
    lines[#lines+1]=line
   end
  end
  if trial then
   lines[#lines+1]='城市加成另计。移入或移出作品后，可在巨作界面查看每件贡献。'
   return table.concat(lines,'\n')
  end
  lines[#lines+1]='以上为主题化前追加基值；原生主题化及城市加成可改变最终显示。'
  lines[#lines+1]='市政／外交文化追加暂延期；旧巨作相邻收益已退役。'
  return table.concat(lines,'\n')
 end
 local function bind(source,name,fn)local e=P.Field(source,name);if e and e.Add then e.Add(fn)end end
 bind(Events,'LoadScreenClose',function()
  if trial then d.gallery.cities={};d.gallery.revision=d.gallery.revision+1 end
  d.pending=nil;d.ready=false;d.startupFailed=nil;d.startupError=nil;d.records={};d.errors={};cleanupPending={};ids=nil;coverage=nil;d.Audit()
 end)
 SPCRuntimeWork.TargetHook(P,Events,'CityTransfered',d.MarkAudit)
 SPCRuntimeWork.TargetHook(P,Events,'CityRemovedFromMap',function(scope)d.MarkAudit({player=scope and scope.player})end)
 local lastTurn
 bind(Events,'PlayerTurnActivated',function(pid)
  if not P.IsTestPlayer(pid)then return end
  local turn=Game.GetCurrentGameTurn();if lastTurn~=turn then lastTurn=turn;d.Audit({player=pid})end
 end)
 shared.GreatWorkFacts.RegisterConsumer('CultureMeaning',function(pid,changed,cityScope)
  if not P.IsTestPlayer(pid)then return end
  return SPCRuntimeWork.DeliverCollection(cityScope,d,pid,changed,not d.ready,'ME_COLLECTION_DELIVERY_PENDING')
 end,P.MeaningByWork)
 local store=shared.CityProgressionStore
 if store then
  store.RegisterExit('CultureMeaning',function(c,loss)
   assert(store.IsExitTarget(c,loss),'ME_EXIT_UNCONFIRMED');store.RemoveOwned(c,loss,all)
   for k,p in pairs(d.records)do if p.owner==loss.origin.owner and p.x==c:GetX() and p.y==c:GetY()then d.records[k]=nil;d.errors[k]=nil;publish(k,nil) end end
  end)
  store.RegisterReturn('CultureMeaning',function(pid,c)d.MarkAudit({player=pid,city=c:GetID()})end)
 end
 return d
end
