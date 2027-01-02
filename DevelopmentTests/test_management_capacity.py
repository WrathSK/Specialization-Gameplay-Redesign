"""B566 management capacity (D0067 + D0073) with the actual module, EffectiveFacts
ACTIVE rule and Gameplay request wiring. LOCAL only; native timing is
USER_GAME_TEST_REQUIRED."""
from pathlib import Path
import unittest

from lupa.lua51 import LuaRuntime

ROOT = Path(__file__).resolve().parents[1]
M = ROOT / 'Mod'

HARNESS = """
local function event()local e={fns={}};function e.Add(fn)e.fns[#e.fns+1]=fn end
 function e.Fire(...)for _,f in ipairs(e.fns)do f(...)end end;return e end
Events={GovernorPointsChanged=event(),CityRemovedFromMap=event()}
turn=60;props={};points=10;writes=0
Game={GetCurrentGameTurn=function()return turn end,GetProperty=function(self,k)return props[k]end}
function fixtureCity(id)return {GetID=function()return id end,GetOwner=function(self)return self.owner end,owner=0,
 GetName=function()return 'LOC_CITY_NAME_'..id end}end
cities={[1]=fixtureCity(1),[2]=fixtureCity(2),[3]=fixtureCity(3)}
Players={[0]={GetGovernors=function()return {GetGovernorPoints=function()return points end}end,
 GetCities=function()return {FindID=function(_,id)return cities[id]end,
  Members=function()local ids={};for id in pairs(cities)do ids[#ids+1]=id end;table.sort(ids)
   local i=0;return function()i=i+1;local id=ids[i];if id then return i,cities[id]end end end}end}}
local function copy(v)if type(v)~='table'then return v end;local r={};for k,x in pairs(v)do r[k]=copy(x)end;return r end
P={Field=function(t,k)return t and t[k]end,IsTestPlayer=function(pid)return pid==0 end,
 SetProperty=function(obj,k,v)writes=writes+1;props[k]=copy(v)end}
invalidations=0;emitted={};listened={}
shared={EffectiveFacts={Invalidate=function()invalidations=invalidations+1 end,
  Read=function(pid,c)return {specialization=c:GetID()==3 and 'NONE' or 'RESEARCH',potential=4,active=0}end},
 NativeFacts={Capacity=function(pid,ids)local t={};for _,id in ipairs(ids)do t[#t+1]=id end;table.sort(t);emitted[#emitted+1]=table.concat(t,',')end}}
"""


def runtime():
    lua = LuaRuntime()
    lua.execute(HARNESS)
    lua.execute((M / 'ManagementCapacity.lua').read_text())
    lua.execute("""
    C=SPCManagementCapacity.Start(P,shared)
    function eff(id)return C.Effective(0,cities[id])end
    function set(t)return pcall(C.Set,0,t)end
    function nextTurn()turn=turn+1;C.Tick(0)end
    function row(id)return props[SPCManagementCapacity.KEY..'0'].cities[tostring(id)]end
    """)
    return lua


class Rules(unittest.TestCase):
    def setUp(self):
        self.lua = LuaRuntime()
        self.lua.execute((M / 'ManagementCapacity.lua').read_text())

    def test_design_arrival_table(self):
        # Shared.md: 4 points at T60 arrive 0,1,2,3,4 over T60..T64.
        self.lua.execute("""
        local K=SPCManagementCapacity;local e=K.Assign(K.Empty(7),4);local seen={e.effective}
        for _=1,4 do e=K.Advance(e);seen[#seen+1]=e.effective end
        assert(table.concat(seen,',')=='0,1,2,3,4' and e.allocated==4 and e.residual==0)
        """)

    def test_design_residual_table(self):
        # D0073: withdraw all 4 at T60, re-allocate 4 at T60/T61/T62/T64.
        self.lua.execute("""
        local K=SPCManagementCapacity
        local full={cityID=7,allocated=4,effective=4,residual=0}
        local function after(waits)
         local e=K.Assign(full,0);assert(e.effective==0 and e.residual==4 and e.allocated==0)
         for _=1,waits do e=K.Advance(e)end
         e=K.Assign(e,4);local seen={e.effective}
         while e.effective<4 do e=K.Advance(e);seen[#seen+1]=e.effective end
         return table.concat(seen,',')
        end
        assert(after(0)=='4');assert(after(1)=='3,4');assert(after(2)=='2,3,4');assert(after(4)=='0,1,2,3,4')
        """)

    def test_partial_withdrawal_and_unarrived_points(self):
        self.lua.execute("""
        local K=SPCManagementCapacity
        local e=K.Assign({cityID=1,allocated=4,effective=2,residual=0},1)
        assert(e.effective==1 and e.residual==1) -- only arrived points become residual
        e=K.Assign({cityID=1,allocated=4,effective=2,residual=0},2);assert(e.effective==2 and e.residual==0)
        e=K.Assign({cityID=1,allocated=1,effective=1,residual=4},4);assert(e.effective==4 and e.residual==1)
        e=K.Assign({cityID=1,allocated=0,effective=0,residual=4},4);e=K.Assign(e,4);assert(e.effective==4)
        e=K.Assign({cityID=1,allocated=4,effective=4,residual=3},0);assert(e.residual==4,'residual is capped at 4')
        assert(not pcall(K.Assign,{cityID=1,allocated=0,effective=0,residual=0},5))
        """)

    def test_request_parse_is_strict(self):
        self.lua.execute("""
        local K=SPCManagementCapacity;local t=K.Parse('458757:4;3:0');assert(t[458757]==4 and t[3]==0)
        for _,bad in ipairs({'','1:5','1:-1','a:1','1:1;1:2','1:1;','1:1:1',' 1:1'})do
         assert(not pcall(K.Parse,bad),bad)
        end
        """)


class Runtime(unittest.TestCase):
    def test_summary_only_advances_after_successful_tick_including_empty_and_reload(self):
        runtime().execute("""
        Events.GovernorPointsChanged.Fire(0)
        assert(shared.CapacitySummary.completedTurn==nil and writes==0)
        C.Tick(0)
        assert(shared.CapacitySummary.completedTurn==60 and writes==0)
        assert(set({[1]=2}) and shared.CapacitySummary.completedTurn==60)
        local initial=shared.CapacitySummary
        turn=61
        Events.GovernorPointsChanged.Fire(0);Events.CityRemovedFromMap.Fire(0,3)
        assert(shared.CapacitySummary.completedTurn==60)
        local notify=shared.NativeFacts.Capacity
        shared.NativeFacts.Capacity=function(...)
          assert(shared.CapacitySummary.completedTurn==60 and eff(1)==1 and invalidations==1)
          notify(...)
        end
        C.Tick(0);shared.NativeFacts.Capacity=notify
        assert(initial.completedTurn==60 and shared.CapacitySummary.completedTurn==61)
        assert(set({[1]=0}) and eff(1)==0 and shared.CapacitySummary.completedTurn==61)
        assert(set({[1]=2}) and eff(1)==1 and shared.CapacitySummary.completedTurn==61)
        local savedWrites=writes
        shared.CapacitySummary=nil;C=SPCManagementCapacity.Start(P,shared)
        C.Tick(0)
        assert(shared.CapacitySummary.completedTurn==61 and writes==savedWrites)
        assert(props[SPCManagementCapacity.KEY..'0'].completedTurn==nil)
        turn=62
        shared.NativeFacts.Capacity=function()error("FIRST_NOTIFY_FAILURE",0)end
        local ok,cause=pcall(C.Tick,0)
        assert(not ok and cause=="FIRST_NOTIFY_FAILURE" and shared.CapacitySummary.completedTurn==61)
        Events.GovernorPointsChanged.Fire(0)
        assert(shared.CapacitySummary.completedTurn==61)
        """)

    def test_set_tick_and_active_notifications(self):
        lua = runtime()
        lua.execute("""
        assert(eff(1)==0 and writes==0 and shared.CapacitySummary==nil)
        assert(set({[1]=4,[2]=2}));assert(eff(1)==0 and eff(2)==0 and writes==1)
        assert(#emitted==0,'no arrived change, no ACTIVE emission')
        assert(shared.CapacitySummary.used==6 and shared.CapacitySummary.total==10)
        C.Tick(0);assert(writes==1,'same turn is a no-op')
        nextTurn();assert(eff(1)==1 and eff(2)==1 and emitted[1]=='1,2' and invalidations==1)
        nextTurn();nextTurn();nextTurn();assert(eff(1)==4 and eff(2)==2)
        -- Withdrawal is immediate and lowers ACTIVE in the same turn.
        assert(set({[1]=1}));assert(eff(1)==1 and emitted[#emitted]=='1' and row(1).residual==3)
        assert(set({[1]=4}));assert(eff(1)==4 and row(1).residual==0,'same-turn return restores at once')
        """)

    def test_pool_city_and_whole_draft_rejections(self):
        lua = runtime()
        lua.execute("""
        assert(set({[1]=4,[2]=4}))
        local ok,err=set({[3]=3});assert(not ok and err:find('CAPACITY_POOL_EXCEEDED'))
        ok,err=set({[3]=2,[9]=1});assert(not ok and err:find('CAPACITY_CITY_NOT_OWNED'))
        assert(row(3)==nil and writes==1,'a rejected draft changes nothing')
        assert(set({[1]=2,[3]=4}),'one draft may move points between cities')
        assert(row(1).allocated==2 and row(3).allocated==4)
        points=12;Events.GovernorPointsChanged.Fire(0);assert(shared.CapacitySummary.total==12)
        """)

    def test_loss_releases_and_recapture_starts_from_zero(self):
        lua = runtime()
        lua.execute("""
        assert(set({[1]=4,[2]=4}));for _=1,4 do nextTurn()end;assert(eff(1)==4)
        cities[1].owner=5;cities[1]=nil -- conquered: the old city ID leaves the player
        nextTurn();assert(row(1)==nil,'the lost entry is dropped at the next write')
        assert(shared.CapacitySummary.used==4 and set({[2]=4,[3]=2}),'released points are free again')
        cities[7]={GetID=function()return 7 end,GetOwner=function()return 0 end,GetName=function()return 'X'end}
        assert(eff(7)==0,'a recaptured city has a new ID and no allocation or residual')
        """)

    def test_catch_up_after_unseen_turns_and_view(self):
        lua = runtime()
        lua.execute("""
        assert(set({[1]=3}));turn=62;C.Tick(0);assert(eff(1)==2,'a save made before activation catches up')
        turn=90;C.Tick(0);assert(eff(1)==3)
        local v=C.View(0);assert(v.total==10 and v.used==3 and #v.cities==3)
        assert(v.cities[1].allocated==3 and v.cities[1].effective==3 and v.cities[1].specialization=='RESEARCH')
        assert(v.cities[3].specialization=='NONE' and v.cities[3].allocated==0 and v.cities[3].name=='LOC_CITY_NAME_3')
        props[SPCManagementCapacity.KEY..'0'].cities['1'].effective=4
        assert(not pcall(eff,1),'an invalid saved ledger fails fast')
        """)


class Removal(unittest.TestCase):
    """B568: a city leaving the player refreshes the HUD summary at once."""
    def test_city_removed_republishes_summary_without_writing(self):
        lua = runtime()
        lua.execute("""
        points=22;assert(set({[1]=4,[2]=4}));local rev=shared.CapacitySummary.revision
        assert(shared.CapacitySummary.used==8 and shared.CapacitySummary.total==22)
        local w=writes;cities[1].owner=62;cities[1]=nil -- Free City conversion
        Events.CityRemovedFromMap.Fire(5,1);assert(shared.CapacitySummary.revision==rev,'other players are ignored')
        Events.CityRemovedFromMap.Fire(0,1)
        assert(shared.CapacitySummary.used==4 and shared.CapacitySummary.total==22 and shared.CapacitySummary.revision==rev+1)
        assert(writes==w and row(1).allocated==4,'summary only: the ledger drops the entry at its next write')
        nextTurn();assert(row(1)==nil and shared.CapacitySummary.used==4)
        """)


TRACE = """
records={}
results={ManagementCapacity=function(stage,data)
 local r={stage=stage};for k,v in pairs(data)do r[k]=v end;records[#records+1]=r
end}
function find(stage,point)for _,r in ipairs(records)do if r.stage==stage and (point==nil or r.point==point)then return r end end end
function count(stage)local n=0;for _,r in ipairs(records)do if r.stage==stage then n=n+1 end end;return n end
"""


def trace_keys():
    """Fields the B205 ring keeps; anything else is silently dropped."""
    import re
    text = (M / 'ExpeditionTrainingDiagnostics.lua').read_text()
    keys = set()
    for name in ('local keys=', 'local extraKeys='):
        a = text.index(name)
        keys |= set(re.findall(r"'(\w+)'", text[a:text.index('}', a)]))
    return keys


class Trace(unittest.TestCase):
    """B568 development trace: every capacity step leaves a B205 record."""
    def test_records_cover_set_tick_active_view_removal_and_request(self):
        lua = LuaRuntime()
        lua.execute(TRACE)
        lua.execute(HARNESS)
        lua.execute((M / 'ManagementCapacity.lua').read_text())
        lua.execute("""C=SPCManagementCapacity.Start(P,shared,results.ManagementCapacity);shared.ManagementCapacity=C""")
        capacity_request(lua)
        lua.execute("""
        request(0,{Action='CAPACITY_SET',Token='a',Allocations='1:4;2:2'})
        local s=find('CAPACITY_SET_CITY');assert(s.owner==0 and s.allocatedBefore==0 and s.allocated==4 and s.effective==0)
        assert(count('CAPACITY_SET_CITY')==2)
        local p=find('CAPACITY_PUBLISH','SET');assert(p.capacityUsed==6 and p.capacityTotal==10 and p.cityCount==2)
        local q=find('CAPACITY_REQUEST');assert(q.requestAction=='CAPACITY_SET' and q.requestResult==true and q.viewResult==true)
        request(0,{Action='CAPACITY_SET',Token='b',Allocations='3:4;1:4;2:4'})
        q=records[#records];assert(q.stage=='CAPACITY_REQUEST' and q.requestResult==false and q.reason=='CAPACITY_POOL_EXCEEDED')
        turn=turn+1;C.Tick(0)
        local t=find('CAPACITY_TICK','ADVANCE');assert(t.ledgerTurn==60 and t.steps==1)
        local tc=find('CAPACITY_TICK_CITY');assert(tc.effectiveBefore==0 and tc.effective==1)
        assert(count('CAPACITY_ACTIVE_CHANGED')==2 and find('CAPACITY_PUBLISH','TICK'))
        C.Tick(0);assert(find('CAPACITY_TICK','CURRENT'))
        local v=find('CAPACITY_VIEW');assert(v.capacityUsed==6 and v.cityCount==3 and count('CAPACITY_VIEW_CITY')==6,'two requests, two views')
        assert(find('CAPACITY_VIEW_CITY').readStatus=='OK')
        cities[1]=nil;Events.CityRemovedFromMap.Fire(0,1)
        local r=find('CAPACITY_CITY_REMOVED');assert(r.city==1 and r.tracked==true and r.allocated==4 and r.effective==1)
        assert(find('CAPACITY_PUBLISH','CITY_REMOVED').capacityUsed==2)
        points=12;Events.GovernorPointsChanged.Fire(0);assert(find('CAPACITY_PUBLISH','GOVERNOR_POINTS').capacityTotal==12)
        """)
        keys = trace_keys()
        used = set()
        for r in lua.eval('records').values():
            used |= {k for k in r.keys() if k != 'stage'}
        self.assertFalse(used - keys, 'trace fields missing from the B205 key list')

    def test_ui_records_hud_send_and_reply(self):
        ui = (M / 'UI' / 'ManagementCapacityPreview.lua').read_text()
        for stage in ('CAPACITY_HUD', 'CAPACITY_UI_SEND', 'CAPACITY_UI_REPLY'):
            self.assertIn('note("%s"' % stage, ui)
        self.assertIn('OpenTrace(SPCExpeditionTrainingDiagnostics, P, "CAPACITY_UI")', ui)
        import re
        fields = set(re.findall(r'(\w+) = ', ' '.join(re.findall(r'note\("CAPACITY_\w+", \{(.*?)\}\)', ui, re.S))))
        self.assertFalse(fields - trace_keys())


def capacity_request(lua):
    """The actual CAPACITY_READ/SET branch of Gameplay.lua as a function."""
    text = (M / 'Gameplay.lua').read_text()
    a = text.index('  if params.Action=="CAPACITY_READ" or params.Action=="CAPACITY_SET" then')
    b = text.index('\n  end\n', a) + len('\n  end\n')
    lua.execute('P.Scalar=tostring;results=results or {};function request(playerID,params)\n' + text[a:b] + 'end')


class Recapture(unittest.TestCase):
    """B630. The observed old ledger key survived outside the four current rows.
    FindID resolving to the new object is one simulated explanation for that split.
    """
    ROSTER = """
    local old,new,keeper,other,capital=131073,327681,262147,196610,65536
    cities={[keeper]=fixtureCity(keeper),[other]=fixtureCity(other),[capital]=fixtureCity(capital)}
    local getCities=Players[0].GetCities
    local scans=0
    Players[0].GetCities=function(self)
      local list=getCities(self)
      local find,members=list.FindID,list.Members
      function list:FindID(id)
        if id==old and cities[new] then return cities[new] end
        return find(self,id)
      end
      function list:Members()scans=scans+1;return members(self)end
      return list
    end
    """
    RETURN = ROSTER + """
    cities[old]=fixtureCity(old)
    points=...;turn=1
    assert(set({[keeper]=4,[old]=2}))
    nextTurn();nextTurn();nextTurn()
    assert(turn==4 and eff(old)==2 and shared.CapacitySummary.used==6)
    local w=writes
    cities[old]=nil;Events.CityRemovedFromMap.Fire(0,old)
    assert(shared.CapacitySummary.used==4 and writes==w)
    cities[new]=fixtureCity(new)
    assert(eff(new)==0 and row(old).allocated==2)
    """

    def test_read_and_hud_agree_after_same_turn_return(self):
        lua = runtime()
        capacity_request(lua)
        lua.execute(self.RETURN + """
        local n=scans
        request(0,{Action='CAPACITY_READ',Token='returned'})
        local view=shared.CapacityReply.view
        local sum,byID=0,{}
        for _,r in ipairs(view.cities)do sum=sum+r.allocated;byID[r.cityID]=r end
        assert(#view.cities==4 and sum==4 and not byID[old])
        assert(view.used==sum,'four allocated points counted as '..view.used)
        assert(byID[new].allocated==0 and byID[new].effective==0)
        assert(scans==n+1,'the view needs only its own row traversal')
        Events.GovernorPointsChanged.Fire(0)
        assert(shared.CapacitySummary.used==sum and writes==w)
        n=scans;Events.CityRemovedFromMap.Fire(62,old)
        assert(eff(new)==0 and eff(keeper)==3 and scans==n)
        """, 22)

    def test_stale_draft_rejected_and_freed_points_reusable(self):
        lua = runtime()
        capacity_request(lua)
        lua.execute(self.RETURN + """
        request(0,{Action='CAPACITY_SET',Token='old',Allocations=old..':0;'..keeper..':1'})
        local r=shared.CapacityReply
        assert(not r.ok and r.reason:find('CAPACITY_CITY_NOT_OWNED'),'departed ID accepted')
        assert(writes==w and row(keeper).allocated==4 and row(old).allocated==2 and r.view.used==4)
        request(0,{Action='CAPACITY_SET',Token='new',Allocations=new..':1;'..other..':1'})
        r=shared.CapacityReply
        assert(r.ok and r.view.used==6 and shared.CapacitySummary.used==6)
        assert(writes==w+1 and not row(old) and eff(new)==0 and eff(other)==0)
        nextTurn()
        assert(eff(new)==1 and eff(other)==1 and eff(keeper)==4)
        assert(emitted[#emitted]=='196610,262147,327681')
        """, 6)

    def test_saved_departed_entry_excluded_before_normal_tick_prunes_it(self):
        lua = runtime()
        lua.execute(self.ROSTER + """
        turn=4;points=22;cities[new]=fixtureCity(new)
        props[SPCManagementCapacity.KEY..'0']={schema=1,turn=4,cities={
          [tostring(old)]={cityID=old,allocated=2,effective=2,residual=1},
          [tostring(keeper)]={cityID=keeper,allocated=4,effective=3,residual=0},
          [tostring(other)]={cityID=other,allocated=4,effective=0,residual=0}}}
        C.Tick(0)
        assert(shared.CapacitySummary.used==8,'departed allocation counted on load')
        assert(writes==0 and row(old) and eff(new)==0 and #emitted==0)
        for i=1,4 do
          nextTurn()
          assert(not row(old) and eff(new)==0 and eff(other)==i and shared.CapacitySummary.used==8)
          assert(emitted[i]==(i==1 and '196610,262147' or '196610'))
        end
        assert(writes==4 and #emitted==4 and invalidations==4)
        """)


class Reply(unittest.TestCase):
    """B567 (Advisor C5): the reply reports the action's own outcome."""
    def test_applied_set_stays_applied_when_the_view_fails(self):
        lua = runtime();capacity_request(lua)
        lua.execute("""
        shared.ManagementCapacity=C;local view=C.View;C.View=function()error('CAPACITY_VIEW_BROKEN')end
        request(0,{Action='CAPACITY_SET',Token='t1',Allocations='1:2'})
        local r=shared.CapacityReply
        assert(r.token=='t1' and r.ok==true and r.reason==nil and r.view==nil)
        assert(r.viewReason:find('CAPACITY_VIEW_BROKEN') and row(1).allocated==2)
        C.View=view
        """)

    def test_rejected_set_and_failed_read_are_not_applied(self):
        lua = runtime();capacity_request(lua)
        lua.execute("""
        shared.ManagementCapacity=C
        request(0,{Action='CAPACITY_SET',Token='t2',Allocations='1:4;2:4;3:4'})
        local r=shared.CapacityReply
        assert(r.ok==false and r.reason:find('CAPACITY_POOL_EXCEEDED') and r.view and r.viewReason==nil)
        C.View=function()error('CAPACITY_VIEW_BROKEN')end
        request(0,{Action='CAPACITY_READ',Token='t3'})
        r=shared.CapacityReply;assert(r.ok==false and r.reason:find('CAPACITY_VIEW_BROKEN') and r.view==nil)
        """)

    def test_unreadable_city_facts_are_unknown_not_unspecialized(self):
        lua = runtime()
        lua.execute("""
        local read=shared.EffectiveFacts.Read
        shared.EffectiveFacts.Read=function(pid,c)if c:GetID()==2 then error('FACTS_DOWN')end;return read(pid,c)end
        local v=C.View(0);assert(v.cities[2].specialization=='UNKNOWN' and v.cities[3].specialization=='NONE')
        """)
        ui = (M / 'UI' / 'ManagementCapacityPreview.lua').read_text()
        self.assertIn('unknown=city.specialization == "UNKNOWN"', ui)
        self.assertIn('LOC_SPC_CAP_CITY_FACTS_UNKNOWN', ui)
        self.assertIn('LOC_SPC_CAP_APPLIED_VIEW_FAILED', ui)
        text = (M / 'Text' / 'ManagementCapacityPreview.sql').read_text()
        for tag in ('LOC_SPC_CAP_CITY_FACTS_UNKNOWN', 'LOC_SPC_CAP_APPLIED_VIEW_FAILED'):
            self.assertEqual(text.count("'" + tag + "'"), 2, tag)


class Chain(unittest.TestCase):
    """B567: actual Set/Tick -> EffectiveFacts ACTIVE -> capacity notification ->
    an effect writer (Restructuring access marker) on the shared Store fixture.
    The fixture's NativeFacts forwards to its listeners; FactChanges emission is
    covered by the NativeFacts tests."""
    def test_allocation_arrival_withdrawal_and_return_reach_the_writer(self):
        from test_b247_restructuring import runtime as restructuring
        lua = restructuring(True)
        lua.execute((M / 'ManagementCapacity.lua').read_text())
        lua.execute("""
        points=8;Players[0].GetGovernors=function()return {GetGovernorPoints=function()return points end}end
        shared.NativeFacts.Capacity=function(pid,ids)T.capacity(pid)end
        -- The fixture guards Game writes to Store keys; the capacity ledger is its own key.
        local set,get=P.SetProperty,Game.GetProperty;local ledger={}
        local function mine(k)return type(k)=='string' and k:sub(1,#SPCManagementCapacity.KEY)==SPCManagementCapacity.KEY end
        P.SetProperty=function(o,k,v)if o==Game and mine(k)then ledger[k]=v;return end;return set(o,k,v)end
        Game.GetProperty=function(self,k)if mine(k)then return ledger[k]end;return get(self,k)end
        SPCManagementCapacity.Start(P,shared);local C=shared.ManagementCapacity
        local id=source:GetID();local now=Game.GetCurrentGameTurn()
        local function access()return source.markers.BUILDING_SPC_RESTRUCTURING_ACCESS end
        C.Set(0,{[id]=4});assert(T.control(source).active==0,'allocation arrives from the next turn')
        Game.GetCurrentGameTurn=function()return now+4 end;C.Tick(0)
        assert(T.control(source).active==4 and access())
        C.Set(0,{[id]=3});assert(T.control(source).active==3 and not access(),'withdrawal is immediate')
        C.Set(0,{[id]=4});assert(T.control(source).active==4 and access(),'same-turn return restores at once')
        """)


class Wiring(unittest.TestCase):
    def test_active_rule_requests_and_packaging(self):
        facts = (M / 'EffectiveFacts.lua').read_text()
        self.assertIn('math.min(out.potential,shared.ManagementCapacity.Effective(pid,city))', facts)
        self.assertNotIn('Governor', facts)
        gameplay = (M / 'Gameplay.lua').read_text()
        self.assertIn('params.Action=="CAPACITY_READ" or params.Action=="CAPACITY_SET"', gameplay)
        self.assertIn("composition.Run('ManagementCapacity',{'EffectiveFacts','NativeFacts'}", gameplay)
        self.assertNotIn('"GOVERNOR"', gameplay)
        store = (M / 'CityProgressionStore.lua').read_text()
        self.assertIn('pcall(capacity.Tick,pid)', store)
        modinfo = (M / 'SpecializationP0.modinfo').read_text()
        self.assertEqual(modinfo.count('<File>ManagementCapacity.lua</File>'), 2)
        self.assertNotIn('GovernorProbe', modinfo)
        self.assertFalse((M / 'Data' / 'GovernorProbe.sql').exists())
        for module in ('Probe.lua', 'RuntimeCore.lua'):
            self.assertNotIn('GovernorGate', (M / module).read_text())
        for name in ['EngineeringStudyProjects', 'ResearchManuscriptProjects', 'DialogueProjects', 'CrewProjects',
                     'LevelBannerState', 'Restructuring', 'UI/CityPotential', 'UI/UnitPanelActions',
                     'UI/CrewProjectOrder', 'UI/DialogueRefresh']:
            self.assertNotRegex((M / (name + '.lua')).read_text(), r"'Governor(Assigned|Established|Promoted|Changed)'", name)


if __name__ == '__main__':
    unittest.main()
