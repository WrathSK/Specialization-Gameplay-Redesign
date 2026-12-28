"""6B.2b. Real Dialogue consumers on Lua 5.1. Injected faults test the contract only."""
import unittest
from unittest.mock import patch

from refactor_harness import TrackedLua51, legacy_source_observation
from test_current_cold_effects import projections
import test_dialogue_projects as projects
from test_fact_read_failures import CHECK
import test_refactor_s5d3 as dialogue
from test_runtime_isolation import full_game, joint
import test_shared_diagnostics as diagnostics
import test_store_write_boundaries as storage


class DialogueEffects(unittest.TestCase):
    def test_failed_delivery_keeps_both_causes_after_recovery(self):
        with projections(dialogue.Dialogue) as case:
            case.fixture().execute(CHECK + """
            local fc,store=shared.FactChanges,shared.CityProgressionStore
            local accept,read,history=effects.AcceptFact,shared.EffectiveFacts.Read,store.DialogueState
            local calls=0
            -- Fault only this consumer during actual scoped delivery.
            effects.AcceptFact=function(scope)
             calls=calls+1
             shared.EffectiveFacts.Read=function()error('INJECT_LEVEL_CAUSE',0)end
             store.DialogueState=function()error('INJECT_HISTORY_CAUSE',0)end
             local ok=accept(scope)
             shared.EffectiveFacts.Read=read;store.DialogueState=history
             return ok
            end
            local function notice()shared.NativeFacts.Capacity(0,{1});publish()end
            notice()
            assert(fc.errors.Binding_DialogueEffects and effects.errors['0:1']:find('DIALOGUE_HISTORY_UNAVAILABLE'))
            assert(total(a)==0 and a.history.total==5 and total(b)==10 and not effects.errors['0:2'])
            local before=writes
            for i=1,8 do publish()end
            assert(calls==1 and writes==before)
            effects.AcceptFact=accept;notice()
            assert(total(a)==5 and total(b)==10 and a.history.total==5)
            assert(not effects.errors['0:1'] and not fc.errors.Binding_DialogueEffects)
            local first=evidence(shared,'DialogueEffects:Facts:0:1','INJECT_LEVEL_CAUSE')
            local second=evidence(shared,'DialogueEffects:History:0:1','INJECT_HISTORY_CAUSE')
            assert(first.seq<second.seq and first.count==1 and second.count==1)
            """)

    def test_capacity_failure_holds_only_matching_valid_history(self):
        with projections(dialogue.Dialogue) as case, legacy_source_observation():
            case.fixture().execute(CHECK + """
            include('EffectiveFacts');include('ManagementCapacity')
            -- Supply a Culture III foundation and drive the real capacity ledger reader.
            local s=shared.CityProgressionStore
            s.Owns=function(v)return v==a or v==b end
            s.FactStamp=function()return nil end
            s.Base=function(pid,c)
             return {owner=pid,cityID=c:GetID(),token=c.token,specialization='CULTURE',potential=1,
              first={districtID=c.ds[2].id,type='DISTRICT_THEATER'}}
            end
            s.Investment=function(pid,c)
             local f=s.Base(pid,c)
             return {schema=1,anchor={owner=pid,cityID=c:GetID(),token=c.token,specialization='CULTURE',
              first=f.first},revision=3,investments={X='U1',Y='U2'}}
            end
            local level=3
            local get=Game.GetProperty
            Game.GetProperty=function(self,k)
             if k~=SPCManagementCapacity.KEY..'0' then if get then return get(self,k)end;return end
             return {schema=1,turn=1,cities={['1']={cityID=1,allocated=3,effective=level,residual=0}}}
            end
            SPCManagementCapacity.Start(P,shared);SPCEffectiveFacts.Start(P,shared)
            local history=s.DialogueState
            local reads=0
            s.DialogueState=function(...)reads=reads+1;return history(...)end
            local function check(cap,accepted,value,expectedReads)
             level=cap;reads=0
             assert(effects.AcceptFact({player=0,city=1})==accepted)
             assert(total(a)==value and total(b)==10 and reads==expectedReads)
            end
            check(3,true,5,1)
            check(nil,false,5,1)
            a.history.total=55
            check(nil,false,0,1)
            assert(a.history.total==55)
            a.history.total=5
            check(3,true,5,1)
            check(2,true,0,0)
            check(3,true,5,1)
            a.token='REPLACEMENT_CITY'
            check(nil,false,0,0)
            check(3,true,5,1)
            assert(a.history.total==5 and not effects.errors['0:1'])
            evidence(shared,'DialogueEffects:Facts:0:1','CAPACITY_ENTRY_INVALID')
            evidence(shared,'DialogueEffects:ValidateHistory:0:1','DIALOGUE_HISTORY_TOTAL_MISMATCH')
            """)

    def test_gameplay_retains_cause_without_optional_observers(self):
        # The compact startup catalogue needs one era and one supported work.
        rows = dict(diagnostics.catalogue())
        rows['Eras'] = [dict(Index=0, EraType='ERA_ANCIENT')]
        rows['GreatWorks'] = [dict(Index=1, GreatWorkType='GREATWORK_ARTIFACT_1',
                                   GreatWorkObjectType='GREATWORKOBJECT_ARTIFACT', EraType='ERA_ANCIENT')]
        for mode in ('enabled', 'throw', 'silent_nil'):
            with self.subTest(mode=mode), patch.object(diagnostics, 'catalogue', return_value=rows):
                full_game(joint(mode), mode).execute(CHECK + """
                GameInfo.Eras.ERA_ANCIENT=GameInfo.Eras[0]
                GameInfo.GreatWorks.GREATWORK_ARTIFACT_1=GameInfo.GreatWorks[1]
                Events.LoadScreenClose.Fire();publish()
                local d=services.DialogueEffects
                assert(d.ready,d.startupError)
                local id=GameInfo.Buildings.BUILDING_SPC_DIALOGUE_TOTAL_5.Index
                local has=true
                local b={}
                function b:HasBuilding(x)return id==x and has end
                function b:IsPillaged()return false end
                function b:GetBuildingLocation()return 19 end
                function b:RemoveBuilding(x)assert(has and x==id);has=false end
                function b:CreateBuilding(x)assert(not has and x==id);has=true end
                local c={GetID=function()return 7 end,GetOwner=function()return 0 end,
                 GetX=function()return 7 end,GetY=function()return 2 end,GetProperty=function()return nil end,
                 GetBuildings=function()return b end,GetBuildQueue=function()return b end}
                Players[0]:GetCities().FindID=function(_,city)if city==7 then return c end end
                local state=SPCDialogueProjectModel.New()
                state.total=5;state.serial=1
                state.used.ERA_ANCIENT={id=1,start=1,completed=2,x=1,gain=5,forced=false}
                local fail,history
                services.EffectiveFacts.Read=function()
                 if fail then error('INJECT_DIALOGUE_READ',0)end
                 return {specialization='CULTURE',active=3,activeStatus='KNOWN',owner=0,cityID=7,token='CITY7'}
                end
                services.CityProgressionStore.DialogueState=function()
                 if history=='throw' then error('INJECT_HISTORY_READ',0)end
                 local v=SPCDialogueProjectModel.Copy(state)
                 if history=='invalid' then v.total=55 end
                 return {value=v,token='CITY7',reference={owner=0,cityID=7,x=7,y=2}}
                end
                services.GreatWorkFacts.Summary=function()
                 return {hasConfirmed=true,availability='KNOWN',reference=SPCNetworkInput.Reference(c),
                  modifierExcludedCount=0,unknownCategoryCount=0,count=1}
                end
                local function check(broken,source,applied)
                 fail=broken;history=source
                 assert(d.AcceptFact({player=0,city=7})==(not broken) and has==applied)
                end
                check(true,'good',true)
                assert(d.errors['0:7']:find('DIALOGUE_CURRENT_FACTS_UNKNOWN') and d.changes==0)
                local first=evidence(services,'DialogueEffects:Facts:0:7','INJECT_DIALOGUE_READ')
                assert(first.count==1)
                check(false,'good',true)
                check(true,'good',true)
                check(true,'throw',false)
                check(false,'good',true)
                check(true,'invalid',false)
                check(false,'good',true)
                local second=evidence(services,'DialogueEffects:History:0:7','INJECT_HISTORY_READ')
                local third=evidence(services,'DialogueEffects:ValidateHistory:0:7','DIALOGUE_HISTORY_TOTAL_MISMATCH')
                assert(first.seq<second.seq and second.seq<third.seq)
                assert(first.count==4 and second.count==1 and third.count==1)
                assert(state.total==5 and d.changes==4 and not d.errors['0:7'])
                """)


class DialogueProjects(unittest.TestCase):
    def test_failed_qualification_stops_before_access_and_keeps_round(self):
        with patch.object(storage, 'LuaRuntime', TrackedLua51), legacy_source_observation():
            vm = projects.game()
        vm.execute("""
        assert(_VERSION=='Lua 5.1')
        begin(c)
        local id=ledger(c).pending.id
        local has,era=P.HasBuilding,Game.GetEras
        local visits,eras=0,0
        Game.GetEras=function(...)eras=eras+1;return era(...)end
        P.HasBuilding=function()visits=visits+1;error('MARKER_READ_FAILED',0)end
        T.governor(nil);T.capacity(0);dp.Flush()
        assert(view(c).stage=='HELD' and ledger(c).pending and finishes==0)
        assert(visits==0 and eras==0,view(c).reason)
        assert(view(c).reason:find('CAPACITY_LEDGER_INVALID',1,true))
        P.HasBuilding=has;T.governor(4);T.capacity(0);dp.Flush()
        -- Capacity alone cannot confirm the production queue.
        assert(eras>0 and view(c).reasonCode=='DIALOGUE_RELATED_FACT_REQUIRED')
        Events.CityProductionChanged.Fire(0,c:GetID());dp.Flush()
        assert(view(c).stage=='ACTIVE' and ledger(c).pending.id==id)
        assert(ledger(c).total==0 and finishes==0)
        """)
