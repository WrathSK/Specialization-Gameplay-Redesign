"""6E. Store restore, InvestmentAction recovery and EffectiveFacts. Injected records."""
import unittest

from refactor_harness import legacy_source_observation
from test_trusted_levels import runtime


def restore(fragment):
    with legacy_source_observation():
        vm = runtime()
        vm.execute("""
        T.complete(c,'DISTRICT_COMMERCIAL_HUB')
        pool.Set(0,{[c:GetID()]=4});turn(4)
        T.invest(c,8800)
        store=shared.CityProgressionStore
        key=T.key(c)
        ledger=store.Investment(0,c)
        token=ledger.anchor.token
        r=T.record(c)
        function reload()
         T.propsSet(key,r)
         T.reload()
         store=shared.CityProgressionStore
        end

        function pending(stage)
         return {stage=stage or 'INTENT',unitID=9901,cityUID=token,owner=0,
          expectedRevision=ledger.revision,receipt=token..':R2:REQUEST',unitUID=token..':U9901'}
        end
        """ + fragment + """
        local before=T.encode(r)
        reload()
        unchanged=before==T.encode(T.record(c))
        """)
    return vm


class InvestmentRead(unittest.TestCase):
    def test_invalid_pending_never_escapes_the_store(self):
        for invalid in ("p.stage='OTHER'", "p.owner=1", "p.cityUID='OTHER'", "p.receipt=''",
                        "p.unitUID=''", "p.unitID=0.5", "p.expectedRevision=1",
                        "p.receipt=next(ledger.investments)",
                        "p.unitUID=select(2,next(ledger.investments))", "p=false"):
            with self.subTest(invalid=invalid):
                restore("local p=pending();"+invalid+";r.investment.pending=p").execute("""
                assert(unchanged and store.Base(0,c).token==token)
                for _,read in ipairs({store.Investment,shared.EffectiveFacts.Read})do
                 local ok,why=pcall(read,0,c)
                 assert(not ok and tostring(why):find('INVESTMENT_PENDING_INVALID'))
                end
                for _,e in ipairs(shared.ErrorLog.entries)do
                 if e.label=='Investment:Load:0:'..c:GetID() then
                  assert(e.text:find('INVESTMENT_PENDING_INVALID'));return
                 end
                end
                error('missing recovery cause')
                """)

    def test_ordinary_receipt_damage_remains_a_store_error(self):
        for invalid in ("x.revision=1", "x.anchor.token='OTHER'", "x.anchor.cityID=98",
                        "x.investments['']='U'", "x.investments.a=select(2,next(x.investments))",
                        "x.investments.a='1';x.investments.b='2';x.investments.c='3';x.revision=5"):
            with self.subTest(invalid=invalid):
                restore("local x=r.investment;"+invalid).execute("""
                assert(unchanged)
                for _,read in ipairs({store.Base,store.Investment,shared.EffectiveFacts.Read})do
                 local ok,why=pcall(read,0,c)
                 assert(not ok and tostring(why):find('PROGRESSION_HELD'))
                end
                """)

    def test_intent_is_evidence_without_a_debit(self):
        restore("r.investment.pending=pending()").execute("""
        local f=shared.EffectiveFacts.Read(0,c)
        assert(unchanged and f.potential==2 and f.investmentCount==1 and f.investmentPending)
        local l=store.Investment(0,c)
        assert(l.pending.stage=='INTENT' and l.revision==2)
        l.pending.stage='CONSUMED_CONFIRMED'
        assert(store.Investment(0,c).pending.stage=='INTENT')
        """)

    def test_confirmed_consumption_commits_exactly_once(self):
        restore("r.investment.pending=pending('CONSUMED_CONFIRMED')").execute("""
        local op=r.investment.pending
        local function check()
         local l=store.Investment(0,c)
         local f=shared.EffectiveFacts.Read(0,c)
         assert(not l.pending and l.revision==3 and l.investments[op.receipt]==op.unitUID)
         assert(f.potential==3 and f.investmentCount==2 and not f.investmentPending)
        end
        assert(not unchanged);check()
        local saved=T.encode(T.record(c))
        T.reload();store=shared.CityProgressionStore
        check();assert(T.encode(T.record(c))==saved)
        """)

    def test_mismatched_live_observations_cannot_be_joined(self):
        restore("").execute("""
        local read=store.Investment
        store.Investment=function(pid,city)
         local inv=read(pid,city)
         inv.anchor.token='DIFFERENT_REFERENCE'
         return inv
        end
        local ok,why=pcall(shared.EffectiveFacts.Read,0,c)
        assert(not ok and tostring(why):find('INVESTMENT_ANCHOR_CHANGED'))
        """)
