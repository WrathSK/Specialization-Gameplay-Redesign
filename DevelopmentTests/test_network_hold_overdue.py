"""B572 NET05: a network hold that lasts one full turn becomes a visible severe error.

Owner 2026-12-18: a hold started in turn T and still present when turn T+2
activates (all of T+1 passed) is overdue. Real NetworkBridge + NetworkInput.
Topology: source 4 -> hub 2 -> receivers 1 and 5. LOCAL only.
"""
import unittest
from functools import lru_cache
from xml.etree import ElementTree as ET
from test_current_localization import localized_rows
from lupa.lua55 import LuaRuntime
from refactor_harness import EF_DOUBLE_METHODS
from test_culture_network import ADAPT, BASE, M

ROUTES = "'0,4,0,2,10;0,2,0,1,11;0,2,0,5,12',3"
STUBS = r"""
notes={};traces={}
NotificationManager={SendNotification=function(pid,h,m,s,x,y)notes[#notes+1]={pid=pid,hash=h,message=m,summary=s,x=x,y=y}end}
DB={MakeHash=function(s)return s end}
Locale={Lookup=function(k,...)
 local args={...}
 return ((translations[k] or k):gsub('{(%d+)[^}]*}',function(i)return tostring(args[tonumber(i)])end))
end}
function turnTo(n)turn=n;fire('PlayerTurnActivated',0)end
function last(name)for i=#traces,1,-1 do if traces[i].stage==name then return traces[i].row end end end
function stages(name,key)local n=0;for _,t in ipairs(traces)do if t.stage==name and (key==nil or t.row.holdKey==key)then n=n+1 end end;return n end
"""


@lru_cache(None)
def texts():
    return localized_rows(ET.parse(M/'SpecializationP0.modinfo'), 'InGameActions')


def runtime(packet=True, *, observer='capture', language='zh_Hans_CN'):
    l = LuaRuntime(unpack_returned_tuples=True)
    l.globals().translations = l.table_from(texts()[language])
    l.execute(BASE); l.execute(ADAPT); l.execute(EF_DOUBLE_METHODS); l.execute(STUBS)
    l.globals().include = lambda name: l.execute((M/(name+'.lua')).read_text())
    l.execute((M/'NetworkBridge.lua').read_text())
    l.execute("function hold(stage,row)traces[#traces+1]={role='NETWORK_HOLD',stage=stage,row=row}end")
    if observer != 'capture':
        l.globals().hold = observer(l) if observer else None
    l.execute("SPCNetworkBridge.Start(P,shared,nil,nil,hold);net=shared.NetworkBridge;net.ready=true")
    l.execute("cities[4].kind='RESEARCH';cities[4].potential=4;cities[4].active=3")
    if packet:
        l.execute(f"send({ROUTES});fire('LoadScreenClose')")
    return l


def stuck_city(l):
    """In-session: city 4's facts become unreadable in turn 1 (RETAINED)."""
    l.execute(f"cities[4].fail=true;send({ROUTES})")


class HealthyNetwork(unittest.TestCase):
    def test_no_hold_over_turns(self):
        l = runtime()
        for t in (2, 3, 4):
            l.execute(f"turnTo({t})")
        self.assertEqual(l.eval("#notes"), 0)
        self.assertIsNone(l.eval("net.OverdueText(0)"))
        self.assertEqual(l.eval("stages('NETWORK_HOLD_START')"), 0)

    def test_same_turn_recovery_logs_start_and_end_only(self):
        l = runtime()
        stuck_city(l)
        self.assertEqual(l.eval("stages('NETWORK_HOLD_START','4')"), 1)
        l.execute(f"cities[4].fail=false;send({ROUTES})")
        self.assertEqual(l.eval("stages('NETWORK_HOLD_END','4')"), 1)
        for t in (2, 3):
            l.execute(f"turnTo({t})")
        self.assertEqual(l.eval("#notes"), 0)
        self.assertEqual(l.eval("stages('NETWORK_HOLD_OVERDUE')"), 0)


class CityHold(unittest.TestCase):
    def test_next_turn_start_is_not_yet_overdue(self):
        l = runtime()
        stuck_city(l)
        l.execute("turnTo(2)")
        self.assertEqual(l.eval("#notes"), 0)
        self.assertIsNone(l.eval("net.OverdueText(0)"))

    def test_full_turn_reports_once_at_the_city(self):
        l = runtime()
        stuck_city(l)
        l.execute("turnTo(2);turnTo(3)")
        self.assertEqual(l.eval("#notes"), 1)
        self.assertEqual(l.eval("notes[1].hash"), 'NOTIFICATION_SPC_NETWORK_HOLD_OVERDUE')
        self.assertEqual((l.eval("notes[1].x"), l.eval("notes[1].y")), (4, 10))
        self.assertIn('C4', l.eval("notes[1].summary"))
        self.assertEqual(l.eval("stages('NETWORK_HOLD_OVERDUE','4')"), 1)
        row = l.eval("last('NETWORK_HOLD_OVERDUE')")
        self.assertEqual((row.sinceTurn, row.turn, row.turns, row.reason), (1, 3, 2, 'RETAINED'))
        self.assertEqual(row.detail, 'TEMP_FACT_READ')
        text = l.eval("net.OverdueText(0)")
        self.assertIn('严重', text)
        self.assertIn('C4（自第1回合起，城市信息待确认，暂用上次结果）', text)
        self.assertIn('严重', l.eval("net.Report(0,cities[1])"))
        l.execute("turnTo(4);turnTo(5)")
        self.assertEqual(l.eval("#notes"), 1)

    def test_recovery_then_new_hold_restarts_the_clock(self):
        l = runtime()
        stuck_city(l)
        l.execute("turnTo(2);turnTo(3)")
        l.execute(f"cities[4].fail=false;send({ROUTES})")
        self.assertIsNone(l.eval("net.OverdueText(0)"))
        self.assertTrue(l.eval("last('NETWORK_HOLD_END').overdue"))
        l.execute(f"cities[4].fail=true;send({ROUTES});turnTo(4)")
        self.assertEqual(l.eval("#notes"), 1)
        l.execute("turnTo(5)")
        self.assertEqual(l.eval("#notes"), 2)


class WholeNetworkHold(unittest.TestCase):
    def test_no_packet_is_located_at_the_capital(self):
        l = runtime(packet=False)
        l.execute("fire('LoadScreenClose');turnTo(1);turnTo(2)")
        self.assertEqual(l.eval("#notes"), 0)
        l.execute("turnTo(3)")
        self.assertEqual(l.eval("#notes"), 1)
        self.assertEqual((l.eval("notes[1].x"), l.eval("notes[1].y")), (1, 10))
        self.assertIn('整个专业网络', l.eval("notes[1].summary"))
        self.assertIn('贸易路线待确认', l.eval("net.OverdueText(0)"))
        l.execute(f"send({ROUTES})")
        self.assertIsNone(l.eval("net.OverdueText(0)"))
        self.assertEqual(l.eval("stages('NETWORK_HOLD_END','NETWORK')"), 1)


if __name__ == '__main__':
    unittest.main()
