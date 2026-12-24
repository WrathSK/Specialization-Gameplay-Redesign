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
 parts[#parts+1]=table.concat({tostring(network.enabled),tostring(network.cost),tostring(network.costPending)},'/')
 for _,r in ipairs(M.NetworkRows(v))do
  local ids={};for _,x in ipairs(r.sources or {})do ids[#ids+1]=tostring(type(x)=='table'and x.city or x)end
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
  and (M.BySpecialization[v.specialization]~=nil or v.institutionArchive~=nil or #M.NetworkRows(v)>0 or v.network and v.network.enabled==true)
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
-- D0075 network section: rows come ready-made from Gameplay; this only formats them.
local roman={'I','II','III','IV'}
local function net(key,...)return Locale.Lookup('LOC_SPC_NETWORK_'..key,...)end
function M.NetworkRows(v)return v and v.network and v.network.rows or {}end
function M.NetworkHeader(v)
 local b=v.network
 if not b or b.enabled==nil then return net('HEADER')end
 return net('HEADER')..' · '..net(b.enabled and 'ON' or 'OFF')..' · '..net('PRICE',0-(b.cost or 0))..(b.costPending and ' …' or '')
end
function M.NetworkName(row)return net(row.kind)end
function M.NetworkIcon(row)
 return ({RESEARCH='ICON_DISTRICT_CAMPUS',INDUSTRY='ICON_DISTRICT_INDUSTRIAL_ZONE',CULTURE='ICON_DISTRICT_THEATER',HUB='ICON_DISTRICT_COMMERCIAL_HUB'})[row.kind]
end
function M.NetworkState(row)
 if row.pending then return net('STATE_PENDING')end
 if row.paid then return net('PAID')end
 if row.kind=='HUB' then return net('STATE_HUB',#(row.kinds or {}))end
 if row.source and row.receiver then return net('STATE_BOTH')end
 if row.source then return row.level and net('STATE_SOURCE_LEVEL',roman[row.level] or tostring(row.level)) or net('STATE_SOURCE')end
 if row.kind=='RESEARCH' and row.received then return net('STATE_RECEIVER_LEVEL',roman[row.received] or tostring(row.received))end
 return net('STATE_RECEIVER')
end
local function names(owner,ids)
 local out={};local player=Players and Players[owner];local cities=player and player:GetCities()
 for _,x in ipairs(ids or {})do
  local id=type(x)=='table' and x.city or x;local c=cities and cities:FindID(id)
  out[#out+1]=c and Locale.Lookup(c:GetName()) or ('#'..tostring(id))
 end
 return #out>0 and table.concat(out,'、') or net('NONE')
end
function M.NetworkTooltip(row,v)
 local lines={M.NetworkName(row)}
 local level=function(n)return roman[n] or tostring(n or 0)end
 if row.kind=='HUB' then
  local kinds={};for _,k in ipairs(row.kinds or {})do kinds[#kinds+1]=net(k)end
  lines[#lines+1]=net('HUB_HELP',table.concat(kinds,'、'))
 elseif row.kind=='RESEARCH' then
  if row.source then lines[#lines+1]=net('RESEARCH_SOURCE',level(row.level))
   if row.points then lines[#lines+1]=net('EXCHANGE',row.exchangeReceivers or 0,row.exchangeSum or 0,row.points)end end
  if row.receiver then lines[#lines+1]=net('RESEARCH_RECEIVER',names(v.owner,row.sources),level(row.received),row.count or 0,row.total or 0)end
 elseif row.kind=='CULTURE' then
  if row.source then lines[#lines+1]=net('CULTURE_SOURCE')end
  if row.receiver then lines[#lines+1]=net('CULTURE_RECEIVER',names(v.owner,row.sources),row.n or 0)end
 else
  if row.source then lines[#lines+1]=net('INDUSTRY_SOURCE',level(type(v.active)=='number' and v.active or nil))end
  if row.receiver then lines[#lines+1]=net('INDUSTRY_RECEIVER',names(v.owner,row.sources),row.targets or 0)end
 end
 if row.paid then lines[#lines+1]=net('PAID')end
 if row.pending then lines[#lines+1]=net('PENDING_HELP')end
 if row.error then lines[#lines+1]=net('ERROR_HELP')end
 return table.concat(lines,'[NEWLINE][NEWLINE]')
end
