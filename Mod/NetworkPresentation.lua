-- D0080 professional networks. Read-only: this city's
-- role from the accepted network view plus each consumer's last written result.
-- No network refresh or derivation, no consumer audit, no carrier read.
SPCNetworkPresentation={}
local M=SPCNetworkPresentation
-- Output thresholds: Research guides from ACTIVE I, Industry templates from III,
-- Culture records from IV. Only eligible sources contribute.
M.SourceLevel={RESEARCH=1,INDUSTRY=3,CULTURE=4}
M.Order={'RESEARCH','INDUSTRY','CULTURE'}
-- Only a short symbolic reason belongs in a city reply. The producer retains
-- its diagnostic. Membership, pending state and price never depend on this code.
local function displayCode(reason)
 local first=reason:match('^[^\r\n]*')
 local code=first:match('^([A-Z]+_[A-Z0-9_]+)$') or first:match(':%d+: *([A-Z]+_[A-Z0-9_]+)$')
 return code and #code<=64 and code or 'NETWORK_READ_FAILED'
end
local function summary(shared,name,pid,cid,city)
 local service=shared[name]
 if not(service and service.Summary)then return {error='SUMMARY_UNAVAILABLE',failed=true}end
 local ok,v=pcall(service.Summary,pid,city or cid)
 if ok then return v end
 SPCSafeCallbacks.Record(shared,'NetworkRead:'..name..':'..pid..':'..cid,v)
 return {error=tostring(v),failed=true}
end
local function list(t)local out={};for i,v in ipairs(t or {})do out[i]=v end;return out end
-- identity/active are this city's already-read presentation facts.
function M.Read(shared,pid,c,identity,active)
 local cid=c:GetID()
 local ok,net=false,'NETWORK_UNAVAILABLE'
 local bridge=shared.NetworkBridge
 if bridge and bridge.CitySummary then
  ok,net=pcall(bridge.CitySummary,pid,c)
  if not ok then SPCSafeCallbacks.Record(shared,'NetworkRead:NetworkBridge:'..pid..':'..cid,net)end
 end
 local pending=not ok or not net.available or net.continuityOnly or net.pending
 local chair=summary(shared,'ResearchChair',pid,cid)
 local exchange=summary(shared,'ResearchExchange',pid,cid)
 local culture=summary(shared,'CultureNetwork',pid,cid,c)
 local std=summary(shared,'StandardizationEffects',pid,cid,c)
 local service=shared.NetworkReception
 local v=service and service.views and service.views[pid..':'..cid]
 if v and (v.owner~=pid or v.city~=cid or v.x~=c:GetX() or v.y~=c:GetY() or ok and net.token~=v.token)then v=nil end
 local failed=service and service.errors and service.errors[pid] and service.errors[pid][cid]
 local paid={};for _,kind in ipairs(v and v.charged or {})do paid[kind]=true end
 local rows={}
 local function add(row)
  if pending then row.pending=true end
  if row.error then row.error=displayCode(row.error)end
  rows[#rows+1]=row
 end
 local level=type(active)=='number' and active or 0
 for _,kind in ipairs(M.Order)do
  local row={kind=kind,members={}}
  local outputs=identity==kind and level>=M.SourceLevel[kind]
  if ok then
   row.source=net.kind==kind
   row.receiver=net.receives[kind]~=nil or net.self[kind]==true
   -- Display accepted membership independently of the number of buildings,
   -- templates or civilizations that actually benefit in this city.
   if row.source then
    row.level=net.levels[cid]
    row.members[1]={city=cid,active=row.level}
   end
   for _,id in ipairs(net.receives[kind] or {})do
    row.members[#row.members+1]={city=id,active=net.levels[id]}
   end
  end
  if kind=='RESEARCH' then
   row.received=chair.level;row.count=chair.count;row.total=chair.total;row.sources=chair.sources
   if row.source and level>=4 then row.points=exchange.points;row.exchangeReceivers=exchange.receivers;row.exchangeSum=exchange.sum end
   row.error=chair.error or (row.source and level>=4 and exchange.error) or nil
   if not ok then
    row.receiver=(chair.level or 0)>=1;row.source=outputs and (exchange.receivers or 0)>0
    row.level=row.source and level or nil
   end
  elseif kind=='CULTURE' then
   row.n=culture.n;row.sources=list(culture.sources);row.error=culture.error
   if not ok then row.receiver=(culture.n or 0)>0 end
   if culture.unconfirmed or culture.retained or culture.failed then row.pending=true end
  else
   row.targets=std.targets;row.sources=list(std.sources);row.error=std.error
   if not ok then row.receiver=(std.targets or 0)>0 end
   if std.unconfirmed or std.failed then row.pending=true end
  end
  if row.source and row.receiver and kind~='RESEARCH' then
   row.sources[#row.sources+1]=cid;table.sort(row.sources)
  end
  if paid[kind]then
   row.paid=true;row.receiver=true
   if failed or v.pending then row.pending=true end
   if ok and net.receives[kind] and (not row.sources or #row.sources==0)then row.sources=list(net.receives[kind])end
  end
  if kind=='RESEARCH' and chair.failed and row.receiver then row.pending=true end
  if not ok then
   for _,src in ipairs(row.sources or {})do
    if kind=='RESEARCH'then row.members[#row.members+1]={city=src.city,active=src.active}
    else row.members[#row.members+1]={city=src}end
   end
  end
  if row.source or row.receiver then add(row)end
 end
 if ok and net.hub then add({kind='HUB',kinds=list(net.hub)})end
 local result={rows=rows,pending=pending or nil,error=not ok and displayCode(tostring(net)) or nil,
  costPending=(v and v.pending or failed~=nil) and true or nil}
 if ok then
  result.hasRoute=net.hasRoute;result.destinations=net.destinations;result.contribution=net.kind
 end
 if v then
  result.enabled=v.enabled;result.cost=#v.charged
  result.charged=list(v.charged);result.preview=list(v.preview)
  result.token=v.token;result.revision=v.revision;result.epoch=bridge.epoch
  result.turn=Game.GetCurrentGameTurn()
 end
 return result
end
