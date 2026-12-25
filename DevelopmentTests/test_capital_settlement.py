"""Three capital contracts across a fresh Lua 5.1 VM, on the B244 numeric fixture.

Actual investment model, service and Store. The Treasury uses doubles and
the Capital Property boundary simulates binary32. Native precision and
save-file behavior require separate game evidence.
"""
from copy import deepcopy
import struct
import unittest
from unittest.mock import patch

from refactor_harness import TrackedLua51, legacy_source_observation, measure
from test_b241_capital import runtime
from test_b244_capital_storage import FLOAT32, plain, lua_value
import test_store_write_boundaries as store


def settlement_vm(transfers):
    # The fixture normally instruments private Store data for other tests.
    # Here the observer only sees calls to the simulated Treasury.
    with (patch.object(store, 'LuaRuntime', TrackedLua51),
          patch.object(store, 'instrument_store', lambda source: source),
          legacy_source_observation()):
        vm = runtime()
        # Retain the B244 Property conversion. Lua 5.1 lacks string.pack.
        binary32 = "string.unpack('f',string.pack('f',v))"
        assert FLOAT32.count(binary32) == 1
        vm.globals().asFloat32 = lambda n: struct.unpack('=f', struct.pack('=f', n))[0]
        vm.execute(FLOAT32.replace(binary32, 'asFloat32(v)'))
        vm.globals().recordTransfer = lambda *entry: transfers.append(entry)
        vm.execute("""
          local treasury=Players[0].GetTreasury
          Players[0].GetTreasury=function(self)
           local t=treasury(self)
           local change=t.ChangeGoldBalance
           function t:ChangeGoldBalance(delta)
            local before=self:GetGoldBalance()
            change(self,delta)
            recordTransfer(before,delta,self:GetGoldBalance(),T.now())
           end
           return t
          end
        """)
    return vm


class CapitalSettlement(unittest.TestCase):
    def check_credits(self, locked, settled, schedule, credits, balance, due):
        self.assertEqual(len(credits), len(schedule))
        self.assertEqual(set(settled['contracts']), set(schedule))
        # Match by recorded pre-credit balance. Each of these three positive
        # transfers has a distinct predecessor. Replay in observed order.
        domains = {c['creditBefore']: domain for domain, c in settled['contracts'].items()}
        self.assertEqual(len(domains), len(schedule))
        expected = deepcopy(locked)
        for before, delta, after, turn in credits:
            self.assertEqual(turn, due)
            self.assertEqual(before, balance)
            self.assertIn(before, domains)
            domain = domains.pop(before)
            self.assertEqual(delta, schedule[domain], domain)
            balance += schedule[domain]
            self.assertEqual(after, balance, domain)
            expected['contracts'][domain].update(
                stage='SETTLED', settledTurn=due, creditBefore=before,
                creditAfter=balance, creditActualAfter=after, paid=after - before)
        self.assertFalse(domains)
        self.assertEqual(settled, expected)
        return balance

    def test_three_domains_settle_once_across_reload(self):
        debits, credits = [], []
        first = settlement_vm(debits)
        opening = first.globals().balance
        remaining = opening
        start = first.eval('T.now()')
        due = start + 10
        schedule = {}
        # Use each public quote before signing. The expected payout is the
        # locked field for that outcome, independent of the settlement code.
        cases = [('DISTRICT_CAMPUS', 'STABLE', 0, 'safe', 0),
                 ('DISTRICT_THEATER', 'VENTURE', .99, 'failure', 1),
                 ('DISTRICT_INDUSTRIAL_ZONE', 'VENTURE', 0, 'success', 2)]
        for index, (domain, mode, roll, field, draws) in enumerate(cases, 1):
            quote = plain(first.execute("""
              local id=...
              for _,row in ipairs(C.view().domains)do
               if row.id==id then assert(row.canSign);return row.quote end
              end
              error('missing domain '..id)
            """, domain))
            principal = remaining / 4
            self.assertEqual((quote['principal'], quote['due']), (principal, due))
            schedule[domain] = quote[field]
            contract = plain(first.execute("""
              local domain,mode,dice=...
              roll=dice
              assert(C.confirm(domain,mode,domain))
              return C.contract(domain)
            """, domain, mode, roll))
            self.assertEqual((len(debits), first.globals().moneyCalls, first.globals().rolls),
                             (index, index, draws))
            after = remaining - principal
            self.assertEqual(debits[-1], (remaining, -principal, after, start))
            self.assertEqual((contract['stage'], contract['domain'], contract['mode'], contract['won']),
                             ('ACTIVE', domain, mode, field != 'failure'))
            self.assertEqual((contract['principal'], contract['due'], contract[field]),
                             (principal, due, schedule[domain]))
            self.assertEqual((contract['balanceBefore'], contract['balanceAfter'],
                              contract['debitAfter'], contract['debited']),
                             (remaining, after, after, remaining - after))
            remaining = after

        locked = plain(first.eval('C.state()'))
        self.assertEqual(set(locked['contracts']), set(schedule))
        self.assertEqual(locked['protection']['0'], 0)
        self.assertEqual(locked['contracts']['DISTRICT_INDUSTRIAL_ZONE']['failureCount'], 1)
        self.assertEqual(first.globals().balance, remaining)
        saved = plain(first.eval('T.props()'))

        second = settlement_vm(credits)
        second.globals().savedProps = lua_value(second, saved)
        second.globals().balance = remaining
        second.execute('for k,v in pairs(savedProps)do T.propsSet(k,v)end;C.reload()')
        self.assertEqual(second.eval('T.now()'), start)
        self.assertEqual(plain(second.eval('C.state()')), locked)
        second.execute('T.turn(9)')
        self.assertEqual(plain(second.eval('C.state()')), locked)
        self.assertEqual((credits, second.globals().balance, second.globals().rolls), ([], remaining, 0))

        second.execute('T.turn(1)')
        settled = plain(second.eval('C.state()'))
        closing = self.check_credits(locked, settled, schedule, credits, remaining, due)
        self.assertEqual(second.globals().balance, closing)
        second.execute('T.turn(0);C.reload();T.turn(0);T.turn(1)')
        self.assertEqual(plain(second.eval('C.state()')), settled)
        self.assertEqual((len(credits), second.globals().moneyCalls, second.globals().rolls,
                          second.globals().balance), (3, 3, 0, closing))
        measure(self.id(), dict(opening=opening, after_signing=remaining, closing=closing,
                                debits=len(debits), credits=len(credits), rolls=first.globals().rolls))


if __name__ == '__main__':
    unittest.main()
