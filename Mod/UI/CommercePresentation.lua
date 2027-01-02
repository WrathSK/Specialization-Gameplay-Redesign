-- Shared only by the three Commerce sidebars. Formatting never feeds a request.
SPCCommercePresentation={}
local M=SPCCommercePresentation
local function L(tag,...)return Locale.Lookup('LOC_SPC_COMMERCE_'..tag,...)end
local roman={[0]='0','I','II','III','IV'}
function M.Levels(v)
 if not v or v.identity~='COMMERCE' or v.appliedRetained or v.reason=='COMMERCE_QUALIFICATION_UNKNOWN'
   or v.reason=='CAPITAL_QUALIFICATION_PENDING' or v.reason=='DEVELOPMENT_QUALIFICATION_PENDING' then return '' end
 if v.active==0 then return L('INACTIVE_LEVEL',roman[v.potential])end
 return L('LEVELS',roman[v.potential],roman[v.active])
end
function M.Level(n)return roman[n]end

-- Keep the existing six-place detail precision. Do not turn a tiny loss into zero.
function M.Number(n)
 if n==nil then return '—' end
 if n~=0 and math.abs(n)<.000001 then return string.format('%.6g',n)end
 return (string.format('%.6f',n):gsub('0+$',''):gsub('%.$',''))
end
function M.Amount(n,signed)
 if n==nil then return '—' end
 local sign=n<0 and '−' or signed and n>0 and '+' or ''
 local value=math.abs(n)
 if value>0 and value<1 then return L(n<0 and 'LOSS_UNDER_ONE' or signed and 'GAIN_UNDER_ONE' or 'UNDER_ONE')end
 local whole=math.floor(value+.5)
 local digits=string.format('%.0f',whole)
 local first=(#digits-1)%3+1
 local text=sign..digits:sub(1,first)..digits:sub(first+1):gsub('(%d%d%d)',',%1')
 return value==whole and text or L('APPROX',text)
end

-- Size the city header from only the facts actually read for this view.
function M.Header(column,height,scroll,fields)
 Controls.CityName:SetTruncateWidth(column-68)
 local y=50
 for _,field in ipairs(fields)do
  local label,text=field[1],field[2]
  label:SetHide(text=='')
  label:SetWrapWidth(column-44);label:SetText(text)
  if text~='' then label:SetOffsetY(y);y=y+label:GetSizeY()+4 end
 end
 local size=math.max(88,y+15)
 Controls.CityHeader:SetSizeY(size)
 scroll:SetOffsetY(size+32);scroll:SetSizeY(math.max(40,height-size-36))
end

-- Card positions are computed after wrapping. A collapsed disclosure has no body.
function M.Card(y,column,name,visible,body)
 local card=Controls[name..'Card']
 card:SetHide(not visible)
 if not visible then return y end
 Controls[name..'Title']:SetTruncateWidth(column-60)
 if not body then
  local label=Controls[name]
  label:SetWrapWidth(column-44);body=label:GetSizeY()
 end
 Controls[name..'Body']:SetSizeY(body)
 card:SetOffsetY(y);card:SetSizeY(body+62)
 return y+body+74
end
function M.More(y,column,title,text,expanded)
 Controls.More:SetHide(text=='')
 Controls.MoreText:SetHide(text=='' or not expanded)
 if text~='' then
  Controls.MoreCaption:SetWrapWidth(column-48)
  Controls.MoreCaption:SetText((expanded and '−  ' or '+  ')..title)
  local height=math.max(34,Controls.MoreCaption:GetSizeY()+14)
  Controls.More:SetOffsetY(y);Controls.More:SetSizeY(height)
  y=y+height+8
  Controls.MoreText:SetWrapWidth(column-44);Controls.MoreText:SetText(text)
  if expanded then
   Controls.MoreText:SetOffsetY(y);y=y+Controls.MoreText:GetSizeY()+8
  end
 end
 Controls.Details:SetSizeY(y)
end
