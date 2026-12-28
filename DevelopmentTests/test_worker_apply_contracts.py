"""6C/D. Real EffectiveFacts, D and yield writers with controlled native inputs."""
import unittest

from refactor_harness import legacy_source_observation
from test_refactor_s6b import real_writers, workers


class WorkerReads(unittest.TestCase):
    def test_invalid_counts_fail_at_the_read_in_both_modes(self):
        for mode in ('direct', 'shared', 'writing'):
            with self.subTest(mode=mode):
                runtime = workers()
                runtime.execute("""
                local mode=...
                local function check()
                 for _,value in ipairs({-1,0/0,math.huge,1.5,'1',false})do
                  amount=value
                  local ok,why=pcall(inspect)
                  assert(not ok and tostring(why):find('WORKER_COUNT_INVALID'))
                 end
                 amount=nil
                 local ok,why=pcall(inspect)
                 assert(not ok and tostring(why):find('WORKER_COUNT_INVALID'))
                 amount=0
                 assert(inspect()==0 and inspect()==0)
                 assert(workerReads==(mode=='shared' and 8 or 9))
                end
                if mode=='direct' then check()
                else f.WithPhase('COUNT',function()
                 local t=mode=='writing' and f.BeginWrite()
                 check()
                 if t then f.EndWrite(t)end
                end)end
                """, mode)

    def test_unavailable_stamp_and_absent_store_api_are_distinct(self):
        workers().execute("""
        local store=shared.CityProgressionStore
        store.FactStamp=function()return nil end
        f.WithPhase('UNAVAILABLE',function()
         assert(inspect()==3)
         amount=0;assert(inspect()==0 and workerReads==2)
         amount=-1;local ok,why=pcall(inspect)
         assert(not ok and why:find('WORKER_COUNT_INVALID') and workerReads==3)
        end)
        store.FactStamp=nil
        local ok,why=pcall(f.WithPhase,'MISSING_API',inspect)
        assert(not ok and tostring(why):find('FactStamp') and workerReads==3)
        """)

    def test_throw_keeps_original_object_and_reads_once(self):
        workers().execute("""
        local marker={}
        local function receive()
         local start=workerReads
         local ok,why=pcall(f.Inspect,0,c,function(_,read)
          return read(anchor,function()workerReads=workerReads+1;error(marker,0)end)
         end)
         assert(not ok and why==marker and workerReads==start+1)
         assert(inspect()==3 and workerReads==start+2)
        end
        receive();f.WithPhase('FAULT',receive)
        """)


def research():
    with legacy_source_observation():
        runtime = real_writers()
    runtime.execute("""
    i=addDistrict(c,20,'DISTRICT_INDUSTRIAL_ZONE')
    setBuildings(i,{'BUILDING_IZ_WATER_MILL'})
    local calc=SPCDistrictCompleteness.Calculate
    function SPCDistrictCompleteness.Calculate(catalog,raw,detail)
     local e,savedTier
     if broken then
      e=catalog.buildings[GameInfo.Buildings[broken].Index]
      savedTier=e.tier;e.tier=nil
     end
     local out=calc(catalog,raw,detail)
     if e then e.tier=savedTier end
     return out
    end
    ap=shared.ResearchApply;ri=shared.ResearchInfrastructure
    function refresh()
     svc.MarkDirty(0,c.id)
     ap.Audit({player=0,city=1});ri.Audit({player=0,city=1})
    end
    function amount()
     local n=0
     for i=0,4 do
      if c.carriers[GameInfo.Buildings['BUILDING_SPC_RESEARCH_APPLY_PRODUCTION_'..i].Index] then n=n+2^i end
     end
     return n
    end
    refresh()
    assert(amount()==1 and not ap.errors[0][1] and not ri.errors[0][1])
    """)
    return runtime


class AppliedResearch(unittest.TestCase):
    def test_campus_depth_is_used_only_by_infrastructure(self):
        research().execute("""
        broken='BUILDING_LIBRARY'
        setBuildings(i,{'BUILDING_IZ_WATER_MILL','BUILDING_WORKSHOP'})
        refresh()
        local v=svc.ReadFacts(0,c,c.token).value.domains
        assert(v.DISTRICT_CAMPUS.depthError and v.DISTRICT_CAMPUS.value==nil)
        assert(v.DISTRICT_INDUSTRIAL_ZONE.value==3)
        assert(ri.errors[0][1]:find('RI_ORDINARY_TIER_UNKNOWN'))
        assert(amount()==3 and not ap.errors[0][1])
        broken=nil;refresh()
        assert(amount()==3 and not ri.errors[0][1] and not ap.errors[0][1])
        """)

    def test_consumed_depth_still_holds_and_campus_loss_wins(self):
        research().execute("""
        broken='BUILDING_WORKSHOP'
        setBuildings(i,{'BUILDING_IZ_WATER_MILL','BUILDING_WORKSHOP'})
        refresh()
        assert(ap.errors[0][1]:find('AP_BUILDING_FACT_UNKNOWN') and amount()==1)
        assert(not ri.errors[0][1])
        d.pillaged=true;refresh()
        assert(amount()==0 and not ap.errors[0][1])
        d.pillaged=false;broken=nil;refresh()
        assert(amount()==3 and not ap.errors[0][1])
        """)
