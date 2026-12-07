"""B558 city ownership cases: multi-hop return, destruction and refoundation, failure
evidence. Production Store, Lua 5.1, simulated native delivery. LOCAL only; native
event order for hops and razing is USER_GAME_TEST_REQUIRED."""
from pathlib import Path
import unittest
from unittest.mock import patch

from lupa.lua51 import LuaRuntime
import test_store_write_boundaries as store_fixture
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
        assert(rows[1].stage=='OWNERSHIP_PROBE' and rows[1].d.eventKind=='HOOKS' and rows[1].d.count==11 and rows[1].d.failureDetail=='NONE',tostring(rows[1].d.count)..tostring(rows[1].d.failureDetail))
        local c=own();lose(c,3,450);assert(#rows==1) -- gate still closed
        Events.PlayerTurnActivated.Fire(0)
        assert(rows[2].d.eventKind=='GATE_OPEN' and rows[2].d.reason=='TURN_ACTIVATED')
        Events.LoadScreenClose.Fire();assert(#rows==2) -- opens once
        hop(c,4,602,CityTransferTypes.BY_GIFT,3)
        local found=false;for _,r in ipairs(rows)do found=found or r.d.eventKind=='CityTransfered' end;assert(found)
        """)

    def test_withdrawal_refusal_names_open_exits(self):
        self.probe()
        self.run_lua("""
        local c=own();store.RegisterExit('test_stuck',function()return false end)
        lose(c,3,450)
        hop(c,0,700,CityTransferTypes.BY_GIFT,3)
        assert(T.record(c).stage=='HELD_TRANSFER')
        local exit,ret
        for _,r in ipairs(shared.OwnershipFailures.rows)do
         if r.stage=='EXIT' then exit=r elseif r.stage=='RETURN' then ret=r end
        end
        assert(exit and exit.reason=='EXIT_CLEANUP_UNCONFIRMED' and exit.detail=='test_stuck:1',failures())
        assert(ret and ret.reason=='RETURN_WITHDRAWAL_UNCONFIRMED' and ret.detail=='1of2|test_stuck:1',tostring(ret and ret.detail))
        local emitted
        for _,r in ipairs(rows)do if r.d.phase=='RETURN' then emitted=r.d end end
        assert(emitted and emitted.failureDetail=='1of2|test_stuck:1',kinds())
        """)

    def test_runtime_exit_error_keeps_file_line_and_message(self):
        # B559 native: NetworkBridge failed with a codeless runtime error the probe dropped.
        self.probe()
        self.run_lua("""
        local c=own()
        store.RegisterExit('test_broken',function()error('[string "/game data/Some Folder/Mods/SpecializationP0/NetworkBridge.lua"]:345: attempt to index field \\'provenance\\' (a nil value)',0)end)
        lose(c,3,450)
        local exit;for _,r in ipairs(shared.OwnershipFailures.rows)do if r.stage=='EXIT' then exit=r end end
        assert(exit and exit.reason:find('^NetworkBridge.lua:345: attempt to index') and not exit.reason:find('Folder',1,true),exit and exit.reason)
        Events.PlayerTurnActivated.Fire(0)
        local emitted;for _,r in ipairs(rows)do if r.d.phase=='EXIT' then emitted=r.d end end
        assert(emitted and emitted.reason=='UNPARSED' and emitted.failureDetail=='test_broken:1',kinds())
        assert(emitted.failureSite=='NB345' and emitted.failureSiteMore==nil,tostring(emitted.failureSite))
        assert(emitted.failureText=='attempt_to_index_field__provenance___a_nil_value_',emitted.failureText)
        """)

    def test_native_position_chain_is_split_from_the_message(self):
        # B560 native: a file:line: chain filled the 100-character text before the message.
        self.probe()
        self.run_lua("""
        local c=own();local chain={}
        for i=1,20 do chain[#chain+1]=(i%2==0 and 'CityProgressionStore' or 'NetworkBridge')..'.lua:'..(1000+i)..':' end
        local message=table.concat(chain,' ')..' attempt to perform arithmetic on field \\'inputRevision\\' (a nil value)'
        store.RegisterExit('test_chain',function()error(message,0)end)
        lose(c,3,450)
        local exit;for _,r in ipairs(shared.OwnershipFailures.rows)do if r.stage=='EXIT' then exit=r end end
        assert(exit and exit.reason==message,exit and #exit.reason)
        Events.PlayerTurnActivated.Fire(0)
        local emitted;for _,r in ipairs(rows)do if r.d.phase=='EXIT' then emitted=r.d end end
        assert(emitted.failureText=='attempt_to_perform_arithmetic_on_field__inputRevision___a_nil_value_',emitted.failureText)
        local site=emitted.failureSite..emitted.failureSiteMore
        assert(emitted.failureSite:sub(1,15)=='NB1001|CPS1002|' and #emitted.failureSite==100 and site:sub(-15)=='|NB1019|CPS1020',site)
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
