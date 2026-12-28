"""Real Store, management capacity and EffectiveFacts, simulated engine in Lua 5.1."""
import unittest
from unittest.mock import patch

from refactor_harness import TrackedLua51, legacy_source_observation
from test_investment_destruction import BOOT
from test_restructuring_destruction import runtime as restructuring
import test_store_write_boundaries as cities


READERS = """
assert(_VERSION=='Lua 5.1')
include('RuntimeWork')
include('DistrictCompleteness')
include('CurrentSpecializationFacts')
include('SpecialistSupport')
local ef=shared.EffectiveFacts
local current=SPCCurrentSpecializationFacts
"""


def runtime():
    with (legacy_source_observation(), patch.object(cities, 'LuaRuntime', TrackedLua51),
          patch.object(cities, 'instrument_store', lambda source: source)):
        vm = cities.fixture()
        vm.execute(BOOT)
        vm.execute("""
        T.start();c=T.fresh(1);T.register(c)
        assert(pool==shared.ManagementCapacity)
        P.Family=function(t)return P.Families[t]end
        include('ResearchApplyModel')
        include('ResearchCrossModel')
        """)
    return vm


def qualification_runtime():
    vm = runtime()
    with legacy_source_observation():
        vm.globals().include('FactUse')
    return vm


class TrustedLevels(unittest.TestCase):
    def test_level_gates_and_same_turn_withdrawal(self):
        # 5 preallocated unassigned states and 4 professions x 4 levels x 5 capacities.
        for kind, district in [('NONE', None), ('RESEARCH', 'DISTRICT_CAMPUS'),
                               ('INDUSTRY', 'DISTRICT_INDUSTRIAL_ZONE'), ('CULTURE', 'DISTRICT_THEATER'),
                               ('COMMERCE', 'DISTRICT_COMMERCIAL_HUB')]:
            for capacity in range(5):
                with self.subTest(kind=kind, capacity=capacity):
                    qualification_runtime().execute(READERS + """
                    local kind,district,capacity=...
                    local function allocate(n)pool.Set(0,{[c:GetID()]=n})end
                    allocate(capacity)
                    for i=1,capacity do turn(1)end
                    local scans=0
                    local get=Players[0].GetDistricts
                    Players[0].GetDistricts=function(...)scans=scans+1;return get(...)end
                    local batch=SPCRuntimeWork.New(P,shared)
                    local function check(potential,limit)
                     local level=math.min(potential,limit)
                     local function checkFacts(f)
                      assert(f.specialization==kind and f.potential==potential)
                      assert(f.activeStatus=='KNOWN' and f.active==level and not f.investmentPending)
                      local q=SPCFactUse.Qualification(f,'COMMERCE',3)
                      if kind=='COMMERCE' and level>=3 then
                       assert(q.status=='CONFIRMED' and q.value==level)
                      else
                       assert(q.status=='NOT_APPLICABLE' and q.value==nil)
                       assert(q.reason==(kind=='COMMERCE' and 'ACTIVE_REQUIRED' or 'IDENTITY_REQUIRED'))
                      end
                     end
                     checkFacts(ef.Read(0,c))
                     checkFacts(batch.Facts(0,c))
                     local before=scans
                     local support=SPCSpecialistSupport.Anchor(P,shared,0,c,batch)
                     if level==0 then assert(not support and scans==before)
                     else assert(support==kind)end
                     local eligible=kind=='RESEARCH' and level>=3
                     assert(current.Inspect(P,shared,0,c,function(f)
                      assert(f.identity==kind and f.active==level and f.potential==potential)
                      assert((SPCResearchApplyModel.Plan(f).status=='NEEDS_DEPTH')==eligible)
                      assert((SPCResearchCrossModel.Plan(f,{}).status=='READY')==eligible)
                      return true
                     end))
                    end
                    local function both(potential)
                     check(potential,capacity)
                     ef.WithPhase('LEVELS',function()check(potential,capacity)end)
                    end
                    if kind=='NONE' then both(0);return end
                    T.complete(c,district)
                    for _,d in Players[0]:GetDistricts():Members()do d.IsPillaged=function()return false end end
                    for potential=1,4 do
                     if potential>1 then T.invest(c,8100+potential)end
                     both(potential)
                    end
                    if capacity>0 then
                     ef.WithPhase('WITHDRAW',function()
                      assert(batch.Facts(0,c).active==capacity)
                      allocate(0);check(4,0)
                      allocate(capacity);check(4,capacity)
                     end)
                    end
                    """, kind, district, capacity)

    def test_invalid_capacity_stops_before_projection(self):
        for value in (-1, 2.5, 5, '4', float('nan'), None):
            with self.subTest(value=value):
                runtime().execute(READERS + """
                local invalid=...
                T.complete(c,'DISTRICT_CAMPUS')
                pool.Set(0,{[c:GetID()]=4});turn(1)
                assert(ef.Read(0,c).active==1)
                local get=Game.GetProperty
                Game.GetProperty=function(self,key)
                 local v=get(self,key)
                 if key==SPCManagementCapacity.KEY..'0' then
                  v.cities[tostring(c:GetID())].effective=invalid
                 end
                 return v
                end
                local calls=0
                local function project()calls=calls+1 end
                local function rejected(fn,...)
                 local ok,why=pcall(fn,...)
                 assert(not ok and tostring(why):find('CAPACITY_ENTRY_INVALID',1,true),tostring(why))
                end
                local batch=SPCRuntimeWork.New(P,shared)
                rejected(ef.Read,0,c)
                rejected(ef.Inspect,0,c,project)
                rejected(current.Inspect,P,shared,0,c,project)
                rejected(SPCSpecialistSupport.Inspect,P,shared,0,c,batch,project)
                local report=current.Read(P,shared,0,c)
                assert(report.validity=='UNKNOWN' and report.reason:find('CAPACITY_ENTRY_INVALID') and not report.active)
                assert(calls==0)
                Game.GetProperty=get
                assert(batch.Facts(0,c).active==1)
                """, value)

    def test_unregistered_city_stops_before_qualification(self):
        qualification_runtime().execute(READERS + """
        local city=T.fresh(2)
        local calls=0
        local function qualify(f)
         calls=calls+1
         return SPCFactUse.Qualification(f,'COMMERCE',3)
        end
        local ok,why=pcall(ef.Inspect,0,city,qualify)
        assert(not ok and tostring(why):find('FOUNDATION_EVIDENCE_PENDING',1,true))
        assert(calls==0)
        T.register(city)
        local q=ef.Inspect(0,city,qualify)
        assert(calls==1 and q.status=='NOT_APPLICABLE' and q.reason=='IDENTITY_REQUIRED')
        """)

    def test_commerce_qualification_waits_for_committed_investment(self):
        # Observe the actual writes. This does not assume an intervening player action.
        qualification_runtime().execute(READERS + """
        T.complete(c,'DISTRICT_COMMERCIAL_HUB')
        pool.Set(0,{[c:GetID()]=4});turn(4)
        T.invest(c,8800);T.invest(c,8801)
        local function check(level,pending)
         local f=ef.Read(0,c)
         assert(f.activeStatus=='KNOWN' and f.active==level and f.potential==level)
         assert(f.investmentPending==pending)
         local q=SPCFactUse.Qualification(f,'COMMERCE',3)
         if pending then
          assert(q.status=='UNKNOWN' and q.reason=='ACTIVE_UNAVAILABLE' and q.value==nil)
         else
          assert(q.status=='CONFIRMED' and q.value==level)
         end
        end
        check(3,false)
        local store=shared.CityProgressionStore
        local write=store.WriteInvestment
        local stages={}
        store.WriteInvestment=function(pid,city,old,value)
         local result=write(pid,city,old,value)
         local stage=value.pending and value.pending.stage or 'COMMITTED'
         stages[#stages+1]=stage
         check(stage=='COMMITTED' and 4 or 3,stage~='COMMITTED')
         return result
        end
        T.invest(c,8802)
        assert(table.concat(stages,',')=='INTENT,CONSUMED_CONFIRMED,COMMITTED')
        check(4,false)
        """)

    def test_restructuring_keeps_potential_without_current_identity(self):
        for level in (2, 3, 4):
            for returned in (False, True):
                with self.subTest(level=level, returned=returned):
                    restructuring(level).execute(READERS + """
                    local returned=...
                    local before=ef.Read(0,c)
                    bind(returned)
                    local batch=SPCRuntimeWork.New(P,shared)
                    local f=batch.Facts(0,c)
                    assert(f.progression=='REALLOCATING' and f.specialization=='NONE' and not f.first)
                    assert(f.potential==before.potential-1 and f.active==0 and f.activeStatus=='KNOWN')
                    assert(not SPCSpecialistSupport.Anchor(P,shared,0,c,batch))
                    configure()
                    local after=batch.Facts(0,c)
                    assert(after.specialization=='CULTURE' and after.potential==f.potential)
                    assert(after.active==(returned and 0 or f.potential))
                    """, returned)
