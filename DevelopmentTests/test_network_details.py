"""D0080. Cross the real selected-city channel into a separate UI VM.

Game events, native controls, names and text measurement are fixtures. The
bridge, preference, cost writer, packet, UI modules and localizations are real.
"""
from pathlib import Path
import unittest
from xml.etree import ElementTree

from test_b265_city_presentation import presentation
from test_culture_institutions import display
from test_network_reception_b580 import reception
from test_refactor_s9c6a import fixture as channel

MOD = Path(__file__).resolve().parents[1] / 'Mod'


def cross(vm, value):
    if not hasattr(value, 'items'):
        return value
    return vm.table_from({k: cross(vm, v) for k, v in value.items()})


PRODUCER = """
include('NetworkPresentation')
include('PlayerActionReplies')
local port=SPCPlayerActionReplies.New(42,'DISPLAY','CITY_PRESENTATION')
function sendView(id)
 local c=cities[id]
 local p={ReplyChannel='CITY_PRESENTATION',ReplyEpoch=42,Action='CITY_PRESENTATION_READ',CityID=id,Token='READ'}
 local f={owner=0,cityID=id,token=p.Token,x=c:GetX(),y=c:GetY(),specialization=c.kind,
  active=c.active,potential=c.potential,activeStatus='KNOWN'}
 f.network=SPCNetworkPresentation.Read(shared,0,c,c.kind,c.active)
 assert(port.PublishPresentation(0,p,f))
 return port.Take(0,p.Token).presentation
end
"""

CONSUMER = """
town(1,'华盛顿');town(2,'新奥尔良');town(4,'巴尔的摩');town(5,'波士顿')
function receive(f,published)
 v=f;local s=ExposedMembers.SPC_P0
 local id=f.cityID
 city={GetID=function()return id end,GetOwner=function()return 0 end,
  GetX=function()return f.x end,GetY=function()return f.y end}
 data.City=city;s.CityPresentationView=v
 s.NetworkBridge={epoch=v.network.epoch}
 s.NetworkReception={ready=true,views={['0:'..id]=published}}
 LuaEvents.SPC_PresentationChanged()
end
function click()
 local switch=Controls.NetworkSwitch
 switch:SetCheck(not switch.checked);switch.toggle(switch.checked)
end
function expectAction()
 local list={City=city,ProjectItems={}}
 local observer={Observe=function()end}
 local api=SPCNetworkReceptionUI.New(SPCP0,UI.RequestPlayerOperation,nil,observer)
 api.Items(list);assert(#list.ProjectItems==1)
 local item=list.ProjectItems[1]
 assert(Controls.NetworkSwitch.tip==Locale.Lookup(item.Name)..'[NEWLINE][NEWLINE]'..item.ToolTip)
 return item
end
"""


def pair(lang='zh_Hans_CN', ready=True):
    game, ui = reception(ready), display(lang)
    game.execute(PRODUCER)
    ui.execute(CONSUMER)

    def select(city):
        v = game.eval('sendView')(city)
        ui.globals().receive(cross(ui, v), cross(ui, game.eval('view')(city)))

    return game, ui, select


class NetworkDetails(unittest.TestCase):
    def test_industry_iii_checkbox_label_total_and_sources_in_both_locales(self):
        for lang, label, unit in [('zh_Hans_CN', '正在接收', '宜居度'), ('en_US', 'Receiving', 'Amenities')]:
            with self.subTest(lang=lang):
                game, ui, select = pair(lang, ready=False)
                game.execute("cities[5].active=3;setup();switch(5,1);assert(cost(5)==2)")
                select(5)
                ui.execute("""
local label,total=...
local box=Controls.NetworkSwitch
assert(v.specialization=='INDUSTRY' and v.active==3)
assert(box.SetText==nil and box:GetTextButton().text==label and box.checked and not box.disabled)
assert(Controls.NetworkTotal.text==total and #networkRows.items==3 and #networkNotes.items==1)
for _,row in ipairs(networkRows.items)do
 assert(row.Kind.text and row.Cost.text and #row.lines.items==1)
 assert(row.TitleLine.h==21 and row.Sources.y==8+row.TitleLine.h+4)
 assert(row.Top.h==row.Sources.y+row.Sources.h+8 and row.Top.h==62)
 assert(row.lines.items[1].City.text and row.lines.items[1].Level.text)
end
assert(#sent==0)
""", label, '-2 [ICON_Amenities] ' + unit)

    def test_failed_layout_commits_neither_action_nor_render_signatures(self):
        for resume in ('publication', 'reopen', 'previous'):
            with self.subTest(resume=resume):
                game, ui, select = pair()
                select(4)
                game.execute('switch(4,1)')
                ui.execute("""
previousView=v
previousNetwork=ExposedMembers.SPC_P0.NetworkReception.views['0:4']
completed=scrollUpdates
local layout=parent.CalculateInternalSize
function parent:CalculateInternalSize()error('layout interrupted')end
local ok,why=pcall(receive,...)
parent.CalculateInternalSize=layout
assert(not ok and why:find('layout interrupted',1,true))
assert(scrollUpdates==completed and #networkRows.items==3)
assert(Controls.NetworkSwitch.disabled)
Controls.NetworkSwitch.toggle(false)
assert(#sent==0)
""", cross(ui, game.eval('sendView(4)')), cross(ui, game.eval('view(4)')))
                if resume == 'publication':
                    select(4)
                elif resume == 'reopen':
                    ui.execute('ViewPanelBreakdown(data)')
                else:
                    ui.execute('receive(previousView,previousNetwork)')
                ui.execute("""
local enabled=...
local box=Controls.NetworkSwitch
assert(scrollUpdates==completed+1 and box.checked==enabled and not box.disabled)
assert(#networkRows.items==(enabled and 3 or 1))
assert(box:GetTextButton().text==(enabled and '正在接收' or '已暂停接收'))
local n=nativeRenders
LuaEvents.SPC_PresentationChanged()
assert(nativeRenders==n and scrollUpdates==completed+1 and #sent==0)
click()
assert(#sent==1 and sent[1].p.Enabled==(enabled and 0 or 1))
""", resume != 'previous')

    def test_newer_selection_during_overview_delivery_keeps_its_signature(self):
        game, ui, select = pair()
        select(4)
        game.execute('switch(4,1)')
        ui.execute("""
local nextCity,network=...
local event=LuaEvents.SPC_InstitutionOverview
local draw=event.f
event.f=function(data,view)
 event.f=draw
 draw(data,view)
 receive(nextCity,network)
end
""", cross(ui, game.eval('sendView(5)')), cross(ui, game.eval('view(5)')))
        select(4)
        ui.execute('assert(v.cityID==5 and not Controls.NetworkSwitch.checked);renders=nativeRenders')
        select(5)
        ui.execute('assert(nativeRenders==renders);click();assert(#sent==1 and sent[1].p.CityID==5)')

    def test_action_confirmed_only_and_project_parity_in_both_locales(self):
        for lang in ('zh_Hans_CN', 'en_US'):
            with self.subTest(lang=lang):
                game, ui, select = pair(lang)
                select(4)
                ui.execute("""
local item=expectAction();assert(item.Name=='LOC_SPC_NETWORK_ENABLE')
assert(item.ToolTip:find('-2 [ICON_Amenities]',1,true))
assert(not item.ToolTip:find('LOC_SPC_') and not item.ToolTip:find('{'))
assert(#networkRows.items==1 and #networkNotes.items==1)
assert(networkNotes.items[1].Body.text:find('新奥尔良',1,true))
assert(not Controls.NetworkSwitch.checked and not Controls.NetworkSwitch.disabled)
assert(Controls.NetworkTotal.text:find('0 [ICON_Amenities]',1,true))
click();assert(#sent==1 and sent[1].op==91 and sent[1].pid==0)
local req=sent[1].p
assert(req.OnStart=='SPC_SetNetworkReception' and req.CityID==4 and req.Enabled==1)
assert(req.Token==item.Token and req.Epoch==item.Epoch and req.Revision==item.Revision and req.Turn==item.Turn)
assert(not Controls.NetworkSwitch.checked and #networkRows.items==1)
""")
                game.execute("""
GameEvents.SPC_SetNetworkReception.Fire(0,...);drain()
assert(cost(4)==2 and view(4).enabled and not current(4,'CULTURE'))
""", cross(game, ui.eval('sent[1].p')))
                # Gameplay has already published, while the last panel is still on screen.
                ui.execute("""
ExposedMembers.SPC_P0.NetworkReception.views['0:4']=...
click();assert(#sent==1 and not Controls.NetworkSwitch.checked)
""", cross(ui, game.eval('view(4)')))
                select(4)
                ui.execute("""
local item=expectAction();assert(item.Name=='LOC_SPC_NETWORK_DISABLE')
assert(item.ToolTip:find('+2 [ICON_Amenities]',1,true) and not item.ToolTip:find('-2',1,true))
assert(Controls.NetworkSwitch.checked and Controls.NetworkTotal.text:find('-2 [ICON_Amenities]',1,true))
assert(#networkRows.items==3)
for i,r in ipairs(networkRows.items)do
 assert(r.Cost.text==(i==3 and '0 [ICON_Amenities]' or '-1 [ICON_Amenities]'))
 assert(#r.lines.items==1 and not r.Top.tip:find('LOC_SPC_') and not r.Top.tip:find('{'))
end
click();assert(#sent==2 and sent[2].p.Enabled==0 and Controls.NetworkSwitch.checked)
""")
                game.execute("GameEvents.SPC_SetNetworkReception.Fire(0,...);drain();assert(cost(4)==0)",
                             cross(game, ui.eval('sent[2].p')))
                select(4)
                ui.execute("""
assert(not Controls.NetworkSwitch.checked and #networkRows.items==1)
assert(networkRows.items[1].Cost.text=='0 [ICON_Amenities]')
assert(#networkNotes.items==1 and #sent==2)
""")

    def test_unassigned_city_empty_hub_free_origins_and_contribution(self):
        game, ui, select = pair()
        select(3)
        ui.execute("""
assert(Controls.InstitutionHeaderGrid.hidden and #rows.items==0 and not Controls.NetworkSection.hidden)
assert(#networkRows.items==0 and networkNotes.items[1].Empty.text=='当前未接收专业网络')
assert(Controls.NetworkSwitch:GetTextButton().text=='已暂停接收' and Controls.NetworkTotal.text=='0 [ICON_Amenities] 宜居度')
assert(#rendered.BuildingsAndDistricts[1].Buildings==2)
""")
        select(2)
        ui.execute("""
assert(not Controls.InstitutionHeaderGrid.hidden and #networkRows.items==3)
assert(networkNotes.items[1].Body.text=='可供接收的网络：3类')
for _,r in ipairs(networkRows.items)do assert(r.Cost.text=='0 [ICON_Amenities]')end
""")
        game.execute("send('',0);drain()")
        select(3)
        ui.execute("""
local action=expectAction()
assert(action.ToolTip:find('当前没有可新增的网络') and action.ToolTip:find('0 [ICON_Amenities]',1,true))
assert(networkNotes.items[1].Empty.text=='暂无通往己方贸易中心的贸易路线')
""")
        game.execute("switch(3,1)")
        select(3)
        ui.execute("""
assert(Controls.NetworkSwitch:GetTextButton().text=='接收已开启' and Controls.NetworkSwitch.checked)
assert(expectAction().ToolTip:find('当前没有额外接收的网络'))
""")
        select(1)
        ui.execute("""
assert(#networkNotes.items==1 and networkNotes.items[1].Heading.text=='贸易中心')
assert(networkRows.items[1].lines.items[1].City.text=='本城')
""")
        select(2)
        ui.execute("""
assert(networkNotes.items[2].Body.text=='可供接收的网络：0类')
assert(networkNotes.items[2].Top.tip:find('暂时没有'))
""")

    def test_outbound_contribution_deduplicates_hubs_and_excludes_incoming_routes(self):
        game, ui, select = pair()
        game.execute("send('0,4,0,1,10;0,4,0,2,11;0,4,0,2,12;0,2,0,3,13',4);drain()")
        select(4)
        ui.execute("""
assert(#networkNotes.items==1 and networkNotes.items[1].Heading.text=='本城贡献')
assert(networkNotes.items[1].Body.text=='向华盛顿、新奥尔良提供文化网络')
assert(Controls.NetworkSwitch:GetTextButton().text=='已暂停接收')
""")
        select(3)
        ui.execute("""
assert(networkNotes.items[1].Empty.text=='暂无通往己方贸易中心的贸易路线')
assert(#networkRows.items==0 and #sent==0)
""")

    def test_unchanged_cost_does_not_hide_source_level_or_offer_changes(self):
        game, ui, select = pair()
        select(2)
        ui.execute("""
assert(networkRows.items[1].lines.items[1].Level.text=='等级 III')
local b=v.network
local n=resets
b.rows[1].members[1].active=2;LuaEvents.SPC_PresentationChanged()
assert(resets==n+1 and networkRows.items[1].lines.items[1].Level.text=='等级 II')
b.preview={'CULTURE'};b.revision=b.revision+1;LuaEvents.SPC_PresentationChanged()
assert(resets==n+2 and Controls.NetworkSwitch.tip:find('将接收文化网络',1,true))
for i=1,30 do LuaEvents.SPC_PresentationChanged()end
assert(resets==n+2 and #sent==0)
""")
        game.execute("cities[1].active=1;net.Refresh(0);drain()")
        select(2)
        ui.execute("""
assert(networkRows.items[1].lines.items[1].Level.text=='等级 I')
assert(Controls.NetworkTotal.text=='0 [ICON_Amenities] 宜居度')
assert(Controls.NetworkSwitch.tip:find('当前没有可新增的网络'))
""")

    def test_multiple_sources_one_charge_wrapping_and_free_transition(self):
        game, ui, select = pair(ready=False)
        game.execute("""
cities[4].kind='RESEARCH';cities[4].active=4
send('0,1,0,2,10;0,4,0,2,11;0,1,0,2,12',3);fire('LoadScreenClose');switch(1,1)
""")
        ui.execute("""
long='圣弗朗西斯科－德阿西斯';town(4,long);measured[long]=47
measured['科研网络']=35;measured['向新奥尔良提供科研网络']=41
""")
        select(1)
        ui.execute("""
local r=networkRows.items[1];local a=r.lines.items
assert(#networkRows.items==1 and #a==2 and #networkNotes.items==2)
assert(a[1].City.text=='本城' and a[1].Level.text=='等级 III')
assert(a[2].City.text==long and a[2].Level.text=='等级 IV' and a[2].Top.h==47)
assert(r.TitleLine.h==35 and r.Sources.y==8+35+4)
assert(r.Top.h==r.Sources.y+21+47+4+8 and r.Cost.text=='-1 [ICON_Amenities]')
assert(networkNotes.items[2].Top.h==8+41+8)
measured['科研网络']=nil
assert(Controls.NetworkTotal.text=='-1 [ICON_Amenities] 宜居度' and Controls.NetworkSwitch:GetTextButton().text=='正在接收')
assert(networkNotes.items[2].Body.text=='向新奥尔良提供科研网络')
assert(expectAction().ToolTip:find('+1 [ICON_Amenities]',1,true))
""")
        game.execute("send('0,1,0,2,10;0,4,0,2,11;0,4,0,1,12',3);drain()")
        select(1)
        ui.execute("""
local r=networkRows.items[1]
assert(#r.lines.items==2 and r.Cost.text=='0 [ICON_Amenities]')
assert(Controls.NetworkSwitch:GetTextButton().text=='接收已开启' and #sent==0)
""")
        game.execute("cities[4].active=0;net.Refresh(0);drain()")
        select(1)
        ui.execute("""
local r=networkRows.items[1];assert(#r.lines.items==1 and r.Top.h==r.Sources.y+21+8)
assert(r.TitleLine.h==21 and r.Sources.y==33 and r.Top.h==62)
assert(r.lines.items[1].City.text=='本城')
""")

    def test_pending_snapshot_retains_cost_then_drops_only_the_lost_type(self):
        game, ui, select = pair()
        game.execute("switch(3,1);fire('TradeRouteActivityChanged',0);drain()")
        select(3)
        ui.execute("""
assert(Controls.NetworkTotal.text=='-3 [ICON_Amenities] 宜居度' and #networkRows.items==3)
local tip=expectAction().ToolTip
assert(tip:find('暂时无法预估效果和宜居度变化') and not tip:find('+3',1,true))
assert(networkNotes.items[1].Heading.text=='贸易路线更新中')
assert(networkNotes.items[1].Body.text=='显示上次确认的效果和宜居度消耗')
""")
        game.execute("send('0,3,0,1,14;0,4,0,1,16',2);drain()")
        select(3)
        ui.execute("""
assert(#networkRows.items==2 and #networkNotes.items==0)
assert(Controls.NetworkTotal.text=='-2 [ICON_Amenities] 宜居度')
assert(networkRows.items[1].Kind.text=='科研网络' and networkRows.items[2].Kind.text=='文化网络')
""")

    def test_pending_chair_trace_stays_with_owner_across_selection_and_reconfirmation(self):
        game, ui, select = pair()
        # Replay a pending proof with a synthetic stack on the real chair assertion.
        # The native budget rejection alone does not identify the oversized field.
        game.execute("""
switch(5,1);switch(1,1)
fire('TradeRouteActivityChanged',0);drain()
local b=net.Input(0)
assert(b.effectAvailability=='PENDING' and b.validity=='VERIFIED')
local base=assert
assert=function(v,message,...)
 if not v and message=='CHAIR_NETWORK_PENDING' then error(debug.traceback(message,2),0)end
 return base(v,message,...)
end
fc.Emit({owner=0,kinds={'NETWORK'},cause='NETWORK_PROOF_PUBLISHED',revision=net.ProofRevision(0),
 evidence={epoch=net.epoch,inputVersion=b.inputVersion,validity=b.validity,availability=b.availability,
 effectAvailability=b.effectAvailability,revalidation=b.revalidation}})
drain();assert=base
original={}
for _,id in ipairs({1,5})do
 local msg=shared.ResearchChair.Summary(0,id).error
 assert(#msg>512 and msg:find('stack traceback',1,true));original[id]=msg
end
""")
        for city in (1, 5):
            select(city)
            ui.execute("""
local b=v.network
assert(b.pending and b.cost==2 and b.enabled and b.rows[1].error=='CHAIR_NETWORK_PENDING')
assert(Controls.NetworkTotal.text=='-2 [ICON_Amenities] 宜居度' and #sent==0)
local note=networkNotes.items[#networkNotes.items]
assert(note.Heading.text=='贸易路线更新中' and note.Body.text=='显示上次确认的效果和宜居度消耗')
""")
        game.execute("""
for id,reason in pairs(original)do
 assert(shared.ResearchChair.Summary(0,id).error==reason and cost(id)==2)
end
send(all,4);drain()
""")
        for city in (1, 5):
            select(city)
            ui.execute("assert(not v.network.pending and not v.network.rows[1].error and v.network.cost==2 and #sent==0)")

    def test_network_codes_preserve_the_caught_cause_without_forwarding_a_stack(self):
        game, ui, select = pair()
        game.execute(r"""
local stack='\nstack traceback:\n'..string.rep('frame ',120)
shared.CultureNetwork.Summary=function()error('CN_BROKEN'..stack)end
shared.StandardizationEffects.Summary=function()error('native read failed'..stack)end
shared.ResearchChair.Summary=function()return {error='CHAIR_'..string.rep('X',600)}end
function recorded(label,fragment)
 for _,e in ipairs(shared.ErrorLog.entries)do
  if e.label==label and e.text:find(fragment,1,true)then return true end
 end
end
""")
        select(2)
        ui.execute("""
local rows=v.network.rows
assert(rows[1].error=='NETWORK_READ_FAILED' and rows[2].error=='NETWORK_READ_FAILED')
assert(rows[3].error=='CN_BROKEN' and rows[3].pending and not rows[4].pending)
assert(not v.network.pending and #sent==0)
""")
        game.execute(r"""
assert(recorded('NetworkRead:CultureNetwork:0:2','CN_BROKEN stack traceback'))
assert(recorded('NetworkRead:StandardizationEffects:0:2','native read failed stack traceback'))
shared.NetworkBridge.CitySummary=function()error('NETWORK_REFRESH_PENDING\r\n'..string.rep('trace ',120))end
""")
        select(2)
        ui.execute("assert(v.network.pending and v.network.error=='NETWORK_REFRESH_PENDING' and #sent==0)")
        game.execute("assert(recorded('NetworkRead:NetworkBridge:0:2','NETWORK_REFRESH_PENDING trace'))")

    def test_exchange_reason_does_not_replace_a_confirmed_source_result(self):
        game, ui, select = pair(ready=False)
        game.execute(r"""
cities[1].active=4;setup()
exchange={points=27,error='EXCHANGE_SOURCE_PENDING\n'..string.rep('trace ',120)}
shared.ResearchExchange={Summary=function(pid,id)assert(pid==0 and id==1);return exchange end}
""")
        select(1)
        ui.execute("""
local r=v.network.rows[1]
assert(r.source and r.points==27 and r.error=='EXCHANGE_SOURCE_PENDING')
assert(not v.network.pending and not r.pending and #sent==0)
""")
        game.execute("assert(#exchange.error>512)")

    def test_whole_section_failure_keeps_city_facts_and_production_diagnostic(self):
        from test_refactor_s9c6a import Producer
        Producer().setup().execute("""
SPCNetworkPresentation={Read=function()error('section read failed '..string.rep('x',700))end}
runRequest(0,pp())
local v=d.Presentations.Take(0,'REQUEST').presentation
assert(v.potential==4 and v.active==4 and v.institutionSummary.known and not v.error)
local b=v.network
assert(b.error=='NETWORK_PRESENTATION_FAILED' and #b.rows==0 and b.cost==nil and b.enabled==nil)
assert(shared.CityPresentationView.network.error==b.error and reads.find==1 and reads.facts==1 and reads.summary==1)
local e=shared.ErrorLog.entries[1]
assert(e.label=='NetworkPresentation:0:3' and e.text:find('section read failed',1,true))
""")

    def test_no_action_or_zero_quote_without_confirmation(self):
        game, ui, select = pair()
        select(3)
        ui.execute("""
local s=ExposedMembers.SPC_P0
s.CityPresentationView={owner=0,cityID=3,x=3,y=10,error='PRESENTATION_UNAVAILABLE'}
LuaEvents.SPC_PresentationChanged()
assert(Controls.NetworkSwitch.disabled and networkNotes.items[1].Heading.text=='效果待确认')
click();assert(#sent==0)
v.network={rows={},error='NOT_AVAILABLE'};s.CityPresentationView=v
LuaEvents.SPC_PresentationChanged()
assert(Controls.NetworkSwitch.disabled and Controls.NetworkSwitch:GetTextButton().text=='待确认')
assert(Controls.NetworkTotal.text=='— [ICON_Amenities] 宜居度')
assert(networkNotes.items[1].Body.text=='效果和宜居度消耗待确认')
assert(not Controls.NetworkSection.hidden)
""")

    def test_stale_actions_selection_epoch_and_teardown(self):
        _, ui, select = pair()
        select(4)
        ui.execute("""
local s=ExposedMembers.SPC_P0
turn=turn+1;click();turn=turn-1
s.NetworkBridge.epoch=s.NetworkBridge.epoch+1;click();s.NetworkBridge.epoch=s.NetworkBridge.epoch-1
local c=city;city=nil;click()
city={GetOwner=function()return 1 end};click();city=c
local get=city.GetX;city.GetX=function()return 123 end;click();city.GetX=get
local a=s.NetworkReception.views['0:4']
local t=a.token;a.token='REPLACED';click();a.token=t
assert(#sent==0)
LuaEvents.SPC_InstitutionOverview(data,nil);click()
assert(Controls.InstitutionContainer.hidden and #sent==0)
LuaEvents.SPC_InstitutionOverview(data,v)
shutdown();click();assert(#sent==0 and #networkRows.items==0 and #networkNotes.items==0)
""")

    def test_owner_network_revision_refreshes_selection_on_existing_boundaries(self):
        ui = presentation("ExposedMembers.SPC_P0.NetworkBridge={epoch=3,proofRevisions={[0]=6}}")
        ui.execute("""
local d=ExposedMembers.SPC_P0.NetworkBridge
local n=#requests
d.proofRevisions[1]=1
for i=1,100 do Events.GameCoreEventPublishComplete()end
assert(#requests==n)
d.proofRevisions[0]=7;Events.GameCoreEventPlaybackComplete()
assert(#requests==n+1 and requests[#requests].CityID==4)
Events.GameCoreEventPublishComplete();assert(#requests==n+1)
d.epoch=4;Events.GameCoreEventPublishComplete();assert(#requests==n+2)
assert(ExposedMembers.SPC_RuntimeUIRevision==0)
""")

    def test_selected_packet_detaches_sources_and_limits_new_arrays(self):
        channel().execute("""
local s=value();local b={enabled=false,cost=0,token='TENURE',turn=4,revision=7,epoch=3,
 preview={'RESEARCH'},charged={},destinations={1,2},hasRoute=true,contribution='RESEARCH',
 rows={{kind='RESEARCH',members={{city=3,active=3,raw={}}}}}}
s.network=b;assert(d.PublishPresentation(0,packet(),s))
b.preview[1]='CULTURE';b.destinations[1]=98;b.rows[1].members[1].active=4
local a=d.Take(0,'REQUEST').presentation.network
assert(a.preview[1]=='RESEARCH' and a.destinations[1]==1 and a.rows[1].members[1].active==3)
assert(a.rows[1].members[1].raw==nil and a.epoch==3 and a.turn==4 and a.token=='TENURE')
local function check(t,k,n,x)
 local old=t[k];t[k]={}
 for i=1,n do t[k][i]=x end
 assert(d.PublishPresentation(0,packet(),s));assert(d.Take(0,'REQUEST'))
 t[k][n+1]=x
 local ok,why=d.PublishPresentation(0,packet(),s)
 assert(not ok and why=='PRESENTATION_TEXT_BUDGET' and not d.Has(0,'REQUEST'))
 t[k]=old
end
check(b,'charged',3,'RESEARCH');check(b,'preview',3,'RESEARCH')
check(b,'destinations',64,1);check(b.rows[1],'members',64,{city=3,active=2})
for _,t in ipairs({b,b.rows[1]})do
 t.error=string.rep('x',512)
 assert(d.PublishPresentation(0,packet(),s));assert(d.Take(0,'REQUEST'))
 t.error=t.error..'x'
 local ok,why=d.PublishPresentation(0,packet(),s)
 assert(not ok and why=='PRESENTATION_TEXT_BUDGET' and not d.Has(0,'REQUEST'))
 t.error=nil
end
""")


class NativeLayout(unittest.TestCase):
    def test_dedicated_wrapped_controls_do_not_inherit_the_short_state_column(self):
        root = ElementTree.parse(MOD / 'UI/Institutions.xml').getroot()
        section = root.find(".//Stack[@ID='NetworkSection']")
        self.assertIsNotNone(section.find(".//CheckBox[@ID='NetworkSwitch']"))
        self.assertEqual(section.find(".//Label[@ID='NetworkTotal']").get('Anchor'), 'R,C')
        for row in ('NetworkKindInstance', 'NetworkSourceInstance', 'NetworkNoteInstance'):
            controls = root.find(f"./Instance[@Name='{row}']")
            self.assertFalse(any('TruncateWidth' in el.attrib for el in controls.iter()))
        for label in ('Kind', 'City', 'Body', 'Empty'):
            self.assertTrue(root.find(f".//Label[@ID='{label}']").get('WrapWidth'))
        self.assertGreaterEqual(int(section.get('StackPadding')), 4)
        header = section.find(".//Label[@ID='NetworkHeader']")
        self.assertEqual((header.get('Anchor'), header.get('Offset')), ('C,C', '0,4'))
        title = root.find(".//Container[@ID='TitleLine']")
        self.assertEqual(title.get('Offset'), '0,8')
        for name, anchor in [('Kind', 'L,C'), ('Cost', 'R,C'), ('City', 'L,C'), ('Level', 'R,C'),
                             ('Heading', 'L,C'), ('Body', 'R,C'), ('Empty', 'C,C')]:
            parent = title if name in ('Kind', 'Cost') else root
            self.assertEqual(parent.find(f".//Label[@ID='{name}']").get('Anchor'), anchor)
