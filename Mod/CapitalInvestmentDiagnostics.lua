-- Optional Capital subscriber. Never participates in Store writes, Treasury
-- authorization, UI revisions or release of the service's transaction lock.
SPCCapitalInvestmentDiagnostics={}
local M=SPCCapitalInvestmentDiagnostics
local stages={DEBIT_INTENT=true,DEBIT_CALLING=true,ACTIVE=true,CREDIT_INTENT=true,
 CREDIT_CALLING=true,SETTLED=true,TERMINATED=true,HELD=true}

-- Inspect only the listed fields of the failed contract. The reader is valid
-- during this publication only. No names, requests, tokens or hidden outcomes.
function M.Readback(info,read)
 local out={}
 if info.readStatus=='READ_ERROR' then return out end
 local domain=info.contractDomain
 local function numeric(path,v)
  if type(v)=='number' and v==v and v>-math.huge and v<math.huge then return v end
  local field=path:match('^contract%.([%w]+)$')
  if field then return SPCCapitalInvestmentModel.StoredNumber(field,v)end
 end
 local function difference(path,structure,...)
  local ta,a=read('actual',...)
  local tb,b=read('expected',...)
  if ta==tb and (structure or a==b)then return false,ta end
  if not out.diffPath then
   out.diffPath=path;out.expectedType=tb;out.actualType=ta
   out.expectedNumber=numeric(path,b);out.actualNumber=numeric(path,a)
  end
  out.diffCount=(out.diffCount or 0)+1
  return true,ta
 end
 out.capitalType=read('actual','capital')
 out.contractType=domain and read('actual','capital','contracts',domain) or 'nil'
 local stageType,stage
 if domain then stageType,stage=read('actual','capital','contracts',domain,'stage')end
 out.savedPhase=stages[stage] and stage or (not domain or stageType=='nil') and 'ABSENT' or 'INVALID'
 if difference('record',true) or difference('capital',true,'capital')then return out end
 if out.capitalType=='table'then
  for _,k in ipairs({'version','sequence','numberEncoding'})do difference('capital.'..k,false,'capital',k)end
  if difference('capital.contracts',true,'capital','contracts')then return out end
  if domain and difference('contract',true,'capital','contracts',domain)then return out end
  if out.contractType=='table'then
   for _,k in ipairs({'stage','principal','balanceBefore','balanceAfter','safe','success','failure','probability',
    'D','S','C','R','start','due','sequence','attained','creditBefore','creditAfter','paid','debitAfter','debited',
    'creditActualAfter','settledTurn','mode','domain'})do
    difference('contract.'..k,false,'capital','contracts',domain,k)
   end
   for _,k in ipairs({'source','sSource'})do
    local changed,kind=difference('contract.'..k,true,'capital','contracts',domain,k)
    if not changed and kind=='table'then
     for _,f in ipairs({'owner','cityID','x','y','changes'})do
      difference('contract.'..k..'.'..f,false,'capital','contracts',domain,k,f)
     end
    end
   end
  end
 end
 for _,k in ipairs({'revision','capitalKnown'})do difference('record.'..k,false,k)end
 -- NONE requires Store's exact equality check, never just this projection.
 if not out.diffPath then out.diffPath=info.savedMatches and 'NONE' or 'OTHER_RECORD_OR_UNLISTED'end
 return out
end

local function enrich(info,read)
 local detail=M.Readback(info,read)
 assert(type(detail)=='table','CAPITAL_DIAGNOSTIC_RESULT_INVALID')
 for k,v in pairs(detail)do info[k]=v end
end

function M.Start(P,capital)
 if not SPCExpeditionTrainingDiagnostics then include('ExpeditionTrainingDiagnostics')end
 local record=SPCSafeCallbacks.OpenTrace(SPCExpeditionTrainingDiagnostics,P,'CAPITAL')
 if not record then return end
 capital.OnResult=function(stage,value,read)
  if stage=='CAPITAL_MONEY' then
   value.readStatus=value.moneyReadStatus
   value.moneyError=value.actualDelta and value.actualDelta-value.requestedDelta or nil
   value.reason=value.submitStatus=='RETURNED' and 'CAPITAL_MONEY_READBACK' or 'CAPITAL_NATIVE_ERROR'
  elseif stage=='CAPITAL_FAILURE' then
   value.reason=value.errorCode
   if value.readPoint then
    local ok,err=pcall(enrich,value,read)
    value.diagnosticStatus=ok and 'COMPLETE' or 'ERROR'
    if not ok then
     local e=SPCCapitalInvestment.ClassifyFailure(err)
     local line=type(err)=='string' and err:match('CapitalInvestmentDiagnostics%.lua:(%d+):')
     value.diagnosticErrorCode=e.errorCode;value.diagnosticErrorClass=e.errorClass
     value.diagnosticErrorFile=line and 'CapitalInvestmentDiagnostics.lua' or e.errorFile
     value.diagnosticErrorLine=line and tonumber(line) or e.errorLine
    end
   elseif value.phase and value.phase:match('_WRITE$')then value.diagnosticStatus='NOT_OBSERVED'end
  end
  record(stage,value)
 end
end
