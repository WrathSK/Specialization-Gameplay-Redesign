-- B394 optional observer: deleting/disabling its module leaves this tap inert.
pcall(include,'CultureDiagnostics')
if include and not SPCSafeCallbacks then include('SafeCallbacks')end -- B576: first-cause log
local function cultureObserve(point,build)
 pcall(function()
  local d=SPCCultureDiagnostics
  if d and d.ENABLED then d.Emit('CULTURE_GP',point,build)end
 end)
end
include('RuntimeWork')
-- Declared native cause owner. No fact values, native handles or persisted state.
SPCNativeFacts={}
function SPCNativeFacts.New(P,shared)
 local d={errors={}};shared.NativeFacts=d
 local function enabled(pid)return P.IsTestPlayer(pid)end
 local function valid(v)return type(v)=='number' and v>=0 and v<2147483648 and v%1==0 end
 local function mark(scope,cause,kind)
  scope=type(scope)=='table' and scope or {}
  local owner=valid(scope.player) and scope.player or nil
  local city=owner and valid(scope.city) and scope.city or nil
  local function emit(pid,cid)
   -- A failed queue/observer must never leave an old transaction credential live.
   shared.FactChanges.InvalidateCommitted(pid,cid,{kind})
   shared.FactChanges.Emit({owner=pid,cityID=cid,kinds={kind},cause=cause})
   -- Reuse the existing eligibility decision;no second identity/native read.
   if kind=='WORKERS'then cultureObserve('WORKER_CAUSE',function()return {owner=pid,city=cid,eventOwner=scope.player,reason=cause}end)end
  end
  if owner~=nil then
   if enabled(owner)then emit(owner,city)end
  else
   -- Existing consumers require an owner. Resolve supported participants once,
   -- never invent player zero or enumerate their cities on a dirty notification.
   local failed,why=false,nil
   for pid in pairs(Players)do
    local ok,err=pcall(function()if enabled(pid)then emit(pid)end end)
    if not ok then failed=true;why=err end
   end
   if failed then error(why or 'NATIVE_ROLE_MARK_FAILED',0)end
  end
 end
 local function guarded(slot,scope,cause,kind)
  local ok,err=pcall(mark,scope,cause,kind)
  if not ok then SPCSafeCallbacks.Record(shared,'NativeFacts:'..slot,err)
   local safe,text=pcall(tostring,err);d.errors[slot]=safe and text:sub(1,180) or 'NATIVE_FACT_MARK_FAILED'end
  return ok
 end
 function d.Workers(scope,cause)
  assert(cause=='NATIVE_WORKER_CHANGED' or cause=='NATIVE_FOCUS_CHANGED'
   or cause=='UI_WORKERS_DIRTY' or cause=='UI_FACTS_DIRTY','WORKER_CAUSE_UNKNOWN')
  return guarded('WORKERS',scope,cause,'WORKERS')
 end
 SPCRuntimeWork.TargetHook(P,Events,'CityWorkerChanged',function(scope)d.Workers(scope,'NATIVE_WORKER_CHANGED')end)
 local focus=P.Field(Events,'CityFocusChanged')
 if focus and focus.Add then focus.Add(function(pid)
  -- Current evidence establishes the owner, not a narrower second argument.
  local scope={player=valid(pid) and pid or nil}
  if P.Observe then pcall(P.Observe,'dispatch','CityFocusChanged')end
  pcall(SPCRuntimeWork.NoteScope,P,Events,scope)
  d.Workers(scope,'NATIVE_FOCUS_CHANGED')
 end)end
 -- B566: management capacity replaces the governor gate. The capacity owner calls
 -- this after a committed effective change; listeners re-audit ordered work.
 local capacityListeners={}
 function d.OnCapacity(fn)assert(type(fn)=='function','CAPACITY_LISTENER_INVALID');capacityListeners[#capacityListeners+1]=fn end
 function d.Capacity(pid,cities)
  for _,cid in ipairs(cities)do guarded('CAPACITY',{player=pid,city=cid},'CAPACITY_CHANGED','ACTIVE')end
  for _,fn in ipairs(capacityListeners)do
   local ok,err=pcall(fn,pid,cities)
   if not ok then SPCSafeCallbacks.Record(shared,'NativeFacts:CAPACITY_LISTENER',err) -- B576: each listener's own cause
    local safe,text=pcall(tostring,err);d.errors.CAPACITY_LISTENER=safe and text:sub(1,180) or 'CAPACITY_LISTENER_FAILED'end
  end
 end
 return d
end
