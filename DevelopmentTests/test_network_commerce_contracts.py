"""6B.3. Real captures and writers. City facts, routes and native reads are doubles."""
import unittest

from test_network_research_receipts import session
from test_refactor_s4b import warm_commerce


LOG = """
local function entry(label,detail)
 for _,e in ipairs(shared.ErrorLog and shared.ErrorLog.entries or {})do
  if e.label==label and e.text:find(detail,1,true)then return e end
 end
 error('missing cause for '..label)
end
"""


class NetworkReads(unittest.TestCase):
    def test_guidance_keeps_the_three_building_errors_at_a_confirmed_level(self):
        from test_b557_research_network import CAMPUS

        lua = session()
        lua.execute(CAMPUS + "G=SPCResearchChairModel")
        for level, total in enumerate((0, 1, 3, 6, 10)):
            self.assertEqual(lua.eval(f"G.Plan({level},facts(full),targets).total"), total)
        for facts, cause in (
            ("facts({b('LIB',nil)})", "CHAIR_TIER_OR_LOCATION_UNKNOWN"),
            ("facts({b('NEW',1)})", "CHAIR_TARGET_UNSUPPORTED"),
            ("{validity='UNKNOWN'}", "CHAIR_BUILDINGS_UNKNOWN"),
        ):
            with self.subTest(facts=facts), self.assertRaisesRegex(Exception, cause):
                lua.execute(f"G.Plan(2,{facts},targets)")

    def test_first_and_base_errors_survive_reconfirmation(self):
        session().execute(LOG + """
        local store=shared.CityProgressionStore
        local facts,base=shared.EffectiveFacts.Read,store.Base
        dirty()
        shared.EffectiveFacts.Read=function(pid,c)
         if c.id==3 then error('capacity unavailable at slot 9',0)end
         return facts(pid,c)
        end
        store.Base=function(pid,c)
         if c.id==3 then error('base unavailable at row 13',0)end
         return base(pid,c)
        end
        publishRoutes()
        local sample=net.Input(0).provenance[3]
        assert(sample.status=='RETAINED' and sample.readError=='READ_ERROR')
        assert(not net.TransactionCurrent(0))
        shared.EffectiveFacts.Read=facts;store.Base=base
        confirm()
        assert(net.Input(0).provenance[3].status=='CONFIRMED')
        local first=entry('NetworkInput:Facts:0:3','capacity unavailable at slot 9')
        local second=entry('NetworkInput:Base:0:3','base unavailable at row 13')
        assert(first.seq<second.seq)
        """)

    def test_foundation_is_not_the_committed_investment_level(self):
        session().execute("""
        local store=shared.CityProgressionStore
        local original=store.Base
        store.Base=function(pid,c)
         local f=original(pid,c)
         if c.id==1 then f.potential=1 end
         return f
        end
        dirty();cities[1].fail=true;publishRoutes()
        local f=net.players[0].input.cities[1]
        assert(f.provenance=='RETAINED' and f.active==4 and f.potential==4)
        assert(not net.TransactionCurrent(0))
        cities[1].fail=false;confirm()
        assert(net.Input(0).provenance[1].status=='CONFIRMED')
        """)

    def test_changed_store_token_cannot_inherit_a_retained_level(self):
        session().execute("""
        local store=shared.CityProgressionStore
        local original=store.Base
        store.Base=function(pid,c)
         local f=original(pid,c)
         if c.id==1 then f.token='NEXT_HOLDER';f.potential=1 end
         return f
        end
        dirty();cities[1].fail=true;publishRoutes()
        local f=net.players[0].input.cities[1]
        assert(f.token=='NEXT_HOLDER' and f.provenance=='UNKNOWN')
        assert(f.active==0 and f.potential==1 and not net.TransactionCurrent(0))
        local batch=net.CurrentResearchBatch(0)
        assert(batch.levelUnknown[1] and batch.rolesPending[1])
        """)


class CommerceReads(unittest.TestCase):
    def test_unreadable_qualification_precedes_reputation_leaf_policy(self):
        warm_commerce().execute(LOG + """
        local city=cities[2]
        local store,model,facts=shared.CityProgressionStore,SPCCommerceModel,shared.EffectiveFacts
        local state,use,inspect=store.CommerceState,model.ReputationUse,facts.Inspect
        local calls=0
        store.CommerceState=function(pid,c)
         local row=state(pid,c)
         if c==city then
          row.reputationInput={status='SEVERE_LEAF',reason='COMMERCE_REPUTATION_INVALID'}
         end
         return row
        end
        model.ReputationUse=function(input,f)
         calls=calls+1
         return use(input,f)
        end
        city.potential=4;city.active=4
        com.Refresh(0,2)
        assert(calls==1 and view(2).reputationUse.status=='POLICY_ZERO')
        local installed=ownedGold(city)
        assert(installed==15)
        facts.Inspect=function(pid,c,project)
         if c==city then error('capacity read failed at slot 13',0)end
         return inspect(pid,c,project)
        end
        com.Refresh(0,2)
        local held=view(2)
        assert(held.stage=='HELD' and not held.canConfigure and not com.TransactionCurrent(0,2))
        assert(calls==1 and ownedGold(city)==installed)
        entry('Commerce','capacity read failed at slot 13')
        facts.Inspect=inspect
        com.Refresh(0,2)
        assert(calls==2 and view(2).reputationUse.status=='POLICY_ZERO')
        assert(view(2).stage=='READY' and com.TransactionCurrent(0,2))
        assert(ownedGold(city)==installed)
        """)

    def test_source_errors_hold_the_sample_and_keep_the_original_cause(self):
        for stage in ('Identity', 'Yield'):
            with self.subTest(stage=stage):
                warm_commerce().execute(LOG + """
                local stage=...
                local source=cities[1];local store=shared.CityProgressionStore
                local base,yield=store.Base,source.GetYield
                local calls=0
                local reason='source '..stage..' failed at row 21'
                local function fail()calls=calls+1;error(reason,0)end
                if stage=='Identity'then
                 store.Base=function(pid,c)if c==source then fail()end;return base(pid,c)end
                else source.GetYield=fail end
                com.SourceChanged(0,1)
                assert(view(2).sourceProvenance.DISTRICT_CAMPUS[1].status=='RETAINED')
                assert(ownedGold(cities[2])==15 and not com.TransactionCurrent(0,2))
                assert(net.TransactionCurrent(0))
                for i=1,5 do fixturePublication()end
                assert(calls==1)
                store.Base=base;source.GetYield=yield;com.SourceChanged(0,1)
                assert(ownedGold(cities[2])==15 and com.TransactionCurrent(0,2))
                assert(entry('Commerce:'..stage..':0:2:1:DISTRICT_CAMPUS',reason).count==1)
                """, stage)

    def test_pending_without_read_failure_is_quiet_and_respects_confirmed_loss(self):
        warm_commerce().execute(LOG + """
        local before=shared.ErrorLog and shared.ErrorLog.seq or 0
        assert(before==0 and shared.FactChanges.retained==0)
        fixtureDrain=true;Events.TradeRouteActivityChanged.Fire(0)
        fixtureDrain=false;fixturePublication()
        com.SourceChanged(0,1)
        assert(view(2).stage=='RETAINED' and ownedGold(cities[2])==15)
        assert((shared.ErrorLog and shared.ErrorLog.seq or 0)==before)
        assert(shared.FactChanges.retained==0)
        local base=shared.CityProgressionStore.Base
        shared.CityProgressionStore.Base=function(pid,c)
         if c.id==1 then error('unavailable during pending topology',0)end
         return base(pid,c)
        end
        com.SourceChanged(0,1)
        assert(ownedGold(cities[2])==15)
        entry('Commerce:Identity:0:2:1:DISTRICT_CAMPUS','unavailable during pending topology')
        shared.CityProgressionStore.Base=base
        cities[1].kind='NONE';com.SourceChanged(0,1)
        assert(ownedGold(cities[2])==6 and not com.TransactionCurrent(0,2))
        cities[1].kind='RESEARCH';com.SourceChanged(0,1)
        assert(ownedGold(cities[2])==6)
        send(routeRows,3)
        assert(ownedGold(cities[2])==15 and com.TransactionCurrent(0,2))
        """)
