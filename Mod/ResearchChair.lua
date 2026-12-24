include('RuntimeWork')
include('SpecialistSupport')
include('CarrierSet')
include('ResearchChairModel')
SPCResearchChair={Bits=8}
local M=SPCResearchChair
local function name(target,i) return 'BUILDING_SPC_RESEARCH_CHAIR_'..target..'_'..i end
local reasons={BUILDING_PILLAGED='已掠夺',UNDER_CONSTRUCTION='未完成',UNREVIEWED_BUILDING='未审建筑，暂不计入',
 WONDER='奇观',PALACE='宫殿',INTERNAL_OR_TECHNICAL='内部载体',ORDINARY_TIER_ZERO='不属于一至四级普通建筑',
 DISTRICT_PILLAGED='学院已掠夺',DISTRICT_UNFINISHED='学院未完成'}
local errors={CHAIR_NETWORK_PENDING='科研网络正在确认，保留上次配置',CHAIR_NETWORK_ROLE_PENDING='相关城市专业身份待确认',
 CHAIR_SOURCE_LEVEL_UNKNOWN='来源启用等级暂不可读',CHAIR_LEVEL_UNKNOWN='来源启用等级暂不可读',CHAIR_BUILDINGS_UNKNOWN='学院建筑事实暂不可读',
 CHAIR_ENCODING_RANGE='数值超出当前承载范围；未截断或改写收益',CHAIR_TARGET_UNSUPPORTED='目标建筑尚无已审承载定义',
 CHAIR_TIER_OR_LOCATION_UNKNOWN='建筑等级或位置尚未确认',CHAIR_REFERENCE_UNKNOWN='学院引用尚未确认'}
local function explain(err) local code=tostring(err):match('CHAIR_[A-Z_]+') or tostring(err):match('NETWORK_[A-Z_]+');return errors[code] or code and code:match('^NETWORK_') and '科研网络正在确认，保留上次配置' or code or '接口未就绪' end
function M.Start(P,shared)
 local data={ready=false,busy=false,errors={},changes=0};shared.ResearchChair=data
 local ownedRegistry
 local applied={} -- applied[pid][receiver]={[source]=true}; rebuilt by full audits after load
 local last={} -- last[pid][receiver]: the last written plan, read by the D0075 network row
 local health=SPCRuntimeWork.NativeHealth(P,shared,data,function(index)return ownedRegistry~=nil and ownedRegistry.Owns(index) end,function(scope)data.MarkAudit(scope)end)
 local definitions,targets
 local function validate()
  if definitions then return end
  local rows=assert(P.Rows('SPC_ResearchChairTargets'),'CHAIR_TARGET_TABLE_UNKNOWN')
  local defs,ts,nextOwned={},{},{}
  for _,v in ipairs(rows) do
   assert(not ts[v.BuildingType],'CHAIR_TARGET_DUPLICATE');ts[v.BuildingType]=true
   for i=0,M.Bits-1 do
    local r=assert(P.Info('Buildings',name(v.BuildingType,i)),'CHAIR_CARRIER_MISSING')
    assert(r.PrereqDistrict=='DISTRICT_CAMPUS' and r.CitizenSlots==0 and r.Housing==0,'CHAIR_CARRIER_INVALID')
    defs[#defs+1]={target=v.BuildingType,bit=i,id=r.Index};nextOwned[#nextOwned+1]={id=r.Index,name=name(v.BuildingType,i)}
   end
  end
  assert(#defs>0,'CHAIR_TARGET_TABLE_EMPTY');local registry=SPCCarrierSet.Registry(nextOwned);definitions=defs;targets=ts;ownedRegistry=registry
 end
 -- One copied Research projection per audit; UNKNOWN/pending holds every carrier.
 local batch
 local function network(pid)
  if batch and batch.pid==pid then return batch.value end
  local bridge=assert(shared.NetworkBridge,'CHAIR_NETWORK_UNAVAILABLE')
  local value
  if bridge.Input(pid).validity=='CONFIRMED_INVALID' then value={recipients={},levels={}}
  else
   value=bridge.CurrentResearchBatch(pid)
   assert(value.input.validity=='VERIFIED' and value.input.effectAvailability=='AVAILABLE' and not value.input.continuityOnly,'CHAIR_NETWORK_PENDING')
  end
  batch={pid=pid,value=value};return value
 end
 local function level(pid,c)
  local v=network(pid);local id=c:GetID()
  if v.rolesPending and v.rolesPending[id]then
   error(v.levelUnknown and next(v.levelUnknown) and 'CHAIR_SOURCE_LEVEL_UNKNOWN' or 'CHAIR_NETWORK_ROLE_PENDING')
  end
  local L,sources=0,{}
  for src in pairs(v.recipients[id] or {})do
   local a=v.levels[src]
   -- One unreadable source level holds this receiver only; a confirmed Campus loss still wins in inspect.
   assert(not(v.levelUnknown and v.levelUnknown[src]),'CHAIR_SOURCE_LEVEL_UNKNOWN')
   if a~=nil then
    assert(type(a)=='number' and a%1==0 and a>=0 and a<=4,'CHAIR_SOURCE_LEVEL_UNKNOWN')
    if a>=1 then sources[#sources+1]={city=src,active=a};if a>L then L=a end end
   end
  end
  table.sort(sources,function(x,y)return x.city<y.city end)
  return L,sources
 end
 local function inspect(pid,c,detail)
  assert(c:GetOwner()==pid,'CHAIR_OWNER_CHANGED')
  local reader=detail and shared.DistrictCompleteness.Read or shared.DistrictCompleteness.ReadFacts
  local function buildings() return reader(pid,c,shared.EffectiveFacts.Read(pid,c).token) end
  local ok,L,sources=pcall(level,pid,c)
  if not ok then
   -- An unknown network level cannot hide a confirmed missing Campus (PU04):
   -- verified buildings without a usable Campus.
   if SPCCurrentSpecializationFacts.Inspect(P,shared,pid,c,function(f)
    return SPCResearchChairModel.CampusMissing(reader(pid,c,f.token))
   end) then
    return {status='NO_CAMPUS',level=0,count=0,total=0,amounts={},rows={},sources={}}
   end
   error(L,0)
  end
  local p=SPCResearchChairModel.Plan(L,nil,targets)
  if p.status=='NEEDS_BUILDINGS' then p=SPCResearchChairModel.Plan(L,buildings(),targets) end
  for _,n in pairs(p.amounts)do assert(n<2^M.Bits,'CHAIR_ENCODING_RANGE')end
  p.sources=sources;return p
 end
 local function installed(c)
  local b=c:GetBuildings();local rows,amounts={},{}
  for _,d in ipairs(definitions) do
   local yes=P.HasBuilding(b,d.id);assert(type(yes)=='boolean','CHAIR_CARRIER_UNKNOWN')
   local r={id=d.id,target=d.target,bit=d.bit,yes=yes}
   if yes then
    r.plot=b:GetBuildingLocation(d.id);r.pillaged=b:IsPillaged(d.id)
    assert(type(r.plot)=='number' and r.plot>=0 and type(r.pillaged)=='boolean','CHAIR_CARRIER_LOCATION_UNKNOWN')
    if not r.pillaged then amounts[d.target]=(amounts[d.target] or 0)+2^d.bit end
   end
   rows[#rows+1]=r
  end
  return rows,amounts
 end
 local function reconcile(pid,c)
  local p=inspect(pid,c);local rows=installed(c)
  for _,r in ipairs(rows)do r.want=math.floor((p.amounts[r.target] or 0)/2^r.bit)%2==1 end
  SPCCarrierSet.ApplyLocated(P,c,rows,p.plot,health,
   {observedRemoval=true,removeError='CHAIR_REMOVE_FAILED',createError='CHAIR_CREATE_FAILED'},function()data.changes=data.changes+1 end)
  local set={};for _,v in ipairs(p.sources)do set[v.city]=true end
  applied[pid]=applied[pid] or {};applied[pid][c:GetID()]=set
  local total,sources=0,{};for _,n in pairs(p.amounts)do total=total+n end
  for i,v in ipairs(p.sources)do sources[i]={city=v.city,active=v.active}end
  last[pid]=last[pid] or {};last[pid][c:GetID()]={level=p.level,count=p.count,total=total,sources=sources}
 end
 -- A source city's role/ACTIVE change also moves L for the cities receiving it:
 -- previously applied receivers plus current network receivers, never the whole player.
 local function dependents(pid,src)
  local ids={}
  for cid,set in pairs(applied[pid] or {})do if set[src] then ids[cid]=true end end
  local ok,v=pcall(network,pid)
  if ok then for cid,set in pairs(v.recipients)do if set[src] then ids[cid]=true end end end
  ids[src]=nil;local out={};for cid in pairs(ids)do out[#out+1]=cid end
  table.sort(out);return out
 end
 local function audit(scope,taking)
  local ok,accepted=pcall(function()
   validate();data.definitionError=nil;batch=nil
   local accepted=SPCRuntimeWork.AuditCities(P,scope,data.errors,reconcile,taking)
   if type(scope)=='table' and scope.player~=nil and scope.city~=nil and not scope.switchOnly then
    for _,cid in ipairs(dependents(scope.player,scope.city))do
     accepted=SPCRuntimeWork.AuditCities(P,{player=scope.player,city=cid},data.errors,reconcile,taking) and accepted
    end
   end
   return accepted
  end)
  batch=nil
  if not ok then data.definitionError=tostring(accepted)end
  return ok and accepted
 end
 data.Audit,data.MarkAudit,data.FlushAudit,data.AcceptFact=SPCRuntimeWork.NewAudit(P,shared,data,'ResearchChair',audit,{receipts=true})
 -- D0075 network row: the last written plan plus this city's pending reason; no audit or carrier read.
 function data.Summary(pid,cid)
  local r=last[pid] and last[pid][cid];local out={error=data.definitionError or data.errors[pid] and data.errors[pid][cid]}
  if r then out.level,out.count,out.total=r.level,r.count,r.total;out.sources={};for i,v in ipairs(r.sources)do out.sources[i]={city=v.city,active=v.active}end end
  return out
 end
 function data.Describe(pid,c,detail)
  local ok,text=pcall(function()
   assert(data.ready,'CHAIR_NOT_READY');validate();batch=nil;local p=inspect(pid,c,true);batch=nil;local rows,amounts=installed(c)
   local total=0;local mismatch=false
   for k,n in pairs(amounts) do total=total+n;if n~=(p.amounts[k] or 0) then mismatch=true end end
   for k,n in pairs(p.amounts) do if n~=(amounts[k] or 0) then mismatch=true end end
   local names={}
   for _,v in ipairs(p.sources)do
    local src=Players[pid]:GetCities():FindID(v.city)
    names[#names+1]=(src and Locale.Lookup(src:GetName()) or ('#'..v.city))..' '..v.active..'级'
   end
   local lines={'科研指导 | '..(p.level>=1 and ('来源最高ACTIVE '..p.level..'级') or '未接收ACTIVE科研来源'),
    '科研网络来源：'..(#names>0 and table.concat(names,'、') or '无'),
    'Tier不超过'..p.level..'的合格学院建筑 '..p.count..' 座｜每座+Tier｜合计基础科技预期 +'..p.total,
    '已配置合计 +'..total..(mismatch and '（与当前预期不一致）' or '（与当前预期一致）'),
    '多个来源取最高，不叠加；接收不等于成为科研来源。配置/预期不是原生实测。'}
   if p.status=='NO_CAMPUS' then lines[#lines+1]='本城没有完好的学院区域。' end
   local err=data.definitionError or data.errors[pid] and data.errors[pid][c:GetID()]
   if err then lines[#lines+1]='待确认：'..explain(err) end
   for _,b in ipairs(p.rows) do
    if detail or b.reason=='UNREVIEWED_BUILDING' then
     lines[#lines+1]=Locale.Lookup(b.name or b.type)..'：Tier '..tostring(b.tier)..'；'..(b.eligible and (b.above and ('高于来源等级，不计入；配置+'..(amounts[b.type] or 0)) or ('预期+'..b.amount..'，配置+'..(amounts[b.type] or 0))) or ('不计入：'..(reasons[b.reason] or tostring(b.reason))))
    end
   end
   return table.concat(lines,'\n')
  end)
  return ok and text or ('科研指导：暂不可确认，保留上次配置。\n'..explain(text))
 end
 local function bind(src,n,f) local e=P.Field(src,n);if e and e.Add then e.Add(f) end end
 SPCRuntimeWork.StartReady(P,shared,'ResearchChair',function()definitions=nil;targets=nil;data.ready=true;data.errors={};data.Audit()end,true)
 -- Shared D/P0-C owns invalidation and registers first; reuse its confirmed view.
 -- Ordinary structural input is owned by scoped DC D; health is exact above.
 SPCRuntimeWork.Hook(P,Events,'PlayerTurnActivated',data.Audit)
 if not(shared.FactChanges and shared.DistrictCompleteness and type(shared.DistrictCompleteness.RegisterConsumer)=='function')then
  SPCRuntimeWork.TargetHook(P,Events,'CityTransfered',function(scope)SPCRuntimeWork.LifecycleScopes(P,scope,data.MarkAudit)end)
  SPCRuntimeWork.TargetHook(P,Events,'CityRemovedFromMap',data.MarkAudit)
 end
 -- E2 confirmed exit: exact transient IDs owned by this writer; no prefix scan.
 if shared.CityProgressionStore then shared.CityProgressionStore.RegisterExit('ResearchChair',function(c,loss)
   local ids={};for _,v in ipairs(assert(P.Rows('SPC_ResearchChairTargets'),'EXIT_CHAIR_TARGETS_UNKNOWN'))do for bit=0,M.Bits-1 do ids[#ids+1]=name(v.BuildingType,bit)end end
   shared.CityProgressionStore.RemoveOwned(c,loss,ids)
 end)end

end
