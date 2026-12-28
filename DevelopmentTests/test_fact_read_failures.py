"""6A and 6B.1. Real readers and scoped delivery, Lua 5.1 with simulated engine data.

Injected exceptions prove the failure boundary, never native incidence. No
optional trace or error-probe callback is needed to retain the original cause.
"""
import unittest
from unittest.mock import patch

from refactor_harness import TrackedLua51, legacy_source_observation
import test_culture_aesthetic as aesthetic
import test_great_work_notifications as collection
import test_shared_d_fact_read as research
from test_network_effect_fact_receipts import composition
from test_pu01_fact_use import fixture as commerce
from test_refactor_s5d4c6 import fixture as tourism
from test_runtime_isolation import full_game, joint


CHECK = """
assert(_VERSION=='Lua 5.1')
local function evidence(shared,label,cause)
 for _,e in ipairs(shared.ErrorLog and shared.ErrorLog.entries or {})do
  if e.label==label and e.text:find(cause,1,true)then return e end
 end
 error('missing '..label..' / '..cause)
end
"""


class Culture(unittest.TestCase):
    def test_three_collection_owners_keep_cause_and_recover_independently(self):
        integration = collection.CultureIntegrationTests
        integration.setUpClass()
        self.addCleanup(integration.tearDownClass)
        with legacy_source_observation(), patch.object(aesthetic, 'LuaRuntime', TrackedLua51):
            vm = integration().runtime()
        vm.execute(CHECK + """
        sample(1,1,1)
        local read=shared.EffectiveFacts.Read
        local prior=total(a)
        shared.EffectiveFacts.Read=function(pid,c)
         if c==a then error('INVESTMENT_PENDING_INVALID',0)end
         return read(pid,c)
        end
        sample(2,0,0)
        local owners={CultureAesthetic='AE_FACT_UNKNOWN',CultureMeaning='ME_FACT_UNKNOWN',
                      CultureInspiration='INSP_FACT_UNKNOWN'}
        local gw=shared.GreatWorkFacts
        for name,code in pairs(owners)do
         -- Only the failed city awaits a fresh delivery. Preserve its original cause.
         local status=gw.ConsumerStatus(name)
         assert(status.pending==1 and status.error:find(code,1,true))
         assert(shared[name].errors['0:1']:find(code,1,true))
         assert(not shared[name].errors['0:2'])
        end
        assert(total(a)==prior and inspiration(a)==3 and meaningCount(a)>0)
        assert(total(b)==0 and inspiration(b)==0 and meaningCount(b)==0)
        local otherReads=0
        shared.EffectiveFacts.Read=function(pid,c)
         if c==b then otherReads=otherReads+1 end
         return read(pid,c)
        end
        sample(3,0,0)
        shared.EffectiveFacts.Read=read
        assert(otherReads==0)
        assert(total(a)==0 and inspiration(a)==0 and meaningCount(a)==0)
        for name,code in pairs(owners)do
         assert(gw.ConsumerStatus(name).pending==0 and not shared[name].errors['0:1'])
         evidence(shared,code..':0:1','INVESTMENT_PENDING_INVALID')
        end
        """)

    def test_tourism_failed_read_does_not_spend_history_or_block_peer(self):
        tourism().execute(CHECK + """
        local read=shared.EffectiveFacts.Read
        shared.EffectiveFacts.Read=function(pid,c)
         if c==a then error('TEST_INSIGHT_READ',0)end
         return read(pid,c)
        end
        local before=history()
        b.active=3
        d.Audit({player=0})
        assert(a.present[1] and not b.present[1] and history()==before)
        assert(d.errors['0:1']:find('INSIGHT_FACT_UNKNOWN') and not d.errors['0:2'])
        shared.EffectiveFacts.Read=read;a.active=3
        d.Audit({player=0,city=1})
        assert(not a.present[1] and not d.errors['0:1'] and history()==before)
        evidence(shared,'INSIGHT_FACT_UNKNOWN:0:1','TEST_INSIGHT_READ')
        """)

    def test_network_reuses_failed_source_and_keeps_receiver_duty(self):
        for failed in (1, 4):
            with self.subTest(city=failed):
                composition().execute(CHECK + """
                local failed=...
                complete(4,1);historyFact(4,'INSIGHTS');drain()
                local read=shared.EffectiveFacts.Read;local attempts=0
                shared.EffectiveFacts.Read=function(pid,c)
                 if c:GetID()==failed then attempts=attempts+1;error('TEST_NETWORK_READ',0)end
                 return read(pid,c)
                end
                complete(4,2);historyFact(4,'INSIGHTS');drain()
                local code=failed==4 and 'CN_SOURCE_UNKNOWN' or 'CN_RECEIVER_UNKNOWN'
                assert(cn.errors['0:1']:find(code) and amount(cities[1])==1 and fc.retained==1)
                for i=1,8 do drain()end
                assert(attempts==1 and fc.retained==1 and stdValue(1)==14)
                shared.EffectiveFacts.Read=read
                historyFact(4,'INSIGHTS');drain()
                assert(not cn.errors['0:1'] and amount(cities[1])==2 and fc.retained==0)
                evidence(shared,code..':0:'..failed,'TEST_NETWORK_READ')
                """, failed)

    def test_prior_source_check_keeps_both_causes_and_respects_confirmed_loss(self):
        for mode in ('source', 'receiver', 'both', 'loss'):
            with self.subTest(mode=mode):
                composition().execute(CHECK + """
                local mode=...
                complete(4,1);historyFact(4,'INSIGHTS');drain()
                local receiver,source=cities[1],cities[4]
                assert(amount(receiver)==1 and amount(cities[2])==1)
                local read=shared.EffectiveFacts.Read
                local receiverReads,sourceReads=0,0
                shared.EffectiveFacts.Read=function(pid,c)
                 if c==receiver then
                  receiverReads=receiverReads+1
                  if mode~='source' then error('TEST_RECEIVER_READ',0)end
                 elseif c==source then
                  sourceReads=sourceReads+1
                  if mode=='source' or mode=='both' then error('TEST_PRIOR_SOURCE_READ',0)end
                 end
                 return read(pid,c)
                end
                -- A receiver failure still permits checking a known source for a loss.
                if mode=='loss' then source.active=3 end
                local function notice()
                 fc.Emit({owner=0,cityID=1,kinds={'D'},cause='DISTRICT_FACTS_DIRTY'});drain()
                end
                local writes=created+removed
                notice()
                local due=(mode=='receiver' or mode=='both') and 1 or 0
                assert(fc.retained==due and amount(cities[2])==1)
                assert(amount(receiver)==(mode=='loss' and 0 or 1))
                assert(created+removed==writes+(mode=='loss' and 1 or 0))
                for i=1,8 do drain()end
                assert(receiverReads==1 and sourceReads==1 and fc.retained==due)
                shared.EffectiveFacts.Read=read;source.active=4
                complete(4,2);historyFact(4,'INSIGHTS');drain()
                assert(amount(receiver)==2 and not cn.errors['0:1'] and fc.retained==due)
                notice();assert(fc.retained==0 and amount(receiver)==2)
                if mode~='source' then evidence(shared,'CN_RECEIVER_UNKNOWN:0:1','TEST_RECEIVER_READ')end
                if mode=='source' or mode=='both' then
                 evidence(shared,'CN_SOURCE_UNKNOWN:0:4','TEST_PRIOR_SOURCE_READ')
                end
                """, mode)

    def test_gameplay_keeps_failure_without_observers(self):
        for mode in ('enabled','throw','silent_nil'):
            with self.subTest(mode=mode):
                vm = full_game(joint(mode), mode)
                vm.execute(CHECK + """
                -- Supply the Aesthetic rows omitted from the compact gameplay catalogue.
                GameInfo.Modifiers=GameInfo.Modifiers or {}
                for bit=0,SPCCultureAesthetic.Bits-1 do
                 GameInfo.Modifiers['SPC_CULTURE_AESTHETIC_'..bit]={ModifierType='MODIFIER_CITY_DISTRICTS_ADJUST_TOURISM_CHANGE'}
                end
                Events.LoadScreenClose.Fire();publish()
                local ae=services.CultureAesthetic
                local c={GetID=function()return 7 end,GetOwner=function()return 0 end,
                 GetX=function()return 7 end,GetY=function()return 2 end,GetProperty=function()return nil end,
                 GetDistricts=function()return {GetNumDistricts=function()return 0 end}end,
                 GetBuildings=function()return {HasBuilding=function()return false end}end}
                Players[0]:GetCities().FindID=function(_,id)if id==7 then return c end end
                local scope={player=0,city=7}
                local reads=0
                services.EffectiveFacts.Read=function(pid,city)
                 assert(pid==0 and city==c);reads=reads+1
                 if reads==1 then error('TEST_GAMEPLAY_READ',0)end
                 return {specialization='NONE',potential=0,active=0,activeStatus='KNOWN',token='T'}
                end
                assert(not ae.AcceptFact(scope) and ae.errors['0:7']:find('AE_FACT_UNKNOWN') and reads==1)
                assert(ae.AcceptFact(scope) and not ae.errors['0:7'] and reads==2 and ae.changes==0)
                assert(evidence(services,'AE_FACT_UNKNOWN:0:7','TEST_GAMEPLAY_READ').count==1)
                """)


class Workers(unittest.TestCase):
    def infrastructure(self):
        with legacy_source_observation(), patch.object(research, 'LuaRuntime', TrackedLua51):
            return research.writer_fixture(False)

    def test_infrastructure_checks_eligibility_before_depth_and_workers(self):
        self.infrastructure().execute("""
        local ri=shared.ResearchInfrastructure
        local depth,plot=shared.DistrictCompleteness.ReadFacts,Map.GetPlotByIndex
        local depths,plots=0,0
        shared.DistrictCompleteness.ReadFacts=function(...)depths=depths+1;return depth(...)end
        Map.GetPlotByIndex=function(...)plots=plots+1;return plot(...)end
        local function check(kind,level,expected)
         c.identity=kind;c.active=level;depths=0;plots=0
         ri.Audit({player=0,city=1})
         assert(coeff(c)==expected and not ri.errors[0][1])
         local reads=expected==0 and 0 or 1
         assert(depths==reads and plots==reads)
        end
        check('RESEARCH',4,7);check('RESEARCH',3,0);check('RESEARCH',0,0)
        check('RESEARCH',4,7);check('CULTURE',4,0);check('RESEARCH',4,7)
        """)

    def test_shadow_distinguishes_native_failure_from_a_broken_reader(self):
        self.infrastructure().execute(CHECK + """
        local m=SPCResearchInfrastructureShadow
        local f={validity='VERIFIED',identity='RESEARCH',active=4}
        local district={domain='DISTRICT_CAMPUS',id=1,type='DISTRICT_CAMPUS',plot=20,complete=true}
        local depth={validity='VERIFIED',availability='READY',value={districts={district}}}
        local reads=0
        Map.GetPlotByIndex=function()reads=reads+1;error('TEST_NATIVE_PLOT',0)end
        local report=m.Plan(m.WithWorkers(f,depth),depth)
        assert(report.status=='UNKNOWN_WORKERS' and report.reason=='TEST_NATIVE_PLOT' and reads==1)
        local ok,why=pcall(m.WithWorkers,f,depth,function()error('TEST_INTERNAL_READER',0)end)
        assert(not ok and why=='TEST_INTERNAL_READER' and reads==1)
        assert(not pcall(m.WithWorkers,f,depth,function()return nil end) and reads==1)
        """)

    def test_infrastructure_preserves_reader_and_native_causes(self):
        self.infrastructure().execute(CHECK + """
        local ri=shared.ResearchInfrastructure
        local function visit()ri.Audit({player=0,city=1})end
        visit();assert(coeff(c)==7)
        local start=writes
        local ef=shared.EffectiveFacts;local inspect=ef.Inspect
        ef.Inspect=function(pid,city,project)
         return inspect(pid,city,function(f,workers,anchors)
          return project(f,function()error('TEST_INTERNAL_WORKERS',0)end,anchors)
         end)
        end
        visit();assert(ri.errors[0][1] and writes==start)
        ef.Inspect=inspect
        local plot=Map.GetPlotByIndex
        Map.GetPlotByIndex=function()return {GetWorkerCount=function()error('TEST_NATIVE_WORKERS',0)end}end
        visit();assert(ri.errors[0][1] and coeff(c)==7 and writes==start)
        Map.GetPlotByIndex=plot
        d.workers=0;visit();assert(coeff(c)==0 and not ri.errors[0][1])
        d.workers=2;visit();assert(coeff(c)==7 and not ri.errors[0][1])
        evidence(shared,'ResearchInfrastructure:Workers:0:1','TEST_INTERNAL_WORKERS')
        evidence(shared,'ResearchInfrastructure:Workers:0:1','TEST_NATIVE_WORKERS')
        """)

    def test_commerce_internal_anchor_failure_cannot_be_a_native_unknown(self):
        commerce().execute(CHECK + """
        local anchor=SPCFactUse.Anchor
        SPCFactUse.Anchor=function(...)
         local a=anchor(...);a.value.id=-1;return a
        end
        local reads,writes=workerReads,effectWrites
        audit()
        assert(workerReads==reads and effectWrites==writes and gold()==15 and historyWrites==0)
        assert(view().stage=='HELD' and not view().canConfigure and not com.TransactionCurrent(0,c.id))
        assert(view().reason=='COMMERCE_STATE_UNKNOWN')
        SPCFactUse.Anchor=anchor
        workerOverride=true;workerValue=0;audit();assert(gold()==0)
        workerValue=2;audit();assert(gold()==15 and view().canConfigure)
        evidence(shared,'Commerce:Workers:0:'..c.id,'WORKER_ANCHOR_INVALID')
        """)

    def test_commerce_native_unavailability_is_scoped_and_not_zero(self):
        commerce().execute(CHECK + """
        local reads,writes=workerReads,effectWrites
        workerFailure=true;audit()
        assert(workerReads==reads+1 and effectWrites==writes and gold()==15)
        assert(view().stage=='HELD' and view().reason=='COMMERCE_WORKERS_UNKNOWN')
        assert(view().factStatus.workers=='UNKNOWN' and not view().canConfigure)
        workerFailure=false;workerOverride=true;workerValue=nil;audit()
        assert(workerReads==reads+2 and effectWrites==writes and gold()==15)
        workerValue=0;audit();assert(gold()==0 and view().factStatus.workers=='CONFIRMED')
        workerValue=2;audit();assert(gold()==15 and view().stage=='READY' and historyWrites==0)
        evidence(shared,'Commerce:Workers:0:'..c.id,'NATIVE_WORKER_UNAVAILABLE')
        """)
