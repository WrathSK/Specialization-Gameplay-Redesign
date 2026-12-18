"""B573 (B566 audit S2/S3/S6): retired-governor residue, live interfaces and
thrown-contract filters. Real module code; LOCAL only.

- S2 SpecialistSupport: a confirmed zero ACTIVE settles support before any
  district read; a positive ACTIVE still needs anchor evidence.
- S3 UnitSiteFacts.TargetCity reads the live ReadAtSite interface only.
- S6 Restructuring events filter removed and other units normally; lookup
  faults surface. Commerce writes keep their failure and recovery without the
  extra catch.
"""
import unittest
from pathlib import Path
from lupa.lua55 import LuaRuntime
from refactor_defect_fixtures import commerce
from test_b247_restructuring import runtime as restructuring

M = Path(__file__).resolve().parents[1] / 'Mod'

SUPPORT = r"""
P={Families={DISTRICT_CAMPUS='RESEARCH'},Count=function()end,IsTestPlayer=function()return true end}
function P.Family(t)return P.Families[t]end
function P.Info(tab,i)if tab=='Districts' and i==7 then return {DistrictType='DISTRICT_CAMPUS'}end end
reads=0;districtFails=false;pillaged=false
d={GetID=function()return 30 end,GetCity=function()return city end,GetType=function()return 7 end,
 IsComplete=function()return true end,IsPillaged=function()return pillaged end,GetX=function()return 1 end,GetY=function()return 2 end}
city={GetOwner=function()return 0 end,GetID=function()return 5 end,GetDistricts=function()return {
 GetNumDistricts=function()return 1 end,
 GetDistrictByIndex=function(_,i)reads=reads+1;if districtFails then error('B1_TEST_DISTRICT_GETTER')end;return d end}end}
function facts(active)return {specialization='RESEARCH',potential=4,active=active,first={districtID=30,type='DISTRICT_CAMPUS'}}end
function inspect(active)
 local batch={Inspect=function(pid,c,fn)return fn(facts(active),nil,function(first,read)return read()end)end}
 return SPCSpecialistSupport.Inspect(P,{},0,city,batch,function(kind)return kind end)
end
"""


def support():
    l = LuaRuntime(unpack_returned_tuples=True)
    l.execute("SPCTombstones={Names=function()return {}end};SPCRuntimeWork={}")
    l.globals().include = lambda name: None
    l.execute((M / 'SpecialistSupport.lua').read_text())
    l.execute(SUPPORT)
    return l


class SpecialistSupportZero(unittest.TestCase):
    def test_confirmed_zero_withdraws_without_reading_district(self):
        support().execute("districtFails=true;assert(inspect(0)==nil and reads==0)")

    def test_positive_active_with_failing_district_read_holds(self):
        support().execute("districtFails=true;local ok,e=pcall(inspect,1);assert(not ok and tostring(e):find('B1_TEST_DISTRICT_GETTER',1,true),tostring(e))")

    def test_positive_active_with_intact_anchor_supports(self):
        support().execute("assert(inspect(2)=='RESEARCH' and reads==1)")

    def test_pillaged_anchor_withdraws(self):
        support().execute("pillaged=true;assert(inspect(3)==nil)")


SITE = r"""
P={}
Map={GetPlot=function(x,y)return {GetIndex=function()return x*100+y end}end}
Players={[0]={GetCities=function()return {FindID=function(_,id)return {id=id}end}end}}
u={GetID=function()return 9 end,GetX=function()return 3 end,GetY=function()return 4 end}
"""


def site():
    l = LuaRuntime(unpack_returned_tuples=True)
    l.globals().include = lambda name: None
    l.execute((M / 'UnitSiteFacts.lua').read_text())
    l.execute(SITE)
    return l


class TargetCityReadsAtSite(unittest.TestCase):
    def test_read_at_site_locates_the_city(self):
        site().execute("""
seen=nil;local shared={UnitTargets={ReadAtSite=function(pid,p)seen=p;return {plots={{plot=304,cityID=8}}}end}}
assert(SPCUnitSiteFacts.TargetCity(shared,0,u).id==8 and seen.UnitID==9 and seen.Token=='ACTION_SITE' and seen.BuilderPreview==false)""")

    def test_read_at_site_error_is_raised(self):
        site().execute("""
local shared={UnitTargets={ReadAtSite=function()return {plots={},error='TARGETS_UNAVAILABLE'}end}}
local ok,e=pcall(SPCUnitSiteFacts.TargetCity,shared,0,u);assert(not ok and tostring(e):find('TARGETS_UNAVAILABLE',1,true))""")

    def test_refresh_only_double_is_no_longer_accepted(self):
        site().execute("""
local shared={UnitTargets={Refresh=function()error('REFRESH_MUST_NOT_RUN')end}}
local ok,e=pcall(SPCUnitSiteFacts.TargetCity,shared,0,u);assert(not ok and not tostring(e):find('REFRESH_MUST_NOT_RUN',1,true),tostring(e))""")


OTHER = r"""
local info=P.Info
P.Info=function(tab,id)if tab=='Units' and id==5 then return {UnitType='UNIT_WARRIOR',Index=5}end;return info(tab,id)end
function Z.other(id)
 local o={id=id};o.GetID=function()return id end;o.GetOwner=function()return 0 end;o.GetType=function()return 5 end
 o.GetX=function()return c:GetX()end;o.GetY=function()return c:GetY()end
 o.GetProperty=function()error('OTHER_UNIT_PROPERTY_READ')end
 Z.units[id]=o;return o
end
"""


class RestructuringEventFilter(unittest.TestCase):
    def check(self, body):
        l = restructuring(True); l.execute(OTHER); l.execute(body)

    def test_other_unit_type_is_ignored_without_reading_team_state(self):
        self.check("Z.other(700);Events.UnitAddedToMap.Fire(0,700);Events.UnitMoveComplete.Fire(0,700);assert(svc.views['0:700']==nil)")

    def test_removed_unit_is_ignored(self):
        self.check("Events.UnitAddedToMap.Fire(0,701);Events.UnitMovementPointsChanged.Fire(0,701);assert(svc.views['0:701']==nil)")

    def test_team_unit_movement_is_read(self):
        self.check("Events.UnitMoveComplete.Fire(0,400);assert(svc.views['0:400'])")

    def test_lookup_fault_surfaces(self):
        self.check("""
local units=Players[0].GetUnits
Players[0].GetUnits=function()local s=units();s.FindID=function()error('REST_TEST_LOOKUP_FAULT')end;return s end
local ok,e=pcall(Events.UnitAddedToMap.Fire,0,702);assert(not ok and tostring(e):find('REST_TEST_LOOKUP_FAULT',1,true),tostring(e))
ok,e=pcall(Events.UnitMoveComplete.Fire,0,702);assert(not ok and tostring(e):find('REST_TEST_LOOKUP_FAULT',1,true),tostring(e))""")


COMMERCE = """
assert(toggle(2,'DISTRICT_CAMPUS',true))
era=2;Players[0].GetEra=function()return era end
cities[1].yields.SCIENCE=20;com.SourceChanged(0,1)
assert(ownedGold(cities[2])==21 and com.views['0:2'].stage=='READY')
original=P.CreateBuilding
"""


class CommerceWriteFailure(unittest.TestCase):
    def check(self, body):
        commerce().execute(COMMERCE + body)

    def test_thrown_write_holds_and_later_write_recovers(self):
        self.check("""
P.CreateBuilding=function(q,id)if id:find('BUILDING_SPC_COMMERCE_GOLD_',1,true)then error('NATIVE_WRITE_FAILED')end;original(q,id)end
cities[1].yields.SCIENCE=200;com.SourceChanged(0,1)
local v=com.views['0:2'];assert(v.stage=='HELD' and v.writeUnconfirmed and v.reason=='COMMERCE_STATE_UNKNOWN',v.reason)
P.CreateBuilding=original;com.SourceChanged(0,1)
v=com.views['0:2'];assert(v.stage=='READY' and ownedGold(cities[2])==v.totalGold and v.totalGold>21)""")

    def test_failed_readback_reports_write_unconfirmed(self):
        self.check("""
P.CreateBuilding=function(q,id)if id:find('BUILDING_SPC_COMMERCE_GOLD_',1,true)then return end;original(q,id)end
cities[1].yields.SCIENCE=200;com.SourceChanged(0,1)
local v=com.views['0:2'];assert(v.stage=='HELD' and v.reason=='COMMERCE_WRITE_UNCONFIRMED',v.reason)""")


if __name__ == '__main__':
    unittest.main()
