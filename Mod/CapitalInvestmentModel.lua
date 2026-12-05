-- B241: bounded business state and pure quotes; no native calls or effect writer.
if not SPCPropertyCell then include('PropertyCell')end
SPCCapitalInvestmentModel={}
local M=SPCCapitalInvestmentModel
M.Domains={
 {id='DISTRICT_CAMPUS',kind='RESEARCH',nameKey='LOC_SPC_CAPITAL_RESEARCH'},
 {id='DISTRICT_THEATER',kind='CULTURE',nameKey='LOC_SPC_CAPITAL_CULTURE'},
 {id='DISTRICT_INDUSTRIAL_ZONE',kind='INDUSTRY',nameKey='LOC_SPC_CAPITAL_INDUSTRY'}}
local domains={};for _,r in ipairs(M.Domains)do domains[r.id]=true end
local function copy(v)if type(v)~='table'then return v end;local n={};for k,x in pairs(v)do n[k]=copy(x)end;return n end
M.Copy=copy
function M.Same(a,b)
 if type(a)~=type(b)then return false end;if type(a)~='table'then return a==b end
 for k,v in pairs(a)do if not M.Same(v,b[k])then return false end end
 for k in pairs(b)do if a[k]==nil then return false end end;return true
end
M.Finite=SPCPropertyCell.NonnegativeFinite
-- B245 user-approved per-call allowance, not an engine quantization constant.
M.MONEY_TOLERANCE=.01
function M.MoneyMatches(before,delta,after)
 if not M.Finite(before) or not M.Finite(after) or type(delta)~='number'
  or delta~=delta or delta==0 or math.abs(delta)==math.huge then return false end
 local actual=after-before
 return ((delta<0 and actual<0) or (delta>0 and actual>0))
  and math.abs(actual-delta)<=M.MONEY_TOLERANCE
end
local function int(n)return M.Finite(n) and n%1==0 and n<2147483648 end
local function reference(r)
 return type(r)=='table' and int(r.owner) and int(r.cityID) and int(r.x) and int(r.y)
  and type(r.token)=='string' and #r.token>0 and int(r.changes)
end
local stages={DEBIT_INTENT=true,DEBIT_CALLING=true,ACTIVE=true,CREDIT_INTENT=true,CREDIT_CALLING=true,SETTLED=true,TERMINATED=true,HELD=true}
-- Only this copied shared-use projection may justify new VENTURE terms.
-- STABLE does not inspect it,including when the history reader is unavailable.
function M.ReputationSource(use,mode)
 if mode=='STABLE'then
  return {status='NOT_APPLICABLE',reason='STABLE_REPUTATION_NOT_REQUIRED',historyStatus='NOT_REQUIRED',effective=0}
 end
 if mode~='VENTURE'or type(use)~='table'then return nil,'CAPITAL_REPUTATION_UNKNOWN'end
 local fields={status=true,reason=true,historyStatus=true,effective=true,age=true}
 for k in pairs(use)do if not fields[k]then return nil,'CAPITAL_REPUTATION_UNKNOWN'end end
 if not int(use.effective)or use.effective>40 then return nil,'CAPITAL_REPUTATION_UNKNOWN'end
 local okay
 if use.status=='CONFIRMED'then
  okay=use.historyStatus=='CONFIRMED'and use.reason=='COMMERCE_REPUTATION_CONFIRMED'and use.age==use.effective
 elseif use.status=='NOT_APPLICABLE'then
  local known={CONFIRMED=true,ABSENT=true,SEVERE_LEAF=true,UNKNOWN=true}
  okay=known[use.historyStatus]and use.reason=='COMMERCE_REPUTATION_ACTIVE_IV_REQUIRED'and use.effective==0 and use.age==nil
 elseif use.status=='POLICY_ZERO'then
  okay=use.historyStatus=='SEVERE_LEAF'and use.reason=='COMMERCE_REPUTATION_ISOLATED_LEAF_POLICY'and use.effective==0 and use.age==nil
 end
 if not okay then return nil,'CAPITAL_REPUTATION_UNKNOWN'end
 return copy(use)
end
function M.New()return {version=3,sequence=0,contracts={},protection={}}end
function M.Validate(v)
 assert(type(v)=='table' and v.version==3 and int(v.sequence) and type(v.contracts)=='table' and type(v.protection)=='table','CAPITAL_HISTORY_INVALID')
 local owners=0;for k,n in pairs(v.protection)do
  assert(type(k)=='string' and k:match('^%d+$') and tonumber(k)<64 and int(n),'CAPITAL_PROTECTION_INVALID');owners=owners+1
 end;assert(owners<=64,'CAPITAL_PROTECTION_INVALID')
 local count=0;for domain,c in pairs(v.contracts)do
  count=count+1;assert(domains[domain] and type(c)=='table' and c.domain==domain and stages[c.stage]
   and int(c.sequence) and c.sequence>=1 and c.sequence<=v.sequence and type(c.request)=='string' and #c.request<=100
   and reference(c.source) and (c.sSource==nil or reference(c.sSource))
   and (c.mode=='STABLE' or c.mode=='VENTURE') and int(c.start) and c.due==c.start+10
   and M.Finite(c.principal) and c.principal>0 and M.Finite(c.safe) and M.Finite(c.success) and M.Finite(c.failure)
   and c.failure<c.principal and c.safe>=c.principal and c.success>=c.safe
   and M.Finite(c.probability) and c.probability<=.8 and type(c.won)=='boolean'
   and int(c.D) and c.D>=1 and c.D<=10 and int(c.S) and c.S>=1 and c.S<=4
   and (c.C==1 or c.C==1.25) and int(c.R) and c.R<=40 and int(c.failureCount)
   and M.Finite(c.balanceBefore) and M.Finite(c.balanceAfter),'CAPITAL_CONTRACT_INVALID')
  local reputation=M.ReputationSource(c.reputationSource,c.mode)
  assert(reputation and M.Same(reputation,c.reputationSource)and reputation.effective==c.R,'CAPITAL_CONTRACT_INVALID')
  -- Actual receipts are separate from locked theoretical balances/amounts.
  local debit=c.debitAfter~=nil or c.debited~=nil
  if debit then
   assert(M.MoneyMatches(c.balanceBefore,-c.principal,c.debitAfter)
    and M.Finite(c.debited) and c.debited==c.balanceBefore-c.debitAfter,'CAPITAL_DEBIT_RECEIPT_INVALID')
  end
  if c.stage=='ACTIVE' or c.stage=='CREDIT_INTENT' or c.stage=='CREDIT_CALLING' or c.stage=='SETTLED'then
   assert(debit,'CAPITAL_DEBIT_RECEIPT_MISSING')
  end
  if c.stage=='DEBIT_INTENT' or c.stage=='DEBIT_CALLING'then assert(not debit,'CAPITAL_RECEIPT_STAGE')end
  local credit=c.creditBefore~=nil or c.creditAfter~=nil
  if credit then
   assert(M.Finite(c.creditBefore) and M.Finite(c.creditAfter)
    and c.creditAfter==c.creditBefore+M.Payout(c),'CAPITAL_CREDIT_INTENT_INVALID')
  end
  if c.stage=='CREDIT_CALLING' or c.stage=='SETTLED'then assert(credit,'CAPITAL_CREDIT_INTENT_MISSING')end
  local paid=c.creditActualAfter~=nil or c.paid~=nil
  if paid then
   assert(credit and M.MoneyMatches(c.creditBefore,M.Payout(c),c.creditActualAfter)
    and M.Finite(c.paid) and c.paid==c.creditActualAfter-c.creditBefore,'CAPITAL_CREDIT_RECEIPT_INVALID')
  end
  if c.stage=='SETTLED'then assert(paid and int(c.settledTurn),'CAPITAL_RECEIPT_INVALID')end
 end;assert(count<=3,'CAPITAL_CONTRACT_BOUND')
 return v
end
-- B244: native Property numbers lose precision in the observed Mac runtime.
-- Only Capital's fractional business values use this wire format. Public model
-- and Store APIs remain numeric; raw Store pre/post comparisons remain exact.
local numberEncoding='DECIMAL17_V1'
local storedNumbers={principal=true,balanceBefore=true,balanceAfter=true,safe=true,
 success=true,failure=true,probability=true,creditBefore=false,creditAfter=false,paid=false,
 debitAfter=false,debited=false,creditActualAfter=false}
function M.StoredNumber(field,value)
 if storedNumbers[field]==nil then return nil end
 return SPCPropertyCell.CanonicalDecimal17(value)
end
function M.Encode(value)
 M.Validate(value);assert(value.numberEncoding==nil,'CAPITAL_ENCODING_INVALID')
 local out=copy(value);out.numberEncoding=numberEncoding
 for _,c in pairs(out.contracts)do
  for field,required in pairs(storedNumbers)do
   local n=c[field]
   if n~=nil or required then
    assert(M.Finite(n),'CAPITAL_NUMBER_INVALID')
    local text=string.format('%.17g',n)
    assert(M.StoredNumber(field,text)==n,'CAPITAL_NUMBER_ROUNDTRIP')
    c[field]=text
   end
  end
 end
 return out
end
function M.Decode(value)
 if value==nil then return nil end
 assert(type(value)=='table' and value.numberEncoding==numberEncoding
  and type(value.contracts)=='table','CAPITAL_ENCODING_INVALID')
 local out=copy(value);out.numberEncoding=nil
 for _,c in pairs(out.contracts)do
  assert(type(c)=='table','CAPITAL_CONTRACT_INVALID')
  for field,required in pairs(storedNumbers)do
   if c[field]~=nil or required then
    c[field]=assert(M.StoredNumber(field,c[field]),'CAPITAL_NUMBER_INVALID')
   end
  end
 end
 return M.Validate(out)
end
function M.Open(c)return c and c.stage~='SETTLED' and c.stage~='TERMINATED'end
function M.Choose(candidates)
 local best,tied=0,{}
 for _,v in ipairs(candidates)do
  assert(reference(v.reference) and int(v.level) and v.level>=1 and v.level<=4,'CAPITAL_SOURCE_UNKNOWN')
  if v.level>best then best=v.level;tied={v}elseif v.level==best then tied[#tied+1]=v end
 end
 if #tied==0 then return nil,1 end
 if #tied>1 then
  for _,v in ipairs(tied)do assert(int(v.attained),'CAPITAL_ATTAINMENT_HISTORY_UNKNOWN')end
  table.sort(tied,function(a,b)
   if a.attained~=b.attained then return a.attained<b.attained end
   if a.reference.cityID~=b.reference.cityID then return a.reference.cityID<b.reference.cityID end
   return a.reference.token<b.reference.token
  end)
 end
 return copy(tied[1]),best
end
function M.Quote(input)
 assert(domains[input.domain] and reference(input.source) and int(input.turn)
  and int(input.D) and input.D<=10
  and int(input.failureCount) and M.Finite(input.balance),'CAPITAL_QUOTE_UNKNOWN')
 assert(input.R==nil,'CAPITAL_REPUTATION_PROTOCOL') -- no numeric UNKNOWN-to-zero fallback
 local reputation=M.ReputationSource(input.reputationUse,'VENTURE')
 local chosen,S=M.Choose(input.candidates or {})
 local D=math.max(1,input.D);local C=input.commercialized and 1.25 or 1
 local principal=input.balance/4;local r=(.25+.01*D*S)*C -- D0070 base profit rate
 local base=math.min(.8,.4+.01*D*S)
 local probability=.8-(.8-base)*(.75^input.failureCount)
 local safe=principal*(1+r);local success=principal*(1+3*r)
 local failure=reputation and principal*(.5+.005*reputation.effective)or nil
 local q={kind='CAPITAL_QUOTE_V1',domain=input.domain,source=copy(input.source),sSource=chosen and copy(chosen.reference),attained=chosen and chosen.attained,
  sourceName=input.sourceName,sSourceName=chosen and chosen.name,turn=input.turn,due=input.turn+10,
  D=D,S=S,C=C,R=reputation and reputation.effective,principal=principal,balance=input.balance,r=r,probability=probability,
  safe=safe,success=success,failure=failure,failureCount=input.failureCount,ventureAvailable=reputation~=nil,
  reputationUse=reputation or {status='UNKNOWN',reason=type(input.reputationUse)=='table'and type(input.reputationUse.reason)=='string'and input.reputationUse.reason:sub(1,180)or 'CAPITAL_REPUTATION_UNKNOWN'}}
 if failure then q.expected=probability*success+(1-probability)*failure;q.net=q.expected-principal end
 return q
end
local termFields={'domain','source','sSource','attained','sourceName','sSourceName','turn','due','D','S','C',
 'principal','balance','r','probability','safe','success','failureCount'}
function M.Terms(q,mode)
 if type(q)~='table'or q.kind~='CAPITAL_QUOTE_V1'then return nil,'CAPITAL_QUOTE_UNKNOWN'end
 if mode~='STABLE'and mode~='VENTURE'then return nil,'CAPITAL_MODE_INVALID'end
 local reputation,why=M.ReputationSource(q.reputationUse,mode)
 if not reputation then return nil,why end
 local n={kind='CAPITAL_TERMS_V1',mode=mode,reputationSource=reputation,R=reputation.effective}
 for _,key in ipairs(termFields)do n[key]=copy(q[key])end
 n.failure=n.principal*(.5+.005*n.R)
 n.expected=mode=='STABLE'and n.safe or n.probability*n.success+(1-n.probability)*n.failure
 n.net=n.expected-n.principal
 return n
end
function M.Begin(old,q,mode,roll,request)
 local n=copy(old or M.New()) -- validated when the Store loaded it; the result is validated below
 assert(not M.Open(n.contracts[q.domain]),'CAPITAL_DOMAIN_OCCUPIED')
 assert(mode=='STABLE' or mode=='VENTURE','CAPITAL_MODE_INVALID')
 assert(q.kind=='CAPITAL_TERMS_V1'and q.mode==mode,'CAPITAL_TERMS_REQUIRED')
 assert(q.principal>0,'CAPITAL_TREASURY_EMPTY')
 assert(type(request)=='string' and #request>0 and #request<=100,'CAPITAL_REQUEST_INVALID')
 assert(M.Finite(roll) and roll<1,'CAPITAL_ROLL_UNAVAILABLE')
 n.sequence=n.sequence+1
 n.contracts[q.domain]={sequence=n.sequence,request=request,domain=q.domain,source=copy(q.source),sSource=copy(q.sSource),
  sourceName=q.sourceName,sSourceName=q.sSourceName,attained=q.attained,mode=mode,start=q.turn,due=q.due,
  principal=q.principal,D=q.D,S=q.S,C=q.C,R=q.R,reputationSource=copy(q.reputationSource),safe=q.safe,success=q.success,failure=q.failure,
  probability=q.probability,won=mode=='STABLE' or roll<q.probability,failureCount=q.failureCount,
  balanceBefore=q.balance,balanceAfter=q.balance-q.principal,stage='DEBIT_INTENT'}
 return M.Validate(n)
end
function M.Activate(value,domain,actualAfter)
 local n=copy(value);local c=assert(n.contracts[domain]);assert(c.stage=='DEBIT_CALLING','CAPITAL_DEBIT_STAGE')
 assert(M.MoneyMatches(c.balanceBefore,-c.principal,actualAfter),'CAPITAL_MONEY_UNCONFIRMED')
 c.debitAfter=actualAfter;c.debited=c.balanceBefore-actualAfter
 local owner=tostring(c.source.owner)
 assert((n.protection[owner] or 0)==c.failureCount,'CAPITAL_PROTECTION_STALE')
 if c.mode=='VENTURE'then n.protection[owner]=c.won and 0 or c.failureCount+1 end
 c.stage='ACTIVE';return M.Validate(n)
end
function M.Payout(c)return c.mode=='STABLE' and c.safe or c.won and c.success or c.failure end
function M.Terminate(value,reason)
 local n=copy(value);for _,c in pairs(n.contracts)do if M.Open(c)then c.stage='TERMINATED';c.reason=reason end end
 return M.Validate(n)
end
function M.ResetProtection(value)local n=copy(value);n.protection={};return M.Validate(n)end
function M.PublicQuote(q)
 local n=copy(q);n.failureCount=nil;return n
end
function M.PublicContract(c)
 if not c then return nil end
 local n=copy(c);n.failureCount=nil
 if c.stage~='SETTLED'then n.won=nil end
 return n
end
