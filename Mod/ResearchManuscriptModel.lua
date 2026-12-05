-- D0068 Insight Breakthrough preparation. A city record holds at most one
-- one-turn "研究手稿" attempt (pending) or one Prepared state, never both.
-- The player ledger counts manuscripts; reservations are the pending attempts.
SPCResearchManuscriptModel={}
local M=SPCResearchManuscriptModel
local function copy(v)if type(v)~='table'then return v end;local n={};for k,x in pairs(v)do n[k]=copy(x)end;return n end
M.Copy=copy
local function int(v)return type(v)=='number' and v>=0 and v%1==0 and v<=9007199254740991 end
local function ref(v)return type(v)=='table' and int(v.owner) and int(v.cityID) and int(v.x) and int(v.y)end
function M.New()return {version=1,serial=0}end
function M.Validate(v,r)
 assert(type(v)=='table' and v.version==1 and int(v.serial),'RMS_RECORD_INVALID')
 if v.last then assert(type(v.last)=='table' and int(v.last.id) and v.last.id<=v.serial
  and type(v.last.reason)=='string' and #v.last.reason<=100,'RMS_LAST_INVALID')end
 local p,s=v.pending,v.prepared
 assert(not (p and s),'RMS_PENDING_AND_PREPARED')
 if s then assert(type(s)=='table' and int(s.id) and s.id>0 and s.id<=v.serial and int(s.seq) and s.seq>0 and int(s.turn),'RMS_PREPARED_INVALID')end
 if p then
  assert(type(p)=='table' and p.id==v.serial and p.id>0 and int(p.start) and type(p.ended)=='boolean'
   and ref(p.reference) and type(p.token)=='string' and #p.token>0
   and (p.stage=='ACTIVE' or p.stage=='CALLING' or p.stage=='HELD') and type(p.reason)=='string','RMS_PENDING_INVALID')
  if r then
   local a=r.current or r.origin
   assert(r.stage=='ACTIVE' and p.token==r.base.token and a.owner==p.reference.owner and a.cityID==p.reference.cityID
    and a.x==p.reference.x and a.y==p.reference.y,'RMS_PENDING_REFERENCE')
  end
 end
 return v
end
function M.Begin(v,token,reference,turn)
 v=copy(v or M.New())
 assert(not v.pending and not v.prepared and int(turn) and ref(reference),'RMS_BEGIN_REJECTED')
 v.serial=v.serial+1;v.pending={id=v.serial,token=token,reference=copy(reference),start=turn,ended=false,stage='ACTIVE',reason='RMS_FULL_TURN'}
 M.Validate(v);return v
end
-- Clears the attempt or the Prepared state, whichever exists.
function M.Cancel(v,reason)
 if not v or not (v.pending or v.prepared)then return v end
 v=copy(v);v.last={id=(v.pending or v.prepared).id,reason=reason};v.pending=nil;v.prepared=nil;M.Validate(v);return v
end
function M.Hold(v,reason)v=copy(v);assert(v and v.pending,'RMS_NO_PENDING');v.pending.stage='HELD';v.pending.reason=reason;return v end
function M.EndTurn(v,turn)
 v=copy(v);local p=assert(v and v.pending,'RMS_NO_PENDING');assert(p.stage=='ACTIVE' and p.start==turn,'RMS_END_WINDOW');p.ended=true;return v
end
function M.Calling(v,turn)
 v=copy(v);local p=assert(v and v.pending,'RMS_NO_PENDING')
 assert(p.stage=='ACTIVE' and p.ended and turn==p.start+1,'RMS_FULL_TURN_UNCONFIRMED');p.stage='CALLING';p.reason='RMS_NATIVE_PENDING';return v
end
function M.Complete(v,id,turn,seq)
 v=copy(v);local p=assert(v.pending,'RMS_NO_PENDING')
 assert(p.id==id and (p.stage=='ACTIVE' or p.stage=='CALLING') and p.ended and turn==p.start+1,'RMS_FULL_TURN_UNCONFIRMED')
 v.prepared={id=id,seq=seq,turn=turn};v.last={id=id,reason='RMS_PREPARED'};v.pending=nil;M.Validate(v);return v
end
-- D0068 洞见突破 spends the Prepared state; the manuscript was already spent.
function M.Consume(v)
 v=copy(v);local s=assert(v and v.prepared,'RMS_NOT_PREPARED')
 v.last={id=s.id,reason='RMS_BREAKTHROUGH'};v.prepared=nil;M.Validate(v);return v
end
-- Player ledger: earned and spent manuscripts. The spent count after a spend is
-- that city's Prepared order (FIFO).
function M.NewLedger()return {version=1,earned=0,spent=0}end
function M.ValidateLedger(l)
 assert(type(l)=='table' and l.version==1 and int(l.earned) and int(l.spent) and l.spent<=l.earned,'RMS_LEDGER_INVALID')
 return l
end
function M.Earn(l,n)l=copy(l or M.NewLedger());assert(int(n) and n>0,'RMS_EARN_INVALID');l.earned=l.earned+n;return M.ValidateLedger(l)end
function M.Spend(l)
 l=copy(l);M.ValidateLedger(l);assert(l.spent<l.earned,'RMS_NO_MANUSCRIPT')
 l.spent=l.spent+1;return M.ValidateLedger(l),l.spent
end
function M.Available(l,reserved)return (l and l.earned or 0)-(l and l.spent or 0)-reserved end
