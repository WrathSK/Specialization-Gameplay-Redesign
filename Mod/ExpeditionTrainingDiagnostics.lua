-- B205/B206 diagnostic-only scalar trace. Never an admission/ownership authority.
SPCExpeditionTrainingDiagnostics={ENABLED=true,KEEP=256,BUDGET=96,TURN_LIMIT=512,DEDUP_LIMIT=4096}
local M=SPCExpeditionTrainingDiagnostics
local KEY='SPC_B205TrainingTrace'
local keys={'specialization','potential','active','activeStatus','projectionRevision','diagnosticStatus','diagnosticErrorCode','diagnosticErrorClass','diagnosticErrorFile','diagnosticErrorLine','readErrorCode','readErrorClass','readPoint','writeStatus','recordType','capitalType','contractType','diffPath','diffCount','expectedType','actualType','expectedNumber','actualNumber','viewStage','canSign','capitalD','capitalS','capitalC','capitalR','requestedDelta','moneyError','moneyTolerance','moneyAccepted','balanceBefore','balanceAfter','principal','returnAmount','profitRate','probability','contractID','contractDomain','contractDue','contractStage','baseCapacity','baseInput','projectType','lockedPrice','paused','actualDelta','afterProgress','targetChanged','wonderType','wonderEra','wonderCount','eraCount','historyCoverage','historyRevision','templateCount','districtTemplateCount','errorCode','errorClass','errorFile','errorLine','errorSymbol','routeCount','sourceCount','centerCount','recipientCount','networkSwitch','networkCost','networkCostKinds','networkCostPending','relation','networkKind','workers','expected','releaseBranch','networkLayer','networkValidity','networkAvailability','networkInputRevision','networkDerivedFor','networkRevalidation','networkError','bridgeReady','readyToSelect','sleepVisible','sleepAllowed','wakeVisible','wakeAllowed','wakeLegacyAllowed','evaluationOrigin','signalOrigin','coreBusy','operationEvent','lastOperationHash','stage','context','previous','gp','ui','bridge','reader','readerLoad','turn','owner','city','population','phase','reservation','queued','born','completed','eventOwner','eventCity','eventKind','eventIndex','eventUnit','cancelled','unitIndex','unitHash','unitReverse','definitionCost','costModel','costStep','populationCost','spyCost','nativeCost','nativeProgress','queueSize','currentHash','markerIndex','markerHash','markerReverse','markerPresent','wanted','count','priorReader','loads','loadSequence','spyNativeCost','popSource','popEvents','popDelta','popTo','popSum','popMin','popMax','popTurn','readStatus','activityKey','teamKey','mode','activity','activitySampleTurn','awake','hold','sleep','operationEnum','ready','eligibility','eligibilityStatus','guardStatus','guardError','requested','attempted','reason','x','y','actualX','actualY','operationHash','reasonQueryStatus','reasonResultHint','reasonPermission','unitType','nativeResultType','nativeReasonStatus','nativeReasonCount','nativeReasonTruncated','nativeReason1','nativeReason2','nativeReason3','nativeReason4','nativeOwner','nativeUnit','nativeActivity','movesRemaining','maxMoves','nativeReady','spyOperation','spyEndTurn','ownerTurnActive','localPlayer','interfaceMode','sourceCity','targetOwner','targetCity','targetX','targetY','entryX','entryY','arrivalRoute','requestAction','requestResult','requestKey','requestAccepted','storeStatus','storeRevision','savedPhase','savedMatches','taskStart','taskDue','owned','releasePending','submitStatus','missionCategory','requestMission'}
local extraKeys={'buildingMaintenance','districtMaintenance','unitMaintenance','wmdMaintenance','eventX','eventY','observationSeq','observationEpoch','observationCycle','point','lastVerifiedSeq','eventBatch','eventCount','eventTotal','eventTruncated','eventPublishCount','counterBatch','counterTotal','counterOther','counterRest','counterGroup','observerSide','observerErrors','packetSeq','packetTurn','packetSignal','packetEpoch','traceRole','throttleLimit','sampleSuppressed','sealed','loadBeforeSeal','loadSeen','notReady','writerState','controlState','goldBalance','goldYield','maintenance','commerceWrites','carrierGold','heldCount','senderResult','senderFailedTurn','senderTurn','senderTurnActive','networkSignal','routeSignal','buildingIndex','present','pillaged','carrierCount','unreadableCount','originalOwner',
 'capacityRevision','capacityTotal','capacityUsed','cityCount','allocatedBefore','allocated','effectiveBefore','effective','residualBefore','residual','ledgerTurn','steps','tracked','viewResult','viewReason',
 'deliveryConsumer','deliveryEpoch','deliveryTicket','deliveryBatch','deliveryCause','deliveryScope','relatedTicket','districtEvent','unavailablePlayer'}
for _,k in ipairs(extraKeys)do keys[#keys+1]=k end
local changeOnly={REST_ACCESS=true,COMMERCE=true,COMMERCE_DOMAIN=true,NETWORK_PENDING=true,NETWORK_SIGNAL_STALE=true,NETWORK_RECEIVE_REJECT=true,NETWORK_RECEIVE_DROP=true,NETWORK_VERIFIED=true,NETWORK_SAMPLE_FAILED=true,CARRIER_PILLAGED_PRESENT=true,CARRIER_PILLAGE_CLEARED=true}
local identityKeys={'owner','city','targetOwner','targetCity','targetX','targetY','sourceCity','networkKind','contractDomain','projectType','buildingIndex'}
local precise={buildingMaintenance=true,districtMaintenance=true,unitMaintenance=true,wmdMaintenance=true,expectedNumber=true,actualNumber=true,balanceBefore=true,balanceAfter=true,principal=true,
 returnAmount=true,expected=true,actualDelta=true,requestedDelta=true,moneyError=true,moneyTolerance=true,goldBalance=true,goldYield=true,maintenance=true,carrierGold=true}
local function scalar(v,key)
 local t=type(v)
 if t=='nil'then return 'NIL' end
 -- Preserve exact evidence for receipts/comparisons; no extra samples or reads.
 if t=='number' and precise[key] and v==v and v>-math.huge and v<math.huge then
  return string.format('%.17g',v)
 end
 if t=='boolean' or t=='number'then return tostring(v)end
 if t~='string'then return 'OMITTED_'..t end
 -- No user names, arbitrary errors, paths or object stringification.
 if #v>((key=='eventBatch' or key=='counterBatch') and 1800 or (key=='writerState' or key=='controlState') and 256 or 100) or v:find('[^%w_:%-%.|]')then return 'REDACTED' end
 return v
end
function M.Failure(value,phase)
 if not SPCReadFailure then include('ReadFailure') end
 return SPCReadFailure.Classify(value,phase)
end
local function root()
 local r=ExposedMembers[KEY]
 if type(r)~='table' or r.schema~=205 then
  r={schema=205,epoch=tostring({}):gsub('[^%w]',''),serial=0,sequence=0,entries={},roles={},suppressed=0,sampleSuppressed=0,errors=0,logged=0}
  ExposedMembers[KEY]=r
 end
 return r
end
local function field(o,k)local ok,v=pcall(function()return o and o[k]end);if ok then return v end end
local function read(o,k,...)
 local fn=field(o,k);if type(fn)~='function'then return 'UNAVAILABLE' end
 local ok,v=pcall(fn,o,...);if not ok then return 'READ_ERROR' end
 return v
end
local function info(P,name,k)
 local ok,v=pcall(function()return P.Info(name,k)end);return ok and v or nil
end
-- B223: optional native readers are observations only. No names, properties,
-- eligibility queries, operations, timers or retries; preserve false/zero/-1.
local function nativeCall(object,key,method,...)
 local fn=field(object,key);if type(fn)~='function'then return 'UNAVAILABLE'end
 local ok,value
 if method then ok,value=pcall(fn,object,...)else ok,value=pcall(fn,...)end
 if not ok then return 'READ_ERROR'end
 if value==nil then return 'NIL'end
 if type(value)=='boolean' or (type(value)=='number' and value==value and value>-math.huge and value<math.huge)then return value end
 return 'INVALID_TYPE'
end
local function unitSample(u)
 local owner=nativeCall(u,'GetOwner',true)
 local player=type(owner)=='number' and field(Players,owner) or nil
 local activity='UNAVAILABLE';if u then activity=nativeCall(UnitManager,'GetActivityType',false,u)end
 return {nativeOwner=owner,nativeUnit=nativeCall(u,'GetID',true),
  actualX=nativeCall(u,'GetX',true),actualY=nativeCall(u,'GetY',true),
  nativeActivity=activity,
  movesRemaining=nativeCall(u,'GetMovesRemaining',true),maxMoves=nativeCall(u,'GetMaxMoves',true),
  nativeReady=nativeCall(u,'IsReadyToMove',true),spyOperation=nativeCall(u,'GetSpyOperation',true),
  spyEndTurn=nativeCall(u,'GetSpyOperationEndTurn',true),ownerTurnActive=nativeCall(player,'IsTurnActive',true),
  localPlayer=nativeCall(Game,'GetLocalPlayer',false),interfaceMode=nativeCall(UI,'GetInterfaceMode',false)}
end
-- B228: optional observations at existing UI lifecycle samples only. Never a
-- permission authority, retry trigger, writer or all-unit scan.
local function activityEligibility(u,stage)
 local v={readyToSelect=nativeCall(u,'IsReadyToSelect',true)}
 local function query(tab,key,fn,...)
  local row=field(field(GameInfo,tab),key);local hash=field(row,'Hash')
  if type(hash)~='number'then return 'UNAVAILABLE'end
  return nativeCall(UnitManager,fn,false,u,hash,...)
 end
 if stage=='IDLE_UI'then
 v.sleepVisible=query('UnitOperations','UNITOPERATION_SLEEP','CanStartOperation',nil,true)
 v.sleepAllowed=query('UnitOperations','UNITOPERATION_SLEEP','CanStartOperation',nil,false,false)
 end
 v.wakeVisible=query('UnitCommands','UNITCOMMAND_WAKE','CanStartCommand',true)
 v.wakeAllowed=query('UnitCommands','UNITCOMMAND_WAKE','CanStartCommand',false,true)
 v.wakeLegacyAllowed=query('UnitCommands','UNITCOMMAND_WAKE','CanStartCommand',false)
 return v
end
local activityStages={IDLE_UI=true,ACTIVITY_START=true,ACTIVITY_FAILURE=true,ACTIVITY_RELEASE=true,ACTIVITY_WAKE_REQUEST=true}
local noop={id='DISABLED',loads=0,Event=function()end,Record=function()end,Unit=function()end,Load=function()end}
function M.New(P,role)
 if not M.ENABLED then return noop end
 local ok,api=pcall(function()
  local r=root();r.serial=r.serial+1
  local prior=r.roles[role]
  -- Plain Lua allocation only: observational identity, never a saved/native token.
  local id=role..':'..r.serial..':'..tostring({}):gsub('[^%w]','')
  local a={id=id,loads=0};local sampled=0;local busy=false;local sampling=false
  local last,order={},{};local turnKey,turnUsed,throttled=nil,0,false
  r.roles[role]=id
  local function append(v)
   local out,saved={},{}
   for _,k in ipairs(keys)do if v[k]~=nil then saved[k]=scalar(v[k],k);out[#out+1]=k..'='..saved[k]end end
   r.sequence=r.sequence+1;saved.sequence=r.sequence
   saved.line=('[SPC][B205][TRAIN] seq='..r.sequence..' '..table.concat(out,' ')):sub(1,4096)
   r.entries[#r.entries+1]=saved;if #r.entries>M.KEEP then table.remove(r.entries,1)end
   pcall(print,saved.line)
   pcall(function()if LuaEvents then LuaEvents.SPC_B205TrainingTrace()end end)
  end
  local function record(stage,data)
   if busy or r.sinkEmitting then return end
   busy=true
   local good=pcall(function()
    local v={stage=stage,context=id,traceRole=role,gp=r.roles.GAMEPLAY,ui=r.roles.PRODUCTION_UI,bridge=r.bridge,loads=a.loads,loadSequence=r.loadSequence or 0}
    local turnOK,turn=pcall(function()return Game.GetCurrentGameTurn()end);v.turn=turnOK and turn or 'UNAVAILABLE'
    for _,k in ipairs(keys)do if data and data[k]~=nil then v[k]=data[k]end end
    local stable=changeOnly[stage] or stage:match('_QUOTE$') or stage:match('_FAILURE$') or stage:match('_HELD$')
    local ident={stage};for _,k in ipairs(identityKeys)do ident[#ident+1]=scalar(v[k],k)end
    local k=table.concat(ident,'|');local parts={}
    for _,name in ipairs(keys)do
     if v[name]~=nil and (not stable or (name~='turn' and name~='context' and name~='gp' and name~='ui' and name~='loads' and name~='loadSequence'))then
      parts[#parts+1]=name..'='..scalar(v[name],name)
     end
    end
    local signature=table.concat(parts,' ')
    if stable and last[k]==signature then return end
    if turnKey~=v.turn then turnKey=v.turn;turnUsed=0;throttled=false end
    if turnUsed>=M.TURN_LIMIT then
     r.suppressed=math.min(2147483647,r.suppressed+1)
     if not throttled then
      throttled=true
      append({stage='TRACE_THROTTLED',context=id,traceRole=role,turn=v.turn,throttleLimit=M.TURN_LIMIT,reason='RUNAWAY_BREAKER'})
     end
     return
    end
    if stable and not last[k]then
     if #order>=M.DEDUP_LIMIT then last[table.remove(order,1)]=nil end
     order[#order+1]=k
    end
    if stable then last[k]=signature end;turnUsed=turnUsed+1;append(v)
   end)
   if not good then r.errors=math.min(2147483647,r.errors+1)end
   busy=false
  end
  local function sampleAllowed()
   if sampled>=M.BUDGET then r.sampleSuppressed=math.min(2147483647,(r.sampleSuppressed or 0)+1);return false end
   sampled=sampled+1;return true
  end
  function a.Record(stage,data)record(stage,data)end
  function a.Unit(stage,u,extra)
   if busy or sampling then return end
   if not sampleAllowed()then return end
   sampling=true
   local good=pcall(function()
    local v=unitSample(u)
    if activityStages[stage] and type(v.nativeActivity)=='number'then for k,value in pairs(activityEligibility(u,stage))do v[k]=value end end
    -- Callers supply only fixed state/attempt scalars. Native samples stay separate
    -- from the activity guard's last-read fields and from persisted authority.
    for _,k in ipairs(keys)do if extra and extra[k]~=nil then v[k]=extra[k]end end
    record(stage,v)
   end)
   if not good then r.errors=math.min(2147483647,r.errors+1)end
   sampling=false
  end
  function a.Event(stage,c,s,extra)
   if busy or sampling then return end
   if not sampleAllowed()then return end
   sampling=true
   local good=pcall(function()
    local v={owner=read(c,'GetOwner'),city=read(c,'GetID'),population=read(c,'GetPopulation')}
    if s then v.phase=field(s,'phase');v.reservation=field(s,'trainingToken');v.queued=field(s,'trainingQueued');v.born=field(s,'trainingBorn');v.completed=field(s,'trainingCompleted')end
    local u=info(P,'Units','UNIT_SPC_EXPEDITION_SPY');local b=info(P,'Buildings','BUILDING_SPC_EXPEDITION_TRAINING_ACCESS')
    local i=field(u,'Index');local bi=field(b,'Index')
    v.unitIndex=i;v.unitHash=field(u,'Hash');v.unitReverse=field(info(P,'Units',i),'UnitType')
    v.definitionCost=field(u,'Cost');v.costModel=field(u,'CostProgressionModel');v.costStep=field(u,'CostProgressionParam1');v.populationCost=scalar(field(u,'PopulationCost'))
    v.spyCost=field(info(P,'Units','UNIT_SPY'),'Cost')
    v.markerIndex=bi;v.markerHash=field(b,'Hash');v.markerReverse=field(info(P,'Buildings',bi),'BuildingType')
    local q=read(c,'GetBuildQueue');local buildings=read(c,'GetBuildings')
    v.nativeCost=type(i)=='number' and read(q,'GetUnitCost',i) or 'INDEX_UNKNOWN'
    v.nativeProgress=type(i)=='number' and read(q,'GetUnitProgress',i) or 'INDEX_UNKNOWN'
    -- B206: ordinary spy native cost in the same city, for comparison only.
    local si=field(info(P,'Units','UNIT_SPY'),'Index');v.spyNativeCost=type(si)=='number' and read(q,'GetUnitCost',si) or 'INDEX_UNKNOWN'
    v.queueSize=read(q,'GetSize');v.currentHash=read(q,'GetCurrentProductionTypeHash')
    if type(bi)=='number'then v.markerPresent=read(buildings,'HasBuilding',bi)else v.markerPresent='INDEX_UNKNOWN'end
    for _,k in ipairs(keys)do if extra and extra[k]~=nil then v[k]=extra[k]end end
    record(stage,v)
   end)
   if not good then r.errors=math.min(2147483647,r.errors+1)end
   sampling=false
  end
  function a.Load()a.loads=a.loads+1;r.loadSequence=(r.loadSequence or 0)+1;a.Record('LOAD_CLOSE')end
  a.Record('CONTEXT_START',{previous=prior,priorReader=type(ExposedMembers.SPC_ExpeditionQueueRead)})
  return a
 end)
 return ok and api or noop
end
-- B267. Read a synchronous scalar projection and the current carriers. The
-- turn sampler cannot invalidate quotes or schedule another Commerce visit.
local function commerceTurns(P,turnTrace)
 if not turnTrace then return end
 local turnStates={}
 local function diagnosticRead(object,method)
  local ok,v=pcall(function()local fn=object and object[method];if type(fn)~='function'then return 'UNAVAILABLE'end;P.Count('observer_native_attempt');P.Count('observer_commerce_attempt');return fn(object)end)
  if not ok then return 'READ_ERROR'end
  if type(v)=='number' or type(v)=='boolean' or v=='UNAVAILABLE'then return v end;return 'UNKNOWN'
 end
 local function attempt()P.Count('observer_native_attempt');P.Count('observer_commerce_attempt')end
 local function turnSample(stage,pid,readCity,observed,readSummary)
  if not M.ENABLED then return end
  if not P.IsTestPlayer(pid)then return end
  local player=Players[pid];local treasuryOK,treasury=pcall(function()P.Count('observer_native_attempt');P.Count('observer_commerce_attempt');return player:GetTreasury()end)
  if not treasuryOK then treasury=nil end
  local expected,actual,held,unknown=0,0,0,0;local firstReason
  for _,c in player:GetCities():Members()do
   P.Count('observer_city_scan')
   local id=c:GetID()
   local k,phase,reason,want=readCity(pid,id,c)
   local good,n=pcall(observed,c,attempt)
   if expected~=nil and want~=nil then expected=expected+want else expected=nil end
   if good then actual=actual+n else unknown=unknown+1 end
   if phase=='HELD'then held=held+1;firstReason=firstReason or reason end
   local signature=table.concat({phase or 'NONE',reason or 'NONE',tostring(want),good and tostring(n) or 'UNKNOWN'},':')
   if turnStates[k]~=signature or not good or want~=nil and n~=want then
    turnTrace('COMMERCE_TURN_CITY',{owner=pid,city=id,expected=want or 'UNKNOWN',carrierGold=good and n or 'UNKNOWN',
     phase=phase or 'NONE',reason=reason or 'NONE',readStatus=good and 'VERIFIED' or 'UNKNOWN'})
   end
   turnStates[k]=signature
  end
  local ready,busy,writes,revalidation,availability,signal,revision=readSummary(pid)
  local sender=ExposedMembers.SPC_P0_BackgroundRoutes or {}
  turnTrace(stage,{owner=pid,goldBalance=diagnosticRead(treasury,'GetGoldBalance'),
   goldYield=diagnosticRead(treasury,'GetGoldYield'),maintenance=diagnosticRead(treasury,'GetTotalMaintenance'),
   ownerTurnActive=diagnosticRead(player,'IsTurnActive'),ready=ready,coreBusy=busy,commerceWrites=writes,
   expected=expected or 'UNKNOWN',carrierGold=unknown==0 and actual or 'UNKNOWN',heldCount=held,reason=firstReason or 'NONE',
   unreadableCount=unknown,networkRevalidation=revalidation,networkAvailability=availability,
   networkSignal=signal,routeSignal=revision,
   senderResult=sender.senderResult or 'UNAVAILABLE',senderFailedTurn=sender.senderFailedTurn,
   senderTurn=sender.senderTurn,senderTurnActive=sender.senderTurnActive})
 end
 return function(stage,pid,...)
  local ok=pcall(turnSample,stage,pid,...)
  if not ok then pcall(turnTrace,'COMMERCE_TURN_FAILURE',{owner=pid,reason='TURN_READ_ERROR'})end
 end
end
-- Extra native reads and the finite training hooks exist only in this file.
function M.Open(P,role)
 if not M.ENABLED then return end
 local ok,a=pcall(M.New,P,role)
 if ok and type(a)=='table' and a~=noop then return a end
end
function M.Training(P)
 local a=M.Open(P,'GAMEPLAY')
 if not a then return end
 local current
 local function observeAt(stage,pid,id,s,extra)
  local c=Players[pid]:GetCities():FindID(id)
  a.Event(stage,c,s,extra)
 end
 -- B206 diagnostic only: aggregate source-city population notifications while
 -- TRAINING. Emits the 1st, 2nd, 4th, 8th... notification per source and turn,
 -- plus unreported totals at lifecycle/turn boundaries. Never mutates state.
 local pops={}
 local function popReport(stage,pid,a)
  a.reported=a.events
  observeAt(stage,pid,a.city,current(pid),{popSource=a.source,popEvents=a.events,popDelta=a.delta,popTo=a.to,popSum=a.sum,popMin=a.min,popMax=a.max,popTurn=a.turn})
 end
 local function popFlush(stage,pid)
  pcall(function()for _,a in pairs(pops)do if a.pid==pid and a.events>a.reported then popReport(stage,pid,a)end end end)
 end
 local function popWatch(source,pid,id,delta,to)
  if not P.IsTestPlayer(pid)then return end
  pcall(function()
   local s=current(pid);if not s or s.sourceCity~=id then return end
   local turn=Game.GetCurrentGameTurn();local a=pops[source]
   if not a or a.turn~=turn or a.city~=id or a.pid~=pid then a={source=source,pid=pid,city=id,turn=turn,events=0,reported=0,sum=0};pops[source]=a end
   a.events=a.events+1;a.delta=delta;a.to=to
   if type(delta)=='number'then a.sum=a.sum+delta;a.min=math.min(a.min or delta,delta);a.max=math.max(a.max or delta,delta)end
   local n=a.events;while n>1 and n%2==0 do n=n/2 end
   if n==1 then popReport('POP_CHANGE',pid,a)end
  end)
 end
 local function turnMark(stage,pid)
  if not current or not P.IsTestPlayer(pid)then return end
  popFlush('POP_SUMMARY',pid)
  pcall(function()local s=current(pid);if s then observeAt(stage,pid,s.sourceCity,s)end end)
 end
 local function bind(read)
  if not a.Event then return end
  current=read
  if GameEvents.OnCityPopulationChanged then GameEvents.OnCityPopulationChanged.Add(function(pid,id,delta)pcall(popWatch,'GAME',pid,id,delta,nil)end)end
  if Events.CityPopulationChanged then Events.CityPopulationChanged.Add(function(pid,id,to)pcall(popWatch,'EVENT',pid,id,nil,to)end)end
  if Events.PlayerTurnDeactivated then Events.PlayerTurnDeactivated.Add(function(pid)pcall(turnMark,'TURN_END',pid)end)end
 end
 local function queue(c,count,sample)
  sample.count=count
  a.Event('QUEUE_SAMPLE',c,nil,sample)
 end
 local function sync(sample,valid,allowed)
  sample.eligibility=allowed;sample.reason=sample.reason or not valid and 'FACTS_READ_FAILED' or not allowed and 'CAPACITY_UNAVAILABLE' or 'AVAILABLE'
  a.Record('TRAINING_SYNC_FACTS',sample)
 end
 return {Bind=bind,Turn=turnMark,Flush=function(pid)popFlush('POP_SUMMARY',pid)end,
  Event=a.Event,Record=a.Record,Load=a.Load,Sync=sync,Queue=queue}
end
function M.Production(P)
 local a=M.Open(P,'PRODUCTION_UI')
 if not a then return end
 root().bridge=a.id
 local diagnosticRowKey
 local function row(c,index,cost,nativeCost)
   local trace=ExposedMembers.SPC_B205TrainingTrace or {};local roles=trace.roles or {}
   local key=table.concat({c:GetID(),Game.GetCurrentGameTurn(),index or -1,cost or -1,
    nativeCost or -1,trace.loadSequence or 0,roles.GAMEPLAY or '-',roles.LOG_UI or '-'},':')
   if key~=diagnosticRowKey then
    diagnosticRowKey=key;a.Event('UI_ROW',c,nil,{nativeCost=nativeCost})
   end
 end
 return {Row=row,Event=a.Event,Record=a.Record,Provenance=function(sample)sample.reader=a.id;sample.readerLoad=a.loads end}
end
-- One replaceable key for a visible production list. Native visibility is read-only.
function M.RestructuringList(P,kind)
 local trainingTrace=M.Open(P,'RESTRUCTURING_UI')
 if not trainingTrace then return end
 local trainingStamp
 return function(data)
  local c=data and data.City
  if not c or c:GetOwner()~=Game.GetLocalPlayer() or not P.IsTestPlayer(c:GetOwner())then return end
  local row=GameInfo.Units[kind];local marker=GameInfo.Buildings.BUILDING_SPC_RESTRUCTURING_ACCESS
  local found,disabled=false,false
  for _,item in ipairs(data.UnitItems or {})do if item.Type==kind then found=true;disabled=item.Disabled==true;break end end
  local svc=ExposedMembers.SPC_P0 and ExposedMembers.SPC_P0.Restructuring
  local stamp=c:GetOwner()..':'..c:GetID()..':'..Game.GetCurrentGameTurn()..':'..tostring(ExposedMembers.SPC_RuntimeUIRevision)
   ..':'..tostring(found)..':'..tostring(disabled)..':'..tostring(svc and svc.ready)
  if stamp==trainingStamp then return end;trainingStamp=stamp
  local v={owner=c:GetOwner(),city=c:GetID(),count=found and 1 or 0,paused=disabled,
   ready=svc and svc.ready==true or false,guardStatus=svc and 'PRESENT' or 'ABSENT',readStatus='VERIFIED'}
  local ok=pcall(function()
   assert(row and marker,'REST_DEFINITION_MISSING')
   v.unitIndex=row.Index;v.unitHash=row.Hash;v.markerIndex=marker.Index
   v.markerPresent=c:GetBuildings():HasBuilding(marker.Index)
   local q=c:GetBuildQueue();local p={UnitType=row.Hash,MilitaryFormationType=MilitaryFormationTypes.STANDARD_MILITARY_FORMATION}
   v.readyToSelect=q:CanProduce(p,true) -- native production-list visibility, not a permission override
   local allowed,results=q:CanProduce(p,false,true);v.eligibility=allowed
   v.nativeCost=q:GetUnitCost(row.Index)
   local reasons=results and CityCommandResults and results[CityCommandResults.FAILURE_REASONS]
   v.nativeReasonStatus=type(reasons)=='table' and 'AVAILABLE' or 'UNAVAILABLE'
   if type(reasons)=='table'then
    v.nativeReasonCount=#reasons;v.nativeReasonTruncated=#reasons>4
    for i=1,math.min(4,#reasons)do
     local value=reasons[i]
     v['nativeReason'..i]=type(value)=='string' and #value<=100 and value:match('^LOC_[A-Z0-9_]+$')and value or 'REDACTED'
    end
   end
  end)
  if not ok then v.readStatus='FAILED';v.reason='REST_TRAINING_READ_FAILED'end
  trainingTrace.Record('REST_TRAINING_LIST',v)
 end
end
function M.RouteSender(publish)
 if not M.ENABLED then return end
 return function(result,failedTurn)
  if not M.ENABLED then return end
  local ok,turn=pcall(Game.GetCurrentGameTurn)
  local activeOK,active=pcall(function()return Players[Game.GetLocalPlayer()]:IsTurnActive()end)
  local status=activeOK and type(active)=='boolean' and (active and 'YES' or 'NO') or 'UNAVAILABLE'
  publish(result,failedTurn or 'NONE',ok and turn or 'UNAVAILABLE',status)
 end
end
-- B222: native UnitPanel reads this second return for denial explanations.
-- Keep at most four localization keys, never arbitrary native text or objects.
local function captureNativeReasons(n,result,hash)
 n.operationHash=hash;n.nativeResultType=type(result);n.nativeReasonStatus='UNKNOWN'
 n.nativeReasonCount=0;n.nativeReasonTruncated=false
 for i=1,4 do n['nativeReason'..i]=nil end
 if result==nil then n.nativeReasonStatus='NO_RESULT';return end
 if type(result)~='table' and type(result)~='userdata'then n.nativeReasonStatus='INVALID_RESULT';return end
 local key=UnitOperationResults and UnitOperationResults.FAILURE_REASONS
 if key==nil then n.nativeReasonStatus='NO_REASON_KEY';return end
 local reasons=result[key]
 if reasons==nil then n.nativeReasonStatus='NO_REASONS';return end
 if type(reasons)~='table'then n.nativeReasonStatus='INVALID_REASONS';return end
 n.nativeReasonStatus='EMPTY'
 for i=1,4 do
  local value=reasons[i];if value==nil then break end
  n.nativeReasonCount=i;if n.nativeReasonStatus~='PARTIAL_REDACTED'then n.nativeReasonStatus='KEYS'end
  if type(value)=='string' and #value<=100 and value:match('^LOC_[A-Z0-9_]+$')then n['nativeReason'..i]=value
  else n['nativeReason'..i]='REDACTED_NON_KEY';n.nativeReasonStatus='PARTIAL_REDACTED' end
 end
 n.nativeReasonTruncated=reasons[5]~=nil
end
-- The decision query deliberately requests no result payload (false). Only a
-- denial needs this one observational query, using the native UnitPanel hint.
-- Missing hints/errors/disagreement never authorize a request or an automatic retry.
function M.ActivityDenial(u,hash)
 local n={operationHash=hash}
 n.reasonQueryStatus='HINT_UNAVAILABLE'
 local hint=OperationResultsTypes and OperationResultsTypes.NO_TARGETS
 if type(hint)~='number' or hint~=hint or hint%1~=0 then
  n.nativeReasonStatus='RESULT_HINT_UNAVAILABLE';return n
 end
 n.reasonResultHint=hint;n.reasonQueryStatus='READ_ERROR'
 local allowed,results=UnitManager.CanStartOperation(u,hash,nil,false,hint)
 n.reasonQueryStatus='READ_OK'
 n.reasonPermission=allowed==true and 'ALLOWED' or allowed==false and 'DENIED' or 'UNKNOWN_VALUE'
 captureNativeReasons(n,results,hash)
 return n
end
-- The optional startup sample never supplies permission to the action.
function M.ActivitySample(u,activity,actionHash,diagnosticText)
 local function observe(fn)
  local ok,v=pcall(fn)
  if not ok then return ('UNKNOWN: '..tostring(v):gsub('[%c%[%]]',' ')):sub(1,100),nil end
  return diagnosticText(v),v
 end
 local d={turn=Game.GetCurrentGameTurn(),
  activity=diagnosticText(activity),awake=diagnosticText(ActivityTypes.ACTIVITY_AWAKE),
  hold=diagnosticText(ActivityTypes.ACTIVITY_HOLD),sleep=diagnosticText(ActivityTypes.ACTIVITY_SLEEP),
  operationEnum=diagnosticText(ActivityTypes.ACTIVITY_OPERATION)}
 d.ready=observe(function()
  assert(type(u.IsReadyToMove)=='function','READINESS_READER_UNAVAILABLE');return u:IsReadyToMove()
 end)
 d.operation=observe(function()return u:GetSpyOperation()end)
 d.endTurn=observe(function()
  assert(type(u.GetSpyOperationEndTurn)=='function','SPY_END_TURN_READER_UNAVAILABLE');return u:GetSpyOperationEndTurn()
 end)
 local hash;d.hash,hash=observe(function()return actionHash('UnitOperations','UNITOPERATION_SLEEP','SLEEP')end)
 local allowed
 d.eligibility,allowed=observe(function()
  assert(hash~=nil,'SLEEP_HASH_UNAVAILABLE')
  assert(type(UnitManager.CanStartOperation)=='function','SLEEP_ELIGIBILITY_READER_UNAVAILABLE')
  return UnitManager.CanStartOperation(u,hash,nil,false,false)
 end)
 d.eligibilityStatus=allowed==true and 'ALLOWED' or (allowed==false and 'DENIED' or 'UNKNOWN')
 return d
end
-- Development-only Expedition samples. The optional factory owns the movement
-- listener and its bounded watch. Nothing here can place, resume or approve a unit.
function M.GateSamples(P)
 if not M.ENABLED then return end
 local function occupants(x,y)
  assert(Units and type(Units.GetUnitsInPlot)=='function','OCCUPANTS_UNAVAILABLE')
  local native=Units.GetUnitsInPlot(x,y);assert(type(native)=='table','OCCUPANTS_UNAVAILABLE')
  local out={}
  for _,u in pairs(native)do
   assert(#out<64,'OCCUPANTS_UNAVAILABLE')
   out[#out+1]={owner=u:GetOwner(),id=u:GetID(),kind=u:GetType(),x=u:GetX(),y=u:GetY()}
  end
  return out
 end
 -- B218: bounded read-only placement evidence; never resumes or repairs a task.
 -- One scalar watch, no persisted fields, timer, polling or global unit scan.
 local placementWatch;local placementSequence=0
 local function diagnosticValue(u,key)
  local ok,value=pcall(function()return u[key](u)end)
  if ok and (type(value)=='number' or type(value)=='boolean')then return tostring(value)end
  return 'UNKNOWN'
 end
 local function placementSample(stage,ex,ey,record)
  local w=record or placementWatch;if not w then return end
  -- Diagnostics must never replace the original placement result/error.
  pcall(function()
   local player=Players[w.owner];local u=player and player:GetUnits():FindID(w.id)
   local prefix='[SPC][B191][N1_TASK] placement='..stage..' seq='..w.sequence..' owner='..w.owner..' unit='..w.id
   print(prefix..' requested='..w.x..','..w.y..' actual='..diagnosticValue(u,'GetX')..','..diagnosticValue(u,'GetY')
    ..' readOwner='..diagnosticValue(u,'GetOwner')..' readID='..diagnosticValue(u,'GetID')..' type='..diagnosticValue(u,'GetType')
    ..' operation='..diagnosticValue(u,'GetSpyOperation')..' event='..tostring(ex or 'NA')..','..tostring(ey or 'NA'))
   local ok,native=pcall(function()return Units.GetUnitsInPlot(w.x,w.y)end)
   if not ok or type(native)~='table' then print(prefix..' occupants=UNKNOWN');return end
   local n=0
   for _,other in pairs(native)do
    if n==8 then print(prefix..' occupants=TRUNCATED limit=8');return end
    n=n+1
    local kind=diagnosticValue(other,'GetType');local info=P.Info('Units',tonumber(kind)) or {}
    print(prefix..' occupant='..n..' otherOwner='..diagnosticValue(other,'GetOwner')..' otherID='..diagnosticValue(other,'GetID')
     ..' type='..kind..' xy='..diagnosticValue(other,'GetX')..','..diagnosticValue(other,'GetY')
     ..' spy='..tostring(info.Spy)..' stackable='..tostring(info.Stackable))
   end
   print(prefix..' occupants='..n)
  end)
 end
 local function closePlacement(stage)
  placementSample(stage);placementWatch=nil
 end
 if Events.UnitMoveComplete then Events.UnitMoveComplete.Add(function(pid,id,x,y)
  local w=placementWatch;if not M.ENABLED or not w or pid~=w.owner or id~=w.id then return end
  w.events=w.events+1;placementSample('MOVE_EVENT',x,y)
  if w.events>=6 then closePlacement('EVENT_LIMIT')end
 end)end
 return function(stage,a,b,x,y)
  if not M.ENABLED then return end
  if stage=='OCCUPANTS' then
   local count,found=0,false
   for _,row in ipairs(occupants(x,y))do
    if row.owner==a and row.id==b then found=true else count=count+1 end
   end
   return count,found
  end
  if stage=='LINE' then print(a);return end
  if stage=='PRE' then
   placementSequence=placementSequence+1
   local record={owner=a,id=b:GetID(),x=x,y=y,sequence=placementSequence,events=0}
   placementWatch=record
   placementSample('PRE')
   pcall(print,'[SPC][B191][N1_TASK] placement=CHANNEL moveEvent='..tostring(Events.UnitMoveComplete~=nil))
   return record
  end
  if stage=='POST' or stage=='API_ERROR' then placementSample(stage,nil,nil,a);return end
  local w=placementWatch
  if not w or stage=='TURN_CLOSE' and a~=w.owner or stage=='REMOVED_CLOSE' and (a~=w.owner or b~=w.id)then return end
  closePlacement(stage)
 end
end
-- Open only optional result listeners. No service looks up the factory.
function M.BindGameplay(P,out)
 local function listen(role)return SPCSafeCallbacks.OpenTrace(M,P,role)end
 local delivery=listen('FACT_DELIVERY')
 if delivery then
  out.FactDelivery=function(phase,consumer,epoch,ticket,batch,owner,city,cause,held,reason,related,districtEvent)
   local code,unavailable
   if reason then
    local message=reason:match('^[^\r\n]*')
    code=message:match('([A-Z][A-Z0-9]*_[A-Z0-9_]+)') or 'READ_ERROR'
    unavailable=message:match('^FACT_OWNER_UNAVAILABLE player=(%d+)$')
   end
   delivery('FACT_DELIVERY',{phase=phase,deliveryConsumer=consumer,deliveryEpoch=epoch,deliveryTicket=ticket,
    deliveryBatch=batch,owner=owner,city=city,deliveryScope=city and 'CITY' or owner and 'PLAYER' or 'GLOBAL',
    deliveryCause=cause,heldCount=held,reason=code,relatedTicket=related,
    districtEvent=districtEvent,unavailablePlayer=unavailable})
  end
 end
 out.IndustryHistory=listen('INDUSTRY_HISTORY')
 out.IndustrySupport=listen('INDUSTRY_SUPPORT')
 out.Standardization=listen('INDUSTRY_TEMPLATES')
 out.StandardizationEffects=listen('INDUSTRY_STANDARDIZATION')
 out.IndustryWonderEffects=listen('INDUSTRY_WONDER_EFFECT')
 out.EngineeringStudyProjects=listen('ENGINEERING_STUDY')
 out.CrewProjects=listen('CREW')
 out.Restructuring=listen('RESTRUCTURING')
 out.NetworkReport=listen('NETWORK_REPORT')
 out.NetworkState=listen('NETWORK_STATE')
 out.NetworkHold=listen('NETWORK_HOLD')
 out.CultureNetwork=listen('CULTURE_NETWORK')
 out.Commerce=listen('COMMERCE')
 out.CommerceTurn=commerceTurns(P,listen('COMMERCE_TURN'))
 out.DevelopmentInvestment=listen('DEVELOPMENT')
 out.ManagementCapacity=listen('CAPACITY')
 local gate=M.Open(P,'GATE')
 out.GateUnit=gate and gate.Unit
 out.GateSamples=gate and M.GateSamples
 out.Training=M.Training(P)
 local presentation=listen('PRESENTATION_GAMEPLAY')
 if presentation then
  out.Presentation=function(row,err)
   if err then
    local failure=M.Failure(err,'CITY_FACTS')
    for _,key in ipairs({'errorCode','errorClass','errorFile','errorLine','errorSymbol'})do row[key]=failure[key]end
   end
   presentation('INSTITUTION_FACTS',row)
  end
 end
end
-- Called in the existing independent UI observer, never from Gameplay.
function M.Sink(P)
 local a=M.New(P,'LOG_UI');local stopped=false;local busy=false;local emitted=0;local failed=false
 local event=LuaEvents and LuaEvents.SPC_B205TrainingTrace
 local function flush()
  if stopped or busy or failed or not M.ENABLED then return end
  busy=true
  local ok=pcall(function()
   local r=root();if r.sink~=a.id then return end
   if not UI or type(UI.DataError)~='function'then r.sinkStatus='UNAVAILABLE';return end
   for _,e in ipairs(r.entries)do
    if e.sequence>r.logged then
     if emitted>=128 then r.sinkStatus='BUDGET_STOP';return end
     r.logged=e.sequence;emitted=emitted+1 -- before native call/reentry
     r.sinkEmitting=true
     local good=pcall(UI.DataError,e.line)
     r.sinkEmitting=false
     if not good then failed=true;r.sinkStatus='ERROR_STOP';return end
    end
   end
   r.sinkStatus='CALLS_RETURNED' -- NOT proof of disk output on this platform.
  end)
  if not ok then failed=true;pcall(function()root().sinkStatus='ERROR_STOP'end)end
  busy=false
 end
 if M.ENABLED then
  pcall(function()root().sink=a.id;if event and event.Add then event.Add(flush)end end)
  flush()
 end
 function a.Stop()
  pcall(a.Record,'UI_SHUTDOWN');flush();stopped=true
  pcall(function()if event and event.Remove then event.Remove(flush)end end)
 end
 return a
end
function M.Report()
 local ok,result=pcall(function()
  local r=ExposedMembers[KEY];if not M.ENABLED or type(r)~='table' or r.schema~=205 then return '' end
  local lines={Locale.Lookup('LOC_SPC_EXPEDITION_TRAIN_DIAG_HEADER'),Locale.Lookup('LOC_SPC_EXPEDITION_TRAIN_DIAG_STATE',#r.entries,r.suppressed,r.errors,r.sinkStatus or 'NOT_STARTED')}
  for i=math.max(1,#r.entries-7),#r.entries do
   local e=r.entries[i];lines[#lines+1]=string.format('#%s %s T%s city=%s pop=%s cost=%s/%s phase=%s',e.sequence,e.stage,e.turn or '?',e.city or '-',e.population or '-',e.definitionCost or '?',e.nativeCost or '?',e.phase or '-')
  end
  return table.concat(lines,'[NEWLINE]')
 end)
 return ok and result or ''
end
