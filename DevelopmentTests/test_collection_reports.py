"""8B. Exercise the actual request route, source index, reporters and projections."""
import unittest
from unittest.mock import patch

from refactor_harness import TrackedLua51, legacy_source_observation
from test_culture_meaning_probe import bind_actual_request
from test_current_cold_effects import projections
import test_p0_k as slots
import test_refactor_s5d4c5 as culture


def fixture():
    with legacy_source_observation(), patch.object(slots, "LuaRuntime", TrackedLua51):
        fx = slots.Fixture()
        bind_actual_request(fx.lua)
        fx.check("""
        f=shared.GreatWorkFacts
        fail=true;calls=0
        f.RegisterConsumer('Held',function(pid,ids)
         calls=calls+1;if fail then error('STILL_WAITING')end
        end)
        assert(receive(1,sampleRows()))
        local input,revision,epoch=f.inputRevision,f.revision,f.epoch
        function unchanged()
         assert(f.state=='VERIFIED' and f.ack==1 and f.acceptedSeq==1)
         assert(f.inputRevision==input and f.revision==revision and f.epoch==epoch)
         assert(not f.dirtyScope.all and not next(f.dirtyScope.cities))
         assert(f.ConsumerStatus('Held').pending==3 and calls==1)
         assert(not shared.ErrorLog.entries[2] and carrierWrites==0 and propertyWrites==0)
        end
        function details()
         meaningRequest(0,{Token='report',CityID=7,Action='GREAT_WORK_FACTS_DETAIL'})
         assert(shared.LastToken=='report')
         return shared.Snapshot
        end
        """)
    return fx


class Inventory(unittest.TestCase):
    def test_current_and_peer_reference_loss_cannot_prune_production_tickets(self):
        for target in ("a", "b"):
            with self.subTest(target=target):
                fx = fixture()
                fx.lua.globals().target = fx.lua.globals()[target]
                fx.check("""
                local token=target.properties.SPC_DEV_BINDING_B013_TOKEN
                target.properties.SPC_DEV_BINDING_B013_TOKEN='OTHER'
                local status=details()
                if target==a then assert(status:find('尚未确认本城馆藏'))
                else assert(status:find('国内来源尚未完全确认'))end
                unchanged()
                assert(not f.Read(0,target.id))
                local domestic=f.Domestic(0)
                assert(domestic.availability=='UNKNOWN')
                for _,sources in pairs(domestic.eras)do assert(not sources[target.id])end
                unchanged()
                target.properties.SPC_DEV_BINDING_B013_TOKEN=token
                assert(f.Summary(0,target.id).availability=='KNOWN')
                fail=false;assert(receive(2,sampleRows()))
                assert(calls==2 and f.ConsumerStatus('Held').pending==0)
                """)

    def test_unreadable_reference_is_local_unknown_and_keeps_original_ack(self):
        fx = fixture()
        fx.check("""
        a.failOwner=true
        local old=f.Read(0,7)
        assert(old.availability=='UNKNOWN' and old.count==3)
        old.count=444
        assert(details():find('待复核') and f.Domestic(0).availability=='UNKNOWN')
        unchanged()
        a.failOwner=false
        assert(f.Read(0,7).count==3 and f.Summary(0,7).availability=='KNOWN')
        unchanged()
        """)

    def test_consumer_and_lifecycle_still_own_confirmed_loss(self):
        fx = fixture()
        fx.check("""
        local input,revision=f.inputRevision,f.revision
        b.owner=12
        assert(not f.Summary(0,8))
        assert(f.inputRevision==input+1 and f.revision==revision+1)
        assert(f.dirtyScope.cities[8] and f.ConsumerStatus('Held').pending==2)
        a.failOwner=true
        assert(f.Summary(0,7).availability=='UNKNOWN' and f.state=='UNKNOWN')
        assert(shared.ErrorLog.entries[2].text:find('TEMPORARY_OWNER_READ'))
        f.Reset()
        assert(f.ConsumerStatus('Held').pending==0 and f.ack==0 and not f.acceptedSeq)
        """)

    def test_missing_multi_era_source_is_read_once_per_report(self):
        fixture().check("""
        local token=a.properties.SPC_DEV_BINDING_B013_TOKEN
        a.properties.SPC_DEV_BINDING_B013_TOKEN='OTHER'
        local find,reads=collection.FindID,0
        collection.FindID=function(self,cid)
         if cid==7 then reads=reads+1 end
         return find(self,cid)
        end
        local domestic=f.Domestic(0)
        assert(reads==1 and domestic.availability=='UNKNOWN')
        assert(not domestic.eras.ERA_CLASSICAL[7] and not domestic.eras.ERA_RENAISSANCE[7])
        reads=0
        local text=f.Describe(0,8,true,1)
        assert(reads==1 and not text:find('国内来源：A'))
        assert(text:find('ERA_CLASSICAL 国内来源：未确认'))
        unchanged()
        a.properties.SPC_DEV_BINDING_B013_TOKEN=token
        reads=0
        assert(f.Describe(0,8,true,1):find('ERA_CLASSICAL 国内来源：A 2件'))
        assert(reads==1)
        unchanged()
        """)

    def test_only_complete_inventory_can_label_an_earlier_empty_era_absent(self):
        fixture().check("""
        local function detail()return f.Describe(0,8,true,1)end
        assert(detail():find('ERA_ANCIENT 国内来源：无'))
        a.failOwner=true
        local text=detail()
        assert(text:find('国内来源尚未完全确认'))
        assert(text:find('ERA_ANCIENT 国内来源：未确认') and not text:find('国内来源：无'))
        assert(text:find('ERA_INDUSTRIAL 国内来源：B 1件'))
        unchanged()
        a.failOwner=false
        assert(detail():find('ERA_ANCIENT 国内来源：无'))
        unchanged()
        """)

    def test_one_reference_observation_per_city_in_multi_era_reports(self):
        fixture().check("""
        local find=collection.FindID
        local calls={}
        collection.FindID=function(self,cid)
         calls[cid]=(calls[cid]or 0)+1
         return find(self,cid)
        end
        assert(details():find('合格 3'))
        assert(calls[7]==1 and calls[8]==1 and not calls[9])
        calls={}
        local domestic=f.Domestic(0)
        assert(domestic.availability=='VERIFIED' and calls[7]==1 and calls[8]==1)
        unchanged()
        """)


class Aesthetic(unittest.TestCase):
    def test_both_reports_cannot_withdraw_and_next_real_update_still_applies(self):
        for detail in (True, False):
            with self.subTest(detail=detail), projections(culture.CultureProjection) as case:
                vm = case.fixture(real=True)
                vm.execute("""
                sample(1,1,1)
                local f=shared.GreatWorkFacts
                local input,revision,token,before=f.inputRevision,f.revision,a.token,writes
                local calls=0;local read=f.Read
                f.Read=function(...)calls=calls+1;return read(...)end
                a.token='OTHER'
                assert(data.Describe(0,a,...):find('待复核'))
                assert(f.inputRevision==input and f.revision==revision and f.state=='VERIFIED')
                assert(writes==before and total(a)>0 and calls==1)
                a.token=token
                assert(data.Describe(0,a,...):find('ACTIVE 4',1,true) and calls==2)
                assert(writes==before and f.Summary(0,1).count==1)
                sample(2,0,1)
                assert(total(a)==0 and total(b)>0)
                """, detail)
