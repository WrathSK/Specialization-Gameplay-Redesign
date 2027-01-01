include('RuntimeWork')
include('SpecialistSupport')
include('CarrierSet')
-- D0072 Academic Collaboration (internal name ResearchExchange). Each ACTIVE IV
-- Research source gains floor(0.5 x sum D) base Great Scientist points, summing
-- the Campus D of every other city that currently receives its Research network.
-- Native base GPP is integer-only (B168 GPP investigation), so the half point is
-- floored; no fractional ledger. Exchange never charges a second cost or counts the source itself.
SPCResearchExchange={Bits=10,K=.5}
local M=SPCResearchExchange
local function name(i) return 'BUILDING_SPC_RESEARCH_EXCHANGE_'..i end
local function integer(n) return type(n)=='number' and n>=0 and n<math.huge and n%1==0 end
-- Pure plan: receiver D values are already-verified integers.
function M.Points(ds)
 local sum=0
 for _,d in ipairs(ds)do assert(integer(d) and d<=10,'EXCHANGE_DEPTH_UNKNOWN');sum=sum+d end
 return math.floor(M.K*sum),sum
end
function M.Start(P,shared)
 local data={ready=false,busy=false,errors={},changes=0};shared.ResearchExchange=data
 local definitions;local ownedRegistry
 local last={} -- last[pid][source]: the last written points, read by the D0075 network row
 local function forget(pid,id)
  if last[pid]then last[pid][id]=nil end
  if data.errors[pid]then data.errors[pid][id]=nil end
 end
 local health=SPCRuntimeWork.NativeHealth(P,shared,data,function(id)return ownedRegistry~=nil and ownedRegistry.Owns(id) end,function(scope)data.MarkAudit(scope)end)
 local function validate()
  if definitions then return end
  local rows=assert(P.Rows('Building_GreatPersonPoints'),'EXCHANGE_DATABASE_UNAVAILABLE');local defs,owned={},{}
  for i=0,M.Bits-1 do
   local r=assert(P.Info('Buildings',name(i)),'EXCHANGE_CARRIER_MISSING')
   assert(r.PrereqDistrict=='DISTRICT_CAMPUS' and r.CitizenSlots==0 and r.Housing==0,'EXCHANGE_CARRIER_INVALID')
   local found=0
   for _,v in ipairs(rows)do if v.BuildingType==name(i)then
    assert(v.GreatPersonClassType=='GREAT_PERSON_CLASS_SCIENTIST' and v.PointsPerTurn==2^i,'EXCHANGE_POINTS_MISMATCH');found=found+1
   end end
   assert(found==1,'EXCHANGE_POINTS_MISSING')
   defs[#defs+1]={bit=i,id=r.Index};owned[#owned+1]={id=r.Index,name=name(i)}
  end
  ownedRegistry=SPCCarrierSet.Registry(owned);definitions=defs
 end
 -- A negative projection can remove previously applied receivers only.
 local batch
 local function network(pid)
  if batch and batch.pid==pid then return batch.value end
  local bridge=assert(shared.NetworkBridge,'EXCHANGE_NETWORK_UNAVAILABLE')
  local value
  if bridge.Input(pid).validity=='CONFIRMED_INVALID' then value={recipients={},levels={}}
  else
   value=bridge.CurrentResearchBatch(pid)
   assert(value.input.validity=='VERIFIED' and (value.negativeOnly or
    value.input.effectAvailability=='AVAILABLE' and not value.input.continuityOnly),'EXCHANGE_NETWORK_PENDING')
  end
  batch={pid=pid,value=value};return value
 end
 local function receivers(v,source)
  local out={}
  -- The bridge includes possible links even when an unresolved hub is absent.
  assert(not(v.exchangePending and v.exchangePending[source]),'EXCHANGE_NETWORK_ROLE_PENDING')
  for cid,set in pairs(v.recipients)do if cid~=source and set[source]then out[#out+1]=cid end end
  table.sort(out);return out
 end
 -- A later visit can clear the source's current error. Only this read knows
 -- both the credited source and the city whose Campus facts were requested.
 local function campusFacts(pid,c,token,source,id,detail)
  local v
  if detail then v=shared.DistrictCompleteness.ReadSummary(pid,c,token)
  else
   local ok
   ok,v=pcall(shared.DistrictCompleteness.ReadFacts,pid,c,token)
   if not ok then
    SPCSafeCallbacks.Record(shared,'ResearchExchange:Depth:'..pid..':'..source..':'..id,v)
    error(v,0)
   end
  end
  assert(v.validity=='VERIFIED' and v.availability=='READY' and v.value,'EXCHANGE_DEPTH_UNAVAILABLE')
  return v.value
 end
 local function depth(pid,source,cid,detail)
  local c=assert(Players[pid]:GetCities():FindID(cid),'EXCHANGE_RECEIVER_UNKNOWN')
  assert(c:GetOwner()==pid,'EXCHANGE_RECEIVER_UNKNOWN')
  local f=shared.EffectiveFacts.Read(pid,c)
  local campus=campusFacts(pid,c,f.token,source,cid,detail).domains.DISTRICT_CAMPUS
  if not campus then return 0,c end
  assert(integer(campus.value),'EXCHANGE_DEPTH_UNKNOWN')
  return campus.value,c
 end
 local function inspect(pid,c,detail)
  local p={points=0,sum=0,receivers={},status='INACTIVE'}
  if c:GetOwner()~=pid then return p end
  return SPCCurrentSpecializationFacts.Inspect(P,shared,pid,c,function(f,_,anchors)
   p.active=f.active
   if f.identity~='RESEARCH' then return p end
   if f.active<4 then return p end
   local source=c:GetID()
   local v=campusFacts(pid,c,f.token,source,source,detail)
   local campus,n=nil,0
   for _,r in ipairs(v.districts)do if r.domain=='DISTRICT_CAMPUS' then campus=r;n=n+1 end end
   assert(n<=1,'EXCHANGE_MULTIPLE_CAMPUSES')
   if not campus or not campus.complete or campus.pillaged then return p end
   assert(f.first and f.first.districtID==campus.id and f.first.type==campus.type,'EXCHANGE_REFERENCE_UNKNOWN')
   local view=network(pid);local ds={}
   p.token=f.token
   if view.negativeOnly then
    local old=last[pid] and last[pid][source]
    if not detail and old and f.token and old.token~=f.token then forget(pid,source);old=nil end
    assert(not detail and old and old.ready and old.token==f.token and old.token==view.tokens[source],'EXCHANGE_NETWORK_PENDING')
    p.previous=old
    -- Keep the depth that actually earned points. A fresh depth could fold
    -- a deferred increase into an otherwise smaller sum.
    for cid,r in pairs(old.ids)do
     local set=view.recipients[cid]
     if set and set[source] and view.tokens[cid]==r.token then
      ds[#ds+1]=r.d;p.receivers[#p.receivers+1]=r
     end
    end
   else
    for _,cid in ipairs(receivers(view,source))do
     local d,rc=depth(pid,source,cid,detail);ds[#ds+1]=d
     p.receivers[#p.receivers+1]={city=cid,token=view.tokens[cid],d=d,name=detail and rc:GetName()}
    end
   end
   p.points,p.sum=M.Points(ds)
   -- Technical encoding bound, not gameplay cap; fail visibly, never truncate.
   assert(p.points<2^M.Bits,'EXCHANGE_ENCODING_RANGE')
   p.status='READY';p.plot=campus.plot;return p
  end,true)
 end
 local function installed(c)
  local b=c:GetBuildings();local rows,points={},0
  for _,d in ipairs(definitions)do
   local yes=P.HasBuilding(b,d.id);assert(type(yes)=='boolean','EXCHANGE_CARRIER_UNKNOWN')
   local r={id=d.id,bit=d.bit,yes=yes}
   if yes then
    r.plot=b:GetBuildingLocation(d.id);r.pillaged=b:IsPillaged(d.id)
    assert(type(r.plot)=='number' and r.plot>=0 and type(r.pillaged)=='boolean','EXCHANGE_CARRIER_LOCATION_UNKNOWN')
    if not r.pillaged then points=points+2^d.bit end
   end
   rows[#rows+1]=r
  end
  return rows,points
 end
 local function apply(c,rows,plot)
  SPCCarrierSet.ApplyLocated(P,c,rows,plot,health,
   {observedRemoval=true,removeError='EXCHANGE_REMOVE_FAILED',createError='EXCHANGE_CREATE_FAILED'},function()data.changes=data.changes+1 end)
 end
 local function reconcile(pid,c)
  local p=inspect(pid,c);local old=p.previous
  if not old or p.points~=old.points then
   local rows,actual=installed(c)
   for _,r in ipairs(rows)do r.want=math.floor(p.points/2^r.bit)%2==1 end
   if old then
    -- A decrease can require a different bit (4 -> 2). Keep a failed
    -- write visible if the remaining bits cannot fund another reduction.
    if p.points>actual then error(old.writeError or 'EXCHANGE_NETWORK_PENDING',0)end
    local ok,why=pcall(apply,c,rows,p.plot)
    if not ok then old.writeError=old.writeError or tostring(why);error(why,0)end
   else apply(c,rows,p.plot)end
  end
  -- Two different sets can round to the same total. Commit both the sum
  -- and its contributors even when no physical bit changed.
  local ids={};for _,r in ipairs(p.receivers)do ids[r.city]=r end
  last[pid]=last[pid] or {};last[pid][c:GetID()]={token=p.token,ids=ids,points=p.points,sum=p.sum,receivers=#p.receivers,ready=p.status=='READY'}
 end
 local function audit(scope,taking)
  -- Only a switch has a known single receiver. Other changes retain owner scope.
  local single=type(scope)=='table' and scope.player~=nil and scope.city~=nil
  local receiver=single and scope.switchOnly and scope.city
  if single then scope={player=scope.player}end
  local ok,accepted,reason,_,unavailablePlayer=pcall(function()
   validate();data.definitionError=nil;batch=nil
   if receiver then
    local pid=scope.player;local v=network(pid);local ids={};local accepted=true
    for id,r in pairs(last[pid] or {})do if r.ids[receiver]then ids[id]=true end end
    for id in pairs(v.recipients[receiver] or {})do if id~=receiver and v.levels[id]>=4 then ids[id]=true end end
    for id in pairs(ids)do
     accepted=SPCRuntimeWork.AuditCities(P,{player=pid,city=id},data.errors,reconcile,taking) and accepted
    end
    return accepted
   end
   return SPCRuntimeWork.AuditCities(P,scope,data.errors,reconcile,taking)
  end)
  local incomplete=batch and batch.value.negativeOnly
  batch=nil
  if not ok then data.definitionError=tostring(accepted)end
  return ok and accepted and not incomplete,data.definitionError or reason,nil,unavailablePlayer
 end
 data.Audit,data.MarkAudit,data.FlushAudit,data.AcceptFact=SPCRuntimeWork.NewAudit(P,shared,data,'ResearchExchange',audit,{receipts=true})
 function data.Summary(pid,cid)
  local r=last[pid] and last[pid][cid];local out={error=r and r.writeError or data.definitionError or data.errors[pid] and data.errors[pid][cid]}
  if r then out.points,out.sum,out.receivers,out.ready=r.points,r.sum,r.receivers,r.ready end
  return out
 end
 function data.Describe(pid,c)
  local ok,text=pcall(function()
   assert(data.ready,'EXCHANGE_NOT_READY');validate();batch=nil;local p=inspect(pid,c,true);batch=nil;local _,points=installed(c)
   if p.status~='READY' then return '学术协作 | 未生效（需本城科研ACTIVE四级与完好学院）｜已配置 +'..points..' 大科学家点数' end
   local lines={'学术协作 | 接收本城科研网络的城市 '..#p.receivers..' 座，学院D合计 '..p.sum,
    '0.5 × '..p.sum..' 向下取整 = 每回合 +'..p.points..' 基础大科学家点数｜已配置 +'..points..(points==p.points and '（一致）' or '（与预期不一致）')}
   for _,r in ipairs(p.receivers)do lines[#lines+1]=Locale.Lookup(r.name)..'：学院D '..r.d end
   lines[#lines+1]='原生大科学家基础点数只支持整数，半点向下取整。接收城不扣减。'
   local err=data.definitionError or data.errors[pid] and data.errors[pid][c:GetID()]
   if err then lines[#lines+1]='待确认：'..tostring(err) end
   return table.concat(lines,'\n')
  end)
  return ok and text or ('学术协作：暂不可确认，保留上次配置。\n'..tostring(text))
 end
 SPCRuntimeWork.StartReady(P,shared,'ResearchExchange',function()definitions=nil;data.ready=true;data.errors={};data.Audit()end,true)
 SPCRuntimeWork.Hook(P,Events,'PlayerTurnActivated',data.Audit)
 if not(shared.FactChanges and shared.DistrictCompleteness and type(shared.DistrictCompleteness.RegisterConsumer)=='function')then
  SPCRuntimeWork.TargetHook(P,Events,'CityTransfered',function(scope)SPCRuntimeWork.LifecycleScopes(P,scope,data.MarkAudit)end)
  SPCRuntimeWork.TargetHook(P,Events,'CityRemovedFromMap',data.MarkAudit)
 end
 -- E2 confirmed exit: exact transient IDs owned by this writer; no prefix scan.
 if shared.CityProgressionStore then shared.CityProgressionStore.RegisterExit('ResearchExchange',function(c,loss,_,departingCityID)
   local ids={};for bit=0,M.Bits-1 do ids[#ids+1]=name(bit)end
   shared.CityProgressionStore.RemoveOwned(c,loss,ids)
   forget(loss.origin.owner,departingCityID)
 end)end
end
