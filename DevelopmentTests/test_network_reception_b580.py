"""D0076–78. Real route bridge, effect writers, ordered delivery and UI in Lua 5.1.
The engine's amenity and mood calculation remains a native playtest.
"""
import sqlite3
import unittest
from test_network_effect_fact_receipts import composition
from test_research_guidance_unknown_source import CHAIR
from pathlib import Path

CURRENT_MODINFO = '671'

def install_exchange(lua):
    """Install the actual source writer with the fixture's Campus and GPP rows."""
    lua.execute("""
include('ResearchExchange')
local rows={};local original=P.Rows
for i=0,SPCResearchExchange.Bits-1 do
 local name='BUILDING_SPC_RESEARCH_EXCHANGE_'..i
 info[name]={Index=name,BuildingType=name,InternalOnly=1,PrereqDistrict='DISTRICT_CAMPUS',Housing=0,CitizenSlots=0}
 rows[#rows+1]={BuildingType=name,PointsPerTurn=2^i,GreatPersonClassType='GREAT_PERSON_CLASS_SCIENTIST'}
end
P.Rows=function(t)if t=='Building_GreatPersonPoints'then return rows end;return original(t)end
local read=shared.DistrictCompleteness.ReadFacts
shared.DistrictCompleteness.ReadFacts=function(pid,c)
 local result=read(pid,c)
 result.value.districts[1].id=c.id;result.value.districts[1].type='DISTRICT_CAMPUS'
 result.value.domains={DISTRICT_CAMPUS={value=4}}
 return result
end
SPCResearchExchange.Start(P,shared)
""")


def reception(ready=True, *, exchange=False):
    lua = composition(ready=False)
    lua.execute(CHAIR)
    if exchange:
        install_exchange(lua)
    lua.execute("""
properties={};ExposedMembers.SPC_P0=shared
function Game:GetProperty(k)return properties[k]end
function P.SetProperty(o,k,v)assert(o==Game);propertyWrites=propertyWrites+1;properties[k]=v end
for _,kind in ipairs({'RESEARCH','CULTURE','INDUSTRY'})do
 local name='BUILDING_SPC_NETWORK_COST_'..kind
 info[name]={Index=name,BuildingType=name,InternalOnly=1,PrereqDistrict='DISTRICT_CITY_CENTER'}
end
include('CityProgressionStore')
local base=shared.CityProgressionStore.Base
shared.CityProgressionStore.Base=function(pid,c)local b=base(pid,c);b.token=c.token;return b end
SPCCityProgressionStore.BindReception(P,shared.CityProgressionStore)
include('NetworkReception')
SPCNetworkReception.Start(P,shared);rc=shared.NetworkReception
-- Install the real ordered bindings with all tested owners present at registration.
SPCFactChanges.New(shared);fc=shared.FactChanges;bindings=SPCFactConsumerBindings.New(shared)
function view(id)return rc.views['0:'..id]end
function packet(id,enabled)
 local v=view(id)
 return {CityID=id,Token=v.token,Revision=v.revision,Epoch=net.epoch,Turn=turn,Enabled=enabled}
end
function switch(id,enabled)
 GameEvents.SPC_SetNetworkReception.Fire(0,packet(id,enabled));drain()
 assert(not rc.requestError,rc.requestError)
end
function cost(id)return #view(id).charged end
function current(id,kind)return cities[id].present['BUILDING_SPC_NETWORK_COST_'..kind]==true end
function setup()
 cities[3].kind='NONE';cities[3].active=0;cities[3].potential=0
 complete(4,1)
 all='0,1,0,2,10;0,4,0,2,11;0,5,0,2,12;0,3,0,2,13'
 send(all,4);fire('LoadScreenClose');drain()
end
""")
    if ready:
        lua.execute('setup()')
    return lua

M = Path(__file__).resolve().parents[1] / 'Mod'


class Package(unittest.TestCase):
    def test_three_independent_minus_one_carriers(self):
        d = sqlite3.connect(':memory:')
        d.executescript("""CREATE TABLE Types(Type TEXT PRIMARY KEY,Kind);
        CREATE TABLE Buildings(BuildingType TEXT PRIMARY KEY,Name,Cost,PrereqDistrict,InternalOnly,CitizenSlots,Housing,Entertainment INTEGER DEFAULT 0);
        CREATE TABLE Modifiers(ModifierId TEXT PRIMARY KEY,ModifierType);
        CREATE TABLE ModifierArguments(ModifierId,Name,Value);CREATE TABLE BuildingModifiers(BuildingType,ModifierId);""")
        d.executescript((M / 'Data/NetworkReceptionCost.sql').read_text())
        rows = d.execute("""SELECT b.BuildingType,b.InternalOnly,m.ModifierType,a.Name,a.Value FROM Buildings b
         JOIN BuildingModifiers USING(BuildingType) JOIN Modifiers m USING(ModifierId) JOIN ModifierArguments a USING(ModifierId)""").fetchall()
        self.assertEqual({r[0] for r in rows}, {'BUILDING_SPC_NETWORK_COST_' + k for k in ('RESEARCH', 'CULTURE', 'INDUSTRY')})
        self.assertEqual({r[1:] for r in rows}, {(1, 'MODIFIER_SINGLE_CITY_ADJUST_ENTERTAINMENT', 'Amount', -1)})
        self.assertEqual(len(rows), 3)
        self.assertEqual(d.execute("SELECT count(*) FROM Buildings").fetchone(), (3,))
        d.close()

    def test_package_and_removal(self):
        info = (M / 'SpecializationP0.modinfo').read_text()
        for name in ['NetworkReception.lua', 'UI/NetworkReceptionUI.lua', 'Data/NetworkReceptionCost.sql']:
            self.assertEqual(info.count('<File>' + name + '</File>'), 2)
        self.assertIn(f'version="{CURRENT_MODINFO}"', info)
        self.assertIn('P.VERSION = "P0-B-643.671"', (M / 'RuntimeCore.lua').read_text())
        for f in M.rglob('*'):
            if f.suffix in ('.lua', '.xml', '.modinfo', '.sql'):
                text = f.read_text()
                for retired in ('NetworkAmenityProbe', 'AMENITY_TEST_', 'AmenityProbeButton', 'NETWORK_AMENITY'):
                    self.assertNotIn(retired, text, f)


class Reception(unittest.TestCase):
    def test_same_turn_closure_and_scope(self):
        l=reception()
        l.execute("""
assert(cost(1)==0 and cost(2)==0 and cost(3)==0 and #view(3).preview==3)
assert(guide(cities[1])==3 and guide(cities[2])==3 and guide(cities[3])==0)
assert(amount(cities[4])==1 and amount(cities[2])==1 and stdValue(2)==14)
assert(not view(3).enabled and propertyWrites==0)
local calls={}
for _,svc in ipairs({std,cn,chair})do
 local old=svc.AcceptFact
 svc.AcceptFact=function(s)assert(s.city==3 and s.switchOnly and not s.changed);calls[#calls+1]=s.city;return old(s)end
end
local saved=packet(3,1)
switch(3,1)
assert(#calls==3 and cost(3)==3 and view(3).enabled and guide(cities[3])==3 and stdValue(3)==14)
-- City 3 has no specialist district, but still pays for Culture.
assert(amount(cities[3])==0 and current(3,'CULTURE') and propertyWrites==1)
local n=created+removed
local nReads=P.HasBuilding;P.HasBuilding=function()error('NO_NATIVE_REPORT_READ')end
assert(net.ReadSnapshot(0,cities[3],false):find('宜居度 -3（已核对）',1,true))
P.HasBuilding=nReads
rc.Audit({player=0,city=3})
assert(n==created+removed and not pcall(rc.Set,0,saved))
switch(3,0)
assert(#calls==6 and cost(3)==0 and not view(3).enabled and propertyWrites==2)
assert(guide(cities[3])==0 and stdValue(3)==0 and guide(cities[2])==3 and amount(cities[2])==1)
switch(3,1);assert(cost(3)==3 and fc.retained==0 and not next(bindings.errors))
""")

    def test_contribution_no_return_no_recursive_forward_or_old_outbound(self):
        l=reception()
        l.execute("""
switch(4,1)
assert(cost(4)==2 and not current(4,'CULTURE') and amount(cities[4])==1)
switch(2,1);switch(3,1)
-- Hub 2 receives Culture via its switch from capital 1. No direct contribution to 2.
send('0,4,0,1,10;0,2,0,1,11;0,3,0,2,12',3);drain()
assert(cost(1)==0 and cost(2)==2 and amount(cities[2])==1 and cost(3)==0)
assert(not net.CurrentCultureBatch(0).recipients[3])
send('0,4,0,2,10;0,2,0,3,11',2);drain();assert(cost(3)==0)
send('',0);drain()
assert(amount(cities[4])==1 and guide(cities[1])==3 and stdValue(5)==14 and cost(4)==0)
""")

    def test_duplicate_paths_route_withdrawal_and_pending(self):
        l=reception()
        l.execute("""
switch(3,1)
local rows=all..';0,3,0,1,14;0,3,0,2,15;0,4,0,1,16'
send(rows,7);drain();assert(cost(3)==3)
local n=created+removed
fire('TradeRouteActivityChanged',0);drain()
assert(cost(3)==3 and view(3).pending and n==created+removed and not net.TransactionCurrent(0))
send('0,3,0,1,14;0,4,0,1,16',2);drain()
assert(cost(3)==2 and not current(3,'INDUSTRY') and current(3,'RESEARCH') and current(3,'CULTURE'))
units[16]=nil;net.CheckEvidence(false);drain()
assert(net.Input(0).continuityOnly and cost(3)==1 and current(3,'RESEARCH'))
send('',0);drain();assert(cost(3)==0 and view(3).enabled)
send(all,4);drain();assert(cost(3)==3 and not view(3).pending)
""")

    def test_no_addition_higher_active_and_independent_free_access(self):
        l=reception(False)
        l.execute("""
cities[4].kind='RESEARCH';cities[4].active=3
send('0,1,0,2,10;0,4,0,2,11',2);fire('LoadScreenClose');switch(1,1)
assert(cost(1)==0 and not net.CurrentResearchBatch(0).recipients[1][4])
cities[4].active=4;net.Refresh(0);drain()
assert(cost(1)==1 and guide(cities[1])==7 and net.CurrentResearchBatch(0).recipients[1][4])
send('0,1,0,2,10;0,4,0,2,11;0,4,0,1,12',3);drain()
assert(cost(1)==0 and guide(cities[1])==7 and net.CurrentResearchBatch(0).recipients[1][4])
cities[4].active=0;net.Refresh(0);drain()
assert(guide(cities[1])==3 and cost(1)==0 and not net.CurrentResearchBatch(0).recipients[1][4])
""")

    def test_culture_comparison_and_recovery_from_history_notice(self):
        l=reception(False)
        l.execute("""
cities[3].kind='CULTURE';complete(3,1);complete(4,1)
local routes='0,4,0,2,10;0,3,0,2,11'
send(routes,2);fire('LoadScreenClose');switch(3,1)
assert(cost(3)==0 and amount(cities[3])==1 and not net.CurrentCultureBatch(0).recipients[3][4])
complete(4,2);historyFact(4,'INSIGHTS');drain()
assert(cost(3)==1 and amount(cities[3])==2)
cities[4].historyUnknown=true;historyFact(4,'INSIGHTS');drain()
assert(view(3).pending and cost(3)==1 and amount(cities[3])==2)
assert(not pcall(net.CurrentCapitalSources,0,cities[3],'CULTURE'))
local n=created+removed;local rev=net.Input(0).inputVersion
send(routes,2);drain()
assert(n==created+removed and rev==net.Input(0).inputVersion)
cities[4].historyUnknown=false;complete(3,2);historyFact(3,'INSIGHTS');drain()
assert(cost(3)==0 and amount(cities[3])==2 and not view(3).pending)
""")

    def test_industry_efficiency_and_first_empty_type(self):
        l=reception(False)
        l.execute("""
send('0,3,0,2,10;0,5,0,2,11;0,1,0,2,12',3);fire('LoadScreenClose');switch(3,1)
assert(current(3,'INDUSTRY') and stdValue(3)==14 and stdValue(5)==14)
studies[3]=2;historyFact(3,'ENGINEERING');drain()
assert(not current(3,'INDUSTRY') and stdValue(3)==14)
knowledge[3].learned={};historyFact(3,'TEMPLATES');drain()
assert(current(3,'INDUSTRY') and stdValue(3)==14)
knowledge[5].learned={};historyFact(5,'TEMPLATES');drain()
assert(not current(3,'INDUSTRY') and stdValue(3)==0)
switch(1,1);assert(current(1,'INDUSTRY') and stdValue(1)==0)
""")

    def test_saved_switch_cold_load_transfer_and_recapture(self):
        l=reception(False)
        l.execute("""
properties.SPC_NETWORK_RECEPTION_0_CITY3=3
cities[3].present.BUILDING_SPC_NETWORK_COST_CULTURE=true
fire('LoadScreenClose');assert(view(3).pending and cost(3)==1 and propertyWrites==0)
setup();assert(cost(3)==3 and propertyWrites==0)
local c=cities[3];c.present.KEEP=true
local request=packet(3,0)
c.owner=7;assert(not pcall(rc.Set,0,request))
local loss={origin={owner=0,cityID=3},confirmed=false}
assert(not pcall(exits.NetworkReception,c,loss) and current(3,'RESEARCH'))
loss.confirmed=true;exits.NetworkReception(c,loss)
assert(not view(3) and not current(3,'RESEARCH') and not current(3,'CULTURE') and not current(3,'INDUSTRY') and c.present.KEEP)
assert(not rc.Enabled(0,3,c.token))
c.owner=0;returns.NetworkReception(0,c);net.Refresh(0);drain();rc.FlushAudit()
assert(not view(3).enabled and cost(3)==0 and not pcall(rc.Set,0,request))
""")

    def test_second_loss_after_receiving_a_different_id(self):
        l=reception()
        l.execute("""
local c=cities[3];local token=c.token
local loss={origin={owner=0,cityID=3},confirmed=true}
switch(3,1);c.owner=7;exits.NetworkReception(c,loss)
c.owner=0;c.id=8
shared.CityProgressionStore.SetReception(c,token,true)
assert(rc.Enabled(0,8,token) and not rc.Enabled(0,3,token))
c.owner=7;exits.NetworkReception(c,loss)
assert(not rc.Enabled(0,8,token) and not rc.Enabled(0,3,token))
""")

    def test_stale_and_foreign_requests_do_not_write(self):
        l=reception()
        l.execute("""
local p=packet(3,1);assert(not pcall(rc.Set,2,p))
for _,f in ipairs({'Epoch','Revision','Turn','Token','Enabled'})do
 p=packet(3,1);p[f]=-7;assert(not pcall(rc.Set,0,p))
end
p=packet(3,1);cities[3].token='NEW';assert(not pcall(rc.Set,0,p))
assert(propertyWrites==0 and cost(3)==0)
""")

    def test_ui_is_one_intercepted_action_and_shows_confirmed_charge(self):
        l=reception()
        l.execute((M/'UI/SafeAdapters.lua').read_text())
        l.execute((M/'UI/NetworkReceptionUI.lua').read_text())
        l.execute((M/'NetworkPresentation.lua').read_text())
        l.execute("""
Locale={Lookup=function(tag,...)return tag..table.concat({...},',')end}
PlayerOperations={EXECUTE_SCRIPT=1}
local count=0
local function send(pid,op,p)
 count=count+1;assert(op==1 and p.OnStart=='SPC_SetNetworkReception')
 GameEvents[p.OnStart].Fire(pid,p);drain()
end
local api=SPCNetworkReceptionUI.New(P,send,function()end,SPCSafeAdapters.NewViewObserver())
local c=cities[3];local data={City=c,ProjectItems={{Type='OTHER'}}}
api.Items(data);api.Items(data);local row=data.ProjectItems[2]
assert(#data.ProjectItems==2 and row.ToolTip:find('CULTURE') and row.ToolTip:find('-3',1,true))
assert(api.Before(c,data.ProjectItems[1],false))
assert(not api.Before(c,row,true) and count==1 and cost(3)==3)
assert(not api.Before(c,row,false) and count==1)
local v=SPCNetworkPresentation.Read(shared,0,c,'NONE',0)
assert(v.enabled and v.cost==3 and #v.rows==3)
for _,r in ipairs(v.rows)do assert(r.paid and r.receiver)end
api.Items(data);assert(data.ProjectItems[2].Name=='LOC_SPC_NETWORK_DISABLE')
assert(not api.Before(c,data.ProjectItems[2],false) and cost(3)==0 and count==2)
c.owner=1;api.Items(data);assert(#data.ProjectItems==1 and not api.Before(c,row,false) and count==2)
""")

    def test_academic_exchange_counts_only_current_distinct_other_receivers(self):
        l=reception(False, exchange=True)
        l.execute("""
cities[1].active=4;cities[4].kind='RESEARCH';cities[4].active=4
local exchange=shared.ResearchExchange
send('0,1,0,2,10;0,4,0,2,11;0,5,0,2,12;0,5,0,2,13',4);fire('LoadScreenClose')
local function verify(n)
 for _,id in ipairs({1,4})do
  local s=exchange.Summary(0,id)
  assert(s.ready and s.receivers==n and s.sum==n*4 and s.points==n*2,tostring(s.error))
 end
end
verify(1);switch(1,1);verify(1);switch(5,1);verify(2);switch(5,0);verify(1)
assert(not next(bindings.errors) and fc.retained==0)
""")

    def test_unconfirmed_writes_never_report_success_or_repeat_a_confirmed_write(self):
        l=reception()
        l.execute("""
local write=P.SetProperty
P.SetProperty=function()end
assert(not pcall(rc.Set,0,packet(3,1)) and not view(3).enabled and cost(3)==0)
P.SetProperty=function(...)write(...);error('AFTER_PROPERTY_WRITE')end
local add=P.CreateBuilding
local writes={}
P.CreateBuilding=function(q,id,...)
 if id:find('NETWORK_COST')then
  writes[id]=(writes[id] or 0)+1
  if id:find('CULTURE')then return end
  add(q,id,...);error('AFTER_NATIVE_WRITE')
 end
 return add(q,id,...)
end
switch(3,1)
assert(current(3,'RESEARCH') and not current(3,'CULTURE') and rc.errors[0][3] and fc.errors.Binding_NetworkReception)
P.CreateBuilding=add
rc.Audit({player=0,city=3})
assert(cost(3)==3 and not rc.errors[0][3] and writes.BUILDING_SPC_NETWORK_COST_RESEARCH==1)
local n=created+removed
rc.Audit({player=0,city=3});assert(created+removed==n)
""")
