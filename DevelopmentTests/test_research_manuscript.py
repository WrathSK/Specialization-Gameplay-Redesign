"""B554 (D0068) scoped L3: manuscripts, the one-turn 研究手稿 project and the
Prepared state, on the actual Store and the shared timed-project primitive.
The breakthrough itself (batch 2) and native timing are not claimed here.
"""
from pathlib import Path
import re
import unittest
from test_industry_history import runtime

R = Path(__file__).resolve().parents[1]
M = R / 'Mod'

HARNESS = r'''
S={};local queues={}
function S.install()
 local currentInfo=P.Info
 P.Info=function(t,k)
  if t=='Projects' and (k==9101 or k=='PROJECT_SPC_RESEARCH_MANUSCRIPT')then return {Index=9101,Hash=9101,ProjectType='PROJECT_SPC_RESEARCH_MANUSCRIPT'}end
  if t=='Buildings' and k=='BUILDING_SPC_RESEARCH_MANUSCRIPT_ACCESS'then return {Index=9102,InternalOnly=1}end
  if t=='GreatPersonClasses' and k=='GREAT_PERSON_CLASS_SCIENTIST'then return {Index=7}end
  if t=='Technologies' and S.techRows[k]then return S.techRows[k]end
  return currentInfo(t,k)
 end
 local setter=Game.SetProperty -- the fixture rejects unknown Game keys; keep the ledger in its saved props
 Game.SetProperty=function(o,k,v)if type(k)=='string'and k:find('^SPC_RESEARCH_MANUSCRIPTS_V1_')then T.propsSet(k,v)else return setter(o,k,v)end end
 P.Call=function(o,k,...)if type(o and o[k])~='function'then return false end;return pcall(o[k],o,...)end
 P.Field=function(o,k)return o and o[k]end
 P.CreateBuilding=function(q,id)q.city.buildings[id]=true end
 P.RemoveBuilding=function(b,id)b.RemoveBuilding(id)end
 local oldRead=shared.EffectiveFacts.Read
 shared.EffectiveFacts.Read=function(pid,c)
  if S.broken==c then error('CAPACITY_LEDGER_INVALID')end -- B569: an unreadable level
  local f=oldRead(pid,c);if S.exit and S.exit==c then f.specialization='COMMERCE'end
  if S.pending==c then f.investmentPending=true end
  return f
 end
end
-- Tech graph: W(1)->Currency(2); W+Irrigation(4)->Calendar(3); W+Wheel(6)->Paper(5); Currency(2)->Banking(10).
S.techRows={};S.notices={};S.rolls={}
for i,n in pairs({[1]='W',[2]='CURRENCY',[3]='CALENDAR',[4]='IRRIGATION',[5]='PAPER',[6]='WHEEL',[10]='BANKING'})do
 local row={Index=i,TechnologyType='TECH_'..n,Name='LOC_TECH_'..n};S.techRows[i]=row;S.techRows['TECH_'..n]=row
end
local prereqRows={{'CURRENCY','W'},{'CALENDAR','W'},{'CALENDAR','IRRIGATION'},{'PAPER','W'},{'PAPER','WHEEL'},{'BANKING','CURRENCY'}}
GameInfo.TechnologyPrereqs=function()local i=0;return function()i=i+1;local r=prereqRows[i];return r and {Technology='TECH_'..r[1],PrereqTech='TECH_'..r[2]}end end
local tech={has={},boost={},set={},sync=true};S.tech=tech
Players[0].GetTechs=function()return {
 HasTech=function(_,i)return tech.has[i]==true end,HasBoostBeenTriggered=function(_,i)return tech.boost[i]==true end,
 CanResearch=function(_,i)return not tech.has[i]end,GetResearchCost=function(_,i)return 100 end,
 SetResearchProgress=function(_,i,v)table.insert(tech.set,i);if v>=100 and tech.sync then tech.has[i]=true;Events.ResearchCompleted.Fire(0,i,false)end end}end
Locale.Lookup=function(k,...)local a={...};if #a==0 then return k end;return k..'|'..table.concat(a,'|')end
ParameterTypes={MESSAGE='M',SUMMARY='S'};DB={MakeHash=function(s)return 'H:'..s end}
NotificationManager={SendNotification=function(pid,h,msg,summary,x,y)assert(type(msg)=='string' and type(x)=='number' and type(y)=='number','NOTICE_UNLOCATED');table.insert(S.notices,{pid=pid,hash=h,summary=summary,x=x,y=y})end}
Game.GetRandNum=function(n,label)table.insert(S.rolls,n);return S.roll or 0 end
function S.complete(i)tech.has[i]=true;Events.ResearchCompleted.Fire(0,i,false);Events.GameCoreEventPublishComplete.Fire()end
function S.queue(c)
 local q={city=c,target=nil,finishes=0};queues[c]=q
 c.GetBuildQueue=function()return q end
 local b={HasBuilding=function(_,id)return c.buildings[id]==true end,RemoveBuilding=function(id)c.buildings[id]=nil end}
 c.GetBuildings=function()return b end
 q.CurrentlyBuilding=function()return q.target end;q.GetSize=function()return q.target and 1 or 0 end
 q.FinishProgress=function()
  q.finishes=q.finishes+1;q.target=nil;Events.CityProductionChanged.Fire(0,c:GetID())
  Events.CityProjectCompleted.Fire(0,c:GetID(),9101)
 end
 return q
end
function S.setup()
 S.install();SPCResearchManuscriptProjects.Start(P,shared);ms=shared.ResearchManuscript
 Events.GameCoreEventPublishComplete.Fire()
end
local invest=8000
function S.city(i)
 local c=H.city(i);H.district(c,'DISTRICT_CAMPUS',true);T.governor(4)
 for _=1,3 do invest=invest+1;T.invest(c,invest)end
 S.queue(c);return c
end
function S.gp(n,class)for i=1,n do Events.UnitGreatPersonActivated.Fire(0,600+i,class or 7,1)end;Events.GameCoreEventPublishComplete.Fire()end
function S.ledger()return Game:GetProperty(SPCResearchManuscriptProjects.LEDGER..'0') end
function S.state(c)return shared.CityProgressionStore.ManuscriptState(0,c).value end
function S.view(c)return ms.views['0:'..c:GetID()]end
function S.access(c)return c.buildings[9102]==true end
function S.begin(c)
 queues[c].target='PROJECT_SPC_RESEARCH_MANUSCRIPT';Events.CityProductionChanged.Fire(0,c:GetID())
 ms.Request(0,{CityID=c:GetID(),StartTurn=Game.GetCurrentGameTurn()})
end
function S.cancel(c)
 queues[c].target='BUILDING_A';Events.CityProductionChanged.Fire(0,c:GetID());Events.GameCoreEventPublishComplete.Fire()
end
function S.endturn()Events.PlayerTurnDeactivated.Fire(0);T.turn(1);Events.GameCoreEventPublishComplete.Fire()end
function S.prepared(c)local v=S.state(c);return v and v.prepared end
function S.ready(...)local cs={...};S.gp(#cs);for _,c in ipairs(cs)do S.begin(c)end;S.endturn();for _,c in ipairs(cs)do assert(S.prepared(c))end end
'''


def manuscript_runtime():
    l = runtime()
    for n in ('ResearchManuscriptModel', 'ResearchManuscriptProjects'):
        l.execute((M / (n + '.lua')).read_text())
    l.execute(HARNESS)
    return l


class Manuscripts(unittest.TestCase):
    def check(self, body):
        l = manuscript_runtime()
        l.execute(body)

    def test_scientist_activation_earns_and_project_prepares(self):
        self.check('''
local c=S.city(1);S.setup()
assert(not S.access(c) and S.view(c).reason=='RMS_NO_MANUSCRIPT')
S.gp(1,3);assert(S.ledger()==nil and not S.access(c)) -- other class: nothing
S.gp(1);local l=S.ledger();assert(l.earned==1 and l.spent==0 and S.access(c) and S.view(c).stage=='AVAILABLE')
S.begin(c);local v=S.view(c);assert(S.state(c).pending and v.reserved==1 and v.available==0)
S.endturn();local p=S.prepared(c);assert(p and p.seq==1 and not S.state(c).pending)
l=S.ledger();assert(l.earned==1 and l.spent==1 and not S.access(c))
assert(S.view(c).prepared==true and S.view(c).reason=='RMS_ALREADY_PREPARED')
''')

    def test_each_charge_counts_and_deletion_has_no_event(self):
        self.check('''
local c=S.city(1);S.setup();S.gp(2);assert(S.ledger().earned==2)
''')

    def test_reservation_closes_and_reopens_other_city(self):
        self.check('''
local a=S.city(1);local b=S.city(2);S.setup();S.gp(1)
assert(S.access(a) and S.access(b))
S.begin(a);Events.GameCoreEventPublishComplete.Fire()
assert(S.access(a) and not S.access(b) and S.view(b).reason=='RMS_NO_MANUSCRIPT')
S.begin(b);assert(not S.state(b) or not S.state(b).pending) -- nothing left to reserve
S.cancel(a);Events.GameCoreEventPublishComplete.Fire()
assert(not S.state(a).pending and S.access(a) and S.access(b))
''')

    def test_prepared_order_is_fifo_and_one_per_city(self):
        self.check('''
local a=S.city(1);local b=S.city(2);S.setup();S.gp(3)
S.begin(b);S.endturn();S.begin(a);S.endturn()
assert(S.prepared(b).seq==1 and S.prepared(a).seq==2)
assert(not S.access(a) and not S.access(b) and S.view(a).available==1)
S.begin(a);assert(not S.state(a).pending and S.prepared(a).seq==2)
''')

    def test_active_drop_and_identity_exit_lose_prepared(self):
        self.check('''
local a=S.city(1);local b=S.city(2);S.setup();S.gp(2)
S.begin(a);S.begin(b);S.endturn();assert(S.prepared(a) and S.prepared(b))
T.governor(3);T.capacity(0);Events.GameCoreEventPublishComplete.Fire()
assert(not S.prepared(a) and not S.prepared(b) and S.state(a).last.reason=='RMS_QUALIFICATION_LOST')
T.governor(4);T.capacity(0);Events.GameCoreEventPublishComplete.Fire()
assert(not S.prepared(a) and S.ledger().spent==2) -- not restored, not refunded
''')

    def test_owner_change_clears_pending_and_prepared(self):
        self.check('''
local a=S.city(1);local b=S.city(2);S.setup();S.gp(2)
S.begin(a);S.endturn();S.begin(b)
T.loss(a,3,55);local r=T.record(a);assert(r.stage=='HELD_TRANSFER' and r.manuscript.prepared==nil)
T.loss(b,3,56);r=T.record(b);assert(r.manuscript.pending==nil and r.manuscript.last.reason=='RMS_OWNER_CHANGED')
''')

    def test_cold_load_keeps_prepared_and_ledger(self):
        self.check('''
local c=S.city(1);S.setup();S.gp(2);S.begin(c);S.endturn()
local before=T.encode(S.state(c));H.reload();S.queue(c);S.setup()
assert(T.encode(S.state(c))==before and S.ledger().earned==2 and S.ledger().spent==1)
assert(S.view(c).prepared==true and S.view(c).available==1)
''')

    def test_model_rules(self):
        self.check('''
local R=SPCResearchManuscriptModel;local ref={owner=0,cityID=1,x=1,y=1}
local v=R.Begin(nil,'t',ref,5);assert(not pcall(R.Begin,v,'t',ref,5))
v=R.EndTurn(v,5);v=R.Complete(v,v.pending.id,6,1);assert(v.prepared.seq==1 and not v.pending)
assert(not pcall(R.Begin,v,'t',ref,7))
local bad=R.Copy(v);bad.pending={id=v.serial,token='t',reference=ref,start=1,ended=false,stage='ACTIVE',reason='x'}
assert(not pcall(R.Validate,bad))
v=R.Cancel(v,'RMS_QUALIFICATION_LOST');assert(not v.prepared and v.last.reason=='RMS_QUALIFICATION_LOST')
local l=R.Earn(nil,1);l=R.Spend(l);assert(l.spent==1 and not pcall(R.Spend,l))
''')


class Breakthrough(unittest.TestCase):
    def check(self, body):
        l = manuscript_runtime()
        l.execute(body)

    def test_single_candidate_completes_and_spends_prepared(self):
        self.check('''
local c=S.city(1);S.setup();S.ready(c);S.tech.boost[2]=true
S.complete(1)
assert(S.tech.has[2] and #S.tech.set==1 and S.tech.set[1]==2 and #S.rolls==0)
assert(not S.prepared(c) and S.state(c).last.reason=='RMS_BREAKTHROUGH')
assert(#S.notices==1 and S.notices[1].hash=='H:NOTIFICATION_SPC_INSIGHT_BREAKTHROUGH' and S.notices[1].summary:find('LOC_TECH_CURRENCY',1,true))
assert(S.view(c).prepared==false and S.ledger().spent==1)
''')

    def test_no_candidate_or_no_prepared_changes_nothing(self):
        self.check('''
local c=S.city(1);S.setup();S.ready(c)
S.complete(1) -- no Eureka anywhere
assert(S.prepared(c) and #S.tech.set==0 and #S.notices==0)
S.tech.boost[3]=true;S.complete(4) -- Calendar via Irrigation, but its own Eureka is the only one; W done
assert(S.tech.has[3] and not S.prepared(c))
local d=S.city(2);S.tech.boost[5]=true;S.complete(6) -- nobody prepared now
assert(not S.tech.has[5] and #S.tech.set==1)
''')

    def test_other_prerequisite_and_researchable_are_required(self):
        self.check('''
local c=S.city(1);S.setup();S.ready(c);S.tech.boost[3]=true;S.tech.boost[5]=true
S.complete(1) -- Calendar needs Irrigation, Paper needs Wheel
assert(S.prepared(c) and #S.tech.set==0)
''')

    def test_several_candidates_draw_one_in_index_order(self):
        for roll, expected in enumerate((2, 3, 5)):
            with self.subTest(roll=roll):
                self.check(f'''
local c=S.city(1);S.setup();S.ready(c);S.tech.has[4]=true;S.tech.has[6]=true
S.tech.boost[2]=true;S.tech.boost[3]=true;S.tech.boost[5]=true;S.roll={roll}
S.complete(1)
assert(#S.rolls==1 and S.rolls[1]==3 and #S.tech.set==1 and S.tech.set[1]=={expected})
for _,id in ipairs({{2,3,5}})do assert((S.tech.has[id]==true)==(id=={expected}))end
assert(not S.prepared(c) and S.ledger().spent==1 and #S.notices==1)
''')

    def test_fifo_and_chain_one_per_completion(self):
        self.check('''
local a=S.city(1);local b=S.city(2);S.setup();S.gp(2)
S.begin(b);S.endturn();S.begin(a);S.endturn();assert(S.prepared(b).seq==1 and S.prepared(a).seq==2)
S.tech.has[4]=true;S.tech.boost[2]=true;S.tech.boost[3]=true;S.tech.boost[10]=true
S.complete(1)
-- W gives one breakthrough (b, earliest); its completion is a new A and spends a on Banking.
assert(not S.prepared(b) and not S.prepared(a) and #S.tech.set==2 and S.tech.has[10])
assert(S.tech.set[1]==2 or S.tech.set[1]==3)
-- S1185: each breakthrough of the chain sends its own notification, located at its own city.
assert(#S.notices==2 and S.notices[1].x==b:GetX() and S.notices[1].y==b:GetY() and S.notices[2].x==a:GetX() and S.notices[2].y==a:GetY())
assert(S.notices[1].x~=S.notices[2].x or S.notices[1].y~=S.notices[2].y)
''')

    def test_duplicate_and_cancelled_events_are_ignored(self):
        self.check('''
local a=S.city(1);local b=S.city(2);S.setup();S.ready(a,b);S.tech.boost[2]=true;S.tech.boost[3]=true;S.tech.has[4]=true
S.tech.sync=false;S.roll=1 -- Calendar(3) of {2,3}
Events.ResearchCompleted.Fire(0,1,true);assert(#S.tech.set==0)
S.complete(1);assert(#S.tech.set==1 and S.tech.set[1]==3)
Events.ResearchCompleted.Fire(0,1,false);assert(#S.tech.set==1) -- duplicate A
Events.ResearchCompleted.Fire(0,4,false) -- Irrigation also leads to Calendar, still pending natively: not chosen twice
assert(#S.tech.set==1 and (S.prepared(a)~=nil)~=(S.prepared(b)~=nil))
S.tech.has[3]=true;Events.ResearchCompleted.Fire(0,3,false) -- native completion clears the pending mark
assert(#S.tech.set==1)
''')

    def test_confirmed_loss_is_skipped_and_cancelled(self):
        self.check('''
local a=S.city(1);local b=S.city(2);S.setup();S.gp(2)
S.begin(a);S.endturn();S.begin(b);S.endturn()
S.exit=a;S.tech.boost[2]=true
Events.ResearchCompleted.Fire(0,(function()S.tech.has[1]=true;return 1 end)(),false)
assert(S.state(a).last.reason=='RMS_QUALIFICATION_LOST' and not S.prepared(b) and S.state(b).last.reason=='RMS_BREAKTHROUGH')
''')

    def test_model_consume(self):
        self.check('''
local R=SPCResearchManuscriptModel;local ref={owner=0,cityID=1,x=1,y=1}
local v=R.EndTurn(R.Begin(nil,'t',ref,5),5);v=R.Complete(v,v.pending.id,6,1)
v=R.Consume(v);assert(not v.prepared and v.last.reason=='RMS_BREAKTHROUGH' and not pcall(R.Consume,v))
''')


class UndecidedHead(unittest.TestCase):
    """B569 (Advisor C2): only a proven-eligible FIFO head may spend. An undecidable head
    spends nothing, draws nothing and grants nothing; the event's breakthrough is lost
    (Owner 2026-12-17), the later cities are not promoted, every preparation is kept."""
    def check(self, body):
        l = manuscript_runtime()
        l.execute(body)

    PREPARE = """
local a=S.city(1);local b=S.city(2);S.setup();S.gp(2)
S.begin(a);S.endturn();S.begin(b);S.endturn();assert(S.prepared(a).seq==1 and S.prepared(b).seq==2)
S.tech.has[4]=true;S.tech.boost[2]=true;S.tech.boost[3]=true
"""

    def test_unreadable_head_spends_draws_and_grants_nothing(self):
        self.check(self.PREPARE + """
local spent=S.ledger().spent
S.broken=a;S.complete(1)
assert(#S.tech.set==0 and #S.rolls==0 and #S.notices==0 and not S.tech.has[2] and not S.tech.has[3])
assert(S.prepared(a) and S.prepared(b),'the head keeps its preparation; the second city is not promoted')
assert(S.ledger().spent==spent)
-- Once readable, the head is first again for the next completion.
S.broken=nil;S.tech.has[6]=true;S.tech.boost[5]=true;S.complete(6)
assert(#S.tech.set==1 and S.tech.set[1]==5 and not S.prepared(a) and S.prepared(b))
""")

    def test_pending_investment_head_spends_nothing(self):
        self.check(self.PREPARE + """
S.pending=a;S.complete(1)
assert(#S.tech.set==0 and #S.rolls==0 and S.prepared(a) and S.prepared(b))
""")

    def test_unknown_later_city_does_not_block_a_known_head(self):
        self.check(self.PREPARE + """
S.broken=b;S.roll=0;S.complete(1)
assert(#S.tech.set==1 and not S.prepared(a) and S.prepared(b))
""")

    def test_confirmed_loss_before_an_unknown_city_still_cancels(self):
        self.check(self.PREPARE + """
S.exit=a;S.broken=b;S.complete(1)
assert(S.state(a).last.reason=='RMS_QUALIFICATION_LOST' and S.prepared(b) and #S.tech.set==0 and #S.rolls==0)
""")

    def test_technology_catalog_is_required(self):
        self.check("""
local c=S.city(1);GameInfo.TechnologyPrereqs=nil
local ok,err=pcall(S.setup);assert(not ok and tostring(err):find('RMS_TECH_CATALOG_UNAVAILABLE'),tostring(err))
""")
        self.check("""
local c=S.city(1);S.techRows['TECH_WHEEL']=nil;S.techRows[6]=nil
local ok,err=pcall(S.setup);assert(not ok and tostring(err):find('RMS_TECH_CATALOG_UNRESOLVED'),tostring(err))
""")


class Isolation(unittest.TestCase):
    def test_diagnostics_are_an_optional_deletable_tap(self):
        src = (M / 'ResearchManuscriptProjects.lua').read_text()
        self.assertIn("pcall(include,'ResearchManuscriptDiagnostics')", src)
        uses = [line for line in src.splitlines() if 'SPCResearchManuscriptDiagnostics' in line]
        self.assertEqual(len(uses), 1, uses)
        self.assertIn('pcall(function()', uses[0])
        for path in M.rglob('*.lua'):
            if path.name in ('ResearchManuscriptProjects.lua', 'ResearchManuscriptDiagnostics.lua'):
                continue
            self.assertNotIn('ResearchManuscriptDiagnostics', path.read_text(), path)
        # The fixtures above run without the diagnostics module loaded.

    def test_manifest_text_and_display_slots(self):
        modinfo = (M / 'SpecializationP0.modinfo').read_text()
        import sqlite3
        db = sqlite3.connect(':memory:')
        db.executescript('CREATE TABLE LocalizedText(Language,Tag,Text);CREATE TABLE Types(Type,Kind);'
                         'CREATE TABLE Buildings(BuildingType,Name,Cost,PrereqDistrict,InternalOnly,CitizenSlots,Housing);'
                         'CREATE TABLE Projects(ProjectType,Name,ShortName,Description,Cost,CostProgressionModel,PrereqDistrict,RequiredBuilding);'
                         'CREATE TABLE Notifications(NotificationType,Message,Summary,SeverityType,ExpiresEndOfTurn);')
        db.executescript((M / 'Text' / 'ResearchManuscript.sql').read_text())
        db.executescript((M / 'Data' / 'ResearchManuscript.sql').read_text())
        self.assertEqual(db.execute("SELECT count(*) FROM Notifications").fetchone()[0], 1)
        self.assertEqual(db.execute("SELECT count(*) FROM LocalizedText WHERE Tag LIKE 'LOC_SPC_NOTIFICATION_INSIGHT%'").fetchone()[0], 4)
        data = (M / 'Data' / 'ResearchManuscript.sql').read_text()
        self.assertIn("'NOTIFICATION_SPC_INSIGHT_BREAKTHROUGH','KIND_NOTIFICATION'", data)
        for f in ('ResearchManuscriptModel.lua', 'ResearchManuscriptProjects.lua', 'ResearchManuscriptDiagnostics.lua',
                  'UI/ResearchManuscriptUI.lua', 'Data/ResearchManuscript.sql', 'Text/ResearchManuscript.sql'):
            self.assertGreaterEqual(modinfo.count('<File>%s</File>' % f), 2, f)
        text = (M / 'Text' / 'TestText.sql').read_text() + (M / 'Text' / 'ResearchManuscript.sql').read_text()
        tags = re.findall(r"'(zh_Hans_CN|en_US)','(LOC_[A-Z_]*(?:MANUSCRIPT|INSIGHT)[A-Z_]*)'", text)
        langs = {}
        for lang, tag in tags:
            langs.setdefault(tag, set()).add(lang)
        self.assertTrue(langs)
        for tag, found in langs.items():
            self.assertEqual(found, {'zh_Hans_CN', 'en_US'}, tag)
        help4 = re.findall(r"'LOC_SPC_RESEARCH_INSTITUTION_4_HELP','([^']*(?:''[^']*)*)'", text)
        self.assertEqual(len(help4), 2)
        for body in help4:
            self.assertEqual(body.count('@SPC_METRIC@'), 1)
            self.assertEqual(body.count('@SPC_METRIC_INSIGHT@'), 1)


if __name__ == '__main__':
    unittest.main()
