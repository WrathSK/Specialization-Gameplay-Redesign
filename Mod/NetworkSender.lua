-- B397: complete proof publication, signal-aware deduplication and bounded lifecycle recovery.
SPCNetworkSender={}
local function publishFlight(active)
 -- The transport owns the safety flag. Keep the old diagnostic metric as a tap.
 ExposedMembers.SPC_NetworkRequestInFlight=active
 local observe=SPCPerformance and SPCPerformance.Flight
 if type(observe)=='function'then pcall(observe,active and 1 or 0)end
end
function SPCNetworkSender.New(P,onResult)
 local result='NOT_STARTED';local seq=0;local flight;local lastEpoch;local failedTurn;local lastFailure;local stopped=false
 local recoveryTurn;local recoveryUsed={}
 -- Keep the existing delivery decision available even if the UI observer is absent.
 local function unconfirmed(public,pid,request,reason,err)
  local code=type(err)=='string' and err:match('NETWORK_[A-Z0-9_]+')
  public.lastDeliveryFailure={owner=pid,epoch=lastEpoch,turn=request.turn,seq=request.seq,
   reason=reason,errorCode=code and code:sub(1,100) or nil}
 end
 local function stop(public)
  stopped=true;flight=nil;failedTurn=nil;lastEpoch=nil;lastFailure=nil;recoveryTurn=nil;recoveryUsed={}
  public.awaitingNetwork=false;public.awaitingTurn=false;publishFlight(false)
 end
 local function send(public,wake)
  if stopped then public.awaitingNetwork=false;result='STOPPED';return end
  local isolation=ExposedMembers.SPC_P0 and ExposedMembers.SPC_P0.NetworkIsolation
  if isolation and isolation.active==true and isolation.player==Game.GetLocalPlayer() then stop(public) end
  if stopped then public.awaitingNetwork=false;result='STOPPED';return end
  local g=ExposedMembers.SPC_P0;local bridge=g and g.NetworkBridge
  if not bridge or not bridge.ready or g.Version~=P.VERSION then public.awaitingNetwork=true;result='BRIDGE_WAIT';return end
  local pid=Game.GetLocalPlayer();if not P.IsTestPlayer(pid) then result='NOT_OWNER';return end
  local b=bridge.players and bridge.players[pid]
  if bridge.epoch~=lastEpoch then flight=nil;lastEpoch=bridge.epoch;failedTurn=nil;lastFailure=nil;recoveryTurn=nil;recoveryUsed={};publishFlight(false) end
  local turn=Game.GetCurrentGameTurn()
  if recoveryTurn~=turn then recoveryTurn=turn;recoveryUsed={} end
  local lifecycle=wake=='LoadScreenClose' or wake=='LocalPlayerTurnBegin'
  local retry
  if flight then
   if b and b.seq>=flight.seq then
    if flight.valid~=false then
     local reason
     if not b.routes then reason='NETWORK_ACK_ROUTES_MISSING'
     elseif b.fingerprint~=flight.fingerprint then reason='NETWORK_ACK_FINGERPRINT_MISMATCH'
     elseif (b.acceptedSeq or -1)<flight.seq then reason='NETWORK_ACK_NOT_ACCEPTED'end
     if reason then
      unconfirmed(public,pid,flight,reason)
      failedTurn=flight.turn;P.Count('send_timeout')
     end
    end
    flight=nil;publishFlight(false)
   elseif turn==flight.turn then
    -- Only a new lifecycle witness can replace an unacknowledged request.
    -- Ordinary publish/playback/frame pulses never reopen a flight.
    if lifecycle and not recoveryUsed[wake] then retry=flight
    else P.Count('send_inflight');result='IN_FLIGHT';return end
   else
    unconfirmed(public,pid,flight,'NETWORK_ACK_TURN_PASSED')
    P.Count('send_timeout');flight=nil;publishFlight(false)
   end
  end
  public.awaitingNetwork=false
  if public.status~='COMPLETE_UI_SHADOW' or not public.snapshot then result='SHADOW_WAIT';return end
  local s=public.snapshot
  -- Equal content is a duplicate only after its requested route proof is confirmed.
  if b and b.routes and b.fingerprint==s.fingerprint and s.fingerprint~=nil
   and b.revalidation=='VERIFIED' and b.signal==s.signal
   and s.signal==(g.RouteSignalRevision or 0) then public.awaitingTurn=false;P.Count('send_duplicate');result='DUPLICATE';return end
  if s.turn~=turn or s.signal~=(g.RouteSignalRevision or 0) or failedTurn==s.turn then result=failedTurn==s.turn and 'FAILED_TURN' or 'STALE_SNAPSHOT';return end
  -- A confirmed inactive local turn cannot accept a script operation. Unknown
  -- availability keeps the existing transport attempt, not a readiness claim;
  -- only the unchanged Bridge validation/receipt can confirm proof.
  local activeState='UNAVAILABLE'
  local activeOK,active=pcall(function()return Players[pid]:IsTurnActive()end)
  if activeOK and type(active)=='boolean' then activeState=active and 'YES' or 'NO' end
  if activeState=='NO' then public.awaitingNetwork=flight~=nil;public.awaitingTurn=true;result='TURN_WAIT';return end
  public.awaitingTurn=false
  local failure=s.count>128 and 'NETWORK_ROUTE_LIMIT' or nil
  local data={}
  if not failure then for _,key in ipairs(s.keys) do local r=s.routes[key]
    data[#data+1]=table.concat({r.originPlayer,r.originCityID,r.destinationPlayer,r.destinationCityID,r.traderUnitID},',')
   end
  end
  local payload=table.concat(data,';');if #payload>16384 then failure='NETWORK_PAYLOAD_LIMIT' end
  public.networkFailure=failure
  if failure then
   local key=table.concat({bridge.epoch,s.turn,s.signal,failure,tostring(s.fingerprint),s.count},':')
   if lastFailure==key then result='TRANSPORT_LIMIT';return end
   lastFailure=key
  else lastFailure=nil end
  -- At most one send at each named boundary per epoch/local game turn.
  -- Consume only when issuing an operation; never clear a rejected ACK budget.
  if lifecycle then recoveryUsed[wake]=true end
  if retry then unconfirmed(public,pid,retry,'NETWORK_ACK_REPLACED');P.Count('send_timeout') end
  seq=math.max(seq,b and b.seq or 0)+1
  local request={seq=seq,turn=s.turn,fingerprint=s.fingerprint,valid=not failure}
  public.awaitingNetwork=true;flight=request;publishFlight(true);P.Count('net_send')
  result=failure and 'TRANSPORT_LIMIT' or 'SENT'
  local ok,err=pcall(UI.RequestPlayerOperation,pid,PlayerOperations.EXECUTE_SCRIPT,
   {OnStart='SPC_P0_Request',Action='NETWORK_PUSH',Token=P.VERSION..':net:'..seq,
    Epoch=bridge.epoch,Seq=seq,Turn=s.turn,Signal=s.signal,Valid=failure and 0 or 1,Failure=failure,
    Count=s.count,WireCount=not failure and s.count+1 or nil,Data=not failure and payload~='' and payload or 'EMPTY'})
  if stopped then public.awaitingNetwork=false;result='STOPPED';return end
  if not ok then
   unconfirmed(public,pid,request,'NETWORK_SEND_ERROR',err)
   result='SEND_ERROR';public.awaitingNetwork=false;failedTurn=s.turn;flight=nil;publishFlight(false);P.Count('send_timeout')
  end
 end
 local function observe()
  if onResult then pcall(onResult,result,failedTurn)end
 end
 return function(public,wake)send(public,wake);observe()end,
  function(public)stop(public);result='STOPPED';observe()end
end
