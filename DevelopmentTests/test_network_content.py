"""Network content comparison at the actual bridge, price and effect owners.

Only the route, city, ledger and native building inputs are simulated here.
Exceptions and missing exports are contract tests, not native timing claims.
"""
import unittest

from test_network_research_receipts import CULTURE, INDUSTRY, session
from test_template_acquisition import industry


SOURCES = (('CULTURE', CULTURE), ('INDUSTRY', INDUSTRY))
COMPARE = """
local kind=...
local culture=kind=='CULTURE'
local src=culture and 4 or 5
local topic=culture and 'INSIGHTS' or 'ENGINEERING'
local service=culture and cn or std
local function plan()return net.ReceptionPlan(0,cities[3])end
local function signal()
 historyFact(src,topic);fixturePublication()
end
local function revision()return net.Input(0).inputVersion end
local function logged(cause)
 for _,e in ipairs(shared.ErrorLog and shared.ErrorLog.entries or {})do
  if e.label=='NetworkInput:Content:0:'..kind..':'..src and e.text:find(cause,1,true)then return e.count end
 end
end
local districts=knowledge[5].districts
local function waiting(value)
 if culture then cities[src].historyUnknown=value
 elseif value then knowledge[src].districts=nil
 else knowledge[src].districts=districts end
end
local function effect()return culture and amount(cities[3]) or stdValue(3)end
click(3,true)
assert(current(3,kind) and plan().adds[kind] and not view(3).pending)
local old=effect()
local function held()
 local q=plan()
 assert(q.pending[kind] and q.adds[kind]==nil and view(3).pending)
 assert(current(3,kind) and effect()==old)
 assert(not pcall(net.CurrentCapitalSources,0,cities[3],kind))
end
local function failedSwitch()
 local read=service.NetworkPayload
 service.NetworkPayload=function(pid,c)
  if c:GetID()==src then error('INJECTED_SWITCH_PRICE',0)end
  return read(pid,c)
 end
 signal();held()
 assert(fc.retained==1)
 click(3,false);click(3,true)
 assert(view(3).pending and not current(3,kind) and rc.errors[0][3])
 assert(fc.retained==2 and fc.retryReady==0)
 service.NetworkPayload=read
end
"""


class ContentComparison(unittest.TestCase):
    def test_declared_wait_and_authoritative_empty_have_distinct_outcomes(self):
        for kind, setup in SOURCES:
            with self.subTest(kind=kind):
                session(setup).execute(COMPARE + """
                waiting(true)
                local values,reason=service.NetworkPayload(0,cities[src])
                assert(not values and reason)
                signal();held()
                assert(not logged('') and not rc.errors[0][3] and fc.retained==0)
                waiting(false)
                if culture then history[src]={} else knowledge[src].learned={}end
                local empty,why=service.NetworkPayload(0,cities[src])
                assert(next(empty)==nil and not why)
                signal()
                assert(not view(3).pending and not current(3,kind) and plan().adds[kind]==false)
                assert(not logged('') and not rc.errors[0][3])
                """, kind)

    def test_failure_is_distinct_from_wait_even_when_both_lack_a_price(self):
        for kind, setup in SOURCES:
            with self.subTest(kind=kind):
                session(setup).execute(COMPARE + """
                waiting(true);signal();held()
                local before=revision()
                local read=service.NetworkPayload
                local calls=0
                local cause='INJECTED_CONTENT_DEFECT'
                service.NetworkPayload=function(pid,c)
                 if c:GetID()==src then calls=calls+1;error(cause,0)end
                 return read(pid,c)
                end
                waiting(false);signal();held()
                assert(logged(cause)==1,'COMPARISON_CAUSE_DROPPED')
                assert(revision()==before+1 and rc.errors[0][3] and fc.errors.Binding_NetworkReception)
                assert(not fc.errors.Binding_ResearchChair and not fc.errors.Binding_ResearchExchange)
                local n,reads=created+removed,calls
                for i=1,10 do fixturePublication()end
                assert(calls==reads and created+removed==n and fc.retryReady==0)
                signal();held()
                assert(revision()==before+1 and created+removed==n and logged(cause)==2)
                service.NetworkPayload=read
                waiting(true);signal();held()
                assert(revision()==before+2 and not rc.errors[0][3] and not fc.errors.Binding_NetworkReception)
                waiting(false);signal()
                assert(revision()==before+3 and not view(3).pending and current(3,kind) and effect()==old)
                assert(created+removed==n and not rc.busy and fc.retained==0)
                """, kind)

    def test_missing_culture_export_never_uses_industry(self):
        session(CULTURE).execute(COMPARE + """
        local industry=std.NetworkPayload
        local wrong=0
        std.NetworkPayload=function(...)wrong=wrong+1;return industry(...)end
        shared.CultureNetwork=nil
        net.ContentChanged(0,{[src]=true})
        assert(wrong==0,'CROSS_DOMAIN_CONTENT_READ')
        assert(logged('CultureNetwork') and plan().pending.CULTURE)
        shared.CultureNetwork=cn
        fixturePublication();signal()
        assert(not view(3).pending and current(3,kind) and effect()==old and fc.retained==0)
        """, 'CULTURE')

    def test_source_fault_preserves_original_cause_and_other_prices(self):
        session(INDUSTRY).execute(COMPARE + """
        local read=shared.Standardization.ReadKnowledge
        local cause='STD_READ_FAILED with original detail'
        shared.Standardization.ReadKnowledge=function(pid,c)
         if c:GetID()==src then error(cause,0)end
         return read(pid,c)
        end
        signal();held()
        assert(logged(cause),'INDUSTRY_CAUSE_SHORTENED')
        assert(current(3,'RESEARCH') and not rc.busy)
        click(3,false)
        assert(not current(3,kind) and not current(3,'RESEARCH') and not view(3).enabled)
        click(3,true)
        assert(current(3,'RESEARCH') and not current(3,kind) and view(3).pending)
        assert(rc.errors[0][3] and not pcall(net.CurrentCapitalSources,0,cities[3],kind))
        shared.Standardization.ReadKnowledge=read
        signal()
        assert(current(3,kind) and not view(3).pending and not rc.errors[0][3] and fc.retained==0)
        """, 'INDUSTRY')

    def test_identical_route_proof_after_a_city_content_failure(self):
        for kind, setup in SOURCES:
            with self.subTest(kind=kind):
                session(setup).execute(COMPARE + """
                local read=service.NetworkPayload
                service.NetworkPayload=function(pid,c)
                 if c:GetID()==src then error('INJECTED_ONCE',0)end
                 return read(pid,c)
                end
                signal();held()
                assert(logged('INJECTED_ONCE') and rc.errors[0][3])
                service.NetworkPayload=read
                local n=created+removed
                confirm()
                assert(not view(3).pending and current(3,kind) and effect()==old)
                assert(not rc.errors[0][3] and created+removed==n)
                assert(fc.retained==0 and not fc.errors.Binding_NetworkReception,'STALE_COST_RECEIPT')
                """, kind)

    def test_repricing_covers_only_a_visited_current_switch(self):
        for kind, setup in SOURCES:
            for publication in ('signal()', 'confirm()'):
                with self.subTest(kind=kind, publication=publication):
                    session(setup).execute(COMPARE + """
                    failedSwitch()
                    local writes=propertyWrites
                    """ + publication + """
                    assert(current(3,kind) and effect()==old and not view(3).pending)
                    assert(not rc.errors[0][3] and not fc.errors.Binding_NetworkReception)
                    assert(fc.retained==0 and fc.retryReady==0 and propertyWrites==writes)
                    """, kind)

    def test_replacement_unvisited_or_stale_proof_cannot_clear_a_switch(self):
        for case, action in (
            ('replacement', "cities[3].token='REPLACEMENT';confirm()"),
            ('unvisited', 'rc.AcceptFact=function()return true end;signal()'),
            ('stale', """
                local accept=rc.AcceptFact
                rc.AcceptFact=function(scope)
                 local ok=accept(scope)
                 assert(ok)
                 fc.InvalidateCommitted(0,1,{'ACTIVE'})
                 return ok
                end
                publishRoutes()
            """),
        ):
            with self.subTest(case=case):
                session(CULTURE).execute(COMPARE + """
                failedSwitch()
                """ + action + """
                assert(fc.retained==1 and fc.retainedScopes==1 and fc.retryReady==0)
                assert(fc.errors.Binding_NetworkReception)
                """, 'CULTURE')

    def test_template_reconciliation_is_the_declared_knowledge_wait(self):
        industry().execute("""
        local store=shared.CityProgressionStore
        local read=store.ReadTemplates
        assert(std.ReadKnowledge(0,a).learned.BUILDING_A)
        store.ReadTemplates=function(c)local value=read(c);return value,true end
        local value,reason=std.ReadKnowledge(0,a)
        assert(not value and reason=='STD_RECONCILIATION_PENDING')
        store.ReadTemplates=function()error('INJECTED_TEMPLATE_ERROR',0)end
        local ok,err=pcall(std.ReadKnowledge,0,a)
        assert(not ok and err=='INJECTED_TEMPLATE_ERROR')
        store.ReadTemplates=read
        assert(std.ReadKnowledge(0,a).learned.BUILDING_A)
        """)

    def test_confirmed_route_loss_withdraws_during_a_content_fault(self):
        for kind, setup in SOURCES:
            with self.subTest(kind=kind):
                session(setup).execute(COMPARE + """
                local read=service.NetworkPayload
                service.NetworkPayload=function(pid,c)
                 if c:GetID()==src then error('INJECTED_BEFORE_LOSS',0)end
                 return read(pid,c)
                end
                signal();held()
                assert(logged('INJECTED_BEFORE_LOSS') and rc.errors[0][3])
                lose(10)
                assert(not current(3,kind) and effect()==(culture and 1 or 12))
                assert(view(3).pending and fc.retryReady==0)
                service.NetworkPayload=read
                confirm()
                assert(not view(3).pending and not current(3,kind) and fc.retained==0)
                """, kind)

    def test_content_does_not_expand_research_coverage(self):
        session(INDUSTRY).execute(COMPARE + """
        local accept=chair.AcceptFact
        chair.AcceptFact=function()return false end
        click(3,false)
        chair.AcceptFact=accept
        assert(fc.retained==1 and fc.errors.Binding_ResearchChair)
        local rev=revision()
        waiting(true);signal()
        assert(revision()==rev+1 and fc.retained==1 and fc.errors.Binding_ResearchChair)
        waiting(false);dirty();confirm()
        assert(fc.retained==0 and not fc.errors.Binding_ResearchChair)
        """, 'INDUSTRY')

    def test_content_does_not_expand_culture_coverage(self):
        session(CULTURE).execute(COMPARE + """
        cn.busy=true
        click(3,false)
        cn.busy=false
        assert(fc.retained==1 and fc.errors.Binding_CultureNetwork)
        local rev=revision()
        waiting(true);signal()
        assert(revision()==rev+1 and fc.retained==1 and fc.errors.Binding_CultureNetwork)
        waiting(false);dirty();confirm()
        assert(fc.retained==0 and not fc.errors.Binding_CultureNetwork)
        """, 'CULTURE')
