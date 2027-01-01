include('RuntimeWork')
include('SpecialistSupport')
include('CarrierSet')
-- P0-B2 / D0069: shared ordinary eligibility; district +1 and each eligible ordinary
-- building in the actual anchor +1 (same-Tier buildings count individually).
-- D's weighted sum/highest-domain choice is deliberately not a housing input.
SPCLv2Housing={Carriers=16}
local M=SPCLv2Housing
-- Pure count: unit carriers 0..n-1 for the district plus each eligible ordinary building.
function M.Wanted(buildings)
 local n=1
 for _,b in ipairs(buildings) do
  if b.ordinary and b.complete and not b.pillaged then
   assert(b.tier~=nil,'B2_ORDINARY_TIER_UNKNOWN '..b.type)
   assert(b.reason=='INCLUDED' or b.reason=='ORDINARY_TIER_ZERO','B2_ORDINARY_CLASSIFICATION_UNKNOWN '..b.type)
   if b.tier>0 then n=n+1 end
  end
 end
 assert(n<=M.Carriers,'B2_HOUSING_ENCODING_RANGE')
 local wanted={};for i=0,n-1 do wanted[i]=true end
 return wanted
end
function SPCLv2Housing.Start(P,shared)
 local batch
 local data={ready=false,busy=false,changes=0,errors={},events=0};shared.Lv2Housing=data
 local kinds={RESEARCH=true,CULTURE=true,COMMERCE=true,INDUSTRY=true}
 local entries={};for i=0,M.Carriers-1 do entries[#entries+1]={key=i,name='BUILDING_SPC_DEV_LV2_HOUSING_'..i}end
 local carriersSet=SPCCarrierSet.Define(P,entries,function(name)
  local row=P.Info('Buildings',name)
  assert(row and type(row.Index)=='number'and row.Housing==1,'B2_HOUSING_DATABASE_MISMATCH')
  return row.Index
 end,{read='B2_HOUSING_CARRIER_UNKNOWN',write='B2_HOUSING_WRITE_UNCONFIRMED'})
 local health=SPCRuntimeWork.NativeHealth(P,shared,data,carriersSet.Owns,function(scope)data.MarkAudit(scope)end)
 local function validate()carriersSet.Initialize()end
 local function carrier(i)return carriersSet.Index(i)end
 local function expected(pid,city,batch)
  local wanted={}
  local kind,d,f=SPCSpecialistSupport.Anchor(P,shared,pid,city,batch,true)
  if not kinds[kind] then return wanted,'CONFIRMED_INELIGIBLE',{} end
  if f.active<2 then return wanted,'ACTIVE='..f.active,{} end
  local svc=assert(shared.DistrictCompleteness,'B2_ORDINARY_FACTS_UNAVAILABLE')
  -- The shared producer owns invalidation and per-turn reconciliation.
  -- Same persistent token as Research consumers: do not replace its cache reference.
  local sample=svc.ReadFacts(pid,city,f.token)
  assert(sample.validity=='VERIFIED' and sample.availability=='READY',sample.error or 'B2_BUILDINGS_UNAVAILABLE')
  local anchor
  for _,r in ipairs(sample.value.districts) do if r.id==d.id then anchor=r;break end end
  assert(anchor and anchor.type==f.first.type,'B2_ANCHOR_SAMPLE_MISMATCH')
  assert(anchor.complete and not anchor.pillaged,'B2_ANCHOR_CHANGED_DURING_READ')
  wanted=M.Wanted(anchor.buildings)
  return wanted,kind..' ACTIVE='..f.active..' anchor='..d.id,anchor.buildings
 end
 local function process(pid,city,batch)
  local wanted=expected(pid,city,batch)
  carriersSet.Apply(city,wanted,health,function()data.changes=data.changes+1 end)
 end
 local targets=SPCRuntimeWork.NewTargets(P,shared,function(pid,c)
  process(pid,c,batch)
 end,function(pid,cid,why)data.errors[tostring(pid)..':'..cid]=why end)
 local function runAudit(scope,taking)
  validate()
  data.events=data.events+1;batch=SPCRuntimeWork.New(P,shared)
  if type(scope)=='table' and scope.investment~=nil then
   local pid=scope.player;local key='investment:'..tostring(pid)
   local ok,city,obsolete=pcall(SPCRuntimeWork.InvestmentCity,P,shared,scope,batch,taking)
   data.errors[key]=not ok and tostring(city) or obsolete
   if not ok then return false end
   if not city then return obsolete~=nil end -- the checked reference has been superseded
   P.Count('city_scan');local good,why=pcall(function()process(pid,city,batch)end)
   data.errors[pid..':'..city:GetID()]=not good and tostring(why) or nil
   return good
  end
  if type(scope)~='table' or scope.player==nil then data.errors={} end
  return targets.Run(scope,taking)
 end
 local function audit(scope,taking)
  local ok,result,reason,_,unavailablePlayer=pcall(runAudit,scope,taking);batch=nil;if not ok then error(result,0)end
  return result,reason,nil,unavailablePlayer
 end
 data.Audit,data.MarkAudit,data.FlushAudit,data.AcceptFact=SPCRuntimeWork.NewAudit(P,shared,data,'Lv2Housing',audit,{targets=true,receipts=true})
 function data.Describe(pid,city)
  local ok,out=pcall(function()
   assert(data.ready,'B2_HOUSING_NOT_READY')
   local wanted,reason,buildings=expected(pid,city,SPCRuntimeWork.New(P,shared))
   local n,actual=0,0
   for i=0,M.Carriers-1 do
    if wanted[i] then n=n+1 end
    if P.HasBuilding(city:GetBuildings(),carrier(i)) then actual=actual+1 end
   end
   local lines={'city='..city:GetID()..' '..reason,
    '住房 expected=+'..n..' carrier=+'..actual,
    '本专业区域1住房 + 每座合格普通建筑各1（同Tier分别计算）；不读取D加权值。'}
   for _,b in ipairs(buildings) do lines[#lines+1]=b.type..' Tier='..tostring(b.tier)..' pillaged='..tostring(b.pillaged)..' '..tostring(b.reason) end
   lines[#lines+1]='changes='..data.changes..' refreshes='..data.events..' error='..tostring(data.errors[pid..':'..city:GetID()] or 'NONE')
   return table.concat(lines,'\n')
  end)
  return 'P0-B2 Lv2 Housing | '..(ok and out or ('UNKNOWN / installed housing retained: '..tostring(out)))
 end
 local function bind(source,n,fn) local e=P.Field(source,n);if e and e.Add then e.Add(fn) end end
 SPCRuntimeWork.StartReady(P,shared,'Lv2Housing',function()data.ready=true;data.errors={};data.Audit({load=true})end,true)
 for _,n in ipairs({'PlayerTurnActivated','CityTransfered','CityRemovedFromMap'})do SPCRuntimeWork.TargetHook(P,Events,n,data.Audit)end
 -- E2 confirmed exit: exact transient IDs owned by this writer; no prefix scan.
 if shared.CityProgressionStore then shared.CityProgressionStore.RegisterExit('Lv2Housing',targets.Exit(function(c,loss)
   carriersSet.Exit(shared,c,loss)
 end,'Lv2Housing'))end

end
