-- B565 isolated governor-point probe. Observational only: records what the native
-- player governor API returns in this context and which governor events arrive.
-- No business module reads anything from here. Disable ENABLED, call Stop(), or
-- delete this file and its optional startup lines; production is unchanged.
if type(SPCGovernorPointsDiagnostics)=='table' and SPCGovernorPointsDiagnostics.VERSION==565 then return end
SPCGovernorPointsDiagnostics={VERSION=565,ENABLED=true,LIMIT=64}
local M=SPCGovernorPointsDiagnostics
local instances={}
local function value(obj,name)
 if type(obj)~='table' and type(obj)~='userdata' then return nil,'NO_OBJECT' end
 local ok,fn=pcall(function()return obj[name]end)
 if not ok or type(fn)~='function' then return nil,'NO_METHOD' end
 local good,v=pcall(fn,obj)
 if not good then return nil,'READ_ERROR' end
 if type(v)~='number' or v~=v then return nil,'NOT_NUMBER' end
 return v,'OK'
end
function M.Stop(role)if instances[role]then instances[role].Stop()end end
-- role names the context, e.g. GOVERNOR_POINTS_GP or GOVERNOR_POINTS_UI.
function M.Start(P,role)
 if instances[role]then instances[role].Stop()end
 if not M.ENABLED then return end
 local logger=SPCExpeditionTrainingDiagnostics
 if type(logger)~='table' or logger.ENABLED==false or type(logger.New)~='function' then return end
 local good,trace=pcall(logger.New,P,role)
 if not good or type(trace)~='table' or trace.id=='DISABLED' or type(trace.Record)~='function' then return end
 local api={};local hooks={};local missing={};local live=true;local used=0;local lastTurn
 local function emit(point,pid,data)
  if not live or used>=M.LIMIT then return end
  used=used+1;data=data or {}
  data.point=point;data.owner=pid
  local okTurn,turn=pcall(Game.GetCurrentGameTurn);data.turn=okTurn and turn or 'READ_ERROR'
  local player=Players and Players[pid]
  local okGov,governors=pcall(function()return player and player:GetGovernors()end)
  if not player then data.readStatus='NO_PLAYER'
  elseif not okGov or governors==nil then data.readStatus=okGov and 'NO_GOVERNORS' or 'GOVERNORS_READ_ERROR'
  else
   local points,s1=value(governors,'GetGovernorPoints')
   local spent,s2=value(governors,'GetGovernorPointsSpent')
   data.governorPoints=points;data.governorPointsSpent=spent
   data.readStatus=s1..'|'..s2
  end
  pcall(trace.Record,'GOVERNOR_POINTS',data)
 end
 local function local_()local ok,pid=pcall(Game.GetLocalPlayer);return ok and pid or nil end
 local function hook(name,fn)
  local ev=P.Field(Events,name);if not ev or type(ev.Add)~='function' then missing[#missing+1]=name;return end
  if pcall(ev.Add,fn)then hooks[#hooks+1]={ev=ev,fn=fn}else missing[#missing+1]=name end
 end
 hook('GovernorPointsChanged',function(pid,delta)
  if P.IsTestPlayer(pid)then emit('EVENT',pid,{eventKind='GovernorPointsChanged',eventDelta=type(delta)=='number' and delta or 'NOT_NUMBER'})end
 end)
 for _,name in ipairs({'GovernorAppointed','GovernorPromoted'})do
  local n=name;hook(n,function(pid)if P.IsTestPlayer(pid)then emit('EVENT',pid,{eventKind=n})end end)
 end
 hook('LoadScreenClose',function()local pid=local_();if P.IsTestPlayer(pid)then emit('LOAD',pid)end end)
 hook('LoadGameViewStateDone',function()local pid=local_();if P.IsTestPlayer(pid)then emit('LOAD_VIEW',pid)end end)
 hook('PlayerTurnActivated',function(pid)
  if not P.IsTestPlayer(pid)then return end
  local ok,turn=pcall(Game.GetCurrentGameTurn)
  if ok and turn~=lastTurn then lastTurn=turn;emit('TURN',pid)end
 end)
 local pid=local_()
 emit('START',P.IsTestPlayer(pid)and pid or 'NOT_TEST_PLAYER',{count=#hooks,reason=#missing>0 and table.concat(missing,'|'):sub(1,100) or 'NONE'})
 function api.Stop()
  if not live then return end;live=false
  for _,h in ipairs(hooks)do if type(h.ev.Remove)=='function' then pcall(h.ev.Remove,h.fn)end end
  hooks={};if instances[role]==api then instances[role]=nil end
 end
 instances[role]=api
 return api
end
