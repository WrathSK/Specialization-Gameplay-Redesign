"""Startup delivery and proof accounting with real Lua owners, mocked native timing.

These are allowed orderings, not evidence of a particular native interleaving.
"""
import unittest

from refactor_harness import legacy_source_observation
from test_network_research_receipts import CULTURE, session


START = """
shared.GreatWorkFacts={RegisterConsumer=function(name,fn) receiveWorks=fn end,Summary=function(pid,id)
 return {hasConfirmed=true,availability='KNOWN',reference=SPCNetworkInput.Reference(cities[id]),eraCount=0}
end}
include('CultureAesthetic')
SPCCultureAesthetic.Start(P,shared);ca=shared.CultureAesthetic
local info0=P.Info
local old={}
for _,id in ipairs(SPCTombstones.Names('Lv4Culture'))do old[id]=true end
P.Info=function(t,id)
 if t=='Buildings' and (id==SPCCultureAesthetic.Carrier or old[id])then
  return {Index=id,BuildingType=id,PrereqDistrict='DISTRICT_CITY_CENTER',CitizenSlots=0,Housing=0,InternalOnly=1}
 elseif t=='Modifiers' and type(id)=='string' and id:find('SPC_CULTURE_AESTHETIC_')==1 then
  return {ModifierType='MODIFIER_CITY_DISTRICTS_ADJUST_TOURISM_CHANGE'}
 end
 return info0(t,id)
end
shared.Lv3Effects={Audit=function()end,WithdrawCulture=function(c)return true end}
for _,c in pairs(cities)do c.active=0 end; shared.ResearchExchange.ready=true
local census=shared.DistrictCompleteness
include('DistrictCompleteness')
SPCDistrictCompleteness.Start(P,shared)
local dc=shared.DistrictCompleteness
dc.ReadFacts=census.ReadFacts;dc.Read=census.Read
shared.CityProgressionStore.HistoryStartStatus=function()return 'EXISTING' end
chair.ready=false;shared.ResearchExchange.ready=false
function ownerD()dc.MarkDirty(0,nil,'UI_FACTS_DIRTY');shared.NativeFacts.Workers({player=0},'UI_FACTS_DIRTY')end
function cityD(id)dc.MarkDirty(0,id)end
function readyNow()receiveWorks(0,{1},nil)end
"""


def startup(observer='results.FactDelivery'):
    with legacy_source_observation():
        lua = session(cold=True)
        lua.execute(START)
        lua.execute(f"""
fc=SPCFactChanges.New(shared,{observer})
bindings=SPCFactConsumerBindings.New(shared)
fixturePublication()
""")
        return lua


def events(lua, name, phase=None):
    return [row for row in lua.eval("ExposedMembers.SPC_B205TrainingTrace.entries").values()
            if row.stage == 'FACT_DELIVERY' and row.deliveryConsumer == 'Binding_' + name
            and (not phase or row.phase == phase)]


def cold_effect():
    lua = session(CULTURE, cold=True)
    lua.execute("""
fire('LoadScreenClose')
shared.NativeFacts.Capacity(0,{5});drain()
assert(fc.errors.Binding_CultureNetwork and fc.retryReady==0)
""")
    return lua


class StartupDelivery(unittest.TestCase):
    def test_refusals_preserve_per_city_causes_and_first_specific_failure(self):
        lua = startup()
        lua.execute(r"""
shared.ResearchApply.AcceptFact=function(s)
 if s.city==1 then return false end
 if s.city==2 then error("PROGRESSION_HELD\nstack traceback:\n\t/Native.lua:99: in function",0)end
 if s.city==3 then return false,'FACT_OWNER_BUSY'end
 return true
end
shared.ResearchCross=nil
shared.ResearchInfrastructure.AcceptFact=nil
for i=1,4 do cityD(i)end
drain()
assert(bindings.errors.ResearchApply:find('PROGRESSION_HELD'))
assert(bindings.errors.ResearchCross=='FACT_BINDING_TARGET_UNAVAILABLE')
assert(bindings.errors.ResearchInfrastructure=='FACT_BINDING_METHOD_MISSING ResearchInfrastructure')
""")
        rows = events(lua, 'ResearchApply', 'HELD')
        self.assertEqual({r.city: r.reason for r in rows}, {
            '1': 'FACT_BINDING_REFUSED', '2': 'PROGRESSION_HELD', '3': 'FACT_OWNER_BUSY'})
        self.assertFalse(any('Native.lua' in r.line for r in rows))
        self.assertEqual({r.reason for r in events(lua, 'ResearchCross')}, {'FACT_BINDING_TARGET_UNAVAILABLE'})
        self.assertEqual({r.reason for r in events(lua, 'ResearchInfrastructure')}, {'FACT_BINDING_METHOD_MISSING'})

    def test_four_districts_keep_separate_scopes_until_each_owner_finishes(self):
        lua = startup()
        lua.execute("for i=1,4 do cityD(i)end;drain();assert(fc.retained==12 and fc.retryReady==0)")
        for owner in ('ResearchChair', 'CultureAesthetic', 'CultureNetwork'):
            rows = events(lua, owner, 'HELD')
            self.assertEqual({r.city for r in rows}, {'1', '2', '3', '4'})
            self.assertEqual({r.deliveryScope for r in rows}, {'CITY'})
            self.assertEqual({r.deliveryCause for r in rows}, {'DISTRICT_FACTS_DIRTY'})
            self.assertEqual({r.reason for r in rows}, {
                'FACT_OWNER_NOT_READY' if owner == 'CultureAesthetic' else 'NETWORK_REFRESH_PENDING'})
            self.assertEqual(rows[-1].heldCount, '4')
        lua.execute("""
ownerD();confirm()
assert(fc.retained==5 and fc.errors.Binding_CultureAesthetic and not fc.errors.Binding_CultureNetwork)
readyNow();fixturePublication()
assert(fc.retained==0 and fc.retainedScopes==0 and fc.retryReady==0)
""")
        for name in ('ResearchChair', 'CultureNetwork'):
            held, covered = events(lua, name, 'HELD'), events(lua, name, 'COVERED')
            self.assertEqual({r.deliveryTicket for r in held}, {r.deliveryTicket for r in covered})
            self.assertEqual(len({r.relatedTicket for r in covered}), 1)
            self.assertTrue(all(int(r.relatedTicket) > int(r.deliveryTicket) for r in covered))
            self.assertEqual(covered[-1].heldCount, '0')
        self.assertEqual(events(lua, 'CultureAesthetic', 'REGISTERED')[-1].heldCount, '0')
        before = lua.eval('fc.delivered,created,removed,shared.ErrorLog.seq')
        lua.execute('for i=1,100 do fixturePublication()end')
        self.assertEqual(lua.eval('fc.delivered,created,removed,shared.ErrorLog.seq'), before)

    def test_same_scope_supersession_and_owner_wake_are_distinct(self):
        lua = startup()
        lua.execute("""
shared.DistrictCompleteness.MarkDirty(0);drain();assert(fc.retained==3)
ownerD();confirm();assert(fc.retained==1)
readyNow();fixturePublication();assert(fc.retained==0)
""")
        rows = events(lua, 'CultureAesthetic')
        self.assertTrue(all(r.deliveryScope == 'PLAYER' and r.city is None for r in rows))
        first = rows[0]
        self.assertEqual(first.reason, 'FACT_OWNER_NOT_READY')
        replacement, = [r for r in rows if r.phase == 'SUPERSEDED']
        self.assertEqual(replacement.relatedTicket, first.deliveryTicket)
        final = rows[-1]
        self.assertEqual((final.phase, final.deliveryTicket, final.heldCount),
                         ('REGISTERED', replacement.deliveryTicket, '0'))
        self.assertEqual(first.deliveryEpoch, final.deliveryEpoch)

    def test_player_proof_cannot_account_for_global_delivery(self):
        lua = startup()
        lua.execute("""
shared.DistrictCompleteness.MarkDirty(nil);drain()
ownerD();confirm();readyNow();fixturePublication()
assert(fc.retained==2 and fc.errors.Binding_CultureNetwork and fc.errors.Binding_ResearchChair)
shared.DistrictCompleteness.MarkDirty(nil);drain()
assert(fc.retained==0)
""")
        self.assertEqual(events(lua, 'CultureNetwork')[0].deliveryScope, 'GLOBAL')
        self.assertFalse(events(lua, 'CultureNetwork', 'COVERED'))

    def test_no_listener_and_throwing_listener_do_not_change_results(self):
        states = []
        for observer in ('nil', "function()error('OBSERVER_ONLY')end", 'results.FactDelivery'):
            lua = startup(observer)
            lua.execute("""
cityD(1);drain();old=fc.retained
ownerD();confirm();readyNow();fixturePublication()
""")
            states.append(lua.eval('old,fc.retained,fc.retryReady,fc.delivered,created,removed,shared.ErrorLog.seq'))
        self.assertEqual(states[1:], [states[0]] * 2)
        self.assertEqual(states[0][:3], (3, 0, 0))


# Slot 99 is a controlled unknown. It does not identify a native player in B632.
PLAYER_SLOT = """
local function config(civ,leader)
 return {GetCivilizationTypeName=function()return civ end,GetLeaderTypeName=function()return leader end}
end
PlayerConfigurations={[0]=config('CIVILIZATION_SPC_AMERICA','LEADER_SPC_T_ROOSEVELT')}
Players[0].IsHuman=function()return true end
GameConfiguration=GameConfiguration or {}
GameConfiguration.IsAnyMultiplayer=function()return false end
P.IsTestPlayer=SPCP0.IsTestPlayer
assert(P.IsTestPlayer(0))
function slot(known)
 Players[99]={};PlayerConfigurations[99]=known and config('CIVILIZATION_OTHER','LEADER_OTHER') or config()
 local eligible,_,status=P.IsTestPlayer(99)
 assert(not eligible and status==(known and 'INELIGIBLE' or 'UNKNOWN'))
end
"""


class GlobalDelivery(unittest.TestCase):
    def test_first_unavailable_player_and_event_survive_the_real_binding(self):
        lua = startup()
        lua.execute(PLAYER_SLOT + """
ownerD();confirm();readyNow();fixturePublication();assert(fc.retained==0)
slot(false)
local gate=P.IsTestPlayer
checks=0
P.IsTestPlayer=function(id)
 if id==99 then checks=checks+1 end
 return gate(id)
end
fire('BuildingAddedToMap',3,4,127,-1);drain()
assert(checks==4 and fc.retained==4 and fc.retainedScopes==1 and fc.retryReady==0)
for _,name in ipairs({'ResearchChair','ResearchExchange','CultureAesthetic','CultureNetwork'})do
 assert(bindings.errors[name]=='FACT_OWNER_UNAVAILABLE',name)
end
ownerD();confirm();fixturePublication()
assert(fc.retained==4 and fc.retryReady==0)
slot(true);fire('DistrictRemovedFromMap',-1,3,4);drain()
assert(fc.retained==0 and fc.retainedScopes==0 and fc.retryReady==0)
""")
        for name in ('ResearchChair', 'ResearchExchange', 'CultureAesthetic', 'CultureNetwork'):
            rows = events(lua, name)
            held, replaced, accepted = [r for r in rows if r.deliveryScope == 'GLOBAL']
            self.assertTrue(all(not r.unavailablePlayer and not r.districtEvent for r in rows if r.deliveryScope == 'PLAYER'))
            self.assertEqual((held.phase, held.deliveryScope, held.owner, held.city), ('HELD', 'GLOBAL', None, None))
            self.assertEqual((held.deliveryCause, held.districtEvent), ('DISTRICT_FACTS_DIRTY', 'BuildingAddedToMap'))
            self.assertEqual((held.reason, held.unavailablePlayer), ('FACT_OWNER_UNAVAILABLE', '99'))
            self.assertEqual((replaced.phase, replaced.relatedTicket), ('SUPERSEDED', held.deliveryTicket))
            self.assertEqual((accepted.phase, accepted.heldCount), ('REGISTERED', '0'))
            self.assertEqual(accepted.districtEvent, 'DistrictRemovedFromMap')
            self.assertIsNone(accepted.unavailablePlayer)

    def test_optional_hook_cannot_veto_a_fact_or_enter_the_evidence(self):
        # Inject invalid labels at publication. The native callbacks use literals.
        lua = startup()
        lua.execute("""
local seq=fc.sequence
assert(not pcall(fc.Emit,{kinds={'D'},cause='invalid cause'}))
assert(fc.sequence==seq)
for _,label in ipairs({'bad hook',string.rep('X',65),{}})do
 local stamp=fc.Generation(0,'COMMERCE')
 local ticket=fc.Emit({kinds={'D'},cause='DISTRICT_FACTS_DIRTY',districtEvent=label})
 assert(ticket==seq+1 and fc.Generation(0,'COMMERCE')==stamp+1)
 seq=ticket;drain();assert(fc.retained>0)
end
""")
        held = events(lua, 'CultureNetwork', 'HELD')
        self.assertEqual(len(held), 3)
        self.assertTrue(all(r.districtEvent is None and r.deliveryScope == 'GLOBAL' for r in held))

    def test_observer_never_infers_a_slot_from_text(self):
        lua = startup()
        lua.execute("""
local function report(ticket,reason,slot)
 results.FactDelivery('HELD','Binding_Test',1,ticket,1,nil,nil,'DISTRICT_FACTS_DIRTY',
  1,reason,nil,'OnPillage',slot)
end
report(1,'FACT_OWNER_UNAVAILABLE player=77')
report(2,'FACT_OWNER_UNAVAILABLE',0)
""")
        self.assertEqual([(r.reason, r.unavailablePlayer) for r in events(lua, 'Test')],
                         [('FACT_OWNER_UNAVAILABLE', None), ('FACT_OWNER_UNAVAILABLE', '0')])

    def test_only_the_first_specific_reason_owns_a_global_slot(self):
        lua = startup('nil')
        lua.execute("""
Players={[0]={},[1]={},[2]={}}
for _,player in pairs(Players)do player.GetCities=function()return nil end end
local first=next(Players)
local function audit(cityFirst)
 local gate={IsTestPlayer=function(pid)return (pid==first)==cityFirst,nil,'UNKNOWN'end}
 local scope={}
 local ok,why,cities,slot=SPCRuntimeWork.AuditOwners(gate,scope,function()
  return false,'CITY_READ_FAILED'
 end,true)
 assert(not ok and cities==nil and next(scope)==nil)
 if cityFirst then assert(why=='CITY_READ_FAILED' and slot==nil)
 else assert(why=='FACT_OWNER_UNAVAILABLE' and slot==first)end
 local targets=SPCRuntimeWork.NewTargets(gate,shared,function()error('NO_CITY')end)
 local done,cause,_,targetSlot=targets.Run(scope,true)
 assert(not done and targetSlot==slot and next(scope)==nil)
 assert(cause==(cityFirst and 'RUNTIME_AUDIT_CITIES_UNAVAILABLE' or 'FACT_OWNER_UNAVAILABLE'))
 local accepted,reason,_,id=SPCRuntimeWork.AuditOwners(gate,{player=first},function()
  return false,'CITY_READ_FAILED'
 end,true)
 assert(not accepted and reason==why and id==nil)
end
audit(true);audit(false)
""")

    def test_latest_native_source_does_not_leak_to_other_scopes_or_later_causes(self):
        lua = startup()
        lua.execute("""
Events.DistrictPillaged.Fire(-1,1,2)
GameEvents.OnPillage.Fire(0,1,2,3,4,-1)
assert(fc.pending==1);drain()
cityD(1);drain()
shared.DistrictCompleteness.MarkDirty(nil);drain()
""")
        held = events(lua, 'CultureNetwork', 'HELD')
        self.assertEqual([(e.deliveryScope, e.districtEvent) for e in held],
                         [('GLOBAL', 'OnPillage'), ('CITY', None), ('GLOBAL', None)])
        self.assertTrue(all(e.unavailablePlayer is None and e.reason == 'NETWORK_REFRESH_PENDING' for e in held))

    def test_production_keeps_first_cause_and_same_work_without_a_listener(self):
        states = []
        for listener in ('nil', "function()error('OBSERVER_ONLY')end", 'results.FactDelivery'):
            lua = startup(listener)
            lua.execute(PLAYER_SLOT + """
ownerD();confirm();readyNow();fixturePublication()
slot(false);fire('BuildingRemovedFromMap',3,4,127,-1);drain()
local seen=0
for _,e in ipairs(shared.ErrorLog.entries)do
 if e.label:find('FactDelivery:Binding_',1,true) and e.text:find('event=BuildingRemovedFromMap',1,true)then
  assert(e.text:find('owner=ALL city=ALL cause=DISTRICT_FACTS_DIRTY',1,true))
  assert(e.text:find('reason=FACT_OWNER_UNAVAILABLE player=99',1,true))
  seen=seen+1
 end
end
assert(seen==4 and fc.retained==4 and fc.retryReady==0)
local n=fc.delivered
drain();assert(fc.delivered==n and fc.retained==4)
slot(true);shared.DistrictCompleteness.MarkDirty(nil);drain()
assert(fc.retained==0 and fc.retryReady==0)
""")
            states.append(lua.eval('fc.emitted,fc.delivered,created,removed,shared.ErrorLog.seq'))
        self.assertEqual(states[1:], [states[0]] * 2)

    def test_global_visit_refusal_preserves_a_real_city_cause(self):
        from test_recapture_delivery_window import RECEIVERS, runtime
        lua = runtime()
        lua.execute("""
pool.Set(0,{[source:GetID()]=4,[other:GetID()]=4,[research:GetID()]=0})
for i=1,4 do turn(1)end
""" + RECEIVERS + """
deliver.EffectiveFacts=shared.EffectiveFacts
mapTransfer(other,3,451);final(other,CityTransferTypes.BY_GIFT,0);publish()
mapTransfer(other,0,902);assert(saved(peer).stage=='HELD_TRANSFER')
local function global()
 fc.Emit({kinds={'D'},cause='DISTRICT_FACTS_DIRTY'})
 shared.EffectiveFacts.WithPhase('FACT_PROPAGATION',function()fc.Flush();binds.Flush()end)
end
global();assert(fc.retained==4 and fc.retryReady==0)
for _,name in ipairs(names)do
 local reason=binds.errors[name]
 assert(reason:find(name=='CultureMeaning' and 'ME_FACT_UNKNOWN' or 'PROGRESSION_HELD',1,true),name..' '..reason)
end
final(other,CityTransferTypes.BY_GIFT,3);assert(saved(peer).stage=='ACTIVE')
assert(fc.retained==4)
global();assert(fc.retained==0 and fc.retryReady==0)
""")

    def test_global_refusal_keeps_the_gate_reason_through_each_audit_wrapper(self):
        from unittest.mock import patch
        import test_refactor_s6c as supports
        from refactor_harness import ROOT
        from test_ordered_audit_receipts import fixture
        from test_recapture_delivery_window import RECEIVERS, runtime
        from test_refactor_s4a import industry

        def specialist_supports():
            # The historical fixture uses "audits" for both a counter and a
            # function. Disable its counter before constructing the writers.
            vm = supports.active()
            vm.execute("P.Observe=function()end")
            with patch.object(supports, 'active', return_value=vm):
                return supports.actual_supports()

        for setup, names in ((fixture, ('ResearchInfrastructure', 'ResearchApply')),
                             (industry, ('IndustrySupport',)),
                             (specialist_supports, ('ResearchSupport', 'Lv2Housing', 'Lv2GPP')),
                             (runtime, ('ResearchCross', 'ResearchExchange', 'CultureMeaning'))):
            with self.subTest(setup=setup.__name__), legacy_source_observation():
                lua = setup()
                if setup in (industry, specialist_supports):
                    lua.execute((ROOT / 'Mod' / 'RuntimeCore.lua').read_text())
                if setup == runtime:
                    lua.execute("""
pool.Set(0,{[source:GetID()]=4,[other:GetID()]=4,[research:GetID()]=0})
for i=1,4 do turn(1)end
""" + RECEIVERS)
                lua.execute(PLAYER_SLOT)
                for name in names:
                    lua.execute("""
local name=...
slot(true);assert(shared[name].AcceptFact({}),name)
local scope={}
slot(false);local ok,reason,cities,id=shared[name].AcceptFact(scope)
assert(ok==false and reason=='FACT_OWNER_UNAVAILABLE' and cities==nil and id==99,name..' '..tostring(reason))
assert(next(scope)==nil)
slot(true);local done,_,_,cleared=shared[name].AcceptFact(scope)
assert(done and cleared==nil,name)
""", name)


class CultureCityResults(unittest.TestCase):
    """Two real Culture writers and native hook handlers, with simulated event order."""
    @classmethod
    def setUpClass(cls):
        from test_current_cold_effects import projections
        from test_refactor_s5d4c5 import CultureProjection
        cls.case = cls.enterClassContext(projections(CultureProjection))

    def fixture(self):
        from unittest.mock import patch
        import test_culture_aesthetic as native
        hooks = "\nevent(Events,'GreatWorkCreated');event(Events,'GreatWorkMoved')\n"
        with patch.object(native, 'FIX', native.FIX + hooks):
            lua = self.case.fixture(real=True)
        lua.execute("""
sample(1,1,1)
assert(total(a)==9 and meaningCount(a)==5 and total(b)==9 and meaningCount(b)==5)
fc=shared.FactChanges
-- Only the two Culture writers are under test. No optional delivery observer.
for _,name in ipairs({'ResearchSupport','Lv2Housing','Lv2GPP','IndustrySupport','ResearchCross',
 'ResearchExchange','ResearchChair','ResearchApply','ResearchInfrastructure','CultureNetwork'})do
 shared[name]={AcceptFact=function()return true end}
end
shared.Commerce={AcceptFact=function(e)return fc.Receipt(e,'IRRELEVANT','FIXTURE_OUTSIDE_SCOPE')end}
local read=shared.EffectiveFacts.Read
reads=0
shared.EffectiveFacts.Read=function(pid,c)
 reads=reads+1
 return read(pid,c)
end
function cityD(c)fire('DistrictBuildProgressChanged',0,c.ds[2].id,c.id)end
function playerD()gp('OnDistrictConstructed',0,a.ds[2].type,a.ds[2].x,0)end
function created(c)fire('GreatWorkCreated',0,1001,c:GetX(),c:GetY())end
function drain()
 shared.EffectiveFacts.WithPhase('FACT_PROPAGATION',function()fc.Flush();shared.FactBindings.Flush()end)
end
function reason(name,city,code)
 for _,e in ipairs(shared.ErrorLog and shared.ErrorLog.entries or {})do
  if e.label=='FactDelivery:Binding_'..name and e.text:find(' city='..city..' ',1,true)
   and e.text:find(code,1,true)then return true end
 end
end
resetAudits()
""")
        return lua

    def test_combined_city_and_player_follow_the_actual_collection_results(self):
        from itertools import product
        for event, reverse, lower in product(('created', 'moved', 'stable', 'resampled'), (False, True), (False, True)):
            with self.subTest(event=event, reverse=reverse, lower=lower):
                lua = self.fixture()
                lua.execute("""
local event,reverse,lower=...
local works=shared.GreatWorkFacts
if event=='moved'then fire('GreatWorkMoved',0,2,0,1)
elseif event~='stable'then
 created(b)
 assert(works.Summary(0,1).availability=='KNOWN' and works.Summary(0,2).availability=='UNKNOWN')
 if event=='resampled'then sample(2,1,2)end
end
if lower then a.active=1 end
local heldB=event=='created' or event=='moved'
local heldA=event=='moved' and not lower
local n,s,d,w=reads,counts.city_scan,counts.dc_capture,writes
resetAudits()
if reverse then playerD();cityD(a)else cityD(a);playerD()end
drain()
assert(audits.CultureAesthetic==1 and audits.CultureMeaning==1)
assert(counts.city_scan==s+4 and reads==n+4)
assert(counts.dc_capture==d+(heldB and 0 or 1)+((heldA or lower)and 0 or 1))
assert(writes==w+(lower and 19 or 0))
assert(total(a)==(lower and 0 or 9) and meaningCount(a)==(lower and 0 or 5))
assert(total(b)==9 and meaningCount(b)==5)
local expected=(heldB and 2 or 0)+(heldA and 2 or 0)
assert(fc.retained==expected,'expected '..expected..' held, got '..fc.retained)
for name,code in pairs({CultureAesthetic='AE_WORKS_UNKNOWN',CultureMeaning='ME_WORKS_UNKNOWN'})do
 assert((shared[name].errors['0:1']~=nil)==heldA and (shared[name].errors['0:2']~=nil)==heldB)
 assert((reason(name,1,code)==true)==heldA and (reason(name,'ALL',code)==true)==heldB)
end
local written,delivered=writes,fc.delivered
for i=1,100 do drain()end
assert(fc.pending==0 and fc.retryReady==0 and reads==n+4 and writes==written and fc.delivered==delivered)
if heldB then
 if event=='moved'then sample(2,2,0)else sample(2,1,2)end
 data.Audit({player=0});meaning.Audit({player=0});drain()
 assert(fc.retained==expected)
 written=writes
 cityD(a);drain();assert(fc.retained==2)
 playerD();drain();assert(fc.retained==0 and writes==written)
end
""", event, reverse, lower)

    def test_each_city_keeps_its_own_cause_and_player_keeps_the_first(self):
        self.fixture().execute("""
a.factsUnknown=true -- injected read failure, distinct from B's pending sample
created(b);cityD(b);playerD();cityD(a);drain()
assert(fc.retained==6)
for name,prefix in pairs({CultureAesthetic='AE',CultureMeaning='ME'})do
 assert(reason(name,1,prefix..'_FACT_UNKNOWN') and reason(name,2,prefix..'_WORKS_UNKNOWN'))
 assert(reason(name,'ALL',prefix..'_FACT_UNKNOWN'))
end
""")

    def test_writers_return_independent_results_without_mutating_scope(self):
        self.fixture().execute("""
local function check(writer,expected,code)
 local requested={[1]=true,[2]=true}
 local scope={player=0,requested=requested}
 local ok,why,results=writer.AcceptFact(scope)
 assert(scope.player==0 and scope.requested==requested and requested[1]==true and requested[2]==true)
 for k in pairs(scope)do assert(k=='player' or k=='requested')end
 assert(ok==expected and results[1].accepted and results[1].reason==nil)
 assert(results[2].accepted==expected)
 if expected then assert(why==nil and results[2].reason==nil)
 else assert(why:find(code,1,true) and results[2].reason==why)end
end
created(b);b.active=3
check(data,false,'AE_WORKS_UNKNOWN')
check(meaning,true)
assert(total(b)==9 and meaningCount(b)==0)
cityD(a);playerD();drain()
assert(fc.retained==1 and fc.errors.Binding_CultureAesthetic and not fc.errors.Binding_CultureMeaning)
sample(2,1,2);playerD();drain();assert(fc.retained==0)
""")

    def test_verified_store_city_completes_while_another_return_is_pending(self):
        from test_recapture_delivery_window import RECEIVERS, runtime
        runtime().execute("""
pool.Set(0,{[source:GetID()]=4,[other:GetID()]=4,[research:GetID()]=0})
for i=1,4 do turn(1)end
""" + RECEIVERS + """
deliver.EffectiveFacts=shared.EffectiveFacts
mapTransfer(other,3,451);final(other,CityTransferTypes.BY_GIFT,0);publish()
mapTransfer(other,0,902);assert(saved(peer).stage=='HELD_TRANSFER')
local f=shared.EffectiveFacts.Read(0,source)
local ref=table.concat({f.owner,f.cityID,f.x,f.y,f.token},':')
local function flush()
 shared.EffectiveFacts.WithPhase('FACT_PROPAGATION',function()fc.Flush();binds.Flush()end)
end
local function district(city,reference)
 fc.Emit({owner=0,cityID=city,reference=reference,kinds={'D'},cause='DISTRICT_FACTS_DIRTY'})
end
district(source:GetID(),ref);district();flush()
assert(fc.errors.Binding_CultureMeaning and binds.errors.CultureMeaning:find('ME_FACT_UNKNOWN'))
final(other,CityTransferTypes.BY_GIFT,3);assert(saved(peer).stage=='ACTIVE')
assert(fc.errors.Binding_CultureMeaning)
district();flush()
assert(not fc.errors.Binding_CultureMeaning) -- no outstanding city receipt
district(source:GetID(),ref);flush();assert(fc.retained==0)
""")

    def test_only_the_current_store_reference_and_current_ticket_can_succeed(self):
        self.fixture().execute("""
-- Supply the same coordinates as the real Store for explicitly referenced requests.
local read=shared.EffectiveFacts.Read
shared.EffectiveFacts.Read=function(pid,c)
 local f=read(pid,c)
 f.x,f.y=c.x,0
 return f
end
created(b)
local function notify(token)
 fc.Emit({owner=0,cityID=1,reference=table.concat({0,1,a.x,0,token},':'),kinds={'D'},cause='RELATED_FACT'})
end
notify('old');notify(a.token);cityD(a);playerD();drain()
assert(fc.retained==4) -- old holder and player for each writer
sample(2,1,2);playerD();drain();assert(fc.retained==2)
notify(a.token);drain();assert(fc.retained==2)
""")

    def test_departure_incomplete_traversal_and_global_work_do_not_gain_confirmation(self):
        for case in ('departed', 'incomplete', 'global'):
            with self.subTest(case=case):
                self.fixture().execute("""
local mode=...
created(b);cityD(a)
if mode=='departed'then table.remove(cities,1)
elseif mode=='incomplete'then
 local collection=Players[0]:GetCities()
 collection.Members=function()
  local first=true
  return function()if first then first=false;return 1,a end;error('INCOMPLETE_TRAVERSAL')end
 end
 Players[0].GetCities=function()return collection end
else shared.DistrictCompleteness.MarkDirty(nil,nil)end
playerD();drain()
assert(fc.retained==(mode=='global' and 6 or 4))
""", case)

    def test_earlier_wake_and_reentrant_replacement_are_not_current_city_results(self):
        lua = self.fixture()
        lua.execute("""
created(a);cityD(a);drain();assert(fc.retained==2)
sample(2,2,1);created(b)
for _,name in ipairs({'CultureAesthetic','CultureMeaning'})do
 assert(shared.FactBindings.Wake(name,'OWNER_READY',fc.sequence))
end
playerD();drain();assert(fc.retained==4 and fc.retryReady==0)
-- A fresh city request during a traversal owns its own later delivery.
local read=shared.EffectiveFacts.Read
local once=true
shared.EffectiveFacts.Read=function(...)
 if once then once=false;cityD(a)end
 return read(...)
end
cityD(a);playerD();drain()
assert(fc.pending==1 and fc.retained>2)
drain();assert(fc.retained==2)
sample(3,2,2);playerD();drain();assert(fc.retained==0)
""")


class CultureProof(unittest.TestCase):
    def test_existing_traversal_witnesses_only_the_requested_holder(self):
        lua = cold_effect()
        lua.execute("""
local run=cn.AcceptFact
local store=shared.CityProgressionStore
local token,read=store.ReferenceToken,shared.EffectiveFacts.Read
cn.AcceptFact=function(scope)
 local ids={};tokens=0
 store.ReferenceToken=function(c)
  assert(c.id==5);tokens=tokens+1;return token(c)
 end
 shared.EffectiveFacts.Read=function(pid,c)
  assert(not ids[c.id]);ids[c.id]=true;return read(pid,c)
 end
 local ok,reason=run(scope)
 store.ReferenceToken=token;shared.EffectiveFacts.Read=read
 for id=1,5 do assert(ids[id])end
 return ok,reason
end
confirm();assert(tokens==1 and fc.retained==0)
dirty();confirm();assert(tokens==0 and fc.retained==0)
""")

    def test_verified_loss_updates_dependents_before_covering_source(self):
        lua = session(CULTURE)
        lua.execute("""
assert(amount(cities[2])==2)
cn.busy=true;shared.NativeFacts.Capacity(0,{3});drain();cn.busy=false
-- Capacity publishes both a city change and an owner-wide proof.
assert(fc.retained==2 and fc.retainedScopes==2 and bindings.errors.CultureNetwork=='FACT_OWNER_BUSY')
dirty();assert(fc.retained==1)
cities[3].active=3;confirm()
assert(amount(cities[2])==1 and amount(cities[3])==0 and amount(cities[4])==1)
assert(fc.retained==0 and fc.retryReady==0)
""")

    def test_retained_source_is_not_full_coverage_even_if_the_owner_accepted(self):
        lua = session(CULTURE)
        lua.execute("""
cn.busy=true;shared.NativeFacts.Capacity(0,{3});drain();cn.busy=false
dirty()
local run=cn.AcceptFact
cn.AcceptFact=function(scope)
 cn.AcceptFact=run
 cities[3].historyUnknown=true
 local ok,reason=run(scope)
 cities[3].historyUnknown=nil
 assert(ok and not scope.coverageConfirmed)
 return ok,reason
end
confirm()
assert(amount(cities[2])==2 and cn.errors['0:2']=='HISTORY_UNKNOWN')
assert(fc.retained==1 and fc.errors.Binding_CultureNetwork and not bindings.errors.CultureNetwork)
dirty();confirm()
assert(not cn.errors['0:2'] and fc.retained==0)
""")

    def test_other_city_failure_prevents_coverage_even_if_holder_was_visited(self):
        lua = cold_effect()
        lua.execute("""
local run=cn.AcceptFact
cn.AcceptFact=function(scope)
 cn.AcceptFact=run
 cities[3].historyUnknown=true
 local ok,reason=run(scope)
 cities[3].historyUnknown=nil
 seen=scope.coverage[5].token
 return ok,reason
end
confirm()
assert(seen=='CITY5' and cn.errors['0:2']:find('CN_COLD_SOURCE_PENDING'))
assert(amount(cities[3])==0 and amount(cities[4])==1)
assert(fc.retained==2 and fc.retainedScopes==2 and fc.retryReady==0)
dirty();confirm()
assert(fc.retained==0 and amount(cities[2])==2)
""")

    def test_missing_visit_and_invalidated_proof_do_not_clear_a_city(self):
        for mode in ('skip', 'invalidate'):
            with self.subTest(mode=mode):
                lua = cold_effect()
                lua.globals().mode = mode
                lua.execute("""
local run=cn.AcceptFact
cn.AcceptFact=function(scope)
 cn.AcceptFact=run
 if mode=='skip'then return true end
 local ok,reason=run(scope)
 fc.InvalidateCommitted(0,5,{'ACTIVE'})
 return ok,reason
end
publishRoutes()
assert(fc.retained==1 and fc.errors.Binding_CultureNetwork and fc.retryReady==0)
assert(net.TransactionCurrent(0)==(mode=='skip'))
dirty();confirm();assert(fc.retained==0 and amount(cities[2])==2)
""")

    def test_same_scope_arrival_during_confirmation_owns_the_next_publication(self):
        lua = cold_effect()
        lua.execute("""
local run=cn.AcceptFact;visits=0
cn.AcceptFact=function(scope)
 visits=visits+1
 local ok,reason=run(scope)
 if visits==1 then
  fc.Emit({owner=0,cityID=5,kinds={'D'},cause='NEXT_DISTRICT'})
 else
  assert(scope.changed[5])
 end
 return ok,reason
end
confirm()
assert(fc.pending==1 and visits==1 and fc.retained>0)
fixturePublication()
assert(visits==2 and fc.pending==0 and fc.retained==0)
""")

    def test_existing_proof_reconciles_real_effect_without_repeat(self):
        lua = cold_effect()
        lua.execute("""
confirm()
assert(amount(cities[3])==1 and amount(cities[4])==1 and fc.retained==0)
local writes=created+removed
for i=1,100 do fixturePublication()end
assert(fc.retained==0 and created+removed==writes)
""")

    def test_same_id_different_store_identity_keeps_the_old_duty(self):
        lua = cold_effect()
        lua.execute("""
cities[5].token='NEW5'
confirm()
assert(fc.retained==2 and fc.errors.Binding_CultureNetwork and fc.errors.Binding_ResearchChair and fc.retryReady==0)
assert(amount(cities[3])==1 and amount(cities[4])==1)
""")

    def test_valid_pending_is_a_result_an_exception_with_the_same_text_is_not(self):
        lua = session(CULTURE)
        lua.execute(r"""
dirty()
local scope={player=0,changed={[3]=true}}
local old=net.CurrentCultureBatch
net.CurrentCultureBatch=function()return nil,'NETWORK_REFRESH_PENDING'end
assert(cn.AcceptFact(scope))
net.CurrentCultureBatch=function()error('NETWORK_REFRESH_PENDING\nstack traceback:\n\t/Native.lua:851: in function',0)end
local done,why=cn.AcceptFact(scope)
assert(not done and why:find('NETWORK_REFRESH_PENDING') and why:find('stack traceback'))
-- A confirmed anchor loss still withdraws. It cannot hide the same failure.
cities[3].pillaged=true
local withdrawn,fault=cn.AcceptFact({player=0,city=3,switchOnly=true})
assert(amount(cities[3])==0 and not withdrawn and fault:find('NETWORK_REFRESH_PENDING'))
cities[3].pillaged=false
net.CurrentCultureBatch=old
confirm()
""")
