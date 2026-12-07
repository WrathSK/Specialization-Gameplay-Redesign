"""B565 governor-point probe: records native governor reads and events, never
throws, and stops cleanly. LOCAL only; native availability is USER_GAME_TEST_REQUIRED."""
from pathlib import Path
import unittest

from lupa.lua51 import LuaRuntime

ROOT = Path(__file__).resolve().parents[1]
M = ROOT / 'Mod'

HARNESS = """
rows={}
SPCExpeditionTrainingDiagnostics={New=function(P,role)return {id=role,Record=function(stage,d)rows[#rows+1]={stage=stage,d=d}end}end}
local function event()local e={fns={}};function e.Add(fn)e.fns[#e.fns+1]=fn end
 function e.Remove(fn)for i,f in ipairs(e.fns)do if f==fn then table.remove(e.fns,i)end end end
 function e.Fire(...)for _,f in ipairs(e.fns)do f(...)end end;return e end
Events={GovernorPointsChanged=event(),GovernorPromoted=event(),LoadScreenClose=event(),PlayerTurnActivated=event()}
turn=10
Game={GetCurrentGameTurn=function()return turn end,GetLocalPlayer=function()return 0 end}
points,spent=2,1
governors={GetGovernorPoints=function(self)return points end,GetGovernorPointsSpent=function(self)return spent end}
Players={[0]={GetGovernors=function(self)return governors end},[1]={GetGovernors=function(self)return governors end}}
P={Field=function(t,k)return t and t[k] end,IsTestPlayer=function(pid)return pid==0 end}
"""


class GovernorPointsProbe(unittest.TestCase):
    def setUp(self):
        self.lua = LuaRuntime()
        self.lua.execute(HARNESS)
        self.lua.execute((M / 'GovernorPointsDiagnostics.lua').read_text())

    def test_reads_and_events_are_recorded_for_the_test_player_only(self):
        self.lua.execute("""
        SPCGovernorPointsDiagnostics.Start(P,'GOVERNOR_POINTS_GP')
        local s=rows[1].d
        assert(s.point=='START' and s.governorPoints==2 and s.governorPointsSpent==1 and s.readStatus=='OK|OK')
        assert(s.count==4 and s.reason=='GovernorAppointed|LoadGameViewStateDone',s.reason)
        Events.GovernorPointsChanged.Fire(1,1);assert(#rows==1) -- other player ignored
        points=3;Events.GovernorPointsChanged.Fire(0,1)
        assert(rows[2].d.eventKind=='GovernorPointsChanged' and rows[2].d.eventDelta==1 and rows[2].d.governorPoints==3)
        Events.PlayerTurnActivated.Fire(0);Events.PlayerTurnActivated.Fire(0);assert(#rows==3) -- once per turn
        Events.LoadScreenClose.Fire();assert(rows[4].d.point=='LOAD')
        """)

    def test_missing_api_is_recorded_not_thrown_and_stop_unhooks(self):
        self.lua.execute("""
        governors={GetGovernorPoints=function(self)error('no')end}
        SPCGovernorPointsDiagnostics.Start(P,'GOVERNOR_POINTS_UI')
        assert(rows[1].d.readStatus=='READ_ERROR|NO_METHOD' and rows[1].d.governorPoints==nil)
        SPCGovernorPointsDiagnostics.Stop('GOVERNOR_POINTS_UI')
        Events.GovernorPointsChanged.Fire(0,1);assert(#rows==1)
        """)

    def test_packaged_in_gameplay_and_ui(self):
        modinfo = (M / 'SpecializationP0.modinfo').read_text()
        self.assertEqual(modinfo.count('<File>GovernorPointsDiagnostics.lua</File>'), 2)
        self.assertIn("SPCGovernorPointsDiagnostics.Start(P,'GOVERNOR_POINTS_GP')", (M / 'Gameplay.lua').read_text())
        self.assertIn('SPCGovernorPointsDiagnostics.Start(SPCP0,"GOVERNOR_POINTS_UI")', (M / 'UI/ManagementCapacityPreview.lua').read_text())


if __name__ == '__main__':
    unittest.main()
