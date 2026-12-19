"""B575 (B566 Advisor C3/C7): a confirmed qualification loss is not hidden by the
event delivery order or by an independent access-marker failure.

C3: a Prepared 研究手稿 city taken IV -> III -> IV before the next publish
(D0073: restoration does not reverse withdrawal consequences).
C7: a confirmed loss while the access marker read fails (时代对话 and 研究手稿).
Native ordering of two capacity confirmations without a publish is not claimed.
"""
import unittest

import test_dialogue_projects as dialogue
import test_research_manuscript as manuscript

# Per-city capacity override plus a capacity notice carrying the changed cities,
# as ManagementCapacity.notify sends it.
CAPACITY = r'''
cap={}
local eff=shared.ManagementCapacity.Effective
shared.ManagementCapacity.Effective=function(pid,c)return cap[c:GetID()] or eff(pid,c)end
function setcap(c,v)cap[c:GetID()]=v;shared.EffectiveFacts.Invalidate()
 for _,fn in ipairs(shared.NativeFacts.capacity)do fn(0,{c:GetID()})end end
'''


def manuscript_run(body):
    l = manuscript.manuscript_runtime()
    l.execute('local a=S.city(1);local b=S.city(2);S.setup();S.gp(2);A,B=a,b')
    l.execute(CAPACITY)
    l.execute(body)
    return l


class PreparedCapacity(unittest.TestCase):
    def test_drop_and_return_with_publish_loses_prepared(self):
        manuscript_run(r'''
S.begin(A);S.begin(B);S.endturn();assert(S.prepared(A) and S.prepared(B))
setcap(A,3);Events.GameCoreEventPublishComplete.Fire()
setcap(A,nil);Events.GameCoreEventPublishComplete.Fire()
assert(not S.prepared(A) and S.state(A).last.reason=='RMS_QUALIFICATION_LOST')
assert(S.prepared(B) and S.ledger().spent==2)
''')

    def test_drop_and_return_without_publish_loses_prepared(self):
        manuscript_run(r'''
S.begin(A);S.begin(B);S.endturn();assert(S.prepared(A) and S.prepared(B))
setcap(A,3);setcap(A,nil);Events.GameCoreEventPublishComplete.Fire()
assert(not S.prepared(A) and S.state(A).last.reason=='RMS_QUALIFICATION_LOST')
assert(S.prepared(B) and S.ledger().spent==2) -- unrelated city kept, nothing refunded
''')

    def test_unreadable_level_keeps_prepared(self):
        manuscript_run(r'''
S.begin(A);S.endturn();assert(S.prepared(A))
S.broken=A;setcap(A,3);S.broken=nil;setcap(A,nil);Events.GameCoreEventPublishComplete.Fire()
assert(S.prepared(A))
''')


class MarkerFailure(unittest.TestCase):
    def test_dialogue_confirmed_loss_cancels_despite_marker_failure(self):
        l = dialogue.game()
        l.execute(r'''
begin(c);local has=P.HasBuilding;P.HasBuilding=function()error('MARKER_READ_FAILED')end
T.governor(1);T.capacity(0);dp.Flush()
assert(not ledger(c).pending and ledger(c).last.reason:find('资格已失效'))
P.HasBuilding=has;T.governor(4);T.capacity(0);dp.Flush();endturn()
assert(finishes==0 and not ledger(c).pending and ledger(c).total==0)
begin(c);endturn();assert(finishes==1 and ledger(c).total==5) -- full redo works
''')

    def test_dialogue_unknown_level_with_marker_failure_holds(self):
        l = dialogue.game()
        l.execute(r'''
begin(c);local has=P.HasBuilding;P.HasBuilding=function()error('MARKER_READ_FAILED')end
T.governor(nil);T.capacity(0);dp.Flush();assert(ledger(c).pending)
P.HasBuilding=has;T.governor(4);T.capacity(0);dp.Flush();assert(ledger(c).pending)
''')

    def test_manuscript_confirmed_loss_cancels_despite_marker_failure(self):
        manuscript_run(r'''
S.begin(A);S.begin(B);S.endturn();assert(S.prepared(A) and S.prepared(B))
S.begin(A) -- already prepared: nothing reserved
local has=P.HasBuilding;P.HasBuilding=function(b,id)if b==A:GetBuildings()then error('MARKER_READ_FAILED')end;return has(b,id)end
setcap(A,3);Events.GameCoreEventPublishComplete.Fire()
assert(not S.prepared(A) and S.state(A).last.reason=='RMS_QUALIFICATION_LOST' and S.prepared(B))
P.HasBuilding=has
''')

    def test_manuscript_pending_round_cancels_despite_marker_failure(self):
        manuscript_run(r'''
S.begin(A);assert(S.state(A).pending)
local has=P.HasBuilding;P.HasBuilding=function(b,id)if b==A:GetBuildings()then error('MARKER_READ_FAILED')end;return has(b,id)end
setcap(A,3);Events.GameCoreEventPublishComplete.Fire()
assert(not S.state(A).pending and S.state(A).last.reason=='RMS_QUALIFICATION_LOST')
P.HasBuilding=has;setcap(A,nil);S.endturn();assert(not S.prepared(A) and S.ledger().spent==0)
''')


if __name__ == '__main__':
    unittest.main()
