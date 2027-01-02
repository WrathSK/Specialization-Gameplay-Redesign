include('RuntimeCore')
include('CapitalInvestmentUI')
include('CommercePresentation')
include('InstanceManager')
local D=SPCCommercePresentation
local P=SPCP0;local U=SPCCapitalInvestmentUI
local current,pending,requestError,requestFailure,lastRevision
local domainRows=InstanceManager:new('CapitalDomain','Root',Controls.Domains)
local modeRows=InstanceManager:new('CapitalMode','Root',Controls.Modes)
local domains={{id='DISTRICT_CAMPUS',name='RESEARCH'},{id='DISTRICT_THEATER',name='CULTURE'},{id='DISTRICT_INDUSTRIAL_ZONE',name='INDUSTRY'}}
local function L(k,...)return Locale.Lookup('LOC_SPC_CAPITAL_'..k,...)end
local number,amount=D.Number,D.Amount
local nl='[NEWLINE]'
local field={}
for _,d in ipairs(domains)do field[d.id]=d.name end
local reasonLabels={
 CAPITAL_IDENTITY_REQUIRED='IDENTITY_REQUIRED',
 CAPITAL_QUALIFICATION_PENDING='QUALIFICATION_PENDING',
 CAPITAL_REQUEST_UNCONFIRMED='REQUEST_UNCONFIRMED',
 CAPITAL_DOMAIN_OCCUPIED='REASON_DOMAIN_OCCUPIED',
 CAPITAL_ACTIVE_III_REQUIRED='REASON_ACTIVE_III_REQUIRED',
 CAPITAL_NETWORK_PENDING='REASON_NETWORK_PENDING',
 CAPITAL_ATTAINMENT_HISTORY_UNKNOWN='REASON_ATTAINMENT_HISTORY_UNKNOWN',
 CAPITAL_COMMERCE_PENDING='REASON_COMMERCE_PENDING',
 CAPITAL_QUOTE_STALE='REASON_QUOTE_STALE',
 CAPITAL_MONEY_UNCONFIRMED='REASON_MONEY_UNCONFIRMED',
 CAPITAL_NATIVE_OUTCOME_UNKNOWN='REASON_NATIVE_OUTCOME_UNKNOWN',
 CAPITAL_TREASURY_EMPTY='REASON_TREASURY_EMPTY',
 CAPITAL_SOURCE_UNKNOWN='REASON_SOURCE_UNKNOWN',
 CAPITAL_REFERENCE_UNAVAILABLE='REASON_REFERENCE_UNAVAILABLE',
 CAPITAL_TREASURY_UNAVAILABLE='REASON_TREASURY_UNAVAILABLE',
 CAPITAL_REPUTATION_UNKNOWN='REASON_REPUTATION_UNKNOWN',
 CAPITAL_STANDARD_SPEED_ONLY='REASON_STANDARD_SPEED_ONLY',
}
local function reason(k,detail,notice)
 local phases={DEBIT_INTENT_WRITE='PAUSE_INTENT',DEBIT_CALLING_WRITE='PAUSE_CALLING',NATIVE_DEBIT='PAUSE_DEBIT',
  CONTRACT_ACTIVATE='PAUSE_RECEIPT',ACTIVE_RECEIPT_WRITE='PAUSE_RECEIPT',CREDIT_INTENT_WRITE='PAUSE_CREDIT',
  CREDIT_CALLING_WRITE='PAUSE_CREDIT',NATIVE_CREDIT='PAUSE_CREDIT',SETTLED_RECEIPT_WRITE='PAUSE_CREDIT'}
 if detail and phases[detail.phase]then return L(phases[detail.phase])end
 if notice and (k=='CAPITAL_COMMERCE_PENDING' or k=='CAPITAL_NETWORK_PENDING') then
  return Locale.Lookup(notice.tag,notice.city and Locale.Lookup(notice.city) or '')
 end
 if k and (k:match('^STORE_') or k:match('^PROGRESSION_') or k:match('^EVIDENCE_') or k=='CAPITAL_STATE_UNKNOWN')then return L('PAUSE_STATE')end
 local label=reasonLabels[k]
 return label and L(label) or (k and L('ERROR',k) or L('WAITING'))
end
local function modeState(row,mode)return row and row.modes and row.modes[mode]end
local function modeAllowed(row,mode)local state=modeState(row,mode);return state and state.canSign==true end
local function reputationText(use,mode)
 if mode=='STABLE'then return L('REPUTATION_STABLE')end
 if use and use.status=='CONFIRMED'then return L('REPUTATION_CONFIRMED',number(use.effective))
 elseif use and use.status=='NOT_APPLICABLE'then return L('REPUTATION_INACTIVE')
 elseif use and use.status=='POLICY_ZERO'then return L('REPUTATION_POLICY_ZERO')end
 return L('REPUTATION_UNKNOWN')
end
local function backend()
 local b=U.Backend();return b,b and current and b.views[current.owner..':'..current.city]
end
local function city()
 if not current or current.owner~=Game.GetLocalPlayer()then return end
 local c=Players[current.owner] and Players[current.owner]:GetCities():FindID(current.city)
 if c and c:GetOwner()==current.owner and U.Reference(current.owner,c)==current.reference then return c end
end
local function close()
 current=nil;pending=nil;requestError=nil;requestFailure=nil;lastRevision=nil
 Controls.Window:SetHide(true);ContextPtr:SetHide(true)
end
local render
local function send(action,mode)
 if not current or pending then return end
 local b,v=backend();if not city()then close();return end
 if action=='CAPITAL_CONFIRM' then
  local row;for _,r in ipairs(v and v.domains or {})do if r.id==current.domain then row=r;break end end
  if not (v and not v.quoteStale and v.stage=='READY' and v.canSign and row and row.canSign and row.quote and modeAllowed(row,mode))then render();return end
 end
 ExposedMembers.SPC_CapitalUISequence=(ExposedMembers.SPC_CapitalUISequence or 0)+1
 local token='CAPITAL:'..P.VERSION..':'..ExposedMembers.SPC_CapitalUISequence
 local packet={OnStart='SPC_P0_Request',Action=action,CityID=current.city,Domain=current.domain,Mode=mode,
  Revision=v and v.revision or -1,CityToken=v and v.token or '',Token=token}
 pending=token;requestError=nil;requestFailure=nil
 local ok,result=pcall(UI.RequestPlayerOperation,current.owner,PlayerOperations.EXECUTE_SCRIPT,packet)
 if not ok or result==false then pending=nil;requestError='CAPITAL_REQUEST_UNCONFIRMED'end
 render()
end
local function layout(v,notice,readOnly,hasQuote,hasCurrent,more,width,height,narrow)
 local column=narrow and math.min(360,math.max(220,width-16)) or math.min(295,math.floor((width-18)/3))
 local h=math.max(240,height-27);local body=h-(narrow and 40 or 0);local top=narrow and 0 or 148
 Controls.Window:SetSizeVal(narrow and column or readOnly and column*2+1 or column*3+2,h)
 Controls.DomainColumn:SetSizeVal(column,body)
 for _,name in ipairs({'ModeColumn','DetailColumn'})do Controls[name]:SetSizeVal(column,body-top);Controls[name]:SetOffsetY(top)end
 Controls.ModeColumn:SetOffsetX(narrow and 0 or column+1)
 Controls.DetailColumn:SetOffsetX(narrow and 0 or readOnly and column+1 or column*2+2)
 Controls.DomainColumn:SetHide(narrow and current.domain~=nil)
 Controls.ModeColumn:SetHide(not current.domain or readOnly or (narrow and current.mode~=nil))
 Controls.DetailColumn:SetHide(not readOnly and not current.mode)
 Controls.CompactBar:SetHide(not narrow);Controls.Back:SetHide(not current.domain)
 local balance=v and v.balance
 D.Header(column,body,Controls.DomainScroll,{{Controls.Levels,D.Levels(v)},{Controls.Balance,balance and L('BALANCE',amount(balance)) or ''}})
 Controls.Balance:SetToolTipString(balance and L('BALANCE',number(balance)) or '')
 Controls.Notice:SetWrapWidth(column-38);Controls.Notice:SetText(notice);Controls.Notice:SetHide(notice=='')
 Controls.ModeTitle:SetTruncateWidth(column-32);Controls.DetailTitle:SetTruncateWidth(column-32)
 Controls.ModeNote:SetWrapWidth(column-40);Controls.ModeNote:SetText(hasQuote and L('MODE_NOTE') or '')
 Controls.Confirm:SetSizeVal(math.min(285,column-10),41);Controls.Refresh:SetSizeVal(math.min(285,column-10),24)
 Controls.Footer:SetHide(readOnly);Controls.Confirm:SetHide(readOnly);Controls.Refresh:SetHide(readOnly)
 local y=D.Card(0,column,'Current',hasCurrent)
 y=D.Card(y,column,'Quote',hasQuote)
 y=D.Card(y,column,'Returns',hasQuote)
 y=D.Card(y,column,'Basis',hasQuote)
 D.More(y,column,L('MORE'),more,current.expanded)
 Controls.DetailScroll:SetSizeY(math.max(40,body-top-54-(readOnly and 0 or 90)-8))
 return column
end
local contractStages={
 ACTIVE='STAGE_ACTIVE',
 SETTLED='STAGE_SETTLED',
 TERMINATED='STAGE_TERMINATED',
 HELD='STAGE_HELD',
 DEBIT_INTENT='STAGE_DEBIT_INTENT',
 DEBIT_CALLING='STAGE_DEBIT_CALLING',
 CREDIT_INTENT='STAGE_CREDIT_INTENT',
 CREDIT_CALLING='STAGE_CREDIT_CALLING',
}
local function source(terms,domain)
 local specialty=L(field[domain])
 if not terms.sSourceName then return L('NO_SOURCE',specialty)end
 return L('SOURCE',specialty,terms.sSourceName,D.Level(terms.S))
end
local function ownership(terms,cityName)
 local investor=terms.sourceName or cityName
 return terms.sSourceName and L('RISK_BOTH',investor,terms.sSourceName) or L('RISK_ONE',investor)
end
local function returns(q,mode)
 local profit=q.safe-q.principal
 if mode=='STABLE' then return L('STABLE_DETAIL',amount(q.safe),amount(profit,true))end
 if not q.failure then return L('REASON_REPUTATION_UNKNOWN')end
 local text=L('VENTURE_DETAIL',number(q.probability*100),amount(q.success),amount(q.success-q.principal,true),amount(q.expected),amount(q.net,true))
  ..nl..L('OUTCOMES',number((1-q.probability)*100),amount(q.failure),amount(q.failure-q.principal,true))
 if q.net<0 then text=text..nl..L('NEGATIVE_EV')
 elseif q.net<profit then text=text..nl..L('BELOW_SAFE')end
 return text..nl..L('REVEAL')
end
local function quoteDetails(q)
 local text=L('EXACT_BASE',number(q.principal),number(q.safe),number(q.safe-q.principal))
 if q.failure then
  text=text..nl..L('EXACT_RISK',number(q.success),number(q.failure),number(q.expected),number(q.net))
 end
 return text
end
local function contractText(ct,cityName)
 local stage=contractStages[ct.stage]
 local text=L('CONTRACT_MODE',L('MODE_'..ct.mode))..nl..L('CONTRACT',stage and L(stage) or ct.stage,amount(ct.principal),ct.due)
 local detail=L('EXACT_PRINCIPAL',number(ct.principal))
 if ct.debited then
  text=text..nl..L('ACTUAL_DEBIT',amount(ct.debited))
  detail=detail..nl..L('ACTUAL_DEBIT',number(ct.debited))
 end
 text=text..nl..L('LOCKED_TERMS',ct.D,number(ct.C))..nl..source(ct,current.domain)
  ..nl..L('SIGNED_REPUTATION',reputationText(ct.reputationSource,ct.mode))
 if ct.stage=='SETTLED' then
  local net=ct.paid-(ct.debited or ct.principal)
  if ct.mode=='VENTURE' then text=text..nl..L(ct.won and 'RESULT_SUCCESS' or 'RESULT_FAILURE')end
  text=text..nl..L('SETTLED',amount(ct.paid),amount(net,true))
  detail=detail..nl..L('SETTLED',number(ct.paid),number(net))
 elseif ct.stage=='TERMINATED' then text=text..nl..L('TERMINATED')
 elseif ct.stage=='ACTIVE' then
  if ct.mode=='VENTURE' then
   text=text..nl..L('LOCKED_RISK',number(ct.probability*100),amount(ct.success),amount(ct.failure))..nl..L('REVEAL')
   detail=detail..nl..L('LOCKED_RISK',number(ct.probability*100),number(ct.success),number(ct.failure))
  else
   text=text..nl..L('STABLE_PAYOUT',amount(ct.safe))
   detail=detail..nl..L('STABLE_PAYOUT',number(ct.safe))
  end
  text=text..nl..ownership(ct,cityName)
 end
 return text,detail
end
local function viewNotice(v)
 if v and v.stage=='HELD' then return reason(v.reason,v.failure,v.networkNotice)end
 if requestError then return reason(requestError,requestFailure)end
 if pending then return L('REQUEST_WAIT')end
 if not v then return L('WAITING')end
 if not v.canSign or v.quoteStale then return reason(v.reason or 'CAPITAL_QUOTE_STALE')end
 return ''
end
local function modeSummary(row,mode)
 local admission=modeState(row,mode)
 if admission and not admission.canSign then return reason(admission.reason)end
 local q=row.quote
 if not q then return reason(row.reason,nil,row.networkNotice)end
 if mode=='STABLE' then return L('STABLE_BRIEF',amount(q.safe),amount(q.safe-q.principal,true))end
 return L('VENTURE_BRIEF',number(q.probability*100),amount(q.expected),amount(q.net,true))
end
local function unsettled(ct)
 return ct and ct.stage~='SETTLED' and ct.stage~='TERMINATED'
end
local function contractOnly(row,ct)
 return ct~=nil and (not row or not row.quote or unsettled(ct) and not row.canSign)
end
render=function()
 local c=city();if not c then close();return end
 local width,height=UIManager:GetScreenSizeVal();local narrow=width-16<800
 local _,v=backend();local byID={}
 for _,r in ipairs(v and v.domains or {})do byID[r.id]=r end
 local row=byID[current.domain]
 local contract=v and v.contracts and v.contracts[current.domain]
 local q=row and row.quote
 -- A signed record can outlive the ability to request a quote.
 local readOnly=contractOnly(row,contract) and (not q or current.mode==nil)
 if readOnly then q=nil end
 if current.domain and not row and not contract then current.domain=nil;current.mode=nil end
 if readOnly then current.mode=nil end
 local cityName=Locale.Lookup(c:GetName());Controls.CityName:SetText(cityName)
 local fieldName=current.domain and L(field[current.domain])
 Controls.ModeTitle:SetText(fieldName and L('FIELD_MODE',fieldName) or L('MODE_TITLE'))
 Controls.DetailTitle:SetText(fieldName and L('FIELD_DETAIL',fieldName,readOnly and L('CURRENT_TITLE') or L('MODE_'..(current.mode or 'STABLE'))) or L('DETAIL_TITLE'))
 local notice=viewNotice(v)
 local message=notice
 if readOnly and not narrow and notice~='' then message=''
 elseif message=='' and row and not row.canSign and not (readOnly and row.reason=='CAPITAL_DOMAIN_OCCUPIED') then message=reason(row.reason,nil,row.networkNotice)
 elseif message=='' and row and current.mode and not modeAllowed(row,current.mode)then
  local admission=modeState(row,current.mode);message=reason(admission and admission.reason)
 end
 local text,more='',''
 if contract then text,more=contractText(contract,cityName)end
 if message~='' then text=message..(text~='' and nl..nl..text or '')end
 Controls.CurrentTitle:SetText(L(contract and 'CURRENT_TITLE' or 'STATUS_TITLE'))
 Controls.Current:SetText(text)
 if q then
  Controls.Quote:SetText(L('PRINCIPAL',amount(q.principal),q.due))
  Controls.Returns:SetText(current.mode and returns(q,current.mode) or '')
  Controls.Basis:SetText(L('FUNDAMENTALS',L('DISTRICT_'..field[current.domain]),q.D)..nl..source(q,current.domain)
   ..nl..L(q.C==1 and 'NORMAL_RATE' or 'COMMERCIALIZED',number(q.C))..nl..L('RATE',number(q.r*100))
   ..nl..reputationText(q.reputationUse,current.mode)..nl..nl..ownership(q,cityName))
  more=(more~='' and more..nl..nl or '')..quoteDetails(q)
 else Controls.Quote:SetText('');Controls.Returns:SetText('');Controls.Basis:SetText('')end
 if more~='' then more=more..nl..nl..L('HELP')end
 Controls.ConfirmCaption:SetText(L(current.mode=='VENTURE' and 'CONFIRM_VENTURE' or 'CONFIRM_STABLE'))
 Controls.Confirm:SetDisabled(not(v and not v.quoteStale and v.stage=='READY' and v.canSign and row and row.canSign and q and modeAllowed(row,current.mode) and not pending))
 Controls.Refresh:SetDisabled(readOnly or pending~=nil)
 local column=layout(v,notice,readOnly,q~=nil,text~='',more,width,height,narrow);domainRows:ResetInstances();modeRows:ResetInstances()
 for _,d in ipairs(domains)do
  local id=d.id;local dr=byID[id];local ct=v and v.contracts and v.contracts[id]
  if dr or ct then
   local item=domainRows:GetInstance()
   local open=unsettled(ct)
   item.Icon:SetIcon('ICON_'..id);item.Caption:SetText(L(d.name));item.Caption:SetTruncateWidth(column-96)
   item.Marker:SetText(open and L(ct.stage=='ACTIVE' and 'INVESTING' or 'CONTRACT_PENDING') or '');item.Marker:SetHide(not open)
   local onlyContract=contractOnly(dr,ct)
   local state=onlyContract and L('VIEW_CONTRACT') or dr.canSign and L('AVAILABLE') or reason(dr.reason,nil,dr.networkNotice)
   item.State:SetWrapWidth(column-96);item.State:SetText(state)
   item.Root:SetSizeY(math.max(100,item.State:GetSizeY()+76));item.Caption:SetColorByName(current.domain==id and 'Gold' or 'White')
   item.Root:RegisterCallback(Mouse.eLClick,function()
    if current and not pending then
     current.domain=id;current.mode=nil;current.expanded=false
     if onlyContract then render()else send('CAPITAL_REFRESH')end
    end
   end)
  end
 end
 if row and not readOnly then
  local cards={};local height=96
  for _,mode in ipairs({'STABLE','VENTURE'})do
   local chosen=mode;local item=modeRows:GetInstance();cards[#cards+1]=item
   item.Caption:SetText(L('MODE_'..mode));item.Caption:SetTruncateWidth(column-52)
   item.State:SetWrapWidth(column-52);item.State:SetText(modeSummary(row,mode))
   height=math.max(height,item.State:GetSizeY()+50)
   item.Caption:SetColorByName(current.mode==mode and 'Gold' or 'White')
   item.Root:RegisterCallback(Mouse.eLClick,function()if current and not pending then current.mode=chosen;current.expanded=false;render()end end)
  end
  for _,item in ipairs(cards)do item.Root:SetSizeY(height)end
 end
 for _,name in ipairs({'Domains','DomainStack','Modes','ModeStack'})do Controls[name]:CalculateSize();Controls[name]:ReprocessAnchoring()end
 for _,name in ipairs({'DomainScroll','ModeScroll','DetailScroll'})do Controls[name]:CalculateInternalSize()end
 Controls.Window:ReprocessAnchoring();lastRevision=v and v.revision
end
local function open(pid,id)
 if pid~=Game.GetLocalPlayer() or not P.IsTestPlayer(pid)then return end
 local c=Players[pid] and Players[pid]:GetCities():FindID(id);if not c or c:GetOwner()~=pid then return end
 current={owner=pid,city=id,reference=U.Reference(pid,c)}
 pending=nil;requestError=nil;requestFailure=nil;lastRevision=nil
 ContextPtr:SetHide(false);Controls.Window:SetHide(false);send('CAPITAL_OPEN')
end
local function publish()
 if not current then return end
 if not city()then close();return end
 local b,v=backend();local ack=b and b.lastRequest
 local answered=pending and ack and ack.token==pending and ack.owner==current.owner and ack.city==current.city
 if answered then pending=nil;requestError=not ack.accepted and ack.reason or nil;requestFailure=ack.failure end
 if answered or not v or v.revision~=lastRevision then render()end
end
local function resizeEvent(kind)if current and kind==SystemUpdateUI.ScreenResize then render()end end
local function initialize()
 for _,pair in ipairs({{'Title','TITLE'},{'ModeTitle','MODE_TITLE'},{'DetailTitle','DETAIL_TITLE'},{'QuoteTitle','QUOTE_TITLE'},{'ReturnsTitle','RETURNS_TITLE'},{'BasisTitle','BASIS_TITLE'},{'CurrentTitle','CURRENT_TITLE'},{'RefreshCaption','REFRESH'},{'BackCaption','BACK'},{'CompactCloseCaption','CLOSE'}})do Controls[pair[1]]:SetText(L(pair[2]))end
 Controls.More:RegisterCallback(Mouse.eLClick,function()if current then current.expanded=not current.expanded;render()end end)
 Controls.Close:RegisterCallback(Mouse.eLClick,close);Controls.CompactClose:RegisterCallback(Mouse.eLClick,close)
 Controls.Refresh:RegisterCallback(Mouse.eLClick,function()send('CAPITAL_REFRESH')end)
 Controls.Confirm:RegisterCallback(Mouse.eLClick,function()if current then send('CAPITAL_CONFIRM',current.mode)end end)
 Controls.Back:RegisterCallback(Mouse.eLClick,function()if current and not pending then if current.mode then current.mode=nil else current.domain=nil end;render()end end)
 LuaEvents.SPC_CapitalOpen.Add(open);Events.GameCoreEventPublishComplete.Add(publish)
 Events.LoadScreenClose.Add(close);Events.LocalPlayerChanged.Add(close)
 Events.SystemUpdateUI.Add(resizeEvent)
 ContextPtr:SetInputHandler(function(message,key)
  if type(message)=='table' or type(message)=='userdata'then key=message:GetKey();message=message:GetMessageType()end
  if current and key==Keys.VK_ESCAPE then if message==KeyEvents.KeyUp then close()end;return true end
  return false
 end,true)
 close()
end
ContextPtr:SetInitHandler(initialize)
ContextPtr:SetShutdown(function()
 close();LuaEvents.SPC_CapitalOpen.Remove(open);Events.GameCoreEventPublishComplete.Remove(publish)
 Events.LoadScreenClose.Remove(close);Events.LocalPlayerChanged.Remove(close);Events.SystemUpdateUI.Remove(resizeEvent)
end)
