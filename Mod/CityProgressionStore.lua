if not SPCIdentityEqual then include('IdentityEqual')end
local sameIdentity=SPCIdentityEqual.Same
if not SPCPropertyCell then include('PropertyCell')end
if not SPCRestructuringModel then include('RestructuringModel') end
if not SPCResearchTradition then include('ResearchTradition') end
if not SPCDialogueProjectModel then include('DialogueProjectModel') end
if not SPCEngineeringStudyModel then include('EngineeringStudyModel') end
if not SPCResearchManuscriptModel then include('ResearchManuscriptModel') end
if not SPCCommerceModel then include('CommerceModel') end
if not SPCCapitalInvestmentModel then include('CapitalInvestmentModel') end
if not SPCDevelopmentInvestmentModel then include('DevelopmentInvestmentModel') end
if not SPCStoreSubrecords then include('StoreSubrecords')end
if not SPCStoreDeferredLifecycle then include('StoreDeferredLifecycle')end
if not SPCStoreLifecycleRecovery then include('StoreLifecycleRecovery')end
if not SPCSafeCallbacks then include('SafeCallbacks')end
-- E2: bounded explicit city collection with isolated B103 lifecycle per record.
SPCCityProgressionStore={KEY='SPC_CITY_PROGRESSION_E2_V1',INDEX='SPC_PROGRESSION_INDEX_V3',RECORD='SPC_PROGRESSION_CITY_V3_'}
local conquestEvidence='CONQUEST+Initialized+Transfer'
-- Saved tags describe the event actually delivered. Resolve live reason values by name.
local peacefulEvidence={
 ['GIFT+Initialized+Transfer']='BY_GIFT',
 ['LIBERATION+Initialized+Transfer']='BY_LIBERATION',
 ['CULTURAL_IDENTITY+Initialized+Transfer']='BY_CULTURAL_IDENTITY',
}
local function peacefulReason(P,value)
 if type(value)~='number' then return nil end
 for evidence,name in pairs(peacefulEvidence)do
  if P.Field(CityTransferTypes,name)==value then return evidence end
 end
end
-- Plain bounded failure record for the isolated ownership probe. Production never
-- reads it; deleting the probe leaves every refusal and its control flow unchanged.
local function noteFailure(shared,stage,reason,x,y,detail)
 pcall(function()
  local t=shared.OwnershipFailures
  if type(t)~='table' then t={serial=0,rows={}};shared.OwnershipFailures=t end
  t.serial=t.serial+1 -- no clock read here: the probe stamps the turn when it emits
  -- Native errors carry a file:line: chain before the message; keep it whole (memory only).
  local text=tostring(reason):gsub('%[string "[^"]-([%w_]+%.lua)"%]','%1'):gsub('^.-[/\\]([%w_]+%.lua:%d+:)','%1')
  t.rows[#t.rows+1]={serial=t.serial,stage=stage,reason=text:sub(1,1000),x=x,y=y,detail=detail}
  if #t.rows>32 then table.remove(t.rows,1)end
 end)
end
-- The city's founder: the test player for a founding, the native original owner
-- captured at admission for an acquisition. Older admissions carry none.
local function founderOf(r)
 if r.schema==2 then return r.origin.owner end
 return r.acquisition and r.acquisition.founder
end
local destroyEvidence={['REMOVED+EMPTY_SITE']=true,['REMOVED+FOUNDED_SUCCESSOR']=true}
-- Every caller passes the committed record; FactChanges starts before the Store.
local function publishFact(shared,c,cause,r,investment,topic)
 local ok,err=pcall(function()
  local a=r.current or r.origin
  local kinds=topic and {'HISTORY'} or {'IDENTITY','POTENTIAL','ACTIVE'}
  shared.FactChanges.InvalidateCommitted(a.owner,a.cityID,kinds,topic)
  shared.FactChanges.Emit({owner=a.owner,cityID=a.cityID,
   reference=table.concat({a.owner,a.cityID,a.x,a.y,r.base.token},':'),
   revision=r.revision,cause=cause,kinds=kinds,topic=topic,
   investment=type(investment)=='function' and investment(a) or investment})
 end)
 if not ok then shared.PermanentWriteObserverError=tostring(err);SPCSafeCallbacks.Record(shared,'Store:fact-publish',err)end
end
-- Fixed pre-commit return duties; all unlisted marks run in the final phase.
local returnPhase={DistrictCompleteness=1,NetworkBridge=1,GreatWorkFacts=1,
 InvestmentAction=2,IndustrySupport=2,Dialogue=2,GreatWorkAdjacency=2,DevelopmentInvestment=2,
 CopyYields=2,StandardizationDiscount=2}
local function CreateProgressionRecord(P,shared,storage)
 local M=SPCCityIdentityRead;local cp=M.Copy;local R=SPCRestructuringModel
 local Deferred=SPCStoreDeferredLifecycle
 local d={exitStatus="NOT_CONFIRMED",exitErrors={}}
 local isolated={} -- session-only observations; original ability bytes remain in root
 local partialReputation -- plain bounded observation, never a copy of the saved history
 local isolationKeys={'expeditionInsights','researchTradition','dialogue','engineering','manuscript','capital','development','claimTimer','commerce','templateLifecycle'} -- fixed reviewed owner scope
 local isolationFields={};for _,key in ipairs(isolationKeys)do isolationFields[key]=SPCStoreSubrecords.Fields(key)end
 local root,fault,busy;local ready=false;local committing=false
 -- A pending saved duty uses the same private API/write protection as an opaque
 -- payload. It is evidence of skipped work, never proof of permanent corruption.
 local lossDuties={researchTradition=true,dialogue=true,engineering=true,manuscript=true,capital=true,development=true,claimTimer=true,commerce=true}
 local function pendingProtection(r,failures,reputationFailure)
  for key,e in pairs(r.deferredLifecycle and r.deferredLifecycle.entries or {})do
   if key=='commerce'and e.scope=='REPUTATION'and not failures.commerce then
    reputationFailure=reputationFailure or {state='ISOLATED',status='DEFERRED_LIFECYCLE',reason='CONFIRMED_OWNER_TRANSITION_PENDING'}
   else failures[key]=failures[key]or {state='ISOLATED',status='DEFERRED_LIFECYCLE',reason='CONFIRMED_OWNER_TRANSITION_PENDING'}end
  end
  return failures,reputationFailure
 end
 local function deferredSelection(returned)
  local wanted={}
  for _,key in ipairs(isolationKeys)do
   if isolated[key]and(lossDuties[key]or returned and key=='templateLifecycle')then wanted[key]=true end
  end
  if partialReputation and not wanted.commerce then wanted.commerce='REPUTATION'end
  return wanted
 end
 local function captureDeferred(n,returned)
  local wanted=deferredSelection(returned)
  if n.deferredLifecycle~=nil or next(wanted)then
   local previous=root;local turn=Game.GetCurrentGameTurn()
   assert(root==previous and n.revision==root.revision+(returned and 0 or 1),'DEFERRED_CAPTURE_SUPERSEDED')
   n.deferredLifecycle=Deferred[returned and 'Return'or'Loss'](n.deferredLifecycle,n,wanted,turn)
  end
 end
 -- Session-only, two bounded scalar summaries; never history or age authority.
 local timing={}
 local function noteTiming(name,before,value)
  local old=timing[name]
  timing[name]={count=math.min(2147483647,(old and old.count or 0)+1),from=before.cursor,to=value.cursor,
   reason=before.state=='UNKNOWN_INTERVAL'and '旧未知区间恢复'or '缺失可靠回合边界'}
 end
 function d.TimingDescribe()
  local rows={}
  for _,v in ipairs({{'research','科研'},{'commerce','商业'}})do local t=timing[v[1]];if t then
   rows[#rows+1]=v[2]..' '..t.count..'次，最近T'..t.from..'→T'..t.to..'（'..t.reason..'）'
  end end
  return #rows>0 and ('\n计龄跳过（本次加载）：'..table.concat(rows,'；')..'；未补计，持续出现请保留日志调查。')or ''
 end
 local exits,finished,attempts={},{},{};local exitBusy=false;local runningExit;local exitReads={}
 local exitTickets={} -- one opaque capability per registered exit/current loss; never saved
 local autoGeneration=exitTickets;local autoCount=0;local lastSiteTurn
 local returns={};local returnRevision=0;local returnBusy=false
 function d.RegisterReturn(name,fn)assert(not returns[name]);returns[name]=fn;returnRevision=returnRevision+1 end
 -- Fixed latest slot per native event; session-only evidence, never identity authority.
 local eventNames={'CityTransfered','CityConquered','CityAddedToMap','CityRemovedFromMap','CityInitialized','CityBuilt'}
 local nativeEvents={};local eventSequence=0
 local function errorText(why,fallback)
  local ok,text=pcall(tostring,why);return ok and type(text)=='string'and text or fallback
 end
 local foreignSeen=false;local transition;local transitionFault;local conquest;local foundation;local firstTransitionFault
 local successor -- session-only add/initialize run on the site after an ACTIVE removal
 local endTenure,hop,resetChain -- defined beside reconcile
 local function observe(name,...)
  if not root then return end
  eventSequence=eventSequence+1
  local row={sequence=eventSequence,turn=Game.GetCurrentGameTurn(),argc=select('#',...)}
  for i=1,math.min(6,row.argc)do
   local v=select(i,...);local t=type(v)
   if t=='number' or t=='boolean' then row[i]=v else row[i]=t=='nil' and 'nil' or '<'..t..'>' end
  end
  nativeEvents[name]=row
 end
 local kinds={RESEARCH=true,CULTURE=true,INDUSTRY=true,COMMERCE=true}
 local function same(a,b)
  if type(a)~=type(b) then return false end;if type(a)~='table' then return a==b end
  for k,v in pairs(a) do if not same(v,b[k]) then return false end end
  for k in pairs(b) do if a[k]==nil then return false end end;return true
 end
 -- Configuration projections never replace the storage old value or saved reputation.
 local function commerceProjection(r)
  if not partialReputation then return r.commerce end -- existing outer copy/comparison policy
  local value={};for key,v in pairs(r.commerce)do if key~='reputation'then value[key]=v end end
  return cp(value) -- do not copy an unusable archive into a disposable read projection
 end
 local function commerceMerge(value,r)
  if not partialReputation then return value end
  local out=cp(value);out.reputation=cp(r.commerce.reputation);return out
 end
 local function commerceTransition(r,method,...)
  return commerceMerge(SPCCommerceModel[method](commerceProjection(r),...),r)
 end
 local function ref(c)return {owner=c:GetOwner(),cityID=c:GetID(),x=c:GetX(),y=c:GetY()}end
 local function validTransition(proof,loss,current,evidence)
  if type(proof)~='table' or not loss or not same(proof.from,loss.target)
   or not same(proof.to,current) or type(proof.turn)~='number' or proof.turn<0 or proof.turn%1~=0 then return false end
  local r,a,i,t=proof.removed,proof.added,proof.initialized,proof.transferred
  if not (type(r)=='number' and type(a)=='number' and type(i)=='number' and type(t)=='number'
   and r>=1 and r%1==0 and a%1==0 and i%1==0 and t%1==0 and r<a and a<i and i<t) then return false end
  if peacefulEvidence[evidence] then
   local b=proof.foundation
   return proof.version==3 and proof.conquest==nil and type(b)=='table' and same(b.to,current)
    and b.turn==proof.turn and type(b.sequence)=='number' and b.sequence>=1 and b.sequence%1==0 and b.sequence<r
  end
  if evidence~='NATIVE_TRANSITION_V1' or (proof.version~=1 and proof.version~=2) then return false end
  if proof.version==2 then
   local c,b=proof.conquest,proof.foundation
   if type(c)~='table' or type(b)~='table' or c.fromOwner~=loss.target.owner or not same(c.to,current)
    or not same(b.to,current) or c.turn~=proof.turn or b.turn~=proof.turn then return false end
   local cs,bs=c.sequence,b.sequence
   return type(cs)=='number' and type(bs)=='number' and cs>=1 and bs>=1 and cs%1==0 and bs%1==0 and cs<r and bs<t
  end
  return true
 end
 -- Masking an unavailable ability must not hide this original base invariant.
 local function unassignedTemplates(r)
  if r.progression=='UNASSIGNED'then
   assert(r.templates==nil,'STORE_UNASSIGNED')
  end
 end
 local function validate(r)
  assert(type(r)=='table' and (r.schema==2 or r.schema==3) and (r.stage=='ACTIVE' or r.stage=='HELD_TRANSFER' or r.stage=='DESTROYED')
   and type(r.revision)=='number' and r.revision>=1 and r.revision%1==0,'STORE_SCHEMA')
  assert(type(r.origin)=='table' and type(r.base)=='table','STORE_SCOPE')
  if r.schema==2 then
  local f=r.founding
  assert(type(f)=='table' and f.evidence=='FOUND_CITY+Initialized' and same(f.reference,r.origin)
   and type(f.unitID)=='number' and f.unitID>=0 and f.unitID%1==0 and type(f.reason)=='number'
   and f.reason==f.reason and math.abs(f.reason)<math.huge and f.turn==r.base.foundationTurn,'STORE_FOUNDATION')
  else
   local f=r.acquisition
   assert(type(f)=='table' and (f.evidence==conquestEvidence or peacefulEvidence[f.evidence]) and same(f.reference,r.origin)
    and type(f.oldOwner)=='number' and f.oldOwner>=0 and f.oldOwner%1==0 and f.oldOwner~=r.origin.owner
    and f.turn==r.base.foundationTurn and type(f.legacySet)=='table','STORE_ACQUISITION')
   assert(f.founder==nil or type(f.founder)=='number' and f.founder>=0 and f.founder%1==0,'STORE_ACQUISITION_FOUNDER')
   local c,a,i,t=f.conquered,f.added,f.initialized,f.transferred
   assert(type(a)=='number' and type(i)=='number' and type(t)=='number'
    and a>=1 and a%1==0 and i%1==0 and t%1==0 and a<i and i<t,'STORE_ACQUISITION_ORDER')
   if f.evidence==conquestEvidence then
    assert(type(c)=='number' and c>=1 and c%1==0 and c<a,'STORE_ACQUISITION_ORDER')
   else assert(c==nil,'STORE_ACQUISITION_ORDER') end
   local n=0;for k,v in pairs(f.legacySet)do assert(kinds[k] and v==true,'STORE_LEGACY_SET');n=n+1 end
   assert(f.mode==(n>0 and 'LEGACY_CLAIM' or 'FIRST_COMPLETION'),'STORE_ACQUISITION_MODE')
   if f.mode=='LEGACY_CLAIM' and r.progression=='SPECIALIZED' then
    local a=r.claim
    assert(type(a)=='table' and a.version==1 and a.kind==r.base.specialization and f.legacySet[a.kind]
     and a.project=='PROJECT_SPC_CLAIM_'..a.kind and a.token==r.base.token and same(a.reference,r.origin)
     and a.turn==r.base.first.turn and a.turn>=f.turn,'CLAIM_RECEIPT_INVALID')
   else assert(r.claim==nil,'CLAIM_UNEXPECTED_RECEIPT')end
  end
  assert(r.completionError==nil or type(r.completionError)=='string','STORE_FRESH_STAGE')
  if r.progression=='UNASSIGNED' then
   assert(r.base.specialization=='NONE' and r.base.potential==0 and r.base.first==nil
    and r.investment==nil and r.templates==nil and r.currentFirst==nil,'STORE_UNASSIGNED')
  else assert(r.progression=='SPECIALIZED' and kinds[r.base.specialization] and r.base.potential==1,'STORE_SCOPE')end
  if r.restructuring then R.Validate(r.restructuring,r)end
  if r.deferredLifecycle~=nil then Deferred.Validate(r.deferredLifecycle,r)end
  SPCStoreSubrecords.Validate(r,'PROFESSION',same)
  if r.ownerChanges~=nil then assert(type(r.ownerChanges)=='number' and r.ownerChanges>=0 and r.ownerChanges%1==0,'CAPITAL_OWNER_HISTORY_INVALID')end
  if r.institutionTurns~=nil then
   assert(type(r.institutionTurns)=='table','INSTITUTION_HISTORY_INVALID')
   for level,turn in pairs(r.institutionTurns)do
    assert(type(level)=='number' and level>=2 and level<=4 and level%1==0 and type(turn)=='number'
     and turn>=r.base.first.turn and turn%1==0,'INSTITUTION_HISTORY_INVALID')
   end
  end
  SPCStoreSubrecords.Validate(r,'EPISODES',same)
  -- Reuse the established bounded structural validator; live pending debit is checked
  -- by EffectiveFacts and InvestmentAction, not interpreted as a fresh import.
  local inv=cp(r.investment);if inv then inv.pending=nil end
  local v={TOKEN=r.base.token,JOURNAL=r.base,FLOW={schema=1,owner=r.base.owner,cityID=r.base.cityID,
   x=r.base.x,y=r.base.y,token=r.base.token,revision=1,stage='DONE',facts=r.base,target=r.base},INVEST=inv,TEMPLATES=r.templates}
  assert(M.Preview({ref=r.origin,values=v,ledger=r.binding}).state=='LOCAL_CANDIDATE','STORE_RECORD_INVALID')
  if r.current then
   assert((r.returnEvidence=='CityTransfered+original_binding' or validTransition(r.returnProof,r.lastLoss,r.current,r.returnEvidence)) and r.lastLoss and same(r.lastLoss.origin,r.origin)
    and r.lastLoss.target.owner~=r.origin.owner
    and r.current.owner==r.origin.owner and type(r.current.cityID)=='number' and r.current.cityID>=0 and r.current.cityID%1==0
    and r.current.x==r.origin.x and r.current.y==r.origin.y,'STORE_CURRENT_REFERENCE')
   if r.progression=='UNASSIGNED' then assert(r.currentFirst==nil,'STORE_UNASSIGNED_ANCHOR')
   else assert(type(r.currentFirst)=='table' and r.currentFirst.turn==r.base.first.turn
    and r.currentFirst.type==r.base.first.type and type(r.currentFirst.districtID)=='number','STORE_CURRENT_FIRST')end
  end
  if r.loss then
   assert((r.stage=='HELD_TRANSFER' or r.stage=='DESTROYED') and same(r.loss.origin,r.origin) and r.loss.evidence=='CityTransfered+live_reference'
    and type(r.loss.target)=='table' and type(r.loss.target.owner)=='number' and r.loss.target.owner>=0
    and r.loss.target.owner~=r.origin.owner and type(r.loss.target.cityID)=='number'
    and r.loss.target.x==r.origin.x and r.loss.target.y==r.origin.y,'STORE_LOSS_EVIDENCE')
   local m=r.loss.removed
   assert(m==nil or type(m)=='table' and type(m.turn)=='number' and m.turn>=0 and m.turn%1==0,'STORE_LOSS_REMOVAL')
   local hops=r.loss.hops
   if hops~=nil then
    assert(type(hops)=='table' and #hops>=1 and #hops<=64,'STORE_LOSS_HOPS')
    for i,h in ipairs(hops)do
     assert(type(h)=='table' and type(h.from)=='table' and type(h.to)=='table' and h.to.owner~=r.origin.owner
      and h.to.x==r.origin.x and h.to.y==r.origin.y and type(h.turn)=='number' and h.turn%1==0
      and (h.evidence==conquestEvidence or peacefulEvidence[h.evidence])
      and (i==1 or same(h.from,hops[i-1].to)),'STORE_LOSS_HOPS')
    end
    assert(same(hops[#hops].to,r.loss.target),'STORE_LOSS_HOPS')
   end
  end
  if r.stage=='DESTROYED' then
   local x=r.destroyed
   assert(type(x)=='table' and destroyEvidence[x.evidence] and type(x.turn)=='number' and x.turn>=0 and x.turn%1==0
    and type(x.from)=='table' and x.from.x==r.origin.x and x.from.y==r.origin.y
    and (x.successor==nil)==(x.evidence=='REMOVED+EMPTY_SITE'),'STORE_DESTROYED_EVIDENCE')
  else assert(r.destroyed==nil,'STORE_DESTROYED_EVIDENCE')end
  assert(r.referenceInvalidated==nil or r.referenceInvalidated==true,'STORE_REFERENCE_INVALIDATION')
 end
 -- Called by every old writer before entering player-wide error/repair handling.
 function d.Owns(c)
  if not ready then return true end -- unreadable root: never assume legacy authority
  if not root then return false end
  if type(root)~='table' or type(root.origin)~='table' then return true end
  local r=root.origin
  return c and c:GetX()==r.x and c:GetY()==r.y or false -- old cityID may be reused elsewhere
 end
 function d.IsRecaptured(c)return root and root.current~=nil and d.Owns(c) or false end
 -- Pure training refresh provenance. This does not grant admission or read native state.
 local bindingObservation,bindingOwner,bindingCity,bindingX,bindingY,bindingToken,bindingChanges
 local factObservation,factOwner,factCity,factX,factY,factToken,factIssuer,factSerial,factInput
 local function trainingReference(a)
  return tostring(a.owner)..':'..tostring(a.cityID)..':'..tostring(a.x)..':'..tostring(a.y)
 end
 local bindingTicket
 function d.BeginTrainingBindingObservation(pid,id,x,y,token)
  if not ready or fault or committing or not root or not root.base then return nil end
  local a=root.current or root.origin
  if not a or a.owner~=pid or a.cityID~=id or a.x~=x or a.y~=y or root.base.token~=token then return nil end
  bindingOwner,bindingCity,bindingX,bindingY,bindingToken=pid,id,x,y,token
  bindingChanges=root.ownerChanges or 0;bindingObservation='READING';bindingTicket={};return bindingTicket
 end
 function d.FinishTrainingBindingObservation(ticket,ok,value)
  if not ticket or not sameIdentity(ticket,bindingTicket)then return false end
  bindingTicket=nil
  local a=root and(root.current or root.origin)
  if not ready or fault or committing or not a or not root.base or a.owner~=bindingOwner or a.cityID~=bindingCity
   or a.x~=bindingX or a.y~=bindingY or root.base.token~=bindingToken or(root.ownerChanges or 0)~=bindingChanges then bindingObservation='UNOBSERVED';return false end
  bindingObservation=not ok and 'UNAVAILABLE'or value==nil and 'ABSENT'or value==bindingToken and 'MATCH'or 'MISMATCH'
  return true
 end
 local function binding(c,a)
  -- Optional observation cannot mask the authoritative read, including lookup failures.
  local observed,ticket=pcall(function()return d.BeginTrainingBindingObservation(a.owner,a.cityID,a.x,a.y,root and root.base and root.base.token)end)
  local ok,value=pcall(c.GetProperty,c,M.Keys.TOKEN) -- the original single read
  if observed then pcall(function()d.FinishTrainingBindingObservation(ticket,ok,value)end)end
  if not ok then error(value,0)end -- same exception/UNKNOWN protection, never reset history
  return value
 end
 function d.ObserveTrainingFacts(pid,id,x,y,token,state,issuer,serial,input)
  -- Serial, state and input come from EffectiveFacts and are trusted by contract;
  -- only the issuing session identity and freshness are checked here.
  if shared.EffectiveFacts.TrainingObservationIssuer~=issuer then return false end
  if not ready or fault or committing or not root or not root.base then return false end
  local a=root.current or root.origin
  if not a or a.owner~=pid or a.cityID~=id or a.x~=x or a.y~=y or root.base.token~=token then return false end
  if factIssuer==issuer and factSerial and serial<=factSerial then return false end
  factOwner,factCity,factX,factY,factToken=pid,id,x,y,token
  factObservation,factIssuer,factSerial,factInput=state,issuer,serial,input
  return true
 end
 function d.TrainingInputStamp(pid,id,x,y)
  if not ready or fault then return 'WORKER_UNAVAILABLE'end
  if committing then return 'WORKER_COMMITTING'end
  local r=root;local a=r and(r.current or r.origin)
  if not r then return 'UNAVAILABLE'end
  local reference=trainingReference(a)
  if a.owner~=pid or a.cityID~=id or a.x~=x or a.y~=y then return 'REFERENCE_MISMATCH'end
  local token=r.base.token
  local observed=bindingOwner==a.owner and bindingCity==a.cityID and bindingX==a.x and bindingY==a.y
   and bindingToken==token and bindingChanges==(r.ownerChanges or 0)and bindingObservation or 'UNOBSERVED'
  local rest=r.restructuring;local inv
  if rest then inv=rest.investment else inv=r.investment end
  local pending=inv and inv.pending~=nil or false
  local service=shared.EffectiveFacts
  local facts=service and service.TrainingObservationIssuer==factIssuer and factOwner==a.owner and factCity==a.cityID
   and factX==a.x and factY==a.y and factToken==token and factObservation or 'FACTS_UNOBSERVED'
  local identity=rest and rest.identity or r.base.specialization
  local potential=rest and rest.potential or r.base.potential
  local core=table.concat({ready and 'READY'or 'NOT_READY',fault and 'FAILED'or 'READABLE',committing and 'COMMITTING'or 'IDLE',
   tostring(r.stage),tostring(r.progression),r.referenceInvalidated and 'REMOVED'or 'PRESENT',r.completionError and 'COMPLETION_HELD'or 'COMPLETE_READABLE',
   #token..':'..token,reference,pending and 'INVESTMENT_PENDING'or 'INVESTMENT_IDLE',rest and tostring(rest.phase)or 'NO_RESTRUCTURING',
   tostring(identity),tostring(potential),tostring(inv and inv.revision or 1),tostring(rest and rest.serial),tostring(r.ownerChanges or 0)},'|')
  return core..'|'..observed..'|'..facts..(facts~='FACTS_UNOBSERVED'and factInput and ':'..factInput or ''),core
 end
 -- Pure reference/write witness only; each ability still owns its qualification.
 local function currentCarrierScope(pid,id,x,y,token)
  if not ready or fault or committing or not root or root.stage~='ACTIVE'or root.referenceInvalidated or root.completionError then return nil end
  local a=root.current or root.origin;local b=root.base
  if not a or not b or a.owner~=pid or a.cityID~=id or a.x~=x or a.y~=y or b.token~=token then return nil end
  return root,b
 end
 function d.CarrierReferenceStamp(pid,id,x,y,token)
  local value,b=currentCarrierScope(pid,id,x,y,token);if not value then return nil end
  local r=value.restructuring
  return table.concat({pid,id,x,y,#token..':'..token,value.ownerChanges or 0,r and r.serial or 0,
   r and r.phase or 'NO_RESTRUCTURING',r and r.identity or b.specialization,r and r.potential or b.potential},'|')
 end
 local function active(pid,c)
  storage.Check()
  assert(ready and not fault and root and root.stage=='ACTIVE','PROGRESSION_HELD')
  local allowed=P.IsTestPlayer(pid)and pid==root.origin.owner
  local current=allowed and ref(c)or nil
  assert(allowed and same(current,root.current or root.origin),'PROGRESSION_REFERENCE_CHANGED')
  -- Protect observer lookup, callback and error publication as one non-authoritative edge.
  -- Restricted game Lua need not expose raw helpers; never patch globals to supply them.
  pcall(function()
   local facts=shared.EffectiveFacts
   if facts and facts.NoteTrainingReference then
    local good,why=pcall(facts.NoteTrainingReference,c,current,root.base.token)
    if type(facts)=='table'then facts.trainingReferenceObservationError=not good and 'TRAINING_REFERENCE_NOTE_FAILED'or nil end
    if not good then SPCSafeCallbacks.Record(shared,'Store:training-reference',why)end
   end
  end)
  assert(not root.referenceInvalidated,'PROGRESSION_REFERENCE_REMOVED')
  assert(not root.completionError,root.completionError)
  if root.schema>=2 and not root.current then assert(binding(c,current)==root.base.token,'PROGRESSION_BINDING_UNAVAILABLE')end
  if root.current then
   local token=binding(c,current)
   if root.returnEvidence=='NATIVE_TRANSITION_V1' or peacefulEvidence[root.returnEvidence] then
    assert(validTransition(root.returnProof,root.lastLoss,root.current,root.returnEvidence) and (token==nil or token==root.base.token),'PROGRESSION_BINDING_CONFLICT')
   else assert(token==root.base.token,'PROGRESSION_BINDING_UNAVAILABLE')end
  end
  return root
 end
 local function projected(r,v,investment)
  v=cp(v);if not v or not r.current then return v end
  local a=investment and v.anchor or v;a.cityID=r.current.cityID;if not r.restructuring then a.first=cp(r.currentFirst)end
  return v
 end
 -- History reads reuse the established city token; they cannot enroll AI cities.
 function d.HistoricalReference(c)
  active(c:GetOwner(),c) -- supported-owner authority only; no AI history reader
  return {token=root.base.token,foundationTurn=root.base.foundationTurn,
   founded=root.schema==2,owner=c:GetOwner(),cityID=c:GetID(),x=c:GetX(),y=c:GetY()}
 end
 -- Readiness identity for the existing lawful Industry-entry reconciliation.
 -- Separate from HistoricalReference: callers storing unit bindings keep that schema.
 function d.IndustryHistoryStamp(c)
  local r=active(c:GetOwner(),c)
  return {token=r.base.token,x=r.origin.x,y=r.origin.y,ownerChanges=r.ownerChanges or 0,
   industryEpoch=r.restructuring and r.restructuring.serial or 0}
 end
 function d.Base(pid,c)
  assert(not committing,'IDENTITY_COMMIT_IN_PROGRESS');local r=active(pid,c);local b=projected(r,R.Current(r),false)
  return b,d.CarrierReferenceStamp(b.owner,b.cityID,b.x,b.y,b.token)
 end
 function d.FactStamp(pid,c)
  assert(not committing,'IDENTITY_COMMIT_IN_PROGRESS');local r=active(pid,c)
  return table.concat({r.base.token,r.revision},':')
 end
 function d.Investment(pid,c)assert(not committing,'IDENTITY_COMMIT_IN_PROGRESS');local r=active(pid,c);local _,i=R.Current(r);return projected(r,i,true)end
 local noRecovery={}
 local recoveryCapability={} -- private: no API accepts or returns it
 local commerceExitCapability={} -- one synchronous lawful business transition,not a repair API
 local function recoveryPermit(nextValue,permit)
  if not permit then return noRecovery end
  if permit.capability==commerceExitCapability then
   assert(root==permit.previous and nextValue==permit.candidate and not committing
    and partialReputation and not isolated.commerce,'COMMERCE_EXIT_SUPERSEDED')
   local b=R.Current(root);local rest=nextValue.restructuring
   assert(b.specialization=='COMMERCE'and rest and rest.phase=='REALLOCATING'and rest.previous=='COMMERCE'
    and same(rest,permit.transition)and nextValue.revision==root.revision+1,'COMMERCE_EXIT_UNCONFIRMED')
   R.Validate(rest,nextValue)
   assert(nextValue.commerceKnown==true and same(nextValue.commerce,SPCCommerceModel.Exit(commerceProjection(root))),
    'COMMERCE_EXIT_VALUE_CHANGED')
   local evidence=root.deferredLifecycle
   local witness=Deferred.Entry(evidence,'commerce',root)
   if witness then
    assert(witness.scope=='REPUTATION','COMMERCE_EXIT_DEFERRED_SCOPE_CHANGED')
    evidence=Deferred.Clear(evidence,'commerce',witness,root)
   end
   assert(same(evidence,nextValue.deferredLifecycle),'COMMERCE_EXIT_DEFERRED_CHANGED')
   return {commerce=true}
  end
  assert(permit.capability==recoveryCapability and root==permit.previous and not committing,'DEFERRED_RECOVERY_SUPERSEDED')
  assert(nextValue.revision==root.revision+1,'DEFERRED_RECOVERY_REVISION_CHANGED')
  local evidence=root.deferredLifecycle;local released,fields={},{}
  for _,plan in ipairs(permit.plans)do
   assert(not released[plan.key],'DEFERRED_RECOVERY_DUPLICATE')
   evidence=Deferred.Clear(evidence,plan.key,plan.witness,root)
   released[plan.key]=true
   for _,field in ipairs(isolationFields[plan.key])do fields[field]=true
    if plan.remove[field]then assert(nextValue[field]==nil,'DEFERRED_RECOVERY_VALUE_CHANGED')
    elseif plan.set[field]~=nil then assert(same(nextValue[field],plan.set[field]),'DEFERRED_RECOVERY_VALUE_CHANGED')
    else assert(same(nextValue[field],root[field]),'DEFERRED_RECOVERY_VALUE_CHANGED')end
   end
   if plan.witness.scope=='REPUTATION'then
    local a,b=cp(nextValue.commerce),cp(root.commerce);a.reputation=nil;b.reputation=nil
    assert(same(a,b),'DEFERRED_RECOVERY_CONFIGURATION_CHANGED')
   end
  end
  assert(next(released)and same(evidence,nextValue.deferredLifecycle),'DEFERRED_RECOVERY_CLEAR_CHANGED')
  fields.revision=true;fields.deferredLifecycle=true
  for k,v in pairs(root)do if not fields[k]then assert(same(v,nextValue[k]),'DEFERRED_RECOVERY_PARENT_CHANGED')end end
  for k,v in pairs(nextValue)do if not fields[k]then assert(same(v,root[k]),'DEFERRED_RECOVERY_PARENT_CHANGED')end end
  return released
 end
 local function save(nextValue,observeFailure,permit)
  assert(not fault,'STORE_WRITE_HELD')
  local released=recoveryPermit(nextValue,permit)
  if root and root.deferredLifecycle then for key in pairs(root.deferredLifecycle.entries)do
   assert(released[key]or nextValue.deferredLifecycle and nextValue.deferredLifecycle.entries[key],'DEFERRED_CLEAR_REQUIRES_RECOVERY')
  end end
  if next(isolated)or partialReputation then
   -- Normalize before comparison: metatable fallback cannot forge preservation.
   local checked=cp(nextValue);unassignedTemplates(checked)
   for _,key in ipairs(isolationKeys)do if isolated[key]and not released[key]then
    for _,field in ipairs(isolationFields[key])do
     assert(root and same(checked[field],root[field]),'ISOLATED_SUBRECORD_CANNOT_CHANGE_'..field)
     checked[field]=nil
    end
   end end
   if partialReputation and not released.commerce then
    assert(not isolated.commerce and type(checked.commerce)=='table','COMMERCE_PARTIAL_SCOPE_CHANGED')
    assert(same(checked.commerce.reputation,root.commerce.reputation)and same(checked.commerceKnown,root.commerceKnown),'ISOLATED_REPUTATION_CANNOT_CHANGE')
    checked.commerce.reputation=nil;checked.commerceKnown=true -- validation projection only; never saved
   end
   validate(checked) -- complete base and all remaining abilities remain strict
  else validate(nextValue)end
  local previous=root;local nextRoot=cp(nextValue)
  local facts=shared.EffectiveFacts;local ticket=facts and facts.BeginWrite and facts.BeginWrite('STORE_COMMIT')
  root=nextRoot -- protect target before engine callbacks, after the read barrier
  committing=true
  local ok,err=pcall(storage.Write,previous,nextValue,observeFailure)
  committing=false
  if not ok then fault=errorText(err,'STORE_WRITE_FAILED')end
  if ticket then facts.EndWrite(ticket)end
  if not ok then error(fault)end
  if permit and(root~=nextRoot or fault)then
   fault=fault or (permit.capability==commerceExitCapability and 'COMMERCE_EXIT_SUPERSEDED_DURING_WRITE'or 'DEFERRED_RECOVERY_SUPERSEDED_DURING_WRITE');error(fault)
  end
  for key in pairs(released)do isolated[key]=nil;if key=='commerce'then partialReputation=nil end end
 end
 -- Dialogue history shares the existing record's commit/readback and failure boundary.
 function d.DialogueState(pid,c)
  local r=active(pid,c);assert(not isolated.dialogue,'DIALOGUE_HISTORY_ISOLATED')
  return cp({value=r.dialogue,token=r.base.token,reference=r.current or r.origin})
 end
 function d.WriteDialogue(pid,c,old,value)
  local r=active(pid,c);assert(not isolated.dialogue,'DIALOGUE_HISTORY_ISOLATED');assert(same(r.dialogue,old),'DIALOGUE_HISTORY_STALE')
  assert(value~=nil,'DIALOGUE_HISTORY_CANNOT_DELETE');SPCDialogueProjectModel.Validate(value,r)
  if same(old,value)then return end
  local n=cp(r);n.dialogueKnown=true;n.dialogue=cp(value);n.revision=n.revision+1;save(n)
  for era in pairs(value.used or {})do if not (old and old.used and old.used[era])then
   publishFact(shared,c,'DIALOGUE_COMMITTED',n,nil,'DIALOGUE');break
  end end
 end
 -- B241 APIs never expose an optimistic candidate during a native setter.
 function d.CapitalState(pid,c)
  assert(not committing,'CAPITAL_COMMIT_IN_PROGRESS');local r=active(pid,c);assert(not isolated.capital,'CAPITAL_HISTORY_ISOLATED')
  return {value=SPCCapitalInvestmentModel.Decode(r.capital),token=r.base.token}
 end
 function d.WriteCapital(pid,c,old,value,observeFailure)
  assert(not committing,'CAPITAL_COMMIT_IN_PROGRESS');local r=active(pid,c);assert(not isolated.capital,'CAPITAL_HISTORY_ISOLATED')
  assert(same(SPCCapitalInvestmentModel.Decode(r.capital),old),'CAPITAL_HISTORY_STALE')
  assert(value~=nil,'CAPITAL_HISTORY_CANNOT_DELETE');SPCCapitalInvestmentModel.Validate(value)
  if same(old,value)then return end
  local n=cp(r);n.capitalKnown=true;n.capital=SPCCapitalInvestmentModel.Encode(value);n.revision=n.revision+1;save(n,observeFailure)
 end
 function d.CapitalReference()
  storage.Check();assert(not committing and ready and not fault and root,'CAPITAL_REFERENCE_UNAVAILABLE')
  local a=root.loss and root.loss.target or root.current or root.origin
  return {owner=a.owner,cityID=a.cityID,x=a.x,y=a.y,token=root.base.token,changes=root.ownerChanges or 0,stage=root.stage,identity=R.Current(root).specialization}
 end
 function d.DevelopmentState(pid,c)
  assert(not committing,'DEVELOPMENT_COMMIT_IN_PROGRESS');local r=active(pid,c);assert(not isolated.development,'DEVELOPMENT_HISTORY_ISOLATED')
  return {value=SPCDevelopmentInvestmentModel.Decode(r.development),token=r.base.token}
 end
 function d.WriteDevelopment(pid,c,old,value,observeFailure)
  assert(not committing,'DEVELOPMENT_COMMIT_IN_PROGRESS');local r=active(pid,c);assert(not isolated.development,'DEVELOPMENT_HISTORY_ISOLATED')
  assert(same(SPCDevelopmentInvestmentModel.Decode(r.development),old),'DEVELOPMENT_HISTORY_STALE')
  assert(value~=nil,'DEVELOPMENT_HISTORY_CANNOT_DELETE');SPCDevelopmentInvestmentModel.Validate(value)
  if same(old,value)then return end
  local n=cp(r);n.developmentKnown=true;n.development=SPCDevelopmentInvestmentModel.Encode(value);n.revision=n.revision+1;save(n,observeFailure)
 end
 function d.VisitDevelopment(pid,fn)
  storage.Check();assert(ready and not fault and root,'DEVELOPMENT_HISTORY_UNAVAILABLE')
  if root.origin.owner~=pid then return end
  assert(not isolated.development,'DEVELOPMENT_HISTORY_ISOLATED')
  assert(not root.developmentKnown or root.development,'DEVELOPMENT_HISTORY_UNAVAILABLE')
  if root.development then fn(SPCDevelopmentInvestmentModel.Decode(root.development),d.CapitalReference())end
 end
 function d.InstitutionHistory(pid,c)
  assert(not committing,'CAPITAL_COMMIT_IN_PROGRESS');local r=active(pid,c)
  if r.restructuring then return cp(r.restructuring.institutions[r.restructuring.identity] or {})end
  local times=cp(r.institutionTurns or {});times[1]=r.base.first and r.base.first.turn
  -- These existing first-P4 receipts prove a historical time; never use load time.
  if times[4]==nil and not isolated.researchTradition and r.researchTradition then times[4]=r.researchTradition.start end
  if times[4]==nil and not isolated.commerce and not partialReputation and r.commerce and r.commerce.reputation then times[4]=r.commerce.reputation.start end
  return times
 end
 function d.VisitCapital(pid,fn)
  if not root or root.origin.owner~=pid then return end
  assert(not isolated.capital,'CAPITAL_HISTORY_ISOLATED')
  if not root.capital then return end
  local reference=d.CapitalReference();fn(SPCCapitalInvestmentModel.Decode(root.capital),reference)
 end
 -- Engineering owns its business schema; Store owns exact city persistence and
 -- confirmed-loss cancellation. No candidate L escapes native write callbacks.
 function d.EngineeringState(pid,c)
  assert(not committing,'EST_COMMIT_IN_PROGRESS')
  local r=active(pid,c);assert(not isolated.engineering,'EST_HISTORY_ISOLATED')
  return cp({value=r.engineering,token=r.base.token,reference=r.current or r.origin})
 end
 function d.WriteEngineering(pid,c,old,value)
  assert(not committing,'EST_COMMIT_IN_PROGRESS')
  local r=active(pid,c);assert(not isolated.engineering,'EST_HISTORY_ISOLATED');assert(same(r.engineering,old),'EST_HISTORY_STALE')
  assert(value~=nil,'EST_HISTORY_CANNOT_DELETE');SPCEngineeringStudyModel.Validate(value,r)
  if same(old,value)then return end
  local n=cp(r);n.engineeringKnown=true;n.engineering=cp(value);n.revision=n.revision+1;save(n)
  if value.L>(old and old.L or 0)then publishFact(shared,c,'ENGINEERING_COMMITTED',n,nil,'ENGINEERING')end
 end
 -- D0068 研究手稿 attempt and Prepared state; same persistence/loss boundary.
 function d.ManuscriptState(pid,c)
  assert(not committing,'RMS_COMMIT_IN_PROGRESS')
  local r=active(pid,c);assert(not isolated.manuscript,'RMS_RECORD_ISOLATED')
  return cp({value=r.manuscript,token=r.base.token,reference=r.current or r.origin})
 end
 function d.WriteManuscript(pid,c,old,value)
  assert(not committing,'RMS_COMMIT_IN_PROGRESS')
  local r=active(pid,c);assert(not isolated.manuscript,'RMS_RECORD_ISOLATED');assert(same(r.manuscript,old),'RMS_RECORD_STALE')
  assert(value~=nil,'RMS_RECORD_CANNOT_DELETE');SPCResearchManuscriptModel.Validate(value,r)
  if same(old,value)then return end
  local n=cp(r);n.manuscriptKnown=true;n.manuscript=cp(value);n.revision=n.revision+1;save(n)
 end
 -- Commerce configuration shares the existing per-record failure boundary.
 -- Reputation is written only by proven P4 admission/turn/ownership transitions.
 function d.CommerceState(pid,c)
  assert(not committing,'COMMERCE_COMMIT_IN_PROGRESS')
  local r=active(pid,c);assert(not isolated.commerce,'COMMERCE_HISTORY_ISOLATED')
  local input=SPCCommerceModel.ReputationInput(r.commerce,r,partialReputation,
   r.deferredLifecycle and r.deferredLifecycle.entries.commerce)
  return cp({value=commerceProjection(r),token=r.base.token,reference=r.current or r.origin,
   reputationKnown=not partialReputation,reputationInput=input})
 end
 function d.WriteCommerce(pid,c,old,value)
  assert(not committing,'COMMERCE_COMMIT_IN_PROGRESS')
  local r=active(pid,c);assert(not isolated.commerce,'COMMERCE_HISTORY_ISOLATED')
  if partialReputation then old=cp(old);value=cp(value)end
  assert(same(commerceProjection(r),old),'COMMERCE_HISTORY_STALE')
  assert(value~=nil,'COMMERCE_HISTORY_CANNOT_DELETE');SPCCommerceModel.Validate(value,r)
  assert(R.Current(r).specialization=='COMMERCE'and value.owner==pid,'COMMERCE_IDENTITY_CHANGED')
  if partialReputation then assert(value.reputation==nil,'COMMERCE_REPUTATION_ISOLATED')
  else assert(same(old and old.reputation,value.reputation),'COMMERCE_REPUTATION_STORE_OWNED')end
  if same(old,value)then return end
  local n=cp(r);if not partialReputation then n.commerceKnown=true end
  n.commerce=cp(commerceMerge(value,r));n.revision=n.revision+1;save(n)
  publishFact(shared,c,'COMMERCE_COMMITTED',n,nil,'COMMERCE')
 end
 function d.TickCommerce(pid,turn)
  if not ready or fault or not root or root.origin.owner~=pid or not root.commerce or isolated.commerce or partialReputation or root.stage~='ACTIVE' then return end
  if not SPCCommerceModel.IsStandardSpeed()then return end
  local t=root.commerce.reputation
  if R.Current(root).specialization=='COMMERCE' and (not t or t.state=='DORMANT_OWNER' or t.state=='COUNTING'and t.age==40)then return end
  local ok,err=pcall(function()
   local a=root.current or root.origin
   local c=assert(CityManager.GetCityAt(a.x,a.y),'COMMERCE_CITY_UNKNOWN')
   local r=active(pid,c);local value,skipped=SPCCommerceModel.Advance(r.commerce,turn,R.Current(r).specialization)
   if not same(value,r.commerce)then local n=cp(r);n.commerce=value;n.revision=n.revision+1;save(n)
    if skipped then noteTiming('commerce',r.commerce.reputation,value.reputation)end
    publishFact(shared,c,'REPUTATION_COMMITTED',n,nil,'COMMERCE')end
  end)
  if not ok then SPCSafeCallbacks.Record(shared,'Store:commerce-tick',err)end
 end
 -- B212: Expedition Insight history shares the record's commit/readback boundary.
 function d.ExpeditionInsights(pid,c)
  local r=active(pid,c);assert(not isolated.expeditionInsights,'EXPEDITION_INSIGHTS_ISOLATED')
  local e=r.expeditionInsights;return cp(e and e.records or {})
 end
 function d.AddExpeditionInsight(pid,c,civ,category,turn)
  local r=active(pid,c);assert(not isolated.expeditionInsights,'EXPEDITION_INSIGHTS_ISOLATED')
  local key=tostring(civ)..':'..tostring(category)
  local e=r.expeditionInsights
  if e and e.records[key] then return false end -- first success only; repeat is idempotent
  local n=cp(r);n.expeditionInsights=n.expeditionInsights or {version=1,records={}}
  n.expeditionInsights.records[key]={civ=civ,category=category,turn=turn};n.revision=n.revision+1;save(n)
  publishFact(shared,c,'INSIGHTS_COMMITTED',n,nil,'INSIGHTS')
  return true
 end
 function d.ReadTradition(pid,c)
  local r=active(pid,c);assert(not isolated.researchTradition,'TRADITION_HISTORY_ISOLATED');return cp(r.researchTradition)
 end
 function d.VisitTradition(pid,fn)
  if not ready or fault or not root or root.stage~='ACTIVE' or root.origin.owner~=pid or not root.researchTradition then return end
  -- Locate even an isolated history: the effect owner must still process a confirmed qualification loss.
  local a=root.current or root.origin
  local c=CityManager.GetCityAt(a.x,a.y)
  if c and c:GetOwner()==pid then fn(c)end -- consumer revalidates exact persistent reference
 end
 -- Only this record owns age writes. No diagnostics/effect writers participate.
 function d.TickTradition(pid,turn)
  if not ready or fault or not root or root.origin.owner~=pid or not root.researchTradition
   or isolated.researchTradition or root.stage~='ACTIVE' then return end
  local ok,err=pcall(function()
   local a=root.current or root.origin
   local c=assert(CityManager.GetCityAt(a.x,a.y),'TRADITION_CITY_UNKNOWN')
   local r=active(pid,c)
   local value,skipped=SPCResearchTradition.Advance(r.researchTradition,turn,R.Current(r).specialization)
   if not same(value,r.researchTradition) then
    local n=cp(r);n.researchTradition=value;n.revision=n.revision+1;save(n)
    if skipped then noteTiming('research',r.researchTradition,value)end
    publishFact(shared,c,'TRADITION_COMMITTED',n,nil,'TRADITION')
   end
  end)
  if not ok then SPCSafeCallbacks.Record(shared,'Store:tradition-tick',err)end
 end
 -- Session-only transition assembly. Never reconstruct an incomplete chain at load.
 -- One add/initialize run on the site after an observed removal. Any new owner:
 -- the terminal CityTransfered (or its absence) decides hop, return or founding.
 local function extend(t,name,owner,id,x,y,turn)
  if t.turn~=turn or type(owner)~='number' or type(id)~='number' or id<0 or id%1~=0 then return 'RETURN_CHAIN_CONFLICT'end
  local endpoint={owner=owner,cityID=id,x=x,y=y}
  if t.to and not same(t.to,endpoint) then return 'RETURN_CHAIN_CONFLICT'end
  t.to=endpoint
  if name=='CityAddedToMap' then
   if not t.added then t.added=eventSequence end
  elseif not t.added then return 'RETURN_CHAIN_ORDER'
  elseif not t.initialized then t.initialized=eventSequence end
 end
 local function track(name,owner,id,x,y)
  if not ready or fault or not root then return end
  local current=root.current or root.origin;local turn=Game.GetCurrentGameTurn()
  if root.stage=='ACTIVE' then
   if name=='CityRemovedFromMap' and owner==current.owner and id==current.cityID then
    if not root.referenceInvalidated then local n=cp(root);n.referenceInvalidated=true;n.revision=n.revision+1;save(n)end
    successor={turn=turn,removed=eventSequence}
   elseif successor and (name=='CityAddedToMap' or name=='CityInitialized') and x==current.x and y==current.y then
    transitionFault=extend(successor,name,owner,id,x,y,turn) or transitionFault
   end
   return
  end
  if not root.loss or root.stage~='HELD_TRANSFER' then return end
  local old=root.loss.target
  if name=='CityRemovedFromMap' and owner==old.owner and id==old.cityID then
   if not foreignSeen then transitionFault='RETURN_FOREIGN_REFERENCE_UNOBSERVED';return end
   if transition then
    if transition.turn~=turn then transitionFault='RETURN_CHAIN_CONFLICT'end
    return -- identical repeated removal is not another generation
   end
   transition={version=1,from=cp(old),turn=turn,removed=eventSequence}
   -- The removal is a saved fact: an empty site stays provable across a reload.
   if not root.loss.removed then local n=cp(root);n.loss.removed={turn=turn};n.revision=n.revision+1;save(n)end
  elseif (name=='CityAddedToMap' or name=='CityInitialized') and x==old.x and y==old.y then
   -- Saved foreign objects are also added/initialized during load. They are not
   -- a return candidate. Exempt only the exact saved reference before any transfer
   -- evidence; never clear a prior fault or reconstruct a partially loaded chain.
   if not transition and not conquest and not foundation and owner==old.owner and id==old.cityID then return end
   if not transition then transitionFault='RETURN_CHAIN_ORDER';return end
   transitionFault=extend(transition,name,owner,id,x,y,turn) or transitionFault
  elseif name=='CityRemovedFromMap' and transition and transition.to
   and owner==transition.to.owner and id==transition.to.cityID then transitionFault='RETURN_CHAIN_TARGET_REMOVED'
  elseif name=='CityBuilt' and x==old.x and y==old.y then
   local row={to={owner=owner,cityID=id,x=x,y=y},turn=turn,sequence=eventSequence}
   if foundation and (not same(foundation.to,row.to) or foundation.turn~=turn) then transitionFault='RETURN_FOUNDATION_CONFLICT'
   elseif not foundation then foundation=row end
  end
 end
 local function trackConquest(newOwner,oldOwner,newID,x,y)
  if not ready or fault or not root or not root.loss or root.stage~='HELD_TRANSFER' then return end
  local old=root.loss.target
  if x~=old.x or y~=old.y then return end
  if newOwner==oldOwner or oldOwner~=old.owner or type(newID)~='number' or newID<0 or newID%1~=0 then
   transitionFault='RETURN_CONQUEST_CONFLICT';return
  end
  local row={fromOwner=oldOwner,to={owner=newOwner,cityID=newID,x=x,y=y},turn=Game.GetCurrentGameTurn(),sequence=eventSequence}
  if conquest and (not same(conquest.to,row.to) or conquest.turn~=row.turn) then transitionFault='RETURN_CONQUEST_CONFLICT'
  elseif not conquest then conquest=row end
 end
 local function rememberFault(name)
  if transitionFault and not firstTransitionFault then
   firstTransitionFault={reason=transitionFault,name=name,event=cp(nativeEvents[name])}
   noteFailure(shared,'CHAIN',transitionFault..' @'..name,root and root.origin.x,root and root.origin.y)
  end
 end
 local function trackSafely(name,...)
  local ok=pcall(track,name,...)
  if not ok then transitionFault='RETURN_CHAIN_READ_FAILED' end
  rememberFault(name)
 end
 function d.WriteInvestment(pid,c,old,nextValue)
  local r=active(pid,c);local base,inv=R.Current(r)
  assert(same(projected(r,inv,true),old),'STALE_LEDGER')
  local n=cp(r);local target=n.restructuring or n;target.investment=cp(nextValue)
  if target.investment then target.investment.anchor.cityID=r.origin.cityID;target.investment.anchor.first=cp(base.first)end
  if R.Count(nextValue)==R.Count(old)+1 then
   local op=old and old.pending
   assert(op and op.stage=='CONSUMED_CONFIRMED' and nextValue.pending==nil and nextValue.investments[op.receipt]==op.unitUID,'INSTITUTION_ESTABLISHMENT_UNCONFIRMED')
   local level=R.Count(nextValue)+base.potential;local turn=Game.GetCurrentGameTurn()
   local times
   if n.restructuring then
    times=n.restructuring.institutions[base.specialization];assert(times,'REST_INSTITUTIONS_MISSING')
    n.restructuring.established[base.specialization]=math.max(n.restructuring.established[base.specialization] or 0,level)
   else n.institutionTurns=cp(r.institutionTurns or {});times=n.institutionTurns end
   times[level]=times[level] or turn
   if level==4 then
    local q=n.restructuring and R.Qualification(n,base,target.investment,op.receipt)
    if base.specialization=='RESEARCH' and not isolated.researchTradition and not r.researchTradition then
     n.researchTradition=SPCResearchTradition.Begin(turn,op.receipt);n.researchTradition.qualification=q
    end
    if base.specialization=='COMMERCE' and not isolated.commerce and not partialReputation and SPCCommerceModel.IsStandardSpeed() and not (r.commerce and r.commerce.reputation) then
     n.commerceKnown=true;n.commerce=SPCCommerceModel.BeginReputation(r.commerce or SPCCommerceModel.New(pid),turn,op.receipt)
     n.commerce.reputation.qualification=q
    end
   end
  end
  n.revision=n.revision+1;save(n)
  if R.Count(nextValue)==R.Count(old)+1 then
   publishFact(shared,c,'INVESTMENT_COMMITTED',n,function(a)
    local op=old.pending;return {status='COMMITTED',cause='INVESTMENT_COMMITTED',player=pid,city=a.cityID,
     anchor=cp(nextValue.anchor),receipt=op.receipt,unitUID=op.unitUID,revision=nextValue.revision,reference=cp(a)}
   end)
  end
  if not isolated.researchTradition and n.researchTradition and shared.ResearchTraditionEffects then shared.ResearchTraditionEffects.Mark(pid)end
 end
 -- The record owns current Identity, the one-time Potential debit and the native
 -- consumption intent. Callers provide proved native references, not UI authority.
 function d.RestructuringState(pid,c)
  assert(not committing,'REST_COMMIT_IN_PROGRESS');local r=active(pid,c);return cp(r.restructuring)
 end
 -- B251 selected-city presentation only. Detached scalars; no lazy capture,
 -- ledger initialization, native scans or writes, including UNKNOWN templates.
 function d.InstitutionSummary(pid,c)
  assert(not committing,'PRESENTATION_COMMIT_IN_PROGRESS');local r=active(pid,c)
  local t=not isolated.researchTradition and r.researchTradition;local rep=not isolated.commerce and not partialReputation and r.commerce and r.commerce.reputation
  local out={known=true,reputationKnown=not isolated.commerce and not partialReputation,traditionKnown=not isolated.researchTradition,token=r.base.token,reference=cp(r.current or r.origin),revision=r.revision,
   tradition=t and {age=t.age,state=t.state,cursor=t.cursor} or false,
   reputation=rep and {age=rep.age,state=rep.state} or false,
   dialogueKnown=not isolated.dialogue,engineeringKnown=not isolated.engineering,manuscriptKnown=not isolated.manuscript,
   insightsKnown=not isolated.expeditionInsights,templatesKnown=false}
  if out.dialogueKnown then out.dialogue=r.dialogue and r.dialogue.total or 0 end
  if out.engineeringKnown then out.engineering=r.engineering and r.engineering.L or 0 end
  if out.manuscriptKnown then out.prepared=r.manuscript and r.manuscript.prepared~=nil or false end
  if not out.traditionKnown then out.tradition=nil end
  if not out.reputationKnown then out.reputation=nil end
  if out.insightsKnown then
   out.insights=0;for _ in pairs(r.expeditionInsights and r.expeditionInsights.records or {})do out.insights=out.insights+1 end
  end
  local lifecycle=not isolated.templateLifecycle and r.templateLifecycle
  if not isolated.templateLifecycle and r.templatesCaptured and r.templates and lifecycle and not lifecycle.reconcilePending
   and shared.Standardization and shared.Standardization.ValidateHistory then
   local ok=pcall(shared.Standardization.ValidateHistory,c,r.templates)
   if ok then
    out.templatesKnown=true;out.buildingTemplates=0
    for _ in pairs(r.templates.learned)do out.buildingTemplates=out.buildingTemplates+1 end
    if r.templates.districts then
     out.districtTemplates=0
     for _ in pairs(r.templates.districts.learned)do out.districtTemplates=out.districtTemplates+1 end
    end
   end
  end
  return out
 end
 function d.InstitutionArchive(pid,c)
  assert(not committing,'REST_COMMIT_IN_PROGRESS');local r=active(pid,c);return r.restructuring and cp(r.restructuring.established) or nil
 end
 local function publishIdentity(c)
  publishFact(shared,c,'RESTRUCTURING_COMMITTED',root)
 end
 function d.BeginRestructuring(pid,c,team,receipt)
  assert(not committing,'REST_COMMIT_IN_PROGRESS');local r=active(pid,c)
  if r.restructuring and r.restructuring.receipt==receipt and same(r.restructuring.team,team) then return cp(r.restructuring)end
  local f=shared.EffectiveFacts.Read(pid,c);local n=cp(r);local turn=Game.GetCurrentGameTurn()
  n.restructuring=R.Begin(r,f,team,receipt,turn)
  if not isolated.researchTradition and n.researchTradition then n.researchTradition=SPCResearchTradition.Advance(n.researchTradition,turn,'NONE')end
  local exitPermit
  if not isolated.commerce and n.commerce then
   if partialReputation and f.specialization=='COMMERCE'then
    -- Confirmed identity exit has its own rule. Never merge the opaque old age
    -- into the new identity,or use this capability for ordinary config/owner writes.
    n.commerce=SPCCommerceModel.Exit(commerceProjection(r));n.commerceKnown=true
    local witness=Deferred.Entry(r.deferredLifecycle,'commerce',r)
    if witness then
     assert(witness.scope=='REPUTATION','COMMERCE_EXIT_DEFERRED_SCOPE_CHANGED')
     n.deferredLifecycle=Deferred.Clear(r.deferredLifecycle,'commerce',witness,r)
    end
    exitPermit={capability=commerceExitCapability,previous=r,candidate=n,transition=cp(n.restructuring)}
   else n.commerce=commerceTransition(n,'Exit');if not partialReputation then n.commerceKnown=true end end
  end
  if not isolated.capital and n.capital then n.capital=SPCCapitalInvestmentModel.Encode(SPCCapitalInvestmentModel.ResetProtection(SPCCapitalInvestmentModel.Decode(n.capital)))end
  if not isolated.dialogue and n.dialogue then n.dialogue=SPCDialogueProjectModel.Cancel(n.dialogue,'专业重组取消未完成对话；历史保留')end
  if not isolated.engineering and n.engineering then n.engineering=SPCEngineeringStudyModel.Cancel(n.engineering,'EST_IDENTITY_EXIT')end
  if not isolated.manuscript and n.manuscript then n.manuscript=SPCResearchManuscriptModel.Cancel(n.manuscript,'RMS_IDENTITY_EXIT')end
  n.revision=n.revision+1;save(n,nil,exitPermit);publishIdentity(c);return cp(n.restructuring)
 end
 function d.ConfigureRestructuring(pid,c,team,kind,first)
  assert(not committing,'REST_COMMIT_IN_PROGRESS');local r=active(pid,c)
  assert(r.restructuring and same(r.restructuring.team,team),'REST_BOUND_TEAM_CHANGED')
  local n=cp(r);n.restructuring=R.Configure(r.restructuring,kind,first,Game.GetCurrentGameTurn())
  n.revision=n.revision+1;save(n);return cp(n.restructuring)
 end
 function d.RestructuringExit(c)
  storage.Check();assert(not committing and ready and not fault and root and root.loss and d.IsExitTarget(c,root.loss),'REST_EXIT_UNCONFIRMED')
  return cp(root.restructuring)
 end
 function d.ConfirmRestructuringConsumption(pid,c,team)
  assert(not committing,'REST_COMMIT_IN_PROGRESS');local r=active(pid,c);local s=assert(r.restructuring,'REST_MISSING')
  assert(s.phase=='CONSUMING' and same(s.team,team) and not Players[pid]:GetUnits():FindID(team.id),'REST_CONSUMPTION_UNCONFIRMED')
  if s.consumed then return end
  local n=cp(r);n.restructuring.consumed=true;n.revision=n.revision+1;save(n)
 end
 function d.FinishRestructuring(pid,c,team)
  assert(not committing,'REST_COMMIT_IN_PROGRESS');local r=active(pid,c);local s=assert(r.restructuring,'REST_MISSING')
  assert(same(s.team,team),'REST_BOUND_TEAM_CHANGED')
  if s.phase=='SETTLED' then return false end
  assert(not Players[pid]:GetUnits():FindID(team.id),'REST_UNIT_STILL_PRESENT')
  local n=cp(r);n.restructuring=R.Finish(s)
  if not isolated.researchTradition and n.researchTradition then n.researchTradition=SPCResearchTradition.Advance(n.researchTradition,Game.GetCurrentGameTurn(),n.restructuring.identity)end
  if n.restructuring.identity=='INDUSTRY' and not isolated.templateLifecycle then
   if n.templateLifecycle then n.templateLifecycle.reconcilePending=true
   elseif n.templates then n.templateLifecycle={version=1,state='INITIALIZED',reconcilePending=true}
   elseif not s.established.INDUSTRY and r.base.specialization~='INDUSTRY' then n.templateLifecycle={version=1,state='UNINITIALIZED',reconcilePending=true}end
  end
  n.revision=n.revision+1;save(n);publishIdentity(c);return true
 end
 -- Only the existing Standardization module owns interpretation of this ledger.
 function d.ReadTemplates(c)
  local r=active(c:GetOwner(),c);assert(not isolated.templateLifecycle,'TEMPLATES_HISTORY_ISOLATED')
  -- Never replace an already saved ledger from the obsolete City property.
  assert(r.templates==nil or r.templatesCaptured,'TEMPLATES_CAPTURE_HISTORY_UNAVAILABLE')
  if not r.templatesCaptured then
   assert(not r.current,'TEMPLATES_HISTORY_UNAVAILABLE')
   local n=cp(r);n.templates=c:GetProperty(M.Keys.TEMPLATES);n.templatesCaptured=true;n.revision=n.revision+1;save(n)
  end
  local t=root.templateLifecycle
  if R.Current(root).specialization=='INDUSTRY' then
   assert(root.templates~=nil or (t and t.state=='UNINITIALIZED'),'TEMPLATES_HISTORY_UNAVAILABLE')
   return cp(root.templates),t==nil or t.reconcilePending
  end
  return cp(root.templates),false
 end
 function d.WriteTemplates(c,old,value)
  local r=active(c:GetOwner(),c);assert(not isolated.templateLifecycle,'TEMPLATES_HISTORY_ISOLATED')
  local current=d.ReadTemplates(c) -- same missing-history guard for every writer
  r=active(c:GetOwner(),c) -- a legacy capture may have replaced the record
  assert(R.Current(r).specialization=='INDUSTRY' and r.templatesCaptured and same(current,old),'TEMPLATES_STALE')
  assert(type(value)=='table' and value.initialized==true,'TEMPLATES_VALUE_INVALID')
  if same(old,value) and r.templateLifecycle and not r.templateLifecycle.reconcilePending then return end
  local n=cp(root);n.templates=cp(value)
  n.templateLifecycle={version=1,state='INITIALIZED',reconcilePending=false};if value.districts then n.templateLifecycle.districtsKnown=true end
  n.revision=n.revision+1;save(n) -- ledger and initialization acknowledgement share one city-record write
  publishFact(shared,c,'TEMPLATES_COMMITTED',n,nil,'TEMPLATES')
 end
 -- Fresh records use the same fact shape but never create legacy City journals.
 function d.Found(c,proof,binding)
  assert(ready and not fault and root==nil and same(ref(c),proof.reference),'FOUND_REFERENCE_CHANGED')
  local a=ref(c);local token=c:GetProperty(M.Keys.TOKEN)
  save({schema=2,stage='ACTIVE',progression='UNASSIGNED',revision=1,origin=a,founding=cp(proof),binding=cp(binding),
   base={schema=1,kind='DEV_FOUNDATION_JOURNAL',owner=a.owner,cityID=a.cityID,x=a.x,y=a.y,token=token,
    foundationTurn=proof.turn,revision=0,health='TRACKING',specialization='NONE',potential=0},templatesCaptured=true})
 end
 function d.Acquire(c,proof,binding)
  assert(ready and not fault and root==nil and same(ref(c),proof.reference),'ACQUISITION_REFERENCE_CHANGED')
  local a=ref(c)
  save({schema=3,stage='ACTIVE',progression='UNASSIGNED',revision=1,origin=a,acquisition=cp(proof),binding=cp(binding),
   base={schema=1,kind='DEV_FOUNDATION_JOURNAL',owner=a.owner,cityID=a.cityID,x=a.x,y=a.y,token=c:GetProperty(M.Keys.TOKEN),
    foundationTurn=proof.turn,revision=0,health='TRACKING',specialization='NONE',potential=0},templatesCaptured=true})
 end
 function d.HoldCompletion(reason,completionOwner,completionCity)
  if not ready or fault or not root or root.schema<2 or root.progression~='UNASSIGNED' or root.completionError or root.stage~='ACTIVE' or root.referenceInvalidated then return end
  if completionOwner~=nil then
   local a=root.current or root.origin
   if a.owner~=completionOwner or completionCity~=nil and a.cityID~=completionCity then return end
   -- Construction cannot change an already fixed Claim candidate set. Generic
   -- admission failure (no completionOwner) still holds an incomplete foundation.
   if root.restructuring then
    if root.restructuring.phase~='UNASSIGNED' or next(root.restructuring.candidates)~=nil then return end
   elseif root.acquisition and root.acquisition.mode=='LEGACY_CLAIM' then return end
  end
  local n=cp(root);n.completionError=reason;n.revision=n.revision+1;save(n);return true
 end
 function d.Complete(pid,c,e)
  if root and root.restructuring then
   local s=root.restructuring
   if s.phase=='UNASSIGNED' and next(s.candidates)==nil then
    local r=active(pid,c);assert(same(e.reference,r.current or r.origin),'COMPLETION_REFERENCE_CHANGED')
    local n=cp(r);n.restructuring=R.Claim(s,e.specialization,{districtID=e.districtID,type=e.type,turn=e.turn})
    if e.specialization=='INDUSTRY' and not isolated.templateLifecycle then
     if n.templateLifecycle then n.templateLifecycle.reconcilePending=true
     elseif not s.established.INDUSTRY and r.base.specialization~='INDUSTRY' then n.templateLifecycle={version=1,state='UNINITIALIZED',reconcilePending=true}end
    end
    n.revision=n.revision+1;save(n);publishIdentity(c)
   end
   return
  end
  if not root or root.schema<2 or root.progression~='UNASSIGNED' then return end
  if root.acquisition and root.acquisition.mode=='LEGACY_CLAIM' then return end
  -- Transfer reconstruction is not a new local completion. Await confirmed return.
  if root.stage~='ACTIVE' or root.referenceInvalidated then return end
  local r=active(pid,c);assert(same(e.reference,r.current or r.origin),'COMPLETION_REFERENCE_CHANGED')
  local n=cp(r);n.progression='SPECIALIZED';n.base.specialization=e.specialization;n.base.potential=1
  if e.specialization=='INDUSTRY' and not isolated.templateLifecycle then n.templateLifecycle={version=1,state='UNINITIALIZED',reconcilePending=true}end
  n.base.first={districtID=e.districtID,type=e.type,turn=e.turn};n.base.revision=n.base.revision+1
  if n.current then n.currentFirst=cp(n.base.first)end
  n.revision=n.revision+1;save(n)
  publishFact(shared,c,'IDENTITY_COMMITTED',n)
 end
 -- Claim state belongs to the existing city record, not UI or a second property.
 function d.ClaimState(pid,c)
  local r=active(pid,c);assert(not isolated.claimTimer,'CLAIM_TIMER_ISOLATED')
  if r.restructuring then
   local s=r.restructuring
   if s.phase~='UNASSIGNED' or next(s.candidates)==nil then return nil end
   return cp({token=r.base.token,reference=r.current or r.origin,set=s.candidates,eligible=true,timer=r.claimTimer,revision=r.revision})
  end
  if r.schema~=3 or r.acquisition.mode~='LEGACY_CLAIM' then return nil end
  return cp({token=r.base.token,reference=r.current or r.origin,set=r.acquisition.legacySet,
   eligible=r.progression=='UNASSIGNED',timer=r.claimTimer,receipt=r.claim,revision=r.revision})
 end
 function d.WriteClaimTimer(pid,c,old,value)
  local r=active(pid,c);assert(not isolated.claimTimer,'CLAIM_TIMER_ISOLATED')
  assert((r.restructuring and r.restructuring.phase=='UNASSIGNED' and next(r.restructuring.candidates)~=nil) or (not r.restructuring and r.schema==3 and r.acquisition.mode=='LEGACY_CLAIM' and r.progression=='UNASSIGNED'),'CLAIM_INELIGIBLE')
  assert(same(r.claimTimer,old),'CLAIM_TIMER_STALE')
  if same(old,value) then return end
  local n=cp(r);n.claimTimer=cp(value);n.revision=n.revision+1;save(n)
 end
 function d.ClaimComplete(pid,c,e)
  local r=active(pid,c);assert(not isolated.claimTimer,'CLAIM_TIMER_ISOLATED')
  if r.restructuring then
   local s=r.restructuring;if s.phase=='SETTLED' then return false end
   assert(s.phase=='UNASSIGNED' and s.candidates[e.kind] and e.token==r.base.token and same(e.reference,r.current or r.origin)
    and e.project=='PROJECT_SPC_CLAIM_'..e.kind and e.turn==Game.GetCurrentGameTurn(),'REST_CLAIM_PROOF')
   local n=cp(r);n.restructuring=R.Claim(s,e.kind,{districtID=e.districtID,type=e.type,turn=e.turn});n.claimTimer=nil
   if e.kind=='INDUSTRY' and not isolated.templateLifecycle then
    if n.templateLifecycle then n.templateLifecycle.reconcilePending=true
    elseif not s.established.INDUSTRY and r.base.specialization~='INDUSTRY' then n.templateLifecycle={version=1,state='UNINITIALIZED',reconcilePending=true}end
   end
   n.revision=n.revision+1;save(n);publishIdentity(c);return true
  end
  if r.claim then return false end -- duplicate native completion/readback
  assert(r.schema==3 and r.acquisition.mode=='LEGACY_CLAIM' and r.progression=='UNASSIGNED','CLAIM_INELIGIBLE')
  assert(same(e.reference,r.current or r.origin) and e.token==r.base.token and r.acquisition.legacySet[e.kind]
   and e.project=='PROJECT_SPC_CLAIM_'..e.kind and e.turn==Game.GetCurrentGameTurn(),'CLAIM_PROOF_INVALID')
  assert(type(e.districtID)=='number' and type(e.type)=='string','CLAIM_DISTRICT_INVALID')
  local n=cp(r);n.progression='SPECIALIZED';n.base.specialization=e.kind;n.base.potential=1
  if e.kind=='INDUSTRY' and not isolated.templateLifecycle then n.templateLifecycle={version=1,state='UNINITIALIZED',reconcilePending=true}end
  n.base.first={districtID=e.districtID,type=e.type,turn=e.turn};n.base.revision=n.base.revision+1
  if n.current then n.currentFirst=cp(n.base.first)end
  -- Receipt retains the historical record anchor; active requests use current reference.
  n.claim={version=1,token=e.token,reference=cp(r.origin),kind=e.kind,project=e.project,turn=e.turn}
  n.claimTimer=nil;n.revision=n.revision+1;save(n)
  publishFact(shared,c,'CLAIM_COMMITTED',n)
  return true
 end
 function d.Describe(pid,c)
  if not ready or fault then return '进度保存暂停：'..tostring(fault or '尚未就绪')..'\n不会使用旧记录补写。'end
  if not root then return '城市登记尚未完成；等候落城或交割确认。'end
  if root.origin.owner~=pid then return '本记录不属于当前玩家。'end
  if root.stage~='ACTIVE' then return '永久进度保留，能力休眠；退出：'..d.exitStatus..(next(d.exitErrors) and '（暂停模块：'..(function()local t={};for n in pairs(d.exitErrors)do t[#t+1]=n end;table.sort(t);return table.concat(t,'、')end)()..'）' or '')..'\n恢复：'..((d.observation or ''):match('RETURN_[A-Z_]+') or '等待匹配夺回事件')..'；未确认时勿投资。'end
  c=c or CityManager.GetCityAt(root.origin.x,root.origin.y)
  local ok,f=pcall(shared.EffectiveFacts.Read,pid,c)
  if not ok then return '进度记录已保存；当前事实未确认：'..tostring(f)end
  if root.restructuring then
   local s=root.restructuring;local names={RESEARCH='科研',CULTURE='文化',INDUSTRY='工业',COMMERCE='商业',NONE='无当前专业'}
   local phase={REALLOCATING='资产重组中',CONSUMING='配置确认中；结果不明时不重复操作',SETTLED='新专业身份已提交',UNASSIGNED='重组已因易主终止；等待重新认领'}
   local cleanupUnconfirmed
   local service=shared.Restructuring
   if s.phase=='SETTLED' and service and service.ConfigurationCleanupError then
    local a=root.current or root.origin
    local stamp=d.CarrierReferenceStamp(a.owner,a.cityID,a.x,a.y,root.base.token)
    cleanupUnconfirmed=service.ConfigurationCleanupError(a.x,a.y,stamp)
   end
   return P.VERSION..' | '..(phase[s.phase] or s.phase)..'\n'..(names[f.specialization] or f.specialization)
    ..' | Potential '..f.potential..' | ACTIVE '..tostring(f.active)
    ..(cleanupUnconfirmed and '\n混乱减益撤除未确认。' or '')
    ..((s.phase=='REALLOCATING' or s.phase=='CONSUMING') and ('\n清算前 '..s.before..' 级 → 保留 '..s.potential..' 级；尚需 '..math.max(0,s.started+5-Game.GetCurrentGameTurn())..' 个完整回合。\n期满不会自动配置；同一团队须前往同城另一个合格专业区域。') or '')
    ..'\n各专业历史分别保留；历史机构不代表当前能力生效。'
  end
  if root.schema==3 then
   local names={RESEARCH='科研',CULTURE='文化',INDUSTRY='工业',COMMERCE='商业'};local list={}
   for _,k in ipairs({'RESEARCH','CULTURE','INDUSTRY','COMMERCE'})do if root.acquisition.legacySet[k]then list[#list+1]=names[k]end end
   local mode=root.acquisition.mode=='LEGACY_CLAIM' and '待完成对应认定项目' or '等待取得城市后的首个合格区域完工'
   if root.progression=='SPECIALIZED' then mode=f.progression=='REALLOCATING' and '资产重组中' or ('当前专业：'..(names[f.specialization] or f.specialization))end
   return P.VERSION..' | 受让或征服城市进度\n取得已确认 | '..mode..'\n冻结候选：'..(#list>0 and table.concat(list,'、') or '无')
    ..'\nPotential '..f.potential..' | ACTIVE '..tostring(f.active)..' | 投资 '..f.investmentCount..('\n认领：'..(shared.ClaimProjects and (shared.ClaimProjects.startupError or (shared.ClaimProjects.views[tostring(pid)..':'..c:GetID()] or {}).reason or shared.ClaimProjects.status) or '模块未初始化；请保留报告'))
    ..'\n独立记录已保存；候选不会随之后建设增加。'
  end
  if root.schema==2 then
   return P.VERSION..' | 新城进度\n来源：正常建城 | '..(root.progression=='UNASSIGNED' and '等待首个合格区域完成' or ('专业已锁定：'..f.specialization))
    ..'\nPotential '..f.potential..' | ACTIVE '..tostring(f.active)..' | 已完成投资 '..f.investmentCount
    ..'\n独立Game记录已保存；不从现有区域补造历史。'
  end
  return P.VERSION..' | 城市进度保存\n'..f.specialization..' | Potential '..f.potential..' | ACTIVE '..tostring(f.active)
   ..'\n已完成投资：'..f.investmentCount..' | 待完成事务：'..tostring(f.investmentPending)
   ..'\n来源：独立Game记录；旧City账本冻结。\nACTIVE依当前事实；Network等待当前路线；回滚使用迁移前存档。'
 end
 -- Existing observations only: no revalidation or repair during presentation.
 local describeProgress=d.Describe
 function d.Describe(pid,c)
  local text=describeProgress(pid,c);local protected={}
  local names={expeditionInsights='考察见闻',researchTradition='学术传统',dialogue='时代对话',engineering='工程研习',manuscript='研究手稿',capital='资本投资',development='发展投资',claimTimer='认领计时',commerce='商业化',templateLifecycle='工业模板'}
  for _,key in ipairs(isolationKeys)do if isolated[key]then
   protected[#protected+1]=names[key]..(isolated[key].status=='CHECK_UNKNOWN'and '（暂时无法验证）'or '')
  end end
  if partialReputation then protected[#protected+1]='商业信誉'..(partialReputation.status=='CHECK_UNKNOWN'and '（暂时无法验证）'or '')end
  local deferred={}
  for _,key in ipairs(isolationKeys)do if root and root.deferredLifecycle and root.deferredLifecycle.entries[key]then deferred[#deferred+1]=names[key]end end
  if #deferred>0 then text=text..'\n易主处理待恢复：'..table.concat(deferred,'、')..'。保留已确认边界和原记录；等待可靠加载事实，不按回合重试。'end
  if d.deferredRecovery then text=text..'\n已恢复遗漏的易主处理；历史保留，未重放金币或完成操作。'end
  if #protected>0 then text=text..'\n记录不可用（已保护）：'..table.concat(protected,'、')..'。原记录完整保留；未隔离能力独立核验，不据此清零或重复结算。'end
  return text
 end
 -- On-demand evidence only. No state writes, refresh, requests or effect application.
 function d.NativeDescribe(pid)
  local ok,out=pcall(function()
   if not root or not ready or fault or root.schema>=2 then return d.Describe(pid)end
   assert(pid==root.origin.owner and P.IsTestPlayer(pid),'E2_WRONG_PLAYER')
   local function label(r)return r and (tostring(r.owner)..'/'..tostring(r.cityID)..' @'..tostring(r.x)..','..tostring(r.y)) or 'NONE'end
   local city=CityManager.GetCityAt(root.origin.x,root.origin.y)
   local readable,live=pcall(ref,city)
   local tokenOK,token=pcall(function()return city:GetProperty(M.Keys.TOKEN)end)
   local receipts=0;for _ in pairs(root.investment and root.investment.investments or {})do receipts=receipts+1 end
   local done,total,checked,removed=0,0,0,0
   for name in pairs(exits)do total=total+1;if finished[name]then done=done+1 end end
   for _,v in pairs(exitReads)do checked=checked+v.checked;removed=removed+v.removed end
   local fOK,f=pcall(shared.EffectiveFacts.Read,pid,city)
   local net=shared.NetworkBridge;local b=net and net.players[pid];local ids={root.origin.cityID}
   if root.current then ids[#ids+1]=root.current.cityID end
   local source,receiver=false,false
   if b then for _,id in ipairs(ids)do
    source=source or (b.sources and b.sources[id]~=nil) or false
    for _,set in pairs(b.recipients or {})do receiver=receiver or set[id]~=nil end
   end end
   local input;local inputState='NO_CURRENT_INPUT'
   if readable and live.owner~=pid then inputState='FOREIGN_OWNER_NOT_QUERIED'
   elseif readable then
    local candidate=b and b.input and b.input.cities and b.input.cities[live.cityID]
    local good,reference=pcall(function()return SPCNetworkInput.Reference(city)end)
    if candidate and good and candidate.reference==reference then input=candidate;inputState='MATCHED'
    elseif candidate then inputState='REFERENCE_MISMATCH' end
   end
   local detail={}
   local errors={};for name in pairs(d.exitErrors)do errors[#errors+1]=name end;table.sort(errors)
   for _,name in ipairs(errors)do
    local reason=tostring(d.exitErrors[name]):gsub('[\r\n]+',' '):sub(1,160)
    detail[#detail+1]='退出失败 '..name..' ['..tostring(attempts[name])..'/3] '..reason
   end
   detail[#detail+1]='事件为本次加载后各类最后一次；原始参数，不自动认领：'
   for _,name in ipairs(eventNames)do
    local row=nativeEvents[name]
    if row then
     local args={};for i=1,math.min(6,row.argc)do args[i]=tostring(row[i])end
     detail[#detail+1]='#'..row.sequence..' T'..row.turn..' '..name..'('..table.concat(args,',')..') argc='..row.argc
    end
   end
   if eventSequence==0 then detail[#detail+1]='本次加载未收到上述事件'end
   if firstTransitionFault then
    local f=firstTransitionFault;local e=f.event or {};local args={}
    for i=1,(e.argc and math.min(6,e.argc) or 0)do args[#args+1]=tostring(e[i])end
    detail[#detail+1]='首次拒绝 '..f.reason..' | #'..tostring(e.sequence)..' T'..tostring(e.turn)..' '..f.name..'('..table.concat(args,',')..')'
   end
   local binding=not tokenOK and 'UNREADABLE' or token==nil and 'MISSING' or token==root.base.token and 'MATCH' or 'MISMATCH'
   local gate=root.referenceInvalidated and root.stage=='ACTIVE' and 'REFERENCE_REMOVED' or root.stage~='HELD_TRANSFER' and 'NOT_HELD' or not readable and 'CURRENT_REFERENCE_UNREADABLE'
    or live.owner~=root.origin.owner and 'STILL_FOREIGN' or d.returnRejection or 'WAIT_MATCHING_TRANSFER_EVENT'
   local function carrierCount(names)
    if not city then return 'UNKNOWN'end
    local good,n=pcall(function()local count=0;for _,name in ipairs(names)do
     local row=assert(P.Info('Buildings',name));local has=P.HasBuilding(city:GetBuildings(),row.Index)
     assert(type(has)=='boolean');if has then count=count+1 end
    end;return count end);return good and tostring(n) or 'UNKNOWN'
   end
   local housing,gpp={},{};for i=0,15 do housing[#housing+1]='BUILDING_SPC_DEV_LV2_HOUSING_'..i end
   for i=0,7 do gpp[#gpp+1]='BUILDING_SPC_DEV_GPP_RESEARCH_'..i end
   local result=table.concat({P.VERSION..' | E2往返 | T'..Game.GetCurrentGameTurn()..' | '..root.stage,
    '原引用 '..label(root.origin)..' | record rev '..root.revision,
    '原凭据 '..root.base.token..' | 当前匹配 '..binding..' | 恢复依据 '..tostring(root.returnEvidence or '尚未确认'),
    '当前 '..(readable and label(live) or 'UNKNOWN')..' | token '..(tokenOK and tostring(token) or 'UNKNOWN'),
    '原始身份凭据 '..root.base.specialization..' | 原投资 '..receipts..' | 当前专业 '..(fOK and f.specialization or 'UNKNOWN')..' / Potential '..(fOK and f.potential or 'UNKNOWN'),
    '当前ACTIVE '..(fOK and tostring(f.active)..' / '..tostring(f.activeStatus) or '未激活/UNKNOWN'),
    '失城确认 '..(root.loss and label(root.loss.target) or root.lastLoss and ('历史 '..label(root.lastLoss.target)) or 'NONE'),
    '退出 '..d.exitStatus..' | 完成 '..done..'/'..total..' | 核验ID '..checked..' / 移除 '..removed,
    '最近转移 '..(d.lastTransfer or '本次加载未收到'),
    '夺回 '..(root.current and root.stage=='ACTIVE' and not root.referenceInvalidated and 'ACCEPTED' or gate)..' | 最近候选 '..(d.returnCandidate or 'NONE'),
    '转移链 '..(transitionFault or (transition and (transition.initialized and 'READY' or 'INCOMPLETE') or 'NONE'))..' | CityBuilt '..(foundation and (conquest and '待核对征服' or '缺少征服佐证') or 'NONE'),
    '科研实存carrier：支持 '..carrierCount({'BUILDING_SPC_DEV_RESEARCH_SUPPORT'})..' / 住房 '..carrierCount(housing)..' / GPP '..carrierCount(gpp),
    'Network '..(b and b.validity or 'UNKNOWN')..' | epoch '..tostring(net and net.epoch)..' / input '..tostring(b and b.inputRevision)..' / derive '..tostring(b and b.derivedRevision),
    '旧/现本城 source '..tostring(source)..' / receiver '..tostring(receiver)..' | routes '..tostring(b and b.routes and #b.routes or 'UNKNOWN'),
    'Network当前引用 '..inputState..' | '..tostring(input and input.reference or 'NONE')..' | ACTIVE '..tostring(input and input.active or 'NONE'),
    table.concat(detail,'\n'),
    '载体读数≠引擎收益验证；请配合城市收益截图。'},'\n')
   return result
  end)
  local report=ok and out or ('E2诊断 UNKNOWN：'..tostring(out))
  print('[SPC][E2_NATIVE] '..report);return report
 end
 local recovering=false
 local function recoverDeferred(cause)
  if recovering or not ready or fault or committing or not root or not root.deferredLifecycle then return end
  recovering=true
  local ok,why=pcall(function()
   storage.Check();local previous=root
   local turn=Game.GetCurrentGameTurn();assert(root==previous and not fault and not committing,'DEFERRED_RECOVERY_SUPERSEDED')
   local city
   if previous.stage=='ACTIVE'then
    city=assert(CityManager.GetCityAt(previous.origin.x,previous.origin.y),'DEFERRED_RECOVERY_CITY_UNAVAILABLE')
    active(previous.origin.owner,city) -- original exact live reference/binding gate
    assert(root==previous,'DEFERRED_RECOVERY_SUPERSEDED')
   end
   local candidate=previous;local plans,errors={},{}
   for _,key in ipairs(isolationKeys)do
    local witness=Deferred.Entry(previous.deferredLifecycle,key,previous)
    if witness then
     local good,value=pcall(function()
      assert(root==previous and not fault and not committing,'DEFERRED_RECOVERY_SUPERSEDED')
      local n=cp(candidate);local plan=SPCStoreLifecycleRecovery.Plan(n,key,witness,turn)
      for field,v in pairs(plan.set)do n[field]=v end
      for field in pairs(plan.remove)do n[field]=nil end
      n.deferredLifecycle=plan.nextEvidence
      if plan.requiresTemplateValidation then
       assert(city and shared.Standardization and shared.Standardization.ValidateHistory,'RETURN_TEMPLATE_VALIDATOR_UNAVAILABLE')
       shared.Standardization.ValidateHistory(city,n.templates)
      end
      assert(SPCStoreSubrecords.CheckOne(key,n,same).status=='PASS','DEFERRED_RECOVERY_PAYLOAD_UNAVAILABLE')
      assert(root==previous and not fault and not committing,'DEFERRED_RECOVERY_SUPERSEDED')
      return {candidate=n,plan=plan}
     end)
     if good then candidate=value.candidate;plans[#plans+1]=value.plan
     else errors[key]=errorText(value,'DEFERRED_RECOVERY_UNKNOWN'):sub(1,180)end
    end
   end
   d.deferredRecoveryErrors=next(errors)and errors or nil
   if #plans==0 then return end
   assert(root==previous and not fault and not committing,'DEFERRED_RECOVERY_SUPERSEDED')
   candidate.revision=previous.revision+1
   save(candidate,nil,{capability=recoveryCapability,previous=previous,plans=plans})
   local names={};for _,plan in ipairs(plans)do names[#names+1]=plan.key end
   d.deferredRecovery={cause=cause,keys=names,revision=candidate.revision}
   if candidate.stage=='ACTIVE'then for _,plan in ipairs(plans)do if plan.topic then
    publishFact(shared,city,'DEFERRED_LIFECYCLE_RECOVERED',candidate,nil,plan.topic)
   end end end
  end)
  recovering=false
  if not ok then d.deferredRecoveryError=errorText(why,'DEFERRED_RECOVERY_UNKNOWN'):sub(1,180)
   if fault and cause=='RESTORE'then error(fault)end -- load faults stay private; native callbacks never escape
  else d.deferredRecoveryError=nil end
 end
 local function restore()
  local ok,err=pcall(function()
   root=storage.Read()
   if root then
    local valid,why=pcall(validate,root)
    if not valid then
     -- Isolate only subrecords that fail their own check; the parent must stay valid.
     -- Same-build saves only: no rebuild of shapes no current writer produces (B547).
     local checked=cp(root);unassignedTemplates(checked);local failures={};local reputationFailure
     for _,key in ipairs(isolationKeys)do
      local check=SPCStoreSubrecords.CheckOne(key,checked,same)
      if check.status=='CHECK_FAILED'or check.status=='CHECK_UNKNOWN'then
       local configuration=key=='commerce'and pcall(SPCCommerceModel.ValidateConfiguration,checked.commerce,checked)
       local repOK,repWhy=true
       if configuration then repOK,repWhy=pcall(SPCCommerceModel.ValidateReputation,checked.commerce.reputation,checked)end
       if configuration and not repOK then
        reputationFailure={state='ISOLATED',status=check.status,reason=errorText(repWhy,'COMMERCE_REPUTATION_UNKNOWN'):sub(1,180)}
        checked.commerce.reputation=nil;checked.commerceKnown=true -- no mutation of root/candidate
       else
        for _,field in ipairs(isolationFields[key])do checked[field]=nil end
        failures[key]={state='ISOLATED',status=check.status,reason=check.reason}
       end
      end
     end
     local parentOK=pcall(validate,checked);assert(parentOK,why)
     isolated,partialReputation=pendingProtection(root,failures,reputationFailure) -- observations, never irrecoverability.
    end
   end
   if root and root.deferredLifecycle then isolated,partialReputation=pendingProtection(root,isolated,partialReputation)end
   ready=true
   recoverDeferred('RESTORE')
  end)
  if not ok then fault=errorText(err,'STORE_RESTORE_FAILED');ready=false end
 end
 function d.Ready()return ready and not fault end
 function d.Status()return cp(d and {exitStatus=d.exitStatus,exitErrors=d.exitErrors,observation=d.observation,
  returnRejection=d.returnRejection,returnCandidate=d.returnCandidate,returnErrors=d.returnErrors,lastTransfer=d.lastTransfer,subrecordIsolation=isolated,reputationIsolation=partialReputation,deferredRecovery=d.deferredRecovery,deferredRecoveryErrors=d.deferredRecoveryErrors,deferredRecoveryError=d.deferredRecoveryError})end
 restore() -- before Binding/Journal/Flow/Investment register load callbacks
 -- No absence/failed getter is confirmation. A matched native ownership event is required.
 function d.IsExitTarget(c,loss)
  if not ready or fault or not root or root.stage~='HELD_TRANSFER' or not root.loss or not loss or not same(loss,root.loss) then return false end
  local ok,r=pcall(ref,c)
  return ok and same(r,loss.target) and r.owner~=root.origin.owner
 end
 function d.RegisterExit(name,fn)
  assert(type(fn)=='function' and not exits[name],'EXIT_REGISTRATION_CONFLICT');exits[name]=fn
 end
 -- Only module-supplied exact IDs: no DB/catalog enumeration or prefix matching.
 function d.RemoveOwned(c,loss,names)
  assert(d.IsExitTarget(c,loss),'EXIT_NOT_CONFIRMED')
  local rows,seen={},{};local buildings=c:GetBuildings()
  for _,name in ipairs(names) do
   assert(not seen[name],'EXIT_DUPLICATE_ID');seen[name]=true
   local row=assert(P.Info('Buildings',name),'EXIT_DEFINITION_MISSING '..name)
   assert(row.InternalOnly==true or row.InternalOnly==1,'EXIT_NON_INTERNAL_BUILDING')
   local has=P.HasBuilding(buildings,row.Index);assert(type(has)=='boolean','EXIT_CARRIER_UNKNOWN')
   rows[#rows+1]={id=row.Index,has=has}
  end
  local found=0;for _,r in ipairs(rows)do if r.has then found=found+1 end end
  for _,r in ipairs(rows) do if r.has then
   assert(d.IsExitTarget(c,loss),'EXIT_REFERENCE_CHANGED')
   P.RemoveBuilding(buildings,r.id)
   assert(P.HasBuilding(buildings,r.id)==false,'EXIT_REMOVE_UNCONFIRMED')
  end end
  if runningExit then exitReads[runningExit]={checked=#rows,removed=found}end
 end
 local function summarizeExit()
  local count=0;local pending=false
  for name in pairs(exits)do count=count+1;if not finished[name]then pending=true end end
  d.exitStatus=count==0 and 'NO_EXIT_MODULES'or pending and 'PARTIAL_HELD'or'WITHDRAWN'
 end
 local function currentExit(generation,loss)
  local safe,allowed=pcall(storage.CanExit)
  return safe and allowed==true and not committing and ready and not fault and exitTickets==generation
   and root and root.stage=='HELD_TRANSFER'and same(root.loss,loss)
 end
 local function confirmedExit(generation,c,loss)
  if not currentExit(generation,loss)then return false end
  local matched=d.IsExitTarget(c,loss) -- native reference getters may reenter
  return matched and currentExit(generation,loss)
 end
 function d.IsExitCurrent(name,c,loss,ticket,current)
  if committing or type(name)~='string'or not exits[name]or ticket==nil or not sameIdentity(exitTickets[name],ticket)then return false end
  local generation=exitTickets
  if not confirmedExit(generation,c,loss)then return false end
  if current then local ok,value=pcall(current);if not ok or value~=true then return false end end
  if not currentExit(generation,loss)then return false end
  return true
 end
 function d.ExitCompleted(name,c,loss,ticket,current)
  if not d.IsExitCurrent(name,c,loss,ticket,current)then return false end
  -- The current callback must return successfully before it can finish. An ACK
  -- inside it cannot let reentrant recapture cross the unfinished cleanup barrier.
  if runningExit~=name then finished[name]=true;d.exitErrors[name]=nil;summarizeExit()end
  return true
 end
 local function syncExitRetry()
  if autoGeneration~=exitTickets then autoGeneration=exitTickets;autoCount=0;lastSiteTurn=nil end
 end
 local function validExitTurn(turn)return type(turn)=='number'and turn>=0 and turn<2147483648 and turn%1==0 end
 function d.HeldExitPending(pid,turn)
  if exitBusy or not validExitTurn(turn)or not root or not root.loss or root.origin.owner~=pid
   or not currentExit(exitTickets,root.loss)then return false end
  syncExitRetry()
  if autoCount>=3 or type(lastSiteTurn)=='number'and turn<=lastSiteTurn then return false end
  for name in pairs(exits)do if not finished[name]and(attempts[name]or 0)<3 then return true end end
  return false
 end
 function d.RetryHeldExit(pid,turn)
  if not d.HeldExitPending(pid,turn)then return false end
  if lastSiteTurn==false then lastSiteTurn=turn;return false end -- reliable baseline only
  autoCount=autoCount+1;lastSiteTurn=turn -- consume before any reentrant native getter
  d.ExitConfirmed();return true
 end
 function d.ExitConfirmed()
  if exitBusy or committing or not ready or fault or not root or not root.loss then return end
  local generation=exitTickets;local loss=cp(root.loss)
  if not currentExit(generation,loss)then return end
  exitBusy=true -- before the first native getter, including initial site lookup
  local good,why=pcall(function()
   syncExitRetry()
   local clockOK,turn=pcall(Game.GetCurrentGameTurn)
   if not currentExit(generation,loss)then return end
   if clockOK and validExitTurn(turn)then lastSiteTurn=math.max(type(lastSiteTurn)=='number'and lastSiteTurn or turn,turn)
   elseif lastSiteTurn==nil then lastSiteTurn=false end
   local ok,c=pcall(CityManager.GetCityAt,root.origin.x,root.origin.y)
   if not currentExit(generation,loss)then return end
   local matched=ok and c and confirmedExit(generation,c,loss)
   if not currentExit(generation,loss)then return end
   if not matched then d.exitStatus='TARGET_UNAVAILABLE';return end
   foreignSeen=true
   local names={};for name in pairs(exits)do names[#names+1]=name end
   table.sort(names,function(a,b)if a=='NetworkBridge'then return b~='NetworkBridge'end;if b=='NetworkBridge'then return false end;return a<b end)
   for _,name in ipairs(names)do
    if not confirmedExit(generation,c,loss)then return end
    if not finished[name]and(attempts[name]or 0)<3 then
     exitTickets[name]=exitTickets[name]or{};local ticket=exitTickets[name]
     attempts[name]=(attempts[name]or 0)+1
     runningExit=name;local done,err=pcall(exits[name],c,cp(loss),ticket);runningExit=nil
     if not confirmedExit(generation,c,loss)then return end
     if done and err~=false then finished[name]=true;d.exitErrors[name]=nil
     else d.exitErrors[name]=done and 'EXIT_CLEANUP_UNCONFIRMED'or errorText(err,'EXIT_CLEANUP_FAILED')
      noteFailure(shared,'EXIT',d.exitErrors[name],root.origin.x,root.origin.y,name..':'..attempts[name])end
    end
   end
   if not currentExit(generation,loss)then return end
   d.exitErrors.RUNTIME=nil;summarizeExit() -- includes registrations made during callbacks
  end)
  runningExit=nil;exitBusy=false -- diagnostic/observer failures cannot latch the owner
  if not good and currentExit(generation,loss)then
   d.exitErrors.RUNTIME=errorText(why,'EXIT_RUNTIME_FAILED');d.exitStatus='PARTIAL_HELD'
   noteFailure(shared,'EXIT',d.exitErrors.RUNTIME,root.origin.x,root.origin.y,'RUNTIME')
  end
 end
 local function returnCurrent(generation,revision,loss,c,current,registration)
  if not currentExit(generation,loss)or root.revision~=revision or returnRevision~=registration then return false end
  local ok,observed=pcall(ref,c)
  return ok and same(observed,current)and currentExit(generation,loss)and root.revision==revision and returnRevision==registration
 end
 local function runReturns(generation,revision,loss,c,current,registration)
  local names={};for name in pairs(returns)do names[#names+1]=name end
  table.sort(names,function(a,b)
   local ap,bp=returnPhase[a]or 3,returnPhase[b]or 3
   if ap~=bp then return ap<bp end;return a<b
  end)
  local errors={};d.returnErrors=errors
  for _,name in ipairs(names)do
   assert(returnCurrent(generation,revision,loss,c,current,registration),'RETURN_CONTEXT_CHANGED')
   local ok,value=pcall(returns[name],loss.origin.owner,c)
   if not ok or value==false then errors[name]=ok and 'RETURN_CALLBACK_UNCONFIRMED'or errorText(value,'RETURN_CALLBACK_FAILED'):sub(1,180)end
  end
  assert(returnCurrent(generation,revision,loss,c,current,registration),'RETURN_CONTEXT_CHANGED')
  assert(returnRevision==registration,'RETURN_REGISTRATION_CHANGED')
  local failed={};for name in pairs(errors)do failed[#failed+1]=name end;table.sort(failed)
  assert(#failed==0,'RETURN_CALLBACK_FAILED '..table.concat(failed,','))
 end
 local function recapture(c,current,newOwner,newID,oldOwner,transferType)
  if not root.loss or root.stage~='HELD_TRANSFER' or newOwner~=root.origin.owner
   or oldOwner~=root.loss.target.owner or newID~=current.cityID or current.owner~=newOwner then return false end
  local generation,revision,loss,registration=exitTickets,root.revision,cp(root.loss),returnRevision
  d.returnCandidate=current.owner..'/'..current.cityID..' from '..tostring(oldOwner)
  d.returnRejection=nil -- latest matched attempt; diagnostics only
  assert(P.IsTestPlayer(newOwner),'RETURN_PLAYER_UNCONFIRMED')
  local token=c:GetProperty(M.Keys.TOKEN);local proof;local evidence
  if token~=root.base.token then
   assert(token==nil,'RETURN_BINDING_CONFLICT')
   assert(not transitionFault,transitionFault)
   assert(foreignSeen and transition,'RETURN_CHAIN_MISSING')
   proof=cp(transition);proof.transferred=eventSequence
   evidence='NATIVE_TRANSITION_V1'
   local peaceful=peacefulReason(P,transferType)
   assert(not (conquest and peaceful),'RETURN_CONQUEST_CONFLICT')
   if foundation then
    -- A gift can send CityBuilt before removal of the old foreign endpoint.
    -- Its typed terminal event can disambiguate that specific sequence.
    proof.foundation=cp(foundation)
    if conquest then
     proof.version=2;proof.conquest=cp(conquest)
    else
     assert(peaceful,'RETURN_NEW_FOUNDATION')
     local destination=CityManager.GetCity(newOwner,newID)
     assert(destination and same(ref(destination),current),'RETURN_DESTINATION_UNCONFIRMED')
     proof.version=3;evidence=peaceful
    end
    assert(validTransition(proof,root.loss,current,evidence),'RETURN_FOUNDATION_CONFLICT')
   elseif conquest then
    assert(conquest.turn==proof.turn and conquest.fromOwner==root.loss.target.owner and same(conquest.to,current)
     and conquest.sequence<proof.removed,'RETURN_CONQUEST_CONFLICT')
   end
   assert(proof.turn==Game.GetCurrentGameTurn() and validTransition(proof,root.loss,current,evidence),'RETURN_CHAIN_INCOMPLETE')
  end
  local count=0;for name in pairs(exits)do count=count+1;assert(finished[name],'RETURN_WITHDRAWAL_UNCONFIRMED')end
  assert(count>0,'RETURN_WITHDRAWAL_UNCONFIRMED')
  local _,currentInvestment=R.Current(root)
  assert(not currentInvestment or currentInvestment.pending==nil,'RETURN_PENDING_INVESTMENT')
  -- Rebind the current district reference, never invent new historical completion.
  local first
  if root.progression~='UNASSIGNED' then
  for _,district in Players[newOwner]:GetDistricts():Members()do
   local city=district:GetCity();local row=P.Info('Districts',district:GetType())
   if city and same(ref(city),current) and row and row.DistrictType==root.base.first.type and district:IsComplete() then
    assert(not first,'RETURN_DISTRICT_AMBIGUOUS');first=cp(root.base.first);first.districtID=district:GetID()
   end
  end
  assert(first,'RETURN_DISTRICT_UNAVAILABLE')
  end -- P0 has no historical professional district to rebind.
  local n=cp(root)
  if R.Current(n).specialization=='INDUSTRY' and not isolated.templateLifecycle then
   -- Preserve reliable city experience; current eligible buildings are unioned
   -- by Standardization only after the authoritative return is committed.
   if n.templatesCaptured and n.templates then
    assert(shared.Standardization and shared.Standardization.ValidateHistory,'RETURN_TEMPLATE_VALIDATOR_UNAVAILABLE')
    shared.Standardization.ValidateHistory(c,n.templates)
   end -- missing pre-loss history holds Standardization reads, not Identity/Potential
   if n.templateLifecycle then n.templateLifecycle.reconcilePending=true end
  end
  if n.restructuring then
   local s=n.restructuring
   if s.phase=='DISCARDED' then
    local candidates={}
    for _,district in Players[newOwner]:GetDistricts():Members()do
     local dc=district:GetCity();local row=P.Info('Districts',district:GetType())
     if dc and same(ref(dc),current) and row and district:IsComplete() then
      local kind=P.Family and P.Family(row.DistrictType) or P.Families[row.DistrictType]
      if kinds[kind]then candidates[kind]=true end
     end
    end
    n.restructuring=R.Recapture(s,candidates,Game.GetCurrentGameTurn())
   elseif s.phase=='SETTLED' then
    local mapped
    for _,district in Players[newOwner]:GetDistricts():Members()do
     local dc=district:GetCity();local row=P.Info('Districts',district:GetType())
     if dc and same(ref(dc),current) and row and row.DistrictType==s.first.type and district:IsComplete()then
      assert(not mapped,'REST_RETURN_DISTRICT_AMBIGUOUS');mapped=district:GetID()
     end
    end
    assert(mapped,'REST_RETURN_DISTRICT_UNAVAILABLE');s.first.districtID=mapped
    if s.investment then s.investment.anchor.first=cp(s.first)end
   end
  end
  -- Reset samples/quotes before making facts available. No callback applies yields.
  runReturns(generation,revision,loss,c,current,registration)
  if not isolated.commerce and n.commerce then n.commerce=commerceTransition(n,'Resume',newOwner,Game.GetCurrentGameTurn())end
  local resumedTradition=false
  if not isolated.researchTradition and n.researchTradition then
   n.researchTradition=SPCResearchTradition.ResumeOwner(n.researchTradition,Game.GetCurrentGameTurn(),R.Current(n).specialization)
   resumedTradition=true
  end
  n.lastLoss=n.loss;n.loss=nil;n.stage='ACTIVE';n.current=current;n.currentFirst=first;n.returnEvidence=evidence or 'CityTransfered+original_binding';n.returnProof=proof;n.referenceInvalidated=nil
  captureDeferred(n,true)
  assert(returnCurrent(generation,revision,loss,c,current,registration),'RETURN_CONTEXT_CHANGED')
  n.revision=n.revision+1;save(n)
  finished={};attempts={};exitTickets={};resetChain();d.exitErrors={};d.exitStatus='NOT_CONFIRMED';d.returnStatus='CONFIRMED_CURRENT_FACTS_REQUIRED'
  if resumedTradition then publishFact(shared,c,'TRADITION_COMMITTED',n,nil,'TRADITION')end
  return true
 end
 -- One tenure end per record: a confirmed loss or the destruction of an ACTIVE city.
 local lossReasons={engineering='EST_OWNER_CHANGED',manuscript='RMS_OWNER_CHANGED',dialogue='易主取消未完成对话；已成功历史保留',
  capital='CAPITAL_OWNER_CHANGED',development='DEVELOPMENT_OWNER_CHANGED'}
 local destroyReasons={engineering='EST_CITY_DESTROYED',manuscript='RMS_CITY_DESTROYED',dialogue='城市被摧毁，取消未完成对话；已成功历史保留',
  capital='CAPITAL_CITY_DESTROYED',development='DEVELOPMENT_CITY_DESTROYED'}
 function endTenure(n,why)
  if not isolated.claimTimer then n.claimTimer=nil end
  if n.restructuring and (n.restructuring.phase=='REALLOCATING' or n.restructuring.phase=='CONSUMING')then n.restructuring=R.Discard(n.restructuring)end
  if not isolated.engineering and n.engineering then n.engineering=SPCEngineeringStudyModel.Cancel(n.engineering,why.engineering)end
  if not isolated.manuscript and n.manuscript then n.manuscript=SPCResearchManuscriptModel.Cancel(n.manuscript,why.manuscript)end
  if not isolated.dialogue and n.dialogue then n.dialogue=SPCDialogueProjectModel.Cancel(n.dialogue,why.dialogue)end
  if not isolated.researchTradition and n.researchTradition then n.researchTradition.state='OWNER_POLICY_UNRESOLVED' end
  if not isolated.capital and n.capital then
   local C=SPCCapitalInvestmentModel
   n.capital=C.Encode(C.Terminate(C.Decode(n.capital),why.capital))
  end
  if not isolated.development and n.development then
   local D=SPCDevelopmentInvestmentModel
   n.development=D.Encode(D.Terminate(D.Decode(n.development),why.development))
  end
 end
 function resetChain()
  transition=nil;transitionFault=nil;firstTransitionFault=nil;conquest=nil;foundation=nil;foreignSeen=false;successor=nil
 end
 -- A foreign-to-foreign hop while HELD. The endpoint moves only on a complete
 -- same-turn chain whose city still names this record's founder.
 function hop(c,current,transferType)
  local ok,why=pcall(function()
   assert(not transitionFault,transitionFault)
   assert(foreignSeen and transition and transition.initialized,'HOP_CHAIN_MISSING')
   assert(transition.turn==Game.GetCurrentGameTurn() and same(transition.to,current) and same(transition.from,root.loss.target),'HOP_CHAIN_INCOMPLETE')
   local peaceful=peacefulReason(P,transferType)
   if conquest then
    assert(not peaceful and conquest.fromOwner==root.loss.target.owner and same(conquest.to,current)
     and conquest.turn==transition.turn and conquest.sequence<transition.added,'HOP_CONQUEST_CONFLICT')
   else assert(peaceful,'HOP_TRANSFER_TYPE_UNCONFIRMED')end
   local founder=founderOf(root);assert(founder~=nil,'HOP_FOUNDER_UNKNOWN')
   local read,original=pcall(function()return c:GetOriginalOwner()end)
   assert(read and type(original)=='number','HOP_FOUNDER_UNAVAILABLE')
   assert(original==founder,'HOP_FOUNDER_MISMATCH')
   local token=c:GetProperty(M.Keys.TOKEN);assert(token==nil or token==root.base.token,'HOP_BINDING_CONFLICT')
   local n=cp(root);local hops=n.loss.hops or {}
   assert(#hops<64,'HOP_LIMIT')
   hops[#hops+1]={from=cp(root.loss.target),to=cp(current),turn=transition.turn,evidence=conquest and conquestEvidence or peaceful}
   n.loss.hops=hops;n.loss.target=cp(current);n.loss.removed=nil;n.revision=n.revision+1;save(n)
   -- Finished withdrawals stay finished: their carriers left with the old endpoint.
   attempts={};exitTickets={};resetChain();d.hopRejection=nil
  end)
  if not ok then
   local text=errorText(why,'HOP_READ_FAILED');d.hopRejection=text:match('[A-Z][A-Z_]+[A-Z]') or text:sub(1,120)
   noteFailure(shared,'HOP',d.hopRejection,root.origin.x,root.origin.y)
  end
 end
 local function siteRemoved()
  return root.stage=='HELD_TRANSFER' and root.loss~=nil and root.loss.removed~=nil
   or root.stage=='ACTIVE' and root.referenceInvalidated==true
 end
 function d.RemovalObserved()return ready and not fault and root~=nil and siteRemoved() or false end
 -- Razing has no native event. The site is destroyed only after the city on it was
 -- removed, and then it is either empty or holds a successor founded there: an
 -- add/initialize run with no CityTransfered whose founder is its owner.
 local function destroy(founding)
  assert(siteRemoved(),'DESTROY_REMOVAL_UNOBSERVED')
  assert(not transitionFault,transitionFault)
  local site=root.origin;local c=CityManager.GetCityAt(site.x,site.y)
  local evidence,next
  if not c then
   local plot=assert(Map.GetPlot(site.x,site.y),'DESTROY_PLOT_UNAVAILABLE')
   assert(plot:IsCity()==false,'DESTROY_SITE_UNCONFIRMED')
   evidence='REMOVED+EMPTY_SITE'
  else
   local chain=root.stage=='ACTIVE' and successor or transition;local r=ref(c)
   assert(chain and chain.initialized and same(chain.to,r),'DESTROY_SUCCESSOR_UNOBSERVED')
   assert(not chain.transferred,'DESTROY_SUCCESSOR_TRANSFERRED')
   local read,original=pcall(function()return c:GetOriginalOwner()end)
   assert(read and original==r.owner,'DESTROY_SUCCESSOR_FOUNDER_MISMATCH')
   if founding then assert(same(ref(founding),r),'DESTROY_SUCCESSOR_CONFLICT')end
   evidence='REMOVED+FOUNDED_SUCCESSOR';next=r
  end
  local n=cp(root)
  if n.stage=='ACTIVE' then endTenure(n,destroyReasons)end -- a loss already ended a HELD tenure
  n.destroyed={evidence=evidence,turn=Game.GetCurrentGameTurn(),from=cp(n.loss and n.loss.target or n.current or n.origin),successor=next}
  n.stage='DESTROYED';n.revision=n.revision+1;save(n)
  finished={};attempts={};exitTickets={};resetChain();d.destroyRejection=nil
  storage.Release()
 end
 -- Founding path: raises so the admission fails with the named reason.
 function d.SettleFounding(c)
  assert(ready and not fault and root,'DESTROY_RECORD_UNAVAILABLE')
  local ok,why=pcall(destroy,c)
  if not ok then noteFailure(shared,'DESTROY',errorText(why,'DESTROY_FAILED'),root.origin.x,root.origin.y);error(why,0)end
 end
 -- Turn and load boundaries: every event run has ended, so a missing transfer is final.
 function d.SettleRemoval()
  if not ready or fault or not root or not siteRemoved() then return end
  local ok,why=pcall(destroy)
  if not ok then
   local text=errorText(why,'DESTROY_FAILED');local code=text:match('[A-Z][A-Z_]+[A-Z]') or text:sub(1,120)
   if d.destroyRejection~=code then d.destroyRejection=code;noteFailure(shared,'DESTROY',code,root.origin.x,root.origin.y)end
  end
 end
 local function reconcile(newOwner,newID,oldOwner,transferType,returnGuarded)
  if not ready or fault or not root then return end
  local returning=root.loss and root.stage=='HELD_TRANSFER'and newOwner==root.origin.owner and oldOwner==root.loss.target.owner
  if returning and not returnGuarded then if returnBusy then return end;returnBusy=true end
  if newOwner~=nil then d.lastTransfer=tostring(oldOwner)..' → '..tostring(newOwner)..'/'..tostring(newID)end
  local ok,err=pcall(function()
   local c=CityManager.GetCityAt(root.origin.x,root.origin.y)
   if not c then d.observation='UNKNOWN_CITY';return end
   local current=ref(c)
   if type(current.owner)~='number' or current.owner<0 or type(current.cityID)~='number' then d.observation='UNKNOWN_OWNER';return end
   if recapture(c,current,newOwner,newID,oldOwner,transferType) then return
   elseif not root.loss and current.owner~=root.origin.owner and oldOwner==root.origin.owner
    and newOwner==current.owner and newID==current.cityID then
    local n=cp(root);n.stage='HELD_TRANSFER';n.revision=n.revision+1
    endTenure(n,lossReasons)
    n.ownerChanges=(n.ownerChanges or 0)+1
    if not isolated.commerce and n.commerce then n.commerce=commerceTransition(n,'OwnerChanged',current.owner,Game.GetCurrentGameTurn())end
    n.loss={origin=cp(root.origin),target=current,evidence='CityTransfered+live_reference'};captureDeferred(n,false);save(n)
    finished={};attempts={};exitTickets={};d.exitErrors={};transition=nil;transitionFault=nil;firstTransitionFault=nil;conquest=nil;foundation=nil;foreignSeen=false;successor=nil
   elseif root.loss and root.stage=='HELD_TRANSFER' and newOwner~=nil and newOwner~=root.origin.owner
    and oldOwner==root.loss.target.owner and newOwner==current.owner and newID==current.cityID then
    hop(c,current,transferType)
   end
   d.observation='READABLE'
  end)
  if returning and not returnGuarded then returnBusy=false end
  if not ok then
   local text=errorText(err,'RETURN_READ_FAILED');d.observation='UNKNOWN: '..text;d.returnRejection=text:match('RETURN_[A-Z_]+') or d.returnRejection
   local detail -- which withdrawals were still open: done 'of' total, then name:attempts
   if d.returnRejection=='RETURN_WITHDRAWAL_UNCONFIRMED' then
    local open,total={},0;for name in pairs(exits)do total=total+1;if not finished[name]then open[#open+1]=name..':'..(attempts[name]or 0)end end
    table.sort(open);detail=(total-#open)..'of'..total
    for i,v in ipairs(open)do
     if #detail+#v+8>100 then detail=detail..'|+'..(#open-i+1);break end
     detail=detail..'|'..v
    end
   end
   noteFailure(shared,'RETURN',d.returnRejection or text:sub(1,120),root.origin.x,root.origin.y,detail)
  end
  d.ExitConfirmed()
 end
 -- Manager forwards bounded native events; each record retains its own state.
 function d.Handle(name,...)
  if name=='LoadScreenClose' then reconcile();recoverDeferred('LOAD_COMPLETE');d.SettleRemoval();return end
  if not ready or fault or not root or root.stage=='DESTROYED' then return end
  local owner,id,x,y=...
  if name=='CityTransfered'and root.loss and root.stage=='HELD_TRANSFER'and owner==root.origin.owner and x==root.loss.target.owner then
   if returnBusy then return end;returnBusy=true -- protects Handle's relevance lookup too
   local arguments={...};local argumentCount=select('#',...)
   local ok,why=pcall(function()
    local c=CityManager.GetCityAt(root.origin.x,root.origin.y);if not c then return end
    local r=ref(c);if r.owner~=owner or r.cityID~=id then return end
    if transition then transition.transferred=true end
    pcall(observe,name,unpack(arguments,1,argumentCount))
    reconcile(owner,id,x,y,true)
   end)
   returnBusy=false
   if not ok then local text=errorText(why,'RETURN_READ_FAILED');d.observation='UNKNOWN: '..text;d.returnRejection='RETURN_READ_FAILED'end
   return
  end
  local relevant=false
  if name=='CityConquered' then local _,_,_,cx,cy=...;relevant=cx==root.origin.x and cy==root.origin.y
  elseif name=='CityTransfered' then
   local ok,c=pcall(CityManager.GetCityAt,root.origin.x,root.origin.y)
   if ok and c then local good,r=pcall(ref,c);relevant=good and r.owner==owner and r.cityID==id end
  elseif name=='CityRemovedFromMap' then
   for _,r in ipairs({root.current or root.origin,root.loss and root.loss.target or {},transition and transition.to or {}})do
    if r.owner==owner and r.cityID==id then relevant=true end
   end
  else relevant=x==root.origin.x and y==root.origin.y end
  if not relevant then return end
  pcall(observe,name,...)
  if name=='CityTransfered' then
   if transition then transition.transferred=true end;if successor then successor.transferred=true end
   reconcile(...)
  elseif name=='CityConquered' then
   if not pcall(trackConquest,...) then transitionFault='RETURN_CHAIN_READ_FAILED'end
   rememberFault(name)
  else trackSafely(name,...);reconcile();if name=='CityInitialized'then recoverDeferred('CITY_INITIALIZED')end end
 end
 return d
end

-- Production new-game authority. Current-build new games and same-build saves only.
function SPCCityProgressionStore.Start(P,shared)
 local M=SPCCityIdentityRead;local cp=M.Copy;local KEY=SPCCityProgressionStore.KEY
 local store={};shared.CityProgressionStore=store
 local envelope,fault,writing;local workers={};local exits,returns={},{}
 -- A terminal first-selection fault is session-local, not a saved recovery log.
 -- It never changes another city's record or disables established ability reads.
 local completionSourceFailure;local completionErrorPrints=0
 local function completionText(value)
  local ok,text=pcall(tostring,value)
  return ok and type(text)=='string' and text:gsub('[\r\n]',' '):sub(1,180) or 'COMPLETION_CALLBACK_ERROR'
 end
 local function completionError(pid,id,why,terminal)
  local reason=completionText(why)
  if terminal and not completionSourceFailure then
   completionSourceFailure={owner=pid,reason=reason}
   pcall(print,'[SPC][STORE_COMPLETION_ERROR] owner='..tostring(pid)..' scope=UNATTRIBUTED first_selection=STOPPED reason='..reason)
  elseif not terminal and completionErrorPrints<8 then
   completionErrorPrints=completionErrorPrints+1
   pcall(print,'[SPC][STORE_COMPLETION_ERROR] owner='..tostring(pid)..' city='..tostring(id)..' scope=CITY reason='..reason)
  end
 end
 local index,positions,capacity;local initialized=false;local freshHistoryStart=false
 local INDEX=SPCCityProgressionStore.INDEX;local PREFIX=SPCCityProgressionStore.RECORD
 local initializeNew
 -- Session-only reservations for held/incomplete records. The committed envelope
 -- remains the normal source; no second all-record reference index is maintained.
 local reservations={}
 local function int(v)return type(v)=='number' and v>=0 and v<1000000000 and v%1==0 end
 local function referenceKey(r)
  if type(r)~='table' then return nil end
  if r.stage=='DESTROYED' then return type(r.base)=='table' and type(r.base.token)=='string' and 'DESTROYED:'..r.base.token or nil end
  local a
  -- Presence, not truthiness: malformed selected endpoints must not fall back.
  if r.loss~=nil then
   if type(r.loss)~='table' then return nil end
   a=r.loss.target
  elseif r.current~=nil then a=r.current
  else a=r.origin end
  if type(a)~='table' or not int(a.owner) or not int(a.cityID) then return nil end
  return string.format('%d:%d',a.owner,a.cityID)
 end
 local function checkReference(token,reference)
  assert(reference,'STORE_CURRENT_REFERENCE')
  for other,r in pairs(envelope.records)do if other~=token then
   local occupied=referenceKey(r)
   assert(occupied,'STORE_REFERENCE_UNKNOWN')
   assert(reference~=occupied,'STORE_REFERENCE_COLLISION')
  end end
  for other,reserved in pairs(reservations)do if other~=token then
   assert(not reserved.unknown,'STORE_REFERENCE_UNKNOWN')
   assert(reference~=reserved.reference,'STORE_REFERENCE_COLLISION')
  end end
 end
 local function same(a,b)
  if type(a)~=type(b)then return false end;if type(a)~='table'then return a==b end
  for k,v in pairs(a)do if not same(v,b[k])then return false end end
  for k in pairs(b)do if a[k]==nil then return false end end;return true
 end
 -- A failed write never promotes its candidate. Occupancy follows actual readback,
 -- including stale/ordinary writes: a different or unreadable endpoint is UNKNOWN.
 local function protectFailed(token,before,value,readOK,observed)
  local oldRef=referenceKey(before);local candidateRef=referenceKey(value)
  if readOK and observed==nil then
   reservations[token]=before==nil and {reference=candidateRef} or nil -- incomplete registration keeps its index endpoint
   return
  end
  local actual=readOK and referenceKey(observed) or nil
  if actual and (actual==oldRef or actual==candidateRef) then
   reservations[token]=actual~=oldRef and {reference=actual} or nil
  else
   reservations[token]={unknown=true,reference=candidateRef~=oldRef and candidateRef or nil}
  end
 end
 local function check()assert(not fault,fault or 'STORE_COLLECTION_HELD')end
 local function count()return index and index.counter or 0 end
 function store.RecordCount()return count()end
 local function make(token,admitting)
  local storage={}
  storage.Check=check
  storage.CanExit=function()return not fault and not writing end -- pure collection barrier
  -- A destroyed record frees its site for a new city; its index entry and history stay.
  function storage.Release()
   local r=envelope.records[token];assert(r and r.stage=='DESTROYED','STORE_RELEASE_NOT_DESTROYED')
   local pos=r.origin.x..':'..r.origin.y;if positions[pos]==token then positions[pos]=nil end
  end
  function storage.Read()
   check()
   if not admitting then
    assert(not (reservations[token] and reservations[token].unknown),'STORE_REFERENCE_UNKNOWN')
    assert(envelope.records[token],'REGISTRATION_INCOMPLETE')
   end
   return cp(envelope.records[token])
  end
  function storage.Write(old,value,observeFailure)
   check();assert(not writing,'STORE_COLLECTION_BUSY');assert(same(envelope.records[token],old),'STORE_STALE')
   assert(value.base.token==token,'STORE_TOKEN_CHANGED')
   local key=PREFIX..token;local before=envelope.records[token]
   local readOK,observed=pcall(function()return cp(Game:GetProperty(key))end)
   if not readOK or not same(observed,before) then
    if observeFailure then pcall(observeFailure,'PREWRITE',readOK,observed,before,'NOT_CALLED',false)end
    protectFailed(token,before,value,readOK,observed)
    error('STORE_RECORD_STALE')
   end
   local current=assert(referenceKey(value),'STORE_CURRENT_REFERENCE')
   -- Full worker validation and old-value checks still run. Only unchanged
   -- committed endpoints skip the cross-record uniqueness walk.
   if current~=referenceKey(before) then checkReference(token,current)end
   writing=true
   -- Even a throwing setter may have applied. Read once while the lock is held.
   local result=SPCPropertyCell.WriteReadback(function()P.SetProperty(Game,key,cp(value))end,
    function()return cp(Game:GetProperty(key))end)
   local ok,err=result.writeReturned,result.writeResult
   readOK,observed=result.readReturned,result.observed
   local confirmed=ok and readOK and same(observed,value)
   if not confirmed then
    -- Diagnostics use the already obtained readback. Observer failure cannot alter guards.
    if observeFailure then pcall(observeFailure,'POSTWRITE',readOK,observed,value,ok and 'RETURNED' or 'THREW',readOK and same(observed,value))end
    protectFailed(token,before,value,readOK,observed)
   end
   writing=false
   assert(confirmed,not ok and err or 'STORE_WRITE_UNCONFIRMED')
   envelope.records[token]=cp(value);reservations[token]=nil
  end
  local w=CreateProgressionRecord(P,shared,storage)
  workers[token]=w
  for name,fn in pairs(exits)do w.RegisterExit(name,fn)end
  for name,fn in pairs(returns)do w.RegisterReturn(name,fn)end
  return w
 end
 local function copyIndex(v)
  assert(type(v)=='table' and v.schema==3 and int(v.counter) and v.counter<=capacity and type(v.entries)=='table','UNSUPPORTED_SAVE_SCHEMA')
  local out={schema=3,counter=v.counter,entries={}};local seen={};local n=0
  for token,a in pairs(v.entries)do
   n=n+1;assert(n<=capacity,'INDEX_LIMIT')
   assert(type(token)=='string' and type(a)=='table' and int(a.owner) and int(a.cityID) and int(a.x) and int(a.y)
    and int(a.serial) and a.serial>0 and a.serial<=v.counter and token=='DEV-B013-P'..a.owner..'-'..a.serial
    and not seen[a.serial],'INDEX_ENTRY')
   seen[a.serial]=true;out.entries[token]=cp(a)
  end
  assert(n==v.counter,'INDEX_INCOMPLETE');return out
 end
 local function loadIndex(v)
  index=copyIndex(v);positions={};envelope={records={}};reservations={}
  for token,a in pairs(index.entries)do
   local readOK,row=pcall(function()return cp(Game:GetProperty(PREFIX..token))end)
   if not (readOK and type(row)=='table' and row.stage=='DESTROYED') then
    local pos=a.x..':'..a.y;assert(not positions[pos],'STORE_LOCATION_COLLISION');positions[pos]=token
   end
   local good=readOK and pcall(function()
    if row~=nil then assert(type(row)=='table' and (row.schema==2 or row.schema==3) and type(row.binding)=='table' and row.binding.schema==2 and same(row.origin,{owner=a.owner,cityID=a.cityID,x=a.x,y=a.y}) and type(row.base)=='table' and row.base.token==token,'INDEX_RECORD_CONFLICT')end
   end)
   if good then
    envelope.records[token]=row
    if row==nil then reservations[token]={reference=referenceKey({origin=a})}
    elseif not referenceKey(row) then reservations[token]={unknown=true}end
   else reservations[token]={unknown=true}end
   -- Index/location reservations survive. A bad/missing record holds only its worker.
   make(token)
  end
  local refs={}
  for _,row in pairs(envelope.records)do
   local key=referenceKey(row)
   if key then assert(not refs[key],'STORE_REFERENCE_COLLISION');refs[key]=true end
  end
  for _,reserved in pairs(reservations)do
   local key=reserved.reference
   if key then assert(not refs[key],'STORE_REFERENCE_COLLISION');refs[key]=true end
  end
  initialized=true
 end
 local ok,err=pcall(function()
  local width,height=Map.GetGridSize();assert(int(width) and width>0 and int(height) and height>0,'MAP_SIZE_UNAVAILABLE')
  capacity=width*height;assert(capacity<1000000000,'MAP_SIZE_INVALID')
  envelope={records={}};positions={}
  local v=Game:GetProperty(INDEX)
  if v~=nil then loadIndex(v)
  elseif Game:GetProperty(KEY)~=nil then error('OLD_SAVE_UNSUPPORTED_START_NEW_GAME')end
 end)
 if not ok then fault=tostring(err)end
 initializeNew=function()
  if fault or initialized then return end
  local ok,err=pcall(function()
   -- Supported games enable the Mod from creation. No mid-game/old-save adoption.
   -- Existing index loads above; absent index requires the pristine start state below.
   assert(Game.GetCurrentGameTurn()==GameConfiguration.GetStartTurn(),'NOT_NEW_GAME_START')
   local humans=0
   for pid,player in pairs(Players)do
    assert(Game:GetProperty('SPC_DEV_BINDING_B013_P'..pid)==nil,'OLD_BINDING_SAVE_UNSUPPORTED')
    if P.IsTestPlayer(pid)then
     humans=humans+1
     for _ in player:GetCities():Members()do error('EXISTING_CITY_SAVE_UNSUPPORTED')end
    end
   end
   assert(humans==1,'LOCAL_HUMAN_UNCONFIRMED')
   assert(Game:GetProperty(INDEX)==nil and Game:GetProperty(KEY)==nil,'SAVE_AUTHORITY_CHANGED')
   local value={schema=3,counter=0,entries={}}
   P.SetProperty(Game,INDEX,value);assert(same(Game:GetProperty(INDEX),value),'INDEX_WRITE_UNCONFIRMED')
   loadIndex(value);freshHistoryStart=true
  end)
  if not ok then fault=tostring(err)end
 end
 local function find(c)
  check();if not c then return nil end
  local token=positions[c:GetX()..':'..c:GetY()];return token and workers[token]
 end
 local function requireCity(c)return assert(find(c),'CITY_NOT_REGISTERED')end
 function store.Owns(c)
  if fault then return true end -- unreadable collection cannot safely authorize any legacy fallback
  return find(c)~=nil
 end
 function store.IsRecaptured(c)local w=find(c);return w and w.IsRecaptured(c) or false end
 function store.ClaimState(pid,c)return requireCity(c).ClaimState(pid,c)end
 function store.WriteClaimTimer(pid,c,old,value)return requireCity(c).WriteClaimTimer(pid,c,old,value)end
 function store.ClaimComplete(pid,c,e)return requireCity(c).ClaimComplete(pid,c,e)end
 -- Locator only: a reliable index token can identify a held/former-holder site.
 -- It grants no ACTIVE/history/transaction eligibility and never follows a raw
 -- City Property. Existing worker/current-native checks still govern every use.
 function store.ReferenceToken(c)
  check();assert(not writing,'STORE_COLLECTION_BUSY')
  local x,y=c:GetX(),c:GetY()
  assert(initialized and positions,'STORE_REFERENCE_NOT_READY')
  return positions[x..':'..y]
 end
 -- Existing position/worker indexes only; no native getter, storage.Check, fact read or scan.
 local function trainingWorker(pid,id,x,y)
  if not(int(pid)and int(id)and int(x)and int(y))then return nil,'INVALID_REFERENCE'end
  if fault then return nil,'COLLECTION_FAILED'end
  if not initialized then return nil,'COLLECTION_NOT_READY'end
  local token=positions and positions[tostring(x)..':'..tostring(y)]
  local w=token and workers[token]
  return w,w and nil or 'UNREGISTERED'
 end
 function store.TrainingInputStamp(pid,id,x,y)
  local w,why=trainingWorker(pid,id,x,y)
  if w then return w.TrainingInputStamp(pid,id,x,y)end;return why
 end
 function store.CarrierReferenceStamp(pid,id,x,y,token)
  if writing then return nil end
  local w=trainingWorker(pid,id,x,y)
  return w and w.CarrierReferenceStamp(pid,id,x,y,token)or nil
 end
 function store.ObserveTrainingFacts(pid,id,x,y,token,state,issuer,serial,input)
  local w=trainingWorker(pid,id,x,y)
  return w and w.ObserveTrainingFacts(pid,id,x,y,token,state,issuer,serial,input)or false
 end
 function store.BeginTrainingBindingObservation(pid,id,x,y,token)
  local w=trainingWorker(pid,id,x,y)
  return w and w.BeginTrainingBindingObservation(pid,id,x,y,token)or nil
 end
 function store.FinishTrainingBindingObservation(pid,id,x,y,ticket,ok,value)
  local w=trainingWorker(pid,id,x,y)
  return w and w.FinishTrainingBindingObservation(ticket,ok,value)or false
 end
 function store.HistoricalReference(c)return requireCity(c).HistoricalReference(c)end
 function store.IndustryHistoryStamp(c)return requireCity(c).IndustryHistoryStamp(c)end
 function store.HistoryStartStatus()
  if fault then return 'HELD' end
  if not initialized then return 'WAITING' end
  return freshHistoryStart and 'FRESH' or 'EXISTING'
 end
 function store.RestructuringExit(c)return requireCity(c).RestructuringExit(c)end
 function store.ConfirmRestructuringConsumption(pid,c,team)return requireCity(c).ConfirmRestructuringConsumption(pid,c,team)end
 function store.RestructuringState(pid,c)return requireCity(c).RestructuringState(pid,c)end
 function store.InstitutionSummary(pid,c)return requireCity(c).InstitutionSummary(pid,c)end
 function store.InstitutionArchive(pid,c)return requireCity(c).InstitutionArchive(pid,c)end
 function store.BeginRestructuring(pid,c,team,receipt)return requireCity(c).BeginRestructuring(pid,c,team,receipt)end
 function store.ConfigureRestructuring(pid,c,team,kind,first)return requireCity(c).ConfigureRestructuring(pid,c,team,kind,first)end
 function store.FinishRestructuring(pid,c,team)return requireCity(c).FinishRestructuring(pid,c,team)end
 function store.FactStamp(pid,c)
  if not store.Owns(c)then return nil end
  return requireCity(c).FactStamp(pid,c)
 end
 function store.Base(pid,c)return requireCity(c).Base(pid,c)end
 function store.Investment(pid,c)return requireCity(c).Investment(pid,c)end
 function store.WriteInvestment(pid,c,old,value)return requireCity(c).WriteInvestment(pid,c,old,value)end
 function store.ExpeditionInsights(pid,c)return requireCity(c).ExpeditionInsights(pid,c)end
 function store.AddExpeditionInsight(pid,c,civ,category,turn)return requireCity(c).AddExpeditionInsight(pid,c,civ,category,turn)end
 function store.CommerceState(pid,c)return requireCity(c).CommerceState(pid,c)end
 function store.WriteCommerce(pid,c,old,value)return requireCity(c).WriteCommerce(pid,c,old,value)end
 function store.CapitalState(pid,c)return requireCity(c).CapitalState(pid,c)end
 function store.WriteCapital(pid,c,old,value,observeFailure)return requireCity(c).WriteCapital(pid,c,old,value,observeFailure)end
 function store.DevelopmentState(pid,c)return requireCity(c).DevelopmentState(pid,c)end
 function store.WriteDevelopment(pid,c,old,value,observeFailure)return requireCity(c).WriteDevelopment(pid,c,old,value,observeFailure)end
 function store.VisitDevelopment(pid,fn)
  check();assert(P.IsTestPlayer(pid),'DEVELOPMENT_OWNER_CHANGED')
  local firstError
  for _,w in pairs(workers)do local ok,err=pcall(w.VisitDevelopment,pid,fn);if not ok then firstError=firstError or err end end
  assert(not firstError,firstError)
 end
 function store.InstitutionHistory(pid,c)return requireCity(c).InstitutionHistory(pid,c)end
 function store.CapitalReference(token)
  check();return assert(workers[token],'CAPITAL_REFERENCE_UNAVAILABLE').CapitalReference()
 end
 function store.VisitCapital(pid,fn)
  check();assert(P.IsTestPlayer(pid),'CAPITAL_OWNER_CHANGED')
  local firstError
  for _,w in pairs(workers)do local ok,err=pcall(w.VisitCapital,pid,fn);if not ok then firstError=firstError or err end end
  assert(not firstError,firstError)
 end
 function store.EngineeringState(pid,c)return requireCity(c).EngineeringState(pid,c)end
 function store.WriteEngineering(pid,c,old,value)return requireCity(c).WriteEngineering(pid,c,old,value)end
 function store.ManuscriptState(pid,c)return requireCity(c).ManuscriptState(pid,c)end
 function store.WriteManuscript(pid,c,old,value)return requireCity(c).WriteManuscript(pid,c,old,value)end
 function store.DialogueState(pid,c)return requireCity(c).DialogueState(pid,c)end
 function store.WriteDialogue(pid,c,old,value)return requireCity(c).WriteDialogue(pid,c,old,value)end
 function store.ReadTradition(pid,c)return requireCity(c).ReadTradition(pid,c)end
 function store.VisitTradition(pid,fn)
  check();if not P.IsTestPlayer(pid)then return end
  local firstError
  for _,w in pairs(workers)do local ok,err=pcall(w.VisitTradition,pid,fn);if not ok then firstError=firstError or err end end
  assert(not firstError,firstError) -- an unreadable city must not prevent other records from updating
 end
 local function traditionTick(pid,allowExitRetry)
  if fault or not P.IsTestPlayer(pid)then return end
  local turn=Game.GetCurrentGameTurn();local localChecked,localAllowed=false,false
  -- Existing registered records only: no world/city/building scan or fact packet.
  for _,w in pairs(workers)do
   w.TickTradition(pid,turn);w.TickCommerce(pid,turn)
   if allowExitRetry and w.HeldExitPending(pid,turn)then
    if not localChecked then
     localChecked=true;local ok,owner=pcall(Game.GetLocalPlayer);localAllowed=ok and owner==pid
    end
    if localAllowed then w.RetryHeldExit(pid,turn)end
   end
  end
 end
 local turnEvent=P.Field(Events,'PlayerTurnActivated')
 if turnEvent and turnEvent.Add then turnEvent.Add(function(pid)traditionTick(pid,true)end)end
 local loadEvent=P.Field(Events,'LoadScreenClose')
 if loadEvent and loadEvent.Add then loadEvent.Add(function()
  for pid in pairs(Players)do if P.IsTestPlayer(pid)then traditionTick(pid)end end
 end)end
 function store.ReadTemplates(c)return requireCity(c).ReadTemplates(c)end
 function store.WriteTemplates(c,old,value)return requireCity(c).WriteTemplates(c,old,value)end
 function store.IsExitTarget(c,loss)
  if fault then return false end;local w=find(c);return w and w.IsExitTarget(c,loss) or false
 end
 function store.RemoveOwned(c,loss,names)return requireCity(c).RemoveOwned(c,loss,names)end
 function store.RegisterExit(name,fn)
  assert(type(fn)=='function' and not exits[name],'EXIT_REGISTRATION_CONFLICT');exits[name]=fn
  for _,w in pairs(workers)do w.RegisterExit(name,fn)end
 end
 function store.RegisterReturn(name,fn)
  assert(not writing,'RETURN_REGISTRATION_DURING_WRITE')
  assert(type(fn)=='function' and not returns[name],'RETURN_REGISTRATION_CONFLICT');returns[name]=fn
  for _,w in pairs(workers)do w.RegisterReturn(name,fn)end
 end
 function store.ExitConfirmed()
  if fault or writing then return end;for _,w in pairs(workers)do w.ExitConfirmed()end
 end
 function store.IsExitCurrent(name,c,loss,ticket,current)
  if fault or writing then return false end
  local ok,w=pcall(find,c)
  return ok and w~=nil and w.IsExitCurrent(name,c,loss,ticket,current)==true or false
 end
 function store.ExitCompleted(name,c,loss,ticket,current)
  if fault or writing then return false end
  local ok,w=pcall(find,c)
  return ok and w~=nil and w.ExitCompleted(name,c,loss,ticket,current)==true or false
 end
 -- Read-only, copied per-city diagnostic status; never expose mutable worker authority.
 function store.Status(c)
  local ok,w=pcall(find,c);if not ok then return {fault=tostring(w)}end
  return w and w.Status() or {unregistered=true}
 end
 function store.FailureReport()
  if not fault and completionSourceFailure then
   return P.VERSION..' | 首次专业确认暂停（本次会话）\n区域通知未能可靠定位城市；该通知没有写入任何城市。'
    ..'\n为避免误选后来的区域，后续首次专业自动确认已停止。已有专业、投资和固定认领候选未因此撤除。'
    ..'\n原因：'..completionSourceFailure.reason..'\n请保留日志；该异常后的跨读档恢复尚未验证。'
  end
  if not fault then return nil end
  local first=tostring(fault):match('^[^\r\n]+') or ''
  local message=first:match('.*:%d+: (.*)') or first
  local code=message:match('^([A-Z][A-Z_]+)') or 'INITIALIZATION_FAILED'
  local reason='初始化或保存校验未通过；只支持从开局启用本Mod的测试局。'
  return P.VERSION..' | 专业进度暂停\n'..reason..'\n原因：'..code
   ..'\n请停止投资并保留此报告；不会回退旧账本。'
 end
 function store.Describe(pid,c)
  if fault or completionSourceFailure then return store.FailureReport() end
  if not c then return '请选择一座城市；不会默认读取另一城。'end
  local w=find(c)
  if not w then return '所选城市尚无已确认的新局记录；不会读取旧账本或自动认领。\n建城后等候落城确认；接手外城后等候交割与原有专业记录核对。'end
  return w.Describe(pid,c)..w.TimingDescribe()..'\n已登记：'..count()..' | 所选城 '..c:GetOwner()..'/'..c:GetID()
 end
 function store.NativeDescribe(pid,c)
  if fault or completionSourceFailure or not c then return store.Describe(pid,c)end
  local w=find(c);if not w then return store.Describe(pid,c)end
  return w.NativeDescribe(pid)..w.TimingDescribe()..'\n所选城 '..c:GetOwner()..'/'..c:GetID()..' | 已登记 '..count()
 end
 -- At most four scalar candidates and eight ordered completion notifications each.
 -- No Publish/Playback/timer gate, no unit lookup, no load-time district inference.
 local pending={};local eventSerial=0;local freshReady=false;local freshOverflow=false;local hooks={}
 function store.FreshReady()return freshReady end
 local LIMIT,COMPLETIONS=capacity or 0,8
 local function integer(v)return type(v)=='number' and v>=0 and v<1000000000 and v%1==0 end
 local foundReason=P.Field(EventSubTypes,'FOUND_CITY')
 if type(foundReason)~='number' or foundReason~=foundReason or math.abs(foundReason)==math.huge then foundReason=nil end
 local function reference(c)return {owner=c:GetOwner(),cityID=c:GetID(),x=c:GetX(),y=c:GetY()}end
 local function at(x,y)for _,q in ipairs(pending)do if q.reference.x==x and q.reference.y==y then return q end end end
 local function legacyPresent(c)
  for _,key in pairs(M.Keys)do if c:GetProperty(key)~=nil then return true end end
  return false
 end
 function store.CanAllocateFoundation(c)
  local q=at(c:GetX(),c:GetY())
  return q and q.committing and not q.error and same(q.reference,reference(c)) and not store.Owns(c)
 end
 local function candidate(owner,id,x,y)
  if not freshReady or not P.IsTestPlayer(owner) or not integer(x) or not integer(y) then return end
  local q=at(x,y)
  if q then
   if q.turn~=Game.GetCurrentGameTurn() then q.error='FOUNDATION_CROSS_TURN'
   elseif q.reference.owner~=owner or (id~=nil and q.reference.cityID~=nil and q.reference.cityID~=id) then q.error='FOUNDATION_REFERENCE_CONFLICT'
   elseif id~=nil then q.reference.cityID=id end
   return q
  end
  local c=CityManager.GetCityAt(x,y)
  -- Retained historical locations, including HELD records, never enroll again.
  -- A record whose city was observed removed admits only a founding, which must
  -- settle it as destroyed (admit); destroyed records no longer hold the site.
  local site=positions[x..':'..y];local w=site and workers[site]
  local removed=w and w.RemovalObserved()
  if c and ((store.Owns(c) and not removed) or legacyPresent(c)) then return end
  for token,r in pairs(envelope.records)do
   if r.origin.x==x and r.origin.y==y and r.stage~='DESTROYED' and not (removed and token==site) then return end
  end
  if #pending>=LIMIT then freshOverflow=true;return end
  q={reference={owner=owner,cityID=id,x=x,y=y},turn=Game.GetCurrentGameTurn(),completions={}}
  pending[#pending+1]=q
  if not integer(q.turn) then q.error='FOUNDATION_TURN_UNAVAILABLE' end
  return q
 end
 local function family(name)
  local rows=assert(P.Rows('DistrictReplaces'),'COMPLETION_REPLACEMENTS_UNAVAILABLE');local seen={}
  for i=1,32 do
   assert(P.Info('Districts',name) and not seen[name],'COMPLETION_MAPPING_INVALID');seen[name]=true
   local kind=P.Families[name]
   if kind then return ({RESEARCH=true,CULTURE=true,INDUSTRY=true,COMMERCE=true})[kind] and kind or nil end
   local parent
   for _,r in ipairs(rows)do if r.CivUniqueDistrictType==name then
    assert(not parent or parent==r.ReplacesDistrictType,'COMPLETION_MAPPING_CONFLICT');parent=r.ReplacesDistrictType
   end end
   if not parent then return end;name=parent
  end
  error('COMPLETION_MAPPING_LIMIT')
 end
 -- Keep the ordinary district->city route. A single independent plot association
 -- can scope a failure; it is never a substitute for the full completion proof.
 local function completionCity(pid,index,x,y)
  local object
  local good,city=pcall(function()
   object=CityManager.GetDistrictAt(x,y)
   return object and object:GetCity()
  end)
  if good and city then return city end
  if object then
   local known,incomplete=pcall(function()
    return object:GetOwner()==pid and object:GetType()==index and object:IsComplete()==false
   end)
   if known and incomplete then return nil,'INCOMPLETE' end
  end
  local associated,value=pcall(function()
   assert(integer(x) and integer(y),'COMPLETION_COORDINATES_UNAVAILABLE')
   local plot=assert(Map.GetPlot(x,y),'COMPLETION_PLOT_UNAVAILABLE')
   assert(plot:GetOwner()==pid and plot:GetDistrictType()==index,'COMPLETION_PLOT_CHANGED')
   local c=assert(Cities.GetPlotPurchaseCity(plot),'COMPLETION_PLOT_CITY_UNAVAILABLE')
   assert(c:GetOwner()==pid and integer(c:GetID()),'COMPLETION_PLOT_CITY_CHANGED')
   -- Purchase-city association alone is not district ownership. Require the
   -- city's own location lookup; no collection enumeration or HD helper.
   local collection=assert(c:GetDistricts(),'COMPLETION_CITY_DISTRICTS_UNAVAILABLE')
   local member=assert(collection:GetDistrictAtLocation(x,y),'COMPLETION_CITY_MEMBERSHIP_UNAVAILABLE')
   assert(member:GetOwner()==pid and member:GetType()==index,'COMPLETION_CITY_MEMBERSHIP_CHANGED')
   return c
  end)
  if associated then return value end
  return nil,'UNATTRIBUTED',completionText(value)
 end
 local function completion(pid,index,x,y,expected)
  local district=assert(CityManager.GetDistrictAt(x,y),'COMPLETION_DISTRICT_UNAVAILABLE')
  local c=assert(district:GetCity(),'COMPLETION_CITY_UNAVAILABLE')
  local owner,id=c:GetOwner(),c:GetID()
  if expected and (owner~=expected.owner or id~=expected.cityID)then return nil,nil,'SOURCE_DISAGREEMENT'end
  local current={owner=owner,cityID=id,x=c:GetX(),y=c:GetY()}
  if expected and not same(current,expected)then return nil,nil,'SOURCE_DISAGREEMENT'end
  assert(owner==pid and district:GetOwner()==pid and district:GetType()==index,'COMPLETION_REFERENCE_CHANGED')
  local info=assert(P.Info('Districts',index),'COMPLETION_TYPE_UNAVAILABLE')
  local kind=family(info.DistrictType)
  if not kind then return c end
  local complete=district:IsComplete();assert(type(complete)=='boolean','COMPLETION_STATUS_UNAVAILABLE')
  if not complete then return c end
  local id=district:GetID();assert(integer(id),'COMPLETION_ID_UNAVAILABLE')
  return c,{reference=current,specialization=kind,type=info.DistrictType,districtID=id,turn=Game.GetCurrentGameTurn()}
 end
 local function admit(q)
  if not q or q.error or q.committing then return end
  local acquired=q.conquest or q.transferEvidence
  if acquired then if not q.transferred then return end
  elseif not q.initialized or not q.found then return end
  q.committing=true
  local ok,err=pcall(function()
   check()
   assert(hooks.CityInitialized and hooks.OnDistrictConstructed and hooks.LoadScreenClose,'FOUNDATION_HOOK_UNAVAILABLE')
   if not acquired then assert(foundReason~=nil and hooks.UnitActivate,'FOUNDATION_HOOK_UNAVAILABLE')end
   assert(q.turn==Game.GetCurrentGameTurn(),'FOUNDATION_CROSS_TURN')
   local c=assert(CityManager.GetCityAt(q.reference.x,q.reference.y),'FOUNDATION_CITY_UNAVAILABLE')
   assert(P.IsTestPlayer(q.reference.owner) and same(reference(c),q.reference),'FOUNDATION_REFERENCE_CHANGED')
   if not acquired then local prior=find(c);if prior then prior.SettleFounding(c)end end
   assert(not store.Owns(c) and not legacyPresent(c),'FOUNDATION_EXISTING_HISTORY')
   local acquisition
   if acquired then
    assert(hooks.CityAddedToMap and hooks.CityTransfered,'ACQUISITION_HOOK_UNAVAILABLE')
    assert(not q.found and q.added and q.initSequence and q.added<q.initSequence and q.initSequence<q.transferred,'ACQUISITION_ORDER')
    if q.conquest then
     assert(hooks.CityConquered and q.conquest.sequence<q.added,'ACQUISITION_ORDER')
    end
    local old=assert(Players[q.oldOwner],'ACQUISITION_OLD_OWNER_UNAVAILABLE')
    local major=old:IsMajor();local eligibleSource=major==true
    assert(type(major)=='boolean','ACQUISITION_SOURCE_KIND_UNKNOWN')
    if not major then
     -- IsMinor is not a proven Gameplay interface. Resolve the original owner's
     -- configured civilization against the authoritative gameplay database instead.
     local config=PlayerConfigurations and PlayerConfigurations[q.oldOwner]
     local ok,civ=P.Call(config,'GetCivilizationTypeName')
     assert(ok and type(civ)=='string' and civ~='','ACQUISITION_SOURCE_CIV_UNAVAILABLE')
     local row=P.Info('Civilizations',civ)
     assert(row and type(row.StartingCivilizationLevelType)=='string','ACQUISITION_SOURCE_LEVEL_UNAVAILABLE')
     local level=row.StartingCivilizationLevelType
     eligibleSource=level=='CIVILIZATION_LEVEL_CITY_STATE' or level=='CIVILIZATION_LEVEL_FREE_CITIES'
    end
    assert(eligibleSource and old:IsHuman()==false and not P.IsTestPlayer(q.oldOwner),'ACQUISITION_SOURCE_INELIGIBLE')
    local read,founder=pcall(function()return c:GetOriginalOwner()end)
    assert(read and integer(founder),'ACQUISITION_FOUNDER_UNAVAILABLE')
    local set={};local seen={}
    q.stage='区域快照读取'
    local districts=assert(c:GetDistricts(),'ACQUISITION_DISTRICTS_UNAVAILABLE')
    local n=districts:GetNumDistricts()
    assert(integer(n) and n>=0,'ACQUISITION_DISTRICT_COUNT_UNAVAILABLE')
    for i=0,n-1 do
     local district=assert(districts:GetDistrictByIndex(i),'ACQUISITION_DISTRICT_ENTRY_UNAVAILABLE')
     assert(same(reference(district:GetCity()),q.reference) and district:GetOwner()==q.reference.owner,'ACQUISITION_DISTRICT_REFERENCE')
     local id=district:GetID();assert(integer(id) and not seen[id],'ACQUISITION_DISTRICT_ID');seen[id]=true
     local complete=district:IsComplete();assert(type(complete)=='boolean','ACQUISITION_COMPLETENESS_UNKNOWN')
     local row=assert(P.Info('Districts',district:GetType()),'ACQUISITION_DISTRICT_TYPE')
     local kind=family(row.DistrictType);if complete and kind then set[kind]=true end
    end
    acquisition={evidence=q.transferEvidence,reference=cp(q.reference),oldOwner=q.oldOwner,founder=founder,
     turn=q.turn,conquered=q.conquest and q.conquest.sequence,added=q.added,initialized=q.initSequence,transferred=q.transferred,
     legacySet=set,mode=next(set) and 'LEGACY_CLAIM' or 'FIRST_COMPLETION'}
   end
   q.stage='城市登记写入'
   local token,ledger
   assert(initialized and not writing,'NEW_SAVE_NOT_READY')
   local a=q.reference
   -- Reject known unsafe admission before allocating index/token state; the
   -- eventual record write checks again across any intervening engine callbacks.
   checkReference(nil,referenceKey({origin=a}))
   local nextIndex=cp(index);local serial=nextIndex.counter+1 -- index was validated when loaded
   assert(serial<=capacity,'MAP_REGISTRATION_LIMIT')
   token='DEV-B013-P'..a.owner..'-'..serial
   assert(Game:GetProperty(PREFIX..token)==nil,'FOUNDATION_ORPHAN_RECORD')
   nextIndex.counter=serial;nextIndex.entries[token]={owner=a.owner,cityID=a.cityID,x=a.x,y=a.y,serial=serial}
   assert(same(Game:GetProperty(INDEX),index),'INDEX_STALE')
   writing=true
   local good,err=pcall(function()
    P.SetProperty(Game,INDEX,nextIndex);assert(same(Game:GetProperty(INDEX),nextIndex),'INDEX_WRITE_UNCONFIRMED')
   end)
   writing=false
   if not good then fault=tostring(err);error(fault)end
   index=nextIndex;positions[a.x..':'..a.y]=token
   reservations[token]={reference=referenceKey({origin=a})}
   assert(same(reference(c),a) and c:GetProperty(M.Keys.TOKEN)==nil,'FOUNDATION_REFERENCE_CHANGED')
   P.SetProperty(c,M.Keys.TOKEN,token);assert(c:GetProperty(M.Keys.TOKEN)==token,'CITY_WRITE_UNCONFIRMED')
   ledger={schema=2,owner=a.owner,counter=serial,records={[tostring(a.cityID)]={owner=a.owner,cityID=a.cityID,x=a.x,y=a.y,serial=serial,uid=token,state='CONFIRMED'}}}
   assert(not workers[token] and not envelope.records[token],'FOUNDATION_TOKEN_COLLISION')
   assert(not q.error,q.error)
   local w=make(token,true)
   local proof={evidence='FOUND_CITY+Initialized',reference=cp(q.reference),turn=q.turn,unitID=q.found,reason=foundReason}
   if acquisition then w.Acquire(c,acquisition,ledger) else w.Found(c,proof,ledger)end
   -- Replay only delivered completion events, in delivery order, with live revalidation.
   for _,e in ipairs(q.completions)do
    local city,now=completion(e.owner,e.index,e.x,e.y)
    assert(now and same(now,e.fact) and same(reference(city),q.reference),'EARLY_COMPLETION_CHANGED')
    w.Complete(e.owner,city,now)
    break -- all buffered rows were qualified at delivery; only the first can lock
   end
   assert(not q.error,q.error)
   publishFact(shared,c,'CITY_ADMITTED',envelope.records[token])
  end)
  q.committing=false
  if not ok then
   q.error=tostring(err)
   pcall(function()
    local c=CityManager.GetCityAt(q.reference.x,q.reference.y)
    if c and same(reference(c),q.reference) then
     local w=find(c)
     if w then w.HoldCompletion('FOUNDATION_ADMISSION_INCOMPLETE')end
    end
   end)
   return
  end
  for i,v in ipairs(pending)do if v==q then table.remove(pending,i);break end end
 end
 local function spatial(name,owner,id,x,y)
  if not integer(id) then return end
  local q=candidate(owner,id,x,y);if not q then return end
  if name=='CityInitialized' then q.initialized=true;q.initSequence=q.initSequence or eventSerial end
  if name=='CityAddedToMap' then q.added=q.added or eventSerial end
  admit(q)
 end
 local function founded(owner,unitID,x,y,reason)
  if foundReason==nil or reason~=foundReason or not integer(unitID) then return end
  local q=candidate(owner,nil,x,y);if not q then return end
  if q.found and q.found~=unitID then q.error='FOUNDATION_UNIT_CONFLICT' else q.found=unitID end
  admit(q)
 end
 local function constructed(pid,index,x,y)
  if not freshReady or not P.IsTestPlayer(pid)then return end
  -- No later-first inference after an unassignable observation. Established
  -- identities and the separate fixed-candidate Claim path stay independent.
  if completionSourceFailure and completionSourceFailure.owner==pid then return end
  local target,q,w,sourceID
  local ok,err=pcall(function()
   local mapped,kind=pcall(function()
    local info=assert(P.Info('Districts',index),'COMPLETION_TYPE_UNAVAILABLE')
    return family(info.DistrictType)
   end)
   if mapped and not kind then return end
   local status,why
   target,status,why=completionCity(pid,index,x,y)
   if status=='INCOMPLETE' then return end
   if not target then
    completionError(pid,nil,'COMPLETION_SOURCE_UNAVAILABLE: '..completionText(why),true)
    return
   end
   if target:GetOwner()~=pid then return end
   sourceID=target:GetID();assert(integer(sourceID),'COMPLETION_CITY_ID_UNAVAILABLE')
   local xCity,yCity=target:GetX(),target:GetY()
   local expected={owner=pid,cityID=sourceID,x=xCity,y=yCity}
   q=at(xCity,yCity)
   if q and (q.reference.owner~=pid or q.reference.cityID~=nil and q.reference.cityID~=sourceID)then q=nil end
   w=find(target)
   if not q and not w then return end
   if not mapped then error(kind,0)end
   local c,e,changed=completion(pid,index,x,y,expected)
   if changed then completionError(pid,nil,'COMPLETION_SOURCE_DISAGREEMENT',true);return end
   if not e then return end
   if q then
    if q.error then return end
    if q.reference.cityID==nil and q.reference.owner==e.reference.owner and q.reference.x==e.reference.x and q.reference.y==e.reference.y then q.reference.cityID=e.reference.cityID end
    if q.turn~=e.turn or not same(q.reference,e.reference) then q.error='EARLY_COMPLETION_REFERENCE_CHANGED';return end
    for _,v in ipairs(q.completions)do if same(v.fact,e)then return end end
    if #q.completions>=COMPLETIONS then q.error='EARLY_COMPLETION_LIMIT';return end
    q.completions[#q.completions+1]={owner=pid,index=index,x=x,y=y,fact=e}
    return
   end
   w.Complete(pid,c,e)
  end)
  if not ok then
   local reason=completionText(err)
   if q then
    if not q.error then q.error=reason;completionError(pid,sourceID,reason)end
   elseif w then
    local saved,changed=pcall(w.HoldCompletion,'COMPLETION_EVIDENCE_UNAVAILABLE',pid,sourceID)
    if not saved or changed then completionError(pid,sourceID,reason)end
   elseif sourceID~=nil then
    -- City identity is independently known even when a coordinate/binding read
    -- failed. Visit existing scalar records only; never mark another city.
    for _,candidate in ipairs(pending)do
     if candidate.reference.owner==pid and candidate.reference.cityID==sourceID and not candidate.error then candidate.error=reason end
    end
    for _,writer in pairs(workers)do pcall(writer.HoldCompletion,'COMPLETION_EVIDENCE_UNAVAILABLE',pid,sourceID)end
    completionError(pid,sourceID,reason)
   else
    completionError(pid,nil,reason,true)
   end
  end
 end
 local function freshHook(ns,name,fn)
  local ev=P.Field(ns,name);if not ev or type(ev.Add)~='function' then hooks[name]=false;return end
  hooks[name]=pcall(ev.Add,function(...)
   if fault then return end
   eventSerial=eventSerial+1
   local ok,err=pcall(fn,...)
   if not ok then
    -- Hold pending candidates only; never poison an unrelated existing-city writer.
    for _,q in ipairs(pending)do if not q.error then q.error=tostring(err)end end
   end
   for _,q in ipairs(pending)do if q.error and not q.noted then
    q.noted=true;noteFailure(shared,'ADMISSION',q.error,q.reference.x,q.reference.y)
   end end
  end)
 end
 freshHook(Events,'LoadScreenClose',function()initializeNew();freshReady=not fault and initialized end)
 freshHook(GameEvents,'CityBuilt',function(...)spatial('CityBuilt',...)end)
 freshHook(Events,'CityAddedToMap',function(...)spatial('CityAddedToMap',...)end)
 freshHook(GameEvents,'CityConquered',function(owner,oldOwner,id,x,y)
  local q=candidate(owner,id,x,y);if not q then return end
  if not integer(oldOwner) or oldOwner==owner then q.error='ACQUISITION_OWNER_INVALID';return end
  if q.conquest then
   if q.conquest.oldOwner~=oldOwner then q.error='ACQUISITION_CONFLICT'end
  else q.conquest={oldOwner=oldOwner,sequence=eventSerial}end
 end)
 freshHook(Events,'CityInitialized',function(...)spatial('CityInitialized',...)end)
 freshHook(Events,'UnitActivate',founded)
 freshHook(GameEvents,'OnDistrictConstructed',constructed)
 freshHook(Events,'CityTransfered',function(owner,id,oldOwner,reason)
  if #pending==0 then return end
  if freshReady and P.IsTestPlayer(owner) then
   -- The old and new cities can have different IDs. Select by the event's new
   -- endpoint, then cross-check against the earlier Added/Initialized location.
   local ok,current=pcall(function()
    local c=CityManager.GetCity(owner,id)
    return c and reference(c)
   end)
   local q=ok and current and at(current.x,current.y)
   if not q or current.owner~=owner or current.cityID~=id or not same(q.reference,current) then
    for _,v in ipairs(pending)do
     if v.reference.owner==owner and v.reference.cityID==id then v.error='ACQUISITION_REFERENCE_CHANGED' end
    end
    return
   end
   if q.error or q.transferred then return end
   if not integer(oldOwner) or oldOwner==owner then q.error='ACQUISITION_OWNER_INVALID';return end
   local evidence=peacefulReason(P,reason)
   if q.conquest then
    if oldOwner~=q.conquest.oldOwner or evidence then q.error='ACQUISITION_CONFLICT';return end
    evidence=conquestEvidence
   elseif not evidence then q.error='ACQUISITION_TRANSFER_TYPE_UNCONFIRMED';return end
   q.transferEvidence=evidence;q.oldOwner=oldOwner;q.transferred=eventSerial
   -- Freeze at this boundary only. An earlier delivery is not a later completion.
   q.completions={};admit(q);return
  end
  for _,q in ipairs(pending)do
   local c=CityManager.GetCityAt(q.reference.x,q.reference.y)
   if c and c:GetOwner()==owner and c:GetID()==id and (oldOwner==q.reference.owner or owner~=q.reference.owner)then q.error='FOUNDATION_TRANSFER_BEFORE_ADMISSION'end
  end
 end)
 freshHook(Events,'CityRemovedFromMap',function(owner,id)
  for _,q in ipairs(pending)do if q.reference.owner==owner and q.reference.cityID==id then q.error='FOUNDATION_REFERENCE_REMOVED'end end
 end)
 local nativeDescribe=store.NativeDescribe
 function store.NativeDescribe(pid,c)
  if c and at(c:GetX(),c:GetY()) then return store.Describe(pid,c)end
  return nativeDescribe(pid,c)
 end
 local describe=store.Describe
 function store.Describe(pid,c)
  if c then
   local q=at(c:GetX(),c:GetY())
   if q then
    -- Keep raw error internally; the player report needs one actionable reason, not a traceback.
    local reason=tostring(q.error or (q.conquest and '等待征服完成/城市转移确认') or (foundReason==nil or not hooks.UnitActivate) and 'FOUND_CITY监听/枚举不可用' or '等待建城或城市交割确认')
    reason=reason:match('[^\r\n]+') or 'UNKNOWN'
    reason=reason:gsub('^.-:%d+: ','')
    return P.VERSION..' | 城市取得待确认'..'\n阶段：'..(q.stage or '事件确认')..'\n原因：'..reason
     ..'\n登记尚未确认；不会自动认领或推断历史。\n请保留当前存档和报告；不要再次迁移或投资。'
   end
   if freshOverflow and not store.Owns(c) and not legacyPresent(c) then return '新城登记暂停：候选数量超过安全界限；未猜测城市历史。'end
  end
  if c and not store.Owns(c) and c:GetProperty(M.Keys.TOKEN)~=nil and c:GetProperty(M.Keys.JOURNAL)==nil and c:GetProperty(M.Keys.FLOW)==nil then
   return '新城记录未完成：绑定已存在，但缺少已确认的进度记录。\n请保留报告，回到建城前存档；不会自动认领或补造历史。'
  end
  return describe(pid,c)
 end
 local function listen(ns,name)
  local e=P.Field(ns,name);if not e or not e.Add then return end
  e.Add(function(...)
   if fault then return end
   for _,w in pairs(workers)do w.Handle(name,...)end
  end)
 end
 local turnSettle=P.Field(Events,'PlayerTurnActivated')
 if turnSettle and turnSettle.Add then turnSettle.Add(function()
  if fault or writing then return end
  for _,w in pairs(workers)do w.SettleRemoval()end
 end)end
 for _,name in ipairs({'LoadScreenClose','CityTransfered','CityAddedToMap','CityRemovedFromMap','CityInitialized'})do listen(Events,name)end
 listen(GameEvents,'CityConquered');listen(GameEvents,'CityBuilt')
end

