"""Verified archive loss, city choice and the Expedition action bar. Native game behavior is separate."""
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

from lupa.lua51 import LuaRuntime
import test_expedition_gate as gate_fixture
import test_expedition_spy_task as panel_fixture

from test_expedition_training_source_loss import runtime
from test_expedition_spy_actions_ui import normal_window
from test_expedition_spy_task import gate, ui
import test_expedition_missions as missions
from test_expedition_idle_actions import fixture as idle_panel


FORM_TEAM = """
reserveHome()
entity(77)
GameInfo.Units[90].Name='LOC_TEAM'
Locale={Lookup=function(key)return key end}
unit=Players[0]:GetUnits():FindID(77)
unit.GetName=function()return 'LOC_TEST_NAME' end
capacity.Evidence(0,'reserve_A','trainingBorn',77)
capacity.Evidence(0,'reserve_A','trainingCompleted',true)
capacity.Finish(0,'reserve_A')
function act(action,token,fields)
 local p=fields or {};p.Action=action;p.Token=token;p.UnitID=p.UnitID or 77
 shared.ExpeditionGate.Request(0,p)
 return ExposedMembers.SPC_ExpeditionGateReply
end
local named=act('NAME','name',{NameOffmapChecked=true,NameSampleTurn=Game.GetCurrentGameTurn(),Name='LOC_TEST_NAME'})
assert(named.phase=='CREATED' and not named.error,named.error)
teamKey=capacity.Read(0).teamKey
function options(token)return act('ARCHIVES',token,{TeamKey=teamKey})end
function bind(list,token)
 local c=list.archives[1]
 return act('REBIND',token,{TeamKey=teamKey,Revision=list.storeRevision,CityID=c.id,ArchiveRef=c.ref})
end
"""


class ArchiveChoice(unittest.TestCase):
    def setUp(self):
        self.vm = runtime()
        self.vm.execute(FORM_TEAM)

    def test_verified_exit_cold_load_and_free_choice_without_governor(self):
        self.vm.execute("""
        shared.CityProgressionStore.AddExpeditionInsight(0,home,'CIVILIZATION_TEST','PEOPLE',1)
        local savedKey=capacity.Read(0).teamKey
        T.governor(0)
        assert(not ExposedMembers.SPC_ExpeditionActivity.archivePending)
        assert(options('before').error and capacity.Read(0).sourceCity==home:GetID())
        lose();cold()
        assert(ExposedMembers.SPC_ExpeditionActivity.archivePending and not capacity.Available(0))
        assert(act('DISPATCH','oldTravel').error and act('TASK','oldTask').error)
        local list=options('choices');assert(not list.error,list.error)
        assert(#list.archives==1 and list.archives[1].id==other:GetID())
        assert(bind(list,'bind').archiveAccepted)
        local writes=teamWrites
        assert(bind(list,'bind').archiveAccepted and teamWrites==writes)
        assert(bind(list,'stale').error and teamWrites==writes)
        local s=capacity.Read(0)
        assert(s.teamKey==savedKey and s.unitID==77 and s.sourceCity==other:GetID() and not s.stop)
        assert(not next(shared.CityProgressionStore.ExpeditionInsights(0,other)))
        assert(T.record(home).expeditionInsights.records['CIVILIZATION_TEST:PEOPLE'].turn==1)
        cold();assert(capacity.Read(0).sourceCity==other:GetID() and not capacity.Available(0))
        """)

    def test_no_second_culture_city_keeps_unit_and_rechecks_open_list(self):
        self.vm.execute("""
        lose()
        local list=options('beforeLoss');assert(#list.archives==1)
        T.loss(other,9,933)
        local stale=bind(list,'no');assert(stale.error and not stale.archiveAccepted)
        assert(#options('empty').archives==0 and capacity.Read(0).stop=='ARCHIVE_SOURCE_LOST')
        assert(Players[0]:GetUnits():FindID(77)==unit and not capacity.Available(0))
        """)

    def test_unavailable_source_is_not_confirmation_and_unrelated_exit_does_not_detach(self):
        self.vm.execute("""
        T.loss(other,9,933)
        assert(not ExposedMembers.SPC_ExpeditionActivity.archivePending)
        local old=home.GetOwner;home.GetOwner=function()return 9 end
        assert(act('READ','unconfirmed').phase=='HELD')
        assert(options('blocked').error and not ExposedMembers.SPC_ExpeditionActivity.archivePending)
        home.GetOwner=old;lose()
        assert(ExposedMembers.SPC_ExpeditionActivity.archivePending)
        """)

    def test_city_list_uses_current_identity_at_potential_one_and_reports_unknown_separately(self):
        self.vm.execute("""
        local low=T.fresh(3);T.register(low);T.complete(low,'DISTRICT_THEATER')
        low.GetName=function()return 'Small archive' end
        local science=T.fresh(4);T.register(science);T.complete(science,'DISTRICT_CAMPUS')
        science.GetName=function()return 'Research' end
        lose();T.governor(0)
        local list=options('initial')
        assert(#list.archives==2 and list.archives[2].id==low:GetID())
        local realBase=shared.CityProgressionStore.Base
        shared.CityProgressionStore.Base=function(pid,c)
         if c:GetID()==other:GetID() then error('unavailable')end
         return realBase(pid,c)
        end
        local partial=options('one-unreadable')
        assert(partial.partial and #partial.archives==1 and partial.archives[1].id==low:GetID())
        assert(bind(partial,'choose-low').archiveAccepted)
        """)


class MissionLoss(unittest.TestCase):
    def test_ongoing_task_cancels_without_credit_and_releases_owned_sleep(self):
        with patch.object(gate_fixture, 'LuaRuntime', LuaRuntime):
            vm = missions.Missions().ready()
        vm.execute("""
        local run=startMission('start',PEOPLE);assert(run.phase=='TASK_RUNNING')
        local training=shared.ExpeditionGate.Training
        local s=training.Read(2)
        assert(training.LoseArchive(2,s.sourceRef,s.teamKey))
        local lost=training.Read(2)
        assert(lost.stop=='ARCHIVE_SOURCE_LOST' and not lost.taskDue and not lost.missionCategory)
        assert(lost.activityMode=='RELEASE' and lost.activityKey==s.activityKey)
        currentTurn=88;ownTurn(2)
        assert(release('release').phase=='ARRIVED')
        assert(not training.Read(2).activityKey and insightWrites==0 and placeCalls==0 and destroys==0)
        assert(startMission('stale',PEOPLE).error and insightWrites==0)
        """)

    def test_next_mission_uses_chosen_archive_and_its_own_quota(self):
        with patch.object(gate_fixture, 'LuaRuntime', LuaRuntime):
            vm = missions.Missions().ready()
        vm.execute("""
        local t=shared.ExpeditionGate.Training;local s=t.Read(2)
        t.LoseArchive(2,s.sourceRef,s.teamKey)
        local new={id=8,x=2,y=4,owner=2,token='second-archive'}
        for k,v in pairs(city)do if type(v)=='function' then new[k]=v end end
        local roster=Players[2]:GetCities()
        roster.Members=function()return ipairs({new})end
        roster.FindID=function(_,id)if id==8 then return new end end
        local store=shared.CityProgressionStore
        store.Base=function(pid,c)return {owner=pid,cityID=c.id,x=c.x,y=c.y,token=c.token,specialization='CULTURE'}end
        local recorded={['CIVILIZATION_TARGET:PEOPLE']={civ='CIVILIZATION_TARGET',category='PEOPLE',turn=40}}
        store.ExpeditionInsights=function(pid,c)assert(pid==2 and c==new);return recorded end
        store.AddExpeditionInsight=function(pid,c,civ,cat,turn)
         assert(pid==2 and c==new and not recorded[civ..':'..cat])
         recorded[civ..':'..cat]={civ=civ,category=cat,turn=turn};insightWrites=insightWrites+1;return true
        end
        local function archive(action,token,extra)
         local p=extra or {};p.Action=action;p.Token=token;p.UnitID=41;p.TeamKey=s.teamKey
         handler(2,p);return ExposedMembers.SPC_ExpeditionGateReply
        end
        local choices=archive('ARCHIVES','list')
        assert(archive('REBIND','confirm',{CityID=8,ArchiveRef=choices.archives[1].ref,Revision=choices.storeRevision}).archiveAccepted)
        assert(startMission('already-recorded',PEOPLE).error=='MISSION_ALREADY_COMPLETED')
        assert(startMission('another-category',WORKS).phase=='TASK_RUNNING')
        currentTurn=85;ownTurn(2);ownTurn(2)
        assert(recorded['CIVILIZATION_TARGET:WORKS'].turn==85 and insightWrites==1)
        """)

    def test_already_dispatched_team_must_complete_existing_native_arrival(self):
        with patch.object(gate_fixture, 'LuaRuntime', LuaRuntime):
            vm = gate()
        vm.execute("""
        formTeam('new');nativeDispatch('travel')
        local t=shared.ExpeditionGate.Training;local s=t.Read(2)
        t.LoseArchive(2,s.sourceRef,s.teamKey)
        assert(t.Read(2).phase=='TRAVELLING' and t.Read(2).stop=='ARCHIVE_SOURCE_LOST')
        assert(arrival(41,true).phase=='ARRIVED')
        local v=ExposedMembers.SPC_ExpeditionActivity
        assert(v.archivePending and v.unitID==41 and v.teamKey==s.teamKey)
        """)



def archive_window(arrived=False):
    with patch.object(gate_fixture, 'LuaRuntime', LuaRuntime):
        vm = normal_window(arrived=arrived)
    vm.execute("""
    training=shared.ExpeditionGate.Training
    local s=training.Read(2)
    gateOpen('ARCHIVE',selectedID)
    assert(ContextPtr.hidden and sent==0)
    gateOpen(selectedID==40 and 'TRAVEL' or 'TASK',selectedID)
    assert(Controls.NormalCurrentSlot.tooltip:find('NORMAL_SOURCE'))
    Controls.NormalCancelButton.click()
    assert(training.LoseArchive(2,s.sourceRef,s.teamKey))
    assert(ContextPtr.hidden and ExposedMembers.SPC_ExpeditionActivity.archivePending)
    function candidate(id,name)
     local c={};for k,v in pairs(city)do c[k]=v end
     c.id=id;c.token='archive-'..id;c.GetName=function()return name end
     return c
    end
    roster={candidate(8,'Boston'),candidate(23,'New York')}
    local cities=Players[2]:GetCities()
    cities.Members=function()return ipairs(roster)end
    cities.FindID=function(_,id)for _,c in ipairs(roster)do if c.id==id then return c end end end
    shared.CityProgressionStore.Base=function(pid,c)
     assert(c.id~=unavailable,'UNAVAILABLE')
     return {owner=pid,cityID=c.id,x=c:GetX(),y=c:GetY(),specialization='CULTURE',token=c.token}
    end
    rows=instanceManagers.SPCExpeditionArchiveCity
    before=storeWrites
    """)
    return vm


class ArchiveUI(unittest.TestCase):
    def test_selection_does_not_open_an_archive_or_a_mission(self):
        with patch.object(panel_fixture, 'LuaRuntime', LuaRuntime):
            vm = ui('Chooser')
        vm.execute("""
        for _,state in ipairs({'CREATED','ARRIVED'})do
         phase(state);selectionCityObject=state=='CREATED' and homeCity or foreignCity
         ExposedMembers.SPC_ExpeditionActivity.archivePending=true
         Events.UnitSelectionChanged(2,40,15,8,0,true,true)
         assert(routed==0 and not calls.Open and not calls.skip and not cityLookups)
        end
        """)

    def test_archive_list_has_its_own_scroll_area_above_the_shared_footer(self):
        root = ET.parse(panel_fixture.R / 'Mod/UI/ExpeditionSpyWindow.xml').getroot()
        chooser = root.find(".//SlideAnim[@Style='ChooserAnim']")
        scroll = chooser.find("./ScrollPanel[@ID='ArchiveScroll']")
        footer = chooser.find("./Grid[@ID='NormalDestinationChooserButtons']")
        self.assertEqual(footer.get('Anchor'), 'L,B')
        self.assertIsNotNone(footer.find("./GridButton[@ID='NormalConfirmButton']"))
        self.assertIsNotNone(footer.find("./GridButton[@ID='NormalCancelButton']"))
        self.assertIsNotNone(scroll.find(".//Stack[@ID='ArchiveCities']"))
        self.assertEqual(scroll.get('Offset'), '18,35')
        self.assertEqual(scroll.get('FullClip'), '1')
        inset = int(scroll.get('Size').split('parent-')[-1]) - 35
        self.assertEqual(inset, int(footer.get('Size').split(',')[1]) + 2)
        row = root.find("./Instance[@Name='SPCExpeditionArchiveCity']/GridButton")
        self.assertEqual(row.find('GridData').get('Style'), 'ButtonLightWeightGrid')
        self.assertEqual(row.find("./Container[@ID='SelectorBrace']").get('ConsumeMouse'), '0')

    def test_wait_without_cities_across_turns_skip_sleep_wake_and_choose_later(self):
        for arrived in (False, True):
            with self.subTest(arrived=arrived), patch.object(panel_fixture, 'LuaRuntime', LuaRuntime):
                vm = archive_window(arrived)
                vm.execute("""
                roster={};gateOpen('ARCHIVE',selectedID)
                assert(#rows.instances==0 and Controls.NormalConfirmButton.disabled)
                assert(not Controls.ArchiveFeedback.hidden and Controls.ArchiveFeedback.text:find('ARCHIVE_EMPTY'))
                Controls.NormalCancelButton.click()
                assert(ContextPtr.hidden and lastPacket.Action=='ARCHIVES' and storeWrites==before)
                for i=1,3 do currentTurn=currentTurn+1;ownTurn(2)end
                assert(training.Read(2).stop=='ARCHIVE_SOURCE_LOST' and not training.Available(2))
                """)
                # Pass the real Gate's published view to the native action fixture.
                panel = idle_panel()
                view = dict(vm.globals().ExposedMembers.SPC_ExpeditionActivity)
                panel.globals().ExposedMembers.SPC_ExpeditionActivity = panel.table_from(view)
                panel.execute("""
                local v=ExposedMembers.SPC_ExpeditionActivity
                team.id=v.unitID;units={[team.id]=team}
                local a=GetUnitActionsTable(team)
                assert(#a.SPECIFIC==1 and not a.SPECIFIC[1].disabled and a.SPECIFIC[1].tip:find('ACTION_ARCHIVE'))
                assert(not SPCExpeditionSpyUI.CanOpen('TRAVEL',team) and not SPCExpeditionSpyUI.CanOpen('TASK',team))
                assert(#a.INPLACE==2 and not a.INPLACE[1].disabled and not a.INPLACE[2].disabled)
                a.INPLACE[1].CallbackFunc();assert(requests[1].hash==8)
                a.INPLACE[2].CallbackFunc();assert(sleeping and requests[2].hash==9)
                local asleep=GetUnitActionsTable(team)
                assert(#asleep.INPLACE==1 and not asleep.INPLACE[1].disabled)
                asleep.INPLACE[1].CallbackFunc();assert(not sleeping and requests[3].hash==10)
                assert(v.mode=='NONE' and v.archivePending and not v.owned and routed==0)
                GetUnitActionsTable(team).SPECIFIC[1].CallbackFunc()
                assert(routed==1 and routes[1].mode=='ARCHIVE' and routes[1].id==team.id)
                """)
                vm.execute("""
                roster={candidate(19,'New archive')};gateOpen('ARCHIVE',selectedID)
                assert(Controls.ArchiveFeedback.hidden and Controls.NormalConfirmButton.disabled)
                rows.instances[1].DestinationButton.click();Controls.NormalConfirmButton.click()
                assert(ContextPtr.hidden and training.Read(2).sourceCity==19 and nativeCalls==0)
                """)

    def test_choose_cancel_reopen_and_confirm_only_the_highlighted_city(self):
        for arrived in (False, True):
            with self.subTest(arrived=arrived):
                archive_window(arrived).execute("""
                gateOpen('ARCHIVE',selectedID)
                local footer=Controls.NormalDestinationChooserButtons
                assert(Controls.NormalMissionGrid.hidden and Controls.NormalCurrentSlot.hidden)
                assert(Controls.NormalCurrentSlot.tooltip=='' and Controls.NormalScroll.hidden)
                assert(not Controls.ArchiveScroll.hidden and not footer.hidden and footer.offsetx==0)
                assert(#instanceManagers.SPCExpeditionDestination.instances==0)
                assert(#instanceManagers.SPCExpeditionMission.instances==0)
                local first,second=rows.instances[1],rows.instances[2]
                assert(first.CityName.text:find('Boston') and second.CityName.text:find('New York'))
                assert(first.SelectorBrace.hidden and second.SelectorBrace.hidden and Controls.NormalConfirmButton.disabled)
                local n=sent
                first.DestinationButton.click();assert(not first.SelectorBrace.hidden and second.SelectorBrace.hidden)
                second.DestinationButton.click();systemUpdate(SystemUpdateUI.ScreenResize)
                assert(first.SelectorBrace.hidden and not second.SelectorBrace.hidden and sent==n)
                assert(not Controls.NormalConfirmButton.disabled and lastPacket.Action=='ARCHIVES')
                Controls.NormalCancelButton.click();assert(ContextPtr.hidden and storeWrites==before)
                gateOpen('ARCHIVE',selectedID);assert(Controls.NormalConfirmButton.disabled)
                rows.instances[2].DestinationButton.click();assert(input(KeyEvents.KeyUp,Keys.VK_ESCAPE))
                assert(ContextPtr.hidden and storeWrites==before and training.Read(2).stop=='ARCHIVE_SOURCE_LOST')
                gateOpen('ARCHIVE',selectedID);rows.instances[2].DestinationButton.click()
                assert(storeWrites==before and sent==n+2)
                Controls.NormalConfirmButton.click()
                assert(ContextPtr.hidden and sent==n+3 and lastPacket.Action=='REBIND' and lastPacket.CityID==23)
                assert(training.Read(2).sourceCity==23 and not ExposedMembers.SPC_ExpeditionActivity.archivePending)
                assert(nativeCalls==0 and not SPCExpeditionSpyUI.CanOpen('ARCHIVE',UI.GetHeadSelectedUnit()))
                gateOpen('TRAVEL',selectedID)
                assert(Controls.ArchiveScroll.hidden and not Controls.NormalCurrentSlot.hidden)
                assert(footer.hidden and Controls.NormalMissionGrid.hidden and Controls.NormalConfirmButton.tooltip=='')
                chooseCity();assert(not footer.hidden and footer.offsetx==296 and not Controls.NormalMissionGrid.hidden)
                if selectedID==41 then
                 Controls.NormalCancelButton.click();gateOpen('TASK',selectedID)
                 assert(footer.offsetx==0 and not footer.hidden and not Controls.NormalMissionGrid.hidden)
                end
                """)

    def test_incomplete_list_and_rejected_confirmation_have_visible_feedback(self):
        archive_window().execute("""
        unavailable=23;gateOpen('ARCHIVE',selectedID)
        assert(#rows.instances==1 and Controls.ArchiveFeedback.text:find('ARCHIVE_PARTIAL'))
        rows.instances[1].DestinationButton.click()
        assert(not Controls.ArchiveFeedback.hidden and Controls.ArchiveFeedback.text:find('ARCHIVE_PARTIAL'))
        roster={roster[2]};Controls.NormalConfirmButton.click()
        assert(not ContextPtr.hidden and Controls.ArchiveFeedback.text:find('ARCHIVE_CHANGED'))
        assert(Controls.NormalConfirmButton.disabled and storeWrites==before and #rows.instances==0)
        Controls.NormalCancelButton.click();gateOpen('ARCHIVE',selectedID)
        assert(#rows.instances==0 and Controls.ArchiveFeedback.text:find('ARCHIVE_PARTIAL'))
        assert(Controls.NormalConfirmButton.disabled and training.Read(2).stop=='ARCHIVE_SOURCE_LOST')
        """)

    def test_only_confirm_submits_and_the_matching_reply_finishes_the_choice(self):
        archive_window().execute("""
        deferred=true;gateOpen('ARCHIVE',selectedID)
        assert(Controls.ArchiveFeedback.text:find('GATE_WAIT') and Controls.NormalConfirmButton.disabled)
        local read=lastPacket
        Controls.NormalCancelButton.click()
        handler(2,read);publish()
        assert(ContextPtr.hidden and #rows.instances==0 and storeWrites==before)
        gateOpen('ARCHIVE',selectedID);publish()
        assert(lastPacket.Token~=read.Token and #rows.instances==0)
        handler(2,lastPacket);publish()
        assert(Controls.ArchiveFeedback.hidden and Controls.NormalConfirmButton.disabled)
        rows.instances[1].DestinationButton.click()
        local n=sent;Controls.NormalConfirmButton.click()
        assert(sent==n+1 and lastPacket.Action=='REBIND' and storeWrites==before)
        rows.instances[2].DestinationButton.click();Controls.NormalConfirmButton.click()
        assert(sent==n+1 and lastPacket.CityID==8 and not ContextPtr.hidden)
        handler(2,lastPacket);publish()
        assert(ContextPtr.hidden and training.Read(2).sourceCity==8 and nativeCalls==0)
        """)

    def test_archive_replaces_both_actions_for_only_the_selected_team(self):
        with patch.object(panel_fixture, 'LuaRuntime', LuaRuntime):
            vm = ui('UnitPanel')
        vm.execute("""
        phase('ARRIVED');local old=GetUnitActionsTable(team)
        ExposedMembers.SPC_ExpeditionActivity.archivePending=true
        local a=GetUnitActionsTable(team)
        assert(#a.SPECIFIC==1 and not a.SPECIFIC[1].disabled)
        old.SPECIFIC[1].CallbackFunc();old.SPECIFIC[2].CallbackFunc()
        assert(routed==0)
        local open,opened=SPCExpeditionSpyUI.Open
        SPCExpeditionSpyUI.Open=function(...)opened=open(...);return opened end
        a.SPECIFIC[1].CallbackFunc();assert(routed==1 and routes[1].mode=='ARCHIVE' and routes[1].id==40)
        assert(opened and refreshEventDepth==0,'ARCHIVE_OPEN_DID_NOT_RETURN')
        """)

    def test_city_picker_confirms_without_native_dispatch(self):
        with patch.object(gate_fixture, 'LuaRuntime', LuaRuntime):
            vm = normal_window()
        vm.execute("""
        local training=shared.ExpeditionGate.Training;local s=training.Read(2)
        assert(training.LoseArchive(2,s.sourceRef,s.teamKey))
        local startCalls=nativeCalls;local t=city
        local function foreignRead()error('archive selection requested spy travel or mission facts')end
        SPCExpeditionSpyRead.Targets=foreignRead;SPCExpeditionSpyRead.Presentation=foreignRead
        local c={};for k,v in pairs(t)do c[k]=v end
        c.id=8;c.token='new-token';c.GetName=function()return 'Archive B'end
        local cities=Players[2]:GetCities()
        cities.Members=function()return ipairs({c})end
        cities.FindID=function(_,id)if id==8 then return c end end
        shared.CityProgressionStore.Base=function()
         return {owner=2,cityID=8,x=c:GetX(),y=c:GetY(),specialization='CULTURE',token='new-token'}
        end
        gateOpen('ARCHIVE',40)
        assert(lastPacket.Action=='ARCHIVES' and not ContextPtr.hidden)
        local rows=instanceManagers.SPCExpeditionArchiveCity
        assert(lastPacket.UnitID==40 and Controls.NormalConfirmButton.disabled and #rows.instances==1)
        local oldClick=rows.instances[1].DestinationButton.click
        Controls.NormalCloseButton.click()
        cities.Members=function()return ipairs({})end
        gateOpen('ARCHIVE',40);assert(Controls.NormalConfirmButton.disabled and not Controls.ArchiveFeedback.hidden)
        assert(Controls.ArchiveFeedback.text:find('ARCHIVE_EMPTY'))
        oldClick();assert(Controls.NormalConfirmButton.disabled and training.Read(2).stop=='ARCHIVE_SOURCE_LOST')
        Controls.NormalCloseButton.click()
        cities.Members=function()return ipairs({c})end
        gateOpen('ARCHIVE',40);oldClick();assert(Controls.NormalConfirmButton.disabled)
        rows.instances[1].DestinationButton.click();assert(not Controls.NormalConfirmButton.disabled)
        Controls.NormalConfirmButton.click()
        local reply=ExposedMembers.SPC_ExpeditionGateReply
        assert(reply.archiveAccepted,reply.error)
        assert(ContextPtr.hidden and training.Read(2).sourceCity==8 and nativeCalls==startCalls)
        """)
