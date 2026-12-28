include('TimedProjects')
include('SafeCallbacks')
include('ResearchManuscriptModel')
-- Optional observer: deleting ResearchManuscriptDiagnostics.lua (and its modinfo
-- entry) leaves this tap inert. Production never reads anything back from it.
pcall(include,'ResearchManuscriptDiagnostics')
-- D0068 洞见突破 preparation: player manuscripts and the one-turn "研究手稿"
-- project. Same full-production-turn/FinishProgress primitive as Engineering Study.
SPCResearchManuscriptProjects={LEDGER='SPC_RESEARCH_MANUSCRIPTS_V1_'}
function SPCResearchManuscriptProjects.Start(P,shared)
 local M=SPCResearchManuscriptModel;local cp=M.Copy;local store=assert(shared.CityProgressionStore)
 local PROJECT='PROJECT_SPC_RESEARCH_MANUSCRIPT';local MARKER='BUILDING_SPC_RESEARCH_MANUSCRIPT_ACCESS'
 local LEDGER=SPCResearchManuscriptProjects.LEDGER
 local d={views={},syncAck={},revision=0,beginClosedTurns={},beginOpenTurns={}};shared.ResearchManuscript=d
 local ready,busy=false,false;local rounds=SPCTimedProjects.WorkSet(cp);local advance;local dirty,settling,interrupted,finishing,armed={},{},{},{},{}
 local function trace(stage,data)
  pcall(function()local D=SPCResearchManuscriptDiagnostics;if D and D.ENABLED then D.Record(P,stage,data)end end)
 end
 local function key(pid,id)return pid..':'..id end
 local function city(pid,id)return Players[pid] and Players[pid]:GetCities():FindID(id)end
 local function ref(c)return {owner=c:GetOwner(),cityID=c:GetID(),x=c:GetX(),y=c:GetY()}end
 local function same(a,b)
  if type(a)~='table' or type(b)~='table'then return a==b end
  for k,v in pairs(a)do if not same(v,b[k])then return false end end
  for k in pairs(b)do if a[k]==nil then return false end end;return true
 end
 local function code(e)return tostring(e):match('RMS_[A-Z_]+') or 'RMS_STATE_UNAVAILABLE'end
 local function mark(pid,id,qualificationOnly)if P.IsTestPlayer(pid) and type(id)=='number'then local k=key(pid,id);local old=dirty[k];dirty[k]={pid,id,qualificationOnly==true and (not old or old[3]==true)}end end
 local function markPlayer(pid,qualificationOnly)if P.IsTestPlayer(pid)then for _,c in Players[pid]:GetCities():Members()do mark(pid,c:GetID(),qualificationOnly)end end end
 local function wake(pid,id)rounds.Wake(pid,id);mark(pid,id)end
 local memo={} -- availability cache, see availability()
 -- Player ledger (Game property, one key per player).
 local function ledger(pid)
  local v=Game:GetProperty(LEDGER..pid)
  if v==nil then return M.NewLedger(),nil end
  -- One native observation supplies both the working copy and the CAS basis.
  return M.ValidateLedger(cp(v)),v
 end
 local function writeLedger(pid,old,value)
  M.ValidateLedger(value);assert(same(Game:GetProperty(LEDGER..pid),old),'RMS_LEDGER_STALE')
  P.SetProperty(Game,LEDGER..pid,cp(value));assert(same(Game:GetProperty(LEDGER..pid),value),'RMS_LEDGER_WRITE_UNCONFIRMED')
  memo[pid]=nil;d.revision=d.revision+1
 end
 -- Reserved manuscripts = this player's cities with a pending attempt. nil = unknown.
 local function reserved(pid)
  local n=0
  for _,c in Players[pid]:GetCities():Members()do
   if store.Owns(c)then
    local ok,s=pcall(store.ManuscriptState,pid,c)
    if not ok then return nil end
    if s.value and s.value.pending then n=n+1 end
   end
  end
  return n
 end
 -- One count per player per flush; any ledger or record write drops it.
 local function availability(pid)
  if memo[pid]~=nil then return memo[pid] or nil end
  local ok,l=pcall(ledger,pid);local r=ok and reserved(pid)
  local a=r and {earned=l.earned,spent=l.spent,reserved=r,available=M.Available(l,r)}
  memo[pid]=a or false;return a
 end
 local function publish(pid,id,v)
  local k=key(pid,id)
  if same(d.views[k],v)then return end;d.views[k]=v;d.revision=d.revision+1
  if v then trace('RESEARCH_MANUSCRIPT',{owner=pid,city=id,phase=v.stage,reason=v.reason,count=v.available,wanted=v.earned,
   completed=v.spent,reservation=v.reserved,taskStart=v.start,taskDue=v.start and v.start+1,readStatus=v.stage=='HELD' and 'PENDING' or 'VERIFIED'})end
 end
 local function safe(pid,id,fn)
  local ok,err=pcall(fn)
  if not ok then rounds.Block(pid,id);local old=d.views[key(pid,id)];publish(pid,id,{stage='HELD',reason=code(err),reference=old and old.reference,token=old and old.token})end
  return ok
 end
 local function read(pid,c,s)
  s=s or store.ManuscriptState(pid,c);local f=shared.EffectiveFacts.Read(pid,c)
  assert(f.token==s.token and f.owner==pid and f.cityID==c:GetID(),'RMS_REFERENCE_CHANGED')
  local known=f.activeStatus=='KNOWN' and not f.investmentPending
  return s,known,known and f.specialization=='RESEARCH' and f.active>=4
 end
 local function write(pid,c,s,v)
  memo[pid]=nil;store.WriteManuscript(pid,c,s.value,v)
  local actual=store.ManuscriptState(pid,c)
  assert(same(actual.value,v) and same(actual.reference,s.reference) and actual.token==s.token,'RMS_WRITE_UNCONFIRMED')
  return actual
 end
 local function queue(c)
  return SPCTimedProjects.Queue(P,c,PROJECT,function(target)
   local v=assert(ExposedMembers.SPC_ResearchManuscriptRead,'RMS_UI_NOT_READY')(c:GetOwner(),c:GetID())
   local matches=target==PROJECT and v.project==PROJECT or target~=PROJECT and (v.project==nil or v.project=='')
   assert(same(v.reference,ref(c)) and v.turn==Game.GetCurrentGameTurn() and matches,'RMS_QUEUE_REFERENCE');return v.size
  end,{read='RMS_QUEUE_UNKNOWN',unique='RMS_SINGLE_PROJECT_REQUIRED'})
 end
 -- Any reservation change can open or close access in this player's other cities.
 local function cancel(pid,c,s,why)
  local had=s.value and (s.value.pending or s.value.prepared)
  if had then s=write(pid,c,s,M.Cancel(s.value,why))end
  local k=key(pid,c:GetID());rounds.Forget(pid,c:GetID());interrupted[k]=nil;armed[k]=nil;mark(pid,c:GetID())
  if had then markPlayer(pid)end
  return s
 end
 local function audit(pid,id,qualificationOnly)
  local c=city(pid,id);local k=key(pid,id)
  if not qualificationOnly then rounds.Defer(pid,id)end
  if not c or c:GetOwner()~=pid then rounds.Forget(pid,id);publish(pid,id,nil);return end
  local ok,s,known,eligible=pcall(read,pid,c)
  -- B575 (Advisor C7): a confirmed loss is committed before the access marker is
  -- read or changed, so a marker failure cannot keep a lost round or Prepared alive.
  if ok and known and not eligible and s.value and (s.value.pending or s.value.prepared)then
   trace('RESEARCH_MANUSCRIPT_LOSS_FIRST',{owner=pid,city=id,pending=s.value.pending~=nil,prepared=s.value.prepared~=nil})
   s=cancel(pid,c,s,interrupted[k] and s.value.pending and 'RMS_PRODUCTION_INTERRUPTED' or 'RMS_QUALIFICATION_LOST')
  end
  local a=availability(pid)
  local p=ok and s.value and s.value.pending
  local prepared=ok and s.value and s.value.prepared
  local allowed=ok and known and eligible and not prepared and a~=nil and (p~=nil or a.available>0)
  local row=assert(P.Info('Buildings',MARKER),'RMS_ACCESS_DEFINITION');local b=c:GetBuildings()
  local has=P.HasBuilding(b,row.Index);assert(type(has)=='boolean','RMS_ACCESS_UNKNOWN')
  -- UNKNOWN retains an existing access marker only; it never grants access or
  -- cancels a confirmed round by changing the engine's prerequisite underneath it.
  if not ok or not known or (eligible and a==nil)then allowed=has end
  if has~=allowed then
   if allowed then P.CreateBuilding(c:GetBuildQueue(),row.Index)else P.RemoveBuilding(b,row.Index)end
   assert(P.HasBuilding(b,row.Index)==allowed,'RMS_ACCESS_UNCONFIRMED')
  end
  if not ok then error(s)end
  if prepared and known and not eligible then s=cancel(pid,c,s,'RMS_QUALIFICATION_LOST');prepared=nil end
  if p then
   rounds.Track(pid,id,p.stage)
   if interrupted[k]then s=cancel(pid,c,s,'RMS_PRODUCTION_INTERRUPTED');p=nil
   elseif known and not eligible then s=cancel(pid,c,s,'RMS_QUALIFICATION_LOST');p=nil
   elseif known and p.stage=='ACTIVE'and not qualificationOnly and rounds.CanRead(pid,id)then
    local _,matches=queue(c)
    if not matches and p.stage=='ACTIVE'then s=cancel(pid,c,s,'RMS_PRODUCTION_INTERRUPTED');p=nil end
   end
  else rounds.Forget(pid,id)end
  if p and not known then rounds.Block(pid,id)end
  local stage,why
  if p then stage,why=p.stage,p.reason
  elseif prepared then stage,why='INELIGIBLE','RMS_ALREADY_PREPARED'
  elseif not eligible then stage,why='INELIGIBLE','RMS_ACTIVE_IV_REQUIRED'
  elseif a and a.available<=0 then stage,why='INELIGIBLE','RMS_NO_MANUSCRIPT'
  else stage,why='AVAILABLE','RMS_SELECT_PROJECT'end
  if not known or a==nil then stage='HELD';why=not known and 'RMS_QUALIFICATION_UNKNOWN' or 'RMS_MANUSCRIPTS_UNKNOWN'end
  if p and p.stage=='ACTIVE'and not rounds.CanRead(pid,id)then stage='HELD';why='RMS_RELATED_FACT_REQUIRED'end
  local last=s.value and s.value.last
  local completedID=prepared and prepared.id or 0
  local cancelledID=not p and not prepared and last and last.id or 0
  publish(pid,id,{stage=stage,reason=why,prepared=prepared and true or false,seq=prepared and prepared.seq,start=p and p.start,
   earned=a and a.earned,spent=a and a.spent,reserved=a and a.reserved,available=a and a.available,
   reference=s.reference,token=s.token,completedID=completedID,completedTurn=prepared and prepared.turn,cancelledID=cancelledID})
 end
 local function initialize()
  if ready then return true end
  local status=store.HistoryStartStatus();if status=='WAITING' or status=='HELD'then return false end
  ready=true;for pid in pairs(Players)do markPlayer(pid)end;return true
 end
 function d.Flush()
  if busy or not initialize()then return end;busy=true;memo={}
  local work=dirty;dirty={};for _,v in pairs(work)do safe(v[1],v[2],function()audit(v[1],v[2],v[3])end)end
  busy=false
  for _,v in pairs(rounds.TakeRecovery())do advance(v[1],false,v[2])end
 end
 function d.Refresh(pid,id)wake(pid,id);d.Flush()end
 local function beginWindow(pid,turn)
  if turn~=Game.GetCurrentGameTurn()or d.beginClosedTurns[pid]==turn then return false end
  local ok,active=pcall(function()return Players[pid]:IsTurnActive()end)
  return ok and active==true and turn==Game.GetCurrentGameTurn()and d.beginClosedTurns[pid]~=turn
 end
 function d.Request(pid,p)
  if not initialize() or busy or not P.IsTestPlayer(pid) or type(p.CityID)~='number'then return end
  if not beginWindow(pid,p.StartTurn)then return end
  rounds.Wake(pid,p.CityID);memo={}
  safe(pid,p.CityID,function()
   local c=assert(city(pid,p.CityID),'RMS_CITY_UNKNOWN');local s,known,eligible=read(pid,c)
   if interrupted[key(pid,p.CityID)]then cancel(pid,c,s,'RMS_PRODUCTION_INTERRUPTED');s,known,eligible=read(pid,c)end
   local prior=s.value and s.value.pending
   local due=prior and SPCTimedProjectModel.Boundary(prior.start,prior.ended,Game.GetCurrentGameTurn(),false)=='DUE'
   advance(pid,false,p.CityID) -- confirmed interruption wins before DUE/missed normalization
   c=assert(city(pid,p.CityID),'TIMED_ENTRY_CITY_CHANGED');s,known,eligible=read(pid,c)
   if due then return end -- old completion needs a distinct new queue/selection proof
   assert(known and eligible,'RMS_ENTRY_UNKNOWN')
   assert(p.StartTurn==Game.GetCurrentGameTurn(),'RMS_START_STALE')
   local q,matches=queue(c);assert(matches,'RMS_PROJECT_NOT_CURRENT');assert(type(P.Field(q,'FinishProgress'))=='function','RMS_FINISH_UNAVAILABLE')
   if s.value and s.value.pending then assert(s.value.pending.stage=='ACTIVE','RMS_ABANDON_REQUIRED');return end
   assert(not (s.value and s.value.prepared),'RMS_ALREADY_PREPARED')
   local a=assert(availability(pid),'RMS_MANUSCRIPTS_UNKNOWN');assert(a.available>0,'RMS_NO_MANUSCRIPT')
   if not beginWindow(pid,p.StartTurn)then mark(pid,p.CityID);return end
   write(pid,c,s,M.Begin(s.value,s.token,s.reference,p.StartTurn));markPlayer(pid)
  end);d.Flush()
 end
 local function completion(pid,id,index)
  if not ready or not P.IsTestPlayer(pid)then return end
  local row=P.Info('Projects',index);if not row or row.ProjectType~=PROJECT then return end
  local k=key(pid,id);if settling[k]then return end;settling[k]=true
  safe(pid,id,function()
   local c=assert(city(pid,id),'RMS_CITY_UNKNOWN');local s,known,eligible=read(pid,c);local p=s.value and s.value.pending
   if not p then return end
   if known and not eligible then cancel(pid,c,s,'RMS_QUALIFICATION_LOST');return end
   if p.stage=='HELD'then return end
   local now=Game.GetCurrentGameTurn()
   if not known or not p.ended or now~=p.start+1 or (p.stage=='CALLING' and armed[k]~=p.id)then
    armed[k]=nil;interrupted[k]=nil;write(pid,c,s,M.Hold(s.value,'RMS_COMPLETION_UNCONFIRMED'));mark(pid,id);return
   end
   if p.stage=='ACTIVE'then local _,matches=queue(c);assert(not matches,'RMS_COMPLETION_NOT_EXITED')end
   armed[k]=nil -- no replay after ambiguous Store commit or native reentry
   -- Spend first: a failed city write then loses this manuscript rather than granting a free one.
   local current,old=ledger(pid);local spent,seq=M.Spend(current)
   writeLedger(pid,old,spent)
   write(pid,c,s,M.Complete(s.value,p.id,now,seq));rounds.Forget(pid,id);interrupted[k]=nil;markPlayer(pid)
   trace('RESEARCH_MANUSCRIPT_PREPARED',{owner=pid,city=id,count=seq,wanted=spent.earned,completed=spent.spent})
  end)
  settling[k]=nil
 end
 advance=function(pid,ending,onlyID)
  if not initialize() or busy or not P.IsTestPlayer(pid)then return end
  for _,v in pairs(rounds.Active())do if v[1]==pid and (onlyID==nil or v[2]==onlyID)and rounds.Runnable(pid,v[2])then safe(pid,v[2],function()
   local c=assert(city(pid,v[2]),'RMS_CITY_UNKNOWN');local s=store.ManuscriptState(pid,c);local p=s.value and s.value.pending
   if not p or p.stage~='ACTIVE'then rounds.Track(pid,v[2],p and p.stage);return end
   local _,known,eligible=read(pid,c,s)
   if known and not eligible then cancel(pid,c,s,'RMS_QUALIFICATION_LOST');return end
   if not known then rounds.Block(pid,v[2]);return end
   if not rounds.Runnable(pid,v[2])then return end
   local q,matches=queue(c)
   if not rounds.Runnable(pid,v[2])then return end
   if not matches and p.stage=='ACTIVE'then cancel(pid,c,s,'RMS_PRODUCTION_INTERRUPTED');return end
   if p.stage~='ACTIVE'then return end
   local now=Game.GetCurrentGameTurn()
   local boundary=SPCTimedProjectModel.Boundary(p.start,p.ended,now,ending)
   if boundary=='END'then if not p.ended then write(pid,c,s,M.EndTurn(s.value,now))end
   elseif boundary=='DUE'or boundary=='MISSED'then
    if boundary=='MISSED'then cancel(pid,c,s,'RMS_FULL_TURN_UNCONFIRMED')
    else
     assert(type(P.Field(q,'FinishProgress'))=='function','RMS_FINISH_UNAVAILABLE')
     write(pid,c,s,M.Calling(s.value,now))
     local k=key(pid,v[2]);armed[k]=p.id;finishing[k]=true
     local ok,err=pcall(q.FinishProgress,q);finishing[k]=nil;mark(pid,v[2]);assert(ok,'RMS_NATIVE_FINISH_FAILED')
    end
   end
  end)end end;d.Flush()
 end
 function d.Sync(pid,id,token)
  if not P.IsTestPlayer(pid)or type(id)~='number'or not city(pid,id)then return end
  if not initialize()then return end
  d.Refresh(pid,id);advance(pid,false,id)
  if type(token)=='string'then d.syncAck[key(pid,id)]=token end
 end
 local function production(pid,id)
  if not ready or not P.IsTestPlayer(pid)then return end
  local k=key(pid,id)
  rounds.Wake(pid,id)
  if rounds.Has(pid,id)and not settling[k]then safe(pid,id,function()
   local c=assert(city(pid,id),'RMS_CITY_UNKNOWN');local s,known,eligible=read(pid,c);local p=s.value and s.value.pending
   if p and known and not eligible then cancel(pid,c,s,'RMS_QUALIFICATION_LOST')
   elseif p and not known then rounds.Block(pid,id)
   elseif p then
    local _,matches=queue(c)
    if not matches and p.stage=='ACTIVE'then interrupted[k]=true
    elseif not matches and (p.stage=='HELD' or p.stage=='CALLING' and not finishing[k])then cancel(pid,c,s,'RMS_ABANDONED')end
   end
  end)end;mark(pid,id)
 end
 -- +1 manuscript per Great Scientist activation (each charge fires its own event).
 local scientist=P.Info('GreatPersonClasses','GREAT_PERSON_CLASS_SCIENTIST')
 local function activated(owner,unitID,classID,individualID)
  if not scientist or classID~=scientist.Index or not P.IsTestPlayer(owner)then return end
  local ok,err=pcall(function()
   local current,old=ledger(owner);local value=M.Earn(current,1)
   writeLedger(owner,old,value);markPlayer(owner)
   trace('RESEARCH_MANUSCRIPT_EARNED',{owner=owner,eventUnit=unitID,eventIndex=individualID,wanted=value.earned,completed=value.spent})
  end)
  if not ok then SPCSafeCallbacks.Record(shared,'ResearchManuscript:activation',err)
   trace('RESEARCH_MANUSCRIPT_EARN_FAILED',{owner=owner,eventUnit=unitID,reason=code(err)})end
  d.Flush()
 end
 -- D0068 洞见突破. Each completed tech A checks its direct successors B: other
 -- prerequisites done, Eureka triggered, B incomplete and researchable. One B (random
 -- when several) is completed and the earliest Prepared city is spent, spend first.
 -- One completion gives at most one breakthrough; B's own completion is a new A.
 local NOTICE='NOTIFICATION_SPC_INSIGHT_BREAKTHROUGH'
 local successors,prereqs={},{}
 do
  -- B569: the prerequisite catalog is required. A missing table or an unresolved row is a
  -- broken catalog, not "no successors"; a technology with no successors stays ordinary.
  local rows=assert(P.Field(GameInfo,'TechnologyPrereqs'),'RMS_TECH_CATALOG_UNAVAILABLE')
  for row in rows()do
   local b,a=P.Info('Technologies',row.Technology),P.Info('Technologies',row.PrereqTech)
   assert(a and b,'RMS_TECH_CATALOG_UNRESOLVED')
   successors[a.Index]=successors[a.Index] or {};table.insert(successors[a.Index],b.Index)
   prereqs[b.Index]=prereqs[b.Index] or {};table.insert(prereqs[b.Index],a.Index)
  end
 end
 local seen,granting,work,draining={},{},{},false
 local function candidates(pid,techs,a)
  local out={}
  for _,b in ipairs(successors[a] or {})do
   local ok=not granting[key(pid,b)] and not techs:HasTech(b) and techs:HasBoostBeenTriggered(b) and techs:CanResearch(b)
   if ok then for _,x in ipairs(prereqs[b])do if not techs:HasTech(x)then ok=false;break end end end
   if ok then table.insert(out,b)end
  end
  table.sort(out);return out
 end
 -- Earliest Prepared city. Confirmed loss cancels; an undecidable city keeps its
 -- preparation. B569 (Advisor C2): only a proven-eligible FIFO head may spend. If the
 -- head cannot be decided, nothing is spent and no later city is promoted.
 local function earliest(pid)
  local best
  for _,c in Players[pid]:GetCities():Members()do if store.Owns(c)then
   local s=store.ManuscriptState(pid,c);local p=s.value and s.value.prepared
   if p then
    local ok,_,known,eligible=pcall(read,pid,c,s)
    if ok and known and not eligible then cancel(pid,c,s,'RMS_QUALIFICATION_LOST')
    elseif not best or p.seq<best.seq then
     best={city=c,state=s,seq=p.seq,eligible=ok and known and eligible,
      reason=not ok and code(_) or not known and 'RMS_QUALIFICATION_PENDING' or nil,err=not ok and _ or nil}
    end
   end
  end end
  return best
 end
 local function notify(pid,c,b)
  local row=P.Info('Technologies',b)
  -- Located at the city like the official city notifications: an unlocated second
  -- notification of the same type in one turn was observed to be dropped (S1185).
  NotificationManager.SendNotification(pid,DB.MakeHash(NOTICE),Locale.Lookup('LOC_SPC_NOTIFICATION_INSIGHT_BREAKTHROUGH_MESSAGE'),
   Locale.Lookup('LOC_SPC_NOTIFICATION_INSIGHT_BREAKTHROUGH_SUMMARY',Locale.Lookup(c:GetName()),Locale.Lookup(row.Name)),c:GetX(),c:GetY())
 end
 local function breakthrough(pid,a)
  local techs=Players[pid]:GetTechs();local list=candidates(pid,techs,a)
  if #list==0 then trace('RESEARCH_BREAKTHROUGH_CHECK',{owner=pid,eventIndex=a,count=0,reason='RMS_NO_CANDIDATE'});return end
  local best=earliest(pid)
  if not best then trace('RESEARCH_BREAKTHROUGH_CHECK',{owner=pid,eventIndex=a,count=#list,reason='RMS_NOT_PREPARED'});return end
  if not best.eligible then
   -- This completion's breakthrough is lost (Owner 2026-12-17); no replay record.
   if best.err then SPCSafeCallbacks.Record(shared,'ResearchManuscript:head',best.err)end
   trace('RESEARCH_BREAKTHROUGH_CHECK',{owner=pid,city=best.city:GetID(),eventIndex=a,count=#list,wanted=best.seq,reason='RMS_HEAD_UNDECIDED',readStatus=best.reason})
   return
  end
  local b=list[#list>1 and Game.GetRandNum(#list,'SPC Insight Breakthrough')+1 or 1]
  local c=best.city
  write(pid,c,best.state,M.Consume(best.state.value));granting[key(pid,b)]=true;markPlayer(pid)
  techs:SetResearchProgress(b,techs:GetResearchCost(b))
  local done=techs:HasTech(b)
  local sent,err=pcall(notify,pid,c,b)
  trace('RESEARCH_BREAKTHROUGH',{owner=pid,city=c:GetID(),eventIndex=a,expectedNumber=b,count=#list,wanted=best.seq,completed=done,
   writeStatus=sent and 'NOTIFIED' or 'NOTIFY_FAILED',reason=not sent and code(err) or nil})
  if not sent then SPCSafeCallbacks.Record(shared,'ResearchManuscript:notification',err)end
 end
 local function researched(pid,tech,canceled)
  if canceled==true or type(tech)~='number' or not P.IsTestPlayer(pid) or not initialize()then return end
  local k=key(pid,tech);granting[k]=nil
  if seen[k]then trace('RESEARCH_BREAKTHROUGH_DUPLICATE',{owner=pid,eventIndex=tech});return end
  seen[k]=true;table.insert(work,{pid,tech})
  if draining then return end -- a breakthrough completed synchronously: queued, not nested
  draining=true
  while #work>0 do
   local w=table.remove(work,1);local ok,e=pcall(breakthrough,w[1],w[2])
   if not ok then SPCSafeCallbacks.Record(shared,'ResearchManuscript:breakthrough',e)
    trace('RESEARCH_BREAKTHROUGH_FAILED',{owner=w[1],eventIndex=w[2],reason=code(e),errorCode=tostring(e):sub(1,160)})end
  end
  draining=false;d.Flush()
 end
 -- Presentation only: manuscript total and current reservations, or nil if unknown.
 function d.Summary(pid)if P.IsTestPlayer(pid)then memo[pid]=nil;return availability(pid)end end
 local function hook(n,f)local e=P.Field(Events,n);if e and e.Add then e.Add(f)end end
 hook('UnitGreatPersonActivated',activated);hook('ResearchCompleted',researched)
 hook('CityProjectCompleted',completion);hook('CityProductionChanged',production);hook('CityProductionQueueChanged',production)
 hook('GameCoreEventPublishComplete',d.Flush)
 hook('PlayerTurnDeactivated',function(pid)
  if P.IsTestPlayer(pid)then d.beginClosedTurns[pid]=Game.GetCurrentGameTurn();d.beginOpenTurns[pid]=nil end
  d.Flush();advance(pid,true)
 end)
 hook('PlayerTurnActivated',function(pid)
  if P.IsTestPlayer(pid)then d.beginClosedTurns[pid]=nil;d.beginOpenTurns[pid]=Game.GetCurrentGameTurn()end
  d.Flush();advance(pid,false)
 end)
 -- B575 (Advisor C3): a changed city holding Prepared is checked here, once, like an
 -- ordered round, so IV->III->IV before the next publish still loses it (D0073).
 local function preparedChanged(p,cities)
  if type(cities)~='table' then return end
  for _,id in ipairs(cities)do local c=city(p,id)
   if c and store.Owns(c) and not rounds.Has(p,id)then
    local ok,s=pcall(store.ManuscriptState,p,c)
    if ok and s.value and s.value.prepared then
     trace('RESEARCH_MANUSCRIPT_PREPARED_CAPACITY',{owner=p,city=id})
     safe(p,id,function()audit(p,id,true)end)
    end
   end
  end
 end
 shared.NativeFacts.OnCapacity(function(pid,cities)
  if P.IsTestPlayer(pid) and type(cities)=='table' then
   -- B577 (Advisor S9): changed cities only; a cancelled round marks the player itself.
   for _,id in ipairs(cities)do
    if rounds.Has(pid,id)then safe(pid,id,function()audit(pid,id,true)end)end;mark(pid,id,true)
   end
   preparedChanged(pid,cities);return
  end
  for p in pairs(Players)do if P.IsTestPlayer(p) and (type(pid)~='number' or pid<0 or p==pid)then
   for _,v in pairs(rounds.All())do if v[1]==p then safe(p,v[2],function()audit(p,v[2],true)end)end end
   if p==pid then preparedChanged(p,cities)end;markPlayer(p,true)
  end end
 end)
 hook('CityInitialized',wake);hook('CityRemovedFromMap',function(pid,id)wake(pid,id);markPlayer(pid)end)
 hook('LoadScreenClose',function()initialize();for pid in pairs(Players)do markPlayer(pid)end;d.Flush();for pid in pairs(Players)do advance(pid,false)end end)
 store.RegisterExit('ResearchManuscript',function(c,loss)
  store.RemoveOwned(c,loss,{MARKER})
  for k,v in pairs(d.views)do if v.reference and v.reference.owner==loss.origin.owner
   and v.reference.x==loss.origin.x and v.reference.y==loss.origin.y then
   rounds.Forget(v.reference.owner,v.reference.cityID);dirty[k]=nil;interrupted[k]=nil;armed[k]=nil;publish(v.reference.owner,v.reference.cityID,nil)
  end end
  memo={};markPlayer(loss.origin.owner) -- a released reservation reopens other cities
 end)
 store.RegisterReturn('ResearchManuscript',function(pid,c)wake(pid,c:GetID())end)
 if shared.FactChanges then shared.FactChanges.RegisterConsumer('ResearchManuscript',function(e)wake(e.player,e.city)end,{kinds={'IDENTITY','POTENTIAL','ACTIVE'}})end
 if shared.TimedProjectReaders then shared.TimedProjectReaders.Attach('ResearchManuscript',d)end
end
