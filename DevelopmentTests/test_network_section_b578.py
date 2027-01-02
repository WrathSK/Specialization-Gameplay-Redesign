"""B578.605 institution network section with the D0080 successor. LOCAL only.

The section reads this city's role from the accepted network view and each
consumer's last written result. It must not refresh or derive the network,
audit a consumer or copy a whole network table, and one failed read only
affects its own row.
"""
from pathlib import Path
import unittest
from lupa.lua55 import LuaRuntime

R = Path(__file__).resolve().parents[1]
M = R/'Mod'

# Real NetworkBridge + CultureNetwork fixture: city 4 (Culture IV) routes to the
# Commerce hub 2, where 1 and 5 opt in via their own routes. City 1 is the Research capital
# (self access, ACTIVE III); city 3 has no specialization.
def culture():
    from test_culture_network import fixture
    l = fixture()
    l.execute((M/'NetworkPresentation.lua').read_text())
    l.execute("complete(4,1);cn.SourceChanged(0,4)")
    l.execute("""
      counts={};local count=P.Count;P.Count=function(name,...)counts[name]=(counts[name]or 0)+1;return count(name,...)end
      function rows(id,identity,active)return SPCNetworkPresentation.Read(shared,0,cities[id],identity,active)end
      function find(r,kind)for _,x in ipairs(r.rows)do if x.kind==kind then return x end end end
      function joined(t)return table.concat(t or {},',')end
    """)
    return l


class BridgeRole(unittest.TestCase):
    def test_roles_from_accepted_view(self):
        l = culture()
        l.execute("s2=net.CitySummary(0,cities[2]);s4=net.CitySummary(0,cities[4]);s5=net.CitySummary(0,cities[5]);s3=net.CitySummary(0,cities[3])")
        self.assertEqual(l.eval("joined(s2.hub)"), 'CULTURE,INDUSTRY,RESEARCH')            # All three cities contribute
        self.assertEqual(l.eval("joined(s2.receives.CULTURE)"), '4')
        self.assertTrue(l.eval("s4.kind=='CULTURE' and s4.reaches"))     # source routed to a hub
        self.assertIsNone(l.eval("s4.hub"))
        self.assertEqual(l.eval("joined(s5.receives.CULTURE)"), '4')
        self.assertIsNone(l.eval("next(s3.receives)"))
        self.assertTrue(l.eval("s2.available"))

    def test_no_refresh_or_derivation_and_a_fresh_copy(self):
        l = culture()
        l.execute("counts={};local s=net.CitySummary(0,cities[2]);s.receives.CULTURE[1]=99;s.hub[1]='X'")
        self.assertIsNone(l.eval("counts.derive_executed"))
        self.assertIsNone(l.eval("counts.derived_cache_miss"))
        self.assertEqual(l.eval("joined(net.CitySummary(0,cities[2]).receives.CULTURE)"), '4')
        self.assertEqual(l.eval("joined(net.CitySummary(0,cities[2]).hub)"), 'CULTURE,INDUSTRY,RESEARCH')

    def test_unavailable_view_raises(self):
        from test_culture_network import fixture
        l = fixture(False)
        with self.assertRaises(Exception):
            l.execute("net.CitySummary(0,cities[2])")


class Rows(unittest.TestCase):
    def test_source_receiver_hub_and_none(self):
        l = culture()
        l.execute("r1=rows(1,'RESEARCH',3);r2=rows(2,'COMMERCE',3);r4=rows(4,'CULTURE',4);r3=rows(3,'NONE',0)")
        # Receiver: Culture from city 4, the last written record's civilization count.
        self.assertTrue(l.eval("find(r1,'CULTURE').receiver and not find(r1,'CULTURE').source"))
        self.assertEqual(l.eval("find(r1,'CULTURE').n"), 1)
        self.assertEqual(l.eval("joined(find(r1,'CULTURE').sources)"), '4')
        # Source: Culture IV routed to a hub.
        self.assertTrue(l.eval("find(r4,'CULTURE').source"))
        # Hub row for the Commerce center, plus what it receives itself.
        self.assertEqual(l.eval("joined(find(r2,'HUB').kinds)"), 'CULTURE,INDUSTRY,RESEARCH')
        self.assertTrue(l.eval("find(r2,'CULTURE').receiver"))
        # No participation. The D0080 section remains visible with an empty list.
        self.assertEqual(l.eval("#r3.rows"), 0)
        self.assertFalse(l.eval("find(r1,'CULTURE').pending==true"))

    def test_output_needs_the_design_level(self):
        l = culture()
        # Culture outputs from IV only; a lower level reaching the hub is no source row.
        l.execute("cities[4].active=3;net.Refresh(0);cn.Audit()")
        self.assertIsNone(l.eval("find(rows(4,'CULTURE',3),'CULTURE')"))
        # Research outputs from I: the capital self-access makes city 1 a source.
        l.execute("r=rows(1,'RESEARCH',3)")
        self.assertTrue(l.eval("find(r,'RESEARCH').source and find(r,'RESEARCH').level==3"))
        # D0078 Industry III is a source even after all routes close.
        l.execute("send('',0)")
        self.assertTrue(l.eval("find(rows(5,'INDUSTRY',3),'INDUSTRY').source"))

    def test_membership_survives_an_empty_effect_summary(self):
        l = culture()
        # City 5 is reached by Culture but its record carries no civilizations yet.
        l.execute("cn.records['0:5'].n=0")
        l.execute("r=find(rows(5,'INDUSTRY',3),'CULTURE')")
        self.assertTrue(l.eval("r.receiver and r.n==0 and #r.members==1"))
        self.assertTrue(l.eval("r.members[1].city==4 and r.members[1].active==4"))

    def test_reads_no_consumer_plan_or_carrier(self):
        l = culture()
        l.execute("""counts={};factReads={};historyReads={}
          cities[1].GetBuildings=function()error('CARRIER_READ')end
          local r=rows(1,'RESEARCH',3)""")
        self.assertIsNone(l.eval("next(factReads)"))
        self.assertIsNone(l.eval("next(historyReads)"))
        self.assertIsNone(l.eval("counts.derive_executed"))

    def test_pending_network_keeps_last_result(self):
        l = culture()
        l.execute("net.CitySummary=function()error('NETWORK_REFRESH_PENDING')end;r=rows(1,'RESEARCH',3)")
        self.assertTrue(l.eval("find(r,'CULTURE').receiver and find(r,'CULTURE').pending"))
        self.assertEqual(l.eval("find(r,'CULTURE').n"), 1)
        self.assertTrue(l.eval("r.pending"))
        self.assertIn('NETWORK_REFRESH_PENDING', l.eval("r.error"))

    def test_one_failed_summary_only_affects_its_row(self):
        l = culture()
        l.execute("""shared.StandardizationEffects={Summary=function()error('STD_BROKEN')end}
          shared.CultureNetwork.Summary=function()error('CN_BROKEN')end
          r=rows(2,'COMMERCE',3)""")
        culture_row = "find(r,'CULTURE')"
        self.assertTrue(l.eval(culture_row + ".receiver and " + culture_row + ".pending"))
        self.assertIn('CN_BROKEN', l.eval(culture_row + ".error"))
        self.assertFalse(l.eval("find(r,'HUB').pending==true"))
        self.assertTrue(l.eval("find(r,'INDUSTRY').pending"))
        self.assertIn('STD_BROKEN', l.eval("find(r,'INDUSTRY').error"))

    def test_presentation_failure_blanks_only_the_section(self):
        source = (M/'Gameplay.lua').read_text()
        self.assertIn("local good,n=pcall(function()return SPCNetworkPresentation.Read(shared,playerID,c,f.specialization,f.active)end)", source)
        self.assertIn("if good then f.network=n", source)
        self.assertIn("f.network={rows={},error='NETWORK_PRESENTATION_FAILED'}", source)
        self.assertNotIn("f.network=good and n or {rows={},error=tostring(n)}", source)


# Consumer summaries record the last written plan, without auditing again.
class ResearchSummary(unittest.TestCase):
    def fixture(self):
        import lupa.lua55
        from test_refactor_s5d1 import research
        # research() swaps the module-wide LuaRuntime for its tracked Lua 5.1
        # double; restore it so later tests in the same stage keep their runtime.
        runtime = lupa.lua55.LuaRuntime
        try:
            l = research()
        finally:
            lupa.lua55.LuaRuntime = runtime
        l.execute("""shared.NetworkBridge.CurrentResearchBatch=function(pid)
          return {input={validity='VERIFIED',effectAvailability='AVAILABLE'},recipients={[1]={[1]=true},[2]={[1]=true}},
           levels={[1]=cities[1].active},rolesPending={},tokens={'CITY1','CITY2'}}end
          cities[2].active=1;chair.Audit()""")
        return l

    def test_last_written_guidance(self):
        l = self.fixture()
        l.execute("s=chair.Summary(0,2)")
        self.assertEqual(l.eval("s.level"), l.eval("cities[1].active"))
        self.assertEqual(l.eval("s.sources[1].city"), 1)
        self.assertGreater(l.eval("s.total"), 0)
        self.assertIsNone(l.eval("s.error"))

    def test_summary_is_a_copy_and_does_not_audit(self):
        l = self.fixture()
        l.execute("""local s=chair.Summary(0,2);s.sources[1].city=9;s.level=0
          cities[2].GetBuildings=function()error('CARRIER_READ')end""")
        self.assertEqual(l.eval("chair.Summary(0,2).sources[1].city"), 1)
        self.assertIsNone(l.eval("chair.Summary(0,9).level"))


class Display(unittest.TestCase):
    def view(self, rows):
        from test_culture_institutions import display
        l = display()
        l.execute("v.network={enabled=false,cost=0,rows=" + rows + "};LuaEvents.SPC_PresentationChanged()")
        return l

    def test_rows_under_the_institutions(self):
        l = self.view("{{kind='RESEARCH',receiver=true,received=3,count=3,total=6,sources={{city=4,active=3}},members={{city=4,active=3}}},"
                      "{kind='CULTURE',source=true,members={{city=4,active=4}}},{kind='HUB',kinds={'CULTURE','RESEARCH'}}}")
        self.assertFalse(l.eval("Controls.NetworkSection.hidden"))
        self.assertEqual(l.eval("Controls.NetworkHeader.text"), '专业网络')
        self.assertEqual(l.eval("#networkRows.items"), 2)
        self.assertEqual(l.eval("networkRows.items[1].Kind.text"), '科研网络')
        self.assertEqual(l.eval("networkRows.items[1].lines.items[1].Level.text"), '等级 III')
        self.assertEqual(l.eval("networkRows.items[2].lines.items[1].City.text"), '本城')
        self.assertEqual(l.eval("networkNotes.items[1].Heading.text"), '贸易中心')
        self.assertEqual(l.eval("networkNotes.items[1].Body.text"), '可供接收的网络：2类')
        tip = l.eval("networkRows.items[1].Top.tip")
        self.assertIn('合计+6 [ICON_Science] 科技值', tip)
        self.assertIn('取最高等级（III级）', tip)
        self.assertIn('文化网络、科研网络', l.eval("networkNotes.items[1].Top.tip"))

    def test_pending_and_none(self):
        l = self.view("{{kind='CULTURE',receiver=true,pending=true,n=2,sources={4},members={{city=4}}}}")
        self.assertEqual(l.eval("networkRows.items[1].lines.items[1].Level.text"), '待确认')
        self.assertIn('上次确认', l.eval("networkRows.items[1].Top.tip"))
        l.execute("v.network={rows={},enabled=false,cost=0,hasRoute=false};LuaEvents.SPC_PresentationChanged()")
        self.assertFalse(l.eval("Controls.NetworkSection.hidden"))
        self.assertEqual(l.eval("networkNotes.items[1].Empty.text"), '暂无通往己方贸易中心的贸易路线')
        self.assertEqual(l.eval("#networkRows.items"), 0)

    def test_network_change_rebuilds_and_no_change_does_not(self):
        l = self.view("{{kind='CULTURE',receiver=true,n=2,sources={4},members={{city=4,active=4}}}}")
        l.execute("n=resets;for i=1,100 do LuaEvents.SPC_PresentationChanged()end")
        self.assertEqual(l.eval("resets-n"), 0)
        l.execute("v.network.rows[1].n=3;LuaEvents.SPC_PresentationChanged()")
        self.assertEqual(l.eval("resets-n"), 1)


if __name__ == '__main__':
    unittest.main()


class Publish(unittest.TestCase):
    def fixture(self):
        from test_refactor_s9c6a import fixture
        c = fixture()
        c.execute("""function withNetwork(rows)local s=value();s.network={rows=rows,pending=true};return s end
          sample={{kind='RESEARCH',receiver=true,received=2,count=2,total=3,sources={{city=4,active=2,native={}}},native={}},
           {kind='HUB',kinds={'CULTURE'}}}""")
        return c

    def test_rows_are_copied_and_detached(self):
        c = self.fixture()
        c.execute("""local s=withNetwork(sample);assert(d.PublishPresentation(0,packet(),s))
          sample[1].total=99;sample[1].sources[1].city=9;sample[2].kinds[1]='X'
          v=d.Take(0,'REQUEST').presentation.network""")
        self.assertTrue(c.eval("v.pending"))
        self.assertEqual(c.eval("v.rows[1].total"), 3)
        self.assertEqual(c.eval("v.rows[1].sources[1].city"), 4)
        self.assertIsNone(c.eval("v.rows[1].native"))
        self.assertIsNone(c.eval("v.rows[1].sources[1].native"))
        self.assertEqual(c.eval("v.rows[2].kinds[1]"), 'CULTURE')

    def test_more_rows_than_networks_is_rejected(self):
        c = self.fixture()
        c.execute("local r={};for i=1,5 do r[i]={kind='CULTURE',receiver=true}end;ok,why=d.PublishPresentation(0,packet(),withNetwork(r))")
        self.assertFalse(c.eval("ok"))
        self.assertEqual(c.eval("why"), 'PRESENTATION_TEXT_BUDGET')


class CapitalSelfAccess(unittest.TestCase):
    def test_capital_receives_its_own_network(self):
        l = culture()
        # City 1 is the Research capital: a center that receives its own Research network.
        l.execute("s=net.CitySummary(0,cities[1])")
        self.assertTrue(l.eval("s.self.RESEARCH"))
        self.assertIsNone(l.eval("s.receives.RESEARCH"))
        l.execute("shared.ResearchChair={Summary=function()return {level=3,count=3,total=6,sources={{city=1,active=3}}}end};r=rows(1,'RESEARCH',3)")
        self.assertTrue(l.eval("find(r,'RESEARCH').source and find(r,'RESEARCH').receiver"))
        self.assertEqual(l.eval("find(r,'RESEARCH').total"), 6)
