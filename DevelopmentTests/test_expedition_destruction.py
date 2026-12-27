"""5D.2. Real Store, Gate, Training, queue reader and player save cell, Lua 5.1.
Direct removal, transfer order and native identity observations are simulated.
"""
from itertools import product
import unittest
from unittest.mock import patch

from refactor_harness import TrackedLua51, legacy_source_observation
from test_b244_capital_storage import lua_value, plain
from test_city_peaceful_acquisition import SETUP as TRANSFERS
from test_expedition_archive import FORM_TEAM
from test_expedition_returned_source import RETURN
from test_expedition_training_source_loss import SETUP
import test_investment_destruction as investment
import test_store_write_boundaries as cities


BOOT = """
-- An absent optional observer cannot supply the source, a receipt or an error sink.
local loadModule=include
SPCCultureDiagnostics=nil
include=function(name)
 if name=='CultureDiagnostics' or name=='ExpeditionTrainingDiagnostics' then error('OBSERVER_ABSENT')end
 return loadModule(name)
end
-- The inherited city fixture fires LoadScreenClose inside boot. Install both
-- subscribers before that event, including when removal is pending in the save.
local start=SPCInvestmentAction.Start
SPCInvestmentAction.Start=function(P,shared)
 shared.ManagementCapacity.Tick=function()end -- Fixed arrived capacity in this fixture.
 start(P,shared)
 if bootExpedition then bootExpedition()end
end
"""


SCENARIO = """
function publish()Events.GameCoreEventPublishComplete.Fire()end
function reload()T.reload();publish()end
function record(c)return T.props()[c.savedKey]end
function remove(c)
 local _,all=Players[0]:GetCities():Members()
 for i,v in ipairs(all)do if v==c then table.remove(all,i);break end end
 assert(not CityManager.GetCityAt(c:GetX(),c:GetY()))
 Events.CityRemovedFromMap.Fire(c:GetOwner(),c:GetID())
end
function settle(c,when)
 if when=='load' then reload()
 elseif when=='turn' then Events.PlayerTurnActivated.Fire(7)
 elseif when=='found' then
  successor=T.fresh(51)
  successor.s.ref.x=c:GetX();successor.s.ref.y=c:GetY()
  local id,x,y=successor:GetID(),c:GetX(),c:GetY()
  GameEvents.CityBuilt.Fire(0,id,x,y);Events.CityAddedToMap.Fire(0,id,x,y)
  Events.CityInitialized.Fire(0,id,x,y);Events.UnitActivate.Fire(0,1051,x,y,EventSubTypes.FOUND_CITY,false)
  local nextCity=T.record(successor)
  assert(nextCity.stage=='ACTIVE' and nextCity.base.token~=record(c).base.token)
  assert(not nextCity.expeditionInsights)
 else error(when)end
 assert(record(c).stage=='DESTROYED')
end
function earlyRead(team)
 if team then
  assert(act('READ','early').phase=='HELD')
  assert(capacity.Read(0).stop=='SOURCE_REFERENCE_CHANGED')
  assert(not ExposedMembers.SPC_ExpeditionActivity.archivePending)
 else
  shared.ExpeditionTraining.Pulse(0,false)
  assert(capacity.Read(0).stop=='TRAINING_SOURCE_CHANGED' and offReads==0)
 end
end
function give(c,owner,id,combat,early,team)
 local old=c:GetOwner()
 mapTransfer(c,owner,id)
 if early then earlyRead(team)end
 if combat then GameEvents.CityConquered.Fire(owner,old,id,c:GetX(),c:GetY())end
 final(c,combat and CityTransferTypes.BY_COMBAT or CityTransferTypes.BY_GIFT,old)
 assert(record(c).stage=='HELD_TRANSFER' and record(c).loss.target.cityID==id)
end
home.savedKey=T.key(home);other.savedKey=T.key(other)
"""


MISSION = """
local destination={GetID=function()return 352 end,GetOwner=function()return 3 end,
 GetX=function()return 23 end,GetY=function()return 8 end,GetName=function()return 'Capital'end}
Players[3]={IsMajor=function()return true end,IsAlive=function()return true end,
 GetCities=function()return {FindID=function(_,id)if id==352 then return destination end end,
 GetCapitalCity=function()return destination end}end}
PlayerConfigurations[3]={GetCivilizationTypeName=function()return 'CIVILIZATION_TARGET'end}
PlayersVisibility={[0]={IsRevealed=function()return true end}}
local diplomacy=Players[0]:GetDiplomacy()
diplomacy.HasMet=function(_,id)return id==3 end
Players[0].GetDiplomacy=function()return diplomacy end
function dispatch()
 local r=act('DISPATCH','go',{FromX=unit:GetX(),FromY=unit:GetY(),SampleTurn=T.now(),
  TargetOwner=3,TargetID=352,TargetX=23,TargetY=8,NativeStatus='KNOWN',NativeAllowed=true,Travel=3,Establish=0})
 assert(r.phase=='TRAVELLING',r.error)
end
function arrive(id)
 local _,onMap=Players[0]:GetUnits():Members()
 onMap[77]=nil;entity(id)
 unit=onMap[id];unit.GetName=function()return 'LOC_TEST_NAME'end
 unit.GetX=function()return 23 end;unit.GetY=function()return 8 end
 assert(act('READ','arrived').phase=='ARRIVED')
 assert(capacity.Read(0).unitID==id and capacity.Read(0).teamKey==teamKey)
end
function reply(result,token)
 act('ACTIVITY',token,{ActivityKey=capacity.Read(0).activityKey,Result=result,
  Owned=true,SampleTurn=T.now(),NativeOperation=-1,Awake=true,Sleeping=false})
 local v=ExposedMembers.SPC_ExpeditionActivityReply
 assert(not v.error,v.error)
end
function task(key,stage)
 local r=act('TASK',key,{Mission='PEOPLE',MissionX=23,MissionY=8,SampleTurn=T.now(),NativeOperation=-1})
 assert(r.phase=='TASK_PREPARING',r.error)
 if stage=='preparing' then return end
 reply('ARMED',key..'arm');reply('ASLEEP',key..'sleep')
 assert(capacity.Read(0).phase=='TASK_RUNNING')
end
"""


def runtime(returned=False, team=False):
    with (legacy_source_observation(), patch.object(cities, 'LuaRuntime', TrackedLua51),
          patch.object(cities, 'instrument_store', lambda source: source)):
        vm = cities.fixture()
        vm.execute(BOOT)
        vm.execute(SETUP)
        vm.execute("assert(not SPCCultureDiagnostics and not SPCExpeditionTrainingDiagnostics)")
        vm.execute(TRANSFERS.replace('T.start()', ''))
        vm.execute(SCENARIO)
        if returned:
            vm.execute(RETURN)
        if team:
            vm.execute(FORM_TEAM)
            vm.execute("""
              home.trainingCount=0;home.buildings[777]=nil
              shared.CityProgressionStore.AddExpeditionInsight(0,home,'CIVILIZATION_TEST','PEOPLE',1)
            """)
    return vm


class Destruction(unittest.TestCase):
    def test_direct_loss_and_controls(self):
        flags = (False, True)
        paths = ('direct', 'other', 'gift', 'combat', 'hop')
        for path, team, returned, early, when in product(paths, flags, flags, flags, ('turn', 'load', 'found')):
            with self.subTest(path=path, team=team, returned=returned, early=early, when=when):
                runtime(returned, team).execute("""
                  local path,team,early,when=...
                  if not team then reserveHome()end
                  local c=path=='other' and other or home
                  local original=T.encode(T.props().SPC_EXPEDITION_TEAM_P0)
                  if path~='direct' and path~='other' then
                   home.trainingCount=0
                   give(c,3,451,path=='combat',early,team)
                   if path=='hop' then give(c,6,661,false)end
                   publish()
                   local s=capacity.Read(0)
                   assert(team and s.stop=='ARCHIVE_SOURCE_LOST' or not team and s.phase=='ENDED',s.stop)
                  end
                  local before=teamWrites
                  remove(c)
                  if early and path=='direct' then earlyRead(team)end
                  if early then publish()end
                  assert(record(c).stage~='DESTROYED')
                  if path=='direct' then
                   assert(not capacity.Available(0) and offReads==0)
                   assert(not ExposedMembers.SPC_ExpeditionActivity.archivePending)
                  end
                  settle(c,when);publish()
                  assert(not shared.ErrorLog,T.encode(shared.ErrorLog))
                  if path~='direct' then assert(teamWrites==before,'unrelated or repeated exit')end
                  if path=='other' then
                   assert(original==T.encode(T.props().SPC_EXPEDITION_TEAM_P0) and offReads==0)
                   assert(team or home.buildings[777])
                   return
                  end
                  local s=capacity.Read(0)
                  if team then
                   assert(s.stop=='ARCHIVE_SOURCE_LOST','ARCHIVE_NOT_RELEASED '..tostring(s.stop))
                   assert(s.teamKey==teamKey and s.unitID==77 and not capacity.Available(0))
                   assert(ExposedMembers.SPC_ExpeditionActivity.archivePending and offReads==0)
                   assert(record(home).expeditionInsights.records['CIVILIZATION_TEST:PEOPLE'].turn==1)
                   local list=options('choices');assert(#list.archives==1 and list.archives[1].id==other:GetID())
                   assert(bind(list,'bind').archiveAccepted and capacity.Read(0).teamKey==teamKey)
                   assert(not next(shared.CityProgressionStore.ExpeditionInsights(0,other)))
                  else
                   assert(s.phase=='ENDED','ORDER_NOT_RELEASED '..tostring(s.stop))
                   assert(offReads==1);checkOther(true,'freed')
                   assert(request(other,'RESERVE','reserve_B').reserved)
                   other.trainingCount=1;assert(request(other,'CONFIRM','confirm_B','reserve_B').confirmed)
                  end
                  local writes=teamWrites
                  reload();publish()
                  assert(teamWrites==writes and capacity.Read(0).sourceCity==other:GetID())
                  assert(not capacity.Available(0))
                """, path, team, early, when)

    def test_mission_abroad_keeps_earned_history_and_releases_only_owned_sleep(self):
        for when, stage, early in product(('turn', 'load', 'found'), ('preparing', 'running', 'earned'),
                                          (False, True)):
            with self.subTest(when=when, stage=stage, early=early):
                runtime(returned=True, team=True).execute(MISSION + """
                  local when,stage,early=...
                  dispatch();arrive(77);task('outbound',stage)
                  if stage=='earned' then T.turn(2);assert(capacity.Read(0).taskOutcome=='SUCCESS')end
                  local earned=T.encode(record(home).expeditionInsights)
                  remove(home)
                  if early then earlyRead(true)end
                  settle(home,when)
                  local s=capacity.Read(0)
                  assert(s.stop=='ARCHIVE_SOURCE_LOST' and s.phase=='ARRIVED','MISSION_NOT_STOPPED')
                  assert(not s.taskDue and not s.missionCategory and s.x==23 and s.y==8)
                  if stage=='preparing' then assert(not s.activityKey and not s.activityOwned)
                  else
                   assert(s.activityMode=='RELEASE' and s.activityOwned and s.activityKey)
                   reply('RELEASED','release')
                  end
                  T.turn(3);assert(T.encode(record(home).expeditionInsights)==earned)
                  local rejected=act('TASK','stale')
                  assert(rejected.error=='ARCHIVE_SOURCE_LOST' and rejected.errorDetail:find('ARCHIVE_REQUIRED',1,true))
                  T.governor(0)
                  assert(bind(options('choose'),'bind').archiveAccepted)
                  task('new');T.turn(2)
                  assert(record(other).expeditionInsights.records['CIVILIZATION_TARGET:PEOPLE'].turn==T.now())
                  assert(T.encode(record(home).expeditionInsights)==earned)
                """, when, stage, early)

    def test_name_confirmation_and_travel_still_require_the_same_team(self):
        for when in ('turn', 'load', 'found'):
            with self.subTest(when=when, phase='naming'):
                runtime().execute("""
                  reserveHome();entity(77);home.trainingCount=0
                  GameInfo.Units[90].Name='LOC_TEAM';Locale={Lookup=function(key)return key end}
                  local u=Players[0]:GetUnits():FindID(77);u.GetName=function()return 'LOC_TEST_NAME'end
                  Events.UnitAddedToMap.Fire(0,77);Events.CityProductionCompleted.Fire(0,home:GetID(),0,90,false)
                  publish();local before=capacity.Read(0)
                  assert(before.phase=='NAMING' and not home.buildings[777])
                  remove(home);settle(home,...)
                  assert(capacity.Read(0).phase=='NAMING' and capacity.Read(0).stop=='ARCHIVE_SOURCE_LOST')
                  shared.ExpeditionGate.Request(0,{Action='NAME',UnitID=77,Token='name',Name='LOC_TEST_NAME',
                    NameOffmapChecked=true,NameSampleTurn=T.now()})
                  local s=capacity.Read(0)
                  assert(s.phase=='CREATED' and s.teamKey==before.teamKey and s.nameVerified)
                  assert(ExposedMembers.SPC_ExpeditionActivity.archivePending and not capacity.Available(0))
                """, when)
            with self.subTest(when=when, phase='travel'):
                runtime(team=True).execute(MISSION + """
                  dispatch();remove(home);settle(home,...)
                  local s=capacity.Read(0)
                  assert(s.phase=='TRAVELLING' and s.stop=='ARCHIVE_SOURCE_LOST')
                  assert(options('wait').error=='ARCHIVE_ACTION_STALE')
                  arrive(88)
                  local r=act('ARCHIVES','arrivedList',{UnitID=88,TeamKey=teamKey})
                  assert(#r.archives==1 and r.archives[1].id==other:GetID())
                  assert(not capacity.Available(0) and offReads==0)
                """, when)

    def test_pending_order_waits_for_quiet_publish_and_fresh_absence(self):
        for case in ('unknown', 'offmap', 'untyped', 'survivor', 'changed', 'reader'):
            with self.subTest(case=case):
                runtime().execute("""
                  local case=...
                  reserveHome()
                  if case=='unknown' then offMap=nil
                  elseif case=='offmap' then offMap=1
                  elseif case=='untyped' then entity(71,1003)
                  elseif case=='survivor' then entity(71)
                  elseif case=='changed' then
                   onOffRead=function()onOffRead=nil;Events.UnitRemovedFromMap.Fire(0,82)end
                  else
                   ExposedMembers.SPC_ExpeditionQueueRead=nil
                   ExposedMembers.SPC_ExpeditionOffMapCount=nil
                   shared.ExpeditionTraining.Pulse(0,false)
                  end
                  remove(home);settle(home,'turn')
                  local s=capacity.Read(0)
                  assert(s.phase=='HELD' and s.stop=='TRAINING_ORDER_VOID_ON_DESTRUCTION' and offReads==0)
                  checkOther(false,'waiting')
                  if case=='reader' then
                   offMap=1
                   productionUI=SPCExpeditionTrainingUI.New(P,function()end,function()end,function()end)
                  end
                  publish()
                  assert(offReads==1 and capacity.Read(0).phase=='HELD')
                  if case~='changed' then
                   for i=1,12 do Events.PlayerTurnActivated.Fire(0);publish()end
                   assert(offReads==1,'repeated idle sample')
                   offMap=0
                   local _,all=Players[0]:GetUnits():Members();all[71]=nil
                   Events.UnitRemovedFromMap.Fire(0,71)
                  end
                  Events.PlayerTurnActivated.Fire(0);publish()
                  assert(offReads==2 and capacity.Read(0).phase=='ENDED');checkOther(true,'fresh')
                """, case)

    def test_partial_order_or_positive_receipt_never_authorizes_replacement(self):
        for receipt, timing in [('none', 'reserve')] + list(product(
                ('birth', 'complete'), ('before', 'held', 'after', 'sample'))):
            with self.subTest(receipt=receipt, timing=timing):
                runtime().execute("""
                  local receipt,timing=...
                  local function notice()
                   if receipt=='birth' then entity(77);Events.UnitAddedToMap.Fire(0,77)
                   else Events.CityProductionCompleted.Fire(0,home:GetID(),0,90,false)end
                  end
                  if timing=='reserve' then assert(request(home,'RESERVE','r').reserved)
                  else reserveHome()end
                  if timing=='before' then notice()end
                  remove(home)
                  if timing=='held' then earlyRead(false);notice()end
                  settle(home,'turn')
                  if timing=='after' then notice()
                  elseif timing=='sample' then onOffRead=function()onOffRead=nil;notice()end end
                  publish();reload()
                  local s=capacity.Read(0)
                  assert(s.phase=='HELD' and offReads==(timing=='sample' and 1 or 0))
                  if timing=='before' then assert(s.trainingBorn or s.trainingCompleted)
                  elseif timing~='reserve' then assert(s.stop=='TRAINING_SOURCE_RECEIPT_CONFLICT',s.stop)end
                  checkOther(false,'blocked');assert(not request(other,'RESERVE','no').reserved)
                """, receipt, timing)

    def test_unconfirmed_site_or_failed_city_write_never_detaches(self):
        for cause, team in product(('present', 'unknown', 'failed'), (False, True)):
            with self.subTest(cause=cause, team=team):
                runtime(team=team).execute("""
                  local cause,team=...
                  if not team then reserveHome()end
                  local before=teamWrites
                  if cause=='present' then Events.CityRemovedFromMap.Fire(0,home:GetID())
                  else
                   remove(home)
                   if cause=='failed' then T.failKey(home.savedKey)
                   else Map.GetPlot=function()return {IsCity=function()return nil end}end end
                  end
                  Events.PlayerTurnActivated.Fire(7);publish()
                  assert(record(home).stage=='ACTIVE' and before==teamWrites and offReads==0)
                  assert(not capacity.Available(0) and not ExposedMembers.SPC_ExpeditionActivity.archivePending)
                """, cause, team)

    def test_separate_vm_pending_and_committed_loss(self):
        for team, returned, timing in product((False, True), (False, True), ('removed', 'saved', 'published')):
            with self.subTest(team=team, returned=returned, timing=timing):
                warm = runtime(returned, team)
                warm.execute("""
                  local team,timing=...
                  if not team then reserveHome()end
                  remove(home)
                  if timing~='removed' then settle(home,'turn')end
                  if timing=='published' then publish()end
                """, team, timing)
                cold = runtime()
                cold.execute("""
                  local team,timing,props=...
                  local _,cities=Players[0]:GetCities():Members();assert(table.remove(cities,1)==home)
                  if team then
                   entity(77);GameInfo.Units[90].Name='LOC_TEAM';Locale={Lookup=function(k)return k end}
                   Players[0]:GetUnits():FindID(77).GetName=function()return 'LOC_TEST_NAME'end
                  end
                  for k,v in pairs(props)do T.propsSet(k,v)end
                  reload()
                  local s=capacity.Read(0)
                  assert(record(home).stage=='DESTROYED')
                  if team then
                   assert(s.stop=='ARCHIVE_SOURCE_LOST' and s.teamKey==props.SPC_EXPEDITION_TEAM_P0.state.teamKey)
                   assert(ExposedMembers.SPC_ExpeditionActivity.archivePending and not capacity.Available(0))
                   assert(teamWrites==(timing=='removed' and 1 or 0))
                  else
                   assert(s.phase=='ENDED' and offReads==(timing=='published' and 0 or 1))
                   assert(teamWrites==(timing=='removed' and 2 or timing=='saved' and 1 or 0))
                  end
                  local writes=teamWrites;reload();assert(teamWrites==writes)
                """, team, timing, lua_value(cold, plain(warm.eval('T.props()'))))

    def test_rebound_archive_is_the_only_current_source(self):
        runtime(team=True).execute("""
          give(home,3,451,false)
          assert(bind(options('choices'),'bind').archiveAccepted)
          mapTransfer(home,0,101);final(home,CityTransferTypes.BY_GIFT,3)
          assert(record(home).stage=='ACTIVE')
          local writes=teamWrites
          remove(home);settle(home,'turn');assert(teamWrites==writes and not capacity.Read(0).stop)
          remove(other);settle(other,'turn')
          assert(teamWrites==writes+1 and capacity.Read(0).stop=='ARCHIVE_SOURCE_LOST')
          assert(#options('empty').archives==0 and not capacity.Available(0))
        """)

    def test_write_failure_records_the_cause_without_replaying_destruction(self):
        for stage in ('team', 'queued', 'hold', 'release'):
            with self.subTest(stage=stage):
                runtime(team=stage == 'team').execute("""
                  local stage=...
                  if stage=='hold' then assert(request(home,'RESERVE','r').reserved)
                  elseif stage~='team' then reserveHome()end
                  if stage=='release' then remove(home);settle(home,'turn')end
                  local set=Game.SetProperty
                  Game.SetProperty=function(g,k,v)if k~='SPC_EXPEDITION_TEAM_P0' then set(g,k,v)end end
                  if stage~='release' then remove(home);settle(home,'turn')end
                  publish()
                  local s=capacity.Read(0)
                  assert(s.blocked and not capacity.Available(0) and offReads==(stage=='release' and 1 or 0))
                  local entry=shared.ErrorLog.entries[1]
                  local label='Store:destroy:ExpeditionTraining:'..record(home).base.token
                  if stage=='hold' or stage=='release' then label='ExpeditionTraining:'..stage..':0:101'end
                  assert(entry.label==label,entry.label)
                  assert(entry.text:find('STORE_WRITE_UNCONFIRMED_OLD',1,true),entry.text)
                  Game.SetProperty=set;Events.PlayerTurnActivated.Fire(7);publish()
                  assert(entry.count==1 and (shared.RequestDepth or 0)==0)
                """, stage)

    def test_shared_notice_is_local_and_failed_training_does_not_block_investments(self):
        for failure in ('none', 'start', 'read'):
            with self.subTest(failure=failure), legacy_source_observation():
                investment.runtime().execute("""
                  local failure=...
                  both()
                  include('RuntimeComposition');include('ExpeditionSpyStore')
                  include('ExpeditionSpyGate');include('ExpeditionTraining')
                  local app=SPCRuntimeComposition.New(shared)
                  app.RequireCleanup('ExpeditionTraining','ExpeditionTraining',nil,'ExpeditionTraining')
                  SPCExpeditionSpyGate.Start(P,shared)
                  local reads=0;local t=shared.ExpeditionGate.Training
                  local read=t.Read
                  t.Read=function(pid)
                   reads=reads+1
                   if failure=='read' then error('INJECTED_TEAM_READ',0)end
                   return read(pid)
                  end
                  assert(app.Run('ExpeditionTraining',{},{'ExpeditionTraining'},function()
                   SPCExpeditionTraining.Start(P,shared)
                   if failure=='start' then error('AFTER_REGISTRATION')end
                  end)==(failure~='start'))
                  app.Complete()
                  local units=Players[0].GetUnits;local scans=0
                  Players[0].GetUnits=function(...)scans=scans+1;return units(...)end
                  confirmLoss(research,'turn')
                  assert(capital().stage=='TERMINATED' and development().stage=='TERMINATED')
                  assert(moneyCalls==2 and scans==0 and reads==(failure=='start' and 0 or 1))
                  if failure=='none' then assert(not shared.ErrorLog)
                  else
                   local entry=shared.ErrorLog.entries[1]
                   assert(entry.label=='Store:destroy:ExpeditionTraining:'..target.token)
                   assert(entry.text:find(failure=='start' and 'CLEANUP_OWNER_UNAVAILABLE ExpeditionTraining'
                     or 'INJECTED_TEAM_READ',1,true),entry.text)
                  end
                """, failure)


if __name__ == '__main__':
    unittest.main()
