-- B394 optional observer: deleting/disabling its module leaves this tap inert.
pcall(include,'CultureDiagnostics')
local function cultureObserve(point,build)
 pcall(function()
  local d=SPCCultureDiagnostics
  if d and d.ENABLED then d.Emit('CULTURE_GP',point,build)end
 end)
end
include("RuntimeCore")
include("SelectedCityReports")
include("RuntimeGC")
include("SafeCallbacks")
include("RuntimeComposition")
include("Lv4CopyRead")
include("NetworkPresentation")
local P=SPCP0
local onStage,onHistory,onTourism,onNetwork,onNetworkWait
pcall(function()
  include('Probe')
  local m=SPCProbe
  if m then
    onStage,onHistory,onTourism,onNetwork,onNetworkWait=m.Stage,m.History,m.Tourism,m.Network,m.NetworkWait
  end
end)
ExposedMembers.SPC_P0={Version=P.VERSION,Stage="STARTING",Events={}}
local shared=ExposedMembers.SPC_P0
local composition=SPCRuntimeComposition.New(shared)
-- Diagnostic observers are protected and never control startup or reconciliation.
local results={}
local readiness
pcall(function()
  include('ExpeditionTrainingDiagnostics')
  SPCExpeditionTrainingDiagnostics.BindGameplay(P,results)
end)
pcall(function()include('ReadinessSummary');readiness=SPCReadinessSummary.Start(P,shared)end)
local routeObserver,prepareMemory
ExposedMembers.SPC_Performance=nil
pcall(function()
  local m=SPCPerformance
  if m then
    routeObserver,prepareMemory=m.Routes,m.PrepareMemoryObserver
    ExposedMembers.SPC_Performance=m.New()
  end
end)
ExposedMembers.SPC_NetworkRequestInFlight=false
local function stage(value)
  shared.Stage=value
  local line="[SPC]["..P.VERSION.."][GAMEPLAY] "..value
  shared.Events[#shared.Events+1]=line
  if #shared.Events>32 then table.remove(shared.Events,1) end
  if onStage then pcall(onStage,line) end
end
-- Request-caused dirty notification; committed receipts are revalidated by the real action.
local function refreshInvestmentSupport(playerID,result)
 if not shared.FactChanges then return end
 local committed=type(result)=='table' and result.cause=='INVESTMENT_COMMITTED' and (result.status=='COMMITTED' or result.status=='ALREADY_COMMITTED')
 local reference=committed and result.reference
 local event={owner=playerID,cityID=committed and result.city or nil,
  reference=reference and table.concat({reference.owner,reference.cityID,reference.x,reference.y,result.anchor.token},':') or nil,
  kinds=committed and {'POTENTIAL','ACTIVE'} or {'ACTIVE','D','WORKERS'},
  cause=committed and (result.status=='COMMITTED' and 'INVESTMENT_COMMITTED' or 'INVESTMENT_RECOVERY') or 'REQUEST_FACTS_DIRTY',
  revision=committed and result.revision or nil,investment=committed and result.status=='COMMITTED' and result or nil}
 shared.FactChanges.Emit(event)
end
local function request(playerID,params)
  shared.RequestIngress=shared.RequestIngress or {count=0}
  local ingress=shared.RequestIngress;ingress.count=ingress.count+1
  ingress.player=playerID;ingress.shape=type(params)
  ingress.action=type(params)=='table' and P.Scalar(params.Action) or 'NO_TABLE'
  ingress.token=type(params)=='table' and P.Scalar(params.Token) or 'NO_TABLE'
  if type(params)=='table' and params.Action=='DIALOGUE_SAMPLE' then
    shared.DialogueIngress={player=playerID,token=P.Scalar(params.Token),seq=P.Scalar(params.Seq),dataBytes=type(params.Data)=='string' and #params.Data or -1}
  end
  if type(params)~="table" or type(params.Token)~="string" or #params.Token>100 then return end
  -- Return a bounded diagnostic failure instead of silently dropping an eligible UI's request.
  local eligible,eligibilityReason=P.IsTestPlayer(playerID)
  if not eligible then
    shared.RequestToken=params.Token
    shared.FailureAt="PLAYER_ELIGIBILITY"
    shared.Stage="ERROR 玩家资格检查未通过："..tostring(eligibilityReason)
    return
  end
  if type(params.Action)=='string' and params.Action:match('^REST_') then
    if shared.Restructuring then shared.Restructuring.Request(playerID,params)end;return
  end
  if params.Action=='MEMORY_GC_READ' or params.Action=='MEMORY_GC_COLLECT' or params.Action=='MEMORY_GC_AUTO_ON' or params.Action=='MEMORY_GC_AUTO_OFF' then
    local ok,out=pcall(function()
      local d=shared.MemoryObservation;assert(d,'GC diagnostic not initialized')
      if params.Action=='MEMORY_GC_COLLECT' then return d.CollectGC(playerID,params.Token) end
      if params.Action=='MEMORY_GC_AUTO_ON' or params.Action=='MEMORY_GC_AUTO_OFF' then return d.SetAutoGC(playerID,params.Action=='MEMORY_GC_AUTO_ON',params.Token) end
      return d.ReadGC(playerID)
    end)
    shared.Snapshot=ok and out or ('GC诊断不可用；停止本次测试：'..P.Scalar(out));shared.LastToken=params.Token;return
  end
  if params.Action=='EVENT_ORDER_TOGGLE' then
    local ok,out=pcall(function()
      if not shared.EventTiming then return 'B271时序探针已停用。'end
      return shared.EventTiming.Toggle(playerID)
    end)
    shared.Snapshot=ok and out or '事件诊断不可用';shared.LastToken=params.Token;return
  end
  if params.Action=='MEMORY_BEGIN' or params.Action=='MEMORY_READ' then
    local d=shared.MemoryObservation
    local ok,out=pcall(function()
      if not d or not d.Read then return '内存观测未启用。'end
      return d.Read(playerID,params.Action=='MEMORY_BEGIN')
    end)
    shared.Snapshot=ok and out or ('内存观测不可用：'..tostring(out));shared.LastToken=params.Token;return
  end
  if params.Action=='ENGINEERING_STUDY_BEGIN' or params.Action=='ENGINEERING_STUDY_SYNC' then
    local d=shared.EngineeringStudy
    if d and not d.startupError then
      if params.Action=='ENGINEERING_STUDY_SYNC'then d.Sync(playerID,params.CityID,params.Token)else d.Request(playerID,params)end
    end;return
  end
  if params.Action=='RESEARCH_MANUSCRIPT_BEGIN' or params.Action=='RESEARCH_MANUSCRIPT_SYNC' then
    local d=shared.ResearchManuscript
    if d and not d.startupError then
      if params.Action=='RESEARCH_MANUSCRIPT_SYNC'then d.Sync(playerID,params.CityID,params.Token)else d.Request(playerID,params)end
    end;return
  end
  if params.Action=='DIALOGUE_PROJECT_BEGIN' or params.Action=='DIALOGUE_PROJECT_SYNC' or params.Action=='DIALOGUE_PROJECT_READ' then
    local ok,out=pcall(function()
      local d=assert(shared.DialogueProjects,'时代对话未初始化');assert(not d.startupError,d.startupError)
      if params.Action=='DIALOGUE_PROJECT_SYNC' then d.Sync(playerID,params.CityID,params.Token);return end
      if params.Action=='DIALOGUE_PROJECT_BEGIN' then d.Request(playerID,params);return end
      local c=assert(Players[playerID]:GetCities():FindID(params.CityID),'请选择己方城市')
      return d.Describe(playerID,c)
    end)
    if params.Action=='DIALOGUE_PROJECT_BEGIN'then cultureObserve('DIALOGUE_INGRESS_RESULT',function()local e=not ok and SPCCultureDiagnostics.Error(out)or {};e.owner=playerID;e.city=params.CityID;e.taskStart=params.StartTurn;e.requestResult=ok and 'HANDLER_RETURNED'or 'HANDLER_THREW';return e end)end
    if params.Action=='DIALOGUE_PROJECT_READ' then shared.Snapshot=ok and out or ('时代对话暂停：'..tostring(out));shared.LastToken=params.Token end
    return
  end
  if params.Action=='CLAIM_BEGIN' or params.Action=='CLAIM_SYNC' then
    local claim=shared.ClaimProjects
    if claim and not claim.startupError then
      if params.Action=='CLAIM_SYNC' then claim.Sync(playerID,params.CityID,params.Token) else claim.Request(playerID,params) end
    end
    return
  end
  if params.Action=='TIMED_PROJECT_BEGIN' or params.Action=='TIMED_PROJECT_CANCEL' then
    shared.TimedProject.Request(playerID,params);return
  end
  -- B068 presentation is a disposable mirror, never a source of city state.
  if params.Action=='PROGRESSION_STORE_READ' then
    if not P.IsTestPlayer(playerID) then return end
    local ok,out=pcall(function()
      local c=params.CityID and Players[playerID]:GetCities():FindID(params.CityID)
      return (shared.CityProgressionStore.NativeDescribe or shared.CityProgressionStore.Describe)(playerID,c)
    end)
    shared.Snapshot=ok and out or ('进度保存暂停：'..tostring(out));shared.LastToken=params.Token;return
  end
  if params.Action=='IDENTITY_EXPERIMENT_BEGIN' or params.Action=='IDENTITY_EXPERIMENT_READ' then
    if not P.IsTestPlayer(playerID) then return end
    local ok,out=pcall(function()
      if params.Action=='IDENTITY_EXPERIMENT_BEGIN' then return shared.CityIdentityExperiment.Begin(playerID,Players[playerID]:GetCities():FindID(params.CityID)) end
      return shared.CityIdentityExperiment.Describe(playerID)
    end)
    shared.Snapshot=ok and out or '实验读取失败；未迁移任何专业记录。';shared.LastToken=params.Token;return
  end
  if params.Action=='IDENTITY_RECORD' or params.Action=='IDENTITY_COMPARE' or params.Action=='IDENTITY_DETAIL' then
    if not P.IsTestPlayer(playerID) then return end
    local ok,out=pcall(function()
      if params.Action=='IDENTITY_RECORD' then
        local c=Players[playerID]:GetCities():FindID(params.CityID)
        return shared.CityIdentityRead.Record(playerID,c)
      end
      return shared.CityIdentityRead.Describe(playerID,params.Action=='IDENTITY_DETAIL')
    end)
    shared.Snapshot=ok and out or '城市身份：读取未完成；请选择己方城市。未执行迁移。'
    shared.LastToken=params.Token;return
  end
  if params.Action=='NETWORK_REVALIDATE_FAILURE' then
    if P.IsTestPlayer(playerID) and shared.NetworkBridge and params.Epoch==shared.NetworkBridge.epoch then shared.NetworkBridge.CheckEvidence(true) end
    return
  end
  if params.Action=='CULTURE_INSIGHTS_READ' then
    shared.LastToken=nil;shared.RequestToken=params.Token;shared.Action=params.Action;shared.FailureAt=nil
    local label=params.Action..' '..playerID..':'..P.Scalar(params.CityID)
    local found,c=pcall(function()return params.CityID and Players[playerID]:GetCities():FindID(params.CityID)end)
    if not found then SPCSafeCallbacks.Record(shared,label..' CITY_LOOKUP',c);c=nil end
    stage(label..' HISTORY')
    local report,reason=SPCSelectedCityReports.CultureInsights(playerID,c,shared.CityProgressionStore,onHistory)
    if shared.CultureInsightsTourism and c then
      stage(label..' TOURISM')
      report=report..'\n'..shared.CultureInsightsTourism.Describe(playerID,c)
    end
    if shared.CultureNetwork and c then
      stage(label..' NETWORK')
      report=report..'\n'..shared.CultureNetwork.Describe(playerID,c)
    end
    shared.Snapshot=report;shared.LastToken=params.Token
    stage(label..' '..(reason or 'ACK'));return
  end
  if params.Action=='RESEARCH_TRADITION_READ' then
    if not P.IsTestPlayer(playerID) then return end
    local ok,text=pcall(function()
      local c=assert(Players[playerID]:GetCities():FindID(params.CityID),'TRADITION_CITY_UNKNOWN')
      return shared.ResearchTradition.Describe(playerID,c)
    end)
    shared.Snapshot=ok and text or '学术传统：城市暂不可读';shared.LastToken=params.Token;return
  end
  if params.Action=='RESEARCH_CHAIR_READ' or params.Action=='RESEARCH_CHAIR_DETAIL' then
    if not P.IsTestPlayer(playerID) then return end
    local ok,text=pcall(function()
      local c=assert(Players[playerID]:GetCities():FindID(params.CityID),'CHAIR_CITY_UNKNOWN')
      -- D0072 Research Network panel: Research Guidance, then Academic Collaboration.
      return shared.ResearchChair.Describe(playerID,c,params.Action=='RESEARCH_CHAIR_DETAIL')..'\n\n'..shared.ResearchExchange.Describe(playerID,c)
    end)
    shared.Snapshot=ok and text or '科研网络：城市暂不可读';shared.LastToken=params.Token;return
  end
  if params.Action=='RESEARCH_APPLY_READ' or params.Action=='RESEARCH_APPLY_DETAIL' then
    if not P.IsTestPlayer(playerID) then return end
    local ok,text=pcall(function()
      local c=assert(Players[playerID]:GetCities():FindID(params.CityID),'AP_CITY_UNKNOWN')
      return shared.ResearchApply.Describe(playerID,c,params.Action=='RESEARCH_APPLY_DETAIL')
    end)
    shared.Snapshot=ok and text or '学以致用：城市暂不可读';shared.LastToken=params.Token;return
  end
  if params.Action=='RESEARCH_CROSS_SAMPLE' then shared.ResearchCross.Receive(playerID,params);return end
  if params.Action=='RESEARCH_CROSS_READ' or params.Action=='RESEARCH_CROSS_DETAIL' then
    if not P.IsTestPlayer(playerID) then return end
    local ok,out=pcall(function()
      local c=assert(Players[playerID]:GetCities():FindID(params.CityID),'CROSS_CITY_UNAVAILABLE')
      return shared.ResearchCross.Describe(playerID,c,params.Action=='RESEARCH_CROSS_DETAIL')
    end)
    shared.Snapshot=ok and out or '跨学科研究：城市暂不可读';shared.LastToken=params.Token;return
  end
  if params.Action=='COMPLETENESS_READ' or params.Action=='RESEARCH_INFRA_DETAIL' then
    if not P.IsTestPlayer(playerID) then return end
    shared.RequestToken=params.Token
    local ok,report=pcall(function()
      local c=Players[playerID]:GetCities():FindID(params.CityID)
      assert(c and c:GetOwner()==playerID,'DC_SELECTED_CITY_UNAVAILABLE')
      return shared.ResearchInfrastructure.Describe(playerID,c,params.Action=='RESEARCH_INFRA_DETAIL')
    end)
    shared.Snapshot=ok and report or ('科研基础设施读取未完成：'..tostring(report))
    shared.LastToken=params.Token;return
  end
  if params.Action=='CITY_PRESENTATION_READ' then
    if not P.IsTestPlayer(playerID) then return end
    local service=shared.PlayerActionReplies;local replies
    if params.ReplyChannel~=nil then
      replies=service and service.Presentations
      if not replies or not replies.Accepts(playerID,params)then return end
    end
    local ok,f=pcall(function()
      local c=Players[playerID]:GetCities():FindID(params.CityID)
      assert(c and c:GetOwner()==playerID,'PRESENTATION_CITY_UNAVAILABLE')
      local f=shared.EffectiveFacts.Read(playerID,c)
      f.institutionArchive=shared.CityProgressionStore.InstitutionArchive(playerID,c)
      local good,s=pcall(shared.CityProgressionStore.InstitutionSummary,playerID,c)
      if good and s.token==f.token and s.reference.owner==playerID and s.reference.cityID==c:GetID()
       and s.reference.x==c:GetX() and s.reference.y==c:GetY()then
       f.institutionSummary=s
       if s.tradition then
        local ready,percent,nextAge=pcall(function()
         local speed=GameInfo.GameSpeeds[GameConfiguration.GetGameSpeedType()]
         return SPCResearchTradition.Shadow(s.tradition.age,assert(speed and speed.CostMultiplier)/100)
        end)
        if ready then s.tradition.percent=percent;s.tradition.nextAge=nextAge end
       end
       if s.manuscriptKnown then
        local m=shared.ResearchManuscript;local got,a=pcall(function()return m and m.Summary(playerID)end)
        if got and a then s.manuscripts=a.earned-a.spent;s.reserved=a.reserved else s.manuscriptKnown=false end
       end
      else f.institutionSummary={known=false}end
      -- D0080 read-only snapshot. A failed section has no action or quoted price.
      local good,n=pcall(function()return SPCNetworkPresentation.Read(shared,playerID,c,f.specialization,f.active)end)
      f.network=good and n or {rows={},error=tostring(n)}
      -- Bind to this same selected native city inside the protected read.
      f.presentationX=c:GetX();f.presentationY=c:GetY()
      assert(c:GetOwner()==playerID and c:GetID()==params.CityID,'PRESENTATION_REFERENCE_CHANGED')
      return f
    end)
    local view={token=params.Token,owner=playerID,cityID=params.CityID,
      specialization=ok and f.specialization or nil,potential=ok and f.potential or nil,
      progression=ok and f.progression or nil,institutionArchive=ok and f.institutionArchive or nil,
      institutionSummary=ok and f.institutionSummary or nil,network=ok and f.network or nil,
      investments=ok and f.investmentCount or nil,active=ok and f.active or nil,activeStatus=ok and f.activeStatus or nil,
      x=ok and f.presentationX or nil,
      y=ok and f.presentationY or nil,error=not ok and tostring(f) or nil}
    shared.CityPresentationView=view -- legacy/DEV mirror, not the typed consumer's reply
    if replies then
      local good,accepted,why=false,false,'REPLY_SERVICE_CHANGED'
      if shared.PlayerActionReplies==service and service.Presentations==replies then good,accepted,why=pcall(replies.PublishPresentation,playerID,params,view)end
      if not(good and accepted==true)then SPCSafeCallbacks.Record(shared,'Reply:city-presentation',good and why or accepted)end
      shared.ObserverErrors=shared.ObserverErrors or {}
      shared.ObserverErrors['city-presentation-reply']=not(good and accepted==true)and 'PLAYER_PRESENTATION_REPLY_UNAVAILABLE'or nil
      if not(good and accepted==true)and shared.PlayerActionReplies==service and service.Presentations==replies then pcall(replies.FailPresentation,playerID,params)end
    end
    if results.Presentation then
      pcall(results.Presentation,{owner=playerID,city=params.CityID,requestKey=params.Token,
        specialization=view.specialization,potential=view.potential,active=view.active,activeStatus=view.activeStatus,
        readStatus=ok and 'READY' or 'UNAVAILABLE'},view.error)
    end
    return
  end
  if params.Action=='INSPIRE_STATUS' or params.Action=='INSPIRE_DETAIL' then
    if not P.IsTestPlayer(playerID) then return end
    local c=Players[playerID]:GetCities():FindID(params.CityID)
    shared.CultureInspirationView=nil
    local ok,out=pcall(function()
      assert(c and c:GetOwner()==playerID,'INSP_CITY_UNKNOWN')
      local report,view=shared.CultureInspiration.Describe(playerID,c)
      view.token=params.Token;shared.CultureInspirationView=view;return report
    end)
    shared.Snapshot=ok and out or Locale.Lookup('LOC_SPC_INSPIRATION_PENDING')
    shared.LastToken=params.Token;return
  end
  if type(params.Action)=='string' and params.Action:find('^CULTURE_MEANING_') then
    local ok,out=pcall(function()
      local c=assert(Players[playerID]:GetCities():FindID(params.CityID),'ME_CITY_UNKNOWN')
      assert(c:GetOwner()==playerID,'ME_OWNER_UNKNOWN')
      local report=assert(shared.CultureMeaning,'ME_MODULE_NOT_READY').Describe(playerID,c) -- Read-only; old controls cannot write.
      if params.Action~='CULTURE_MEANING_READ' and params.Action~='CULTURE_MEANING_STATUS' then
        report=report..'\n实验开关已停用；此请求不会启用、撤销或替换正常收益。'
      end
      return report
    end)
    shared.Snapshot=ok and out or '意义延展：当前城市暂不可读。';shared.LastToken=params.Token;return
  end
  if params.Action=='CULTURE_AESTHETIC_READ' or params.Action=='CULTURE_AESTHETIC_DETAIL' then
    local ok,out=pcall(function()
      local c=assert(Players[playerID]:GetCities():FindID(params.CityID),'AE_CITY_UNKNOWN')
      return shared.CultureAesthetic.Describe(playerID,c,params.Action=='CULTURE_AESTHETIC_DETAIL',params.Page)
    end)
    shared.Snapshot=ok and out or '风雅熏陶：城市暂不可读';shared.LastToken=params.Token;return
  end
  if params.Action=='GREAT_WORK_FACTS_READ' or params.Action=='GREAT_WORK_FACTS_DETAIL' then
    local ok,out=pcall(shared.GreatWorkFacts.Describe,playerID,params.CityID,params.Action=='GREAT_WORK_FACTS_DETAIL',params.Page)
    shared.Snapshot=ok and out or '巨作事实：暂不可读，未改变收益。';shared.LastToken=params.Token;return
  end
  if params.Action=='DIALOGUE_SAMPLE' then
    -- Independent facts validation cannot block or substitute for the legacy writer.
    local factsOK,factsAccepted=false,false
    if shared.GreatWorkFacts then
      factsOK,factsAccepted=pcall(shared.GreatWorkFacts.Receive,playerID,params)
      if not factsOK then
        shared.GreatWorkFacts.lastError='GW_RECEIVE_EXCEPTION'
        SPCSafeCallbacks.Record(shared,'GreatWorkFacts:Request',factsAccepted)
      end
    end
    local ok,accepted=pcall(shared.Dialogue.Receive,playerID,params)
    if not ok then
      if shared.Dialogue and P.IsTestPlayer(playerID) then shared.Dialogue.errors[playerID]='DIALOGUE_RECEIVE_EXCEPTION: '..tostring(accepted) end
      SPCSafeCallbacks.Record(shared,'Dialogue:Receive',accepted)
    end
    if factsOK and factsAccepted==true then
      -- Readiness fallback is not a second delivery attempt for failed callbacks.
      -- Keep legacy sample-pair confirmation independent of any one ability.
      for _,name in ipairs({'CultureMeaning','CultureInspiration'})do
        local consumer=shared[name]
        if consumer then
          local status=shared.GreatWorkFacts.ConsumerStatus(name)
          if not status or status.pending==0 then
            local ready,why=pcall(consumer.CollectionConfirmed,playerID)
            if not ready then
              consumer.error='GW_CONSUMER_READY_FAILED'
              SPCSafeCallbacks.Record(shared,name..':CollectionConfirmed',why)
            end
          end
        end
      end
    end
    if factsOK and factsAccepted==true and ok and accepted==true then
      local confirmed,why=pcall(shared.Dialogue.ConfirmSamplePair,playerID,params)
      if not confirmed then SPCSafeCallbacks.Record(shared,'Dialogue:ConfirmSamplePair',why)end
    end
    return
  end
  if type(params.Action)=='string' and params.Action:find('^DEVELOPMENT_') then
    local ok,out=pcall(function()
      local d=assert(shared.DevelopmentInvestment,'DEVELOPMENT_MODULE_NOT_LOADED')
      d.Request(playerID,params)
      return d.Describe(playerID,assert(Players[playerID]:GetCities():FindID(params.CityID),'DEVELOPMENT_CITY_UNKNOWN'))
    end)
    shared.Snapshot=ok and out or '发展投资暂不可用，请查看合同面板。';shared.LastToken=params.Token;return
  end
  if type(params.Action)=='string' and params.Action:find('^CAPITAL_') then
    local ok,out=pcall(function()
      local d=assert(shared.CapitalInvestment,'CAPITAL_MODULE_NOT_LOADED')
      d.Request(playerID,params)
      return d.Describe(playerID,assert(Players[playerID]:GetCities():FindID(params.CityID),'CAPITAL_CITY_UNKNOWN'))
    end)
    shared.Snapshot=ok and out or '资本投资暂不可用，请查看合同面板。';shared.LastToken=params.Token;return
  end
  if type(params.Action)=='string' and params.Action:find('^COMMERCE_') then
    local ok,out=pcall(function()
      local d=assert(shared.Commerce,'COM_MODULE_NOT_LOADED')
      assert(params.Action=='COMMERCE_READ' or params.Action=='COMMERCE_SELECT','COM_LEGACY_RETIRED')
      d.Request(playerID,params)
      local c=assert(Players[playerID]:GetCities():FindID(params.CityID),'COM_CITY_UNKNOWN')
      return d.Describe(playerID,c)
    end)
    shared.Snapshot=ok and out or ('商业化暂不可用：'..(tostring(out):match('COM_[A-Z_]+') or 'COM_STATE_UNKNOWN'))
    shared.LastToken=params.Token;return
  end
  if params.Action=='DISCOUNT_READ' then
    if not P.IsTestPlayer(playerID) then return end
    local c=Players[playerID]:GetCities():FindID(params.CityID)
    if not c or c:GetOwner()~=playerID then return end
    shared.Snapshot=shared.StandardizationEffects.Describe(playerID,c,params.Page);shared.LastToken=params.Token;return
  end
  if params.Action=="INDUSTRY_HISTORY_READ" then
    if not P.IsTestPlayer(playerID) then return end
    local c=Players[playerID]:GetCities():FindID(params.CityID)
    if not c or c:GetOwner()~=playerID then return end
    shared.Snapshot=shared.Standardization.Describe(playerID,c,params.Page)
    shared.Snapshot=shared.IndustryHistory.Describe(playerID,c)..'\n\n'..shared.CrewProjects.Describe(playerID,c)..'\n\n'..shared.Snapshot
    shared.LastToken=params.Token;return
  end
  if params.Action=="LV4_COPY_READ" then
    if not P.IsTestPlayer(playerID) then return end
    local c=Players[playerID]:GetCities():FindID(params.CityID)
    if not c or c:GetOwner()~=playerID then return end
    shared.Lv4CopyRead=SPCLv4CopyRead.Metadata(P,shared,playerID,c,params.Token)
    shared.Snapshot=SPCLv4CopyRead.RetirementNotice;shared.LastToken=params.Token;return
  end
  if params.Action=="LV4_PERCENT_READ" then
    if not P.IsTestPlayer(playerID) then return end
    local c=Players[playerID]:GetCities():FindID(params.CityID)
    if not c or c:GetOwner()~=playerID then return end
    shared.Snapshot=shared.CultureAesthetic and shared.CultureAesthetic.Describe(playerID,c) or '旧文化专家百分比已退休；新能力等待确认。'
    shared.LastToken=params.Token;return
  end
  if params.Action=="UNIT_ACTION_VIEW" then
    if P.IsTestPlayer(playerID) and type(params.UnitID)=="number" and shared.UnitActions then
      local service=shared.PlayerActionReplies;local replies
      if params.ReplyChannel~=nil then
        replies=service and service.Views
        if not replies or not replies.Accepts(playerID,params)then return end
      end
      local view=shared.UnitActions.ReadView(playerID,params.UnitID,params.Token)
      if replies then
        local ok,accepted,why=false,false,'REPLY_SERVICE_CHANGED'
        if shared.PlayerActionReplies==service and service.Views==replies then ok,accepted,why=pcall(replies.PublishView,playerID,params,view)end
        shared.ObserverErrors=shared.ObserverErrors or {}
        if not(ok and accepted==true)then SPCSafeCallbacks.Record(shared,'Reply:unit-view',ok and why or accepted)end
        shared.ObserverErrors['unit-view-reply']=not(ok and accepted==true)and 'PLAYER_VIEW_REPLY_UNAVAILABLE'or nil
        if not(ok and accepted==true)and shared.PlayerActionReplies==service and service.Views==replies then pcall(replies.FailView,playerID,params)end
      end
    end
    return
  end
  if params.Action=="UNIT_ACTION_SPAWN" or params.Action=="UNIT_ACTION_PREPARE" or params.Action=="UNIT_ACTION_CONFIRM" then
    if not P.IsTestPlayer(playerID) then return end
    local replies
    if params.ReplyChannel~=nil then
      replies=shared.PlayerActionReplies
      if not replies or not replies.Accepts(playerID,params)then return end
    end
    local text,result,outcome=shared.UnitActions.Run(playerID,params)
    if replies then
      local ok,accepted,why=false,false,'REPLY_SERVICE_CHANGED'
      if shared.PlayerActionReplies==replies then ok,accepted,why=pcall(replies.Publish,playerID,params,text,outcome)end
      if not(ok and accepted==true)then SPCSafeCallbacks.Record(shared,'Reply:unit-action',ok and why or accepted)end
      shared.ObserverErrors=shared.ObserverErrors or {}
      shared.ObserverErrors['unit-action-reply']=not(ok and accepted==true)and 'PLAYER_REPLY_UNAVAILABLE'or nil
    else
      shared.Snapshot=text;shared.LastToken=params.Token -- Explicit DEV/legacy compatibility.
    end
    SPCSafeCallbacks.Call(shared,'request-facts',refreshInvestmentSupport,playerID,result)
    return
  end
  if params.Action=="UNIT_TARGETS_READ" then
    if shared.UnitTargets then
      local service=shared.PlayerActionReplies;local replies
      if params.ReplyChannel~=nil then
        replies=service and service.Targets
        if not replies or not replies.Accepts(playerID,params)then return end
      end
      local targets=shared.UnitTargets.Refresh(playerID,params)
      if replies then
        local ok,accepted,why=false,false,'REPLY_SERVICE_CHANGED'
        if shared.PlayerActionReplies==service and service.Targets==replies then ok,accepted,why=pcall(replies.PublishTargets,playerID,params,targets)end
        shared.ObserverErrors=shared.ObserverErrors or {}
        if not(ok and accepted==true)then SPCSafeCallbacks.Record(shared,'Reply:unit-target',ok and why or accepted)end
        shared.ObserverErrors['unit-target-reply']=not(ok and accepted==true)and 'PLAYER_TARGET_REPLY_UNAVAILABLE'or nil
        if not(ok and accepted==true)and shared.PlayerActionReplies==service and service.Targets==replies then pcall(replies.FailTargets,playerID,params)end
      end
    end
    return
  end
  if params.Action=="INDUSTRY_BASE" then
    if shared.IndustrySupport then shared.IndustrySupport.Receive(playerID,params) end
    return
  end
  if params.Action=="LV2_GPP_DIRTY" then
    P.Observe('ui','received')
    pcall(function()local d=SPCCultureDiagnostics;if d and d.ENABLED then
     d.Emit('CULTURE_GPP_DIRTY','GPP_DIRTY_INGRESS',function()return {owner=playerID,city=params.CityID,requestKey=params.Token,
      observerSide='GAMEPLAY',ready=shared.NativeFacts~=nil,recordType=params.FactsChanged==true and 'FACTS_AND_WORKERS'or params.WorkerOnly==true and params.FactsChanged==false and 'WORKERS_ONLY'or 'CONSERVATIVE'}end)
    end end)
    if shared.NativeFacts then
     local workerOnly=params.WorkerOnly==true and params.FactsChanged==false
     if not workerOnly then
      local ok,err=pcall(function()
       local depth=assert(shared.DistrictCompleteness,'UI_DEPTH_PROVIDER_UNAVAILABLE')
       depth.MarkDirty(playerID,nil,'UI_FACTS_DIRTY')
      end)
      shared.ObserverErrors=shared.ObserverErrors or {}
      local safe,text=pcall(tostring,err)
      shared.ObserverErrors.UI_DEPTH_FACTS=not ok and (safe and text:sub(1,180) or 'UI_DEPTH_MARK_FAILED') or nil
     end
     local cid=params.CityID
     if not(workerOnly and type(cid)=='number'and cid>=0 and cid<2147483648 and cid%1==0)then cid=nil end
     shared.NativeFacts.Workers({player=playerID,city=cid},workerOnly and 'UI_WORKERS_DIRTY' or 'UI_FACTS_DIRTY')
    end
    return
  end
  if params.Action=="NETWORK_PUSH" then
    if shared.NetworkBridge then shared.NetworkBridge.Receive(playerID,params) end
    return
  end
  if params.Action=="CAPACITY_READ" or params.Action=="CAPACITY_SET" then
    if not P.IsTestPlayer(playerID) then return end
    -- The confirmed draft is applied whole or not at all; the reply always carries a fresh view.
    local capacity=shared.ManagementCapacity
    local ok,err=true,nil
    if params.Action=="CAPACITY_SET" then ok,err=pcall(function()capacity.Set(playerID,SPCManagementCapacity.Parse(params.Allocations))end)end
    local viewOK,view=pcall(capacity.View,playerID)
    -- ok is the requested action's own outcome: an applied SET stays applied even
    -- when the fresh view cannot be read; that failure is reported separately.
    if params.Action=="CAPACITY_READ" then ok,err=viewOK,not viewOK and view or nil end
    shared.CapacityReply={token=params.Token,ok=ok,reason=not ok and P.Scalar(err) or nil,
     view=viewOK and view or nil,viewReason=not viewOK and P.Scalar(view) or nil}
    if results.ManagementCapacity then pcall(results.ManagementCapacity,'CAPACITY_REQUEST',{owner=playerID,requestAction=params.Action,requestResult=ok,
     reason=not ok and capacity.Code(err) or nil,viewResult=viewOK,viewReason=not viewOK and capacity.Code(view) or nil})end
    return
  end
  if params.Action~="LV2_GPP_READ" and params.Action~="LV2_HOUSING_READ" and params.Action~="INVEST_PREPARE" and params.Action~="INVEST_CONFIRM" and params.Action~="PROGRESSION_READ" and params.Action~="NETWORK_DETAIL" and params.Action~="NETWORK_READ" and params.Action~="RESEARCH_READ" and params.Action~="SPECIALISTS" then return end
  if not P.IsTestPlayer(playerID) then return end
  shared.LastToken=nil
  shared.RequestToken=params.Token
  shared.Action=params.Action
  shared.FailureAt=nil
  stage("RECEIVED "..params.Action)
  local player=Players[playerID]
  local city=type(params.CityID)=="number" and player:GetCities():FindID(params.CityID)
  if not city or city:GetOwner()~=playerID then stage("REJECT_CITY");return end
  if params.Action=="INVEST_PREPARE" or params.Action=="INVEST_CONFIRM" then
    local result
    if params.Action=="INVEST_PREPARE" then
      shared.Snapshot=shared.InvestmentAction.Prepare(playerID,city,params.UnitID,params.Token)
    elseif type(params.PlanToken)=="string" and #params.PlanToken<=400 then
      shared.Snapshot,result=shared.InvestmentAction.Confirm(playerID,city,params.PlanToken)
    else shared.Snapshot="B033 REJECTED: PREPARE_FIRST" end
    shared.LastToken=params.Token -- primary result already returned; observers cannot revoke ACK
    SPCSafeCallbacks.Call(shared,'request-facts',refreshInvestmentSupport,playerID,result)
    shared.LastToken=params.Token;stage("ACK INVESTMENT");return
  end
  if params.Action=="LV2_GPP_READ" then
    shared.Snapshot=shared.Lv2GPP.Describe(playerID,city,params.Token,params.CityID)
    shared.LastToken=params.Token;stage("ACK LV2_GPP");return
  end
  if params.Action=="LV2_HOUSING_READ" then
    shared.Snapshot=shared.Lv2Housing.Describe(playerID,city)
    shared.LastToken=params.Token;stage("ACK LV2_HOUSING");return
  end
  if params.Action=="PROGRESSION_READ" then
    shared.Snapshot=shared.EffectiveFacts.Describe(playerID,city)
    shared.LastToken=params.Token;stage("ACK PROGRESSION");return
  end
  if params.Action=="NETWORK_READ" or params.Action=="NETWORK_DETAIL" then
    shared.Snapshot=shared.NetworkBridge.Report(playerID,city,params.Action=="NETWORK_DETAIL",params.Page)
    shared.LastToken=params.Token;stage("ACK NETWORK");return
  end
  if params.Action=="RESEARCH_READ" then
    local f=shared.EffectiveFacts.Read(playerID,city)
    if f.specialization=='INDUSTRY' then shared.Snapshot=shared.IndustrySupport.Describe(playerID,city)
    else shared.Snapshot=shared.ResearchSupport.Run(playerID,city,params.Action) end
    if shared.Lv3Support then shared.Snapshot=shared.Snapshot..shared.Lv3Support.Describe(playerID,city) end
    if shared.Lv3Effects then shared.Snapshot=shared.Snapshot..shared.Lv3Effects.Describe(playerID,city) end
    shared.LastToken=params.Token;stage("ACK RESEARCH_SUPPORT");return
  end
  if params.Action=="SPECIALISTS" then
    shared.Snapshot=SPCSelectedCityReports.Specialists(city,stage)
    local ok,f=pcall(shared.EffectiveFacts.Read,playerID,city)
    if ok and f.specialization=='INDUSTRY' then
      shared.Snapshot=shared.Snapshot..'\n'..shared.IndustrySupport.Describe(playerID,city)
    else shared.Snapshot=shared.Snapshot..'\n'..shared.ResearchSupport.Run(playerID,city,'READ') end
    shared.Snapshot=shared.Snapshot..shared.Lv3Support.Describe(playerID,city)
    shared.LastToken=params.Token
    stage("ACK "..params.Action)
    return
  end
end
GameEvents.SPC_P0_Request.Add(function(...)
  shared.RequestDepth=(shared.RequestDepth or 0)+1 -- GC scheduling guard only; not transaction authority
  local ok,err=pcall(request,...)
  shared.RequestDepth=shared.RequestDepth-1
  if not ok then shared.FailureAt=shared.Stage;stage("ERROR "..P.Scalar(err)) end
end)
-- Completion status is reported by the protected startup epilogue.

-- Explicit ordered startup entries. Failure containment does not reorder dependencies.


composition.Run('CityIdentityDefinition',{}, {},function()include('CityIdentityRead')end)


composition.Run('FactChanges',{}, {'FactChanges'},function()
 include('FactChanges');local changes=SPCFactChanges.New(shared)
 local draining=false
 local function drain()
  if not composition.sealed or draining then return end;draining=true
  local function run()
   local flushed=changes.Flush()
   if shared.FactBindings then shared.FactBindings.Flush()end
   local network=shared.NetworkBridge
   if flushed and network then network.ResumeProofRegistration(changes)end
  end
  local facts=shared.EffectiveFacts
  local ok,err=pcall(function()if facts then facts.WithPhase('FACT_PROPAGATION',run)else run()end end)
  draining=false
  if not ok then local safe,text=pcall(tostring,err);shared.FactPropagationError=safe and text:sub(1,180) or 'FACT_PROPAGATION_FAILED'end
 end
 local event=P.Field(Events,'GameCoreEventPublishComplete');if event and event.Add then event.Add(drain)end
end,nil,{deferNativeSubscriptions=true})

composition.Run('CityProgressionStore',{'CityIdentityDefinition','FactChanges'},{'CityProgressionStore'},function()
 include('CityProgressionStore');SPCCityProgressionStore.Start(P,shared)
 -- Current production duties only: 32 exits, 24 returns, 4 direct destruction notices. Exact cleanup stays in
 -- each existing owner; retired positive writers/optional observers add no gate.
 for _,row in ipairs({
  {'LegacyCleanup','LegacyCleanup'},
  {'ResearchTraditionEffects','ResearchTradition'},
  {'DistrictCompleteness',nil,'DistrictCompleteness'},
  {'InvestmentAction',nil,'InvestmentAction'},
  {'ResearchSupport','ResearchSupport'},
  {'Lv2Housing','Lv2Housing'},
  {'Lv2GPP','Lv2GPP'},
  {'NetworkBridge','NetworkBridge','NetworkBridge'},
  {'NetworkReception','NetworkReception','NetworkReception'},
  {'IndustrySupport','IndustrySupport','IndustrySupport'},
  {'CrewProjects','CrewProjects','CrewProjects'},
  {'ResearchInfrastructure','ResearchInfrastructure'},
  {'ResearchCross','ResearchCross'},
  {'ResearchApply','ResearchApply'},
  {'ResearchChair','ResearchChair'},
  {'ResearchExchange','ResearchExchange'},
  {'Standardization',nil,'Standardization'},
  {'StandardizationEffects','StandardizationEffects','StandardizationEffects'},
  {'GreatWorkFacts','GreatWorkFacts','GreatWorkFacts'},
  {'CultureAesthetic','CultureAesthetic','CultureAesthetic'},
  {'Dialogue',nil,'Dialogue'},
  {'CultureMeaning','CultureMeaning','CultureMeaning'},
  {'CultureInspiration','CultureInspiration','CultureInspiration'},
  {'ClaimProjects','ClaimProjects'},
  {'EngineeringStudyProjects','EngineeringStudy','EngineeringStudy'},
  {'ResearchManuscript','ResearchManuscript','ResearchManuscript'},
  {'IndustryWonderEffects','IndustryWonderEffects','IndustryWonderEffects'},
  {'Commerce','Commerce','Commerce'},
  {'CapitalInvestment','CapitalInvestment','CapitalInvestment','CapitalInvestment'},
  {'DevelopmentInvestment','DevelopmentInvestment','DevelopmentInvestment','DevelopmentInvestment'},
  {'DialogueProjects','DialogueProjects','DialogueProjects'},
  {'DialogueEffects','DialogueEffects','DialogueEffects'},
  {'CultureInsightsTourism','CultureInsightsTourism','CultureInsightsTourism'},
  {'CultureNetwork','CultureNetwork','CultureNetwork'},
  {'ExpeditionTraining','ExpeditionTraining',nil,'ExpeditionTraining'},
  {'Restructuring','Restructuring','Restructuring','Restructuring'}
 })do composition.RequireCleanup(row[1],row[2],row[3],row[4])end
end)

composition.Run('LegacyCleanup',{'CityProgressionStore'},{'LegacyCleanup'},function()
 -- Register before include/Start: a failed owner must never remove the mandatory exit gate.
 local exit
 shared.CityProgressionStore.RegisterExit('LegacyCleanup',function(...)
  assert(exit,'LEGACY_CLEANUP_UNAVAILABLE');return exit(...)
 end)
 include('LegacyCleanup');local owner=SPCLegacyCleanup.Start(P,shared);exit=owner.Exit
end)

composition.Run('EffectiveFacts',{'CityProgressionStore'},{'EffectiveFacts'},function() include('EffectiveFacts');SPCEffectiveFacts.Start(P,shared) end)

composition.Run('ResearchTradition',{'CityProgressionStore'},{'ResearchTradition'},function() SPCResearchTradition.Start(P,shared) end)

composition.Run('NativeFacts',{'FactChanges'},{'NativeFacts'},function()include('NativeFacts');SPCNativeFacts.New(P,shared)end)

composition.Run('ManagementCapacity',{'EffectiveFacts','NativeFacts'},{'ManagementCapacity'},function()include('ManagementCapacity');SPCManagementCapacity.Start(P,shared,results.ManagementCapacity)end)

composition.Run('ResearchTraditionEffects',{'CityProgressionStore','ResearchTradition','EffectiveFacts','NativeFacts'},{'ResearchTraditionEffects'},function() include('ResearchTraditionEffects');SPCResearchTraditionEffects.Start(P,shared) end,nil,{deferNativeSubscriptions=true})

composition.Run('DistrictCompleteness',{},{'DistrictCompleteness'},function() include('OrdinaryBuildingCatalog');include('DistrictCompleteness');include('CurrentSpecializationFacts');include('ResearchInfrastructureShadow');SPCDistrictCompleteness.Start(P,shared) end)

composition.Run('InvestmentAction',{'CityProgressionStore','EffectiveFacts'},{'InvestmentAction'},function() include('InvestmentAction');SPCInvestmentAction.Start(P,shared) end)

composition.Run('RuntimeRetirement',{'CityProgressionStore'}, {'RuntimeRetirement'},function()include('RuntimeWork');SPCRuntimeWork.StartRetirement(P,shared)end)

composition.Run('ResearchSupport',{'RuntimeRetirement','EffectiveFacts','NativeFacts'},{'ResearchSupport'},function() include('ResearchSupport');SPCResearchSupport.Start(P,shared) end,nil,{deferNativeSubscriptions=true})

composition.Run('Lv2Housing',{'RuntimeRetirement','EffectiveFacts','DistrictCompleteness','NativeFacts'},{'Lv2Housing'},function() include('Lv2Housing');SPCLv2Housing.Start(P,shared) end,nil,{deferNativeSubscriptions=true})

composition.Run('Lv2GPP',{'RuntimeRetirement','EffectiveFacts','NativeFacts'},{'Lv2GPP'},function() include('Lv2GPP');SPCLv2GPP.Start(P,shared) end,nil,{deferNativeSubscriptions=true})

pcall(function()include('CarrierHealthTrace');SPCCarrierHealthTrace.Start(P,shared)end)

composition.Run('NetworkBridge',{'EffectiveFacts','NativeFacts'},{'NetworkBridge','RouteSignalRevision'},function() include('NetworkBridge');SPCNetworkBridge.Start(P,shared,results.NetworkReport,results.NetworkState,results.NetworkHold,routeObserver) end)

composition.Run('IndustrySupport',{'RuntimeRetirement','EffectiveFacts','CityProgressionStore','NativeFacts'},{'IndustrySupport'},function() include('IndustrySupport');SPCIndustrySupport.Start(P,shared,results.IndustrySupport) end,nil,{deferNativeSubscriptions=true})

composition.Run('Lv3Support',{'RuntimeRetirement','EffectiveFacts','LegacyCleanup'},{'Lv3Support'},function() SPCLegacyCleanup.StartLv3Support(P,shared) end)

composition.Run('Lv3Effects',{'RuntimeRetirement','EffectiveFacts','NativeFacts','LegacyCleanup'},{'Lv3Effects'},function() SPCLegacyCleanup.StartLv3Effects(P,shared) end)

composition.Run('UnitTargets',{'EffectiveFacts'},{'UnitTargets'},function() include('UnitTargets');SPCUnitTargets.Start(P,shared) end)

composition.Run('UnitActions',{'CityProgressionStore','InvestmentAction','UnitTargets'},{'UnitActions'},function() include('UnitActions');SPCUnitActions.Start(P,shared) end)

-- B412 removable observation seams only; neither result controls Crew startup.
local crewCompletionObservation
pcall(function()include('CrewCompletionDiagnostics');crewCompletionObservation=SPCCrewCompletionDiagnostics.Start(P,'GAMEPLAY')end)
composition.Run('CrewProjects',{'CityProgressionStore','EffectiveFacts'},{'CrewProjects'},function() include('CrewProjects');SPCCrewProjects.Start(P,shared,nil,results.CrewProjects) end)
pcall(function()if crewCompletionObservation then crewCompletionObservation.After()end end)

composition.Run('PlayerActionReplies',{'UnitActions'},{'PlayerActionReplies'},function() include('PlayerActionReplies');SPCPlayerActionReplies.Start(P,shared) end)

composition.Run('ResearchInfrastructure',{'RuntimeRetirement','EffectiveFacts','DistrictCompleteness','NativeFacts'},{'ResearchInfrastructure'},function() include('ResearchInfrastructure');SPCResearchInfrastructure.Start(P,shared) end,nil,{deferNativeSubscriptions=true})

composition.Run('ResearchCross',{'RuntimeRetirement','EffectiveFacts','NativeFacts'},{'ResearchCross'},function() include('ResearchCross');SPCResearchCross.Start(P,shared) end,nil,{deferNativeSubscriptions=true})

composition.Run('ResearchApply',{'EffectiveFacts','DistrictCompleteness','NativeFacts'},{'ResearchApply'},function() include('ResearchApply');SPCResearchApply.Start(P,shared) end,nil,{deferNativeSubscriptions=true})

composition.Run('ResearchChair',{'EffectiveFacts','DistrictCompleteness','NetworkBridge','NativeFacts'},{'ResearchChair'},function() include('ResearchChair');SPCResearchChair.Start(P,shared) end,nil,{deferNativeSubscriptions=true})

composition.Run('ResearchExchange',{'EffectiveFacts','DistrictCompleteness','NetworkBridge','NativeFacts'},{'ResearchExchange'},function() include('ResearchExchange');SPCResearchExchange.Start(P,shared) end,nil,{deferNativeSubscriptions=true})


composition.Run('IndustryHistory',{'CityProgressionStore'},{'IndustryHistory'},function() include('IndustryHistory');SPCIndustryHistory.Start(P,shared,results.IndustryHistory) end)

composition.Run('Standardization',{'CityProgressionStore','EffectiveFacts'},{'Standardization'},function() include('StandardizationCatalog');include('Standardization');SPCStandardization.Start(P,shared,results.Standardization) end)

composition.Run('PurchaseLoadCleanup',{},{},function()
 if not SPCLegacyCleanup then include('LegacyCleanup')end
 SPCLegacyCleanup.InstallPurchaseLoad(P)
end)

composition.Run('StandardizationEffects',{'CityProgressionStore','Standardization','NetworkBridge','EffectiveFacts','NativeFacts'},{'StandardizationEffects'},function() include('StandardizationEffects');SPCStandardizationEffects.Start(P,shared,results.StandardizationEffects) end,nil,{deferNativeSubscriptions=true})

composition.Run('GreatWorkLoadCleanup',{},{'GreatWorkLoadCleanup'},function()
 if not SPCLegacyCleanup then include('LegacyCleanup')end
 SPCLegacyCleanup.StartGreatWorkLoad(P,shared)
end)

composition.Run('GreatWorkFacts',{},{'GreatWorkFacts'},function() include('GreatWorkFacts');SPCGreatWorkFacts.Start(P,shared) end)

composition.Run('CultureAesthetic',{'CityProgressionStore','GreatWorkFacts','EffectiveFacts','DistrictCompleteness','Lv3Effects','RuntimeRetirement','NativeFacts'},{'CultureAesthetic'},function() include('CultureAesthetic');SPCCultureAesthetic.Start(P,shared) end,nil,{deferNativeSubscriptions=true})

composition.Run('Dialogue',{'GreatWorkFacts','LegacyCleanup'},{'Dialogue'},function() SPCGreatWorkFacts.StartDialogueTransport(P,shared) end)

composition.Run('CultureMeaning',{'CityProgressionStore','GreatWorkFacts','EffectiveFacts','DistrictCompleteness','Dialogue','NativeFacts'},{'CultureMeaning'},function() include('CultureMeaning');SPCCultureMeaning.Start(P,shared) end,nil,{deferNativeSubscriptions=true})

composition.Run('CultureInspiration',{'CityProgressionStore','GreatWorkFacts','EffectiveFacts','NativeFacts'},{'CultureInspiration'},function() include('CultureInspiration');SPCCultureInspiration.Start(P,shared) end,nil,{deferNativeSubscriptions=true})

composition.Run('CommerceLegacyCleanup',{'RuntimeRetirement'},{'CommerceLegacyCleanup'},function()
 if not SPCLegacyCleanup then include('LegacyCleanup')end
 SPCLegacyCleanup.StartCommerceLoad(P,shared)
end)


-- Preserve the deliberate legacy-inheritance isolation boundary and observer order.
shared.CityInheritanceRead=nil
shared.InheritanceShadow=nil
shared.CityInheritance=nil
shared.OnPermanentCityWrite=nil
shared.InheritanceIsolation=true


composition.Run('TimedProjectReaders',{'CityProgressionStore'},{'TimedProjectReaders'},function()include('TimedProjectReaders');SPCTimedProjectReaders.New(P,shared)end)

composition.Run('ClaimProjects',{'CityProgressionStore'},{'ClaimProjects'},function() include('ClaimProjects');SPCClaimProjects.Start(P,shared) end)

composition.Run('IndustrySupportBind',{'IndustrySupport'},{},function() shared.IndustrySupport.BindPermanentWrites() end)

composition.Run('EngineeringStudyProjects',{'CityProgressionStore','EffectiveFacts','IndustryHistory','NativeFacts'},{'EngineeringStudy'},function() include('EngineeringStudyProjects');SPCEngineeringStudyProjects.Start(P,shared,results.EngineeringStudyProjects) end)

composition.Run('ResearchManuscript',{'CityProgressionStore','EffectiveFacts','NativeFacts'},{'ResearchManuscript'},function() include('ResearchManuscriptProjects');SPCResearchManuscriptProjects.Start(P,shared) end)

composition.Run('IndustryWonderEffects',{'CityProgressionStore','EffectiveFacts','NativeFacts'},{'IndustryWonderEffects'},function() include('IndustryWonderEffects');SPCIndustryWonderEffects.Start(P,shared,results.IndustryWonderEffects) end,nil,{deferNativeSubscriptions=true})

composition.Run('CrewProjectsBind',{'CrewProjects'},{},function() shared.CrewProjects.BindPermanentWrites() end)

composition.Run('Commerce',{'CityProgressionStore','EffectiveFacts','NetworkBridge','CommerceLegacyCleanup','NativeFacts'},{'Commerce'},function() include('Commerce');SPCCommerce.Start(P,shared,results.Commerce,results.CommerceTurn) end)

composition.Run('CapitalInvestment',{'CityProgressionStore','EffectiveFacts','Commerce','NetworkBridge'},{'CapitalInvestment'},function() include('CapitalInvestment');SPCCapitalInvestment.Start(P,shared) end)

composition.Run('DevelopmentInvestment',{'CityProgressionStore','EffectiveFacts','NetworkBridge'},{'DevelopmentInvestment'},function() include('DevelopmentInvestment');SPCDevelopmentInvestment.Start(P,shared,results.DevelopmentInvestment) end)

composition.Run('DialogueProjects',{'CityProgressionStore','EffectiveFacts','GreatWorkFacts','NativeFacts'},{'DialogueProjects'},function() include('DialogueProjects');SPCDialogueProjects.Start(P,shared) end)

composition.Run('DialogueEffects',{'CityProgressionStore','Dialogue','EffectiveFacts','GreatWorkFacts','NativeFacts'},{'DialogueEffects'},function() include('DialogueEffects');SPCDialogueEffects.Start(P,shared) end,nil,{deferNativeSubscriptions=true})

composition.Run('CityIdentityRead',{},{'CityIdentityRead'},function() SPCCityIdentityRead.Start(P,shared) end)

composition.Run('CityIdentityMapping',{},{'CityIdentityExperiment'},function() include('CityIdentityExperiment');include('CityIdentityMapping');SPCCityIdentityMapping.Start(P,shared) end)

composition.Run('TimedProject',{},{'TimedProject'},function() include('TimedProject');SPCTimedProject.Start(P,shared) end)

composition.Run('MemoryObservation',{},{'MemoryObservation','MemoryEvidence'},function()
 SPCRuntimeGC.Start(P,shared,prepareMemory)
end)

composition.Run('CultureInsightsTourism',{'CityProgressionStore','EffectiveFacts','NativeFacts'},{'CultureInsightsTourism'},function() include('CultureInsightsTourism');SPCCultureInsightsTourism.Start(P,shared,onTourism) end,nil,{deferNativeSubscriptions=true})

composition.Run('CultureNetwork',{'CityProgressionStore','EffectiveFacts','NetworkBridge','NativeFacts'},{'CultureNetwork'},function() include('CultureNetwork');SPCCultureNetwork.Start(P,shared,results.CultureNetwork,onNetwork,onNetworkWait) end,nil,{deferNativeSubscriptions=true})

composition.Run('ExpeditionSpyGate',{'CityProgressionStore','EffectiveFacts'},{'ExpeditionGate'},function() include('ExpeditionSpyStore');include('ExpeditionSpyGate');SPCExpeditionSpyGate.Start(P,shared,results.GateUnit) end)

composition.Run('ExpeditionTraining',{'ExpeditionSpyGate','CityProgressionStore','EffectiveFacts'},{'ExpeditionTraining'},function() include('ExpeditionTraining');SPCExpeditionTraining.Start(P,shared,results.Training) end)

composition.Run('Restructuring',{'CityProgressionStore','EffectiveFacts','NativeFacts'},{'Restructuring'},function() include('Restructuring');SPCRestructuring.Start(P,shared,results.Restructuring) end,{{ExposedMembers,'SPC_RestructuringViews'}})

composition.Run('LevelBannerState',{'CityProgressionStore','EffectiveFacts'},{'LevelBanners'},function() include('LevelBannerState');SPCLevelBannerState.Start(P,shared) end)


composition.Run('NetworkReception',{'CityProgressionStore','EffectiveFacts','NetworkBridge','NativeFacts'},{'NetworkReception'},function() include('NetworkReception');SPCNetworkReception.Start(P,shared) end,nil,{deferNativeSubscriptions=true})
composition.Run('FactConsumerBindings',{'FactChanges'},{'FactBindings'},function()include('FactConsumerBindings');SPCFactConsumerBindings.New(shared)end)

-- Composition completion is diagnostic; it does not assert Store/effects readiness.
local startupFailures=composition.Complete()
if shared.TimedProjectReaders then pcall(shared.TimedProjectReaders.Seal)end
pcall(stage,startupFailures==0 and 'INITIALIZED ISOLATED_PROBES USER_GAME_TEST_REQUIRED'
 or ('INITIALIZED_PARTIAL STARTUP_FAILURES='..startupFailures..' USER_GAME_TEST_REQUIRED'))
if readiness then pcall(readiness.Seal)end

-- Install after original listeners; observational append only.
if shared.CapitalInvestment then
 pcall(function()include('CapitalInvestmentDiagnostics');SPCCapitalInvestmentDiagnostics.Start(P,shared.CapitalInvestment)end)
end
pcall(function()include('EventTimingDiagnostics');SPCEventTimingDiagnostics.Start(P,shared,'GAMEPLAY')end)

-- B399 optional read-only boundary observer; no composition/business dependency.
pcall(function()include('PlaytestBoundaryDiagnostics');SPCPlaytestBoundaryDiagnostics.Start(P,shared)end)

-- B558 optional city-ownership probe; reads shared.OwnershipFailures only, deletable.
pcall(function()include('OwnershipDiagnostics');SPCOwnershipDiagnostics.Start(P,shared)end)
