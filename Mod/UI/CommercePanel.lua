include('RuntimeCore')
include('CommerceUI')
include('CommercePresentation')
include('InstanceManager')
local D=SPCCommercePresentation
local P=SPCP0;local U=SPCCommerceUI
local current,pending,lastRevision,lastToken,requestError
local initialized=false
local domains=InstanceManager:new('CommerceDomain','Root',Controls.Domains)
local render,toggle
local function L(k,...)return Locale.Lookup('LOC_SPC_COMMERCE_'..k,...)end
local number=D.Number
local function reason(k)
 local keys={COMMERCE_EFFECTIVE='EFFECTIVE',COMMERCE_NOT_SELECTED='NOT_SELECTED',COMMERCE_LOCAL_DISTRICT_REQUIRED='LOCAL_DISTRICT_REQUIRED',
  COMMERCE_CAPACITY='NO_WORKERS',COMMERCE_IDENTITY_REQUIRED='IDENTITY_REQUIRED',
  COMMERCE_QUALIFICATION_UNKNOWN='QUALIFICATION_PENDING',COMMERCE_MIXED_FACTS='NETWORK_WAIT',
  COMMERCE_WORKERS_UNKNOWN='WORKERS_UNKNOWN',COMMERCE_DISTRICT_FACTS_UNKNOWN='DISTRICT_PENDING',
  COMMERCE_SOURCE_UNKNOWN='YIELD_PENDING',COMMERCE_STANDARD_SPEED_ONLY='SPEED',
  COMMERCE_REQUEST_UNCONFIRMED='REQUEST_UNCONFIRMED',COMMERCE_VIEW_STALE='VIEW_STALE',
  COMMERCE_ACTIVE_III_REQUIRED='INACTIVE',COMMERCE_NETWORK_UNKNOWN='NETWORK_WAIT',
  COMMERCE_REPUTATION_UNKNOWN='REPUTATION_UNKNOWN',COMMERCE_SOURCE_IDENTITY_UNKNOWN='SOURCE_IDENTITY_UNKNOWN'}
 return keys[k] and L(keys[k]) or L('ERROR',k or L('WAITING'))
end
local function backendView()
 local b=U.Backend();if not b or not current then return b end
 return b,b.views[current.owner..':'..current.city]
end
local function city()
 if not current or current.owner~=Game.GetLocalPlayer() or not P.IsTestPlayer(current.owner)then return end
 local c=Players[current.owner] and Players[current.owner]:GetCities():FindID(current.city)
 if c and c:GetOwner()==current.owner and U.Reference(current.owner,c)==current.reference then return c end
end
local function close()
 current=nil;pending=nil;requestError=nil;lastRevision=nil;lastToken=nil
 Controls.Window:SetHide(true);ContextPtr:SetHide(true)
end
local function layout(v,summary,reputation,message,more)
 local width,height=UIManager:GetScreenSizeVal()
 local narrow=width-16<591;local column=narrow and math.min(360,math.max(220,width-16)) or 295
 local h=math.max(240,height-27);local top=narrow and 0 or 148
 Controls.Window:SetSizeVal(narrow and column or column*2+1,h)
 Controls.DomainColumn:SetSizeVal(column,h)
 Controls.DetailColumn:SetSizeVal(column,h-top);Controls.DetailColumn:SetOffsetX(narrow and 0 or column+1);Controls.DetailColumn:SetOffsetY(top)
 Controls.DomainColumn:SetHide(narrow and current.domain~=nil);Controls.DetailColumn:SetHide(current.domain==nil)
 Controls.Back:SetHide(not narrow)
 D.Header(column,h,Controls.DomainScroll,{{Controls.Levels,D.Levels(v)},{Controls.Summary,summary},{Controls.Reputation,reputation}})
 Controls.Reputation:SetToolTipString(reputation)
 Controls.Notice:SetWrapWidth(column-38);Controls.Notice:SetText(message);Controls.Notice:SetHide(message=='' or current.domain~=nil)
 Controls.DetailTitle:SetTruncateWidth(column-32)
 Controls.Confirm:SetSizeVal(math.min(285,column-10),41)
 Controls.Back:SetSizeVal(math.min(285,column-10),24)
 local y=0
 for _,name in ipairs({'Status','Value','Rules','Source'})do y=D.Card(y,column,name,true)end
 D.More(y,column,L('MORE'),more,current.expanded)
 local footer=narrow and 90 or 66
 Controls.Footer:SetSizeY(footer)
 Controls.DetailScroll:SetSizeY(math.max(40,h-top-54-footer-8))
 return column
end
local function reputationText(v)
 local use=v.reputationUse
 if use then
  if use.status=='CONFIRMED' then return L('REPUTATION',number(use.age),number(use.effective))end
  if use.status=='POLICY_ZERO' then return L('REPUTATION_POLICY_ZERO')end
  if use.status=='NOT_APPLICABLE' then return L('REPUTATION_INACTIVE')end
  return L('REPUTATION_UNKNOWN')
 end
 return v.reputationMessage or L('REPUTATION_UNKNOWN')
end
local function notice(v)
 local notes={}
 if pending then notes[#notes+1]=L('REQUEST_WAIT')
 elseif requestError and (not v or requestError~=v.reason)then notes[#notes+1]=reason(requestError)end
 if not v then notes[#notes+1]=L('WAITING')
 elseif v.bindingUnconfirmed then notes[#notes+1]=L('BINDING_WAIT')
 elseif v.writeUnconfirmed then
  notes[#notes+1]=L('WRITE_UNCONFIRMED',v.totalGold==nil and L('READBACK_UNKNOWN') or number(v.totalGold))
 elseif v.stage~='READY' then notes[#notes+1]=reason(v.reason)end
 return table.concat(notes,'[NEWLINE]')
end
render=function()
 local c=city();if not c then close();return end
 local _,v=backendView()
 if v and v.reference~=current.reference then v=nil end
 local good=v and v.identity=='COMMERCE' and v.stage=='READY'
 Controls.CityName:SetText(Locale.Lookup(c:GetName()))
 local summary=good and L('SIDEBAR_CAPACITY',#v.effective,number(v.workers)) or ''
 local reputation=good and reputationText(v) or ''
 if v and (v.bindingUnconfirmed or v.writeUnconfirmed)then summary=L('WAITING')end
 local rows,defs,order,seen={},{},{},{}
 for _,row in ipairs(v and v.domains or {})do rows[row.id]=row end
 for _,def in ipairs(U.DOMAINS)do defs[def.id]=def end
 -- A selection can survive loss of activation. It does not imply a measured row.
 for _,id in ipairs(v and v.selected or {})do if rows[id]then order[#order+1]=id;seen[id]=true end end
 for _,def in ipairs(U.DOMAINS)do if rows[def.id] and not seen[def.id]then order[#order+1]=def.id end end
 if current.domain and not rows[current.domain]then current.domain=nil;current.expanded=false end
 local row=rows[current.domain]
 local message=notice(v)
 local more=''
 if row then
  local key=defs[row.id].key
  local yieldName=L('YIELD_'..key)
  Controls.DetailTitle:SetText(L('DOMAIN_'..key))
  Controls.Status:SetText(reason(row.reason)..(message~='' and '[NEWLINE]'..message or ''))
  local detail=row.selected and L('VALUE_PAUSED') or L('VALUE_AFTER_ENABLE',yieldName)
  local localOnly=key=='HOLY_SITE' or key=='HARBOR'
  local source=localOnly and L('LOCAL_YIELD',yieldName) or L('SOURCE_AFTER_ENABLE',yieldName,L('SPECIALTY_'..key))
  local rules=L('SLOTS')..'[NEWLINE]'..L('LIFO_HELP')
  more=L('FORMULA')..'[NEWLINE][NEWLINE]'..L('STOP_HELP')
  if row.effective and row.X~=nil and not (v.bindingUnconfirmed or v.writeUnconfirmed)then
   detail=L('VALUE_DETAIL',number(row.gold),number(v.totalGold))
   if not good then detail=L('RETAINED')..'[NEWLINE]'..detail end
   source=L('SOURCE_DETAIL',Locale.Lookup(row.sourceName),yieldName,D.Amount(row.X),number(row.localD))..'[NEWLINE]'..source
   more=L('CALCULATION',number(row.X),number(row.raw),number(row.gold))..'[NEWLINE][NEWLINE]'..more
  elseif not good then detail=L('WAITING')end
  Controls.Value:SetText(detail);Controls.Rules:SetText(rules);Controls.Source:SetText(source)
 else
  Controls.Status:SetText(message);Controls.Value:SetText('');Controls.Source:SetText('');Controls.Rules:SetText('')
 end
 Controls.ConfirmCaption:SetText(L(row and row.selected and 'STOP' or 'START'))
 Controls.Confirm:SetDisabled(not(good and v.canConfigure and row and (row.selected or row.eligible)) or pending~=nil)
 local column=layout(v,summary,reputation,message,more);domains:ResetInstances()
 for _,id in ipairs(order)do
  local def=defs[id];local item=rows[id];local instance=domains:GetInstance()
  instance.Icon:SetIcon('ICON_'..id);instance.Caption:SetText(L('DOMAIN_'..def.key))
  instance.Caption:SetTruncateWidth(column-96)
  instance.Marker:SetText(item.selected and L(item.effective and 'RUNNING' or 'SELECTED_PAUSED') or '')
  instance.Marker:SetHide(not item.selected)
  local text=item.effective and good and L('PER_TURN',number(item.gold)) or reason(item.reason)
  instance.State:SetWrapWidth(column-96);instance.State:SetText(text)
  instance.Root:SetSizeY(math.max(100,instance.State:GetSizeY()+76))
  instance.Caption:SetColorByName(current.domain==id and 'Gold' or 'White')
  instance.Root:RegisterCallback(Mouse.eLClick,function()if current and not pending then current.domain=id;current.expanded=false;render()end end)
 end
 for _,id in ipairs({'Domains','DomainStack'})do Controls[id]:CalculateSize();Controls[id]:ReprocessAnchoring()end
 Controls.DomainScroll:CalculateInternalSize();Controls.DetailScroll:CalculateInternalSize();Controls.Window:ReprocessAnchoring()
 lastRevision=v and v.revision;lastToken=v and v.token
end
toggle=function(domain)
 if pending then return end
 local c=city();local b,v=backendView()
 if not c or not U.Available(v) or not v.canConfigure or v.reference~=current.reference then render();return end
 local row;for _,r in ipairs(v.domains or {})do if r.id==domain then row=r;break end end
 if not row or (not row.selected and not row.eligible)then return end
 ExposedMembers.SPC_CommerceUISequence=(ExposedMembers.SPC_CommerceUISequence or 0)+1
 local token='COMMERCE:'..P.VERSION..':'..ExposedMembers.SPC_CommerceUISequence
 local packet={OnStart='SPC_P0_Request',Action='COMMERCE_SELECT',CityID=current.city,Domain=domain,Enabled=not row.selected,
  Reference=current.reference,CityToken=v.token,Revision=v.revision,Token=token}
 pending=token;requestError=nil -- latch before native re-entry; never send on render/hover.
 local ok,result=pcall(UI.RequestPlayerOperation,current.owner,PlayerOperations.EXECUTE_SCRIPT,packet)
 if not ok or result==false then pending=nil;requestError='COMMERCE_REQUEST_UNCONFIRMED'end
 render()
end
local function open(pid,id)
 if pid~=Game.GetLocalPlayer() or not P.IsTestPlayer(pid)then return end
 local c=Players[pid] and Players[pid]:GetCities():FindID(id);local b=U.Backend();local v=b and b.views[pid..':'..id]
 if not c or c:GetOwner()~=pid or not U.Available(v) or v.reference~=U.Reference(pid,c)then return end
 current={owner=pid,city=id,reference=v.reference};pending=nil;requestError=nil;lastRevision=nil;lastToken=nil
 ContextPtr:SetHide(false);Controls.Window:SetHide(false);render()
end
local function publish()
 if not current then return end
 if not city()then close();return end
 local b,v=backendView();local ack=b and b.lastRequest
 local answered=pending and ack and ack.token==pending and ack.owner==current.owner and ack.city==current.city
 if answered then pending=nil;requestError=not ack.accepted and ack.reason or nil end
 if answered or not v or v.revision~=lastRevision or v.token~=lastToken then render()end
end
local function resizeEvent(kind)if current and kind==SystemUpdateUI.ScreenResize then render()end end
local function initialize()
 if initialized then return end
 Controls.More:RegisterCallback(Mouse.eLClick,function()if current then current.expanded=not current.expanded;render()end end)
 Controls.CloseButton:RegisterCallback(Mouse.eLClick,close)
 Controls.Confirm:RegisterCallback(Mouse.eLClick,function()if current and current.domain then toggle(current.domain)end end)
 Controls.Back:RegisterCallback(Mouse.eLClick,function()if current then current.domain=nil;render()end end)
 for _,pair in ipairs({{'Title','TITLE'},{'DetailTitle','DETAIL_TITLE'},{'ValueTitle','VALUE_TITLE'},{'SourceTitle','SOURCE_TITLE'},{'RulesTitle','RULES_TITLE'},{'StatusTitle','STATUS_TITLE'},{'BackCaption','BACK'}})do Controls[pair[1]]:SetText(L(pair[2]))end
 LuaEvents.SPC_CommerceOpen.Add(open);Events.GameCoreEventPublishComplete.Add(publish)
 Events.LoadScreenClose.Add(close);Events.LocalPlayerChanged.Add(close)
 ContextPtr:SetInputHandler(function(message,key)
  if type(message)=='table' or type(message)=='userdata'then key=message:GetKey();message=message:GetMessageType()end
  if current and key==Keys.VK_ESCAPE then
   if message==KeyEvents.KeyUp then close()end
   return true
  end
  return false
 end,true)
 Events.SystemUpdateUI.Add(resizeEvent)
 initialized=true;close()
end
ContextPtr:SetInitHandler(initialize)
ContextPtr:SetShutdown(function()
 close()
 if initialized then
  LuaEvents.SPC_CommerceOpen.Remove(open);Events.GameCoreEventPublishComplete.Remove(publish)
  Events.LoadScreenClose.Remove(close);Events.LocalPlayerChanged.Remove(close);Events.SystemUpdateUI.Remove(resizeEvent);initialized=false
 end
end)
