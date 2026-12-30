-- B394 optional observer: deleting/disabling its module leaves this tap inert.
pcall(include,'CultureDiagnostics')
local function cultureObserve(point,build)
 pcall(function()
  local d=SPCCultureDiagnostics
  if d and d.ENABLED then d.Emit('CULTURE_GP',point,build)end
 end)
end
include('TimedProjects')
include('RuntimeWork')
-- P0-M: real production/timer/history. DialogueEffects owns derived yield projection.
include('DialogueProjectModel')
SPCDialogueProjects={}
function SPCDialogueProjects.Start(P,shared)
 local M=SPCDialogueProjectModel;local cp=M.Copy;local store=assert(shared.CityProgressionStore)
 local PROJECT='PROJECT_SPC_ERA_DIALOGUE';local MARKER='BUILDING_SPC_ERA_DIALOGUE_ACCESS'
 local d={views={},syncAck={},revision=0,beginClosedTurns={},beginOpenTurns={}};shared.DialogueProjects=d
 local ready,busy=false,false;local rounds=SPCTimedProjects.WorkSet(cp);local advance;local dirty,settling,interrupted,finishing,armed={},{},{},{},{};local lastEra
 local function key(pid,id)return tostring(pid)..':'..tostring(id)end
 -- B395: owner readiness follows confirmed Store readiness, not a possibly missed UI Sync/load.
 -- Repeated explicit causes are O(1) after initialization; no idle recovery scan.
 function d.IsReady()return ready end
 local function initialize()
  if ready then return true end
  local ok,status=pcall(function()return store.HistoryStartStatus()end)
  if not ok or (status~='FRESH' and status~='EXISTING')then return false end
  ready=true;return true
 end
 local function city(pid,id)return Players[pid] and Players[pid]:GetCities():FindID(id)end
 local function ref(c)return {owner=c:GetOwner(),cityID=c:GetID(),x=c:GetX(),y=c:GetY()}end
 local function same(a,b)
  if type(a)~=type(b)then return false end;if type(a)~='table'then return a==b end
  for k,v in pairs(a)do if not same(v,b[k])then return false end end
  for k in pairs(b)do if a[k]==nil then return false end end;return true
 end
 local function era()
  local ok,row=pcall(function()return P.Info('Eras',Game.GetEras():GetCurrentEra())end)
  local value
  if ok and row and row.EraType then value=row.EraType
  else value=assert(ExposedMembers.SPC_DialogueGameEra,'游戏时代接口未就绪')()end
  assert(type(value)=='string'and #value>0,'游戏时代读数未确认')
  return value
 end
 local function mark(pid,id,qualificationOnly)
  if P.IsTestPlayer(pid) and type(id)=='number' then local k=key(pid,id);local old=dirty[k];dirty[k]={pid,id,qualificationOnly==true and (not old or old[3]==true)}end
 end
 local function markPlayer(pid,qualificationOnly)
  if not P.IsTestPlayer(pid)then return end
  for _,c in Players[pid]:GetCities():Members()do mark(pid,c:GetID(),qualificationOnly)end
 end
 local function wake(pid,id)rounds.Wake(pid,id);mark(pid,id)end
 local function publish(pid,id,v)
  local k=key(pid,id)
  if not same(d.views[k],v)then d.views[k]=v;d.revision=d.revision+1 end
 end
 local function read(pid,c,s)
  s=s or store.DialogueState(pid,c);local f=shared.EffectiveFacts.Read(pid,c)
  assert(f.token==s.token and f.owner==pid and f.cityID==c:GetID(),'城市专业引用不一致')
  local known=f.specialization~='CULTURE' or f.activeStatus=='KNOWN'and not f.investmentPending
  return s,f,known,known and f.specialization=='CULTURE' and f.active>=3
 end
 local function write(pid,c,s,v)
  store.WriteDialogue(pid,c,s.value,v)
  local actual=store.DialogueState(pid,c)
  assert(same(actual.value,v) and same(actual.reference,s.reference) and actual.token==s.token,'对话写入或引用未确认')
  return actual
 end
 local function queue(c)
  return SPCTimedProjects.Queue(P,c,PROJECT,function(target)
   local v=assert(ExposedMembers.SPC_DialogueProjectRead,'队列读取未就绪')(c:GetOwner(),c:GetID(),false)
   local matches=target==PROJECT and v.project==PROJECT or target~=PROJECT and (v.project==nil or v.project=='')
   assert(same(v.reference,ref(c)) and v.turn==Game.GetCurrentGameTurn() and matches,'队列引用不一致');return v.size
  end,{read='当前生产不可读',unique='时代对话必须为唯一当前生产目标'})
 end
 local function cancel(pid,c,s,reason)
  if s.value and s.value.pending then write(pid,c,s,M.Cancel(s.value,reason))end
  rounds.Forget(pid,c:GetID());interrupted[key(pid,c:GetID())]=nil;armed[key(pid,c:GetID())]=nil;mark(pid,c:GetID())
 end
 local function safe(pid,id,fn)
  local ok,why=pcall(fn)
  if not ok then
   cultureObserve('DIALOGUE_SAFE_FAILED',function()local e=SPCCultureDiagnostics.Error(why);e.owner=pid;e.city=id;return e end)
   rounds.Block(pid,id)
   local old=d.views[key(pid,id)]
   publish(pid,id,{stage='HELD',reference=old and old.reference,token=old and old.token,reason=tostring(why):gsub('^.-:%d+: ',''):sub(1,180)})
  end
  return ok
 end
 local function audit(pid,id,qualificationOnly)
  local c=city(pid,id);local k=key(pid,id)
  if not qualificationOnly then rounds.Defer(pid,id)end
  if not c or c:GetOwner()~=pid then rounds.Forget(pid,id);publish(pid,id,nil);return end
  -- Let safe() hold this city on a failed read before touching the era or marker.
  local s,_,known,eligible=read(pid,c)
  -- B575 (Advisor C7): a confirmed loss is committed before the access marker or era
  -- is read, so a marker failure cannot hold a lost round until qualification returns.
  if known and not eligible and s.value and s.value.pending then
   cultureObserve('DIALOGUE_LOSS_FIRST',function()return {owner=pid,city=id,interrupted=interrupted[k]==true}end)
   cancel(pid,c,s,interrupted[k] and '生产已中断；本轮取消，未消耗时代机会' or '资格已失效；本轮取消，未消耗时代机会')
   s=store.DialogueState(pid,c)
  end
  local eOK,e=pcall(era)
  -- Independent reliable negatives withdraw; a required UNKNOWN preserves the
  -- installed marker but cannot grant access or qualify Request/completion.
  local allowed
  if known and not eligible or eOK and s.value and s.value.used[e]then allowed=false
  elseif known and eligible and eOK then allowed=true end
  local row=assert(P.Info('Buildings',MARKER),'时代对话入口定义缺失');local buildings=c:GetBuildings()
  local has=P.HasBuilding(buildings,row.Index);assert(type(has)=='boolean','项目入口状态不可读')
  if allowed~=nil and has~=allowed then
   if allowed then P.CreateBuilding(c:GetBuildQueue(),row.Index)else P.RemoveBuilding(buildings,row.Index)end
   assert(P.HasBuilding(buildings,row.Index)==allowed,'项目入口更新未确认')
  end
  if not eOK then error(e)end
  local v=s.value;local p=v and v.pending
  if p then
   rounds.Track(pid,id,p.stage)
   if interrupted[k] then cancel(pid,c,s,'生产已中断；本轮取消，未消耗时代机会');v=store.DialogueState(pid,c).value;p=nil
   elseif known and not eligible then cancel(pid,c,s,'资格已失效；本轮取消，未消耗时代机会');v=store.DialogueState(pid,c).value;p=nil
   elseif known and p.stage=='ACTIVE'and not qualificationOnly and rounds.CanRead(pid,id)then
    local _,matches=queue(c)
    if not matches and p.stage=='ACTIVE' then cancel(pid,c,s,'已改选生产；本轮取消，重新开始需完整一回合');v=store.DialogueState(pid,c).value;p=nil end
   end
  else rounds.Forget(pid,id)end
  if p and not known then rounds.Block(pid,id)end
  local stage=p and p.stage or (v and v.used[e] and 'USED' or eligible and 'AVAILABLE' or 'INELIGIBLE')
  local reason=p and p.reason or (stage=='USED' and '本游戏时代已成功；不可重复' or stage=='AVAILABLE' and '从城市生产列表选择时代对话' or '需要文化身份及ACTIVE III')
  if not known then stage='HELD';reason='当前资格尚不可确认；未清除历史，也不完成项目'
  elseif not p and v and v.last and stage=='AVAILABLE' then reason=v.last.reason..'；可重新选择'end
  local reasonCode
  if p and p.stage=='ACTIVE'and not rounds.CanRead(pid,id)then
   stage='HELD';reasonCode='DIALOGUE_RELATED_FACT_REQUIRED'
   reason='当前资格或生产未确认；等待相关事件，不完成项目'
  end
  local lastGain,lastX,completedID,completedTurn=nil,nil,0,nil
  if v then for _,r in pairs(v.used)do
   if r.id>completedID then completedID=r.id;completedTurn=r.completed end
   if v.last and r.id==v.last.id then lastGain=r.gain;lastX=r.x end
  end end
  local cancelledID=not p and v and v.last and v.last.id>completedID and v.last.id or 0
  publish(pid,id,{stage=stage,reason=reason,reasonCode=reasonCode,start=p and p.start,era=p and p.era or e,total=v and v.total or 0,
   used=v and v.used[e]~=nil or false,x=lastX,gain=lastGain,reference=s.reference,token=s.token,completedID=completedID,completedTurn=completedTurn,cancelledID=cancelledID})
 end
 function d.Flush()
  if not ready or busy then return end;busy=true
  local work=dirty;dirty={}
  for _,v in pairs(work)do safe(v[1],v[2],function()audit(v[1],v[2],v[3])end)end
  busy=false
  for _,v in pairs(rounds.TakeRecovery())do advance(v[1],false,v[2])end
 end
 function d.RefreshAccess(pid,id)
  wake(pid,id);d.Flush()
 end
 function d.Refresh(pid,id)
  d.RefreshAccess(pid,id)
  if shared.DialogueEffects then shared.DialogueEffects.Audit({player=pid,city=id})end
 end
 function d.Sync(pid,id,token)
  if not P.IsTestPlayer(pid) or type(id)~='number' or not city(pid,id)then return end
  if not initialize()then return end
  d.Refresh(pid,id);advance(pid,false,id)
  if type(token)=='string' then d.syncAck[key(pid,id)]=token end
 end
 local function beginWindow(pid,turn)
  if turn~=Game.GetCurrentGameTurn()or d.beginClosedTurns[pid]==turn then return false end
  local ok,active=pcall(function()return Players[pid]:IsTurnActive()end)
  return ok and active==true and turn==Game.GetCurrentGameTurn()and d.beginClosedTurns[pid]~=turn
 end
 function d.Request(pid,p)
  if not P.IsTestPlayer(pid) or type(p.CityID)~='number' or busy or not initialize()then
   cultureObserve('DIALOGUE_BEGIN_GUARD',function()return {owner=pid,city=p.CityID,ready=ready,reason=not ready and 'NOT_READY'or busy and 'BUSY'or 'PLAYER_OR_CITY_GUARD'}end)
   return
  end
  if not beginWindow(pid,p.StartTurn)then return end
  rounds.Wake(pid,p.CityID)
  safe(pid,p.CityID,function()
   local c=assert(city(pid,p.CityID),'城市不可读');local s,_,known,eligible=read(pid,c)
   if interrupted[key(pid,p.CityID)] then cancel(pid,c,s,'改选后重新开始');s,_,known,eligible=read(pid,c)end
   local prior=s.value and s.value.pending
   local due=prior and SPCTimedProjectModel.Boundary(prior.start,prior.ended,Game.GetCurrentGameTurn(),false)=='DUE'
   advance(pid,false,p.CityID) -- confirmed interruption wins before DUE/missed normalization
   c=assert(city(pid,p.CityID),'TIMED_ENTRY_CITY_CHANGED');s,_,known,eligible=read(pid,c)
   if due then return end -- old completion needs a distinct new queue/selection proof
   assert(known and eligible,'需要已确认的文化ACTIVE III')
   assert(p.StartTurn==Game.GetCurrentGameTurn(),'启动请求已过期')
   local q,matches=queue(c);assert(matches,'当前目标未确认');assert(type(P.Field(q,'FinishProgress'))=='function','完成接口缺失')
   if s.value and s.value.pending then assert(s.value.pending.stage=='ACTIVE','上次完成尚未确认；请先改选普通目标');return end
   local startEra=era()
   if not beginWindow(pid,p.StartTurn)then mark(pid,p.CityID);return end
   write(pid,c,s,M.Begin(s.value,s.token,s.reference,startEra,p.StartTurn));mark(pid,p.CityID)
   cultureObserve('DIALOGUE_BEGIN_COMMITTED',function()return {owner=pid,city=p.CityID,taskStart=p.StartTurn,requestAccepted=true}end)
  end)
  d.Flush()
 end
 local function freshSample(pid,c,s)
  local reader=assert(ExposedMembers.SPC_DialogueProjectRead,'完成时馆藏读取未就绪')
  local facts=assert(shared.GreatWorkFacts,'馆藏解释未就绪')
  local interpret=assert(facts.InterpretCompletion,'馆藏解释未就绪')
  local value=reader(pid,c:GetID(),true)
  assert(type(value)=='table' and getmetatable(value)==nil and value.protocol==2
   and type(value.reference)=='table' and getmetatable(value.reference)==nil and same(value.reference,s.reference)
   and value.turn==Game.GetCurrentGameTurn(),'完成时馆藏引用不一致')
  local x=interpret(value.raw)
  assert(reader==ExposedMembers.SPC_DialogueProjectRead and facts==shared.GreatWorkFacts
   and interpret==facts.InterpretCompletion and c:GetOwner()==pid
   and same(value.reference,ref(c)) and value.turn==Game.GetCurrentGameTurn(),'完成取样期间引用变化')
  return {x=x,turn=value.turn}
 end
 local function completion(pid,id,index)
  if not ready or not P.IsTestPlayer(pid)then return end
  local row=P.Info('Projects',index);if not row or row.ProjectType~=PROJECT then return end
  local k=key(pid,id);if settling[k]then return end;settling[k]=true
  safe(pid,id,function()
   local c=assert(city(pid,id));local s,_,known,eligible=read(pid,c);local v=s.value;local p=v and v.pending
   if not p then cultureObserve('DIALOGUE_COMPLETE_NO_START',function()return {owner=pid,city=id,reason='IGNORED_NO_PENDING'}end);return end -- repeated native event never creates a start or reward
   if known and not eligible then cancel(pid,c,s,'完成前资格失效；未记奖励或额度');return end
   if p.stage=='HELD' then return end -- never resample a failed completion boundary later
   if p.stage=='CALLING' and (armed[k]~=p.id or Game.GetCurrentGameTurn()~=p.start+1)then
    write(pid,c,s,M.Hold(v,'完成来源已不确定；不重放或补取之后的馆藏'));armed[k]=nil;mark(pid,id);return
   end
   armed[k]=nil -- one completion sample, including a failed permanent commit
   if p.stage=='ACTIVE' then
    local _,stillCurrent=queue(c);assert(not stillCurrent,'提前完成事件尚未退出当前项目；不推断成功')
   end
   local good,sample=pcall(function()
    assert(known,'完成时资格未知')
    local value=freshSample(pid,c,s)
    local after,_,currentKnown,currentEligible=read(pid,c)
    assert(currentKnown and currentEligible and same(after,s),'完成取样期间状态已变化')
    return value
   end)
   if not good then
    write(pid,c,s,M.Hold(v,'完成时事实未确认；不以之后的馆藏补算'));mark(pid,id);return
   end
   write(pid,c,s,M.Complete(v,p.id,sample.x,sample.turn));rounds.Forget(pid,id);interrupted[k]=nil;mark(pid,id)
   -- Confirmed Store receipt publishes DIALOGUE, including a zero-X success.
  end)
  settling[k]=nil
 end
 advance=function(pid,ending,onlyID)
  if not ready or busy or not P.IsTestPlayer(pid)then return end
  local work=rounds.Active()
  for _,v in pairs(work)do if v[1]==pid and (onlyID==nil or onlyID==v[2])and rounds.Runnable(pid,v[2])then safe(pid,v[2],function()
   local c=assert(city(pid,v[2]));local s=store.DialogueState(pid,c);local p=s.value and s.value.pending
   if not p or p.stage~='ACTIVE'then rounds.Track(pid,v[2],p and p.stage);return end
   local _,_,known,eligible=read(pid,c,s)
   if known and not eligible then cancel(pid,c,s,'资格已失效；本轮取消');return end
   if not known then rounds.Block(pid,v[2]);return end
   if not rounds.Runnable(pid,v[2])then return end
   local q,matches=queue(c)
   if not rounds.Runnable(pid,v[2])then return end
   if not matches and p.stage=='ACTIVE' then cancel(pid,c,s,'生产中断；本轮取消');return end
   if p.stage~='ACTIVE' then return end
   local now=Game.GetCurrentGameTurn()
   local boundary=SPCTimedProjectModel.Boundary(p.start,p.ended,now,ending)
   if boundary=='END'then
    if not p.ended then write(pid,c,s,M.EndTurn(s.value,now))end
   elseif boundary=='DUE'or boundary=='MISSED'then
    if boundary=='MISSED'then cancel(pid,c,s,'未确认完整生产回合；请重新选择')
    else
     assert(type(P.Field(q,'FinishProgress'))=='function','完成接口缺失')
     write(pid,c,s,M.Calling(s.value,now)) -- persist before native reentry, never replay after load
     local k=key(pid,v[2]);armed[k]=p.id;finishing[k]=true
     local ok,err=pcall(q.FinishProgress,q);finishing[k]=nil;mark(pid,v[2])
     assert(ok,err)
    end
   end
  end)end end
  d.Flush()
 end
 local function production(pid,id)
  if not ready or not P.IsTestPlayer(pid)then return end
  local k=key(pid,id)
  rounds.Wake(pid,id)
  if rounds.Has(pid,id)and not settling[k]then safe(pid,id,function()
   local c=assert(city(pid,id));local s,_,known,eligible=read(pid,c);local p=s.value and s.value.pending
   if p and known and not eligible then cancel(pid,c,s,'资格已失效；本轮取消')
   elseif p and not known then rounds.Block(pid,id)
   elseif p then
    local _,matches=queue(c)
    -- Native completion can publish target change before CityProjectCompleted.
    -- Retain only this publish's interruption latch; no completion => cancel at Flush,
    -- even if the user changed away and back before that flush.
    if not matches and p.stage=='ACTIVE' then interrupted[k]=true
    elseif not matches and (p.stage=='HELD' or p.stage=='CALLING' and not finishing[k])then
     cancel(pid,c,s,'已放弃未确认轮次；历史与额度未增加')end
   end
  end)end
  mark(pid,id)
 end
 function d.Describe(pid,c)
  local s=store.DialogueState(pid,c);local v=s.value;local p=v and v.pending;local e=era()
  local f=shared.EffectiveFacts.Read(pid,c)
  local row=d.views[key(pid,c:GetID())]
  local lines={'时代对话｜'..Locale.Lookup(c:GetName()),
   '文化资格：'..(f.specialization=='CULTURE' and '文化' or '非文化')..' ACTIVE '..tostring(f.active),
   '累计记录：+'..tostring(v and v.total or 0)..'%'..(shared.DialogueEffects and '' or '（本批尚未接入实际产出）'),
   '当前游戏时代：'..Locale.Lookup((P.Info('Eras',e) or {}).Name or e)..'｜机会：'..(v and v.used[e] and '已使用' or '未使用')}
  local readOK,current=pcall(function()
   return freshSample(pid,c,s).x
  end)
  lines[#lines+1]='当前合格馆藏时代：'..(readOK and tostring(current) or '未确认')..'（成功时才取样记账）'
  if p then lines[#lines+1]='本轮：'..p.reason..'｜启动T'..p.start..'｜启动时代：'..Locale.Lookup((P.Info('Eras',p.era) or {}).Name or p.era)
  elseif v and v.last then
   lines[#lines+1]='最近结果：'..v.last.reason
   for _,r in pairs(v.used)do if r.id==v.last.id then lines[#lines+1]='完成时 '..r.x..' 个时代 → 记录 +'..r.gain..' 个百分点'end end
  else lines[#lines+1]='在城市生产列表选择“时代对话”；报告按钮只读。'end
  if row and row.stage=='HELD' then lines[#lines+1]='需要处理：'..row.reason end
  if shared.DialogueEffects then lines[#lines+1]=shared.DialogueEffects.Describe(pid,c)
  else lines[#lines+1]='累计收益模块未就绪；不要把记录当作实际生效。'end
  return table.concat(lines,'\n')
 end
 local function hook(name,fn,optional)
  local e=P.Field(Events,name)
  if optional and not e then return end
  assert(e and type(e.Add)=='function','Dialogue必要事件缺失 '..name);e.Add(fn)
 end
 hook('CityProjectCompleted',completion)
 hook('CityProductionChanged',production)
 hook('CityProductionQueueChanged',production,true)
 hook('GameCoreEventPublishComplete',d.Flush)
 hook('PlayerTurnDeactivated',function(pid)
  if P.IsTestPlayer(pid)then d.beginClosedTurns[pid]=Game.GetCurrentGameTurn();d.beginOpenTurns[pid]=nil end
  advance(pid,true)
 end)
 hook('PlayerTurnActivated',function(pid)
  if P.IsTestPlayer(pid)then d.beginClosedTurns[pid]=nil;d.beginOpenTurns[pid]=Game.GetCurrentGameTurn()end
  if not ready or not P.IsTestPlayer(pid)then return end
  local ok,e=pcall(era);if ok and e~=lastEra then lastEra=e;markPlayer(pid,true);d.Flush()end
  advance(pid,false)
 end)
 shared.NativeFacts.OnCapacity(function(pid,cities)
  if not ready then return end
  -- B577 (Advisor S9): a notice naming its changed cities stays local; national effects
  -- (released reservations, credits, era) mark the player at their own commit sites.
  if P.IsTestPlayer(pid) and type(cities)=='table' then
   for _,id in ipairs(cities)do
    if rounds.Has(pid,id)then safe(pid,id,function()audit(pid,id,true)end)end;mark(pid,id,true)
   end
   return
  end
  for p in pairs(Players)do if P.IsTestPlayer(p) and (type(pid)~='number' or pid==p or pid<0)then
   -- Ordered qualification changes cannot be coalesced away across a loss/return burst.
   for _,v in pairs(rounds.All())do if v[1]==p then safe(p,v[2],function()audit(p,v[2],true)end)end end
   markPlayer(p,true)
  end end
 end)
 hook('CityInitialized',wake,true);hook('CityTransfered',wake,true)
 local bootstrapped,loadReconciled=false,false
 local function recoverInitialization()
  if not initialize()then return false end
  -- An initialization boundary is a reliable recovery cause, including early UNKNOWN.
  for pid in pairs(Players)do if P.IsTestPlayer(pid)then
   for _,c in Players[pid]:GetCities():Members()do wake(pid,c:GetID())end
  end end
  d.Flush();for pid in pairs(Players)do advance(pid,false)end
  return true
 end
 hook('LoadScreenClose',function()
  if loadReconciled then return end
  if recoverInitialization()then loadReconciled=true;bootstrapped=true end
 end)
 SPCRuntimeWork.StartReady(P,shared,'DialogueProjects',function()
  if not bootstrapped then bootstrapped=recoverInitialization()end
 end)
 store.RegisterExit('DialogueProjects',function(c,loss)
  store.RemoveOwned(c,loss,{MARKER})
  for k,row in pairs(d.views)do if row.reference and row.reference.owner==loss.origin.owner
   and row.reference.x==c:GetX() and row.reference.y==c:GetY()then
   rounds.Forget(row.reference.owner,row.reference.cityID);dirty[k]=nil;interrupted[k]=nil;armed[k]=nil;d.views[k]=nil;d.syncAck[k]=nil
  end end
  d.revision=d.revision+1
 end)
 store.RegisterReturn('DialogueProjects',function(pid,c)wake(pid,c:GetID())end)
 function d.IsBusy()return busy or next(settling)~=nil end
 if shared.TimedProjectReaders then shared.TimedProjectReaders.Attach('DialogueProjects',d)end
end
