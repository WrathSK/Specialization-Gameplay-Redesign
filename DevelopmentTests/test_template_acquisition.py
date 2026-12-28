"""7B. Real template history and callbacks, simulated building and city lookups."""
import unittest
from unittest.mock import patch

from refactor_harness import TrackedLua51, legacy_source_observation
from test_industry_history import SETUP
import test_store_write_boundaries as cities


def industry():
    with (legacy_source_observation(), patch.object(cities, 'LuaRuntime', TrackedLua51),
          patch.object(cities, 'instrument_store', lambda text: text)):
        vm = cities.fixture()
        for module in ('StandardizationCatalog', 'Standardization', 'IndustryHistory'):
            vm.globals().include(module)
        vm.execute(SETUP)
        vm.execute('H.start()')
    vm.execute("""
    a=H.newIndustry()
    b=H.city(2)
    district,x,y=H.district(b,'DISTRICT_INDUSTRIAL_ZONE',true)
    std=shared.Standardization
    assert(H.ledger(a).learned.BUILDING_A and not H.ledger(b).learned.BUILDING_B)
    local facts=shared.EffectiveFacts.Read;local templates=shared.CityProgressionStore.ReadTemplates
    local read=b.GetBuildings
    unrelated,otherTemplates,presence=0,0,0
    shared.EffectiveFacts.Read=function(pid,c)
     if c==a then unrelated=unrelated+1 end
     return facts(pid,c)
    end
    shared.CityProgressionStore.ReadTemplates=function(c)
     if c==a then otherTemplates=otherTemplates+1 end
     return templates(c)
    end
    b.GetBuildings=function(c)
     local buildings=read(c);local has=buildings.HasBuilding
     buildings.HasBuilding=function(t,id)
      if id==11 then
       presence=presence+1
       if dropSecond and presence==2 then return nil end
      end
      return has(t,id)
     end
     return buildings
    end
    function added()Events.BuildingAddedToMap.Fire(x,y,11,0)end
    function flush(n)for i=1,n do Events.GameCoreEventPublishComplete.Fire()end end
    initialWrites=std.writes
    """)
    return vm


class Acquisition(unittest.TestCase):
    def test_district_and_center_do_not_enqueue_siblings(self):
        for center in (True, False):
            with self.subTest(center=center):
                industry().execute("""
                if ... then
                 x,y=b:GetX(),b:GetY()
                 CityManager.GetDistrictAt=function()return nil end
                 CityManager.GetCityAt=function(px,py)if px==x and py==y then return b end end
                 b.buildings[10]=true;Events.BuildingAddedToMap.Fire(x,y,10,0)
                 assert(H.ledger(b).learned.BUILDING_A)
                else
                 b.buildings[11]=true;added()
                 assert(H.ledger(b).learned.BUILDING_B)
                end
                flush(100)
                assert(unrelated==0 and otherTemplates==0 and next(std.pending)==nil)
                assert(std.writes==initialWrites+1)
                """, center)

    def test_queued_presence_is_observed_once(self):
        industry().execute("""
        dropSecond=true;b.buildings[11]=true;added()
        assert(H.ledger(b).learned.BUILDING_B and presence==1)
        b.buildings[11]=nil;added();flush(3)
        assert(H.ledger(b).learned.BUILDING_B and std.writes==initialWrites+1)
        assert(next(std.pending)==nil)
        """)

    def test_delayed_visibility_and_bounded_expiry(self):
        for visible in (False, True):
            with self.subTest(visible=visible):
                industry().execute("""
                added()
                assert(not H.ledger(b).learned.BUILDING_B and next(std.pending))
                if ... then
                 b.buildings[11]=true;flush(1)
                 assert(H.ledger(b).learned.BUILDING_B and presence==2)
                else
                 T.turn(3);flush(1)
                 b.buildings[11]=true;flush(1)
                 assert(not H.ledger(b).learned.BUILDING_B)
                end
                assert(next(std.pending)==nil)
                """, visible)

    def test_unknown_or_different_owner_keeps_owner_scope(self):
        for problem in ('absent', 'foreign', 'throw', None, '102', -1, 1.5):
            with self.subTest(problem=problem):
                industry().execute("""
                local problem=...
                CityManager.GetCityAt=function()return nil end
                CityManager.GetDistrictAt=function()
                 if problem=='foreign'then
                  return {GetCity=function()return {GetOwner=function()return 3 end}end}
                 elseif problem=='throw'then error('TEST_DISTRICT_LOOKUP',0)
                 elseif problem~='absent'then
                  local city={GetOwner=function()return 0 end,GetID=function()return problem end}
                  return {GetCity=function()return city end}
                 end
                end
                b.buildings[11]=true;added()
                assert(H.ledger(b).learned.BUILDING_B and presence==1)
                assert(unrelated>0 and std.pending['0:'..a:GetID()])
                T.turn(3);flush(1);assert(next(std.pending)==nil)
                local logged=false
                for _,e in ipairs((shared.ErrorLog or {}).entries or {})do
                 if e.label=='Standardization:Plot:0'then
                  assert(e.text:find('TEST_DISTRICT_LOOKUP'))
                  logged=true
                 end
                end
                assert(logged==(problem=='throw'))
                """, problem)

    def test_constructed_city_notice_recovers_after_a_native_exception(self):
        industry().execute("""
        local has=P.HasBuilding
        P.HasBuilding=function(o,k)
         if k==11 then error('TEST_BUILDING_READ',0)end
         return has(o,k)
        end
        b.buildings[11]=true
        GameEvents.OnBuildingConstructed.Fire(0,b:GetID(),11)
        local key='0:'..b:GetID()
        assert(std.errors[key] and std.pending[key] and not H.ledger(b).learned.BUILDING_B)
        P.HasBuilding=has;flush(1)
        assert(H.ledger(b).learned.BUILDING_B and not std.errors[key])
        assert(std.writes==initialWrites+1 and unrelated==0)
        for _,e in ipairs(shared.ErrorLog.entries)do
         if e.label=='Standardization:'..key and e.text:find('TEST_BUILDING_READ')then return end
        end
        error('missing initial fault')
        """)
