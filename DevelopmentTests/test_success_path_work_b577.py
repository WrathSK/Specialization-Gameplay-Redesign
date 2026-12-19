"""B577 (B566 Advisor S8/S9/S10): repeated success-path work removed with the same
results. Counts are local fixture reads, not native performance claims.
"""
import unittest

import test_management_capacity as capacity
import test_pu03_delivery as delivery
from test_qualification_loss_ordering import CAPACITY, manuscript_run


class RetrySnapshot(unittest.TestCase):
    SCAN = r'''
    scans=0;local rawpairs=pairs
    pairs=function(t)local _,v=next(t);if type(v)=='table' and v.row~=nil and v.state~=nil then scans=scans+1 end;return rawpairs(t)end
    '''

    def run_case(self, armed):
        c = delivery.registry()
        c.execute(self.SCAN)
        c.execute("""
        fc.RegisterConsumer('Owner',function(e)if e.city==999 or released then return receipt(e)end;return false end,{kinds={'NETWORK'},delivery='RESPONSIBILITY'})
        for i=1,50 do emit(i,nil,i)end;fc.Flush();assert(fc.retained==50)
        if ARMED then wake('Owner','READY',fc.sequence)end
        scans=0;emit(999,nil,1);fc.Flush()
        """.replace('ARMED', 'true' if armed else 'false'))
        return c

    def test_no_armed_retry_skips_the_retained_walk(self):
        c = self.run_case(False)
        self.assertEqual(c.eval('scans'), 0)
        self.assertEqual(c.eval('fc.retained'), 50)

    def test_armed_retry_still_snapshots_and_delivers(self):
        c = self.run_case(True)
        self.assertGreaterEqual(c.eval('scans'), 1)
        c.execute("released=true;wake('Owner','READY',fc.sequence);fc.Flush()")
        self.assertLess(c.eval('fc.retained'), 50)


class CapacityPhase(unittest.TestCase):
    def make(self):
        l = capacity.runtime()
        l.execute("""
        reads=0;local get=Game.GetProperty
        Game.GetProperty=function(self,k)if k==SPCManagementCapacity.KEY..'0' then reads=reads+1 end;return get(self,k)end
        token=nil;gen=1
        shared.EffectiveFacts.PhaseToken=function()if token then return token,gen end end
        assert(set({[1]=4,[2]=2}));nextTurn();nextTurn()
        """)
        return l

    def test_one_read_per_phase_and_fresh_after_write_or_generation(self):
        l = self.make()
        l.execute("""
        token={};reads=0
        assert(eff(1)==2 and eff(2)==2 and eff(1)==2 and eff(3)==0);assert(reads==1)
        assert(set({[2]=4}));reads=0;assert(eff(2)==2 and reads==1) -- write drops the phase copy
        gen=gen+1;reads=0;eff(1);eff(2);assert(reads==1)
        token={};reads=0;eff(1);assert(reads==1)                 -- a new phase reads again
        token=nil;reads=0;eff(1);eff(2);assert(reads==2)         -- no phase: unchanged behaviour
        nextTurn();token={};reads=0;assert(eff(1)==3 and reads==1)
        """)


class LocalCapacity(unittest.TestCase):
    def test_changed_city_only_is_audited(self):
        manuscript_run(r'''
        local reads={};local read=shared.EffectiveFacts.Read
        shared.EffectiveFacts.Read=function(pid,c)reads[c:GetID()]=(reads[c:GetID()] or 0)+1;return read(pid,c)end
        S.begin(A);S.begin(B);assert(S.state(A).pending and S.state(B).pending)
        reads={};setcap(A,4);assert((reads[B:GetID()] or 0)==0 and (reads[A:GetID()] or 0)>0)
        setcap(A,3);assert(not S.state(A).pending and S.state(B).pending)
        ''')

    def test_released_reservation_still_reopens_the_other_city(self):
        l = manuscript_run('')
        l.execute(r'''
        -- one manuscript left after spending one: A reserves it, B waits
        S.begin(A);S.endturn();assert(S.prepared(A))
        S.begin(B);Events.GameCoreEventPublishComplete.Fire();assert(S.state(B).pending)
        local c3=S.city(3);Events.GameCoreEventPublishComplete.Fire()
        assert(S.view(c3).reason=='RMS_NO_MANUSCRIPT')
        setcap(B,3);Events.GameCoreEventPublishComplete.Fire()
        assert(not S.state(B).pending and S.view(c3).stage=='AVAILABLE')
        ''')


if __name__ == '__main__':
    unittest.main()
