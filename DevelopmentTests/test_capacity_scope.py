"""7B. Actual capacity, Store and team owner, simulated native enumeration."""
import unittest

from test_restructuring_destruction import runtime


MEASURE = """
local before=shared.EffectiveFacts.Read
local read=svc.Read
visits,unrelated,teams,scans=0,0,0,0
local units=Players[0]:GetUnits()
local list=units.Members
units.Members=function(...)
 scans=scans+1
 return list(...)
end
Players[0].GetUnits=function()return units end
shared.EffectiveFacts.Read=function(pid,city)
 visits=visits+1
 if city~=source then unrelated=unrelated+1 end
 return before(pid,city)
end
svc.Read=function(...)teams=teams+1;return read(...)end
function allocate(n)pool.Set(0,{[c:GetID()]=4,[source:GetID()]=n,[other:GetID()]=2})end
"""


class CapacityScope(unittest.TestCase):
    def test_loss_and_return_are_local_and_immediate(self):
        runtime().execute("""
        local marker='BUILDING_SPC_RESTRUCTURING_ACCESS'
        local unit=Z.team(401,false)
        """+MEASURE+"""
        allocate(3)
        assert(not source.markers[marker] and visits==1 and unrelated==0)
        allocate(4)
        assert(source.markers[marker] and visits==2 and unrelated==0)
        assert(scans==0 and teams==0 and not shared.NativeFacts.errors.CAPACITY_LISTENER)
        Events.PlayerTurnActivated.Fire(0)
        assert(scans==1 and teams==1 and unrelated==2 and visits==5)
        """)

    def test_multiple_changed_cities_still_refresh_together(self):
        runtime().execute(MEASURE+"""
        pool.Set(0,{[c:GetID()]=3,[source:GetID()]=3,[other:GetID()]=2})
        assert(visits==2 and unrelated==1 and scans==0)
        assert(not source.markers.BUILDING_SPC_RESTRUCTURING_ACCESS)
        assert(not shared.NativeFacts.errors.CAPACITY_LISTENER)
        """)


class PhaseLifetime(unittest.TestCase):
    def test_capacity_reader_releases_phase_on_success_and_failure(self):
        for fail in (False, True):
            with self.subTest(fail=fail):
                runtime().execute("""
                local ef=shared.EffectiveFacts
                local fail=...
                local phases=setmetatable({},{__mode='k'})
                local function use()
                 local token=ef.PhaseToken()
                 phases[token]=true
                 assert(ef.Read(0,source).active==4)
                 collectgarbage('collect')
                 assert(ef.PhaseToken()==token and phases[token])
                 if fail then error('EXIT_DURING_READ',0)end
                end
                local ok,why=pcall(ef.WithPhase,'LEDGER',use)
                assert(ok~=fail and (ok or why=='EXIT_DURING_READ'))
                collectgarbage('collect');collectgarbage('collect')
                assert(not next(phases) and not ef.PhaseToken())
                """, fail)
