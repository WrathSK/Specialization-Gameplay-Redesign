"""B558 city ownership cases: multi-hop return, destruction and refoundation, failure
evidence. Production Store, Lua 5.1, simulated native delivery. LOCAL only; native
event order for hops and razing is USER_GAME_TEST_REQUIRED."""
from itertools import product
from pathlib import Path
import unittest
from unittest.mock import patch

from lupa.lua51 import LuaRuntime
import test_store_write_boundaries as store_fixture
from test_b239_commerce_store import HELPERS as COMMERCE
from test_city_peaceful_acquisition import SETUP as TRANSFER_SETUP

M = Path(__file__).resolve().parents[1] / 'Mod'

SETUP = TRANSFER_SETUP + """
store=shared.CityProgressionStore
function own()
 local c=T.fresh(1);T.register(c);T.complete(c,'DISTRICT_CAMPUS')
 store.RegisterExit('test_owned',function()return true end)
 return c
end
-- First loss as delivered for a capture: the endpoint is the captor's city.
function lose(c,owner,id)T.loss(c,owner,id);assert(T.record(c).stage=='HELD_TRANSFER')end
function hop(c,owner,id,reason,from,conquered)
 if conquered then GameEvents.CityConquered.Fire(owner,from,id,c:GetX(),c:GetY())end
 mapTransfer(c,owner,id);final(c,reason,from)
end
-- Razing: the city leaves the map and its tile; no native raze event exists.
function raze(c)local owner,id=c:GetOwner(),c:GetID();c.s.ref.x=900+c.s.ref.x;Events.CityRemovedFromMap.Fire(owner,id)end
function failures()local t=shared.OwnershipFailures;local out={}
 for _,r in ipairs(t and t.rows or {})do out[#out+1]=r.stage..':'..r.reason end;return table.concat(out,'|')end
function stored(token)return T.props()[SPCCityProgressionStore.RECORD..token]end
"""


class Base(unittest.TestCase):
    def setUp(self):
        with patch.object(store_fixture, 'LuaRuntime', LuaRuntime):
            self.lua = store_fixture.fixture()
        self.lua.execute('T.start()' + SETUP)

    def run_lua(self, text):
        self.lua.execute(text)


class MultiHopReturn(Base):
    def test_gift_hop_moves_endpoint_and_return_restores(self):
        self.run_lua("""
        local c=own();local before=T.encode(T.record(c).base)
        lose(c,3,450)
        hop(c,4,602,CityTransferTypes.BY_GIFT,3)
        local r=T.record(c)
        assert(r.stage=='HELD_TRANSFER' and r.loss.target.owner==4 and r.loss.target.cityID==602,failures())
        assert(#r.loss.hops==1 and r.loss.hops[1].from.owner==3 and r.loss.hops[1].evidence=='GIFT+Initialized+Transfer' and r.loss.removed==nil)
        hop(c,0,700,CityTransferTypes.BY_GIFT,4)
        r=T.record(c)
        assert(r.stage=='ACTIVE' and r.current.cityID==700 and T.encode(r.base)==before,store.Status(c).observation)
        assert(store.Status(c).observation=='READABLE',store.Status(c).observation) -- nothing failed after the commit
        assert(T.control(c).specialization=='RESEARCH')
        """)

    def test_conquest_hop_then_tokenless_return_by_native_chain(self):
        self.run_lua("""
        local c=own();lose(c,3,450)
        hop(c,4,602,CityTransferTypes.BY_COMBAT,3,true)
        assert(T.record(c).loss.hops[1].evidence=='CONQUEST+Initialized+Transfer',failures())
        T.reload();store=shared.CityProgressionStore;store.RegisterExit('test_owned',function()return true end);store.ExitConfirmed()
        local token=c.s.values.TOKEN;c.s.values.TOKEN=nil
        hop(c,0,701,CityTransferTypes.BY_GIFT,4)
        local r=stored(token)
        assert(r.stage=='ACTIVE' and r.returnEvidence=='GIFT+Initialized+Transfer' and r.lastLoss.target.owner==4,store.Status(c).observation)
        """)

    def test_two_hops_through_free_cities(self):
        self.run_lua("""
        local c=own();lose(c,3,450)
        hop(c,4,602,CityTransferTypes.BY_CULTURAL_IDENTITY,3)
        hop(c,5,603,CityTransferTypes.BY_LIBERATION,4)
        local r=T.record(c);assert(#r.loss.hops==2 and r.loss.target.owner==5,failures())
        hop(c,0,704,CityTransferTypes.BY_GIFT,5)
        assert(T.record(c).stage=='ACTIVE')
        """)

    def test_return_from_a_former_holder_is_ignored(self):
        self.run_lua("""
        local c=own();lose(c,3,450);hop(c,4,602,CityTransferTypes.BY_GIFT,3)
        local held=T.encode(T.record(c))
        c.s.ref.owner,c.s.ref.cityID=0,705;Events.CityTransfered.Fire(0,705,3,CityTransferTypes.BY_GIFT)
        assert(T.encode(T.record(c))==held)
        """)

    def test_incomplete_or_conflicting_hops_fail_fast_with_reason(self):
        for name, script, code in [
            ('missing chain', "c.s.ref.owner,c.s.ref.cityID=4,602;final(c,CityTransferTypes.BY_GIFT,3)", 'HOP_CHAIN_MISSING'),
            ('unknown type', "hop(c,4,602,nil,3)", 'HOP_TRANSFER_TYPE_UNCONFIRMED'),
            ('combat without conquest', "hop(c,4,602,CityTransferTypes.BY_COMBAT,3)", 'HOP_TRANSFER_TYPE_UNCONFIRMED'),
            ('founder mismatch', "c.s.original=9;hop(c,4,602,CityTransferTypes.BY_GIFT,3)", 'HOP_FOUNDER_MISMATCH'),
            ('cross turn', "mapTransfer(c,4,602);T.turn(1);final(c,CityTransferTypes.BY_GIFT,3)", 'HOP_CHAIN_INCOMPLETE'),
        ]:
            with self.subTest(name):
                self.setUp()
                self.run_lua(f"""
                local c=own();lose(c,3,450);local target=T.encode(T.record(c).loss.target)
                {script}
                local r=T.record(c)
                assert(r.stage=='HELD_TRANSFER' and T.encode(r.loss.target)==target,'endpoint moved')
                assert(failures():find('HOP:{code}'),failures())
                """)

    def test_admitted_city_hop_uses_native_founder(self):
        self.run_lua("""
        local c=T.ai(T.fresh(2));T.district(c,'DISTRICT_CAMPUS',201,true);T.take(c)
        store.RegisterExit('test_owned',function()return true end)
        assert(T.record(c).acquisition.founder==3)
        lose(c,4,450)
        hop(c,5,602,CityTransferTypes.BY_GIFT,4)
        assert(T.record(c).loss.target.owner==5,failures())
        """)


class ReturnAdmission(unittest.TestCase):
    """Exercise the public Store listeners, including the first work after return."""

    def run_case(self, body, *args):
        with patch.object(store_fixture, 'LuaRuntime', LuaRuntime), \
                patch.object(store_fixture, 'instrument_store', lambda source: source):
            lua = store_fixture.fixture()
        lua.execute(SETUP + """
        function bind()
         store=shared.CityProgressionStore
         store.RegisterExit('test_owned',function()return true end)
        end
        function reload()
         T.reload();bind();Events.LoadScreenClose.Fire()
        end
        function complete(c,kind,id)
         T.district(c,kind,id,true)
         GameEvents.OnDistrictConstructed.Fire(c:GetOwner(),kind,id,5)
        end
        -- Built precedes removal even on recapture. A publication between them
        -- and retention of the city's marker are independent fixture inputs.
        function transfer(c,owner,id,combat,publish)
         local old,oldID,x,y=c:GetOwner(),c:GetID(),c:GetX(),c:GetY()
         c.s.ref.owner,c.s.ref.cityID=owner,id
         GameEvents.CityBuilt.Fire(owner,id,x,y)
         if publish then Events.GameCoreEventPublishComplete.Fire()end
         if combat then GameEvents.CityConquered.Fire(owner,old,id,x,y)end
         Events.CityRemovedFromMap.Fire(old,oldID)
         Events.CityAddedToMap.Fire(owner,id,x,y)
         Events.CityInitialized.Fire(owner,id,x,y)
         final(c,combat and CityTransferTypes.BY_COMBAT or CityTransferTypes.BY_GIFT,old)
         Events.GameCoreEventPublishComplete.Fire()
        end
        function held(mode,retain)
         bind()
         local c
         if mode=='claim' or mode=='empty' then
          c=sourceCity(1)
          if mode=='claim' then T.district(c,'DISTRICT_INDUSTRIAL_ZONE',9,true)end
          T.take(c)
         else
          c=T.fresh(1);T.register(c)
          if mode=='industry' then complete(c,'DISTRICT_INDUSTRIAL_ZONE',9)end
         end
         local token=assert(c.s.values.TOKEN)
         transfer(c,3,448,false,true)
         assert(stored(token).stage=='HELD_TRANSFER' and store.Status(c).exitStatus=='WITHDRAWN',failures())
         if not retain then c.s.values.TOKEN=nil end
         return c,token
        end
        """)
        lua.execute(body, *args)

    def matrix(self, body, first, second):
        modes = ('founded', 'empty', 'claim', 'industry')
        flags = (False, True)
        for mode, retain, combat, a, b in product(modes, flags, flags, flags, flags):
            with self.subTest(mode=mode, retain=retain, combat=combat, **{first: a, second: b}):
                self.run_case(body, mode, retain, combat, a, b)

    def test_selected_commerce_follows_each_holder_without_restoring_choices(self):
        for combat in (False, True):
            with self.subTest(combat=combat):
                self.run_case(COMMERCE + """
                C.standard();bind()
                local combat=...
                local c=C.make(1,3)
                C.select(c,'DISTRICT_CAMPUS',true)
                local token=c.s.values.TOKEN
                local function heldBy(owner,id,hops)
                 local r=stored(token)
                 assert(r.stage=='HELD_TRANSFER' and r.loss.target.owner==owner and r.loss.target.cityID==id,failures())
                 assert(#(r.loss.hops or {})==hops and r.commerce.owner==owner)
                 assert(#r.commerce.selected==0 and not r.commerce.reputation)
                end
                transfer(c,3,448,false,true);heldBy(3,448,0)
                transfer(c,4,602,combat,true);heldBy(4,602,1)
                transfer(c,5,603,false,true);heldBy(5,603,2)
                transfer(c,0,704,false,true)
                local r=stored(token)
                assert(r.stage=='ACTIVE' and r.current.cityID==704 and r.lastLoss.target.owner==5,failures())
                assert(C.read(c).owner==0 and #C.read(c).selected==0 and not C.read(c).reputation)
                """, combat)

    def test_commerce_reputation_stays_dormant_through_transfer_and_reload(self):
        for combat in (False, True):
            with self.subTest(combat=combat):
                self.run_case(COMMERCE + """
                C.standard();bind()
                local combat=...
                local c=C.make(1,4);T.turn(1)
                local before=C.read(c).reputation
                assert(before.age==1)
                transfer(c,3,448,false,true);T.turn(2)
                transfer(c,4,602,combat,true)
                local r=T.record(c)
                assert(r.loss.target.owner==4 and r.commerce.owner==4,failures())
                local rep=r.commerce.reputation
                assert(rep.state=='DORMANT_OWNER' and rep.age==before.age and rep.cursor==T.now())
                reload();T.turn(3)
                assert(T.encode(T.record(c).commerce.reputation)==T.encode(rep))
                transfer(c,0,704,false,true)
                local value=C.read(c)
                assert(value.owner==0 and value.reputation.state=='COUNTING')
                assert(value.reputation.receipt==before.receipt and value.reputation.start==before.start)
                assert(value.reputation.age==before.age and value.reputation.cursor==T.now())
                T.turn(1);assert(C.age(c)==before.age+1)
                """, combat)

    def test_rejected_transfer_keeps_previous_commerce_owner_and_history(self):
        self.run_case(COMMERCE + """
        C.standard();bind()
        local c=C.make(1,4);T.turn(1)
        transfer(c,3,448,false,true)
        local previous=T.encode(T.record(c).commerce)
        c.s.original=9
        transfer(c,4,602,false,true)
        local r=T.record(c)
        assert(failures():find('HOP:HOP_FOUNDER_MISMATCH'),failures())
        assert(r.loss.target.owner==3 and T.encode(r.commerce)==previous)
        """)

    def test_next_completion_uses_returned_history_once_without_reload(self):
        self.matrix("""
        local mode,retain,combat,load,publish=...
        local c,token=held(mode,retain)
        local original=T.encode(stored(token).acquisition)
        local sibling=T.fresh(2);T.register(sibling);local other=T.encode(T.record(sibling))
        if load then reload()end
        T.turn(1)
        local facts=shared.FactChanges;facts.Flush()
        local before,rows=facts.emitted,{}
        facts.RegisterConsumer('ReturnCheck',function(row)rows[#rows+1]=row end,{kinds={'IDENTITY'}})
        transfer(c,0,902,combat,publish)
        local r=stored(token)
        assert(r.stage=='ACTIVE' and r.current.cityID==902 and r.base.token==token,failures())
        assert(T.index().counter==2 and facts.emitted==before,'return admitted a second city')
        local first=mode=='founded' or mode=='empty'
        local expected=first and 'RESEARCH' or mode=='industry' and 'INDUSTRY' or 'NONE'
        complete(c,'DISTRICT_CAMPUS',11);facts.Flush()
        local f=T.control(c)
        assert(f.specialization==expected and f.potential==(mode=='claim' and 0 or 1),failures())
        if first then
         assert(f.active==1 and stored(token).currentFirst.districtID==11)
         assert(#rows==1 and rows[1].causes.IDENTITY_COMMITTED and rows[1].city==902)
         assert(rows[1].revision==stored(token).revision and rows[1].player==0)
        end
        complete(c,'DISTRICT_THEATER',12);facts.Flush()
        assert(facts.emitted==before+(first and 1 or 0) and #rows==facts.emitted-before)
        assert(T.encode(stored(token).acquisition)==original and T.encode(T.record(sibling))==other)
        assert(not failures():find('ADMISSION:'),failures())
        assert(not store.Describe(0,c):find('城市取得待确认') and not store.NativeDescribe(0,c):find('城市取得待确认'))
        local saved=T.encode(T.props());reload()
        assert(T.encode(T.props())==saved and T.control(c).specialization==expected)
        """, 'load_while_held', 'publish_after_built')

    def test_later_raze_releases_site_for_one_independent_foundation(self):
        self.matrix("""
        local mode,retain,combat,load,later=...
        local c,token=held(mode,retain)
        T.turn(1);transfer(c,0,902,combat,false)
        assert(stored(token).stage=='ACTIVE',failures())
        transfer(c,4,903,false,true)
        assert(stored(token).stage=='HELD_TRANSFER' and stored(token).loss.target.owner==4)
        if load then reload()end
        raze(c)
        if later then T.turn(1)end
        local n=T.fresh(1);n.s.ref.cityID=904
        local x,y=n:GetX(),n:GetY()
        GameEvents.CityBuilt.Fire(0,904,x,y)
        Events.CityAddedToMap.Fire(0,904,x,y);Events.CityInitialized.Fire(0,904,x,y)
        assert(T.index().counter==1 and not T.record(n))
        Events.UnitActivate.Fire(0,1701,x,y,EventSubTypes.FOUND_CITY,false)
        assert(stored(token).stage=='DESTROYED',failures())
        assert(T.index().counter==2 and T.record(n) and n.s.values.TOKEN~=token,store.Describe(0,n))
        assert(T.control(n).potential==0 and not T.record(n).acquisition)
        complete(n,'DISTRICT_THEATER',13)
        assert(T.control(n).specialization=='CULTURE' and T.control(n).potential==1)
        """, 'load_before_raze', 'next_turn')

    def test_other_pending_foundation_keeps_its_early_completion(self):
        self.run_case("""
        local c,token=held('founded',false)
        local other=T.fresh(2);local x,y=other:GetX(),other:GetY()
        Events.CityInitialized.Fire(0,other:GetID(),x,y)
        complete(other,'DISTRICT_THEATER',12)
        mapTransfer(c,0,902)
        complete(c,'DISTRICT_THEATER',13) -- before transfer, not a post-return completion
        final(c,CityTransferTypes.BY_GIFT)
        assert(stored(token).stage=='ACTIVE' and T.control(c).specialization=='NONE')
        Events.UnitActivate.Fire(0,1700,x,y,EventSubTypes.FOUND_CITY,false)
        complete(c,'DISTRICT_CAMPUS',11)
        assert(T.control(other).specialization=='CULTURE' and T.record(other).base.first.districtID==12)
        assert(stored(token).base.specialization=='RESEARCH' and T.index().counter==2,failures())
        """)

    def test_failed_return_never_falls_back_to_first_acquisition(self):
        for case, reason in [('exit', 'RETURN_WITHDRAWAL_UNCONFIRMED'), ('reason', 'RETURN_NEW_FOUNDATION'),
                             ('write', 'STORE_WRITE_UNCONFIRMED'), ('conflict', 'FOUNDATION_REFERENCE_CONFLICT')]:
            with self.subTest(case=case):
                self.run_case("""
                local case,reason=...
                local c=T.fresh(1);T.register(c);local token=c.s.values.TOKEN
                store.RegisterExit('test_owned',function()return case~='exit' end)
                T.loss(c,3,50);c.s.values.TOKEN=nil
                mapTransfer(c,0,902)
                if case=='conflict' then Events.CityInitialized.Fire(0,903,c:GetX(),c:GetY())end
                if case=='write' then T.failKey(SPCCityProgressionStore.RECORD..token)end
                if case=='reason' then final(c,nil)else final(c,CityTransferTypes.BY_GIFT)end
                assert(stored(token).stage=='HELD_TRANSFER' and T.index().counter==1 and not c.s.values.TOKEN)
                assert(failures():find(reason),failures())
                if case=='conflict' then assert(store.Describe(0,c):find(reason))
                else assert(not failures():find('ADMISSION:'),failures())end
                """, case, reason)


class Destruction(Base):
    def test_raze_by_holder_releases_site_and_resettling_is_a_new_city(self):
        self.run_lua("""
        local sibling=T.fresh(3);T.register(sibling);T.complete(sibling,'DISTRICT_THEATER');local other=T.encode(T.record(sibling))
        local c=own();local token=c.s.values.TOKEN;lose(c,3,450)
        raze(c);assert(T.record(c).loss.removed,'removal saved')
        T.turn(1)
        local old=stored(token)
        assert(old.stage=='DESTROYED' and old.destroyed.evidence=='REMOVED+EMPTY_SITE' and old.destroyed.from.owner==3,failures())
        local n=T.fresh(1);T.register(n)
        local r=assert(T.record(n),store.Describe(0,n))
        assert(n.s.values.TOKEN~=token and r.progression=='UNASSIGNED' and stored(token).stage=='DESTROYED')
        T.reload();assert(T.record(n) and T.encode(T.record(sibling))==other and T.control(n).potential==0)
        """)

    def test_same_turn_refounding_by_ai_is_destroyed_with_successor(self):
        self.run_lua("""
        local c=own();local token=c.s.values.TOKEN;lose(c,3,450)
        raze(c)
        local n=T.fresh(1,5);GameEvents.CityBuilt.Fire(5,n:GetID(),n:GetX(),n:GetY())
        Events.CityAddedToMap.Fire(5,n:GetID(),n:GetX(),n:GetY());Events.CityInitialized.Fire(5,n:GetID(),n:GetX(),n:GetY())
        assert(stored(token).stage=='HELD_TRANSFER')
        T.turn(1)
        local x=stored(token).destroyed
        assert(x.evidence=='REMOVED+FOUNDED_SUCCESSOR' and x.successor.owner==5 and x.successor.cityID==n:GetID(),failures())
        """)

    def test_same_turn_refounding_by_player_settles_at_founding(self):
        self.run_lua("""
        local c=own();local token=c.s.values.TOKEN;lose(c,3,450);raze(c)
        local n=T.fresh(1);Events.CityAddedToMap.Fire(0,n:GetID(),n:GetX(),n:GetY());T.register(n)
        assert(stored(token).stage=='DESTROYED' and stored(token).destroyed.successor.owner==0,failures())
        assert(T.record(n) and n.s.values.TOKEN~=token,store.Describe(0,n))
        """)

    def test_player_razes_a_conquered_city_and_tenure_ends_once(self):
        self.run_lua("""
        local c=T.ai(T.fresh(2));T.district(c,'DISTRICT_CAMPUS',201,true);T.take(c)
        local token=c.s.values.TOKEN;assert(T.record(c).stage=='ACTIVE')
        raze(c);assert(T.record(c).referenceInvalidated)
        T.turn(1)
        local old=stored(token);assert(old.stage=='DESTROYED' and old.destroyed.evidence=='REMOVED+EMPTY_SITE',failures())
        local n=T.fresh(2);T.register(n);assert(T.record(n) and n.s.values.TOKEN~=token)
        """)

    def test_removal_survives_reload_but_unobserved_successor_fails_fast(self):
        self.run_lua("""
        local c=own();local token=c.s.values.TOKEN;lose(c,3,450);raze(c)
        T.reload();T.turn(1)
        assert(stored(token).stage=='DESTROYED')
        """)
        self.setUp()
        self.run_lua("""
        local c=own();local token=c.s.values.TOKEN;lose(c,3,450);raze(c)
        local n=T.fresh(1,5);Events.CityAddedToMap.Fire(5,n:GetID(),n:GetX(),n:GetY());Events.CityInitialized.Fire(5,n:GetID(),n:GetX(),n:GetY())
        T.reload();T.turn(1)
        assert(stored(token).stage=='HELD_TRANSFER' and failures():find('DESTROY:DESTROY_SUCCESSOR_UNOBSERVED'),failures())
        """)

    def test_successor_reached_by_transfer_is_not_a_founding(self):
        self.run_lua("""
        local c=own();local token=c.s.values.TOKEN;lose(c,3,450)
        c.s.original=4 -- given back to its founder: founder equals owner, yet it arrived by transfer
        hop(c,4,602,CityTransferTypes.BY_GIFT,3)
        assert(failures():find('HOP:HOP_FOUNDER_MISMATCH'),failures())
        T.turn(1)
        assert(stored(token).stage=='HELD_TRANSFER' and failures():find('DESTROY:DESTROY_SUCCESSOR_TRANSFERRED'),failures())
        """)

    def test_founding_on_a_live_record_site_is_still_refused(self):
        self.run_lua("""
        local c=own();lose(c,3,450)
        local n=T.fresh(1);T.register(n)
        assert(not T.record(n) or n.s.values.TOKEN==c.s.values.TOKEN)
        assert(T.record(c).stage=='HELD_TRANSFER')
        """)


class Evidence(Base):
    def probe(self):
        self.run_lua((M / 'OwnershipDiagnostics.lua').read_text())
        self.run_lua("""
        rows={};SPCExpeditionTrainingDiagnostics={New=function()return {id='T',Record=function(stage,d)rows[#rows+1]={stage=stage,d=d}end}end}
        Map.GetPlot=Map.GetPlot or function(x,y)return {IsCity=function()return CityManager.GetCityAt(x,y)~=nil end}end
        SPCOwnershipDiagnostics.Start(P,shared);Events.LoadScreenClose.Fire()
        function kinds()local t={};for _,r in ipairs(rows)do t[#t+1]=r.stage..':'..tostring(r.d.eventKind)..':'..tostring(r.d.reason)end;return table.concat(t,'|')end
        """)

    def test_probe_reports_events_and_failure_reason(self):
        self.probe()
        self.run_lua("""
        local c=own();lose(c,3,450);c.s.original=9
        hop(c,4,602,CityTransferTypes.BY_GIFT,3)
        local k=kinds()
        assert(k:find('OWNERSHIP_EVENT:CityRemovedFromMap') and k:find('OWNERSHIP_EVENT:CityTransfered') and k:find('OWNERSHIP_FAILURE:FAILURE:HOP_FOUNDER_MISMATCH'),k)
        local seen=false
        for _,r in ipairs(rows)do if r.d.eventKind=='CityInitialized' and r.d.eventOwner==4 then seen=true;assert(r.d.originalOwner==9 and r.d.present==true and r.d.owner==4)end end
        assert(seen)
        SPCOwnershipDiagnostics.Stop();local n=#rows;hop(c,5,603,CityTransferTypes.BY_GIFT,4);assert(#rows==n)
        """)

    def test_probe_opens_on_turn_activation_without_a_load_signal(self):
        # B558 native: no events after load. The first turn activation opens the gate.
        self.run_lua((M / 'OwnershipDiagnostics.lua').read_text())
        self.run_lua("""
        rows={};SPCExpeditionTrainingDiagnostics={New=function()return {id='T',Record=function(stage,d)rows[#rows+1]={stage=stage,d=d}end}end}
        SPCOwnershipDiagnostics.Start(P,shared)
        local c=own();lose(c,3,450);assert(#rows==0) -- gate still closed
        Events.PlayerTurnActivated.Fire(0)
        hop(c,4,602,CityTransferTypes.BY_GIFT,3)
        local found=false;for _,r in ipairs(rows)do found=found or r.d.eventKind=='CityTransfered' end;assert(found)
        """)

    def test_store_result_is_identical_without_the_probe(self):
        script = """
        local c=own();lose(c,3,450);hop(c,4,602,CityTransferTypes.BY_GIFT,3);raze(c);T.turn(1)
        result=T.encode(T.props())
        """
        self.run_lua(script)
        plain = self.lua.eval('result')
        self.setUp()
        self.probe()
        self.run_lua(script)
        self.assertEqual(self.lua.eval('result'), plain)


if __name__ == '__main__':
    unittest.main()
