"""B189 Spy=1 native-name observation gate regression (extends prior fixture). Native travel/coexistence/rewards remain USER_GAME_TEST.
Reuses the preceding fixture environment; exercises actual current Lua/SQL/UI.
External DB is read-only and copied in memory. No ordinary Spy definitions change.
"""
from pathlib import Path
import re, sqlite3, unittest, zlib, xml.etree.ElementTree as ET
import test_expedition_gate as previous
from project_paths import external_database
from retired_crew_sources import B223, package
R=Path(__file__).resolve().parents[1]

def gate(ui=False, window=False, *, samples=None):
    l = previous.Gate.environment()
    if ui or window:
        previous.Reader.environment(l)
    if window:
        previous.Window.environment(l)
    l.execute("""
      gameProperties={};storeWrites=0
      function Game:GetProperty(k)if storeReadError then error('read failed')end;return gameProperties[k]end
      function Game:SetProperty(k,v)
       storeWrites=storeWrites+1
       if storeThrowBefore then error('write failed')end
       if not storeNoop then gameProperties[k]=v end
       if storeThird then gameProperties[k]={schema=1,owner=2,generation=99,revision=99,state={owner=2,phase='HELD'}}end
       if storeMalformed then gameProperties[k]='bad' end
       if storeThrowAfter then error('write returned error')end
      end
      P.SetProperty=function(o,k,v)return o:SetProperty(k,v)end
      kind='UNIT_SPC_EXPEDITION_SPY';info[100].UnitType=kind;info[100].Spy=true
      info[100].Name='LOC_TEST_DEFAULT';info[kind]=info[100]
      info[103]={UnitType='UNIT_SPY',Spy=true,Hash=103,PromotionClass='PROMOTION_CLASS_SPY'};info.UNIT_SPY=info[103]
      local originalUnit=unit
      function unit(...)
       local u=originalUnit(...);u.properties={};u.name=u.type_==100 and 'LOC_TEST_DEFAULT' or 'Native Spy'
       function u:GetName()return self.name end
       function u:GetProperty(k)return self.properties[k]end
       function u:SetProperty(k,v)properties=properties+1;error('Spy identity gate must not write Unit Properties')end
       function u:GetSpyOperation()return self.operation or -1 end
       return u
      end
      units={};nativeCalls=0;nativeAllow=true;trainable=true;offmap=0;sourceTurns=0
      -- Mock engine assignment only; native pool support remains an in-game gate.
      nativeName='LOC_CITIZEN_TEST_A';nameConfirmCalls=0
      local nativeInit=UnitManager.InitUnit
      UnitManager.InitUnit=function(...)
       local u=nativeInit(...);if u then u.name=nativeName end;return u
      end
      PlayerConfigurations={[2]={GetCivilizationTypeName=function()return civilization or 'CIVILIZATION_SPC_TEST' end}}
      P.PlayerConfigurations=PlayerConfigurations
      -- B212: foreign civilizations and an in-memory archive-city Insight history.
      PlayerConfigurations[3]={GetCivilizationTypeName=function()return 'CIVILIZATION_TARGET' end}
      PlayerConfigurations[4]={GetCivilizationTypeName=function()return 'CIVILIZATION_SECOND' end}
      insightRecords={};insightWrites=0
      shared.CityProgressionStore=shared.CityProgressionStore or {RegisterExit=function()end,RegisterDestruction=function()end}
      -- Live Store interface (B574): an ordinary city's proved identity is its matching binding.
      shared.CityProgressionStore.HistoricalReference=shared.CityProgressionStore.HistoricalReference or function(c)
       local t=c:GetProperty('SPC_DEV_BINDING_B013_TOKEN');assert(t,'PROGRESSION_BINDING_UNAVAILABLE')
       return {token=t,owner=c:GetOwner(),cityID=c:GetID(),x=c:GetX(),y=c:GetY()}
      end
      shared.CityProgressionStore.ExpeditionInsights=function(pid,c)local o={};for k,v in pairs(insightRecords)do o[k]=v end;return o end
      shared.CityProgressionStore.AddExpeditionInsight=function(pid,c,civ,cat,turn)
       local k=civ..':'..cat;if insightRecords[k] then return false end
       insightRecords[k]={civ=civ,category=cat,turn=turn};insightWrites=insightWrites+1;return true
      end
      poolRows={{CivilizationType='CIVILIZATION_SPC_TEST',CitizenName='LOC_CITIZEN_TEST_A',Female=0,Modern=0},
       {CivilizationType='CIVILIZATION_SPC_TEST',CitizenName='LOC_CITIZEN_TEST_B',Female=1,Modern=1},
       {CivilizationType='CIVILIZATION_OTHER',CitizenName='LOC_CITIZEN_OTHER',Female=0,Modern=0}}
      GameInfo=GameInfo or {Units=info}
      GameInfo.CivilizationCitizenNames=function()
       local n=0;return function()n=n+1;return poolRows[n]end
      end
      P.GameInfo=GameInfo
      -- Gameplay-only fixture intentionally exposes no off-map Spy API.
      -- That evidence is read in UI and sent as an explicit current-turn sample.
      -- A trained native birth replaces the retired free prototype setup.
      rawreq=req
      function trainUnnamed(token)
       local t=shared.ExpeditionGate.Training
       t.Reserve(2,1,token);t.Evidence(2,token,'trainingQueued',true)
       units[40]=unit(40,100,2,1,1);units[40].name=nativeName
       t.Evidence(2,token,'trainingBorn',40);t.Evidence(2,token,'trainingCompleted',true)
       t.Finish(2,token)
       trainedBirths=(trainedBirths or 0)+1
      end
      function formTeam(token)
       trainUnnamed(token)
       local result=confirmName(token..':name',40)
       assert(result.phase=='CREATED' and result.trainingToken==token and not result.error,result.error)
       return result
      end
      function confirmName(token,id,name)
       handler(2,{Action='NAME',Token=token,UnitID=id or 40,Name=name or units[id or 40].name,NameOffmapChecked=true,NameSampleTurn=currentTurn})
       return ExposedMembers.SPC_ExpeditionGateReply
      end
      Locale=Locale or {Lookup=function(s)return s end}
      local baseLookup=Locale.Lookup
      Locale.Lookup=function(s,...)
       if s=='LOC_SPC_EXPEDITION_SPY_NAME_PREFIX' then return '人文考察团·' end
       if s=='文化城' then return s end
       return baseLookup(s,...)
      end
      GameInfo=GameInfo or {Units=info};GameInfo.UnitOperations={UNITOPERATION_SPY_GAIN_SOURCES={Index=27,Hash=900}}
      function nativeDispatch(token,overrides)
       local p={NativeAllowed=true};for k,v in pairs(overrides or {})do p[k]=v end;return dispatch(token,p)
      end
    """)
    l.execute((R/'Mod/PropertyCell.lua').read_text())
    l.execute((R/'Mod/ExpeditionSpyStore.lua').read_text())
    l.execute((R/'Mod/ExpeditionEntry.lua').read_text())
    # B576: the Gate records first mission-read causes through the real SafeCallbacks log.
    if not l.eval('SPCSafeCallbacks'):l.execute((R/'Mod/SafeCallbacks.lua').read_text())
    if samples:
        l.execute((R/'Mod/ExpeditionTrainingDiagnostics.lua').read_text())
        l.execute(samples)
    l.execute((R/'Mod/ExpeditionSpyGate.lua').read_text());l.execute("SPCExpeditionSpyGate.Start(P,shared,nil,sampleFactory);ExposedMembers.SPC_P0=shared;local h=handler;handler=function(pid,p)if p.Action=='NAME' then nameConfirmCalls=nameConfirmCalls+1 end;return h(pid,p)end")
    if ui or window:
        l.execute("""
          Players[2].GetDiplomacy=function()return {HasMet=function()return met~=false end,
           GetSpyCapacity=function()return spyCapacity end,GetNumSpiesOffMap=function()return offmap end,
           GetNthOffMapSpy=function(self,pid,n)return offmapRows and offmapRows[n+1]end,
           GetSourceTurnsRemaining=function()return sourceTurns end}end
          city.GetBuildQueue=function()return {CanProduce=function(self,params,a,b)
           assert(type(params)=='table' and params.UnitType==103 and a==false and b==true);return trainable end}end
          MilitaryFormationTypes={STANDARD_MILITARY_FORMATION=0}
          UnitOperationTypes.SPY_GAIN_SOURCES=9
          nameCalls=0
          -- Any accidental old rename path is a failure, not a simulated success.
          UnitCommandTypes={NAME_UNIT=10,PARAM_NAME='Name'}
          UnitManager.CanStartCommand=function()nameCalls=nameCalls+1;error('B189 must not query rename command')end
          UnitManager.RequestCommand=function()nameCalls=nameCalls+1;error('B189 must not rename')end
          UnitManager.CanStartOperation=function(u,op,plot,params)
           assert(op==8 or op==9);assert(plot.x==params.X and plot.y==params.Y);return nativeAllow end
          UnitManager.GetResultProbability=function(index,u,plot)assert(index==27);return {ESPIONAGE_SUCCESS_UNDETECTED=1,ESPIONAGE_SUCCESS_MUST_ESCAPE=0}end
          UnitManager.RequestOperation=function(u,op,params)
           assert(op==8);nativeCalls=nativeCalls+1;if nativeThrow then error('REQUEST_UNKNOWN')end
           if nativeFalse then return false end
          end
        """)
        # Load the reader's real classification dependency; include is supplied
        # by Civ VI, while this standalone Lua fixture loads files explicitly.
        l.execute("include=include or function()end")
        l.execute((R/'Mod/GreatWorkCatalog.lua').read_text())
        l.execute((R/'Mod/ExpeditionSpyRead.lua').read_text());l.execute('reader=SPCExpeditionSpyRead')
    if window:
        l.execute("LuaEvents.SPC_ExpeditionActivityChanged={Add=function(fn)activityChanged=fn end,Remove=function(fn)assert(activityChanged==fn);activityChanged=nil end};makeControl('TaskButton');makeControl('TaskButtonCaption');P.VERSION='P0-B-189.216'")
        l.execute("""
          nativeCompletions=0
          Events.SpyMissionCompleted={Add=function(fn)mission=fn end,Remove=function(fn)assert(mission==fn);mission=nil end,
           fire=function(...)nativeCompletions=nativeCompletions+1;if mission then mission(...)end end}
        """)
        # Current presentation controls and instance templates; native rendering is
        # still a user-game gate. No fake old controls are retained after removal.
        l.execute("""
          local original=makeControl
          function makeControl(id,hidden)
           original(id,hidden);local c=Controls[id];c.sizex=0;c.sizey=0;c.offsetx=0;c.children={}
           function c:SetIcon(v)self.icon=v end;function c:SetDisabled(v)self.disabled=v end
           function c:SetSizeY(v)self.sizey=v end
           function c:GetSizeY()return self.sizey end
           function c:SetOffsetX(v)self.offsetx=v end
           function c:SetOffsetY(v)self.offsety=v end
           function c:SetToolTipString(v)self.tooltip=v end
           function c:CalculateSize()self.calculations=(self.calculations or 0)+1 end
           function c:ReprocessAnchoring()self.reanchors=(self.reanchors or 0)+1 end
           function c:CalculateInternalSize()self.internalCalculations=(self.internalCalculations or 0)+1 end
           function c:DoAutoSize()self.autoSizes=(self.autoSizes or 0)+1 end
           function c:SetColor(v)self.color=v end
           function c:Play()self.played=(self.played or 0)+1 end
           function c:SetToBeginning()self.beginning=true end
           function c:Stop()self.stopped=true end
           return c
          end
          UI.GetPlayerColors=function(pid)return 'BACK_'..pid,'FRONT_'..pid end
          screenWidth=1920;screenHeight=1080
          UIManager={GetScreenSizeVal=function()return screenWidth,screenHeight end}
          Events.SystemUpdateUI={Add=function(fn)systemUpdate=fn end,Remove=function(fn)assert(systemUpdate==fn);systemUpdate=nil end}
          SystemUpdateUI={ScreenResize=1}
          instanceTemplates={};instanceManagers={};instanceManagerList={}
          InstanceManager={new=function(self,template,root,parent)
           local m={instances={},template=template,root=root,parent=parent,resets=0}
           function m:GetInstance()
            local row={}
            for _,id in ipairs(instanceTemplates[self.template])do
             local old=Controls[id];row[id]=makeControl(id,false);Controls[id]=old
            end
            self.instances[#self.instances+1]=row
            self.parent.children[#self.parent.children+1]=row
            if self.template=='SPCExpeditionDistrict'then self.parent.sizex=#self.instances*32 end
            return row
           end
           function m:ResetInstances()
            self.instances={};self.parent.children={};self.resets=self.resets+1
            if self.template=='SPCExpeditionDistrict'then self.parent.sizex=0 end
           end
           instanceManagers[template]=m;instanceManagerList[#instanceManagerList+1]=m;return m
          end}
        """)
        xml=ET.parse(R/'Mod/UI/ExpeditionSpyWindow.xml').getroot()
        for element in xml.iter():
            if element.get('ID'):
                c=l.globals().makeControl(element.get('ID'),element.get('Hidden')=='1')
                dims=element.get('Size','').split(',')
                if len(dims)==2 and all(d.isdigit() for d in dims):
                    c['sizex'],c['sizey']=map(int,dims)
        for instance in xml.findall('./Instance'):
            l.globals().instanceTemplates[instance.get('Name')]=l.table_from(
                [e.get('ID') for e in instance.iter() if e.get('ID')])
        # IDs and helper supplied by native Civ VI ChooserAnim/SupportFunctions.
        l.execute("""
          for _,id in ipairs({'SlideAnim','Title'})do if not Controls[id]then makeControl(id)end end
          TruncateStringWithTooltip=function(control,width,text)control:SetText(text);control.truncateWidth=width end
        """)
        l.execute((R/'Mod/ExpeditionSpyUI.lua').read_text())
        l.execute((R/'Mod/UI/ExpeditionSpyWindow.lua').read_text());l.execute('init()')
    return l

class Gate(unittest.TestCase):
    def test_create_own_source_capacity_one_native_name_and_no_native_mission(self):
        l=gate(samples='sampleFactory=SPCExpeditionTrainingDiagnostics.GateSamples');l.execute("units[7]=unit(7,101);formTeam('a');assert(req('CREATE','a').error=='BAD_ACTION');local r=req('READ','b');assert(r.phase=='CREATED' and r.count==1 and r.coLocated==1 and r.sourceCity==1 and r.unitID==40 and trainedBirths==1 and initCalls==0 and properties==0 and finishCalls==0 and placeCalls==0 and units[7])")
    def test_legacy_teams_block_training_and_cannot_be_ended(self):
        for kind in ['UNIT_SPC_EXPEDITION_GATE','UNIT_SPC_EXPEDITION_ZERO']:
            with self.subTest(kind=kind):
                l=gate();l.execute(f"info[102].UnitType='{kind}';units[5]=unit(5,102);assert(req('READ','a').legacy);req('CREATE','b');assert(initCalls==0);assert(req('END','c',5).error=='BAD_ACTION');assert(destroys==0 and units[5] and not shared.ExpeditionGate.Training.Available(2))")
    def test_native_permission_required_before_permit(self):
        for p in ["NativeAllowed=false","NativeStatus='UNKNOWN'","Travel=-1","FromX=4","SampleTurn=80","TargetID=123"]:
            with self.subTest(p=p):
                l=gate();l.execute("formTeam('a');local r=nativeDispatch('b',{"+p+"});assert(r.error and r.phase=='CREATED' and not r.nativePermit and placeCalls==0)")
    def test_native_offmap_reserves_cap_no_resurrection_or_second_create(self):
        l=gate();l.execute("formTeam('a');local r=nativeDispatch('b');assert(r.nativePermit=='b');units[40]=nil;removed(2,40);currentTurn=82;ownTurn(2);r=req('READ','c');assert(r.phase=='TRAVELLING' and r.count==1 and r.observedCount==0 and r.reservedCapacity and not r.unitID);assert(not shared.ExpeditionGate.Training.Available(2));assert(req('CREATE','d').error=='BAD_ACTION');assert(initCalls==0 and trainedBirths==1 and destroys==0 and placeCalls==0)")
    def test_unknown_live_identity_prevents_create_without_intermediate_read(self):
        l=gate();l.execute("formTeam('a');units[40]=nil;assert(not pcall(shared.ExpeditionGate.Training.Reserve,2,1,'b'));assert(initCalls==0 and trainedBirths==1 and not shared.ExpeditionGate.Training.Available(2))")
    def test_same_id_arrival_and_active_decline(self):
        l=gate(samples='sampleFactory=SPCExpeditionTrainingDiagnostics.GateSamples');l.execute("formTeam('a');nativeDispatch('b');active=1;spec='REALLOCATING';units[40].x=15;units[40].y=8;foreignUnits[9]=unit(9,101,3,15,8);currentTurn=83;ownTurn(2);ownTurn(2);local r=req('READ','c');assert(r.phase=='ARRIVED' and r.sameUnit and r.sourceCity==1 and r.count==1 and r.coLocated==1 and foreignUnits[9] and placeCalls==0 and properties==0)")
    def test_changed_id_never_rebound_and_missing_arrival_stops(self):
        l=gate();l.execute("formTeam('a');nativeDispatch('b');units[40]=nil;units[41]=unit(41,100,2,15,8);currentTurn=85;ownTurn(2);local r=req('READ','c');assert(r.phase=='HELD' and r.stop=='NATIVE_IDENTITY_UNCONFIRMED' and r.unitID==41 and not r.bound and r.createdID==40 and r.reservedCapacity and units[41] and destroys==0)")
    def test_source_unknown_loss_or_target_change_retains_original_without_further_writes(self):
        for change in ['city.token=nil','city.token="new"','city.owner=3','targetCity.owner=4','met=false']:
            with self.subTest(change=change):
                l=gate();l.execute("formTeam('a');nativeDispatch('b');"+change+";transfer();assert(req('READ','c').phase=='HELD' and units[40] and properties==0 and destroys==0)")
    def test_end_never_destroys_ordinary_spy_or_foreign_unit(self):
        for change in ['units[40].type_=103','units[40].owner=3']:
            with self.subTest(change=change):
                l=gate();l.execute("formTeam('a');"+change+";req('END','b',40);assert(units[40] and destroys==0)")
    def test_retired_end_rejects_exact_team_and_repeated_token(self):
        l=gate();l.execute("formTeam('a');units[5]=unit(5,103);local n=storeWrites;assert(req('END','b',40).error=='BAD_ACTION');req('END','b',40);assert(destroys==0 and units[5] and units[40] and properties==0 and n==storeWrites)")
    def test_explicit_stop_blocks_dispatch_and_survives_retired_end(self):
        l=gate();l.execute("formTeam('a');handler(2,{Action='STOP',Token='s',UnitID=40,Detail='ordinary spy changed'});assert(req('READ','r').phase=='HELD');nativeDispatch('b');assert(not ExposedMembers.SPC_ExpeditionGateReply.nativePermit);local cause=req('END','e',40);assert(cause.phase=='HELD' and cause.stop=='ISOLATION_OR_REQUEST_STOP' and destroys==0 and units[40])")
    def test_qualification_unknown_never_creates(self):
        for change in ['active=3','active=nil','spec="RESEARCH"','pending=true','factsError=true','city.token=nil','city.owner=3']:
            with self.subTest(change=change):
                l=gate();l.execute(change+";assert(not pcall(shared.ExpeditionGate.Training.Reserve,2,1,'qualification'));assert(initCalls==0 and storeWrites==0)")
    def test_retired_create_rejects_changes_to_the_spy_definition(self):
        for change in ['info[100].Spy=false','info[100].Stackable=false','info[100].IgnoreMoves=false','info[100].CanRetreatWhenCaptured=true','info[100].PromotionClass="PROMOTION_CLASS_SPY"']:
            with self.subTest(change=change):
                l=gate();l.execute(change+";req('CREATE','a');assert(initCalls==0 and storeWrites==0 and ExposedMembers.SPC_ExpeditionGateReply.error=='BAD_ACTION')")
    def test_foreign_turn_does_not_observe_or_write(self):
        l=gate();l.execute("formTeam('a');nativeDispatch('b');units[40]=nil;currentTurn=999;ownTurn(3);assert(ExposedMembers.SPC_ExpeditionGateReply.phase=='TRAVELLING' and placeCalls==0 and properties==0)")
    def test_retired_create_cannot_reach_native_init_even_on_repeat(self):
        for change in ['initNil=true','initThrowBefore=true','initThrowAfter=true']:
            with self.subTest(change=change):
                l=gate();l.execute(change+";assert(req('CREATE','a').error=='BAD_ACTION');assert(req('CREATE','b').error=='BAD_ACTION');assert(initCalls==0 and storeWrites==0 and not units[40])")

class Reader(unittest.TestCase):
    def test_gain_sources_is_read_only_even_with_undetected_one(self):
        l=gate(ui=True);l.execute("formTeam('a');sourceTurns=6;local r=reader.GainSources(2,40,target);assert(r.readOK and r.canStart and r.ESPIONAGE_SUCCESS_UNDETECTED==1 and r.sourceTurns==6 and r.status=='NOT_ISOLATED' and not r.executionAllowed and nativeCalls==0 and properties==0)")
    def test_gain_sources_unknown_never_zero_or_success(self):
        l=gate(ui=True);l.execute("formTeam('a');sourceTurns=nil;UnitManager.GetResultProbability=nil;local r=reader.GainSources(2,40,target);assert(r.sourceTurns==nil and r.ESPIONAGE_SUCCESS_UNDETECTED==nil and not r.executionAllowed and nativeCalls==0)")
    def test_one_shot_native_travel_no_gain_sources_request(self):
        l=gate(ui=True);l.execute("formTeam('a');assert(reader.SubmitTravel(2,40,target,'one'));assert(not reader.SubmitTravel(2,40,target,'one'));assert(nativeCalls==1)")
    def test_native_unknown_result_consumes_permit(self):
        for change in ['nativeThrow=true','nativeFalse=true']:
            with self.subTest(change=change):
                l=gate(ui=True);l.execute("formTeam('a');"+change+";assert(not reader.SubmitTravel(2,40,target,'one'));assert(not reader.SubmitTravel(2,40,target,'one'));assert(nativeCalls==1)")
    def test_native_reject_foreign_or_ordinary_never_requested(self):
        for change in ['nativeAllow=false','units[40].owner=3','units[40].type_=103','targetCity.owner=4']:
            with self.subTest(change=change):
                l=gate(ui=True);l.execute("formTeam('a');"+change+";assert(not reader.SubmitTravel(2,40,target,'one'));assert(nativeCalls==0)")
    def test_ordinary_spy_classification_not_confused_with_own_cap(self):
        l=gate(ui=True);l.execute("units[8]=unit(8,103);local b=reader.Audit(2,1);formTeam('a');local a=reader.Audit(2,1);assert(a.nativeTotal==2 and a.normal==1 and a.capacity==2 and reader.Compare(b,a)=='SLOT_COST_ACCEPTED');trainable=false;assert(reader.Compare(b,reader.Audit(2,1))=='SLOT_COST_ACCEPTED')")
    def test_no_native_capacity_evidence_does_not_claim_isolation(self):
        l=gate(ui=True);l.execute("trainable=false;local b=reader.Audit(2,1);assert(reader.Compare(b,b)=='PARTIAL');spyCapacity=nil;assert(reader.Compare(b,reader.Audit(2,1))=='UNKNOWN')")

class Window(unittest.TestCase):
    def window(self):
        from test_expedition_spy_actions_ui import normal_window
        return normal_window()

    def test_actual_ui_roundtrip_native_request_once_gain_sources_never(self):
        self.window().execute("""
          assert(sent==0 and nativeCalls==0 and Controls.Window.hidden)
          gateOpen();Controls.TravelButton.click()
          assert(Controls.Report.text:find('GAIN_BLOCKED') and nativeCalls==0)
          Controls.CloseButton.click();gateOpen('TRAVEL',40);chooseCity();Controls.NormalConfirmButton.click()
          assert(nativeCalls==1 and placeCalls==0 and initCalls==0)
          units[40].x=15;units[40].y=8;currentTurn=85;ownTurn(2);gateOpen();Controls.RefreshButton.click()
          assert(Controls.Report.text:find('PHASE_ARRIVED') and not Controls.EndButton and destroys==0)
        """)

    def test_accepted_native_slot_trainability_cost_does_not_stop_the_team(self):
        self.window().execute("""
          local before=reader.Audit(2,1);trainable=false
          assert(reader.Compare(before,reader.Audit(2,1))=='SLOT_COST_ACCEPTED')
          gateOpen();assert(Controls.Report.text:find('PHASE_CREATED') and nativeCalls==0 and units[40])
        """)

    def test_native_request_throw_holds_and_is_not_retried(self):
        self.window().execute("""
          gateOpen('TRAVEL',40);chooseCity();nativeThrow=true;Controls.NormalConfirmButton.click()
          publish();Controls.NormalConfirmButton.click()
          assert(nativeCalls==1 and ExposedMembers.SPC_ExpeditionActivity.phase=='HELD')
        """)

    def test_close_shutdown_no_creation_or_lingering_callbacks(self):
        self.window().execute("""
          gateOpen();Controls.CloseButton.click();assert(ContextPtr.hidden);shutdown()
          assert(not mission and not publish and not gateOpen and not turnBegin and units[40] and destroys==0)
        """)

    def test_completion_events_stay_native_and_never_enter_expedition_report(self):
        self.window().execute("""
          gateOpen();Controls.RefreshButton.click()
          local before,writes=Controls.Report.text,storeWrites
          assert(not mission and before:find('PHASE_CREATED'))
          for i=1,105 do Events.SpyMissionCompleted.fire(2,i)end
          Controls.RefreshButton.click()
          assert(nativeCompletions==105 and not mission and Controls.Report.text==before)
          assert(storeWrites==writes and insightWrites==0 and properties==0 and nativeCalls==0 and destroys==0)
        """)

    def test_native_rejection_report_does_not_send_dispatch(self):
        self.window().execute("""
          gateOpen('TRAVEL',40);chooseCity();nativeAllow=false;local n=sent;Controls.NormalConfirmButton.click()
          assert(sent==n and nativeCalls==0 and Controls.NormalFeedback.text:find('NORMAL_FAILURE_NATIVE'))
        """)

    def test_timeout_does_not_retry(self):
        self.window().execute("""
          gateOpen('TRAVEL',40);chooseCity();deferred=true;Controls.NormalConfirmButton.click()
          local n=sent;update(11);publish()
          assert(sent==n and nativeCalls==0 and Controls.NormalFeedback.text:find('TIMEOUT'))
        """)


class Package(unittest.TestCase):
    def test_sql_exact_new_type_ordinary_spy_operations_globals_and_modifiers_unchanged(self):
        p=external_database(R);src=sqlite3.connect(p.as_uri()+'?mode=ro',uri=True);db=sqlite3.connect(':memory:');src.backup(db);src.close();db.create_function('Make_Hash',1,lambda s:zlib.crc32(s.encode()))
        k='UNIT_SPC_EXPEDITION_SPY'
        for table,col in [('TypeTags','Type'),('Units','UnitType'),('Types','Type')]:db.execute(f'delete from {table} where {col}=?',(k,))
        # The read-only loaded DB may already include B202. Reset only this
        # package's exact definitions in the in-memory copy before reapplying SQL.
        marker='BUILDING_SPC_EXPEDITION_TRAINING_ACCESS'
        db.execute('delete from Unit_BuildingPrereqs where Unit=? and PrereqBuilding=?',(k,marker))
        db.execute('delete from Buildings where BuildingType=?',(marker,))
        db.execute('delete from Types where Type=?',(marker,))
        tables=['Units','UnitOperations','GlobalParameters','Modifiers','ModifierArguments','UnitAbilities','UnitAbilityModifiers']
        before={t:db.execute(f'select * from {t} order by 1').fetchall() for t in tables}
        db.executescript((R/'Mod/Data/ExpeditionSpyGate.sql').read_text())
        for t in tables:
            after=db.execute(f'select * from {t}'+(' where UnitType != ?' if t=='Units' else '')+' order by 1',(k,) if t=='Units' else ()).fetchall();self.assertEqual(before[t],after,t)
        self.assertEqual(db.execute('select Spy,IgnoreMoves,Stackable,CanTrain,CanCapture,CanRetreatWhenCaptured,CanEarnExperience,PromotionClass from Units where UnitType=?',(k,)).fetchone(),(1,1,1,1,0,0,0,None))
        self.assertEqual(db.execute('select Tag from TypeTags where Type=?',(k,)).fetchall(),[('CLASS_LANDCIVILIAN',)])
        columns='Cost,CostProgressionModel,CostProgressionParam1'
        self.assertEqual(db.execute('select '+columns+' from Units where UnitType=?',(k,)).fetchone(),db.execute("select "+columns+" from Units where UnitType='UNIT_SPY'").fetchone())
        self.assertIsNone(db.execute('select PurchaseYield from Units where UnitType=?',(k,)).fetchone()[0])
        self.assertEqual(db.execute('select PrereqBuilding,NumSupported from Unit_BuildingPrereqs where Unit=?',(k,)).fetchall(),[('BUILDING_SPC_EXPEDITION_TRAINING_ACCESS',1)])
        db.close()
    def test_package_active_entry_points_art_and_localization(self):
        snapshot = self.enterContext(package(B223))
        m=ET.parse(snapshot/'Mod/SpecializationP0.modinfo').getroot();self.assertEqual(m.attrib['version'],'250')
        files=[e.text for e in m.findall('./Files/File')];self.assertEqual(len(files),len(set(files)))
        for e in m.findall('.//File'):self.assertTrue((snapshot/'Mod'/e.text).is_file(),e.text)
        active=[e.text for e in m.findall('./InGameActions/AddUserInterfaces/File')]
        self.assertIn('UI/ExpeditionSpyActivity.xml',active);self.assertIn('UI/ExpeditionSpyWindow.xml',active);self.assertNotIn('UI/ExpeditionGateWindow.xml',active)
        code=(snapshot/'Mod/Gameplay.lua').read_text();self.assertIn('SPCExpeditionSpyGate.Start(P,shared)',code);self.assertNotIn('SPCExpeditionGate.Start(P,shared)',code)
        art=ET.parse(snapshot/'Mod/ArtDefs/Units.artdef').getroot();names=[e.attrib['text'] for e in art.findall('m_RootCollections/Element/Element/m_Name')];self.assertEqual(names.count('UNIT_SPC_EXPEDITION_SPY'),1);self.assertEqual(len(names),8)
        db=sqlite3.connect(':memory:');db.execute('create table LocalizedText(Language text,Tag text,Text text,primary key(Language,Tag))');db.executescript((snapshot/'Mod/Text/ExpeditionGate.sql').read_text())
        lua=(snapshot/'Mod/UI/ExpeditionSpyWindow.lua').read_text();xml=(snapshot/'Mod/UI/ExpeditionSpyWindow.xml').read_text()
        keys=set(re.findall(r"L\('([A-Z_]+)'",lua));keys-={'PHASE_','COMPARE_','IDENTITY_','NAME_STAGE_','ACTIVITY_','ACTIVITY_CAUSE_','DIAGNOSTIC_','FAILURE_DIAGNOSTIC_PHASE_','NORMAL_PHASE_','NORMAL_','ACTION_','PERSISTENCE_','MISSION_'}
        keys|={f'PHASE_{p}' for p in ['IDLE','CREATING','NAMING','CREATED','TRAVELLING','ARRIVED','TASK_PREPARING','TASK_RUNNING','TASK_COMPLETE','HELD','ENDING','ENDED']}
        keys|={f'COMPARE_{p}' for p in ['UNKNOWN','CHANGED','PARTIAL','SCOPED_UNCHANGED','SLOT_COST_ACCEPTED']}
        keys|={f'IDENTITY_{p}' for p in ['MATCH','ABSENT','MISMATCH','UNREADABLE','NO_UNIT','NO_SESSION','WRONG_UNIT','AMBIGUOUS','PRESENT','OFF_MAP']}
        keys|={f'NAME_STAGE_{p}' for p in ['READINESS','READING','GAMEPLAY','CONFIRMED','CANCELLED']}
        keys|={f'ACTIVITY_{p}' for p in ['SLEEP','ARMED','RECOVER','ASLEEP','RELEASE','NONE','BLOCKED']}
        keys|={f'PERSISTENCE_{p}' for p in ['ABSENT','CONFIRMED','RESTORED','UNAVAILABLE']}
        keys|={f'ACTIVITY_CAUSE_{p}' for p in ['DATA','API','DENIED']}
        keys|={f'DIAGNOSTIC_{p}' for p in ['ALLOWED','DENIED','UNKNOWN']}
        keys|={f'FAILURE_DIAGNOSTIC_PHASE_{p}' for p in ['PRE_REQUEST_GUARD','POST_REQUEST_READBACK','PENDING_TIMEOUT','UNKNOWN']}
        keys|={'FAILURE_DIAGNOSTIC_HEADER','FAILURE_DIAGNOSTIC_ACTIVITY','FAILURE_DIAGNOSTIC_TIMEOUT_HEADER','FAILURE_DIAGNOSTIC_TIMEOUT_ACTIVITY'}
        keys|={'HELD_MATCH','HELD_RECHECK','HELD_SOURCE','ACTIVITY_FAILURE'}
        keys|={f'NORMAL_FAILURE_{cause}' for cause in ['CREATION','TARGET','NATIVE','UNKNOWN']}
        keys|={f'NORMAL_PHASE_{p}' for p in ['CREATED','TRAVELLING','ARRIVED','TASK_PREPARING','TASK_RUNNING','TASK_COMPLETE','HELD','ENDING','ENDED']}
        keys|={f'NORMAL_{mode}_{suffix}' for mode in ['TRAVEL','TASK'] for suffix in ['INTRO','CONFIRM']}
        keys|={f'ACTION_{mode}' for mode in ['TRAVEL','TASK','UNAVAILABLE']}
        for k in keys:self.assertEqual(db.execute('select count(*) from LocalizedText where Tag=?',('LOC_SPC_EXPEDITION_SPY_'+k,)).fetchone()[0],2,k)
        xml_keys=set(re.findall(r'String="(LOC_[A-Z0-9_]+)"',xml))
        # The adapted native chooser owns these two base-game strings. This
        # in-memory DB contains our SQL only; do not invent duplicate translations.
        self.assertEqual({key for key in xml_keys if not key.startswith('LOC_SPC_')},
                         {'LOC_ESPIONAGECHOOSER_POSSIBLE_MISSIONS','LOC_ESPIONAGECHOOSER_CANCEL'})
        for key in xml_keys:
            if key.startswith('LOC_SPC_'):
                self.assertEqual(db.execute('select count(*) from LocalizedText where Tag=?',(key,)).fetchone()[0],2,key)
        unknown=dict(db.execute('select Language,Text from LocalizedText where Tag=?',('LOC_SPC_EXPEDITION_SPY_COMPARE_UNKNOWN',)))
        self.assertIn('仅为观察',unknown['zh_Hans_CN'])
        self.assertIn('diagnostic',unknown['en_US'])
        self.assertNotIn('已暂停',unknown['zh_Hans_CN'])
        self.assertNotIn('stopped',unknown['en_US'])
        db.close()

if __name__=='__main__':unittest.main()
