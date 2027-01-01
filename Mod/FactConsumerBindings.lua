-- Explicit propagation edges. Collected scopes are disposable scalars; gameplay policy stays in each owner.
if include and not SPCSafeCallbacks then include('SafeCallbacks')end -- B576: first-cause log
SPCFactConsumerBindings={}
function SPCFactConsumerBindings.New(shared)
 local d={errors={}};shared.FactBindings=d
 local pending,receiptCounts={},{};local networkDrains={};local registry=shared.FactChanges;local deliveryNames={}
 local function target(name)
  local value=shared[name];local state=shared.StartStatus and shared.StartStatus[name]
  if value and not value.startupError and not (state and (state.state=='FAILED' or state.state=='SKIPPED_DEPENDENCY'))then return value end
 end
 local role={'IDENTITY','POTENTIAL','ACTIVE'}
 local proofCoverage={NETWORK_PROOF_PUBLISHED=true}
 -- All own-state synchronizations precede the one owner-wide network sample.
 shared.FactChanges.RegisterConsumer('RestructuringSync',function(e)
  local value=target('Restructuring');if not value or not value.FactChanged then return end
  local result,reason=value.FactChanged(e)
  if result~=true and result~='IRRELEVANT' then error(reason or 'REST_SYNC_UNCONFIRMED',0)end
 end,{kinds=role,phase=0})
 shared.FactChanges.RegisterConsumer('NetworkBridge',function(e)
  local value=target('NetworkBridge');local revision=shared.FactChanges.flushRevision
  if value and (e.kinds.IDENTITY or e.kinds.POTENTIAL or e.kinds.ACTIVE) and networkDrains[e.player]~=revision then
   networkDrains[e.player]=revision
   value.RoleFactsChanged(e.player)
  end
  if value and value.ContentChanged and e.kinds.HISTORY and (e.topics.INSIGHTS or e.topics.TEMPLATES or e.topics.ENGINEERING)then
   value.ContentChanged(e.player,e.city and {[e.city]=true} or nil)
  end
 end,{kinds={'IDENTITY','POTENTIAL','ACTIVE','HISTORY'},topics={'INSIGHTS','TEMPLATES','ENGINEERING'},phase=0})
 local declarations={
  {target='Standardization',method='Refresh',cityOnly=true,kinds={'IDENTITY'}},
  {target='ResearchSupport',method='Audit',ordered='AcceptFact',kinds={'IDENTITY','POTENTIAL','ACTIVE','D'}},
  {target='Lv2Housing',method='Audit',ordered='AcceptFact',kinds={'IDENTITY','POTENTIAL','ACTIVE','D'}},
  {target='Lv2GPP',method='Audit',ordered='AcceptFact',kinds={'IDENTITY','POTENTIAL','ACTIVE','D','WORKERS'}},
  {target='IndustrySupport',method='Audit',ordered='AcceptFact',cityOnly=true,ownerCauses={REQUEST_FACTS_DIRTY=true,DISTRICT_FACTS_DIRTY=true},kinds={'D'}},
  {target='Lv3Support',method='Audit',kinds=role},
  {target='Lv3Effects',method='Audit',kinds={'IDENTITY','POTENTIAL','ACTIVE','D','WORKERS','NETWORK'}},
  {target='ResearchInfrastructure',method='Audit',ordered='AcceptFact',kinds={'IDENTITY','POTENTIAL','ACTIVE','D','WORKERS'}},
  {target='ResearchCross',method='Audit',ordered='AcceptFact',sample=true,kinds={'IDENTITY','POTENTIAL','ACTIVE','D'}},
  {target='ResearchApply',method='Audit',ordered='AcceptFact',kinds={'IDENTITY','POTENTIAL','ACTIVE','D','WORKERS'}},
  {target='ResearchChair',method='Audit',ordered='AcceptFact',skipPendingProof=true,coverOn=proofCoverage,kinds={'IDENTITY','POTENTIAL','ACTIVE','D','NETWORK'}},
  {target='ResearchExchange',method='Audit',ordered='AcceptFact',skipPendingProof=true,coverOn=proofCoverage,kinds={'IDENTITY','POTENTIAL','ACTIVE','D','NETWORK'}},
  {target='CultureAesthetic',method='Audit',ordered='AcceptFact',cityResults=true,kinds={'IDENTITY','POTENTIAL','ACTIVE','D'}},
  {target='CultureMeaning',method='Audit',ordered='AcceptFact',cityResults=true,kinds={'IDENTITY','POTENTIAL','ACTIVE','D'}},
  -- Era diversity comes from GreatWorkFacts. NativeHealth owns carrier damage.
  {target='CultureInspiration',method='Audit',ordered='AcceptFact',kinds=role},
  {target='CultureInsightsTourism',method='Audit',ordered='AcceptFact',kinds={'IDENTITY','POTENTIAL','ACTIVE','HISTORY'},topics={'INSIGHTS'}},
  {target='DialogueEffects',method='Audit',ordered='AcceptFact',kinds={'IDENTITY','POTENTIAL','ACTIVE','HISTORY'},topics={'DIALOGUE'}},
  {target='ResearchTraditionEffects',takeover='AcceptFact',kinds={'IDENTITY','POTENTIAL','ACTIVE','HISTORY'},topics={'TRADITION'}},
  {target='StandardizationEffects',method='Audit',ordered='AcceptFact',source=true,request=true,skipPendingProof=true,kinds={'IDENTITY','POTENTIAL','ACTIVE','NETWORK','HISTORY'},topics={'TEMPLATES','ENGINEERING'}},
  {target='CultureNetwork',method='Audit',ordered='AcceptFact',source=true,request=true,skipPendingProof=true,coverOn=proofCoverage,kinds={'IDENTITY','POTENTIAL','ACTIVE','D','NETWORK','HISTORY'},topics={'INSIGHTS'}},
  {target='EngineeringStudy',method='CreditChanged',kinds={'HISTORY'},topics={'WONDER_CREDIT'}},
  {target='DialogueProjects',method='RefreshAccess',cityOnly=true,kinds=role},
  {target='Commerce',takeover='AcceptFact',proofStatus=true,kinds={'IDENTITY','POTENTIAL','ACTIVE','D','WORKERS','HISTORY','NETWORK'},topics={'COMMERCE'}},
  {target='CapitalInvestment',takeover='AcceptFact',kinds={'IDENTITY','POTENTIAL','ACTIVE','NETWORK','HISTORY'},topics={'CAPITAL_RECOVERY'}},
  {target='DevelopmentInvestment',takeover='AcceptFact',kinds={'NETWORK'}},
 }
 if shared.NetworkReception and shared.NetworkReception.AcceptFact or shared.StartStatus and shared.StartStatus.NetworkReception then
  -- Either publication can reprice several cities after a refused switch.
  declarations[#declarations+1]={target='NetworkReception',method='Audit',ordered='AcceptFact',kinds={'IDENTITY','NETWORK'},
   coverOn={NETWORK_PROOF_PUBLISHED=true,NETWORK_CONTENT=true}}
 end
 local function ownerAllowed(row,e)
  if not row.ownerCauses then return false end
  for cause in pairs(row.ownerCauses)do if e.causes[cause]then return true end end
  return false
 end
 -- A held or co-delivered real change still belongs to the effect owner
 -- even if the latest arrival only dirtied proof.
 local function proofStatusOnly(e)
  return e.city==nil and next(e.kinds)=='NETWORK' and not next(e.kinds,'NETWORK')
   and next(e.causes)=='NETWORK_PROOF_PENDING' and not next(e.causes,'NETWORK_PROOF_PENDING')
 end
 local function collect(row,e,resolve,signal,held)
  if resolve and row.skipPendingProof and proofStatusOnly(e)then
   return registry.Receipt(e,'IRRELEVANT','PROOF_STATUS_ONLY')
  end
  if row.ownerCauses and e.city==nil and not ownerAllowed(row,e)then
   if resolve then return registry.Receipt(e,'IRRELEVANT','OUTSIDE_AUDIT_SCOPE')end
   return
  end
  if resolve then
   assert((receiptCounts[row.target] or 0)<registry.ReceiptSlotsPerReceiver(),'FACT_BINDING_RECEIPT_LIMIT')
  end
  local owners=pending[row.target] or {};pending[row.target]=owners
  local key=tostring(e.player);local q=owners[key]
  if not q then q={player=e.player,cities={},order={},proofs={},references={},topics={},causes={}};owners[key]=q end
  if signal then q[signal]=true;return end
  if held and e.evidence and e.evidence.effectAvailability=='AVAILABLE'then
   q.recovery={cities=held,epoch=e.evidence.epoch,revision=e.revisions.NETWORK}
  end
  if e.city==nil then q.all=true;q.proofs={}
  elseif not q.cities[e.city]then
   assert(#q.order<2048,'FACT_BINDING_SCOPE_LIMIT');q.cities[e.city]=true;q.order[#q.order+1]=e.city;q.references[e.city]=e.reference
  elseif q.references[e.city]~=e.reference then q.proofs[e.city]=nil;q.conflicting=true end
  if not q.all and not q.conflicting and e.investment then q.proofs[e.city]=e.investment end
  for name in pairs(e.topics)do q.topics[name]=true end
  for name in pairs(e.causes)do q.causes[name]=true end
  if resolve then
   local receipt=registry.Receipt(e,'REGISTERED')
   local key=e.city or false;q.receipts=q.receipts or {}
   local group=q.receipts[key] or {};q.receipts[key]=group
   local unbound=row.coverOn and key and not e.reference
   if unbound then
    q.holders=q.holders or {}
    q.holders[key]=e.evidence and e.evidence.cityToken or false
   end
   -- A wake can share this drain with a fresh request from a different batch.
   local current=row.cityResults and e.player~=nil and e.deliveryBatch==registry.flushRevision
   if current and not key then q.byCity=true end
   local reference=e.reference
   group[#group+1]=function(accepted,reason,result,unavailablePlayer)
    -- A failed player pass can still have completed this city's own work.
    -- Match any Store reference using the writer's read, without a second lookup.
    if not accepted and current and result then
     if not result.accepted then reason=result.reason
     elseif not reference or reference==table.concat({q.player,key,result.x,result.y,result.token},':')then
      accepted,reason=true,nil
     end
    end
    resolve(accepted and receipt or nil,not accepted and unbound and q.holders[key],reason,unavailablePlayer)
   end
   receiptCounts[row.target]=(receiptCounts[row.target] or 0)+1
   return true
  end
 end
 local function takeover(row,e)
  -- Use the producer's scope rule. A merged cause still needs normal delivery.
  local cause=next(e.causes)
  if (row.target=='Commerce' or row.target=='DevelopmentInvestment') and e.kinds.NETWORK
   and not next(e.causes,cause) and shared.NetworkBridge.IsReceptionOnly(e.city,cause)then
   return registry.Receipt(e,'IRRELEVANT','DOMESTIC_ROUTES_UNCHANGED')
  end
  local value=target(row.target);local receipt
  local ok,err=pcall(function()
   assert(value and type(value[row.takeover])=='function','FACT_BINDING_TARGET_UNAVAILABLE')
   receipt=value[row.takeover](e,row.proofStatus and proofStatusOnly(e))
   assert(registry.AcceptsReceipt(e,receipt),'FACT_BINDING_NOT_REGISTERED')
  end)
  if not ok then
   local safe,text=pcall(tostring,err);d.errors[row.target]=safe and text:sub(1,180) or 'FACT_BINDING_FAILED'
   error(d.errors[row.target],0)
  end
  d.errors[row.target]=nil;return receipt
 end
 function d.Wake(name,cause,revision,scope)
  local consumer=deliveryNames[name]
  return consumer and registry.WakeConsumer(consumer,cause,revision,scope)or false
 end
 local function subscribeLegacy(row,callback,suffix)
  local remaining={};local name='Binding_'..row.target..(suffix or '')
  for _,kind in ipairs(row.kinds)do
   local provider=kind=='D' and shared.DistrictCompleteness or kind=='NETWORK' and shared.NetworkBridge
   if provider and type(provider.RegisterConsumer)=='function'then provider.RegisterConsumer(name,callback)
   else remaining[#remaining+1]=kind end
  end
  if #remaining>0 then registry.RegisterConsumer(name,callback,{kinds=remaining,topics=row.topics})end
 end
 for _,row in ipairs(declarations)do
  if row.takeover then
   -- Reserve one obligation for the owner's combined scope, including when
   -- phase0 adds a Network proof to an already queued role fact.
   deliveryNames[row.target]=registry.RegisterConsumer('Binding_'..row.target,
    function(e)return takeover(row,e)end,{kinds=row.kinds,topics=row.topics,delivery='RESPONSIBILITY'})
  elseif row.ordered then
   deliveryNames[row.target]=registry.RegisterConsumer('Binding_'..row.target,function(e,resolve,held)
    return collect(row,e,resolve,nil,held)
   end,{kinds=row.kinds,topics=row.topics,delivery='RESPONSIBILITY',ordered=true,
    coverOn=row.coverOn})
   -- Keep the existing sampler dirty signal tied to new producer causes.
   -- A held effect audit waking on availability must not ask UI to resample.
   if row.sample then subscribeLegacy(row,function(e)collect(row,e,nil,'sample')end,'_Source')end
   -- A fresh history cause may request the existing proof. Receipt recovery
   -- alone must not repeat that side effect from retained history.
   if row.request then subscribeLegacy(row,function(e)
    if next(e.topics)then collect(row,e,nil,'requestProof')end
   end,'_Proof')end
  else
   subscribeLegacy(row,function(e)collect(row,e)end)
  end
 end
 local function complete(groups,accepted,city,reason,cityResults,unavailablePlayer)
  for _,q in pairs(groups)do
   local receipts=q.receipts
   if receipts and city~=nil then
    for _,resolve in ipairs(receipts[city] or {})do resolve(accepted,reason)end
    receipts[city]=nil
   elseif receipts then
    for id,group in pairs(receipts)do
     local result=cityResults and cityResults[id]
     for _,resolve in ipairs(group)do resolve(accepted,reason,result,unavailablePlayer)end
    end
    q.receipts=nil
   end
  end
 end
 -- The full audit and its publication must both succeed. A missing city,
 -- changed incarnation or old reference leaves the earlier duty intact.
 local function confirmCoverage(q)
  local recovery=q.recovery
  if not shared.NetworkBridge.CoversEffectPublication(q.player,recovery.epoch,recovery.revision)then return end
  for _,group in pairs(recovery.cities)do
   if group.token then
    for _,claim in ipairs(group)do
     claim.covered=claim.reference==group.reference or not claim.reference and claim.token==group.token
    end
   end
  end
 end
 local function invoke(row,q,covered)
  local value=target(row.target);local fn=value and value[row.ordered or row.method]
  if not value then
   -- A failed or skipped start is a real absence; an ordered receipt stays held.
   if row.ordered then error('FACT_BINDING_TARGET_UNAVAILABLE',0)end
   return
  end
  -- A started owner always defines its declared method; a missing one is a bug.
  if type(fn)~='function'then error('FACT_BINDING_METHOD_MISSING '..row.target,0)end
  local failure
  -- C2 producer gets only real declared input causes, never a global write pulse
  -- or its own sample reply. This is a scalar wake, not an extra fact read.
  local sample=not row.ordered and row.sample;local hasScope=not row.ordered
  if covered then for _,group in pairs(covered)do
   if group.sample then sample=true end
   if group.receipts then hasScope=true end
  end end
  if sample and type(value.SampleChanged)=='function'then
   local ok,why=pcall(value.SampleChanged)
   if not ok then
    SPCSafeCallbacks.Record(shared,row.target..':SampleChanged',why)
    failure='SAMPLE_CAUSE_NOTIFY_FAILED'
   end
  end
  if not hasScope then if failure then error(failure,0)end;return end
  local function call(...)
   if registry.closed or shared.FactChanges~=registry then return false end
   local ok,result,reason,cityResults,unavailablePlayer=pcall(fn,...)
   if not ok then
    local safe,text=pcall(tostring,result);reason=safe and text:sub(1,180) or 'FACT_BINDING_FAILED'
   elseif row.ordered and result~=true then
    reason=reason and tostring(reason):sub(1,180) or 'FACT_BINDING_REFUSED'
   else return result==true,nil,cityResults end
   -- Keep the first specific failure for the binding and this call's own
   -- reason for each receipt. A false return is not a missing registration.
   if not failure or failure=='FACT_BINDING_REFUSED'then failure=reason end
   return false,reason,cityResults,unavailablePlayer
  end
  if row.cityOnly and q.all and not ownerAllowed(row,q)then
   for _,id in ipairs(q.order)do
    if row.method=='Audit'then
     local accepted,reason=call({player=q.player,city=id})
     if row.ordered then complete(covered,accepted,id,reason)end
    else call(q.player,id)end
   end
   if failure then error(failure,0)end;return
  end
  local switchOnly=not q.all and next(q.causes)=='NETWORK_SWITCH' and not next(q.causes,'NETWORK_SWITCH')
  if row.source and not switchOnly then
   local scope={player=q.player,changed=not q.all and q.cities or nil,holders=q.holders,coverage=q.recovery and q.recovery.cities}
   local accepted,reason,_,unavailablePlayer=call(scope)
   -- A source can change several receivers. The source witness alone cannot
   -- discharge their earlier work while any contribution is still retained.
   if accepted and q.recovery and scope.coverageConfirmed then confirmCoverage(q)end
   complete(covered,accepted,nil,reason,nil,unavailablePlayer)
   if q.requestProof then
    local bridge=target('NetworkBridge');if bridge and bridge.RequestPendingProof then bridge.RequestPendingProof(q.player)end
   end
  elseif row.method=='Audit'then
   if q.all then
    local requested=q.byCity and #q.order>0 and q.cities or nil
    local accepted,reason,cityResults,unavailablePlayer=call({player=q.player,holders=q.holders,coverage=q.recovery and q.recovery.cities,
     requested=requested})
    if accepted and q.recovery then confirmCoverage(q)end
    if row.ordered then complete(covered,accepted,nil,reason,requested and cityResults,unavailablePlayer)end
   else for _,id in ipairs(q.order)do
    local proof=not q.conflicting and not q.causes.RESTRUCTURING_COMMITTED and q.proofs[id] or nil
    -- A writer can visit every city and still answer only this request.
    local accepted,reason=call({player=q.player,city=id,investment=proof,switchOnly=switchOnly or nil,holders=q.holders})
    if row.ordered then complete(covered,accepted,id,reason)end
   end end
  elseif row.method=='CreditChanged' then call(q.player)
  elseif q.all then call(q.player)
  else for _,id in ipairs(q.order)do call(q.player,id)end end
  if failure then error(failure,0)end
 end
 function d.Flush()
  if registry.closed or shared.FactChanges~=registry then pending={};receiptCounts={};return false end
  if d.busy then return false end;d.busy=true
  local work=pending;pending={};receiptCounts={}
  for _,row in ipairs(declarations)do
   local owners=work[row.target] or {};local global=owners['nil']
   -- A real all-player Audit already contains the known owner/city scopes.
   -- City-only methods deliberately ignore global fallback and keep their narrow work.
   local collapse=global and global.all and (not row.cityOnly or ownerAllowed(row,global)) and (row.method=='Audit' or row.source)
   local selected=collapse and {global=global} or owners
   for _,q in pairs(selected)do
    local covered=row.ordered and (collapse and owners or {q}) or nil
    local ok,err=pcall(invoke,row,q,covered)
    if covered then complete(covered,false,nil,not ok and err or 'FACT_BINDING_UNVISITED')end -- unvisited stays held
    -- B576 (Advisor S5): the slot shows the latest outcome; the original cause stays in ErrorLog.
    if ok then d.errors[row.target]=nil else SPCSafeCallbacks.Record(shared,'FactBinding:'..row.target..'.'..tostring(row.ordered or row.method),err)
     local safe,value=pcall(tostring,err);d.errors[row.target]=safe and value:sub(1,180) or 'FACT_BINDING_FAILED'end
   end
  end
  d.busy=false;return true
 end
 return d
end
