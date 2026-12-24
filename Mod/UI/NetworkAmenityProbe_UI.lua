-- B579 isolated amenity probe, UI side: native growth reads, the player report and
-- the diagnostic log. See NetworkAmenityProbe.lua for the deletion list.
include('NetworkAmenityProbe')
SPCNetworkAmenityProbeUI={SETTLE=0.5,WAIT=3,TIMEOUT=10}
local M=SPCNetworkAmenityProbeUI
local NAMES={RESEARCH='科研',CULTURE='文化',INDUSTRY='工业'}
-- key, native getter, report label, sign of its contribution
local SOURCES={{'luxury','GetAmenitiesFromLuxuries','奢侈品'},{'entertainment','GetAmenitiesFromEntertainment','娱乐'},
 {'civics','GetAmenitiesFromCivics','政策'},{'governors','GetAmenitiesFromGovernors','总督'},{'districts','GetAmenitiesFromDistricts','区域'},
 {'greatPeople','GetAmenitiesFromGreatPeople','伟人'},{'cityStates','GetAmenitiesFromCityStates','城邦'},{'religion','GetAmenitiesFromReligion','宗教'},
 {'parks','GetAmenitiesFromNationalParks','国家公园'},{'wonders','GetAmenitiesFromNaturalWonders','自然奇观'},{'startingEra','GetAmenitiesFromStartingEra','起始时代'},
 {'improvements','GetAmenitiesFromImprovements','改良'},{'traits','GetAmenitiesFromTraits','特性'},
 {'warWeariness','GetAmenitiesLostFromWarWeariness','战争厌倦损失'},{'bankruptcy','GetAmenitiesLostFromBankruptcy','破产损失'}}
local function number(object,method)
 local ok,v=pcall(function()return object[method](object)end)
 if ok and type(v)=='number' then return v end
end
function M.New(P,show,dispatch)
 local api={};local serial=0;local lastTurn={}
 -- Survives a reload in the same process; the turn is always printed next to it.
 local store=ExposedMembers.SPC_NetworkAmenityView or {};ExposedMembers.SPC_NetworkAmenityView=store
 local logged,trace=pcall(function()include('ExpeditionTrainingDiagnostics');return SPCExpeditionTrainingDiagnostics.New(P,'NETWORK_AMENITY')end)
 local function log(stage,data)if logged and trace then pcall(trace.Record,stage,data)end end
 local function read(city,rows)
  local g=city:GetGrowth();local r={id=city:GetID(),name=Locale.Lookup(city:GetName()),turn=Game.GetCurrentGameTurn(),
   population=number(city,'GetPopulation'),total=number(g,'GetAmenities'),needed=number(g,'GetAmenitiesNeeded'),mood=number(g,'GetHappiness')}
  for _,s in ipairs(SOURCES)do r[s[1]]=number(g,s[2])end
  r.growth=number(g,"GetHappinessGrowthModifier");r.yieldMod=number(g,"GetHappinessNonFoodYieldModifier")
  r.kinds,r.group,r.mask=SPCNetworkAmenityProbe.Present(P,city,rows);r.count=#r.kinds
  return r
 end
 local function readAll(pid)
  local rows=SPCNetworkAmenityProbe.Rows(P);local out={}
  for _,c in Players[pid]:GetCities():Members()do local r=read(c,rows);out[r.id]=r end
  return out
 end
 local function record(point,pid,r)
  local d={point=point,amenityGroup=r.group,amenityMask=r.mask,amenityEntertainment=r.entertainment or 'NA',
   amenityGrowth=r.growth or 'NA',amenityYield=r.yieldMod or 'NA',owner=pid,city=r.id,carrierCount=r.count,population=r.population,amenityTotal=r.total or 'READ_ERROR',amenityNeeded=r.needed or 'READ_ERROR',amenityMood=r.mood or 'READ_ERROR'}
  local parts={}
  for _,s in ipairs(SOURCES)do parts[#parts+1]=s[1]..':'..tostring(r[s[1]] or 'NA')end
  -- Two fields: the logger limits one string to 100 characters.
  d.amenitySources=table.concat(parts,'|',1,6);d.amenitySources2=table.concat(parts,'|',7,11);d.amenitySources3=table.concat(parts,'|',12)
  log('NETWORK_AMENITY',d)
 end
 local function differs(a,b)
  if not a then return true end
  if a.group~=b.group or a.mask~=b.mask or a.mood~=b.mood or a.growth~=b.growth or a.yieldMod~=b.yieldMod or a.count~=b.count or a.total~=b.total or a.needed~=b.needed then return true end
  for _,s in ipairs(SOURCES)do if a[s[1]]~=b[s[1]]then return true end end
  return false
 end
 local function change(a,b)
  if b==nil then return '未读到' end
  if a==nil or a==b then return tostring(b)end
  return a..' → '..b
 end
 local function mood(v)
  local info=v and GameInfo.Happinesses[v];return info and Locale.Lookup(info.Name) or '未读到'
 end
 local function sourceChanges(a,b)
  local out={}
  if a then for _,s in ipairs(SOURCES)do if a[s[1]]~=b[s[1]]then out[#out+1]=s[3]..' '..change(a[s[1]],b[s[1]])end end end
  return out
 end
 function api.Render(old,now,cityID,step)
  local a,b=old and old[cityID],now[cityID];local names={}
  for _,k in ipairs(b.kinds)do names[#names+1]=NAMES[k]end
  local group=step and step.sample.amenityGroup or b.group
  local out={'宜居度探针 '..(group=='NONE' and '空闲' or group)..' | '..b.name..' | 第'..b.turn..'回合',
   '载体预期｜当前扣减：'..(b.count==0 and '0（无）' or '−'..b.count..'（'..table.concat(names,'、')..'）')}
  if step then
   local want=step.before-step.after;local got=a and a.total and b.total and b.total-a.total
   local need=a and a.needed==b.needed
   out[#out+1]='本次应变化 '..string.format('%+d',want)..'，实测 '..(got and string.format('%+d',got) or '未读到')
    ..(got==want and '：符合本步差值' or got==0 and '：本回合未变，过一回合后右键再看' or '：不符合，看下方来源变化')
   local gp=step.sample
   out[#out+1]='写入时 Gameplay 宜居度 '..gp.amenityTotal..'，娱乐 '..gp.amenityEntertainment..'，满意度 '..(type(gp.amenityMood)=='number' and mood(gp.amenityMood) or '未读到')
   if b.count~=step.after or b.count>0 and b.group~=group then out[#out+1]='注意：界面载体与写入回执不同步。'end
   if not need then out[#out+1]='注意：宜居度需求同时变化。'end
  elseif a then out[#out+1]='与上次读取对比：第'..a.turn..'回合，当时扣减 '..a.count
  else out[#out+1]='没有上次读取可对比，以下为当前数值。'end
  out[#out+1]='界面宜居度 '..change(a and a.total,b.total)..'，需求 '..change(a and a.needed,b.needed)
  out[#out+1]='满意度 '..(a and a.mood~=b.mood and mood(a.mood)..' → ' or '')..mood(b.mood)
  out[#out+1]='当前奢侈品 '..tostring(b.luxury or '未读到')..'，娱乐 '..tostring(b.entertainment or '未读到')
  out[#out+1]='满意度修正（%） 增长 '..change(a and a.growth,b.growth)..'，非食物产出 '..change(a and a.yieldMod,b.yieldMod)
  if step and b.count==step.after then out[#out+1]=step.after==0 and '本组已清空，可换组。' or '下一次左键：'..group..'组'..((step.after==3 or step.after<step.before) and '撤除一项' or '增加一项')end
  local own=sourceChanges(a,b)
  if a then out[#out+1]='来源变化：'..(#own>0 and table.concat(own,'；') or '无')end
  if old then
   local others={}
   for id,r in pairs(now)do if id~=cityID and old[id] and differs(old[id],r)then
    local list=sourceChanges(old[id],r)
    others[#others+1]=r.name..'：宜居度 '..change(old[id].total,r.total)..(#list>0 and '（'..table.concat(list,'；')..'）' or '')
   end end
   table.sort(others)
   out[#out+1]='其他城市：'..(#others>0 and '\n'..table.concat(others,'\n') or '无变化')
  end
  return table.concat(out,'\n')
 end
 local function selected()
  local pid=Game.GetLocalPlayer();local c=UI.GetHeadSelectedCity()
  if not P.IsTestPlayer(pid) or not c or c:GetOwner()~=pid then show('请先选中一座自己的城市。');return end
  return pid,c:GetID()
 end
 local function present(point,pid,cityID,old,step)
  local now=readAll(pid)
  if not now[cityID]then show('宜居度探针：城市已不在己方。');return end
  store.owner=pid;store.city=cityID;store.last=now
  for id,r in pairs(now)do if id==cityID or old and differs(old[id],r)then record(point,pid,r)end end
  show(api.Render(old,now,cityID,step))
 end
 -- Right click: read only.
 function api.Read()
  local pid,id=selected();if not pid then return end
  present('READ',pid,id,store.owner==pid and store.last or nil)
 end
 local pending=false
 function api.Busy()return pending end
 function api.CancelWait()
  if pending then log('NETWORK_AMENITY',{point='WAIT_CANCELLED'});pending=false end
 end
 function api.StepB()api.Step('B')end
 function api.Step(group)
  if pending then show('等待上次操作完成。');return end
  group=group or 'A'
  local pid,id=selected();if not pid then return end
  local old=readAll(pid)
  if old[id].count>0 and old[id].group~=group then show('请先用 '..old[id].group..' 组按钮逐项撤回至 0，再切换组。');return end
  record('BEFORE',pid,old[id])
  serial=serial+1;local token='AMENITY:'..Game.GetCurrentGameTurn()..':'..serial..':'..tostring({}):gsub('[^%w]','')
  dispatch(pid,PlayerOperations.EXECUTE_SCRIPT,{OnStart=SPCNetworkAmenityProbe.REQUEST,Token=token,CityID=id,Group=group})
  show('宜居度探针：处理中…')
  pending=true
  local elapsed,acked=0,nil
  ContextPtr:SetUpdate(function(dt)
   elapsed=elapsed+dt
   local reply=ExposedMembers.SPC_NetworkAmenityReply
   if not acked then
    if type(reply)=='table' and reply.token==token then
     if not reply.ok then ContextPtr:ClearUpdate();pending=false;log('NETWORK_AMENITY',{point='FAILED',owner=pid,city=id,reason=reply.error});show('宜居度探针失败：'..reply.error);return end
     acked=elapsed
    elseif elapsed>=M.TIMEOUT then ContextPtr:ClearUpdate();pending=false;log('NETWORK_AMENITY',{point='NO_REPLY',owner=pid,city=id});show('宜居度探针没有收到回复。')end
    return
   end
   local waited=elapsed-acked;if waited<M.SETTLE then return end
   local c=Players[pid]:GetCities():FindID(id)
   if waited<M.WAIT and c and number(c:GetGrowth(),'GetAmenities')==old[id].total then return end
   ContextPtr:ClearUpdate();pending=false;present('STEP',pid,id,old,reply)
  end)
 end
 -- Turn start and load: log only, and only while a city carries the test cost or was tested.
 function api.Observe(point)
  local pid=Game.GetLocalPlayer();if not P.IsTestPlayer(pid)then return end
  local active=store.owner==pid and store.city~=nil
  if point=='END' and not active then return end
  local rows=SPCNetworkAmenityProbe.Rows(P)
  if not active then for _,c in Players[pid]:GetCities():Members()do if #SPCNetworkAmenityProbe.Present(P,c,rows)>0 then active=true;store.owner=pid;store.city=c:GetID();break end end end
  if not active then return end
  local now=readAll(pid)
  for id,r in pairs(now)do if r.count>0 or id==store.city or differs(lastTurn[id],r)then record(point,pid,r)end end
  lastTurn=now
 end
 local function finish()pcall(api.Observe,'END')end
 Events.LocalPlayerTurnEnd.Add(finish)
 local function turn()pcall(api.Observe,'TURN')end
 local function load()pcall(api.Observe,'LOAD')end
 Events.LocalPlayerTurnBegin.Add(turn);Events.LoadScreenClose.Add(load)
 function api.Stop()api.CancelWait();Events.LocalPlayerTurnEnd.Remove(finish);Events.LocalPlayerTurnBegin.Remove(turn);Events.LoadScreenClose.Remove(load)end
 return api
end
