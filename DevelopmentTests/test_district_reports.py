"""8A. A report can observe a city. It cannot publish or retry production D."""
import unittest

from refactor_fixtures import depth_context
from refactor_harness import legacy_source_observation
from test_current_cold_effects import projections
from test_network_research_receipts import session
import test_refactor_s5d4c5 as culture
from test_shared_d_fact_read import writer_fixture


def district(n=9):
    vm = depth_context(n)
    vm.load("FactChanges")
    vm.execute("""
    fc=SPCFactChanges.New(shared);d=shared.DistrictCompleteness
    function value(s)return s.value.domains.DISTRICT_CAMPUS.value end
    function summary(id)return d.ReadSummary(0,cities[id],cities[id].token)end
    function warm(n)for i=1,n do sample(i)end;resetCounts()end
    """)
    return vm


class Separation(unittest.TestCase):
    def test_cold_report_does_not_admit_or_certify_business_value(self):
        district().execute("""
        local r=sample(1,true)
        assert(r.revision==nil and value(r)==1 and r.value.excluded)
        assert(not counts.dc_publish and fc.sequence==0 and d.BusinessCacheSize()==0)
        local a=summary(1);assert(value(a)==1 and not a.value.excluded)
        assert(counts.dc_capture==1)
        cities[1].present[2]=true
        local b=sample(1)
        assert(b.revision==1 and value(b)==2 and counts.dc_capture==2 and counts.dc_publish==1)
        assert(value(sample(1,true))==2 and d.BusinessCacheSize()==1 and counts.dc_capture==2)
        """)

    def test_eviction_and_missing_notification_do_not_publish(self):
        for n in (8, 9, 32):
            with self.subTest(cities=n):
                district(n).execute("""
                local n=...
                warm(n)
                local old=sample(1)
                cities[1].present[2]=true -- deliberately omit a native notice
                assert(value(summary(1))==1 and not counts.dc_capture)
                local r=sample(1,true)
                assert(value(r)==(n==8 and 1 or 2))
                if n==8 then assert(r.revision==old.revision)
                else assert(r.revision==nil and counts.dc_capture==1)end
                assert(value(sample(1))==1 and sample(1).revision==old.revision)
                assert(not counts.dc_publish and fc.sequence==0 and d.CacheSize()==8)
                d.MarkDirty(0,1)
                assert(value(sample(1,true))==2 and not counts.dc_publish and fc.sequence==1)
                local fresh=sample(1)
                assert(value(fresh)==2 and fresh.revision==n+1 and counts.dc_publish==1)
                assert(sample(1,true).revision==fresh.revision)
                """, n)

    def test_business_failure_cannot_be_cleared_or_caused_by_report(self):
        district().execute("""
        warm(9)
        local get=cities[1].GetBuildings
        cities[1].GetBuildings=function()error('DETAIL_ONLY')end
        local r=sample(1,true)
        assert(r.error:find('DETAIL_ONLY') and not r.value)
        assert(sample(1).availability=='READY' and value(summary(1))==1)
        d.MarkDirty(0,1)
        local held=sample(1)
        assert(held.availability=='TEMPORARILY_UNAVAILABLE' and value(held)==1)
        cities[1].GetBuildings=get
        local before=counts.dc_capture
        for i=1,100 do
         assert(sample(1,true).error==held.error and sample(1).error==held.error)
        end
        assert(counts.dc_capture==before and not counts.dc_publish)
        d.MarkDirty(0,1)
        assert(sample(1).availability=='READY' and sample(1,true).availability=='READY')
        """)

    def test_report_cannot_replace_business_reference_or_steal_capacity(self):
        district(2049).execute("""
        warm(2048)
        local first=sample(1)
        cities[1].token='REPORT_ONLY'
        assert(sample(1,true).revision==nil)
        cities[1].token=first.reference.token
        assert(sample(2049,true).revision==nil)
        assert(d.BusinessCacheSize()==2048 and d.CacheSize()==8 and not counts.dc_publish)
        resetCounts()
        for i=1,2048 do assert(sample(i).availability=='READY')end
        assert(not counts.dc_capture and not counts.dc_publish)
        """)

    def test_new_turn_does_not_consume_business_obligation(self):
        district().execute("""
        warm(2);cities[1].present[2]=true
        local nextTurn=Game.GetCurrentGameTurn()+1
        Game.GetCurrentGameTurn=function()return nextTurn end
        local r=sample(1,true)
        assert(value(r)==2 and r.revision==nil and not counts.dc_publish)
        local b=sample(1)
        assert(value(b)==2 and b.revision==3 and counts.dc_capture==2)
        assert(counts.dc_publish==1 and fc.sequence==0)
        """)

    def test_reentrant_consumer_can_use_warm_or_publish_first_value(self):
        for warm in (False, True):
            with self.subTest(warm=warm):
                district().execute("""
                local warmBefore=...
                if warmBefore then warm(9)end
                local get=cities[1].GetBuildings;local once=true;local nested
                cities[1].GetBuildings=function()
                 if once then once=false;nested=sample(1)end
                 return get()
                end
                local r=sample(1,true)
                assert(nested.availability=='READY' and value(nested)==1)
                if warmBefore then
                 assert(r.revision==nested.revision and not counts.dc_publish)
                else
                 assert(r.error=='DC_CHANGED_DURING_CAPTURE' and counts.dc_publish==1)
                end
                assert(sample(1,true).revision==nested.revision and fc.sequence==0)
                """, warm)

    def test_change_during_report_does_not_lose_dirty_or_reset(self):
        for action in ("d.MarkDirty(0,1)", "Events.LoadScreenClose.Fire()"):
            with self.subTest(action=action):
                district().execute("""
                warm(9)
                local get=cities[1].GetBuildings
                cities[1].GetBuildings=function()
                 cities[1].GetBuildings=get
                 """ + action + """
                 return get()
                end
                local r=sample(1,true)
                assert(r.error=='DC_CHANGED_DURING_CAPTURE' and not counts.dc_publish)
                cities[1].present[2]=true
                assert(value(sample(1))==2 and counts.dc_publish==1 and counts.dc_capture==2)
                """)

    def test_queue_failure_is_local_to_the_breakdown(self):
        district().execute("""
        cities[1].GetBuildQueue=function()error('QUEUE_NOT_READABLE')end
        local b=sample(1)
        assert(b.availability=='READY' and value(b)==1)
        local r=sample(1,true)
        assert(r.availability=='TEMPORARILY_UNAVAILABLE' and r.error:find('QUEUE_NOT_READABLE'))
        assert(not r.value and value(summary(1))==1 and sample(1).availability=='READY')
        assert(counts.dc_capture==1 and counts.dc_publish==1)
        """)

    def test_write_barrier_and_changed_generation_protect_both_layers(self):
        district().execute("""
        local version,writing=1,false
        shared.EffectiveFacts={DistrictWriteVersion=function()return version,version,writing end}
        warm(9)
        writing=true
        assert(sample(1,true).error=='DC_WRITE_IN_PROGRESS' and not counts.dc_capture)
        writing=false
        local get=cities[1].GetBuildings
        cities[1].GetBuildings=function()
         cities[1].GetBuildings=get;version=version+1;return get()
        end
        assert(sample(1,true).error=='DC_WRITE_DURING_CAPTURE' and not counts.dc_publish)
        cities[1].present[2]=true
        assert(value(sample(1))==2 and counts.dc_publish==1)
        """)


class ReportReaders(unittest.TestCase):
    def test_research_summary_and_detail_share_one_report_without_business_refresh(self):
        with legacy_source_observation():
            lua = writer_fixture(False)
        lua.execute("""
        local apply,infra=shared.ResearchApply,shared.ResearchInfrastructure
        apply.Audit();infra.Audit()
        svc.MarkDirty(0,c:GetID())
        local cap=counters.dc_capture;local pub=counters.dc_publish;local before=writes
        local read=svc.ReadFacts
        svc.ReadFacts=function()error('BUSINESS_READ_IN_REPORT')end
        assert(infra.Describe(0,c,false):find('D=3',1,true))
        assert(infra.Describe(0,c,true):find('Tier'))
        assert(apply.Describe(0,c,true):find('Tier'))
        assert(counters.dc_capture==cap+1 and counters.dc_publish==pub and writes==before)
        svc.ReadFacts=read;assert(read(0,c,c.token).availability=='READY')
        assert(counters.dc_capture==cap+2)
        """)

    def test_exchange_report_uses_report_reader_for_source_and_receiver(self):
        session().execute("""
        local dc=shared.DistrictCompleteness
        local fixture=dc.ReadFacts -- this fixture supplies a known Campus D of four
        local seen={}
        dc.ReadSummary=function(pid,c,token)
         seen[c:GetID()]=true;return fixture(pid,c,token)
        end
        dc.ReadFacts=function()error('BUSINESS_READ_IN_REPORT')end
        local text=shared.ResearchExchange.Describe(0,cities[1])
        assert(text:find('学院D合计 4',1,true) and seen[1] and seen[2])
        """)

    def test_aesthetic_short_and_long_report_do_not_use_business_reader(self):
        with projections(culture.CultureProjection) as case:
            case.fixture().execute("""
            local before=writes;local calls=0
            local dc=shared.DistrictCompleteness
            local full,summary=dc.Read,dc.ReadSummary
            dc.ReadSummary=function(...)calls=calls+1;return summary(...)end
            dc.Read=function(...)calls=calls+1;return full(...)end
            dc.ReadFacts=function()error('BUSINESS_READ_IN_REPORT')end
            assert(data.Describe(0,a,false):find('ACTIVE 4',1,true) and calls==1)
            assert(data.Describe(0,a,true):find('ACTIVE 4',1,true))
            assert(calls==2 and writes==before)
            """)
