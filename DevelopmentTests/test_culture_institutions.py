"""Current Research/Culture institution UI, actual Lua with isolated controls.

Proves selected-city identity, cumulative rows and ACTIVE/UNKNOWN display logic;
native typography, truncation and layout still require visual acceptance.
"""
from pathlib import Path
import sqlite3
import unittest
import xml.etree.ElementTree as ET
from lupa.lua55 import LuaRuntime

ROOT=Path(__file__).resolve().parents[1]


def display(language="zh_Hans_CN"):
    lua=LuaRuntime()
    db=sqlite3.connect(':memory:')
    db.execute('create table LocalizedText(Language text,Tag text,Text text,primary key(Language,Tag))')
    db.executescript((ROOT/'Mod/Text/TestText.sql').read_text())
    db.executescript((ROOT/'Mod/Text/Restructuring.sql').read_text())
    lua.globals().loc=lua.table_from(dict(db.execute("select Tag,Text from LocalizedText where Language=?", (language,))))
    db.close()
    lua.execute('''
      function include()end
      Locale={Lookup=function(k,...)local t=loc[k]or k;for i,x in ipairs({...})do t=t:gsub('{ '..i..' }',tostring(x)):gsub('{'..i..'}',tostring(x))end;return t end}
      local function event()local e={};function e.Add(f)e.f=f end;function e.Remove(f)if e.f==f then e.f=nil end end;return setmetatable(e,{__call=function(_,...)if e.f then return e.f(...)end end})end
      LuaEvents={SPC_InstitutionOverview=event(),SPC_PresentationChanged=event(),SPC_PresentationConsumerReady=event()}
      ExposedMembers={SPC_P0={}};turn=1;Game={GetLocalPlayer=function()return 0 end,GetCurrentGameTurn=function()return turn end}
      SPCP0={IsTestPlayer=function(id)return id==0 end};PlayerOperations={EXECUTE_SCRIPT=91}
      city={GetID=function()return 4 end,GetOwner=function()return 0 end,GetX=function()return 8 end,GetY=function()return 9 end}
      towns={}
      function town(id,name)
       towns[id]={GetID=function()return id end,GetOwner=function()return 0 end,GetName=function()return name end}
      end
      Players={[0]={GetCities=function()return {FindID=function(_,id)return towns[id]end}end}}
      sent={};measured={}
      UI={GetHeadSelectedCity=function()return city end,RequestPlayerOperation=function(pid,op,p)
       sent[#sent+1]={pid=pid,op=op,p=p}
      end}
      local function control()local c={}
       function c:SetHide(v)self.hidden=v end;function c:IsHidden()return self.hidden or false end
       function c:SetIcon(v,size)self.icon=v;self.iconSize=size end;function c:SetSizeVal(w,h)self.w=w;self.h=h end;function c:SetText(v)self.text=v end;function c:SetAlpha(v)self.alpha=v end;function c:SetColorByName(v)self.color=v end
       function c:SetToolTipString(v)self.tip=v end;function c:CalculateSize()sizes=sizes+1 end
       function c:SetOffsetY(v)self.y=v end;function c:SetSizeY(v)self.h=v end
       function c:GetSizeY()return self.h or measured[self.text] or 18 end
       function c:CalculateInternalSize()scrollUpdates=(scrollUpdates or 0)+1 end
       function c:ReprocessAnchoring()end;function c:ChangeParent()parents=parents+1 end
       function c:DestroyChild()end
       return c
      end
      local function checkBox()
       local box,label={},control()
       function box:GetTextButton()return label end
       function box:SetDisabled(v)self.disabled=v end
       function box:SetCheck(v)self.checked=v end
       function box:RegisterCheckHandler(f)self.toggle=f end
       function box:SetToolTipString(v)self.tip=v end
       return box
      end
      sizes=0;parents=0;nativeRenders=0;resets=0
      Controls={InstitutionContainer=control(),InstitutionRows=control(),InstitutionHeader=control(),PanelBreakdown=control(),
       InstitutionHeaderGrid=control(),NetworkHeaderGrid=control(),NetworkHeader=control(),NetworkRows=control(),
       NetworkSection=control(),NetworkNotes=control(),NetworkSummary=control(),NetworkSwitch=checkBox(),NetworkTotal=control()}
      parent=control();parent.GetChildren=function()return {Controls.InstitutionContainer}end
      parent.SortChildren=function()error('already first; no re-sort')end
      ContextPtr={SetHide=function()end,LookUpControl=function()return parent end,
       SetInitHandler=function(self,f)init=f end,SetShutdown=function(self,f)shutdown=f end}
      InstanceManager={new=function(_,template,_,container)local m={items={},pool={}}
       function m:GetInstance()
        local row=table.remove(self.pool) or {Top=control(),Icon=control(),Stage=control(),Name=control(),State=control(),
         TitleLine=control(),Kind=control(),Emblem=control(),Cost=control(),Sources=control(),City=control(),Level=control(),
         Heading=control(),Body=control(),Empty=control()}
        self.items[#self.items+1]=row;return row
       end
       function m:ResetInstances()
        if self==rows then resets=resets+1 end
        while #self.items>0 do local r=table.remove(self.items);if r.OnResetting then r:OnResetting()end
         self.pool[#self.pool+1]=r end
       end
       function m:DestroyInstances()
        self:ResetInstances()
        for _,r in ipairs(self.pool)do if r.OnDestroying then r:OnDestroying()end end
        self.pool={}
       end
       if template=='InstitutionRowInstance'then rows=m
       elseif template=='NetworkKindInstance'then networkRows=m
       elseif template=='NetworkNoteInstance'then networkNotes=m
       elseif template=='NetworkSourceInstance'then
        function container:CalculateSize()
         self.h=math.max(0,#m.items-1)*4
         for _,line in ipairs(m.items)do self.h=self.h+line.Top:GetSizeY()end
        end
       else error(template)end
       return m
      end}
      local buildings={{BuildingType='BUILDING_SPC_OWN',InternalOnly=true},{BuildingType='BUILDING_OTHER_MOD',InternalOnly=true}}
      GameInfo={Buildings=function()return ipairs(buildings)end}
      -- Match the game's single row iterator rather than ipairs' index/value pair.
      GameInfo.Buildings=function()local i=0;return function()i=i+1;return buildings[i]end end
      function ViewPanelBreakdown(d)nativeRenders=nativeRenders+1;rendered=d;if duringNative then duringNative(d)end end
      data={Owner=0,City=city,BuildingsAndDistricts={{Buildings={{Type='BUILDING_SPC_OWN'},{Type='BUILDING_LIBRARY'},{Type='BUILDING_OTHER_MOD'}}}}}
      v={owner=0,cityID=4,x=8,y=9,specialization='CULTURE',potential=4,active=4,activeStatus='KNOWN'}
      ExposedMembers.SPC_P0.CityPresentationView=v
      -- Pure display fixture supplies an explicitly accepted UI packet, not a production mirror fallback.
      displayAccepted=true
      local service={epoch=1,version='DISPLAY',scope='CITY_PRESENTATION',Has=function()end,Take=function()end,Discard=function()end}
      ExposedMembers.SPC_P0.Version='DISPLAY';ExposedMembers.SPC_P0.PlayerActionReplies={Presentations=service}
      local deliveries=0
      function deliverDisplay()
       deliveries=deliveries+1
       local s=ExposedMembers.SPC_P0;local value=s.CityPresentationView
       local m={owner=data.Owner,cityID=data.City:GetID(),x=data.City:GetX(),y=data.City:GetY(),backend=s,parent=s.PlayerActionReplies,channel=service,
        epoch=1,has=service.Has,take=service.Take,discard=service.Discard}
       return {status=value and not value.error and 'READY'or 'UNAVAILABLE',view=value,meta=m,sourceSequence=0,deliverySequence=deliveries,version='DISPLAY'}
      end
      local e=LuaEvents.SPC_PresentationChanged
      setmetatable(e,{__call=function(_,packet)
       if packet==nil and displayAccepted then packet=deliverDisplay()end
       if e.f then return e.f(packet)end
      end})
    ''')
    for filename in ['InstitutionPresentation.lua','UI/InstitutionOverview.lua','UI/NetworkReceptionUI.lua','UI/Institutions.lua']:
        lua.execute((ROOT/'Mod'/filename).read_text())
    lua.execute('init();LuaEvents.SPC_PresentationChanged(deliverDisplay());ViewPanelBreakdown(data)')
    return lua


class CultureInstitutionDisplay(unittest.TestCase):
    def test_culture_names_cumulative_levels_and_current_row(self):
        lua=display()
        lua.execute('''
          local expected={'文艺同好会','赞助人行会','人文联合会','博雅总院'}
          local icons='ICON_SPC_LEVEL_CULTURE_'
          assert(#rows.items==4 and not Controls.InstitutionContainer.hidden)
          for i,row in ipairs(rows.items)do
           assert(row.Name.text==expected[i] and row.Icon.icon==icons..i and row.Stage.text==nil)
           assert(row.State.text==(i==4 and '当前' or '已激活'))
          end
          assert(rows.items[3].Top.tip:find('时代对话',1,true))
          assert(rows.items[4].Top.tip:find('巨作启迪',1,true))
          assert(rows.items[4].Top.tip:find('文化见闻',1,true))
          assert(#rendered.BuildingsAndDistricts[1].Buildings==2)
          assert(#data.BuildingsAndDistricts[1].Buildings==3)
          for potential=1,2 do v.potential=potential;v.active=potential;LuaEvents.SPC_PresentationChanged();assert(#rows.items==4 and rows.items[potential+1].State.text=='尚未建立')end
        ''')

    def test_active_drop_keeps_established_rows_and_unknown_does_not_erase(self):
        lua=display()
        lua.execute('''
          v.active=2;LuaEvents.SPC_PresentationChanged()
          assert(#rows.items==4 and rows.items[2].State.text=='当前' and rows.items[4].State.text=='未激活')
          ExposedMembers.SPC_P0.CityPresentationView={owner=0,cityID=4,error='temporary'}
          LuaEvents.SPC_PresentationChanged()
          assert(#rows.items==4 and rows.items[4].Name.text=='博雅总院' and rows.items[4].State.text=='待确认')
          ExposedMembers.SPC_P0.CityPresentationView=v;v.active=4;LuaEvents.SPC_PresentationChanged()
          assert(rows.items[4].State.text=='当前')
        ''')

    def test_same_city_identity_change_refreshes_both_signatures(self):
        lua=display()
        lua.execute('''
          local before=nativeRenders;v.specialization='RESEARCH';LuaEvents.SPC_PresentationChanged()
          assert(nativeRenders==before+1 and rows.items[1].Name.text=='学者结社')
          assert(rows.items[4].Name.text=='学术总署')
          v.specialization='CULTURE';LuaEvents.SPC_PresentationChanged();assert(rows.items[1].Name.text=='文艺同好会')
          v.specialization='INDUSTRY';LuaEvents.SPC_PresentationChanged();assert(rows.items[1].Name.text=='匠作坊')
          v.specialization='COMMERCE';LuaEvents.SPC_PresentationChanged();assert(not Controls.InstitutionContainer.hidden and #rows.items==4 and rows.items[4].Name.text=='资本信托')
        ''')

    def test_selected_city_and_owner_guard_prevent_stale_presentation(self):
        lua=display()
        lua.execute('''
          local other={GetID=function()return 5 end,GetOwner=function()return 0 end,GetX=function()return 1 end,GetY=function()return 1 end}
          local d={Owner=0,City=other,BuildingsAndDistricts={}}
          ViewPanelBreakdown(d);assert(Controls.InstitutionContainer.hidden)
          ViewPanelBreakdown(data);assert(not Controls.InstitutionContainer.hidden)
          data.Owner=1;ViewPanelBreakdown(data);assert(Controls.InstitutionContainer.hidden)
        ''')

    def test_duplicate_notifications_do_not_rebuild_and_sibling_rows_supported(self):
        lua=display()
        lua.execute('''
          local s,r,n=sizes,resets,nativeRenders
          for i=1,1000 do LuaEvents.SPC_PresentationChanged();LuaEvents.SPC_InstitutionOverview(data,v)end
          assert(sizes==s and resets==r and nativeRenders==n and parents==1)
          local model=SPCInstitutionPresentation
          model.BySpecialization.CULTURE[5]={level=4,name='Sibling',text='Same level'}
          v.active=3;LuaEvents.SPC_PresentationChanged();assert(#rows.items==5 and rows.items[5].State.text=='未激活')
          v.active=4;LuaEvents.SPC_PresentationChanged();assert(rows.items[4].State.text=='当前' and rows.items[5].State.text=='当前')
        ''')

    def test_existing_layout_and_all_added_localizations_are_well_formed(self):
        root=ET.parse(ROOT/'Mod/UI/Institutions.xml').getroot()
        row=root.find("./Instance[@Name='InstitutionRowInstance']/Grid")
        self.assertEqual(row.get('Size'),'parent,32')
        name=next(x for x in row.iter() if x.get('ID')=='Name')
        self.assertEqual(name.get('TruncateWidth'),'parent')
        for file in ['InstitutionPresentation.lua','UI/InstitutionOverview.lua','UI/Institutions.lua']:
            source=(ROOT/'Mod'/file).read_text()
            for forbidden in ['RequestPlayerOperation','SetUpdate','SetProperty','CreateBuilding','RemoveBuilding']:
                self.assertNotIn(forbidden,source)


if __name__=='__main__':unittest.main()
