"""6B.2a. Culture readers, reports and actual projections with simulated engine objects."""
import unittest

from refactor_harness import legacy_source_observation
from test_current_cold_effects import projections
import test_refactor_s5d4c5 as collection
from test_refactor_s5d4c6 import fixture as tourism
from test_trusted_levels import runtime as foundation


class CultureEligibility(unittest.TestCase):
    def test_unavailable_report_stops_before_the_model(self):
        with projections(collection.CultureProjection) as case:
            case.fixture(real=True).execute("""
            sample(1,1,1);pp()
            local model=SPCCultureAestheticModel
            local plan=model.Plan
            local calls=0
            model.Plan=function(...)calls=calls+1;return plan(...)end
            for _,level in ipairs({4,2})do
             a.active=level
             assert(shared.CultureAesthetic.AcceptFact({player=0,city=1}))
             local applied=total(a)
             assert((applied>0)==(level==4))
             local before=writes
             local seq=shared.ErrorLog and shared.ErrorLog.seq
             a.factsUnknown=true
             calls=0
             for _,action in ipairs({'CULTURE_AESTHETIC_READ','CULTURE_AESTHETIC_DETAIL'})do
              local token=action..level
              meaningRequest(0,{Action=action,CityID=1,Token=token})
              assert(shared.LastToken==token and shared.Snapshot:find('AE_FACT_UNKNOWN',1,true))
              assert(shared.Snapshot:find('当前事实待复核',1,true))
              assert(not shared.Snapshot:find('ACTIVE nil',1,true))
             end
             assert(calls==0,'UNAVAILABLE_REPORT_REACHED_MODEL')
             assert((shared.ErrorLog and shared.ErrorLog.seq)==seq)
             assert(total(a)==applied and writes==before and not shared.CultureAesthetic.errors['0:1'])
             a.factsUnknown=false
             meaningRequest(0,{Action='CULTURE_AESTHETIC_READ',CityID=1,Token='read'..level})
             assert(calls>0 and shared.Snapshot:find('ACTIVE '..level,1,true) and writes==before)
            end
            """)

    def test_same_turn_capacity_changes_read_only_eligible_inputs(self):
        with projections(collection.CultureProjection) as case:
            case.fixture(real=True).execute("""
            sample(1,1,1);pp();pp()
            local gw,dc=shared.GreatWorkFacts,shared.DistrictCompleteness
            local read,summary,depth=shared.EffectiveFacts.Read,gw.Summary,dc.ReadFacts
            local reads,works,depths
            shared.EffectiveFacts.Read=function(pid,c)
             assert(c==a,'UNRELATED_CITY_READ');reads=reads+1;return read(pid,c)
            end
            gw.Summary=function(...)works=works+1;return summary(...)end
            dc.ReadFacts=function(...)depths=depths+1;return depth(...)end
            local function values(c)return total(c),finalAmount(c,'SCIENCE'),inspiration(c)end
            local ae,me,ins=values(b)
            assert(ae>0 and me>0 and ins>0)
            for _,level in ipairs({4,3,2,0,4,4,0,4})do
             reads,works,depths=0,0,0
             local prior=total(a)
             a.active=level;shared.NativeFacts.Capacity(0,{1})
             assert(total(a)==prior)
             pp()
             local tourism,science,percent=values(a)
             assert(tourism==(level>=3 and ae or 0))
             assert(science==(level==4 and me or 0) and percent==(level==4 and ins or 0))
             assert(total(b)==ae and finalAmount(b,'SCIENCE')==me and inspiration(b)==ins)
             for _,name in ipairs({'CultureAesthetic','CultureMeaning','CultureInspiration'})do
              assert(not shared.FactChanges.errors['Binding_'..name] and not shared[name].errors['0:1'])
             end
             local w=writes
             for i=1,8 do pp()end
             assert(writes==w and reads==3)
             assert(works==(level==4 and 3 or level==3 and 1 or 0))
             assert(depths==(level==4 and 2 or level==3 and 1 or 0))
            end
            """)

    def test_tourism_reads_history_only_for_eligible_cities(self):
        tourism().execute("""
        local read=store.ExpeditionInsights
        local calls=0
        store.ExpeditionInsights=function(...)calls=calls+1;return read(...)end
        local scope={player=0,city=1}
        local saved=history()
        for _,level in ipairs({4,3,0,4,4,3,4})do
         a.active=level;calls=0
         assert(d.AcceptFact(scope))
         assert((a.present[1]==true)==(level==4) and b.present[1])
         assert(calls==(level==4 and 1 or 0) and history()==saved)
        end
        a.unknown=true;calls=0
        local w=creates+removes
        assert(not d.AcceptFact(scope))
        assert(d.Describe(0,a):find('LOC_SPC_INSIGHT_TOURISM_UNKNOWN',1,true))
        assert(calls==0 and a.present[1] and history()==saved and creates+removes==w)
        """)

    def test_culture_iv_requires_committed_investment(self):
        # Observe the actual Store transitions without assuming a player action between them.
        with legacy_source_observation():
            foundation().execute("""
            include('DistrictCompleteness')
            include('CurrentSpecializationFacts')
            include('CultureAestheticModel')
            include('CultureMeaningModel')
            include('CultureInspirationModel')
            include('CultureInsightsTourism')
            T.complete(c,'DISTRICT_THEATER')
            pool.Set(0,{[c:GetID()]=4});turn(4)
            T.invest(c,8800);T.invest(c,8801)
            local store=shared.CityProgressionStore
            local write=store.WriteInvestment
            local stages={}
            store.WriteInvestment=function(pid,city,old,value)
             local result=write(pid,city,old,value)
             local stage=value.pending and value.pending.stage or 'COMMITTED'
             stages[#stages+1]=stage
             local committed=stage=='COMMITTED'
             local f=SPCCurrentSpecializationFacts.Read(P,shared,pid,city)
             assert(f.validity=='VERIFIED' and f.identity=='CULTURE' and f.active==(committed and 4 or 3))
             local w={hasConfirmed=true,availability='KNOWN',count=1,eraCount=1,modifierExcludedCount=0,unknownCategoryCount=0}
             assert(SPCCultureAestheticModel.Plan(f,w).status=='NEEDS_BUILDINGS')
             assert(SPCCultureMeaningModel.Plan(f,w).status==(committed and 'NEEDS_DEPTH' or 'INACTIVE'))
             assert(SPCCultureInspirationModel.Plan(f,w).percent==(committed and 3 or 0))
             local records={{civ='OTHER',category='PEOPLE'}}
             assert(SPCCultureInsightsTourism.Plan(f,records,'OWN')==(committed and 1 or 0))
             return result
            end
            T.invest(c,8802)
            assert(table.concat(stages,',')=='INTENT,CONSUMED_CONFIRMED,COMMITTED')
            """)
