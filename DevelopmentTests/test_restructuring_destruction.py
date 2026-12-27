"""5D.3. Real city Store, capacity and restructuring in Lua 5.1.
Native units, properties, cities and event delivery are simulated. Direct
destruction during an open transaction is a contract case, not a native trace.
"""
from itertools import product
import unittest
from unittest.mock import patch

from refactor_harness import TrackedLua51, legacy_source_observation
from test_b244_capital_storage import lua_value, plain
from test_b247_restructuring import SETUP as RESTRUCTURING
from test_city_peaceful_acquisition import SETUP as TRANSFERS
import test_investment_destruction as investment
import test_store_write_boundaries as cities


SCENARIO = """
-- The city fixture fires LoadScreenClose inside boot. Register before the
-- first delivery after a reload, even when removal is pending in the save.
local init=SPCInvestmentAction.Start
function startRest()
 SPCRestructuring.Start(P,shared,observer)
 svc=shared.Restructuring
 assert(svc.ready)
end
SPCInvestmentAction.Start=function(...)
 init(...)
 startRest()
end
Z.units[400]=nil
startRest()
targetKey=T.key(c)
function record()return T.props()[targetKey]end
pool.Set(0,{[c:GetID()]=4,[source:GetID()]=4,[other:GetID()]=2})
for i=1,5 do turn(1)end
assert(T.control(source).active==4 and source.markers.BUILDING_SPC_RESTRUCTURING_ACCESS)
local unitKey=SPCRestructuringModel.UNIT_KEY
function bind(returned)
 if returned then
  mapTransfer(c,3,451);final(c,CityTransferTypes.BY_GIFT,0)
  assert(record().stage=='HELD_TRANSFER')
  c.s.values.TOKEN=nil
  mapTransfer(c,0,902);final(c,CityTransferTypes.BY_GIFT,3)
  assert(record().stage=='ACTIVE' and record().current.cityID==902)
 end
 u=Z.team(400,false);u.x=source:GetX();u.y=source:GetY()
 Events.CityProductionCompleted.Fire(0,source:GetID(),0,247,false)
 Events.UnitAddedToMap.Fire(0,u:GetID());publish()
 local b=u:GetProperty(unitKey)
 assert(b and b.source.token==T.record(source).base.token and not b.target)
 u.x=c:GetX();u.y=c:GetY();Events.UnitMoveComplete.Fire(0,400)
 assert(Z.run().ok,svc.lastRequest.reason)
 b=u:GetProperty(unitKey)
 assert(b.target.token==record().base.token and b.target.reference.cityID==c:GetID())
 assert(record().restructuring.team.uid==b.uid and record().restructuring.phase=='REALLOCATING')
 u.x=30;u.y=30
 spare=Z.team(401);spare.x=33;spare.y=32
 spareBefore=T.encode(spare.properties)
 assert(Z.kills==0 and not shared.ErrorLog)
end
function configure()
 for i=1,5 do turn(1)end
 u.x=second:GetX();u.y=second:GetY()
 assert(Z.run().ok,svc.lastRequest.reason)
 assert(record().restructuring.phase=='SETTLED' and not Z.units[400] and Z.kills==1)
end
function offMap(city)
 local _,all=Players[0]:GetCities():Members()
 for i,v in ipairs(all)do if v==city then table.remove(all,i);break end end
 assert(not CityManager.GetCityAt(city:GetX(),city:GetY()))
end
function remove(city)
 offMap(city);Events.CityRemovedFromMap.Fire(city:GetOwner(),city:GetID())
end
local reasons={gift=CityTransferTypes.BY_GIFT,combat=CityTransferTypes.BY_COMBAT,
 loyalty=CityTransferTypes.BY_CULTURAL_IDENTITY}
function lose(city,how)
 local k=city==c and targetKey or T.key(city)
 local id,x,y=city:GetID(),city:GetX(),city:GetY()
 if reasons[how] then
  city.s.ref.owner,city.s.ref.cityID=3,430
  GameEvents.CityBuilt.Fire(3,430,x,y)
  if how=='combat' then GameEvents.CityConquered.Fire(3,0,430,x,y)end
  Events.CityRemovedFromMap.Fire(0,id)
  Events.CityAddedToMap.Fire(3,430,x,y);Events.CityInitialized.Fire(3,430,x,y)
  if how=='loyalty' then Events.CulturalIdentityCityConverted.Fire(3,430,0)end
  final(city,reasons[how],0)
  assert(T.props()[k].stage=='HELD_TRANSFER')
  if city==c then assert(Z.kills==1 and not Z.units[400])end
 end
 local kills=Z.kills
 remove(city);publish()
 assert(T.props()[k].stage~='DESTROYED' and Z.kills==kills)
 if how=='load' then T.reload()
 elseif how=='found' then
  local new=T.fresh(51);Z.equip(new);new.s.ref.x=x;new.s.ref.y=y
  local nid=new:GetID()
  GameEvents.CityBuilt.Fire(0,nid,x,y);Events.CityAddedToMap.Fire(0,nid,x,y)
  Events.CityInitialized.Fire(0,nid,x,y)
  Events.UnitActivate.Fire(0,1051,x,y,EventSubTypes.FOUND_CITY,false)
  assert(T.record(new).stage=='ACTIVE' and T.record(new).base.token~=T.props()[k].base.token)
  assert(not T.record(new).restructuring)
 elseif how=='own' then turn(1)
 else Events.PlayerTurnActivated.Fire(7)end
 local r=T.props()[k]
 assert(r.stage=='DESTROYED',T.encode(shared.OwnershipFailures))
 if not reasons[how] then assert(not r.loss and r.destroyed.from.cityID==id)end
end
function repeatEvents()
 local before=T.encode(record());local kills=Z.kills
 for i=1,2 do
  publish();Events.PlayerTurnActivated.Fire(7);Events.PlayerTurnActivated.Fire(0)
  Events.LoadScreenClose.Fire()
 end
 assert(T.encode(record())==before and Z.kills==kills)
end
"""


def runtime(level=4):
    with (legacy_source_observation(), patch.object(cities, 'LuaRuntime', TrackedLua51),
          patch.object(cities, 'instrument_store', lambda text: text)):
        vm = cities.fixture()
        vm.execute(investment.BOOT)
        vm.globals().include('Restructuring')
        vm.execute(RESTRUCTURING.replace("Z.city(1,'DISTRICT_CAMPUS',4)", f"Z.city(1,'DISTRICT_CAMPUS',{level})"))
        vm.execute(TRANSFERS.replace('T.start()', ''))
        vm.execute(SCENARIO)
        assert vm.eval("T.control(c).potential") == level
    return vm


class Destruction(unittest.TestCase):
    def test_bound_target_training_source_and_unrelated_city(self):
        paths = ('turn', 'own', 'load', 'found', 'combat', 'gift', 'loyalty')
        for role, path, returned, level in product(('target', 'source', 'other'), paths, (False, True), (2, 4)):
            with self.subTest(role=role, path=path, returned=returned, level=level):
                runtime(level).execute("""
                  local role,path,returned=...
                  bind(returned)
                  lose(({target=c,source=source,other=other})[role],path)
                  repeatEvents()
                  assert(Z.units[401]==spare and T.encode(spare.properties)==spareBefore)
                  if role=='target' then
                   local r=record().restructuring
                   assert(r.phase=='DISCARDED' and r.potential==0 and r.identity=='NONE')
                   assert(Z.kills==1 and not Z.units[400],'BOUND_TEAM_SURVIVED')
                  else
                   assert(record().restructuring.phase=='REALLOCATING' and Z.kills==0)
                   configure()
                  end
                """, role, path, returned)

    def test_unconfirmed_removal_never_dissolves(self):
        for cause in ('still_present', 'empty_only', 'unknown_site', 'failed_write'):
            with self.subTest(cause=cause):
                runtime().execute("""
                  local cause=...
                  bind(false)
                  if cause=='still_present' then Events.CityRemovedFromMap.Fire(0,c:GetID())
                  elseif cause=='empty_only' then offMap(c)
                  else
                   remove(c)
                   if cause=='failed_write' then T.failKey(targetKey)
                   else Map.GetPlot=function()return {IsCity=function()return nil end}end end
                  end
                  Events.PlayerTurnActivated.Fire(7);publish()
                  assert(record().stage=='ACTIVE' and record().restructuring.phase=='REALLOCATING')
                  assert(Z.kills==0 and Z.units[400]==u and Z.units[401]==spare)
                """, cause)

    def test_scoped_copy_and_native_calls(self):
        for phase in ('open', 'consuming', 'consumed', 'settled', 'unrelated'):
            with self.subTest(phase=phase):
                runtime().execute("""
                  local phase=...
                  bind(true)
                  local claim=record().restructuring.team
                  if phase=='settled' then
                   configure()
                   replacement=Z.team(400) -- historical ID, new unit
                  elseif phase=='consuming' or phase=='consumed' then
                   for i=1,5 do turn(1)end
                   Z.st().ConfigureRestructuring(0,c,claim,'CULTURE',
                    {districtID=501,type='DISTRICT_THEATER',turn=T.now()})
                   if phase=='consumed' then
                    Players[0]:GetUnits():Destroy(u)
                    Z.st().ConfirmRestructuringConsumption(0,c,claim)
                   end
                  end
                  local city=phase=='unrelated' and other or c
                  local token=Z.st().HistoricalReference(city).token
                  remove(city)
                  local get=Players[0].GetUnits;local reads=0
                  Players[0].GetUnits=function(...)
                   local list=get(...);local find=list.FindID
                   list.Members=function()error('ROSTER_SCAN')end
                   list.FindID=function(o,id)
                    assert(id==400);reads=reads+1;return find(o,id)
                   end
                   return list
                  end
                  Events.PlayerTurnActivated.Fire(7)
                  Players[0].GetUnits=get
                  assert(not shared.ErrorLog,T.encode(shared.ErrorLog))
                  local read=Z.st().DestroyedRestructuringTeam
                  local copy=read(token)
                  if phase=='settled' or phase=='unrelated' then
                   assert(not copy and reads==0)
                   assert(Z.units[400]==(replacement or u) and Z.kills==(replacement and 1 or 0))
                  else
                   assert(reads==(phase=='consumed' and 1 or 2) and not Z.units[400] and Z.kills==1)
                   assert(T.encode(copy)==T.encode(claim))
                   copy.id=-1
                   assert(read(token).id==400 and record().restructuring.team.id==400)
                  end
                """, phase)

    def test_identity_conflict_and_failed_native_removal_do_not_replay(self):
        for mode in ('changed', 'before', 'after', 'refused', 'readback'):
            with self.subTest(mode=mode):
                runtime().execute("""
                  local mode=...
                  bind(false)
                  if mode=='changed' then u.properties.SPC_RESTRUCTURING_TEAM_V1.uid='replacement'end
                  local get=Players[0].GetUnits;local attempts=0
                  Players[0].GetUnits=function(...)
                   local list=get(...);local destroy,find=list.Destroy,list.FindID
                   list.Destroy=function(o,unit)
                    assert(unit==u);attempts=attempts+1
                    if mode=='before' then error('BEFORE_REMOVAL',0)end
                    if mode~='refused' then destroy(o,unit)end
                    if mode=='after' then error('AFTER_REMOVAL',0)end
                   end
                   list.FindID=function(o,id)
                    if mode=='readback' and attempts>0 and id==400 then error('READBACK_FAILED',0)end
                    return find(o,id)
                   end
                   return list
                  end
                  lose(c,'turn')
                  Players[0].GetUnits=get
                  local entry=shared.ErrorLog.entries[1]
                  assert(entry.label=='Store:destroy:Restructuring:'..record().base.token,entry.label)
                  local cause=({changed='REST_EXIT_TEAM_CHANGED',before='BEFORE_REMOVAL',after='AFTER_REMOVAL',
                   refused='REST_EXIT_TEAM_UNCONFIRMED',readback='READBACK_FAILED'})[mode]
                  assert(entry.text:find(cause,1,true),entry.text)
                  repeatEvents()
                  assert(attempts==(mode=='changed' and 0 or 1) and entry.count==1)
                  assert((Z.units[400]==nil)==(mode=='after' or mode=='readback'))
                  assert(Z.units[401]==spare and record().restructuring.phase=='DISCARDED')
                """, mode)

    def test_two_targets_in_one_turn_including_training_source(self):
        runtime().execute("""
          bind(false)
          spare.x=source:GetX();spare.y=source:GetY()
          svc.Request(0,{Action='REST_PREPARE',UnitID=401,Token='second'})
          svc.Request(0,{Action='REST_CONFIRM',UnitID=401,Token='commit2',PlanToken='second'})
          assert(svc.lastRequest.ok,svc.lastRequest.reason)
          local first=T.encode(record().restructuring)
          local now=T.now()
          lose(source,'turn')
          assert(Z.units[400]==u and not Z.units[401] and Z.kills==1)
          assert(T.encode(record().restructuring)==first)
          lose(c,'turn');repeatEvents()
          assert(T.now()==now and Z.kills==2 and not Z.units[400])
        """)

    def test_fresh_vm_before_and_after_commit(self):
        for path, returned in product(('pending', 'committed', 'transferred', 'source'), (False, True)):
            with self.subTest(path=path, returned=returned):
                warm = runtime()
                snapshot = warm.execute("""
                  local path,returned=...
                  bind(returned)
                  if path=='pending' then remove(c)
                  elseif path=='source' then lose(source,'turn')
                  else lose(c,path=='transferred' and 'combat' or 'turn')end
                  return {props=T.props(),target=c.s,markers=c.markers,spare=spare.properties,
                   unit=Z.units[400] and u.properties,turn=T.now()}
                """, path, returned)
                cold = runtime()
                cold.execute("""
                  local path,saved=...
                  assert(T.now()==saved.turn)
                  offMap(path=='source' and source or c)
                  c.s=saved.target;c.markers=saved.markers
                  for k,v in pairs(saved.props)do T.propsSet(k,v)end
                  if saved.unit then u=Z.team(400,false);u.properties=saved.unit;u.x=30;u.y=30 end
                  spare=Z.team(401,false);spare.properties=saved.spare
                  T.reload();publish()
                  if path=='source' then
                   assert(Z.kills==0 and Z.units[400]==u)
                   configure()
                  else
                   assert(record().stage=='DESTROYED' and record().restructuring.phase=='DISCARDED')
                   assert(not Z.units[400] and Z.kills==(path=='pending' and 1 or 0))
                  end
                  local kills=Z.kills
                  T.reload();publish()
                  assert(Z.kills==kills and Z.units[401]==spare)
                """, path, lua_value(cold, plain(snapshot)))

    def test_four_owners_and_isolated_subscriber_failure(self):
        for fault in ('none', 'start', 'read'):
            with self.subTest(fault=fault), legacy_source_observation():
                investment.runtime().execute("""
                  local fault=...
                  both()
                  include('RuntimeComposition');include('ExpeditionSpyStore')
                  include('ExpeditionSpyGate');include('ExpeditionTraining');include('Restructuring')
                  SPCExpeditionSpyGate.Start(P,shared)
                  SPCExpeditionTraining.Start(P,shared)
                  local training=shared.ExpeditionGate.Training
                  local read=training.Read;local reads=0
                  training.Read=function(...)reads=reads+1;return read(...)end
                  local app=SPCRuntimeComposition.New(shared)
                  app.RequireCleanup('Restructuring','Restructuring','Restructuring','Restructuring')
                  local info=P.Info
                  P.Info=function(tab,id)
                   if tab=='Buildings' and (id==SPCRestructuring.ACCESS or id==SPCRestructuring.DISRUPTION)then return {Index=id}end
                   return info(tab,id)
                  end
                  assert(app.Run('Restructuring',{},{'Restructuring'},function()
                   SPCRestructuring.Start(P,shared)
                   assert(shared.Restructuring.ready)
                   if fault=='start' then error('AFTER_REGISTRATION')end
                  end)==(fault~='start'))
                  app.Complete()
                  assert(not shared.ErrorLog,T.encode(shared.ErrorLog))
                  local st=shared.CityProgressionStore
                  if fault~='none' then
                   st.BeginRestructuring(0,research,{owner=0,id=800,uid='unit800'},'REST')
                   assert(st.RestructuringState(0,research).phase=='REALLOCATING')
                  end
                  local get=Players[0].GetUnits;local unitReads=0
                  Players[0].GetUnits=function(...)
                   unitReads=unitReads+1
                   if fault=='read' then error('INJECTED_REST_READ',0)end
                   return get(...)
                  end
                  confirmLoss(research,'turn')
                  assert(capital().stage=='TERMINATED' and development().stage=='TERMINATED')
                  assert(moneyCalls==2 and reads==1 and unitReads==(fault=='read' and 1 or 0))
                  if fault=='none' then assert(not shared.ErrorLog)
                  else
                   local entry=shared.ErrorLog.entries[1]
                   assert(entry.label=='Store:destroy:Restructuring:'..target.token)
                   local cause=fault=='start' and 'CLEANUP_OWNER_UNAVAILABLE Restructuring' or 'INJECTED_REST_READ'
                   assert(entry.text:find(cause,1,true),entry.text)
                  end
                """, fault)


if __name__ == '__main__':
    unittest.main()
