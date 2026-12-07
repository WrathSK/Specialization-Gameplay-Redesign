-- B558 isolated city-ownership probe. Observational only: it reads native ownership
-- events and the plain shared.OwnershipFailures record the Store writes on refusals.
-- No business module reads anything from here. Disable ENABLED, call Stop(), or
-- delete this file and its optional Gameplay startup line; production is unchanged.
if type(SPCOwnershipDiagnostics)=='table' and SPCOwnershipDiagnostics.VERSION==558 then return end
SPCOwnershipDiagnostics={VERSION=558,ENABLED=true,EVENT_LIMIT=256}
local M=SPCOwnershipDiagnostics
local instance
local function scalar(v)
 if type(v)=='boolean' then return v end
 if type(v)=='number' and v==v and v>-math.huge and v<math.huge then return v end
 return v==nil and 'NIL' or 'INVALID_TYPE'
end
function M.Stop()if instance then instance.Stop()end end
function M.Start(P,shared)
 if instance then instance.Stop()end
 if not M.ENABLED then return end
 local logger=SPCExpeditionTrainingDiagnostics
 if type(logger)~='table' or logger.ENABLED==false or type(logger.New)~='function' then return end
 local good,trace=pcall(logger.New,P,'CITY_OWNERSHIP')
 if not good or type(trace)~='table' or trace.id=='DISABLED' or type(trace.Record)~='function' then return end
 local api={};local hooks={};local missing={};local live=true;local loaded=false;local used=0;local ordinal=0;local seen=0
 local found=P.Field(EventSubTypes,'FOUND_CITY')
 local function emit(stage,data)ordinal=ordinal+1;data.observationSeq=ordinal;pcall(trace.Record,stage,data)end
 -- What the tile holds at event time: city by tile, its founder, and the plot flag.
 local function site(data,x,y)
  if type(x)~='number' or type(y)~='number' then return end
  data.eventX,data.eventY=x,y
  local ok,c=pcall(CityManager.GetCityAt,x,y)
  if not ok then data.owner='READ_ERROR'
  elseif not c then data.owner='NONE'
  else
   local read,owner,id,original=pcall(function()return c:GetOwner(),c:GetID(),c:GetOriginalOwner()end)
   if read then data.owner,data.city,data.originalOwner=scalar(owner),scalar(id),scalar(original)else data.owner='READ_ERROR'end
  end
  local read,present=pcall(function()return Map.GetPlot(x,y):IsCity()end)
  data.present=read and scalar(present) or 'READ_ERROR'
 end
 local function byKey(data,owner,id)
  local ok,c=pcall(CityManager.GetCity,owner,id)
  if not ok then data.targetCity='READ_ERROR';return end
  if not c then data.targetCity='NONE';return end
  local read,x,y=pcall(function()return c:GetX(),c:GetY()end)
  if read then site(data,x,y)end
 end
 local function failures()
  local t=shared.OwnershipFailures
  if type(t)~='table' or type(t.rows)~='table' then return end
  for _,row in ipairs(t.rows)do if type(row.serial)=='number' and row.serial>seen then
   seen=row.serial
   local code=tostring(row.reason):match('[A-Z][A-Z0-9_]+[A-Z0-9]') or 'UNPARSED'
   local read,turn=pcall(Game.GetCurrentGameTurn)
   local detail=row.detail~=nil and tostring(row.detail):gsub('[^%w_:%-%.|]','_'):sub(1,100) or nil
   -- A runtime error carries no code. Native prefixes the message with a file:line:
   -- chain that filled B560's bound, so emit the chain compactly and the message apart.
   local text,site,more
   if code=='UNPARSED' then
    local rest,sites=tostring(row.reason),{}
    while true do
     local file,line,tail=rest:match('^%s*([%w_]+)%.lua:(%d+):(.*)$')
     if not file then break end
     local short=file:gsub('%l','');sites[#sites+1]=(short~='' and short or file)..line;rest=tail
    end
    local chain=table.concat(sites,'|')
    site=chain~='' and chain:sub(1,100) or nil;more=#chain>100 and chain:sub(101,200) or nil
    text=rest:gsub('^%s+',''):gsub('[^%w_:%-%.|]','_'):sub(1,100)
   end
   emit('OWNERSHIP_FAILURE',{eventKind='FAILURE',phase=tostring(row.stage),reason=code,x=scalar(row.x),y=scalar(row.y),eventIndex=row.serial,turn=read and scalar(turn) or 'READ_ERROR',failureDetail=detail,failureText=text,failureSite=site,failureSiteMore=more})
  end end
 end
 local layouts={
  CityTransfered=function(d,newOwner,newID,oldOwner,reason)d.eventOwner,d.eventCity,d.targetOwner,d.eventIndex=scalar(newOwner),scalar(newID),scalar(oldOwner),scalar(reason);byKey(d,newOwner,newID)end,
  CityConquered=function(d,newOwner,oldOwner,newID,x,y)d.eventOwner,d.targetOwner,d.eventCity=scalar(newOwner),scalar(oldOwner),scalar(newID);site(d,x,y)end,
  CityRemovedFromMap=function(d,owner,id)d.eventOwner,d.eventCity=scalar(owner),scalar(id)end,
  CityLiberated=function(d,a,b,c)d.eventOwner,d.eventCity,d.targetOwner=scalar(a),scalar(b),scalar(c)end,
  CulturalIdentityCityConverted=function(d,a,b,c)d.eventOwner,d.eventCity,d.targetOwner=scalar(a),scalar(b),scalar(c)end,
 }
 local function spatial(d,owner,id,x,y)d.eventOwner,d.eventCity=scalar(owner),scalar(id);site(d,x,y)end
 local function observe(name,...)
  if not live or not loaded then return end
  if used<M.EVENT_LIMIT then
   used=used+1
   local d={eventKind=name,eventCount=used}
   pcall(layouts[name] or spatial,d,...)
   emit('OWNERSHIP_EVENT',d)
   if used==M.EVENT_LIMIT then emit('OWNERSHIP_EVENT',{eventKind='LIMIT',eventTruncated=true,eventCount=used})end
  end
  failures()
 end
 local function hook(ns,name,fn)
  local ev=P.Field(ns,name);if not ev or type(ev.Add)~='function' then missing[#missing+1]=name;return end
  if pcall(ev.Add,fn)then hooks[#hooks+1]={ev=ev,fn=fn}else missing[#missing+1]=name end
 end
 for _,name in ipairs({'CityTransfered','CityAddedToMap','CityRemovedFromMap','CityInitialized','CityLiberated','CulturalIdentityCityConverted'})do
  local n=name;hook(Events,n,function(...)pcall(observe,n,...)end)
 end
 for _,name in ipairs({'CityConquered','CityBuilt'})do
  local n=name;hook(GameEvents,n,function(...)pcall(observe,n,...)end)
 end
 hook(Events,'UnitActivate',function(owner,unit,x,y,kind)
  if found~=nil and kind==found then pcall(observe,'FOUND_CITY',owner,unit,x,y)end
 end)
 -- The gate keeps load-time map population out of the event budget. B558 native
 -- showed no events after load, so the first turn activation also opens it, and
 -- the record names which signal did.
 local function open(source)
  if loaded or not live then return end;loaded=true
  emit('OWNERSHIP_PROBE',{eventKind='GATE_OPEN',reason=source})
 end
 hook(Events,'LoadScreenClose',function()pcall(open,'LOAD_SCREEN_CLOSE');pcall(failures)end)
 hook(Events,'PlayerTurnActivated',function()if live then pcall(open,'TURN_ACTIVATED');pcall(failures)end end)
 emit('OWNERSHIP_PROBE',{eventKind='HOOKS',count=#hooks,failureDetail=#missing>0 and table.concat(missing,'|'):sub(1,100) or 'NONE'})
 function api.Stop()
  if not live then return end;live=false
  for _,h in ipairs(hooks)do if type(h.ev.Remove)=='function' then pcall(h.ev.Remove,h.fn)end end
  hooks={};if instance==api then instance=nil end
 end
 instance=api
 return api
end
