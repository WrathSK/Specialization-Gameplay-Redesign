"""PU04 confirmed anchor negatives with real fact guards and effect writers; native doubles only."""
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
import os,subprocess,unittest
from unittest.mock import patch
from refactor_harness import ROOT,Context,legacy_source_observation,measure
BASE='a9a0b4371d8f41a128cbf8506a10254c71af4366'
FILES=('CurrentSpecializationFacts','SpecialistSupport','ResearchInfrastructure','ResearchApply','ResearchChair','ResearchCross')
@contextmanager
def profile():
    if os.environ.get('SPC_PU04_BASELINE')!=BASE:yield;return
    old={ROOT/'Mod'/(n+'.lua'):subprocess.check_output(['git','show',BASE+':Mod/'+n+'.lua'],cwd=ROOT).decode()for n in FILES};read=Path.read_text
    with patch.object(Path,'read_text',lambda p,*a,**kw:old[p]if p in old else read(p,*a,**kw)):yield

def research():
    from test_refactor_s6b import real_writers
    with profile(),legacy_source_observation():
        l=real_writers();l.globals().include('SpecialistSupport')
        l.execute("""
        P.Families={DISTRICT_CAMPUS='RESEARCH',DISTRICT_SEOWON='RESEARCH'};P.Family=function(t)return P.Families[t]end
        industrial=addDistrict(c,30,'DISTRICT_INDUSTRIAL_ZONE');setBuildings(industrial,{'BUILDING_IZ_WATER_MILL','BUILDING_WORKSHOP'})
        svc.MarkDirty(0,1);audits()
        function applyValue()local n=0;for bit=0,4 do if c.carriers[GameInfo.Buildings['BUILDING_SPC_RESEARCH_APPLY_PRODUCTION_'..bit].Index]then n=n+2^bit end end;return n end
        function value(name)if name=='ResearchInfrastructure'then return coeff(c)elseif name=='ResearchChair'then return cc('BUILDING_LIBRARY')else return applyValue()end end
        function run(name)shared[name].Audit({player=0,city=1})end
        function change()svc.MarkDirty(0,1);shared.FactChanges.InvalidateCommitted(0,1,{'D'})end
        assert(value('ResearchInfrastructure')==7 and value('ResearchChair')==1 and value('ResearchApply')>0)
        """);return l

def cross():
    from test_refactor_s5d4c1 import actual_cross
    with profile(),legacy_source_observation():
        l=actual_cross();l.globals().include('SpecialistSupport')
        l.execute("""
        local base=shared.EffectiveFacts.Read
        P.Families={DISTRICT_CAMPUS='RESEARCH'};P.Family=function(t)return P.Families[t]end
        shared.CityFlowProbe={SupportFacts=function(pid,c)
         local f=clone(base(pid,c));f.owner=pid;f.cityID=c:GetID();f.token=c.token;f.potential=1;return f
        end}
        shared.CityProgressionStore=(function(t)t.ReferenceToken=t.ReferenceToken or function(c)return c.GetProperty and c:GetProperty([[SPC_DEV_BINDING_B013_TOKEN]])or nil end;t.ExitCompleted=t.ExitCompleted or function()return true end;return t end){Owns=function()return true end,Base=function(pid,c)return shared.CityFlowProbe.SupportFacts(pid,c)end,Investment=function(pid,c)return c:GetProperty('SPC_DEV_INVESTMENT_LEDGER_V1')end,FactStamp=function(pid,c)return c.token..':'..tostring(facts[c.id].active)end}
        shared.ManagementCapacity={Effective=function(pid,c)assert(facts[c.id].active~=nil,'CAPACITY_LEDGER_INVALID');return facts[c.id].active end}
        for _,c in pairs(cities)do local get=c.GetProperty;c.GetProperty=function(self,key)
         if key~='SPC_DEV_INVESTMENT_LEDGER_V1'then return get(self,key)end
         local f=shared.CityFlowProbe.SupportFacts(c.owner,c)
         return {schema=1,revision=4,anchor={owner=c.owner,cityID=c.id,token=c.token,first=f.first,specialization=f.specialization},investments={a='a',b='b',c='c'}}
        end end
        """)
        if not l.eval('shared.FactChanges'):l.globals().include('FactChanges');l.execute('SPCFactChanges.New(shared)')  # B549: EffectiveFacts starts after FactChanges
        l.globals().include('EffectiveFacts');l.execute("SPCEffectiveFacts.Start(P,shared);f=shared.EffectiveFacts;d.Audit({player=0,city=1});assert(d.plans[0][1] and not d.errors[0][1]);function value()local n=0;for bit=0,15 do if cities[1].built['BUILDING_SPC_RESEARCH_CROSS_POS_'..bit]then n=n+2^bit end end;return n end;assert(value()>0)")
        return l

# B566: retired — ConfirmedNegatives (infrastructure/apply/chair/cross withdrawals, incomplete/missing/mismatch, unknown D/workers): the UNKNOWN_GOVERNOR confirmed-anchor-negative override; an unknown capacity now fails the whole fact read (held), so ACTIVE-only unknown no longer exists

class UnknownAndRecovery(unittest.TestCase):
    def test_intact_or_unreadable_anchor_preserves_old_effects(self):
        for state in ('do end','d.IsPillaged=function()error(\"ANCHOR_READ_FAILED\")end','d.IsComplete=function()return nil end'):
            with self.subTest(state=state):
                l=research();l.execute("c.active=nil;"+state+";change();local w=writes;for _,name in ipairs({'ResearchInfrastructure','ResearchApply','ResearchChair'})do local old=value(name);run(name);assert(value(name)==old and shared[name].errors[0][1])end;assert(writes==w)")
    # B566: retired — explicit recovery withdrawal under UNKNOWN_GOVERNOR; status no longer produced
    # B566: retired — repair waits for a reliable governor level; the gate no longer exists
    def test_unknown_identity_or_ledger_stays_held_without_anchor_guess(self):
        for fault in ('c.factsError=true','c.GetProperty=function()error(\"LEDGER_UNAVAILABLE\")end'):
            with self.subTest(fault=fault):
                l=research();l.execute("c.active=nil;d.pillaged=true;"+fault+";change();local w=writes;for _,name in ipairs({'ResearchInfrastructure','ResearchApply','ResearchChair'})do local old=value(name);run(name);assert(value(name)==old and shared[name].errors[0][1])end;assert(writes==w)")
    def test_mutation_during_negative_read_cannot_commit_stale_withdrawal(self):
        l=research();l.execute("c.active=nil;d.pillaged=true;local get=d.IsPillaged;d.IsPillaged=function()f.Invalidate();return get()end;change();local w=writes;for _,name in ipairs({'ResearchInfrastructure','ResearchApply','ResearchChair'})do local old=value(name);run(name);assert(value(name)==old and shared[name].errors[0][1])end;assert(writes==w)")
    def test_guard_rejects_stale_foundation_reference_before_negative_sampling(self):
        l=research();l.execute("c.active=nil;d.pillaged=true;local source=shared.CityFlowProbe.SupportFacts;shared.CityFlowProbe.SupportFacts=function(pid,city)local v=source(pid,city);v.token=nil;return v end;change();local w=writes;for _,name in ipairs({'ResearchInfrastructure','ResearchApply','ResearchChair'})do run(name);assert(shared[name].errors[0][1])end;assert(writes==w)")

class WorkAndCompatibility(unittest.TestCase):
    def test_fourth_projection_reader_is_forwarded_and_expires(self):
        l=research();l.execute("f.WithPhase('FACADE',function()SPCCurrentSpecializationFacts.Inspect(P,shared,0,c,function(v,w,a)assert(type(a)=='function','ANCHOR_READER_WAS_DROPPED');saved=a end)end);assert(not pcall(saved,{districtID=11,type='DISTRICT_CAMPUS'},function()return {present=false}end))")
    # B566: retired — fresh anchor samples for an UNKNOWN_GOVERNOR base; an unknown capacity now fails the read before any anchor sample
    def test_known_active_path_does_no_new_negative_sampler_work(self):
        l=research();l.execute("local sample=SPCSpecialistSupport.ReadAnchor;local n=0;if sample then SPCSpecialistSupport.ReadAnchor=function(...)n=n+1;return sample(...)end end;for active=1,4 do c.active=active;change();for _,name in ipairs({'ResearchInfrastructure','ResearchApply','ResearchChair'})do run(name);assert(not shared[name].errors[0][1])end end;assert(n==0)")
    def test_one_city_withdrawal_preserves_sibling_and_idle_is_quiet(self):
        # B566: withdrawal now through the known-capacity path (ACTIVE-only unknown no longer exists).
        l=research();l.execute("local sibling=cc('BUILDING_LIBRARY',cities[2]);d.pillaged=true;change();chair.Audit({player=0,city=1});assert(cc('BUILDING_LIBRARY')==0 and cc('BUILDING_LIBRARY',cities[2])==sibling);local w,rd=writes,reads;for j=1,1000 do fire('GameCoreEventPublishComplete')end;assert(writes==w and reads==rd)")
    # B566: retired — UNKNOWN_GOVERNOR negative override under restricted libraries; status no longer produced

# B566: retired — ActualAuthority (AnchorUnavailable with a P.GovernorGate UNKNOWN stub): GovernorGate deleted; AnchorUnavailable only applies to UNKNOWN_GOVERNOR facts

class KnownMatrix(unittest.TestCase):
    def test_existing_eight_known_level_and_worker_outputs_are_unchanged(self):
        # B557 D0072: Infrastructure 4+D (D3) and Guidance Tier 1 on the Library at any ACTIVE level.
        # B556 D0069: Applied Research K=1 turns the D3 Production share from floor(1.5)=1 into 3.
        l=research();l.execute("for active=1,4 do for _,workers in ipairs({0,3})do c.active=active;d.workers=workers;change();audits();assert(coeff(c)==(active==4 and workers>0 and 7 or 0));assert(cc('BUILDING_LIBRARY')==1);assert(applyValue()==(active>=3 and 3 or 0))end end")

if __name__=='__main__':unittest.main()
