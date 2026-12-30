-- Shared institution display model. No gameplay calls or mutations.
SPCInstitutionPresentation={}
local M=SPCInstitutionPresentation
-- Keep row lists extensible: one level may contain multiple sibling institutions.
M.Rows={}
M.BySpecialization={RESEARCH=M.Rows,CULTURE={},INDUSTRY={},COMMERCE={}}
for level=1,4 do
 for _,kind in ipairs({'RESEARCH','CULTURE','INDUSTRY','COMMERCE'})do
  M.BySpecialization[kind][level]={level=level,name='LOC_SPC_'..kind..'_INSTITUTION_'..level,
   text='LOC_SPC_'..kind..'_INSTITUTION_'..level..'_HELP',localized=true}
 end
end
function M.GetRows(v)
 local out={};if not v then return out end
 for _,kind in ipairs({'RESEARCH','CULTURE','INDUSTRY','COMMERCE'})do
  local current=kind==v.specialization
  local established=math.max((v.institutionArchive or {})[kind] or 0,current and v.potential or 0)
  for _,entry in ipairs(M.BySpecialization[kind] or {})do
   if current or entry.level<=established then
    local row={};for k,x in pairs(entry)do row[k]=x end
    row.historical=not current;row.established=entry.level<=established;row.kind=kind
    row.icon='ICON_SPC_INSTITUTION_'..kind..'_'..entry.level;out[#out+1]=row
   end
  end
 end
 return out
end
function M.Signature(v)
 local parts={tostring(v.specialization),tostring(v.potential),tostring(v.active),tostring(v.activeStatus),tostring(v.progression)}
 for _,kind in ipairs({'RESEARCH','CULTURE','INDUSTRY','COMMERCE'})do parts[#parts+1]=tostring(v.institutionArchive and v.institutionArchive[kind] or '')end
 local s=v.institutionSummary or {}
 for _,k in ipairs({'known','reputationKnown','traditionKnown','dialogueKnown','engineeringKnown','dialogue','engineering','insights','insightsKnown','templatesKnown','buildingTemplates','districtTemplates','manuscriptKnown','prepared','manuscripts','reserved'})do parts[#parts+1]=tostring(s[k])end
 for _,k in ipairs({'tradition','reputation'})do
  local t=s[k];parts[#parts+1]=tostring(type(t))
  for _,field in ipairs({'age','state','cursor','percent','nextAge'})do parts[#parts+1]=tostring(type(t)=='table' and t[field] or nil)end
 end
 local network=v.network or {}
 parts[#parts+1]=tostring(v.network~=nil)
 for _,k in ipairs({'enabled','cost','costPending','pending','error','token','revision','epoch','turn','hasRoute','contribution'})do
  parts[#parts+1]=tostring(network[k])
 end
 for _,k in ipairs({'charged','preview','destinations'})do parts[#parts+1]=table.concat(network[k] or {},',')end
 for _,r in ipairs(M.NetworkRows(v))do
  local ids={};for _,x in ipairs(r.sources or {})do ids[#ids+1]=tostring(type(x)=='table'and x.city or x)end
  for _,x in ipairs(r.members or {})do ids[#ids+1]=x.city..'='..tostring(x.active)end
  parts[#parts+1]=table.concat({tostring(r.kind),tostring(r.source),tostring(r.receiver),tostring(r.paid),tostring(r.pending),tostring(r.level),tostring(r.received),
   tostring(r.count),tostring(r.total),tostring(r.points),tostring(r.exchangeReceivers),tostring(r.exchangeSum),tostring(r.n),tostring(r.targets),tostring(r.error),
   table.concat(ids,','),table.concat(r.kinds or {},',')},'/')
 end
 return table.concat(parts,':')
end
function M.Label(entry,key)
 local value=entry[key]
 return entry.localized and Locale.Lookup(value) or value
end
function M.Matches(v,pid,cid,x,y)
 -- Identity and freshness only; the Gameplay presentation producer owns the shape.
 return v~=nil and not v.error and v.owner==pid and v.cityID==cid and v.x==x and v.y==y
  and (M.BySpecialization[v.specialization]~=nil or v.institutionArchive~=nil or v.network~=nil)
end
function M.Filter(data,owned)
 -- Copy only display tables we change; never edit CitySupport's shared data.
 local out={};for k,v in pairs(data) do out[k]=v end
 out.BuildingsAndDistricts={}
 for _,d in ipairs(data.BuildingsAndDistricts or {}) do
  local nd={};for k,v in pairs(d) do nd[k]=v end;nd.Buildings={}
  for _,b in ipairs(d.Buildings or {}) do if not owned[b.Type] then nd.Buildings[#nd.Buildings+1]=b end end
  out.BuildingsAndDistricts[#out.BuildingsAndDistricts+1]=nd
 end
 return out
end
local function loc(key,...)return Locale.Lookup('LOC_SPC_INST_'..key,...)end
local function metric(entry,v)
 local s=v.institutionSummary
 local available=s and s.known==true
 local function display(ability,value)return {title=loc(ability),text=value or loc('PENDING')}end
 if entry.kind=='RESEARCH' and entry.level==4 then
  local t=available and s.traditionKnown~=false and s.tradition
  local value
  if available and s.traditionKnown~=false and t==false then value=loc('NOT_STARTED')
  elseif type(t)=='table' and t.percent then
   value=loc('TRADITION_VALUE',t.age,t.percent)
   if t.nextAge then value=value..'[NEWLINE]'..loc('TRADITION_NEXT',t.nextAge-t.age)end
   if t.state~='COUNTING' then value=value..'[NEWLINE]'..loc('ACCUMULATION_PAUSED')end
  end
  local insight
  if available and s.manuscriptKnown==true and type(s.manuscripts)=='number' and type(s.reserved)=='number' then
   insight=loc(s.prepared and 'INSIGHT_PREPARED' or 'INSIGHT_NOT_PREPARED')..'[NEWLINE]'..loc('INSIGHT_MANUSCRIPTS',s.manuscripts,s.reserved)
  end
  local m=display('TRADITION',value);m.extra={display('INSIGHT',insight)};m.extra[1].slot='@SPC_METRIC_INSIGHT@'
  return m
 elseif entry.kind=='COMMERCE' and entry.level==4 then
  local t=available and s.reputationKnown~=false and s.reputation;local value
  if available and s.reputationKnown~=false and t==false then value=loc('NOT_STARTED')
  elseif type(t)=='table' then
   value=loc('REPUTATION_VALUE',t.age,t.age/2)
   if t.state~='COUNTING'then value=value..'[NEWLINE]'..loc('ACCUMULATION_PAUSED')end
  end
  return display('REPUTATION',value)
 elseif entry.kind=='CULTURE' then
  if entry.level==3 then return display('DIALOGUE',available and s.dialogueKnown~=false and loc('DIALOGUE_VALUE',s.dialogue))
  elseif entry.level==4 then return display('EXPEDITION',available and s.insightsKnown~=false and loc('INSIGHTS_VALUE',s.insights))end
 elseif entry.kind=='INDUSTRY' then
  if entry.level==3 then
   local value
   if available and s.templatesKnown then
    value=loc('TEMPLATES_VALUE',s.buildingTemplates,s.districtTemplates~=nil and tostring(s.districtTemplates) or loc('PENDING_SHORT'))
    if v.activeStatus=='KNOWN' then
     if entry.historical or v.active<3 then value=value..'[NEWLINE]'..loc('STANDARDIZATION_PAUSED')
     elseif v.active>=4 and s.engineeringKnown==false then value=value..'[NEWLINE]'..loc('PENDING')
     else local boost=v.active>=4 and 2*s.engineering or 0
      value=value..'[NEWLINE]'..loc('STANDARDIZATION_VALUE',10+boost,boost)
     end
    else value=value..'[NEWLINE]'..loc('PENDING')end
   end
   return display('STANDARDIZATION',value)
  elseif entry.level==4 then return display('ENGINEERING',available and s.engineeringKnown~=false and loc('ENGINEERING_VALUE',s.engineering,2*s.engineering))end
 end
end
local metricColors={RESEARCH='ResScienceLabelCS',CULTURE='ResCultureLabelCS',COMMERCE='ResGoldLabelCS',INDUSTRY='ResProductionLabelCS'}
-- Place this marker after the relevant ability's localized description.
local metricSlot='@SPC_METRIC@'
local function place(text,kind,m,slot)
 local extra='[NEWLINE][COLOR:'..metricColors[kind]..']'..m.text..'[ENDCOLOR]'
 local first,last=text:find(slot,1,true)
 if first then
  local rest=text:sub(last+1):gsub(slot:gsub('%p','%%%0'),'')
  return text:sub(1,first-1)..extra..rest
 end
 return text..'[NEWLINE][NEWLINE]'..m.title..'：'..extra
end
local function help(entry,v)
 local text=M.Label(entry,'text')
 local m=metric(entry,v)
 if not m then return text end
 -- Each metric fills its own slot; Research IV also shows Insight Breakthrough.
 for _,x in ipairs(m.extra or {})do text=place(text,entry.kind,x,x.slot)end
 return place(text,entry.kind,m,metricSlot)
end
function M.Tooltip(index,v)
 local entry=M.GetRows(v)[index];if not entry then return '' end
 local state=loc('ACTIVE_PENDING')
 if entry.historical then state=loc('LEGACY_HELP')
 elseif not entry.established then state=loc('PREVIEW_HELP',entry.level)
 elseif type(v.active)=='number' and v.activeStatus~='UNKNOWN' then
  state=v.active>=entry.level and loc('ACTIVE_HELP') or loc('INACTIVE_HELP')
 end
 local levelKey='LOC_SPC_INST_LEVEL_'..entry.level
 local level=Locale.Lookup(levelKey)
 if level==nil or level==levelKey then level=tostring(entry.level) end
 local kind=loc(entry.kind)
 return M.Label(entry,'name')..'[NEWLINE]'..loc('CATEGORY',kind,level)
  ..'[NEWLINE][NEWLINE]'..help(entry,v)
  ..'[NEWLINE][NEWLINE]'..loc('REQUIREMENT',kind,level)..'[NEWLINE]'..loc('STATE',state)
end
-- D0080. Render only the accepted city packet. Native name resolution is UI-local.
local roman={'I','II','III','IV'}
local function net(key,...)return Locale.Lookup('LOC_SPC_NETWORK_'..key,...)end
function M.NetworkRows(v)return v and v.network and v.network.rows or {}end
function M.NetworkHeader()return net('HEADER')end
function M.NetworkName(row)return net(row.kind)end
function M.NetworkIcon(row)
 return ({RESEARCH='ICON_DISTRICT_CAMPUS',INDUSTRY='ICON_DISTRICT_INDUSTRIAL_ZONE',CULTURE='ICON_DISTRICT_THEATER'})[row.kind]
end
local function price(cost,compact)
 local delta=cost==nil and '—' or cost==0 and '0' or '-'..cost
 return net(compact and 'PRICE_SHORT' or cost==1 and 'PRICE_ONE' or 'PRICE',delta)
end
function M.NetworkSummary(b)
 local state
 if b.enabled==nil then state='STATE_PENDING'
 elseif not b.enabled then state='OFF'
 elseif not (b.pending or b.costPending) and b.cost>0 then state='RECEIVING'
 else state='ON'end
 return net(state),price(b.cost)
end
function M.NetworkCost(b,row)
 if b.cost==nil then return price(nil,true)end
 return price(row.paid and 1 or 0,true)
end
local function cityName(v,id)
 if id==v.cityID then return net('LOCAL')end
 local player=Players[v.owner]
 local c=player and player:GetCities():FindID(id)
 if c and c:GetID()==id and c:GetOwner()==v.owner then return Locale.Lookup(c:GetName())end
 return net('UNKNOWN_SOURCE')
end
function M.NetworkMember(v,x)
 return cityName(v,x.city),x.active and net('LEVEL',roman[x.active]) or net('STATE_PENDING')
end
local function names(v,ids)
 local value
 for _,x in ipairs(ids or {})do
  local name=cityName(v,type(x)=='table' and x.city or x)
  value=value and net('PAIR',value,name) or name
 end
 return value or net('NONE')
end
function M.NetworkTooltip(row,v)
 local lines={M.NetworkName(row)}
 local function origins()
  return names(v,row.sources and #row.sources>0 and row.sources or row.members)
 end
 if row.kind=='HUB' then
  local kinds
  for _,k in ipairs(row.kinds)do kinds=kinds and net('PAIR',kinds,net(k)) or net(k)end
  lines[#lines+1]=kinds and net('HUB_HELP',kinds) or net('HUB_EMPTY')
 elseif row.kind=='RESEARCH' then
  if row.source then lines[#lines+1]=net('RESEARCH_SOURCE',roman[row.level])
   if row.points then lines[#lines+1]=net('EXCHANGE',row.exchangeReceivers,row.exchangeSum,row.points)end end
  if row.receiver and row.received and row.received>0 then
   lines[#lines+1]=net('RESEARCH_RECEIVER',origins(),roman[row.received],row.count,row.total)
  elseif row.receiver and row.received==0 then
   lines[#lines+1]=net('RESEARCH_NONE')
  end
 elseif row.kind=='CULTURE' then
  if row.source then lines[#lines+1]=net('CULTURE_SOURCE')end
  if row.receiver and row.n then lines[#lines+1]=net('CULTURE_RECEIVER',origins(),row.n)end
 else
  if row.source then lines[#lines+1]=net('INDUSTRY_SOURCE',roman[row.level])end
  if row.receiver and row.targets then lines[#lines+1]=net('INDUSTRY_RECEIVER',origins(),row.targets)end
 end
 if row.paid then lines[#lines+1]=net('PAID')end
 if row.pending or v.network.pending then lines[#lines+1]=net('PENDING_HELP')end
 if row.error then lines[#lines+1]=net('ERROR_HELP')end
 return table.concat(lines,'[NEWLINE][NEWLINE]')
end
function M.NetworkNotes(v)
 local b=v.network
 local notes={}
 local function add(head,body,tip)notes[#notes+1]={head=head,body=body,tip=tip or body}end
 local hub,count,waiting=nil,0,nil
 for _,row in ipairs(b.rows)do
  if row.kind=='HUB'then hub=row
  else
   count=count+1
   if row.pending or row.error then waiting=waiting and net('PAIR',waiting,net(row.kind)) or net(row.kind)end
  end
 end
 local pending=b.pending or b.costPending or b.error or b.enabled==nil
 if count==0 and not pending then
  add(nil,net(b.hasRoute==false and 'NO_ROUTE' or 'EMPTY'))
 end
 if hub then add(net('HUB'),net('STATE_HUB',#hub.kinds),M.NetworkTooltip(hub,v))end
 if b.destinations and #b.destinations>0 then
  add(net('CONTRIBUTION'),net('PROVIDE',names(v,b.destinations),net(b.contribution)))
 end
 if pending then
  add(net((b.error or not b.token) and 'VERIFYING' or 'UPDATING'),net(b.cost~=nil and 'RETAINED' or 'UNCONFIRMED'))
 elseif waiting then add(net('VERIFYING'),waiting)end
 return notes
end
