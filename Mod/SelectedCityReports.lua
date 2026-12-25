-- Required read-only answers to the two selected-city requests.
-- Gameplay owns the request token and failure stage. No automatic sampling.
SPCSelectedCityReports={}
local M=SPCSelectedCityReports
local P=SPCP0

function M.Specialists(city,stage)
  local function get(object,method,...)
    stage("BEFORE_"..method)
    local ok,value=P.Call(object,method,...)
    if not ok then error(method..":"..P.Scalar(value)) end
    return value
  end
  local out={"city="..P.Scalar(get(city,"GetID")).." mode=SPECIALISTS"}
  local owner=get(city,"GetOwner")
  local cityID=get(city,"GetID")
  local districts=get(Players[owner],"GetDistricts")
  stage("BEFORE_PLAYER_DISTRICT_MEMBERS")
  local method=P.Field(districts,"Members")
  if type(method)~="function" then error("PLAYER_DISTRICT_MEMBERS_ABSENT") end
  local iterator,state,key=method(districts)
  if type(iterator)~="function" then error("PLAYER_DISTRICT_ITERATOR_INVALID") end
  local scanned,count=0,0
  for _,d in iterator,state,key do
    scanned=scanned+1
    if scanned>512 then error("PLAYER_DISTRICT_SCAN_LIMIT") end
    local districtCity=get(d,"GetCity")
    if districtCity and get(districtCity,"GetOwner")==owner and get(districtCity,"GetID")==cityID then
      local info=P.Info("Districts",get(d,"GetType"))
      if not info then error("DISTRICT_DEFINITION_MISSING") end
      if info.RequiresPopulation==true or info.RequiresPopulation==1 or P.Families[info.DistrictType] then
        count=count+1
        if count>6 then error("DISPLAY_LIMIT: choose city with at most 6 specialty districts") end
        local x,y=get(d,"GetX"),get(d,"GetY")
        stage("BEFORE_GetPlot")
        local plot=Map.GetPlot(x,y)
        local workers=get(plot,"GetWorkerCount")
        if type(workers)~="number" or workers<0 or workers%1~=0 then error("WORKERS_INVALID") end
        local complete=get(d,"IsComplete")
        if type(complete)~="boolean" then error("IsComplete:NON_BOOLEAN") end
        out[#out+1]=P.Scalar(info.DistrictType).." workers="..workers.." complete="..tostring(complete)
      end
    end
  end
  if count==0 then out[#out+1]="NO_SPECIALTY_DISTRICT (not a specialist test pass)" end
  out[#out+1]="RAW_API_ONLY | USER_GAME_TEST_REQUIRED"
  return table.concat(out,"\n")
end

-- B213: explicit selected-city report only. No team, effect writer or event scan.
function M.CultureInsights(pid,city,store,onHistory)
 local ok,report,ownCiv,effectiveCount,detail=pcall(function()
  assert(city and city:GetOwner()==pid,'INSIGHT_CITY_UNAVAILABLE')
  assert(store and type(store.ExpeditionInsights)=='function','INSIGHT_STORE_UNAVAILABLE')
  local cfg=PlayerConfigurations and PlayerConfigurations[pid]
  local own=cfg and cfg:GetCivilizationTypeName()
  assert(type(own)=='string' and own:match('^CIVILIZATION_[A-Z0-9_]+$'),'INSIGHT_OWNER_UNKNOWN')
  local records=store.ExpeditionInsights(pid,city)
  assert(type(records)=='table','INSIGHT_HISTORY_UNKNOWN')
  local total,groups,keys=0,{},onHistory and {}
  local labels={PEOPLE='风土考察',WORKS='艺文采撷',PLACES='奇观巡礼'}
  local effective=0
  for key,v in pairs(records)do
   assert(type(v)=='table' and type(v.civ)=='string' and v.civ:match('^CIVILIZATION_[A-Z0-9_]+$')
    and labels[v.category] and key==v.civ..':'..v.category,'INSIGHT_HISTORY_INVALID')
   total=total+1;assert(total<=192,'INSIGHT_HISTORY_LIMIT')
   if keys then keys[total]=key end
   groups[v.civ]=groups[v.civ] or {};groups[v.civ][v.category]=true
   if v.civ~=own then effective=effective+1 end
  end
  local civs={};for civ in pairs(groups)do civs[#civs+1]=civ end;table.sort(civs)
  local function label(key)
   local found=Locale and Locale.Lookup and Locale.Lookup(key)
   return found or key
  end
  local lines={label('LOC_SPC_CULTURE_INSIGHTS_TITLE')..' · '..label(city:GetName()),
   '历史记录：'..total..'份　当前有效：'..effective..'份',
   '自身文明的记录保留，但不计入当前有效数量。',
   '历史记录不等于当前网络收益；旅游倍率和网络接收状态分别显示。'}
  if total==0 then lines[#lines+1]='本城尚无成功考察记录。' end
  for _,civ in ipairs(civs)do
   local row=GameInfo and GameInfo.Civilizations and GameInfo.Civilizations[civ]
   local names={};for _,category in ipairs({'PEOPLE','WORKS','PLACES'})do
    names[#names+1]=labels[category]..(groups[civ][category] and '：已完成' or '：未完成')
   end
   lines[#lines+1]=label(row and row.Name or civ)..(civ==own and '（自身文明，暂不计入）' or '')
   lines[#lines+1]=table.concat(names,'　')
  end
  return table.concat(lines,'\n'),own,effective,keys
 end)
 if not ok then
  if onHistory then pcall(onHistory) end
  return '文化见闻暂不可读（UNKNOWN）；未将未知历史显示为0。请选中己方城市后再读取。'
 end
 if onHistory then pcall(function()onHistory(pid,city:GetID(),ownCiv,effectiveCount,detail)end)end
 return report
end
