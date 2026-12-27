include('CapitalInvestmentModel')
include('CommerceModel')
SPCCapitalInvestment={ACCESS='BUILDING_SPC_CAPITAL_ACCESS'}

-- The operation owns its failure even when no one is listening. Retain only
-- a business code and an allowlisted source location, never a raw exception.
local files={['CapitalInvestment.lua']=true,['CapitalInvestmentModel.lua']=true,
 ['CityProgressionStore.lua']=true,['CurrentSpecializationFacts.lua']=true}
local function classify(err,phase)
 local s=type(err)=='string' and err or ''
 local code
 for _,prefix in ipairs({'CAPITAL_','COMMERCE_','STORE_','PROGRESSION_','EVIDENCE_'})do
  code=s:match('('..prefix..'[A-Z0-9_]+)');if code then break end
 end
 local class=code and 'CONTRACT' or s:find('nil value',1,true) and 'LUA_NIL'
  or s:find('attempt to',1,true) and 'LUA_TYPE' or 'UNKNOWN_ERROR'
 local file,line='UNKNOWN',nil
 for f,l in s:gmatch('([%w_]+%.lua):(%d+):')do if files[f]then file=f;line=tonumber(l)end end
 return {phase=phase,errorCode=code or 'CAPITAL_STATE_UNKNOWN',errorClass=class,errorFile=file,errorLine=line}
end
SPCCapitalInvestment.ClassifyFailure=classify
local function code(err)return classify(err).errorCode end
-- A failed submission and its readback are distinct causes. Both can occur in
-- the same attempt without changing the operation's own failure code.
local function rememberCause(out,prefix,err)
 local cause=classify(err)
 out[prefix..'ErrorCode']=cause.errorCode;out[prefix..'ErrorClass']=cause.errorClass
 out[prefix..'ErrorFile']=cause.errorFile;out[prefix..'ErrorLine']=cause.errorLine
end

function SPCCapitalInvestment.Start(P,shared)
 local M=SPCCapitalInvestmentModel;local cp=M.Copy;local same=M.Same
 local store=assert(shared.CityProgressionStore,'CAPITAL_STORE_REQUIRED')
 local d={views={},revision=0};shared.CapitalInvestment=d
 local busy=false;local dirty={};local known={};local quotes={};local sequence=0
 -- Session routing only. Each source can have at most three locked S tokens.
 -- Rebuild from the load visit and update only after confirmed Store writes.
 local locks={}
 local function indexLocks(token,value)
  local linked
  for _,c in pairs(value.contracts)do if M.Open(c) and c.sSource then
   linked=linked or {};linked[c.sSource.token]=true
  end end
  locks[token]=linked
 end
 ExposedMembers.SPC_CapitalEpoch=(ExposedMembers.SPC_CapitalEpoch or 0)+1
 local epoch=ExposedMembers.SPC_CapitalEpoch
 -- One-way publication. No return value, acknowledgment or business listener.
 local function emit(stage,value,records)
  local sink=d.OnResult
  if not sink then return end
  if not records then pcall(sink,stage,value);return end
  -- Only during this call can a reader inspect the existing failure evidence.
  -- Never pass out a Store table, even on a failed PREWRITE.
  local function read(side,...)
   local v=records[side]
   for _,k in ipairs({...})do
    if type(v)~='table' then return 'nil' end
    v=v[k]
   end
   local kind=type(v)
   if kind=='number' or kind=='string' or kind=='boolean' then return kind,v end
   return kind
  end
  pcall(sink,stage,value,read)
  records=nil
 end
 local function failure(err,pid,id,domain,attempt,previousReason)
  local info=classify(err,attempt.phase)
  info.owner=pid;info.city=id;info.contractDomain=domain
  if attempt.readback then for k,v in pairs(attempt.readback)do info[k]=v end end
  if attempt.money then for k,v in pairs(attempt.money)do info[k]=v end end
  if d.OnResult and info.errorCode~=previousReason then emit('CAPITAL_FAILURE',cp(info),attempt.records)end
  return info
 end
 local function key(pid,id)return pid..':'..id end
 local function city(pid,id)local p=Players[pid];return p and p:GetCities():FindID(id)end
 local function title(c)return Locale and Locale.Lookup and Locale.Lookup(c:GetName()) or c:GetName()end
 local function money(pid)
  local p=assert(Players[pid],'CAPITAL_OWNER_CHANGED')
  local t=assert(p:GetTreasury(),'CAPITAL_TREASURY_UNAVAILABLE')
  local n=t:GetGoldBalance();assert(M.Finite(n),'CAPITAL_TREASURY_UNAVAILABLE');return n,t
 end
 local function reference(c)
  local h=store.HistoricalReference(c);local r=store.CapitalReference(h.token)
  assert(r.owner==c:GetOwner() and r.cityID==c:GetID() and r.x==c:GetX() and r.y==c:GetY()
   and r.stage=='ACTIVE','CAPITAL_REFERENCE_CHANGED');return r
 end
 local function write(pid,c,old,value,attempt,phase)
  attempt.phase=phase;attempt.readback=nil;attempt.records=nil
  store.WriteCapital(pid,c,old,value,function(point,readOK,observed,expected,status,matches)
   -- Preserve Store's decision before it raises. Publish only after Store unwinds.
   local out={readPoint=point,readStatus=readOK and 'READABLE' or 'READ_ERROR',writeStatus=status,
    savedMatches=readOK and matches or false,recordType=readOK and type(observed) or 'UNKNOWN'}
   attempt.readback=out
   if readOK then attempt.records={actual=observed,expected=expected}
   else rememberCause(out,'read',observed)end
  end)
  local after=store.CapitalState(pid,c)
  assert(same(after.value,value),'CAPITAL_WRITE_UNCONFIRMED')
  indexLocks(after.token,after.value)
 end
 local function setStage(pid,c,old,domain,stage,reason,attempt)
  local n=cp(old);n.contracts[domain].stage=stage;n.contracts[domain].reason=reason
  write(pid,c,old,n,attempt,stage..'_WRITE');return n
 end
 local function validReferences(c)
  for _,r in ipairs({c.source,c.sSource})do
   local actual=store.CapitalReference(r.token)
   if actual.changes~=r.changes or actual.owner~=r.owner then return false,'CAPITAL_OWNER_CHANGED'end
   if actual.stage=='DESTROYED'then return false,'CAPITAL_CITY_DESTROYED'end
   assert(actual.cityID==r.cityID and actual.x==r.x and actual.y==r.y and actual.stage=='ACTIVE','CAPITAL_REFERENCE_UNAVAILABLE')
  end
  return true
 end
 local function mutate(pid,delta,expectedBefore,c,phase,attempt)
  local before,t=money(pid);assert(before==expectedBefore,'CAPITAL_TREASURY_CHANGED')
  local expected=before+delta
  assert(M.Finite(expected),'CAPITAL_MONEY_UNCONFIRMED')
  local called,callError=pcall(function()t:ChangeGoldBalance(delta)end)
  local readable,after=pcall(function()return money(pid)end)
  local accepted=called and readable and M.MoneyMatches(before,delta,after)
  local actual=readable and after-before or nil
  -- A later receipt write may fail even after an observed transfer. This is
  -- failure context only. Store's CALLING barrier remains the no-replay proof.
  local receipt={contractID=c.sequence,submitStatus=called and 'RETURNED' or 'THREW',
   moneyReadStatus=readable and 'READABLE' or 'UNKNOWN',moneyAccepted=accepted,
   balanceBefore=before,balanceAfter=readable and after or nil,requestedDelta=delta,actualDelta=actual}
  if not called then rememberCause(receipt,'call',callError)end
  if not readable then rememberCause(receipt,'moneyRead',after)end
  attempt.money=receipt
  if d.OnResult then
   local event=cp(receipt)
   event.owner=pid;event.city=c.source.cityID;event.contractDomain=c.domain
   event.phase=phase;event.expected=expected;event.principal=c.principal;event.contractDue=c.due
   event.moneyTolerance=M.MONEY_TOLERANCE
   emit('CAPITAL_MONEY',event)
  end
  -- Only native money has the approved allowance. Never round terms, compensate
  -- with another call, or relax exact Property/receipt persistence checks.
  assert(accepted,'CAPITAL_MONEY_UNCONFIRMED')
  assert(validReferences(c),'CAPITAL_OWNER_CHANGED')
  return after
 end
 local function publish(pid,id,v)
  local k=key(pid,id);local old=d.views[k]
  if v then v.revision=old and old.revision or 0 end
  if same(old,v)then return end
  d.revision=d.revision+1;if v then v.revision=d.revision end;d.views[k]=cp(v)
 end
 local function marker(c,wanted)
  local row=assert(P.Info('Buildings',SPCCapitalInvestment.ACCESS),'CAPITAL_ACCESS_MISSING')
  local has=P.HasBuilding(c:GetBuildings(),row.Index);assert(type(has)=='boolean','CAPITAL_ACCESS_UNKNOWN')
  if has==wanted then return end
  if wanted then P.CreateBuilding(c:GetBuildQueue(),row.Index)else P.RemoveBuilding(c:GetBuildings(),row.Index)end
  assert(P.HasBuilding(c:GetBuildings(),row.Index)==wanted,'CAPITAL_ACCESS_UNCONFIRMED')
 end
 function d.Mark(pid,id)
  if pid==nil then
   local accepted,unknown=false,false
   for owner in pairs(Players)do
    local allowed,_,status=P.IsTestPlayer(owner)
    if allowed then
     local marked,reason=d.Mark(owner)
     if marked~=true then return false,reason end
     accepted=true
    elseif status~='INELIGIBLE'then unknown=true end
   end
   return accepted,unknown and 'PLAYER_UNAVAILABLE'or 'NO_ELIGIBLE_OWNER'
  end
  local eligible,_,status=P.IsTestPlayer(pid)
  if not eligible then return false,status=='INELIGIBLE'and 'UNSUPPORTED_PLAYER'or 'PLAYER_UNAVAILABLE'end
  sequence=sequence+1;dirty[pid]=dirty[pid] or {}
  if id==nil then dirty[pid].all=sequence else dirty[pid][id]=sequence end
  return true
 end
 function d.AcceptFact(event)
  local registry=shared.FactChanges
  if event.player==nil and event.city~=nil then return false end
  local receipt=registry.Receipt(event,'REGISTERED')
  local accepted,reason=d.Mark(event.player,event.city)
  if accepted==true then return receipt end
  if reason=='UNSUPPORTED_PLAYER'or reason=='NO_ELIGIBLE_OWNER'then return registry.Receipt(event,'IRRELEVANT',reason)end
  return false
 end
 -- Treasury events can arrive after an explicit fresh quote. Compare the
 -- producer's current scalar before invalidating; never clear other causes.
 local treasuryReading=false
 local function treasuryChanged(pid)
  if not P.IsTestPlayer(pid)then return end
  if treasuryReading then d.Mark(pid);return end
  treasuryReading=true
  local readable,balance=pcall(money,pid)
  treasuryReading=false
  if not readable then d.Mark(pid);return end
  local found=false
  for k,entry in pairs(known)do if entry[1]==pid then
   found=true;local v=d.views[k]
   if not v or v.balance~=balance then d.Mark(pid,entry[2])end
  end end
  if not found then d.Mark(pid)end
 end
 local function networkNotice(pid)
  local bridge=shared.NetworkBridge
  if bridge and bridge.InvestmentNotice then return bridge.InvestmentNotice(pid) end
 end
 local function prepare(pid,c,withQuotes,onlyDomain,onlyMode)
  local r=reference(c);local saved=store.CapitalState(pid,c);local value=saved.value or M.New();M.Validate(value)
  local f=shared.EffectiveFacts.Read(pid,c)
  local v={reference=r,token=r.token,identity=f.specialization,potential=f.potential,canSign=false,stage='READY',contracts={},domains={}}
  for domain,contract in pairs(value.contracts)do v.contracts[domain]=M.PublicContract(contract)end
  local hasContract=next(value.contracts)~=nil
  local enabled=f.specialization=='COMMERCE' and f.potential>=3
  v.available=enabled or hasContract
  if not v.available then return v,{} end
  local qualified=f.specialization=='COMMERCE' and f.activeStatus=='KNOWN' and type(f.active)=='number' and f.active>=3 and not f.investmentPending
  v.canSign=qualified
  if not qualified then v.reason='CAPITAL_ACTIVE_III_REQUIRED';return v,{} end
  for _,contract in pairs(value.contracts)do
   if contract.stage=='DEBIT_INTENT' or contract.stage=='DEBIT_CALLING' or contract.stage=='HELD'then
    v.canSign=false;v.stage='HELD';v.reason='CAPITAL_NATIVE_OUTCOME_UNKNOWN';return v,{}
   end
  end
  local standard,why=SPCCommerceModel.IsStandardSpeed();assert(standard,why or 'CAPITAL_STANDARD_SPEED_ONLY')
  local cv=shared.Commerce.views[key(pid,c:GetID())]
  assert(cv and cv.token==r.token and cv.stage=='READY' and shared.Commerce.TransactionCurrent(pid,c:GetID()),'CAPITAL_COMMERCE_PENDING')
  if withQuotes==false then
   -- Automatic entry/contract refresh never speculates about sources or prices.
   v.canSign=false;v.quoteStale=true;v.reason='CAPITAL_QUOTE_STALE'
   for _,domain in ipairs(M.Domains)do
    local contract=v.contracts[domain.id]
    v.domains[#v.domains+1]={id=domain.id,nameKey=domain.nameKey,contract=contract,canSign=false,
     reason=M.Open(contract)and 'CAPITAL_DOMAIN_OCCUPIED'or 'CAPITAL_QUOTE_STALE'}
   end
   return v,{}
  end
  local dc=shared.DistrictCompleteness.ReadFacts(pid,c,f.token)
  assert(dc.validity=='VERIFIED' and dc.availability=='READY' and dc.value,'CAPITAL_DISTRICT_UNKNOWN')
  local balance=money(pid);v.balance=balance;local currentTurn=Game.GetCurrentGameTurn();local internal={}
  local reputationUse={status='UNKNOWN',reason='CAPITAL_REPUTATION_NOT_READ'}
  if onlyMode~='STABLE'then
   if f.active<4 then reputationUse=SPCCommerceModel.ReputationUse(nil,f)
   else
    local good,value=pcall(function()
     local state=store.CommerceState(pid,c);local a=state.reference
     assert(state.token==r.token and a and a.owner==r.owner and a.cityID==r.cityID and a.x==r.x and a.y==r.y,
      'CAPITAL_REPUTATION_REFERENCE_CHANGED')
     return SPCCommerceModel.ReputationUse(state.reputationInput,f)
    end)
    if good then reputationUse=value else reputationUse={status='UNKNOWN',reason=code(value)}end
   end
  end
  local factCache={}
  for _,domain in ipairs(M.Domains)do if onlyDomain==nil or onlyDomain==domain.id then
   local row={id=domain.id,nameKey=domain.nameKey,contract=v.contracts[domain.id]}
   local phase='NETWORK_SOURCES'
   local ok,q=pcall(function()
    local ids=shared.NetworkBridge.CurrentCapitalSources(pid,c,domain.kind);local candidates={}
    for _,sid in ipairs(ids)do
     phase='SOURCE_FACTS'
     local target=assert(city(pid,sid),'CAPITAL_SOURCE_UNKNOWN')
     local sf=factCache[sid]
     if not sf then sf=shared.EffectiveFacts.Read(pid,target);factCache[sid]=sf end
     assert(sf.specialization==domain.kind and sf.activeStatus=='KNOWN' and not sf.investmentPending,'CAPITAL_SOURCE_UNKNOWN')
     if sf.specialization==domain.kind and sf.active>=1 then
      phase='INSTITUTION_HISTORY'
      local times=store.InstitutionHistory(pid,target)
      candidates[#candidates+1]={reference=reference(target),level=sf.active,attained=times[sf.active],name=title(target)}
     end
    end
    local commercialized=false;for _,entry in ipairs(cv.domains or {})do if entry.id==domain.id and entry.effective then commercialized=true end end
    local depth=dc.value.domains[domain.id]
    phase='QUOTE'
    assert(not depth or depth.value~=nil,'CAPITAL_DISTRICT_UNKNOWN')
    local q=M.Quote({domain=domain.id,source=r,sourceName=title(c),turn=currentTurn,balance=balance,
     D=depth and depth.value or 0,reputationUse=reputationUse,commercialized=commercialized,
     candidates=candidates,failureCount=value.protection[tostring(pid)] or 0})
    return q
   end)
   if ok then
    row.quote=M.PublicQuote(q);row.canSign=not M.Open(row.contract) and q.principal>0
    row.reason=M.Open(row.contract) and 'CAPITAL_DOMAIN_OCCUPIED' or q.principal<=0 and 'CAPITAL_TREASURY_EMPTY' or 'CAPITAL_READY'
    row.modes={STABLE={canSign=row.canSign,reason=row.reason},
     VENTURE={canSign=row.canSign and q.ventureAvailable,reason=not row.canSign and row.reason
      or not q.ventureAvailable and 'CAPITAL_REPUTATION_UNKNOWN'or 'CAPITAL_READY'}}
    internal[domain.id]={quote=q,old=cp(saved.value)}
   else
    local prior=d.views[key(pid,c:GetID())];local oldReason
    for _,oldRow in ipairs(prior and prior.domains or {})do if oldRow.id==row.id then oldReason=oldRow.reason end end
    row.failure=failure(q,pid,c:GetID(),domain.id,{phase=phase},oldReason)
    row.canSign=false;row.reason=row.failure.errorCode
    if row.reason=='CAPITAL_NETWORK_PENDING' then row.networkNotice=networkNotice(pid) end
   end
   v.domains[#v.domains+1]=row
  end end
  return v,internal
 end
 function d.Refresh(pid,id,withQuotes)
  local c=city(pid,id);local k=key(pid,id)
  local cause=dirty[pid];local allCause=cause and cause.all;local cityCause=cause and cause[id]
  if not c then publish(pid,id,nil);quotes[k]=nil;known[k]=nil;return end
  local ok,v,internal=pcall(prepare,pid,c,withQuotes)
  if not ok then
   local readError=v
   local detail=failure(readError,pid,id,nil,{phase='REFRESH_READ'})
   local old=d.views[k];v={reference=old and old.reference,token=old and old.token,available=old and old.available or false,
    canSign=false,stage='HELD',reason=detail.errorCode,contracts=old and cp(old.contracts) or {},domains={}};internal={}
   if v.reason=='CAPITAL_COMMERCE_PENDING' then v.networkNotice=networkNotice(pid) end
   v.failure=old and old.failure or detail
  end
  if v.stage=='HELD' and not v.failure then local old=d.views[k];v.failure=old and cp(old.failure)end
  if withQuotes==false then
   local previous=d.views[k]
   if previous and same(previous.reference,v.reference)then
    for _,row in ipairs(v.domains or {})do
     for _,old in ipairs(previous.domains or {})do if row.id==old.id then row.quote=cp(old.quote);break end end
    end
   end
   v.quoteStale=true;v.canSign=false;quotes[k]=nil
  else
   quotes[k]=internal
   -- A fresh quote covers only causes already present before its read. Preserve
   -- siblings and any reentrant/new mark; discard this receipt with the queue.
   if ok and cause and dirty[pid]==cause then
    cause.covered=cause.covered or {};cause.covered[id]={all=allCause,city=cityCause}
   end
  end
  publish(pid,id,v);known[k]=v.available and {pid,id} or nil
  local good,why=pcall(function()if ok then marker(c,v.available==true)end end)
  if not good then
   v.failure=failure(why,pid,id,nil,{phase='ACCESS_UPDATE'})
   v.stage='HELD';v.reason=v.failure.errorCode;v.canSign=false;publish(pid,id,v)
  end
  return cp(d.views[k])
 end
 local function changedContract(pid,c,value,domain,attempt)
  local contract=value.contracts[domain]
  local okay,reason=validReferences(contract)
  if not okay then
   value=setStage(pid,c,value,domain,'TERMINATED',reason,attempt)
   emit('CAPITAL_TERMINATED',{owner=pid,city=c:GetID(),contractID=contract.sequence,contractDomain=domain,reason=reason})
   return value
  end
  if contract.stage=='DEBIT_INTENT'then
   return setStage(pid,c,value,domain,'TERMINATED','CAPITAL_UNUSED_INTENT',attempt)
  end
  if contract.stage=='DEBIT_CALLING' or contract.stage=='CREDIT_CALLING'then
   return setStage(pid,c,value,domain,'HELD','CAPITAL_NATIVE_OUTCOME_UNKNOWN',attempt)
  end
  if contract.stage=='ACTIVE' and Game.GetCurrentGameTurn()>=contract.due then
   value=setStage(pid,c,value,domain,'CREDIT_INTENT',nil,attempt);contract=value.contracts[domain]
  end
  if contract.stage=='CREDIT_INTENT'then
   local amount=M.Payout(contract);local before=money(pid)
   local calling=cp(value);calling.contracts[domain].stage='CREDIT_CALLING'
   calling.contracts[domain].creditBefore=before;calling.contracts[domain].creditAfter=before+amount
   write(pid,c,value,calling,attempt,'CREDIT_CALLING_WRITE')
   attempt.phase='NATIVE_CREDIT';attempt.readback=nil
   local after=mutate(pid,amount,before,contract,'CREDIT',attempt)
   local done=cp(calling);local final=done.contracts[domain]
   final.stage='SETTLED';final.creditActualAfter=after;final.paid=after-before
   final.settledTurn=Game.GetCurrentGameTurn()
   write(pid,c,calling,done,attempt,'SETTLED_RECEIPT_WRITE')
   emit('CAPITAL_SETTLED',{owner=pid,city=c:GetID(),contractID=contract.sequence,contractDomain=domain,
    phase='SETTLED',mode=contract.mode,principal=contract.principal,requestedDelta=amount,returnAmount=final.paid,
    balanceBefore=before,balanceAfter=after,actualDelta=final.paid,requestResult=contract.won and 'SUCCESS' or 'FAILURE'})
   return done
  end
  return value
 end
 function d.Reconcile(pid,destroyed)
  local sources
  if destroyed then
   sources={}
   for token,linked in pairs(locks)do if linked[destroyed]then sources[token]=true end end
   if not next(sources)then return end
  end
  if busy or not P.IsTestPlayer(pid)then d.Mark(pid);return end
  local first
  busy=true
  local ok,why=pcall(store.VisitCapital,pid,function(saved,r)
   if r.owner~=pid or r.stage~='ACTIVE'then locks[r.token]=nil;return end
   if not locks[r.token]then indexLocks(r.token,saved)end
   local c=city(pid,r.cityID)
   if not c then return end
   known[key(pid,r.cityID)]={pid,r.cityID}
   if destroyed then d.Mark(pid,r.cityID)end
   local value=saved
   if not destroyed and r.identity~='COMMERCE' and next(value.protection)then
    local n=M.ResetProtection(value);local attempt={phase='PROTECTION_RESET'}
    local good,err=pcall(write,pid,c,value,n,attempt,'PROTECTION_RESET_WRITE')
    if not good then
     local detail=failure(err,pid,c:GetID(),nil,attempt)
     first=first or detail;error(err,0)
    end
    value=n
   end
   -- Only existing three-slot contracts, never a city/building/world facts scan.
   for _,def in ipairs(M.Domains)do
    local domain=def.id;local contract=value.contracts[domain]
    if M.Open(contract) and (not destroyed or contract.sSource and contract.sSource.token==destroyed)then
     local attempt={phase='RECONCILE_REFERENCE'}
     local good,nextValue=pcall(changedContract,pid,c,value,domain,attempt)
     if good then value=nextValue else
      local detail=failure(nextValue,pid,r.cityID,domain,attempt)
      local v=d.views[key(pid,r.cityID)];if v then v=cp(v);v.failure=detail;v.stage='HELD';v.canSign=false;publish(pid,r.cityID,v)end
      -- A callback failure may have persisted CALLING; never overwrite it with
      -- the older snapshot or credit again. Other cities continue independently.
      first=first or detail;break
     end
    end
   end
  end,sources)
  busy=false
  if not ok and not first then first=failure(why,pid,nil,nil,{phase='RECONCILE_VISIT'})end
  if first then d.error=first.errorCode;d.reconcileFailure=first end
  if not destroyed then d.Mark(pid)end
 end
 function d.Audit(scope)
  local pid=scope and scope.player
  d.Mark(pid)
 end
 local function flush()
  if busy then return end
  local todo=dirty;dirty={}
  for pid,changes in pairs(todo)do
   local ids={}
   for _,v in pairs(known)do if v[1]==pid and (changes.all or changes[v[2]])then ids[v[2]]=true end end
   for k,v in pairs(shared.Commerce.views)do
    if v.identity=='COMMERCE' and (changes.all or changes[tonumber(k:match(':(%d+)$'))])then ids[tonumber(k:match(':(%d+)$'))]=true end
   end
   for id in pairs(ids)do
    local covered=changes.covered and changes.covered[id]
    if not covered or covered.all~=changes.all or covered.city~=changes[id]then d.Refresh(pid,id,false)end
   end
  end
 end
 function d.Request(pid,p)
  local attempt={phase='REQUEST_VALIDATE'};local responseView
  local packet=type(p)=='table' and p or {}
  local good,why=pcall(function()
   assert(P.IsTestPlayer(pid) and type(p)=='table' and type(p.CityID)=='number' and type(p.Token)=='string' and #p.Token<=100,'CAPITAL_REQUEST_INVALID')
   assert(not busy,'CAPITAL_BUSY')
   local c=assert(city(pid,p.CityID),'CAPITAL_CITY_UNKNOWN')
   if p.Action=='CAPITAL_OPEN' or p.Action=='CAPITAL_REFRESH'then
    local v=d.Refresh(pid,p.CityID,true);responseView=v
    for _,row in ipairs(v and v.domains or {})do if row.quote and (p.Domain==nil or p.Domain==row.id)then
     local q=row.quote
     emit('CAPITAL_QUOTE',{owner=pid,city=p.CityID,contractDomain=row.id,sourceCity=q.sSource and q.sSource.cityID,
      capitalD=q.D,capitalS=q.S,capitalC=q.C,capitalR=q.R,principal=q.principal,profitRate=q.r,probability=q.probability,
      balanceBefore=q.balance,expected=q.safe,returnAmount=q.expected,contractDue=q.due})
    end end;return
   end
   assert(p.Action=='CAPITAL_CONFIRM' and (p.Mode=='STABLE' or p.Mode=='VENTURE'),'CAPITAL_REQUEST_INVALID')
   attempt.phase='QUOTE_VALIDATE'
   local k=key(pid,p.CityID);local v=d.views[k]
   assert(v and not v.quoteStale and v.revision==p.Revision and v.token==p.CityToken,'CAPITAL_QUOTE_STALE')
   local entry=quotes[k] and quotes[k][p.Domain]
   assert(entry and entry.quote and v.canSign,'CAPITAL_QUOTE_UNAVAILABLE')
   local locked=cp(entry);local q,termsReason=M.Terms(locked.quote,p.Mode)
   assert(q,termsReason or 'CAPITAL_QUOTE_UNAVAILABLE')
   local current,internal=prepare(pid,c,true,p.Domain,p.Mode);local actual=internal[p.Domain]
   local fresh=actual and M.Terms(actual.quote,p.Mode)
   assert(fresh and same(fresh,q)and same(actual.old,locked.old)and current.canSign,'CAPITAL_QUOTE_STALE')
   assert(not M.Open(locked.old and locked.old.contracts[p.Domain]),'CAPITAL_DOMAIN_OCCUPIED')
   assert(q.principal>0,'CAPITAL_TREASURY_EMPTY')
   local roll=0
   if p.Mode=='VENTURE'then
    assert(type(Game.GetRandNum)=='function','CAPITAL_ROLL_UNAVAILABLE')
    roll=Game.GetRandNum(1000000,'SPC Capital Investment')/1000000
   end
   attempt.phase='CONTRACT_BUILD'
   local value=M.Begin(locked.old,q,p.Mode,roll,p.Token)
   local calling=cp(value);calling.contracts[p.Domain].stage='DEBIT_CALLING'
   busy=true
   local applied,err=pcall(function()
    write(pid,c,locked.old,value,attempt,'DEBIT_INTENT_WRITE')
    write(pid,c,value,calling,attempt,'DEBIT_CALLING_WRITE')
    attempt.phase='NATIVE_DEBIT';attempt.readback=nil
    local after=mutate(pid,-q.principal,q.balance,calling.contracts[p.Domain],'DEBIT',attempt)
    attempt.phase='CONTRACT_ACTIVATE'
    local active=M.Activate(calling,p.Domain,after);write(pid,c,calling,active,attempt,'ACTIVE_RECEIPT_WRITE')
    emit('CAPITAL_SIGNED',{owner=pid,city=p.CityID,contractID=active.sequence,contractDomain=p.Domain,
     phase='ACTIVE',mode=p.Mode,principal=q.principal,contractDue=q.due,profitRate=q.r,probability=q.probability,
     balanceBefore=q.balance,balanceAfter=after,actualDelta=after-q.balance})
   end)
   busy=false
   assert(applied,err)
   d.Mark(pid)
  end)
  local detail,refreshFailure
  if not good then
   -- Even a rejected external request must not put arbitrary payloads in a failure.
   local id=type(packet.CityID)=='number' and packet.CityID or nil
   local domain
   for _,def in ipairs(M.Domains)do if packet.Domain==def.id then domain=def.id;break end end
   detail=failure(why,pid,id,domain,attempt);why=detail.errorCode
  end
  if packet.Action=='CAPITAL_CONFIRM' and type(packet.CityID)=='number' and P.IsTestPlayer(pid)then
   local ok,v=pcall(d.Refresh,pid,packet.CityID,true)
   if ok then
    responseView=v
    if v and v.stage=='HELD' and detail then
     -- Keep the first useful failure through later held reads. Never clear Store protection.
     v.failure=v.failure and (v.failure.readPoint or v.failure.moneyAccepted~=nil) and v.failure or detail
     publish(pid,packet.CityID,v)
    end
   else
    -- A presentation failure cannot reverse a committed payment or mask an
    -- earlier transaction failure. Keep both outcomes with this request.
    local domain=good and packet.Domain or detail.contractDomain
    refreshFailure=failure(v,pid,packet.CityID,domain,{phase='CONFIRM_REFRESH'})
   end
  end
  local responseReason=good and 'CAPITAL_READY' or why
  if good and responseView then
   if responseView.stage=='HELD' or not responseView.canSign then
    responseReason=responseView.reason or 'CAPITAL_UNAVAILABLE'
   else
    for _,row in ipairs(responseView.domains or {})do
     if row.id==packet.Domain and not row.canSign then responseReason=row.reason end
    end
   end
  end
  d.lastRequest={token=packet.Token,owner=pid,city=packet.CityID,accepted=good,reason=responseReason,
   viewStage=responseView and responseView.stage,canSign=responseView and responseView.canSign,
   failure=detail,refreshFailure=refreshFailure}
  emit('CAPITAL_REQUEST',{owner=pid,city=packet.CityID,requestAction=packet.Action,requestAccepted=good,
   phase=attempt.phase,viewStage=responseView and responseView.stage,canSign=responseView and responseView.canSign,reason=responseReason})
  return good,good and nil or why
 end
 function d.Describe(pid,c)
  local v=d.views[key(pid,c:GetID())]
  if not v then return '资本投资：等待城市记录。'end
  local out={'资本投资｜'..title(c),'入口：城市生产列表 → 资本投资。'}
  if v.stage=='HELD'then out[#out+1]='资本投资已暂停，请在投资窗口查看原因并回传日志；刷新不会重新扣款。'end
  for _,def in ipairs(M.Domains)do
   local contract=v.contracts[def.id]
   if contract then
    local status={ACTIVE='执行中',SETTLED='已结算',TERMINATED='已终止',HELD='需核对金币回执',DEBIT_INTENT='确认中',DEBIT_CALLING='需核对扣款回执',CREDIT_INTENT='到期待结算',CREDIT_CALLING='需核对返还回执'}
    out[#out+1]=(Locale and Locale.Lookup and Locale.Lookup(def.nameKey) or def.kind)..'：'..(status[contract.stage] or contract.stage)..'；到期 T'..contract.due
   end
  end
  return table.concat(out,'\n')
 end
 local function hook(name,fn)local e=P.Field(Events,name);if e and e.Add then e.Add(fn)end end
 hook('LoadScreenClose',function()
  for pid in pairs(Players)do if P.IsTestPlayer(pid)then d.Reconcile(pid)end end
  flush()
 end)
 hook('PlayerTurnActivated',function(pid)if P.IsTestPlayer(pid)then d.Reconcile(pid);flush()end end)
 hook('GameCoreEventPublishComplete',flush)
 hook('CityTransfered',function(newOwner,newID,oldOwner)
  if type(oldOwner)=='number' and P.IsTestPlayer(oldOwner)then d.Reconcile(oldOwner)end
  if type(newOwner)=='number' and newOwner~=oldOwner and P.IsTestPlayer(newOwner)then d.Reconcile(newOwner)end
 end)
 for _,event in ipairs({'TreasuryChanged','PlayerTreasuryChanged','PlayerGoldChanged'})do hook(event,treasuryChanged)end
 store.RegisterExit('CapitalInvestment',function(c,loss)
  assert(store.IsExitTarget(c,loss),'CAPITAL_EXIT_UNCONFIRMED')
  store.RemoveOwned(c,loss,{SPCCapitalInvestment.ACCESS});d.Mark(loss.origin.owner)
 end)
 store.RegisterReturn('CapitalInvestment',function(pid,c)d.Mark(pid,c:GetID())end)
 store.RegisterDestruction('CapitalInvestment',function(pid,id,token)
  local k=key(pid,id)
  locks[token]=nil;known[k]=nil;quotes[k]=nil;publish(pid,id,nil)
  d.Reconcile(pid,token)
 end)
 return d
end
