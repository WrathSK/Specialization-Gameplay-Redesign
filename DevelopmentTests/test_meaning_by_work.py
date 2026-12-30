"""Work-level Meaning. Read-only inputs, production owners and simulated native surfaces."""
from contextlib import closing
import sqlite3
import unittest
from unittest.mock import patch
from xml.etree import ElementTree

import test_culture_aesthetic as native
import test_refactor_s5d4c5 as collection
from test_culture_meaning_automatic import PIECES
from test_current_cold_effects import projections, restore_native_city_effects
from test_environment_assembly import replay, snapshot
from refactor_harness import ROOT, legacy_source_observation


MOD = ROOT / 'Mod'


class Profiles(unittest.TestCase):
    """Run separately with the two pinned profile databases."""
    def test_exact_city_modifiers_existing_work_rules_and_pillage(self):
        root = ElementTree.parse(MOD / 'SpecializationP0.modinfo')
        for relative, action in [('Data/CultureMeaningYields.sql', 'UpdateDatabase'),
                                 ('UI/GreatWorksOverview_SPCMeaning.lua', 'ImportFiles')]:
            self.assertEqual([f.text for f in root.findall('./Files/File')].count(relative), 1)
            self.assertEqual([f.text for f in root.findall('./InGameActions/'+action+'/File')].count(relative), 1)
        for profile in ('SPC_OFFICIAL_DB', 'SPC_HD_DB'):
            with self.subTest(profile=profile), closing(snapshot(profile)) as db:
                def works():
                    return [db.execute(f'SELECT * FROM {name} ORDER BY rowid').fetchall()
                            for name in ('Building_GreatWorks', 'GreatWork_YieldChanges', 'BuildingModifiers',
                                         'Modifiers', 'ModifierArguments')]
                before = works()
                replay(db, hd=profile == 'SPC_HD_DB', selected={'SPC_MeaningYields', 'SPC_InternalCarrierPillage'})
                after = works()
                for i, (old, new) in enumerate(zip(before, after)):
                    self.assertEqual(old, new[:len(old)])
                    self.assertEqual(len(new)-len(old), (0, 0, 101, 101, 202)[i])
                rows = db.execute("""
                  SELECT b.BuildingType,y.Value,CAST(a.Value AS INTEGER)
                  FROM Buildings b JOIN Buildings_XP2 x USING(BuildingType)
                  JOIN BuildingModifiers bm USING(BuildingType) JOIN Modifiers m USING(ModifierId)
                  JOIN DynamicModifiers dm USING(ModifierType)
                  JOIN ModifierArguments y ON y.ModifierId=m.ModifierId AND y.Name='YieldType'
                  JOIN ModifierArguments a ON a.ModifierId=m.ModifierId AND a.Name='Amount'
                  WHERE b.BuildingType GLOB 'BUILDING_SPC_MEANING_CITY_*'
                   AND b.InternalOnly=1 AND b.Housing=0 AND b.CitizenSlots=0 AND x.Pillage=0
                   AND b.PrereqDistrict='DISTRICT_CITY_CENTER' AND bm.ModifierId=b.BuildingType
                   AND dm.CollectionType='COLLECTION_OWNER' AND dm.EffectType='EFFECT_ADJUST_CITY_YIELD_CHANGE'
                """).fetchall()
                self.assertEqual({k: (y, n) for k, y, n in rows}, PIECES)
                bonuses = {v for v, in db.execute('SELECT SUM(ThemingYieldMultiplier) FROM Building_GreatWorks GROUP BY BuildingType')}
                self.assertEqual(bonuses, {0, 100, 200} if profile == 'SPC_HD_DB' else {0, 100})


BOOT = """
event(Events,'GreatWorkMoved')
"""

HELPERS = """
gw=shared.GreatWorkFacts
am='BUILDING_AMPHITHEATER';ox='BUILDING_OXFORD_UNIVERSITY'
q1='GREATWORK_QU_YUAN_1';q2='GREATWORK_QU_YUAN_2';bh='GREATWORK_BHASA_1'
function bid(name)return GameInfo.Buildings[name].Index end
function paid(c,y)
 local t=0
 for name,v in pairs(bits)do
  if v[1]=='YIELD_'..y and c.present[bid(name)]then t=t+v[2]end
 end
 return t
end
function retiredCount(c)
 local n=0
 for _,name in ipairs(SPCCultureMeaningModel.Retired)do if c.present[bid(name)]then n=n+1 end end
 return n
end
function collect(seq,left,right,unknown)
 local p=packet(seq,0,0)
 local rows={}
 for _,pair in ipairs({{a,left},{b,right}})do
  local c=pair[1]
  rows[#rows+1]=c.id..',-1,EMPTY'
  for _,w in ipairs(pair[2])do
   local entry=c.id..','..w[3]..','..w[4]
   rows[#rows+1]=entry
   p.FactsData=p.FactsData..c.id..','..bid(w[1])..','..w[2]..','..w[3]..','..w[4]..','..(w[5] and 1 or 0)..';'
   p.FactsCount=p.FactsCount+1
  end
 end
 p.Data=table.concat(rows,';');p.Count=#rows
 if unknown then p.FactsRefs=p.FactsRefs:gsub('^1,([0-9a-f]+),1;','1,%1,0;');p.Valid=0;p.Data='' end
 if p.FactsCount==0 then p.FactsData='EMPTY'end
 meaningRequest(0,p);pp()
 assert(gw.acceptedSeq==seq,gw.lastError or 'sample rejected')
end
function civic(c)
 local gov=district(c,8,'DISTRICT_GOVERNMENT')
 local dip=district(c,9,'DISTRICT_DIPLOMATIC_QUARTER')
 for _,kind in ipairs({'BUILDING_GOV_TALL','BUILDING_GOV_FAITH'})do building(c,kind,gov)end
 for _,kind in ipairs({'BUILDING_CONSULATE','BUILDING_CHANCERY'})do building(c,kind,dip)end
 return gov,dip
end
function activate(c,n)
 c.active=n
 shared.FactChanges.Emit({owner=0,cityID=c.id,kinds={'ACTIVE'},cause='CAPACITY_CHANGED'})
 pp()
end
"""

# Only a local interface double. The installed UI and its assets are not fixtures.
GALLERY = """
building(a,am,a.ds[2]);fire('LoadScreenClose')
local holy=district(a,7,'DISTRICT_HOLY_SITE')
local worship=nativeCulture and 'BUILDING_MOSQUE' or 'BUILDING_PAGODA'
for _,kind in ipairs({'BUILDING_SHRINE','BUILDING_TEMPLE',worship})do building(a,kind,holy)end
collect(1,{{am,0,101,q1},{am,1,102,q2}},{})
local version=meaning.changes
local function event()
 local callbacks={}
 return {Add=function(f)callbacks[f]=true end,Remove=function(f)callbacks[f]=nil end,
  emit=function()for f in pairs(callbacks)do f()end end,empty=function()return not next(callbacks)end}
end
Events={GameCoreEventPublishComplete=event(),GameCoreEventPlaybackComplete=event()}
publish=Events.GameCoreEventPublishComplete.emit;playback=Events.GameCoreEventPlaybackComplete.emit
Game.GetLocalPlayer=function()return 0 end
function HasCapability()return true end
function Initialize()initialized=true end
function OnShutdown()closed=true end
draws=0
ContextPtr={IsHidden=function()return hidden end}
Controls={PlacingContainer={IsHidden=function()return not dragging end}}
function ClearGreatWorkTransfer()dragging=false end
Locale.Lookup=function(key,...)
 local args={...}
 if not loc[key]then return key end
 return (loc[key]:gsub('{(%d+)_%w+}',function(i)return tostring(args[tonumber(i)])end))
end
local function label()
 return {SetText=function(s,t)s.text=t end,SetToolTipString=function(s,t)s.tip=t end}
end
local function row()
 local r={Resource=label()};table.insert(rows,r);return r
end
function AddYield(r,n,icon,value)
 sums[n]=(sums[n]or 0)+value;r.Resource:SetText(icon..value);r.Resource:SetToolTipString(n)
end
function PopulateGreatWorkSlot(card,c,b,info)
 if broken then error('HOST_RENDER_CAUSE')end
 for i,kind in ipairs({q1,q2})do
  local slot={DataField_GreatWorkIndex=100+i,DataField_GreatWorkType=GameInfo.GreatWorks[kind].Index,EmptySlot=label()}
  if i==2 and moving then slot.DataField_GreatWorkIndex=303 end
  slot.EmptySlot:SetToolTipString(GetGreatWorkTooltip(b,slot.DataField_GreatWorkIndex,slot.DataField_GreatWorkType,info))
  card.SlotCache[i]=slot
 end
 AddYield(row(),'LOC_YIELD_SCIENCE_NAME','[ICON_ScienceLarge]',4)
 if nativeCulture then AddYield(row(),'LOC_YIELD_CULTURE_NAME','[ICON_CultureLarge]',nativeCulture)end
 AddYield(row(),'Tourism','[ICON_TourismLarge]',8)
 return 2
end
function UpdateGreatWorks()
 draws=draws+1;sums={};rows={}
 card={SlotCache={},ThemeBonusIM={GetInstance=row},DefaultBG={GetSizeX=function()return 248 end},
       ThemeBonuses={CalculateSize=function()end,ReprocessAnchoring=function()end,GetSizeX=function()return wide and 260 or 210 end}}
 assert(PopulateGreatWorkSlot(card,a,{},GameInfo.Buildings[am])==2)
end
include('UI/GreatWorksOverview_SPCMeaning')
-- Expansion or HD may register the tooltip after our wildcard file is loaded.
function GetGreatWorkTooltip(b,id,kind,info)return 'original HD '..id end
ExposedMembers.SPC_P0=shared;shared.Version=SPCP0.VERSION
Initialize();assert(initialized and meaning.changes==version)
function check(on,expectedChanges)
 assert(sums.LOC_YIELD_SCIENCE_NAME==(on and 10 or 4) and sums.Tourism==8)
 assert(sums.LOC_YIELD_FAITH_NAME==(on and 6 or nil) and #rows==(on and 5 or 2)+(nativeCulture and 1 or 0))
 assert(sums.LOC_YIELD_GOLD_NAME==(on and 6 or nil) and sums.LOC_YIELD_FOOD_NAME==(on and 2 or nil))
 assert(rows[1].Resource.text==(on and (wide and '[ICON_Science]10' or '[ICON_ScienceLarge]10') or '[ICON_ScienceLarge]4'))
 assert((rows[1].Resource.tip:find('+6',1,true)~=nil)==on)
 for i,slot in ipairs(card.SlotCache)do
  local tip=slot.EmptySlot.tip
  assert(tip:find('original HD '..slot.DataField_GreatWorkIndex,1,true)==1)
  assert((tip:find('+3 [ICON_Science]',1,true)~=nil)==on)
  assert((tip:find('LOC_DISTRICT_HOLY_SITE_NAME',1,true)~=nil)==on)
  assert(not tip:find('LOC_SPC_',1,true) and not tip:find('{',1,true))
 end
 assert(meaning.changes==(expectedChanges or version))
end
"""


class Meaning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.case = cls.enterClassContext(projections(collection.CultureProjection))

    def fixture(self):
        with patch.object(native, 'FIX', native.FIX + BOOT):
            vm = self.case.fixture(real=True, ready=False)
        vm.globals().bits = native.lua_table(vm, {k: list(v) for k, v in PIECES.items()})
        vm.execute(HELPERS)
        return vm

    def test_background_resamples_theme_only_on_collection_work(self):
        from test_great_work_delivery import transport
        fx = transport("""
              a.slots[10]={100}
              local get=a.GetBuildings;reads=0
              function a:GetBuildings()
               local t=get(self)
               function t:IsBuildingThemedCorrectly(id)reads=reads+1;return themed==true end
               return t
              end
            """)
        fx.check("""
          assert(f.acceptedSeq==1 and requestLog[1].FactsData=='7,10,0,100,GREATWORK_BHASA_1,0;')
          local placement,scalar=0,0
          f.RegisterConsumer('Placement',function()placement=placement+1 end,true)
          f.RegisterConsumer('Count',function()scalar=scalar+1 end)
          themed=true;recollect()
          assert(f.acceptedSeq==2 and requestLog[2].FactsData=='7,10,0,100,GREATWORK_BHASA_1,1;')
          assert(f.Summary(0,7,true).works[1].themed and placement==1 and scalar==0)
          recollect();assert(ui.sends==2 and reads==3)
          for i=1,100 do pulse()end
          assert(ui.sends==2 and reads==3 and ui.retries==0)
        """)

    def test_two_writings_hd_reentry_and_duplicate(self):
        self.fixture().execute("""
        local arts,pagoda='BUILDING_JNR_LIBERAL_ARTS','BUILDING_PAGODA'
        a.active=3;building(a,'BUILDING_RESEARCH_LAB',a.ds[6],false)
        building(a,arts,a.ds[6]);local holy=district(a,7,'DISTRICT_HOLY_SITE')
        for _,kind in ipairs({'BUILDING_SHRINE','BUILDING_TEMPLE',pagoda})do building(a,kind,holy)end
        local works={{arts,1,101,q1},{pagoda,0,102,q2}}
        fire('LoadScreenClose');collect(1,works,{})
        for _,n in ipairs({3,4,3,4})do
         activate(a,n)
         local p=meaning.gallery.cities['0:1']
         assert(retiredCount(a)==0 and a.present[bid(arts)] and a.present[bid(pagoda)])
         local expected=n==4 and 6 or 0
         assert(paid(a,'SCIENCE')==expected and paid(a,'FAITH')==expected)
         if n==4 then
          assert(p==meaning.records['0:1'] and p.count==2 and p.epoch==gw.epoch)
          assert(p.domains.DISTRICT_CAMPUS.value==6 and p.domains.DISTRICT_HOLY_SITE.value==6)
          assert(p.hosts[bid(arts)].works[101].slot==1 and p.hosts[bid(pagoda)].works[102].slot==0)
          assert(p.hosts[bid(arts)].each.FAITH==3 and p.hosts[bid(pagoda)].each.SCIENCE==3)
         else assert(p==nil)end
        end
        local changes,version=meaning.changes,meaning.gallery.revision
        collect(2,works,{});update();pp()
        assert(meaning.changes==changes and meaning.gallery.revision==version)
        assert(not meaning.errors['0:1'] and not gw.consumerError)
        """)

    def test_same_count_era_and_city_placement_only(self):
        self.fixture().execute("""
        civic(a);building(a,am,a.ds[2]);building(a,ox,a.ds[1]);fire('LoadScreenClose')
        local calls=0
        gw.RegisterConsumer('SummaryOnly',function()calls=calls+1 end)
        for i,event in ipairs({false,true,true,false,false})do
         local together=i%2==1
         if event then fire('GreatWorkMoved',0,1,0,1)end
         local before=calls
         collect(i,{{ox,0,101,q1,together},{together and ox or am,together and 1 or 0,102,bh,together}},{})
         local p=meaning.gallery.cities['0:1']
         assert(p and p.count==2 and p.total.SCIENCE==6 and gw.Summary(0,1).eraCount==1)
         assert(paid(a,'SCIENCE')==(together and 12 or 6))
         assert(p.total.CULTURE==4 and paid(a,'CULTURE')==(together and 8 or 4))
         assert(p.hosts[bid(ox)].each.CULTURE==(together and 4 or 2))
         assert(p.hosts[bid(ox)].bonus==(together and 100 or 0))
         assert(calls-before==((event or i==1)and 1 or 0))
         assert(gw.Summary(0,1).works==nil)
         local w=gw.Summary(0,1,true);w.works[1].slot=99
         assert(gw.Summary(0,1,true).works[1].slot==0)
        end
        """)

    def test_move_unknown_exclusion_zero_and_exit(self):
        self.fixture().execute("""
        for _,c in ipairs({a,b})do civic(c);building(c,am,c.ds[2])end
        fire('LoadScreenClose')
        local first,second={am,0,101,q1},{am,1,102,q2}
        collect(1,{first,second},{})
        assert(paid(a,'SCIENCE')==6 and paid(b,'SCIENCE')==0)
        fire('GreatWorkMoved',0,1,0,2);collect(2,{first},{second})
        assert(paid(a,'SCIENCE')==3 and paid(b,'SCIENCE')==3)
        assert(paid(a,'CULTURE')==2 and paid(b,'CULTURE')==2)
        collect(3,{},{second},true)
        assert(gw.Summary(0,1).availability=='UNKNOWN' and paid(a,'SCIENCE')==3)
        assert(paid(a,'CULTURE')==2 and not meaning.gallery.cities['0:1'] and meaning.gallery.cities['0:2'])
        collect(4,{{'BUILDING_PALACE',0,991,'GREATWORK_RELIC_1'}},{second})
        assert(paid(a,'SCIENCE')==0 and not meaning.gallery.cities['0:1'])
        assert(paid(a,'CULTURE')==0 and gw.Read(0,1).excluded[1].id==991)
        b.owner=3;exits.CultureMeaning(b,{confirmed=true,targetID=2,origin={owner=0}})
        assert(not meaning.gallery.cities['0:2'] and paid(b,'SCIENCE')==0 and paid(b,'CULTURE')==0)
        b.owner=0;b.active=3;returns.CultureMeaning(0,b);pp()
        collect(5,{first},{});assert(paid(a,'SCIENCE')==3 and paid(b,'SCIENCE')==0)
        collect(6,{},{});assert(paid(a,'SCIENCE')==0)
        """)

    def test_culture_sources_and_neighborhood_follow_depth_without_new_collection(self):
        self.fixture().execute("""
        local gov,dip=civic(a)
        building(a,'BUILDING_HD_VILLA',a.ds[5]);building(a,'BUILDING_FOOD_MARKET',a.ds[5])
        fire('LoadScreenClose');collect(1,{{am,0,101,q1},{am,1,102,q2}},{{am,0,103,bh}})
        local function change(kind,where,add)
         building(a,kind,where,add);fire(add and 'BuildingAddedToMap' or 'BuildingRemovedFromMap',where.x,0,bid(kind),0);pp()
        end
        local function check(g,q)
         local p=meaning.gallery.cities['0:1']
         assert(p.domains.DISTRICT_GOVERNMENT.value==g,p.domains.DISTRICT_GOVERNMENT.value)
         assert(p.domains.DISTRICT_DIPLOMATIC_QUARTER.value==q,p.domains.DISTRICT_DIPLOMATIC_QUARTER.value)
         assert(paid(a,'FOOD')==6 and paid(a,'SCIENCE')==6 and paid(b,'CULTURE')==0 and paid(b,'SCIENCE')==3)
         local each=math.floor(g/2)+math.floor(q/2)
         assert(p.each.CULTURE==each and p.hosts[bid(am)].each.CULTURE==each)
         assert(p.total.CULTURE==each*2 and p.credit.CULTURE==each*2 and paid(a,'CULTURE')==each*2)
         assert(retiredCount(a)==0 and gw.acceptedSeq==1)
        end
        check(3,3)
        assert(meaning.Describe(0,a):find('文化：每件2｜全城基值4｜含主题化4',1,true))
        change('BUILDING_GOV_FAITH',gov,false);check(1,3)
        change('BUILDING_CHANCERY',dip,false);check(1,1)
        change('BUILDING_GOV_FAITH',gov,true);check(3,1)
        change('BUILDING_CHANCERY',dip,true);check(3,3)
        change('BUILDING_GOV_CULTURE',gov,true);check(6,3)
        change('BUILDING_HD_REGIONAL_COUNCIL_CENTER',dip,true);check(6,6)
        activate(a,3)
        assert(paid(a,'CULTURE')==0 and paid(a,'FOOD')==0 and not meaning.gallery.cities['0:1'])
        activate(a,4);check(6,6)
        """)

    def test_failed_withdrawal_keeps_first_write_cause(self):
        self.fixture().execute("""
        fire('LoadScreenClose')
        local first=bid('BUILDING_SPC_MEANING_CITY_SCIENCE_0')
        local second=bid('BUILDING_SPC_MEANING_CITY_SCIENCE_1')
        local create=P.CreateBuilding
        P.CreateBuilding=function(q,id)
         if id==second then error('FIRST_WRITE_CAUSE')end
         return create(q,id)
        end
        failRemove=first;local works={{am,0,101,q1}};collect(1,works,{})
        assert(meaning.errors['0:1']:find('FIRST_WRITE_CAUSE') and not meaning.gallery.cities['0:1'])
        assert(paid(a,'SCIENCE')==1 and retiredCount(a)==0)
        local withdrawal
        for _,row in ipairs(shared.ErrorLog.entries)do
         if row.label=='CultureMeaning:Withdrawal:0:1'then withdrawal=row.text end
        end
        assert(withdrawal:find('ME_REMOVE_UNCONFIRMED'))
        failRemove=nil;P.CreateBuilding=create;collect(2,works,{})
        assert(paid(a,'SCIENCE')==3 and meaning.gallery.cities['0:1'] and not meaning.errors['0:1'])
        """)

    def test_nine_domains_individual_floor_native_theme_and_bounds(self):
        self.fixture().execute("""
        civic(a)
        building(a,am,a.ds[2]);fire('LoadScreenClose')
        collect(1,{{am,0,101,q1},{am,1,102,q2}},{})
        local plan=meaning.gallery.cities['0:1']
        assert(plan.domains.DISTRICT_GOVERNMENT.value==3 and plan.domains.DISTRICT_DIPLOMATIC_QUARTER.value==3)
        assert(plan.each.CULTURE==2 and paid(a,'CULTURE')==4)
        local M=SPCCultureMeaningModel
        local bonuses=M.ThemeBonuses()
        assert(#M.Domains==9 and #M.Live==101 and #M.Retired==92 and #M.Owned==193)
        local depth={availability='READY',validity='VERIFIED',value={domains={}}}
        for _,d in ipairs(M.Domains)do depth.value.domains[d[1]]={value=10}end
        local works={hasConfirmed=true,availability='KNOWN',count=1,works={
         {building=bid('BUILDING_HERMITAGE'),id=91,slot=0,themed=true}}}
        local f={identity='CULTURE',active=4}
        local p=M.Plan(f,works,depth);M.Attribute(p,works,bonuses)
        for y,value in pairs({SCIENCE=5,PRODUCTION=10,GOLD=30,FOOD=5,FAITH=5,CULTURE=10})do
         assert(p.each[y]==value and p.credit[y]==value*3)
         p.credit[y]=p.credit[y]*4096
        end
        local paid={}
        for name in pairs(M.Carriers(p.credit))do
         local part=bits[name];local y=part[1]:sub(7);paid[y]=(paid[y]or 0)+part[2]
        end
        for y,v in pairs(p.credit)do assert(paid[y]==v)end
        depth.value.domains.DISTRICT_COMMERCIAL_HUB.value=1;depth.value.domains.DISTRICT_HARBOR.value=1
        assert(M.Plan(f,works,depth).each.GOLD==2)
        """)

    def test_reloaded_parts_retired_writer_and_native_health(self):
        before,after=self.fixture(),self.fixture()
        before.execute("""
        civic(a)
        for _,name in ipairs(SPCCultureMeaningModel.Retired)do
         building(a,name,SPCCultureMeaningModel.CarrierDistrict[name] and a.ds[2] or a.ds[1])
        end
        assert(retiredCount(a)==92)
        building(a,am,a.ds[2]);fire('LoadScreenClose')
        assert(meaningCount(a)==0)
        collect(1,{{am,0,101,q1}},{});assert(paid(a,'SCIENCE')==3)
        """)
        before.execute("assert(paid(a,'CULTURE')==2 and retiredCount(a)==0)")
        after.execute('civic(a)')
        restore_native_city_effects(before, after)
        after.execute("""
        fire('LoadScreenClose');pp()
        assert(paid(a,'CULTURE')==2 and retiredCount(a)==0)
        assert(paid(a,'SCIENCE')==3 and meaning.changes==0 and not meaning.gallery.cities['0:1'])
        collect(1,{{am,0,101,q1}},{});assert(meaning.changes==0 and meaning.gallery.cities['0:1'])
        local id=bid('BUILDING_SPC_MEANING_CITY_SCIENCE_0')
        loss(a,id);pp();assert(paid(a,'SCIENCE')==3 and meaning.changes==1)
        local n=writes;for i=1,100 do pp()end;assert(n==writes)
        collect(2,{},{});assert(paid(a,'SCIENCE')==0 and paid(a,'CULTURE')==0 and not meaning.gallery.cities['0:1'])
        """)

    def test_failed_creation_has_no_receipt_or_old_writer(self):
        self.fixture().execute("""
        building(a,am,a.ds[2]);fire('LoadScreenClose')
        local works={{am,0,101,q1}}
        failCreate=true;collect(1,works,{})
        assert(meaning.errors['0:1']:find('ME_CREATE_UNCONFIRMED') and not meaning.gallery.cities['0:1'])
        assert(meaningCount(a)==0 and paid(a,'SCIENCE')==0)
        failCreate=false;collect(2,works,{})
        assert(paid(a,'SCIENCE')==3 and meaning.gallery.cities['0:1'] and not meaning.errors['0:1'])
        """)

    def test_collector_once_per_occupied_host_and_wire_consistency(self):
        self.fixture().execute("""
        building(a,ox,a.ds[1]);building(a,am,a.ds[2]);fire('LoadScreenClose')
        local reads=0;local bld=a:GetBuildings()
        function bld:GetNumGreatWorkSlots(id)return (id==bid(ox) or id==bid(am))and 2 or 0 end
        function bld:GetGreatWorkInSlot(id,slot)if id==bid(ox)then return 101+slot end;return -1 end
        function bld:GetGreatWorkTypeFromIndex(id)return id==101 and q1 or bh end
        function bld:IsBuildingThemedCorrectly(id)assert(id==bid(ox));reads=reads+1;return true end
        local city={GetBuildings=function()return bld end}
        local raw=SPCGreatWorkFacts.Collector(P,true)(city)
        assert(reads==1 and #raw==2 and raw[1].themed and raw[2].themed)
        local plain=SPCGreatWorkFacts.Collector(P)(city)
        assert(reads==1 and plain[1].themed==nil)
        local p=packet(1,2,0)
        p.FactsData=SPCGreatWorkFacts.EncodeWork(1,raw[1])..SPCGreatWorkFacts.EncodeWork(1,raw[2])
        assert(gw.Receive(0,p));pp();assert(paid(a,'SCIENCE')==12)
        p.Seq=2;p.FactsData=p.FactsData:gsub('1;$','0;')
        local ok,code=gw.Receive(0,p)
        assert(not ok and code=='GW_INCONSISTENT_THEME' and gw.acceptedSeq==nil)
        assert(paid(a,'SCIENCE')==12)
        p.Seq=3;p.FactsData=p.FactsData:gsub(',[01];',';')
        ok,code=gw.Receive(0,p)
        assert(not ok and code=='GW_WORK_FORMAT' and gw.acceptedSeq==nil and paid(a,'SCIENCE')==12)
        """)

    def gallery(self, language, culture=False):
        vm = self.fixture()
        with closing(sqlite3.connect(':memory:')) as db:
            db.execute('CREATE TABLE LocalizedText(Language,Tag,Text,PRIMARY KEY(Language,Tag))')
            db.executescript((MOD/'Text/TestText.sql').read_text())
            vm.globals().loc = vm.table_from(dict(db.execute(
                "SELECT Tag,Text FROM LocalizedText WHERE Language=? AND Tag GLOB 'LOC_SPC_MEANING_*'", (language,))))
        if culture:
            zh = language == 'zh_Hans_CN'
            vm.globals().loc['LOC_DISTRICT_GOVERNMENT_NAME'] = '市政广场' if zh else 'Government Plaza'
            vm.globals().loc['LOC_DISTRICT_DIPLOMATIC_QUARTER_NAME'] = '外交区' if zh else 'Diplomatic Quarter'
            # Model a native subtotal of 8, without any additional Writing percentage.
            vm.execute('civic(a);nativeCulture=8')
        with legacy_source_observation():
            vm.execute(GALLERY)
        return vm

    def test_gallery_native_culture_two_sources_and_reentry(self):
        for language in ('zh_Hans_CN', 'en_US'):
            with self.subTest(language=language):
                self.gallery(language, culture=True).execute("""
                UpdateGreatWorks()
                for _,n in ipairs({4,3,4})do
                 activate(a,n);local version=meaning.changes
                 wide=n==4 and draws>1;publish()
                 local on=n==4
                 check(on,version)
                 assert(sums.LOC_YIELD_CULTURE_NAME==(on and 12 or 8))
                 local row=rows[2].Resource
                 assert(row.text==(on and (wide and '[ICON_Culture]12' or '[ICON_CultureLarge]12') or '[ICON_CultureLarge]8'))
                 assert((row.tip:find('+4',1,true)~=nil)==on)
                 for _,slot in ipairs(card.SlotCache)do
                  local tip=slot.EmptySlot.tip
                  assert((tip:find('+2 [ICON_Culture]',1,true)~=nil)==on)
                  local pair=Locale.Lookup('LOC_SPC_MEANING_JOIN',loc.LOC_DISTRICT_GOVERNMENT_NAME,loc.LOC_DISTRICT_DIPLOMATIC_QUARTER_NAME)
                  assert((tip:find(pair,1,true)~=nil)==on)
                 end
                 assert(paid(a,'CULTURE')==(on and 4 or 0))
                end
                OnShutdown()
                """)

    def test_gallery_keeps_original_tooltips_reuses_rows_and_waits_for_drag(self):
        for language in ('zh_Hans_CN', 'en_US'):
            with self.subTest(language=language):
                vm = self.gallery(language)
                vm.execute("""
                UpdateGreatWorks();check(true);publish();playback();assert(draws==1)
                wide=true;UpdateGreatWorks();check(true)
                dragging=true;gw.dirtyScope.cities[1]=true;gw.inputRevision=gw.inputRevision+1
                publish();assert(draws==2);ClearGreatWorkTransfer();check(false)
                gw.dirtyScope.cities={};playback();check(true);assert(draws==4)
                hidden=true;gw.acceptedSeq=nil;publish();assert(draws==4)
                hidden=false;UpdateGreatWorks();check(false)
                gw.acceptedSeq=2;publish();check(true)
                moving=true;UpdateGreatWorks();check(false)
                moving=false;local t=a.token;a.token='new';UpdateGreatWorks();check(false)
                a.token=t;gw.epoch=gw.epoch+1;publish();check(false)
                gw.epoch=gw.epoch-1;broken=true
                local ok,cause=pcall(UpdateGreatWorks)
                assert(not ok and cause:find('HOST_RENDER_CAUSE'))
                broken=false;UpdateGreatWorks();check(true)
                shared.Version='previous';UpdateGreatWorks();check(false)
                OnShutdown();assert(closed and Events.GameCoreEventPublishComplete.empty() and Events.GameCoreEventPlaybackComplete.empty())
                """)
