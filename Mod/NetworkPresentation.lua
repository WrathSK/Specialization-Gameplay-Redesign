-- D0075 network section of the city institution list. Read-only: this city's
-- role from the accepted network view plus each consumer's last written result.
-- No network refresh or derivation, no consumer audit, no carrier read.
SPCNetworkPresentation={}
local M=SPCNetworkPresentation
-- Output thresholds: Research guides from ACTIVE I, Industry templates from III,
-- Culture records from IV. Only eligible sources contribute.
M.SourceLevel={RESEARCH=1,INDUSTRY=3,CULTURE=4}
M.Order={'RESEARCH','INDUSTRY','CULTURE'}
local function summary(service,...)
 if not(service and service.Summary)then return {error='SUMMARY_UNAVAILABLE',failed=true}end
 local ok,v=pcall(service.Summary,...)
 if ok then return v end
 return {error=tostring(v),failed=true}
end
local function list(t)local out={};for i,v in ipairs(t or {})do out[i]=v end;return out end
-- identity/active are this city's already-read presentation facts.
function M.Read(shared,pid,c,identity,active)
 local cid=c:GetID()
 local ok,net=false,'NETWORK_UNAVAILABLE'
 local bridge=shared.NetworkBridge
 if bridge and bridge.CitySummary then ok,net=pcall(bridge.CitySummary,pid,c)end
 local pending=not ok or not net.available or net.continuityOnly
 local chair=summary(shared.ResearchChair,pid,cid)
 local exchange=summary(shared.ResearchExchange,pid,cid)
 local culture=summary(shared.CultureNetwork,pid,c)
 local std=summary(shared.StandardizationEffects,pid,c)
 local service=shared.NetworkReception
 local v=service and service.views and service.views[pid..':'..cid]
 if v and (v.owner~=pid or v.city~=cid or v.x~=c:GetX() or v.y~=c:GetY() or ok and net.token~=v.token)then v=nil end
 local failed=service and service.errors and service.errors[pid] and service.errors[pid][cid]
 local paid={};for _,kind in ipairs(v and v.charged or {})do paid[kind]=true end
 local rows={}
 local function add(row)
  if ok and net.pending then row.pending=true end
  if pending then row.pending=true end
  rows[#rows+1]=row
 end
 local level=type(active)=='number' and active or 0
 for _,kind in ipairs(M.Order)do
  local row={kind=kind}
  local outputs=identity==kind and level>=M.SourceLevel[kind]
  if ok then
   row.source=outputs and net.kind==kind
   row.receiver=net.receives[kind]~=nil or net.self[kind]==true
  end
  if kind=='RESEARCH' then
   row.level=row.source and level or nil
   row.received=chair.level;row.count=chair.count;row.total=chair.total;row.sources=chair.sources
   if row.source and level>=4 then row.points=exchange.points;row.exchangeReceivers=exchange.receivers;row.exchangeSum=exchange.sum end
   row.error=chair.error or (row.source and level>=4 and exchange.error) or nil
   -- A receiver row needs an ACTIVE source; a pending view falls back to the last written plan.
   -- An unreadable consumer summary keeps a bridge-proven row as pending instead of hiding it.
   if ok then row.receiver=row.receiver and ((chair.level or 0)>=1 or chair.failed==true)
   else row.receiver=(chair.level or 0)>=1;row.source=outputs and (exchange.receivers or 0)>0 end
  elseif kind=='CULTURE' then
   row.n=culture.n;row.sources=list(culture.sources);row.error=culture.error
   if ok then row.receiver=row.receiver and ((culture.n or 0)>0 or culture.failed==true)else row.receiver=(culture.n or 0)>0 end
   if culture.unconfirmed or culture.retained or culture.failed then row.pending=true end
  else
   row.targets=std.targets;row.sources=list(std.sources);row.error=std.error
   if ok then row.receiver=row.receiver and ((std.targets or 0)>0 or std.failed==true)else row.receiver=(std.targets or 0)>0 end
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
  if row.source or row.receiver then add(row)end
 end
 if ok and net.hub and #net.hub>0 then add({kind='HUB',kinds=list(net.hub)})end
 return {rows=rows,enabled=v and v.enabled,cost=v and #v.charged,costPending=(v and v.pending or failed~=nil) and true or nil,pending=pending or nil,error=not ok and tostring(net) or nil}
end
