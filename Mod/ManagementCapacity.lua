-- B566 management capacity (D0067 + D0073). Sole owner of the per-player capacity
-- ledger: national pool = governor points earned, each city 0..4 allocated points
-- that arrive one per turn, and the internal withdrawal residual (never shown).
-- ACTIVE reads Effective(); every committed change invalidates facts and emits ACTIVE.
SPCManagementCapacity={KEY='SPC_P0_MANAGEMENT_CAPACITY_',MAX=4}
local M=SPCManagementCapacity
local function int(v,lo,hi)return type(v)=='number' and v==v and v%1==0 and v>=lo and v<=hi end
local function copy(v)if type(v)~='table'then return v end;local r={};for k,x in pairs(v)do r[k]=copy(x)end;return r end
local function same(a,b)
 if type(a)~=type(b)then return false end;if type(a)~='table'then return a==b end
 for k,v in pairs(a)do if not same(v,b[k])then return false end end
 for k in pairs(b)do if a[k]==nil then return false end end;return true
end
M.Copy=copy

-- Pure rules ---------------------------------------------------------------
function M.ValidateEntry(e)
 assert(type(e)=='table' and int(e.cityID,0,2147483647) and int(e.allocated,0,M.MAX)
  and int(e.effective,0,e.allocated) and int(e.residual,0,M.MAX),'CAPACITY_ENTRY_INVALID')
end
function M.Validate(ledger)
 assert(type(ledger)=='table' and ledger.schema==1 and int(ledger.turn,0,1000000000) and type(ledger.cities)=='table','CAPACITY_LEDGER_INVALID')
 for key,e in pairs(ledger.cities)do
  M.ValidateEntry(e);assert(key==tostring(e.cityID) and e.allocated+e.residual>0,'CAPACITY_ENTRY_INVALID')
 end
end
-- Change one city's allocation. Withdrawn arrived points become residual (max 4);
-- an increase restores residual up to the added amount at once.
function M.Assign(e,amount)
 assert(int(amount,0,M.MAX),'CAPACITY_AMOUNT_INVALID')
 local n=copy(e);M.ValidateEntry(n)
 if amount<n.allocated then
  local kept=math.min(n.effective,amount)
  n.residual=math.min(M.MAX,n.residual+n.effective-kept);n.effective=kept
 elseif amount>n.allocated then
  local restored=math.min(n.residual,amount-n.allocated)
  n.effective=n.effective+restored;n.residual=n.residual-restored
 end
 n.allocated=amount;return n
end
-- One player turn: one allocated point arrives, residual decays by one.
function M.Advance(e)
 local n=copy(e);M.ValidateEntry(n)
 n.effective=math.min(n.allocated,n.effective+1);n.residual=math.max(0,n.residual-1)
 return n
end
function M.Empty(cityID)return {cityID=cityID,allocated=0,effective=0,residual=0}end
-- Strict "cityID:amount;cityID:amount" request payload.
function M.Parse(text)
 assert(type(text)=='string' and #text>0 and #text<=1024 and text:sub(-1)~=';' and not text:find(';;',1,true),'CAPACITY_REQUEST_INVALID')
 local out,count={},0
 for item in text:gmatch('[^;]+')do
  local id,amount=item:match('^(%d+):(%d)$')
  id,amount=tonumber(id),tonumber(amount)
  assert(int(id,0,2147483647) and int(amount,0,M.MAX) and out[id]==nil,'CAPACITY_REQUEST_INVALID')
  out[id]=amount;count=count+1
 end
 assert(count>0 and count<=128,'CAPACITY_REQUEST_INVALID')
 return out
end

-- Runtime ------------------------------------------------------------------
function M.Start(P,shared,trace)
 local d={revision=0};shared.ManagementCapacity=d
 local function note(stage,data)if trace then pcall(trace,stage,data)end end
 function d.Code(err)return type(err)=='string' and err:match('([A-Z][A-Z0-9_]+)%s*$') or 'UNKNOWN' end
 local function entryNote(stage,pid,cityID,b,a,extra)
  if not trace then return end
  b=b or M.Empty(cityID);a=a or M.Empty(cityID)
  local v={owner=pid,city=cityID,allocatedBefore=b.allocated,allocated=a.allocated,
   effectiveBefore=b.effective,effective=a.effective,residualBefore=b.residual,residual=a.residual}
  for k,x in pairs(extra or {})do v[k]=x end
  note(stage,v)
 end
 local function key(pid)return M.KEY..pid end
 local function turnNow()local t=Game.GetCurrentGameTurn();assert(int(t,0,1000000000),'CAPACITY_TURN_UNKNOWN');return t end
 local function read(pid)
  local v=Game:GetProperty(key(pid))
  if v==nil then return nil end
  v=copy(v);M.Validate(v);return v
 end
 -- B577 (Advisor S8): one verified ledger per player within one read-only fact phase.
 -- Each player slot holds the phase weakly. A capacity read must never
 -- keep the phase's city, specialist and district observations alive.
 local phaseLedger={};local weakPhase={__mode='k'}
 local function phaseRead(pid)
  local ef=shared.EffectiveFacts;local token,generation
  if ef and ef.PhaseToken then token,generation=ef.PhaseToken()end
  if not token then return read(pid)end
  local m=phaseLedger[pid] and phaseLedger[pid][token]
  if m and m.generation==generation then return m.ledger end
  local ledger=read(pid)
  phaseLedger[pid]=setmetatable({[token]={generation=generation,ledger=ledger}},weakPhase)
  return ledger
 end
 -- B630: after a same-turn return, FindID on a departed key passed the
 -- owner check even though that key was absent from Members. Join the
 -- detached ledger to current IDs. A visit also sees unallocated cities.
 local function live(pid,ledger,visit)
  local out={}
  if not visit and not (ledger and next(ledger.cities))then return out end
  for _,c in Players[pid]:GetCities():Members()do
   if c:GetOwner()==pid then
    local id=c:GetID();local k=tostring(id)
    local e=ledger and ledger.cities[k]
    if e then out[k]=e end
    if visit then visit(c,id,e)end
   end
  end
  return out
 end
 local function used(cities)local n=0;for _,e in pairs(cities)do n=n+e.allocated end;return n end
 function d.Pool(pid)
  local points=Players[pid]:GetGovernors():GetGovernorPoints()
  assert(int(points,0,1000000),'CAPACITY_POOL_UNREADABLE')
  return points
 end
 function d.Effective(pid,city)
  assert(P.IsTestPlayer(pid) and city:GetOwner()==pid,'CAPACITY_OWNER_CHANGED')
  local ledger=phaseRead(pid);local e=ledger and ledger.cities[tostring(city:GetID())]
  return e and e.effective or 0
 end
 local function publish(pid,cause,completedTurn)
  local ledger=read(pid);local cities=live(pid,ledger)
  -- A same-owner HUD update can follow Tick before the UI sees it.
  -- Only Tick certifies arrival. A SET can create a current ledger on its own.
  local previous=shared.CapacitySummary
  if not completedTurn and previous and previous.owner==pid then completedTurn=previous.completedTurn end
  d.revision=d.revision+1
  shared.CapacitySummary={owner=pid,revision=d.revision,total=d.Pool(pid),used=used(cities),completedTurn=completedTurn}
  if not trace then return end
  local n=0;for _ in pairs(cities)do n=n+1 end
  note('CAPACITY_PUBLISH',{owner=pid,point=cause,capacityRevision=d.revision,
   capacityTotal=shared.CapacitySummary.total,capacityUsed=shared.CapacitySummary.used,cityCount=n})
 end
 local function write(pid,value)
  M.Validate(value);phaseLedger[pid]=nil
  P.SetProperty(Game,key(pid),copy(value))
  assert(same(copy(Game:GetProperty(key(pid))),value),'CAPACITY_WRITE_UNCONFIRMED')
 end
 -- Effective changes are ACTIVE changes: facts first, then the declared cause.
 local function notify(pid,before,after)
  local changed={}
  for k,e in pairs(after)do if (before[k] and before[k].effective or 0)~=e.effective then changed[#changed+1]=e.cityID;entryNote('CAPACITY_ACTIVE_CHANGED',pid,e.cityID,before[k],e)end end
  for k,e in pairs(before)do if not after[k] and e.effective>0 then changed[#changed+1]=e.cityID;entryNote('CAPACITY_ACTIVE_CHANGED',pid,e.cityID,e,nil)end end
  if #changed==0 then return end
  shared.EffectiveFacts.Invalidate()
  shared.NativeFacts.Capacity(pid,changed)
 end
 local function commit(pid,ledger,cities)
  local value={schema=1,turn=ledger.turn,cities={}}
  for k,e in pairs(cities)do if e.allocated+e.residual>0 then value.cities[k]=e end end
  write(pid,value)
  return value.cities
 end
 -- The whole confirmed draft, atomically. Cities not named keep their allocation.
 function d.Set(pid,wanted)
  assert(P.IsTestPlayer(pid),'CAPACITY_PLAYER_INVALID')
  local ledger=read(pid) or {schema=1,turn=turnNow(),cities={}}
  local owned={}
  local before=live(pid,ledger,function(_,id)owned[id]=true end)
  local cities=copy(before)
  for cityID,amount in pairs(wanted)do
   assert(owned[cityID],'CAPACITY_CITY_NOT_OWNED')
   local k=tostring(cityID)
   cities[k]=M.Assign(cities[k] or M.Empty(cityID),amount)
  end
  assert(used(cities)<=d.Pool(pid),'CAPACITY_POOL_EXCEEDED')
  local after=commit(pid,ledger,cities)
  if trace then for cityID in pairs(wanted)do local k=tostring(cityID);entryNote('CAPACITY_SET_CITY',pid,cityID,before[k],after[k])end end
  notify(pid,before,after);publish(pid,'SET')
 end
 -- Player turn boundary. Catches up turns the session did not see (a save made
 -- before activation); four steps saturate every entry.
 function d.Tick(pid)
  if not P.IsTestPlayer(pid)then return end
  local ledger=read(pid)
  local turn=turnNow()
  if ledger then
   if ledger.turn<turn then
    local before=live(pid,ledger);local cities=copy(before)
    local steps=math.min(M.MAX,turn-ledger.turn)
    for _=1,steps do for k,e in pairs(cities)do cities[k]=M.Advance(e)end end
    note('CAPACITY_TICK',{owner=pid,point='ADVANCE',ledgerTurn=ledger.turn,steps=steps})
    ledger.turn=turn
    local after=commit(pid,ledger,cities)
    if trace then for k,e in pairs(before)do entryNote('CAPACITY_TICK_CITY',pid,e.cityID,e,after[k])end end
    notify(pid,before,after)
   else note('CAPACITY_TICK',{owner=pid,point='CURRENT',ledgerTurn=ledger.turn})end
  else note('CAPACITY_TICK',{owner=pid,point='NO_LEDGER'})end
  publish(pid,'TICK',turn)
 end
 -- Window rows: every owned city with its allocation and current facts.
 function d.View(pid)
  local rows={}
  local cities=live(pid,read(pid),function(c,id,e)
   e=e or M.Empty(id)
   local row={cityID=id,name=c:GetName(),allocated=e.allocated,effective=e.effective,specialization='UNKNOWN',potential=0,active=0}
   local ok,f=pcall(shared.EffectiveFacts.Read,pid,c)
   if ok then row.specialization=f.specialization;row.potential=f.potential;row.active=f.active end
   rows[#rows+1]=row
   note('CAPACITY_VIEW_CITY',{owner=pid,city=row.cityID,specialization=row.specialization,potential=row.potential,
    active=row.active,allocated=row.allocated,effective=row.effective,residual=e.residual,readStatus=ok and 'OK' or d.Code(f)})
  end)
  local v={owner=pid,total=d.Pool(pid),used=used(cities),cities=rows}
  note('CAPACITY_VIEW',{owner=pid,capacityTotal=v.total,capacityUsed=v.used,cityCount=#rows})
  return v
 end
 local points=P.Field(Events,'GovernorPointsChanged')
 if points and points.Add then points.Add(function(pid)if P.IsTestPlayer(pid)then publish(pid,'GOVERNOR_POINTS')end end)end
 -- B568: every ownership hop removes the old owner's city (conquest, loyalty flip,
 -- Free City, gift; Native_Engine_Observations), so the HUD summary drops its
 -- allocation now instead of at the next turn. Summary only; the ledger is untouched.
 local removed=P.Field(Events,'CityRemovedFromMap')
 if removed and removed.Add then removed.Add(function(pid,cityID)
  if not P.IsTestPlayer(pid)then return end
  local ledger=read(pid);local e=ledger and ledger.cities[tostring(cityID)]
  note('CAPACITY_CITY_REMOVED',{owner=pid,city=cityID,tracked=e~=nil,allocated=e and e.allocated or 0,
   effective=e and e.effective or 0,residual=e and e.residual or 0})
  publish(pid,'CITY_REMOVED')
 end)end
 return d
end
