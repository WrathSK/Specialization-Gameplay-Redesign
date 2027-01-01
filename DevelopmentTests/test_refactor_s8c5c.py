"""Production legacy-owner wiring with actual Store, participants and target recovery."""
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch
import json,re,subprocess,unittest
from refactor_harness import ROOT,measure
from retired_crew_sources import B449, B452, B454, B455, B459, B460, B461, B462, B463, B464, B511, B513, B514, B515, B517, B518, B519, B521, B522, B523, B524, B533, boost_history, RETIRED_ADJACENCY_FILES, RETIRED_CITY_STARTS, RETIRED_GLOBALS, source as retired_source
from test_refactor_s7f import actual_store
from retired_crew_sources import B636, dialogue_post_history
from test_refactor_s8c5b import SETUP

BASE='49eee15'
EXPERIMENT_LOADS={
 'PurchaseProbe':('PurchaseLoadCleanup','InstallPurchaseLoad'),
 'GreatWorkProbe':('GreatWorkLoadCleanup','StartGreatWorkLoad'),
 'CommerceConvergence':('CommerceLegacyCleanup','StartCommerceLoad'),
 'Lv3Support':('Lv3Support','StartLv3Support'),
 'Lv3Effects':('Lv3Effects','StartLv3Effects'),
 'NetworkBoost':('NetworkBoost','StartBoostLoad'),
}

def replacement_method(name,source):
 replacement=EXPERIMENT_LOADS.get(name)
 if replacement and 'SPCLegacyCleanup.'+replacement[1]+'(' in source:return replacement[1]

def startup_slot(name,source):
 return EXPERIMENT_LOADS[name][0] if replacement_method(name,source) else name

def start_order(source):
 for name,(_,method) in EXPERIMENT_LOADS.items():
  # Compare the replacement cleanup call at the original observer's position.
  source=source.replace('SPCLegacyCleanup.'+method+'(', 'SPC'+name+'.Start(P,shared')
 source=source.replace('SPCGreatWorkFacts.StartDialogueTransport(', 'SPCDialogue.Start(P,shared')
 return re.findall(r'(SPC\w+)\.Start\(P,shared',source)

MODULES=('Lv3Support','Lv3Effects','Lv4Percent','PurchaseProbe','NetworkBoost','GreatWorkProbe','Dialogue','GreatWorkAdjacency','CommerceConvergence')
RETIRED_INDUSTRIAL_STARTS=('CopyYields','StandardizationDiscount')
SUPPORT=(*RETIRED_INDUSTRIAL_STARTS,'CultureInspirationProbe')
SYMBOL={'GreatWorkAdjacency':'SPCGWAdjacency'}
OLD_ASSERTIONS={
 'test_refactor_s3.Composition.test_start_order_matches_original_production_sequence',
 'test_refactor_s8c4.ActualCurrentOwners.test_actual_production_Withdraw_and_fixture_hold_duties_are_preserved'}

def entry(name,source=None):
 s=source or(ROOT/'Mod/Gameplay.lua').read_text();a=s.index("composition.Run('"+name+"'");b=s.find('\n\n',a)
 return s[a:]if b<0 else s[a:b]

@contextmanager
def old_gameplay_assertion():
 p=ROOT/'Mod/Gameplay.lua';old=subprocess.check_output(['git','show',BASE+':Mod/Gameplay.lua'],cwd=ROOT,text=True);read=Path.read_text
 with patch.object(Path,'read_text',lambda path,*a,**kw:old if path==p else read(path,*a,**kw)):yield


def production(extra='',failure=None,late=None,*,modules=None,gameplay=None,prior_post=False):
 if prior_post:gameplay=retired_source('Gameplay.lua',B636)
 gameplay=gameplay or (ROOT/'Mod/Gameplay.lua').read_text()
 has_boost="composition.Run('NetworkBoost'" in gameplay
 v=actual_store()
 if has_boost:
  boost_history(v);v.execute('historicalBoost=true')
 elif prior_post:dialogue_post_history(v)
 v.execute('priorInfo=P.Info;priorGameInfo=GameInfo');v.execute(SETUP.split('coreBeforeTurns=')[0])
 v.execute("""
 P.Field=function(t,k)return t and t[k]end;P.Count=function()end;P.Observe=function()end
 P.Info=function(t,k)if t=='Buildings'then return definitions[k]end;return priorInfo(t,k)end
 setmetatable(GameInfo,{__index=priorGameInfo})
 P.Rows=function()return {}end
 shared.EffectiveFacts=(function(t)local function fresh(_,r)return r()end;t.WithPhase=t.WithPhase or function(_,fn,...)return fn(...)end;t.Inspect=t.Inspect or function(pid,c,project)return project(t.Read(pid,c),fresh,fresh)end;t.NewReader=t.NewReader or function()return function(pid,c,project)if project then return t.Inspect(pid,c,project)end;return t.Read(pid,c)end end;t.DistrictWriteVersion=t.DistrictWriteVersion or function()local v=t.Version and t.Version()or nil;return v,v,false end;return t end){Read=function()error('POSITIVE_FACTS_FORBIDDEN')end}
 local source=GameInfo.Eras
 P.Rows=function(t)if t~='Eras'then return {}end;local out={};for r in source()do out[#out+1]=r end;return out end
 registered={};local register=shared.CityProgressionStore.RegisterExit
 shared.CityProgressionStore.RegisterExit=function(name,fn)assert(not registered[name]);registered[name]=true;return register(name,fn)end
 include('RuntimeComposition');composition=SPCRuntimeComposition.New(shared)
 for _,name in ipairs({'CityProgressionStore','RuntimeRetirement','EffectiveFacts','NativeFacts','GreatWorkFacts'})do
  assert(composition.Run(name,{}, {},function()end))
 end
 """+extra)
 if modules is None:
  modules=tuple(name for name in MODULES if name not in ('GreatWorkAdjacency','Lv4Percent','NetworkBoost')
                or "composition.Run('"+name+"'" in gameplay)
 include=v.globals().include
 def wrapped(name):
  if failure==name:raise RuntimeError('INCLUDE_FAILURE_'+name)
  if name in EXPERIMENT_LOADS and not replacement_method(name,gameplay):
   original={'CommerceConvergence':B519,'Lv3Support':B522,'Lv3Effects':B522,'NetworkBoost':B523}.get(name,B511)
   out=v.execute(retired_source(name+'.lua',original))
  elif name+'.lua' in RETIRED_ADJACENCY_FILES:out=v.execute(retired_source(name+'.lua',B518))
  elif name=='Lv4Percent':out=v.execute(retired_source(name+'.lua',B521))
  elif name in ('Dialogue','DialogueModel'):out=v.execute(retired_source(name+'.lua',B524))
  elif has_boost and name=='GreatWorkFacts':out=v.execute(retired_source('GreatWorkFacts.lua',B533))
  else:out=include(name)
  if late==name:
   sym=SYMBOL.get(name,'SPC'+name)
   v.execute('local module=_G[...];local start=module.Start;module.Start=function(...)local out=start(...);error("LATE_START_FAILURE")end',sym)
  return out
 v.globals().include=wrapped
 v.execute(entry('LegacyCleanup',gameplay))
 for name in modules:
  slot=startup_slot(name,gameplay)
  if name=='Dialogue' and 'SPCGreatWorkFacts.StartDialogueTransport(' in gameplay:
   v.globals().include('GreatWorkFacts')
   if failure==name:
    v.execute("SPCGreatWorkFacts.StartDialogueTransport=function()error('DIALOGUE_START_FAILURE')end")
   if late==name:
    v.execute("local start=SPCGreatWorkFacts.StartDialogueTransport;SPCGreatWorkFacts.StartDialogueTransport=function(...)start(...);error('LATE_START_FAILURE')end")
  method=replacement_method(name,gameplay)
  if method and failure==name:
   v.execute("SPCLegacyCleanup[...]=function()error('RELOCATED_START_FAILURE')end",method)
  if method and late==name:
   v.execute("local name=...;local start=SPCLegacyCleanup[name];SPCLegacyCleanup[name]=function(...)start(...);error('LATE_START_FAILURE')end",method)
  v.execute(entry(slot,gameplay))
 v.execute("if shared.Dialogue then shared.Dialogue.retired=true end;composition.Complete();s=shared.CityProgressionStore;function status()return s.Status(ca).exitStatus end;function lose()T.loss(ca,9,900)end")
 return v


class Production(unittest.TestCase):
 def test_real_production_options_register_one_gate_and_preserve_all_old_start_order(self,reply_service=True,retired=True):
  s=(ROOT/'Mod/Gameplay.lua').read_text();old=subprocess.check_output(['git','show',BASE+':Mod/Gameplay.lua'],cwd=ROOT,text=True)
  pattern=r'(SPC\w+)\.Start\(P,shared'
  names=start_order(s);self.assertEqual(names.count('SPCLegacyCleanup'),1)
  # B357 subsequently added the accepted reply service at this exact point.
  # Keep the complete prior order assertion, now including that approved addition.
  expected=re.findall(pattern,old)
  if reply_service or retired:expected.insert(expected.index('SPCCrewPrecision'),'SPCPlayerActionReplies')
  if retired:
   expected.append('SPCPlaytestBoundaryDiagnostics') # The approved B397 observer remains packaged.
   for name in RETIRED_GLOBALS:expected.remove(name)
   expected.remove('SPCUnitSiteProbe') # B447 removed only the diagnostic startup.
   expected.insert(expected.index('SPCNetworkIsolation')+1,'SPCRuntimeGC')
   self.assertEqual([n for n in re.findall(pattern,retired_source('Gameplay.lua',B449)) if n!='SPCLegacyCleanup'],expected)
   expected.remove('SPCTradeRouteProbe')
   self.assertEqual([n for n in re.findall(pattern,retired_source('Gameplay.lua',B452)) if n!='SPCLegacyCleanup'],expected)
   expected.remove('SPCTimedProductionProbe')
   self.assertEqual([n for n in re.findall(pattern,retired_source('Gameplay.lua',B454)) if n!='SPCLegacyCleanup'],expected)
   expected.remove('SPCProjectTurnObservation')
   self.assertEqual([n for n in re.findall(pattern,retired_source('Gameplay.lua',B455)) if n!='SPCLegacyCleanup'],expected)
   expected.remove('SPCOverflowStorageProbe')
   self.assertEqual([n for n in re.findall(pattern,retired_source('Gameplay.lua',B459)) if n!='SPCLegacyCleanup'],expected)
   expected.remove('SPCHalfYieldProbe')
   self.assertEqual([n for n in re.findall(pattern,retired_source('Gameplay.lua',B460)) if n!='SPCLegacyCleanup'],expected)
   expected.remove('SPCCompletionProbe')
   self.assertEqual([n for n in re.findall(pattern,retired_source('Gameplay.lua',B461)) if n!='SPCLegacyCleanup'],expected)
   expected.remove('SPCCitySequenceProbe')
   self.assertEqual([n for n in re.findall(pattern,retired_source('Gameplay.lua',B462)) if n!='SPCLegacyCleanup'],expected)
   for name in ('SPCEligibilityProbe','SPCQualificationProbe'):expected.remove(name)
   self.assertEqual([n for n in re.findall(pattern,retired_source('Gameplay.lua',B463)) if n!='SPCLegacyCleanup'],expected)
   for name in ('SPCStorageProbe','SPCEnvelopeProbe'):expected.remove(name)
   self.assertEqual([n for n in re.findall(pattern,retired_source('Gameplay.lua',B464)) if n!='SPCLegacyCleanup'],expected)
   expected.remove('SPCCompletionRecordProbe')
   for name in RETIRED_INDUSTRIAL_STARTS:expected.remove('SPC'+name)
   self.assertEqual([n for n in start_order(retired_source('Gameplay.lua',B515)) if n!='SPCLegacyCleanup'],expected)
   for name in RETIRED_CITY_STARTS:expected.remove('SPC'+name)
   self.assertEqual([n for n in start_order(retired_source('Gameplay.lua',B517)) if n!='SPCLegacyCleanup'],expected)
   expected.remove('SPCCultureInspirationProbe')
   self.assertEqual([n for n in start_order(retired_source('Gameplay.lua',B518)) if n!='SPCLegacyCleanup'],expected)
   expected.remove('SPCGWAdjacency')
   self.assertEqual([n for n in start_order(retired_source('Gameplay.lua',B521)) if n!='SPCLegacyCleanup'],expected)
   expected.remove('SPCLv4Percent')
   from retired_crew_sources import B527
   self.assertEqual([n for n in start_order(retired_source('Gameplay.lua',B527)) if n!='SPCLegacyCleanup'],expected)
   expected.remove('SPCNetworkIsolation')
   if "composition.Run('NetworkBoost'" not in s:
    self.assertEqual([n for n in start_order(retired_source('Gameplay.lua',B533)) if n!='SPCLegacyCleanup'],expected)
    expected.remove('SPCNetworkBoost')
   if not reply_service:expected.remove('SPCPlayerActionReplies')
  if "composition.Run('ResearchManuscript'" in s: # B554 approved 研究手稿 owner
   expected.insert(expected.index('SPCEngineeringStudyProjects')+1,'SPCResearchManuscriptProjects')
  if "composition.Run('ResearchExchange'" in s: # B557 approved 学术协作 owner (D0072)
   expected.insert(expected.index('SPCResearchChair')+1,'SPCResearchExchange')
  if 'SPCOwnershipDiagnostics' in s: # B558 isolated ownership probe, last optional startup
   expected.append('SPCOwnershipDiagnostics')
  if "composition.Run('ManagementCapacity'" in s: # B566 approved capacity owner (D0067 + D0073), right after NativeFacts (a .New owner)
   expected.insert(expected.index('SPCResearchTraditionEffects'),'SPCManagementCapacity')
  if retired: # B580 and B582, following the last historical comparison above.
   pos=expected.index('SPCEventTimingDiagnostics')
   expected[pos:pos]=['SPCNetworkReception','SPCCapitalInvestmentDiagnostics']
  self.assertEqual([n for n in names if n!='SPCLegacyCleanup'],expected)
  self.assertLess(s.index("composition.Run('CityProgressionStore'"),s.index("composition.Run('LegacyCleanup'"))
  next_owner='EffectiveFacts' if retired else 'BindingProbe'
  self.assertLess(s.index("composition.Run('LegacyCleanup'"),s.index(f"composition.Run('{next_owner}'"))
  self.assertNotIn("composition.Run('YieldCarrierExit'",s)
  for name in MODULES:
   slot=startup_slot(name,s)
   if retired and name=='NetworkBoost' and "composition.Run('NetworkBoost'" not in s:
    self.assertIn('StartBoostLoad',entry(name,retired_source('Gameplay.lua',B533)))
   elif retired and name in ('GreatWorkAdjacency','Lv4Percent'):
    self.assertNotIn("composition.Run('"+name+"'",s)
    self.assertIn('centralExit=true',entry(name,retired_source('Gameplay.lua',B518 if name=='GreatWorkAdjacency' else B521)))
   elif replacement_method(name,s):
    self.assertIn('SPCLegacyCleanup.'+replacement_method(name,s)+'(',entry(slot,s))
    if name in ('Lv3Effects','Lv3Support'):
     self.assertIn('centralExit=true',entry(name,retired_source('Gameplay.lua',B522)))
   elif retired and name=='Dialogue':
    self.assertIn('centralExit=true',entry(name,retired_source('Gameplay.lua',B524)))
    self.assertIn('SPCGreatWorkFacts.StartDialogueTransport(P,shared)',entry(name,s))
   else:self.assertIn('centralExit=true',entry(name,s))
  self.assertIn('retireCommerce=true',entry('Lv3Effects',retired_source('Gameplay.lua',B522)))
  for name in ('NetworkBoost','GreatWorkAdjacency','CommerceConvergence'):
   archived=retired_source('Gameplay.lua',B518) if retired and name=='GreatWorkAdjacency' else s
   if retired and name=='CommerceConvergence':archived=retired_source('Gameplay.lua',B519)
   if retired and name=='NetworkBoost':archived=retired_source('Gameplay.lua',B523)
   self.assertIn('retired=true',entry(name,archived))
  for name in SUPPORT:
   if retired and name in RETIRED_INDUSTRIAL_STARTS:
    self.assertNotIn("composition.Run('"+name+"'",s)
    self.assertNotIn('centralExit',entry(name,retired_source('Gameplay.lua',B513)))
   elif retired and name=='CultureInspirationProbe':
    self.assertNotIn("composition.Run('CultureInspirationProbe'",s)
    self.assertNotIn('centralExit',entry(name,retired_source('Gameplay.lua',B517)))
   else:self.assertNotIn('centralExit',entry(name,s))
  v=production()
  omitted={'GreatWorkAdjacency','Lv4Percent'} if retired else set()
  if retired and "composition.Run('NetworkBoost'" not in s:omitted.add('NetworkBoost')
  present=[startup_slot(name,s) for name in MODULES if name not in omitted]
  v.execute("for _,name in ipairs({...})do assert(shared.StartStatus[name].state=='OK',name)end",*present)
  expected_count=1409 if "composition.Run('NetworkBoost'" in s else 283
  v.execute("local n=0;for name in pairs(registered)do assert(name=='LegacyCleanup');n=n+1 end;assert(n==1);lose();assert(status()=='WITHDRAWN'and removeCalls==... and plotWrites==2);assert(ca.present[999999]and cb.present[999999]and ca.plotValues.OTHER=='keep');for id in pairs(byID)do assert(not ca.present[id]and cb.present[id])end",expected_count)
  measure('S8c5c_actual_production_cleanup',{'prior_legacy_exits':11,'current_legacy_exit_gates':1,'building_removals':expected_count,'plot_writes':2,'native_effect_cleanup':'USER_GAME_TEST_REQUIRED','new_events_timers':0})
 def test_thunk_is_registered_before_include_or_Start_can_fail(self):
  for failure,late in (('LegacyCleanup',None),(None,'LegacyCleanup')):
   v=production(failure=failure,late=late);v.execute("assert(shared.StartStatus.LegacyCleanup.state=='FAILED'and shared.LegacyCleanup==nil);assert(shared.StartStatus.Lv3Support.state=='SKIPPED_DEPENDENCY'and shared.StartStatus.Lv3Effects.state=='SKIPPED_DEPENDENCY'and shared.StartStatus.Dialogue.state=='SKIPPED_DEPENDENCY');lose();assert(status()=='PARTIAL_HELD'and removeCalls==0 and plotWrites==0);s.ExitConfirmed();s.ExitConfirmed();assert(status()=='PARTIAL_HELD')")
 def test_required_participant_failure_never_fakes_group_success(self):
  for name in ('Lv3Support','Lv3Effects','Dialogue'):
   for is_late in (False,True):
    v=production(failure=None if is_late else name,late=name if is_late else None,prior_post=name=='Dialogue')
    v.execute("failed=...;assert(shared.StartStatus[failed].state=='FAILED');lose();assert(status()=='PARTIAL_HELD'and plotWrites==2 and not ca.present[definitions[byGroup.GreatWorkProbe.names[1]].Index]);s.ExitConfirmed();s.ExitConfirmed();assert(status()=='PARTIAL_HELD')",name)
 def test_nonparticipant_start_failure_does_not_lose_its_physical_cleanup(self):
  source=(ROOT/'Mod/Gameplay.lua').read_text()
  for name in ('PurchaseProbe','GreatWorkProbe','Lv4Percent','NetworkBoost','GreatWorkAdjacency','CommerceConvergence'):
   archive={'GreatWorkAdjacency':B518,'Lv4Percent':B521,'NetworkBoost':B533}.get(name)
   gameplay=retired_source('Gameplay.lua',archive) if archive else source
   v=production(failure=name,gameplay=gameplay)
   v.execute("local name,count=...;assert(shared.StartStatus[name].state=='FAILED');lose();assert(status()=='WITHDRAWN'and removeCalls==count and plotWrites==2)",
             startup_slot(name,gameplay),1409 if archive else 283)
 def test_exact_adjacency_group_stays_in_confirmed_exit_without_the_old_module(self):
  v=production();v.execute(r'''
   assert(shared.GreatWorkAdjacency==nil and shared.StartStatus.GreatWorkAdjacency==nil)
   faultGroup='GreatWorkAdjacency';lose()
   assert(status()=='PARTIAL_HELD' and removeByGroup.GreatWorkAdjacency==nil and removeCalls==127)
   for _,name in ipairs(byGroup.GreatWorkAdjacency.names)do
    local id=definitions[name].Index
    assert(ca.present[id] and cb.present[id])
   end
   faultGroup=nil;s.ExitConfirmed()
   assert(status()=='WITHDRAWN' and removeByGroup.GreatWorkAdjacency==156 and removeCalls==283)
   s.ExitConfirmed();assert(removeCalls==283)
   for _,name in ipairs(byGroup.GreatWorkAdjacency.names)do
    local id=definitions[name].Index
    assert(not ca.present[id] and cb.present[id])
   end
  ''')
 def test_actual_two_target_owners_recover_independently_after_Store_budget(self):
  v=production("""
  local has=P.HasBuilding;P.HasBuilding=function(b,id)local group=byID[id].group
   if group=='Lv3Support'and not supportReady or group=='Lv3Effects'and not effectsReady then return nil end
   return has(b,id)
  end
  """)
  v.execute("""
  shared.Lv3Support.ready=true;shared.Lv3Effects.ready=true
  lose();s.ExitConfirmed();s.ExitConfirmed();assert(status()=='PARTIAL_HELD')
  local prior=removeCalls;supportReady=true;shared.Lv3Support.Audit({player=9,city=900})
  assert(status()=='PARTIAL_HELD'and removeCalls==prior+12)
  effectsReady=true;shared.Lv3Effects.Audit({player=9,city=900});assert(status()=='WITHDRAWN'and removeCalls==283)
  local n=removeCalls;shared.Lv3Support.Audit({player=9,city=900});shared.Lv3Effects.Audit({player=9,city=900});assert(removeCalls==n)
  """)
 def test_exact_Dialogue_hold_clears_only_after_its_physical_readback(self):
  for field,value in (('MATCH',None),('owner',11),('city',12345),('reference','OTHER')):
   v=production(prior_post=True);v.execute("""
   local d=shared.Dialogue;d.carrierTest={owner=0,reference='HOLD'};d.meaningOverride={reference='HOLD',city=originA};d.meaningQualification={value='keep'}
   local field,value=...;if field=='owner'then d.carrierTest.owner=value elseif field~='MATCH'then d.meaningOverride[field]=value end
   faultGroup='Dialogue';lose();assert(status()=='PARTIAL_HELD'and d.carrierTest and d.meaningOverride and d.meaningQualification)
   faultGroup=nil;s.ExitConfirmed();assert(status()=='WITHDRAWN')
   if field=='MATCH'then assert(d.carrierTest==nil and d.meaningOverride==nil and d.meaningQualification==nil)
   else assert(d.carrierTest and d.meaningOverride and d.meaningQualification)end
   """,field,value)
 def test_Dialogue_post_fault_retains_only_its_group_until_same_original_retry(self):
  v=production(prior_post=True);v.execute("""
  local d=shared.Dialogue;d.carrierTest=setmetatable({},{__index=function()error('POST_UNAVAILABLE')end})
  lose();assert(status()=='PARTIAL_HELD'and removeCalls==283);d.carrierTest=nil;s.ExitConfirmed();assert(status()=='WITHDRAWN'and removeCalls==283)
  """)
 def test_Dialogue_exit_is_independent_of_transport_startup(self):
  for is_late in (False,True):
   v=production(failure=None if is_late else 'Dialogue',late='Dialogue' if is_late else None)
   v.execute("""
   assert(shared.StartStatus.Dialogue.state=='FAILED')
   lose();assert(status()=='WITHDRAWN' and removeCalls==283 and plotWrites==2)
   assert(removeByGroup.Dialogue==12 and shared.LegacyCleanup.RegisterPostCleanup==nil)
   local reads=hasReads;s.ExitConfirmed();assert(hasReads==reads and removeCalls==283)
   """)
 def test_Dialogue_readback_still_gates_exit_after_a_new_city_id(self):
  v=production();v.execute("""
  local d=shared.Dialogue
  assert(d and shared.StartStatus.Dialogue.state=='OK')
  lose();assert(status()=='WITHDRAWN' and removeByGroup.Dialogue==12)
  ca.s.ref.owner=0;ca.s.ref.cityID=774;Events.CityTransfered.Fire(0,774,9)
  assert(T.record(ca).stage=='ACTIVE' and ca:GetID()~=originA)
  local id=definitions[byGroup.Dialogue.names[1]].Index
  ca.present[id]=true
  local has=P.HasBuilding
  P.HasBuilding=function(b,i)
   if b.city==ca and i==id and not ca.present[i]then return nil end
   return has(b,i)
  end
  T.loss(ca,9,901)
  assert(status()=='PARTIAL_HELD' and not ca.present[id] and cb.present[id])
  assert(removeByGroup.Dialogue==13 and removeCalls==284)
  P.HasBuilding=has;s.ExitConfirmed()
  assert(status()=='WITHDRAWN' and removeCalls==284 and cb.present[id] and ca.present[999999])
  """)
 def test_Dialogue_return_reset_is_still_registered_and_history_unchanged(self):
  v=production();v.execute("""
  local d=shared.Dialogue;d.samples={stale=true};d.paired={stale=true};d.seq={stale=true};d.last={stale=true};d.test={stale=true};local generation=d.generation
  lose();ca.s.ref.owner=0;ca.s.ref.cityID=originA;Events.CityTransfered.Fire(0,originA,9)
  assert(T.record(ca).stage=='ACTIVE'and d.generation==generation+1 and next(d.samples)==nil and next(d.paired)==nil and next(d.seq)==nil and next(d.last)==nil and next(d.test)==nil)
  """)
 def test_live_Withdraw_and_manual_entry_points_remain_callable(self):
  v=production()
  v.execute("assert(shared.CopyYields==nil and shared.StandardizationDiscount==nil and shared.CultureInspirationProbe==nil)")
  current_include=v.globals().include
  def load_archived(name):
   if name in RETIRED_INDUSTRIAL_STARTS:return v.execute(retired_source(name+'.lua',B514))
   if name=='CultureInspirationProbe':return v.execute(retired_source('CultureInspirationProbe.lua',B517))
   return current_include(name)
  v.globals().include=load_archived
  for name in SUPPORT:
   historical=retired_source('Gameplay.lua',B513 if name in RETIRED_INDUSTRIAL_STARTS else B517)
   v.execute(entry(name,historical))
  v.execute("assert(shared.GreatWorkAdjacency==nil)")
  original=production(gameplay=retired_source('Gameplay.lua',B518))
  original.execute("assert(type(shared.GreatWorkAdjacency.Withdraw)=='function'and type(shared.CommerceConvergence.Withdraw)=='function'and type(shared.Lv4Percent.WithdrawCulture)=='function')")
  v.execute("assert(shared.Lv4Percent==nil and shared.StartStatus.Lv4Percent==nil)")
  v.execute("assert(shared.CommerceConvergence==nil and type(shared.CommerceLegacyCleanup.Withdraw)=='function')")
  v.execute("assert(type(shared.CopyYields.Withdraw)=='function'and type(shared.StandardizationDiscount.Withdraw)=='function'and type(shared.CultureInspirationProbe.Withdraw)=='function'and type(shared.Lv3Effects.WithdrawCulture)=='function'and type(shared.Dialogue.Init)=='function')")
  v.execute("assert(shared.PurchaseProbe==nil and shared.GreatWorkProbe==nil and type(shared.GreatWorkLoadCleanup.Clean)=='function')")
  path=ROOT/'Mod/Gameplay.lua';before=retired_source('Gameplay.lua',B511);read=Path.read_text
  with patch.object(Path,'read_text',lambda p,*a,**kw:before if p==path else read(p,*a,**kw)):
   old=production()
  old.execute("assert(type(shared.GreatWorkProbe.Run)=='function'and type(shared.PurchaseProbe.Run)=='function')")
 def test_real_composition_late_module_failure_keeps_registered_runner_guarded(self):
  v=production(late='Lv3Support');v.execute("lose();assert(status()=='PARTIAL_HELD');for i=1,5 do s.ExitConfirmed()end;assert(status()=='PARTIAL_HELD'and removeByGroup.Lv3Support==nil and removeCalls==271)")


class FrozenBefore(unittest.TestCase):
 def test_original_strict_pre_owner_start_sequence_on_B339(self):
  from test_refactor_s3 import Composition
  with old_gameplay_assertion():Composition('test_start_order_matches_original_production_sequence').test_start_order_matches_original_production_sequence()
 def test_original_no_production_owner_assertion_on_B339(self):
  from test_refactor_s8c4 import ActualCurrentOwners
  ActualCurrentOwners.setUpClass()
  try:
   with old_gameplay_assertion():ActualCurrentOwners('test_actual_production_Withdraw_and_fixture_hold_duties_are_preserved').test_actual_production_Withdraw_and_fixture_hold_duties_are_preserved()
  finally:ActualCurrentOwners.tearDownClass()


def load_tests(loader,standard,pattern):
 # Keep inherited assertions exact. Only the two expressly superseded source-wiring
 # assertions execute against the precise pre-cutover source, above.
 selection=json.loads((ROOT/'DevelopmentTests/refactor_selection.json').read_text())
 source=selection['stages']['S8c5b']
 def flatten(suite):
  for test in suite:
   if isinstance(test,unittest.TestSuite):yield from flatten(test)
   else:yield test
 inherited=unittest.TestSuite()
 for name in source:
  for test in flatten(loader.loadTestsFromName(name)):
   if test.id()not in OLD_ASSERTIONS:inherited.addTest(test)
 return unittest.TestSuite([standard,inherited])

if __name__=='__main__':unittest.main()
