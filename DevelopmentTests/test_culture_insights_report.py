"""Selected-city reports with real Store validation and simulated saved records."""
import unittest
from unittest.mock import patch
from refactor_harness import ROOT, TrackedLua51, legacy_source_observation
import test_store_write_boundaries as storage

def fixture():
    with legacy_source_observation(), patch.object(storage, 'LuaRuntime', TrackedLua51), \
            patch.object(storage, 'instrument_store', lambda text: text):
        lua=storage.fixture()
        lua.execute("""
        T.start();local a,b=T.two();archive=b
        include('RuntimeCore');include('SelectedCityReports');include('Probe')
        """)
    lua.execute("""
    records={}
    function restore()
     local r=M.Copy(T.record(archive))
     r.expeditionInsights={version=1,records=records}
     T.propsSet(T.key(archive),r);beforeWrites=T.writes();before=T.encode(r)
     T.reload();store=shared.CityProgressionStore
     PlayerConfigurations={[0]={GetCivilizationTypeName=function()return 'CIVILIZATION_OWN' end}}
     archive.GetName=function()return 'Archive City' end
     logs={};reads=0;print=function(s)logs[#logs+1]=s end
     local get=store.ReadExpeditionInsights
     function store.ReadExpeditionInsights(pid,c)
      assert(pid==0 and c==archive);reads=reads+1
      return get(pid,c)
     end
    end
    function add(civ,cat)records[civ..':'..cat]={civ=civ,category=cat,turn=5}end
    function read()
     local text,why=SPCSelectedCityReports.CultureInsights(0,archive,store,SPCProbe.History)
     assert(T.writes()==beforeWrites and T.encode(T.record(archive))==before)
     reason=why;return text
    end
    restore()
    """)
    return lua

class InsightReportTests(unittest.TestCase):
    def test_no_team_and_empty_history(self):
        l=fixture();text=l.eval('read()');self.assertIn('历史记录：0份',text);self.assertIn('网络接收状态',text);self.assertNotIn('尚未实施',text)
        self.assertEqual(l.eval('reads'),1);self.assertEqual(l.eval('#logs'),1)
    def test_history_owner_filter_and_completed_categories(self):
        l=fixture();l.execute("add('CIVILIZATION_OWN','WORKS');add('CIVILIZATION_FOREIGN','PEOPLE');add('CIVILIZATION_FOREIGN','PLACES');restore()")
        text=l.eval('read()');self.assertIn('历史记录：3份　当前有效：2份',text)
        self.assertIn('风土考察：已完成',text);self.assertIn('艺文采撷：未完成',text)
        self.assertEqual(l.eval('#logs'),4)
        l.execute("""
         local copy=store.ExpeditionInsights(0,archive)
         assert(copy['CIVILIZATION_OWN:WORKS'].turn==5)
         copy['CIVILIZATION_OWN:WORKS'].turn=999
         assert(store.ReadExpeditionInsights(0,archive)['CIVILIZATION_OWN:WORKS'].turn==5)
        """)
    def test_missing_or_corrupt_history_is_unknown_not_zero(self):
        for fault in ["nil", "{bad={civ='CIVILIZATION_X',category='WORKS',turn=5}}",
                      "{['CIVILIZATION_X:BAD']={civ='CIVILIZATION_X',category='BAD',turn=5}}"]:
            with self.subTest(fault=fault):
                l=fixture();l.execute('records='+fault+';restore()')
                text=l.eval('read()');self.assertIn('UNKNOWN',text);self.assertNotIn('历史记录：0',text)
                self.assertEqual(l.eval('#logs'),1)
                l.execute("""
                 assert(reason=='EXPEDITION_INSIGHTS_ISOLATED' and reads==1)
                 local ok,err=pcall(store.ExpeditionInsights,0,archive)
                 assert(not ok and err:find('EXPEDITION_INSIGHTS_ISOLATED'))
                 assert(not pcall(store.AddExpeditionInsight,0,archive,'CIVILIZATION_X','WORKS',6))
                 assert(T.writes()==beforeWrites and T.encode(T.record(archive))==before)
                """)
    def test_unregistered_city_is_unknown_only_for_the_report(self):
        l=fixture()
        l.execute("""
         archive.GetX=function()return 121 end
         local text,why=SPCSelectedCityReports.CultureInsights(0,archive,store)
         assert(why=='CITY_NOT_REGISTERED' and text:find('UNKNOWN') and not text:find('历史记录：0'))
         local ok,err=pcall(store.ExpeditionInsights,0,archive)
         assert(not ok and err:find('CITY_NOT_REGISTERED') and T.writes()==beforeWrites)
        """)
    def test_internal_read_failure_is_not_an_isolation_result(self):
        l=fixture()
        l.execute("""
         store.ReadExpeditionInsights=function()error('unavailable',0)end
         local ok,err=pcall(read)
         assert(not ok and err=='unavailable' and #logs==0)
        """)
    def test_wrong_owner_does_not_read_history(self):
        l=fixture();l.execute('archive.GetOwner=function()return 8 end')
        self.assertIn('UNKNOWN',l.eval('read()'));self.assertEqual(l.eval('reads'),0)
    def test_report_deterministic_bounded_without_writes(self):
        l=fixture();l.execute("for i=1,64 do for _,c in ipairs({'PEOPLE','WORKS','PLACES'})do add('CIVILIZATION_X'..i,c)end end;restore()")
        a=l.eval('read()');self.assertEqual(l.eval('#logs'),193);self.assertEqual(l.eval('read()'),a)
        l.execute("add('CIVILIZATION_OVER','WORKS');restore()")
        self.assertIn('UNKNOWN',l.eval('read()'));self.assertEqual(l.eval('#logs'),1)
        l.execute("assert(store.Status(archive).subrecordIsolation.expeditionInsights.reason:find('EXPEDITION_INSIGHTS_BOUND'))")
    def test_city_lookup_failure_still_acknowledges_request(self):
        l=fixture()
        source=(ROOT/'Mod/Gameplay.lua').read_text()
        block=source.split("  if params.Action=='CULTURE_INSIGHTS_READ' then",1)[1].split("  if params.Action=='RESEARCH_TRADITION_READ'",1)[0].rsplit('  end',1)[0]
        l.execute("Players={[2]={GetCities=function()error('native unavailable')end}};shared={};params={Action='CULTURE_INSIGHTS_READ',CityID=9,Token='insight-read'};playerID=2;P=SPCP0")
        l.execute('function stage(v)shared.Stage=v end;function dispatch() '+block+' end;dispatch()')
        self.assertEqual(l.eval('shared.LastToken'),'insight-read')
        self.assertIn('UNKNOWN',l.eval('shared.Snapshot'))
        self.assertIn('native unavailable', l.eval('shared.ErrorLog.entries[1].text'))

    def test_gameplay_action_only_routes_to_reader(self):
        source=(ROOT/'Mod/Gameplay.lua').read_text()
        block=source.split("if params.Action=='CULTURE_INSIGHTS_READ' then",1)[1].split("if params.Action=='RESEARCH_TRADITION_READ'",1)[0]
        self.assertIn('SPCSelectedCityReports.CultureInsights',block)
        for forbidden in ['AddExpeditionInsight','Import(','.Request(','.Refresh(','.Write(']:self.assertNotIn(forbidden,block)

if __name__=='__main__':unittest.main()
