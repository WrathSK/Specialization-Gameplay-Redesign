-- The HD entry supplies its own base. The official entry has already loaded one.
local official=SPCOfficialProductionBase==true
SPCOfficialProductionBase=nil
if not official then include('DL_ProductionPanel')end
include('SafeAdapters')
local adapters=SPCSafeAdapters.New()
pcall(include,'TimedProjectDisplay')
local observers
pcall(function()include('ExpeditionTrainingDiagnostics');observers=SPCExpeditionTrainingDiagnostics end)
-- Decorate only this Mod's claim projects after native rendering; recycled
-- rows receive a hide request for every non-claim item.
local baseGenericItem=PopulateGenericItemData
function PopulateGenericItemData(instance,item)
 -- Resolve a stock icon on a render-only copy. The click keeps the synthetic type.
 local display=item
 if item.Type=='PROJECT_SPC_NETWORK_RECEPTION' then
  display={};for k,v in pairs(item)do display[k]=v end
  display.Type='PROJECT_ENHANCE_DISTRICT_COMMERCIAL_HUB'
 end
 local result=baseGenericItem(instance,display)
 pcall(function()LuaEvents.SPC_ClaimIconDecorate(instance.Icon,'ICON_'..item.Type)end)
 return result
end
local baseQueueInstance=CreateQueueInstance
function CreateQueueInstance(...)
 local instance=baseQueueInstance(...)
 if instance then pcall(function()LuaEvents.SPC_ClaimIconDecorate(instance.ProductionIcon,instance.iconTexture)end)end
 return instance
end
local claimSelection,dialogueSelection,trainingSelection,engineeringSelection,manuscriptSelection,crewSelection,commerceSelection,capitalSelection,developmentSelection
local displaySelection=adapters.Add('TimedDisplay',function()return false end,{},function()return SPCTimedProjectDisplay end,{Render={100,'Items'}})
local baseCurrent=RefreshCurrentProduction
function RefreshCurrentProduction(parent,pid,id)
 local result=baseCurrent(parent,pid,id)
 pcall(function()LuaEvents.SPC_ClaimIconDecorate(parent.ProductionIcon,result and parent.iconTexture or nil)end)
 pcall(function()SPCTimedProjectDisplay.Current(parent,pid,id)end)
 return result
end
pcall(include,'CrewModel')
local ranks=setmetatable({},{__index=function(_,id)if SPCCrewModel and SPCCrewModel.Parse then return SPCCrewModel.Parse(id)end end})
local baseGetData
if official then baseGetData=GetData else baseGetData=GetDataHelper end
local function getProductionData(...)
 local data=baseGetData(...)
 if not data or not data.ProjectItems then return data end
 adapters.Render(data)
 -- Both bases expose Disabled from CanProduce. Filter only our exact project IDs.
 local items={}
 for _,item in ipairs(data.ProjectItems)do
  local owned=ranks[item.Type] or (item.Type=='PROJECT_SPC_CLAIM_RESEARCH' or item.Type=='PROJECT_SPC_CLAIM_CULTURE' or item.Type=='PROJECT_SPC_CLAIM_INDUSTRY' or item.Type=='PROJECT_SPC_CLAIM_COMMERCE') or item.Type=='PROJECT_SPC_ERA_DIALOGUE' or item.Type=='PROJECT_SPC_ENGINEERING_STUDY' or item.Type=='PROJECT_SPC_RESEARCH_MANUSCRIPT'
  if not owned or item.Disabled~=true or item.IsCurrentProduction==true or item.SPC_CrewRetained==true then items[#items+1]=item end
 end
 data.ProjectItems=items
 local crew,others={},{};local insertion
 for _,item in ipairs(items) do
  if ranks[item.Type] then
   insertion=insertion or (#others+1);crew[#crew+1]=item
  else others[#others+1]=item end
 end
 if not insertion then return data end
 table.sort(crew,function(a,b) return ranks[a.Type]<ranks[b.Type] end)
 local result={}
 for i=1,#others+1 do
  if i==insertion then for _,item in ipairs(crew) do result[#result+1]=item end end
  if others[i] then result[#result+1]=others[i] end
 end
 data.ProjectItems=result;return data
end
if official then GetData=getProductionData else GetDataHelper=getProductionData end

-- Normal native project operation is retained; start only after the selected target is readable.
include('RuntimeCore')
if observers then pcall(function()
 local list=observers.RestructuringList(SPCP0,'UNIT_SPC_RESTRUCTURING_TEAM')
 if list then adapters.Barrier('Render',20,list)end
end)end
local function send(...)return UI.RequestPlayerOperation(...)end
local function notify(pid,id)LuaEvents.SPC_TimedProjectDisplayChanged(pid,id)end
local function one(name)return function(item)return item and item.Type==name end end
local function claim(item)
 local t=item and item.Type
 return t=='PROJECT_SPC_CLAIM_RESEARCH' or t=='PROJECT_SPC_CLAIM_CULTURE' or t=='PROJECT_SPC_CLAIM_COMMERCE' or t=='PROJECT_SPC_CLAIM_INDUSTRY'
end
local crewTypes={['PROJECT_SPC_CREW_1000']=true,['PROJECT_SPC_CREW_1000_P120']=true,['PROJECT_SPC_CREW_1000_P130']=true,['PROJECT_SPC_CREW_1000_P140']=true,['PROJECT_SPC_CREW_1360']=true,['PROJECT_SPC_CREW_1360_P120']=true,['PROJECT_SPC_CREW_1360_P130']=true,['PROJECT_SPC_CREW_1360_P140']=true,['PROJECT_SPC_CREW_250']=true,['PROJECT_SPC_CREW_250_P120']=true,['PROJECT_SPC_CREW_250_P130']=true,['PROJECT_SPC_CREW_250_P140']=true,['PROJECT_SPC_CREW_420']=true,['PROJECT_SPC_CREW_420_P120']=true,['PROJECT_SPC_CREW_420_P130']=true,['PROJECT_SPC_CREW_420_P140']=true,['PROJECT_SPC_CREW_750']=true,['PROJECT_SPC_CREW_750_P120']=true,['PROJECT_SPC_CREW_750_P130']=true,['PROJECT_SPC_CREW_750_P140']=true}
local function crew(item)
 if not item or type(item.Type)~='string'then return false end
 if crewTypes[item.Type]then return true end
 local base,speed=item.Type:match('^(PROJECT_SPC_CREW_[%d_P]+)_S(%d+)$')
 -- Generated speed variants exist only for the exact packaged base IDs.
 return base~=nil and crewTypes[base]==true and GameInfo and GameInfo.Projects and GameInfo.Projects[item.Type]~=nil or false
end
-- Report-only native progress. The HD helper used these same unmodified cost getters.
adapters.Add('StandardizationProgressRead',function()return false end,{'SPC_StandardizationProgressRead'},function()
 local kinds={
  {'Buildings','BuildingType','GetBuildingCost','GetBuildingProgress'},
  {'Districts','DistrictType','GetDistrictCost','GetDistrictProgress'},
  {'Units','UnitType','GetUnitCost','GetUnitProgress'},
  {'Projects','ProjectType','GetProjectCost','GetProjectProgress'},
 }
 ExposedMembers.SPC_StandardizationProgressRead=function(pid,id,current)
  assert(pid==Game.GetLocalPlayer() and SPCP0.IsTestPlayer(pid),'STD_PROGRESS_OWNER')
  local c=assert(Players[pid]:GetCities():FindID(id),'STD_PROGRESS_CITY')
  assert(c:GetOwner()==pid and c:GetID()==id,'STD_PROGRESS_OWNER')
  local x,y,turn=c:GetX(),c:GetY(),Game.GetCurrentGameTurn()
  local q=c:GetBuildQueue()
  local hash=q:GetCurrentProductionTypeHash()
  assert(type(hash)=='number' and hash~=0,'STD_PROGRESS_TARGET')
  local row,kind
  for _,definition in ipairs(kinds)do
   local catalog=GameInfo[definition[1]]
   local candidate=catalog and catalog[hash]
   if candidate then
    assert(not row,'STD_PROGRESS_TARGET')
    row,kind=candidate,definition
   end
  end
  assert(row and type(row.Index)=='number','STD_PROGRESS_TARGET')
  local target=row[kind[2]]
  assert(type(target)=='string' and (target==current or hash==current),'STD_PROGRESS_TARGET')
  local cost=q[kind[3]](q,row.Index)
  local progress=q[kind[4]](q,row.Index)
  assert(c:GetOwner()==pid and c:GetID()==id and c:GetX()==x and c:GetY()==y
   and Game.GetCurrentGameTurn()==turn and c:GetBuildQueue():GetCurrentProductionTypeHash()==hash,
   'STD_PROGRESS_CHANGED')
  return {owner=pid,city=id,x=x,y=y,turn=turn,kind=kind[1],target=target,hash=hash,cost=cost,progress=progress}
 end
 return {}
end)
adapters.Add('ProjectTurnRead',function()return false end,{'SPC_ProjectTurnRead'},function()
 include('ProjectTurnRead');return SPCProjectTurnRead.New()
end)
local projectSelection=adapters.Add('TimedProjectSelection',one('PROJECT_SPC_OVERFLOW_SINK_TEST'),{'SPC_TimedProjectSelection'},function()
 include('TimedProjectSelection');return SPCTimedProjectSelection.New(SPCP0,send,notify)
end,{Before={90,'Before'},Pulse={10,'Pulse'}})
claimSelection=adapters.Add('ClaimProjectUI',claim,{'SPC_ClaimQueueRead','SPC_ClaimSelection','SPC_ClaimSync'},function()
 include('ClaimProjectUI');return SPCClaimProjectUI.New(SPCP0,send,notify)
end,{Render={70,'Sync'},Before={70,'Before',true},Pulse={20,'Pulse'},Warm={20,'WarmStart'},Queue={10,'QueueEvent'},Connect={10,'Connect'}})
dialogueSelection=adapters.Add('DialogueProjectUI',one('PROJECT_SPC_ERA_DIALOGUE'),{'SPC_DialogueGameEra','SPC_DialogueProjectRead','SPC_DialogueQueueStatus'},function()
 include('DialogueProjectUI');return SPCDialogueProjectUI.New(SPCP0,send,notify)
end,{Render={80,'Sync'},Before={60,'Before',true},Pulse={30,'Pulse'},Warm={10,'WarmStart'},Queue={20,'QueueEvent'},Connect={20,'Connect'}})
engineeringSelection=adapters.Add('EngineeringStudyUI',one('PROJECT_SPC_ENGINEERING_STUDY'),{'SPC_EngineeringStudyRead','SPC_EngineeringStudyQueueStatus'},function()
 include('EngineeringStudyUI');return SPCEngineeringStudyUI.New(SPCP0,send,notify)
end,{Render={90,'Sync'},Before={50,'Before',true},Publish={50,'Publish'},Warm={30,'WarmStart'},Queue={30,'QueueEvent'},Connect={30,'Connect'}})
manuscriptSelection=adapters.Add('ResearchManuscriptUI',one('PROJECT_SPC_RESEARCH_MANUSCRIPT'),{'SPC_ResearchManuscriptRead','SPC_ResearchManuscriptQueueStatus'},function()
 include('ResearchManuscriptUI');return SPCResearchManuscriptUI.New(SPCP0,send,notify)
end,{Render={95,'Sync'},Before={55,'Before',true},Publish={55,'Publish'},Warm={35,'WarmStart'},Queue={35,'QueueEvent'},Connect={35,'Connect'}})
local baseAdvance=AdvanceProject
capitalSelection=adapters.Add('CapitalInvestmentUI',one('PROJECT_SPC_CAPITAL_INVESTMENT'),{},function()
 include('CapitalInvestmentUI');return SPCCapitalInvestmentUI.New(SPCP0,notify,SPCSafeAdapters.NewViewObserver())
end,{Render={40,'Items'},Before={10,'Before',true},Publish={10,'Publish'}})
developmentSelection=adapters.Add('DevelopmentInvestmentUI',one('PROJECT_SPC_DEVELOPMENT_INVESTMENT'),{'SPC_DevelopmentRead','SPC_DevelopmentPriceRead'},function()
 include('DevelopmentInvestmentUI');return SPCDevelopmentInvestmentUI.New(SPCP0,notify,SPCSafeAdapters.NewViewObserver())
end,{Render={50,'Items'},Before={20,'Before',true},Publish={20,'Publish'}})
commerceSelection=adapters.Add('CommerceUI',one('PROJECT_SPC_COMMERCIALIZATION'),{},function()
 include('CommerceUI');return SPCCommerceUI.New(SPCP0,notify,SPCSafeAdapters.NewViewObserver())
end,{Render={60,'Items'},Before={30,'Before',true},Publish={30,'Publish'}})
adapters.Add('NetworkReceptionUI',one('PROJECT_SPC_NETWORK_RECEPTION'),{},function()
 include('NetworkReceptionUI');return SPCNetworkReceptionUI.New(SPCP0,send,notify,SPCSafeAdapters.NewViewObserver())
end,{Render={65,'Items'},Before={35,'Before',true},Publish={35,'Publish'}})
crewSelection=adapters.Add('CrewProjectUI',crew,{'SPC_CrewNativeRead','SPC_CrewTargetRead'},function()
 include('CrewProjectUI');return SPCCrewProjectUI.New(SPCP0,send,notify,baseAdvance)
end,{Render={30,'Items'},Before={40,'Before',true},Publish={40,'Publish'}})
local selectedQueueSlot=false
adapters.Barrier('Before',80,function(c,item)
 return not(item.Type=='PROJECT_SPC_OVERFLOW_SINK_TEST'and selectedQueueSlot)
end)
function AdvanceProject(c,item)
 local selected=CheckQueueItemSelected()
 local previous=selectedQueueSlot;selectedQueueSlot=selected
 local ok,allowed=pcall(adapters.BeforeAll,c,item,function()return selected end)
 selectedQueueSlot=previous
 if not ok then error(allowed,0)end
 if allowed and not selected then return baseAdvance(c,item)end
end
adapters.Each('Publish',function(e,method)adapters.Hook(Events,'GameCoreEventPublishComplete',e,method)end)
adapters.Each('Pulse',function(e,method)adapters.Hook(Events,'GameCoreEventPublishComplete',e,method)end)
adapters.Each('Warm',function(e,method)
 adapters.Hook(Events,'LoadScreenClose',e,method)
 adapters.Hook(Events,'LocalPlayerTurnBegin',e,method) -- only an uninitialized availability generation can enumerate
end)
-- Keep one listener per adapter and the original event-major registration order.
for _,name in ipairs({'CityProductionChanged','CityProductionQueueChanged','CityProductionUpdated'})do
 adapters.Each('Queue',function(e,method)adapters.Hook(Events,name,e,method)end)
end
adapters.Hook(LuaEvents,'SPC_TimedProjectDisplayChanged',nil,nil,function(pid,id)
 local c=UI.GetHeadSelectedCity()
 if c and c:GetOwner()==pid and c:GetID()==id and not ContextPtr:IsHidden()then Refresh()end
end)

-- B202 exact normal-unit queue admission, preserving the native insert mode.
local baseBuildUnit=BuildUnit
trainingSelection=adapters.Add('ExpeditionTrainingUI',one('UNIT_SPC_EXPEDITION_SPY'),{'SPC_ExpeditionQueueRead','SPC_ExpeditionOffMapCount'},function()
 include('ExpeditionTrainingUI')
 local listener
 if observers then pcall(function()listener=observers.Production(SPCP0)end)end
 return SPCExpeditionTrainingUI.New(SPCP0,send,notify,baseBuildUnit,listener)
end,{Render={10,'Items'}})
function BuildUnit(c,item)
 if item.Type~='UNIT_SPC_EXPEDITION_SPY' then return baseBuildUnit(c,item)end
 if adapters.Before(trainingSelection,c,item,CheckQueueItemSelected())then return baseBuildUnit(c,item)end
end
local baseRemoveQueueItem=RemoveQueueItem
function RemoveQueueItem(index)
 local c=UI.GetHeadSelectedCity()
 if index==0 then adapters.Call(dialogueSelection,'CancelSelection',c);adapters.Call(engineeringSelection,'CancelSelection',c);adapters.Call(manuscriptSelection,'CancelSelection',c)end
 adapters.Call(trainingSelection,'CancelQueue',c,index)
 return baseRemoveQueueItem(index)
end
adapters.Hook(Events,'GameCoreEventPublishComplete',trainingSelection,'Pulse')
adapters.Hook(Events,'GameCoreEventPlaybackComplete',trainingSelection,'RefreshFacts')
adapters.Hook(Events,'PlayerTurnActivated',trainingSelection,'Invalidate')
adapters.Hook(LuaEvents,'SPC_ManagementCapacityChanged',trainingSelection,'Invalidate')

-- Observe native replacement intent without changing its parameters. This also
-- covers ordinary building/project selection replacing the reserved queue slot.
local baseGetBuildInsertMode=GetBuildInsertMode
function GetBuildInsertMode(parameters)
 local result=baseGetBuildInsertMode(parameters)
 if parameters[CityOperationTypes.PARAM_INSERT_MODE]==CityOperationTypes.VALUE_REPLACE_AT then
  local c=UI.GetHeadSelectedCity();local index=parameters[CityOperationTypes.PARAM_QUEUE_DESTINATION_LOCATION]
  adapters.Call(trainingSelection,'CancelQueue',c,index)
  local row=GameInfo.Projects['PROJECT_SPC_ERA_DIALOGUE']
  local selectingDialogue=row and type(row.Hash)=='number'and parameters[CityOperationTypes.PARAM_PROJECT_TYPE]==row.Hash
  if index==0 and not selectingDialogue then adapters.Call(dialogueSelection,'CancelSelection',c)end
  local engineering=GameInfo.Projects['PROJECT_SPC_ENGINEERING_STUDY']
  local selectingEngineering=engineering and parameters[CityOperationTypes.PARAM_PROJECT_TYPE]==engineering.Hash
  if index==0 and not selectingEngineering then adapters.Call(engineeringSelection,'CancelSelection',c)end
  local manuscript=GameInfo.Projects['PROJECT_SPC_RESEARCH_MANUSCRIPT']
  local selectingManuscript=manuscript and parameters[CityOperationTypes.PARAM_PROJECT_TYPE]==manuscript.Hash
  if index==0 and not selectingManuscript then adapters.Call(manuscriptSelection,'CancelSelection',c)end
 end
 return result
end

-- The verified native/HD base installs global OnShutdown. Preserve that callback.
local nativeShutdown=OnShutdown
ContextPtr:SetShutdown(function()
 adapters.Close()
 if nativeShutdown then nativeShutdown()end
end)

-- Publish readers only after all successful adapters and native hooks are wired.
adapters.Each('Connect',function(e,method)adapters.Call(e,method)end)
