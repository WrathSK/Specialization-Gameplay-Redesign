"""Production entry boundaries. Native controls and unit creation/debit are local doubles."""
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
import xml.etree.ElementTree as ET

from lupa.lua51 import LuaRuntime

import test_expedition_gate as native
import test_expedition_spy_gate as spy
import test_expedition_training as training
import test_store_write_boundaries as store

MOD = Path(__file__).resolve().parents[1] / 'Mod'


def team_window():
    with (patch.object(native, 'LuaRuntime', LuaRuntime),
          patch.object(native, 'source', side_effect=AssertionError('retired Gate')),
          patch.object(training, 'gate', lambda: spy.gate(ui=True, window=True))):
        return training.fixture()


def investment():
    with (patch.object(store, 'LuaRuntime', LuaRuntime),
          patch.object(store, 'instrument_store', lambda source: source)):
        vm = store.fixture()
    vm.execute("""
      city,other=T.two()
      addunit(912,city)
      u=Players[0]:GetUnits():FindID(912)
      u.GetID=function()return 912 end
      cx,cy=city:GetX(),city:GetY()
      dx=cx+1
      local d=CityManager.GetDistrictAt(dx,cy)
      assert(d:GetCity()==city and T.control(city).first.districtID==d:GetID())
      d.GetX=function()return dx end;d.GetY=function()return cy end
      u.GetX=function()return ux end;u.GetY=function()return cy end
      ux=cx
      local info=P.Info
      P.Info=function(kind,key)if kind=='Units'then return GameInfo.Units[key]end;return info(kind,key)end
      P.Scalar=tostring
      Map={GetPlot=function(x,y)return {GetIndex=function()return x+100*y end}end}
      shared.UnitTargets={ReadAtSite=function()return {plots={{plot=dx+100*cy,cityID=city:GetID()}}}end}
      shared.Events={}
      include('SafeCallbacks');include('UnitActions');SPCUnitActions.Start(P,shared)
    """)
    gameplay = (MOD/'Gameplay.lua').read_text()
    vm.execute(gameplay[gameplay.index('local function stage(value)'):gameplay.index('-- Completion status is reported')])
    vm.execute("""
      function ask(action,token,plan)
       GameEvents.SPC_P0_Request.Fire(0,{Action=action,CityID=city:GetID(),UnitID=912,Token=token,PlanToken=plan})
       assert(shared.RequestDepth==0 and shared.FailureAt==nil,tostring(shared.Stage))
      end
    """)
    return vm


class ReleaseActions(TestCase):
    def test_empty_expedition_request_cannot_spawn_a_team(self):
        vm = team_window()
        vm.execute("""
          local count=storeWrites
          local v=rawreq('CREATE','retired')
          assert(v.error=='BAD_ACTION' and initCalls==0 and storeWrites==count)
          assert(shared.ExpeditionGate.Training.Available(2))
          reserve();queueCount=0;assert(train('CANCEL','cancel').confirmed)
          assert(shared.ExpeditionGate.Training.Available(2) and not marker)
        """)

    def test_trained_team_survives_the_retired_request_and_dispatches_once(self):
        for order in ('born();complete()', 'complete();born()'):
            with self.subTest(order=order):
                vm = team_window()
                vm.execute('reserve();' + order + """;pulse();confirmName('name',50)
                  local v=state();assert(v.phase=='CREATED' and v.trainingToken=='r')
                  local writes=storeWrites
                  local r=rawreq('END','retired',50)
                  assert(r.error=='BAD_ACTION' and destroys==0 and units[50] and initCalls==0)
                  assert(state().teamKey==v.teamKey and state().phase=='CREATED' and storeWrites==writes)
                  selectedID=50;UI.GetHeadSelectedUnit=function()return units[selectedID]end
                  gateOpen('TRAVEL',50)
                  local row=instanceManagers.SPCExpeditionDestination.instances[1]
                  row.DestinationButton.click()
                  assert(not Controls.NormalPanel.hidden and Controls.DiagnosticPanel.hidden)
                  assert(lastPacket.Action=='READ' and nativeCalls==0)
                  Controls.NormalConfirmButton.click();publish()
                  assert(lastPacket.Action=='DISPATCH' and state().phase=='TRAVELLING')
                  assert(destroys==0 and nativeCalls==1 and initCalls==0)
                """)

    def test_developer_window_is_read_only(self):
        vm = team_window()
        vm.execute("""
          reserve();born();complete();pulse();confirmName('name',50)
          local writes=storeWrites
          gateOpen()
          assert(lastPacket.Action=='READ' and not Controls.DiagnosticPanel.hidden)
          Controls.RefreshButton.click();Controls.TravelButton.click()
          Controls.NormalConfirmButton.click()
          assert(lastPacket.Action=='READ' and state().phase=='CREATED' and storeWrites==writes)
          assert(initCalls==0 and destroys==0 and nativeCalls==0)
        """)
        doc = ET.parse(MOD/'UI/ExpeditionSpyWindow.xml')
        for button in ('CreateButton','ArmButton','TaskButton','EndButton'):
            self.assertIsNone(doc.find(".//*[@ID='%s']" % button))

    def test_center_requests_have_no_authority_even_with_a_valid_plan(self):
        vm = investment()
        vm.execute("""
          local a=shared.InvestmentAction
          ask('INVEST_PREPARE','old')
          assert(not shared.InvestmentPreview and shared.LastToken~='old' and fixtureStats().kills==0)
          assert(a.Prepare(0,city,912,'center'):find('MOVE_SETTLER_TO_IDENTITY_DISTRICT'))
          ux=dx;ask('UNIT_ACTION_PREPARE','new')
          local plan=assert(shared.InvestmentPreview,shared.Snapshot).token
          ask('INVEST_CONFIRM','old-confirm',plan)
          assert(fixtureStats().kills==0 and T.control(city).potential==1 and shared.LastToken=='new')
          ask('UNIT_ACTION_CONFIRM','formal')
          assert(fixtureStats().kills==1 and T.control(city).potential==2 and T.control(other).potential==1)
          local text,r=a.Confirm(0,city,plan)
          assert(text:find('ALREADY_COMMITTED') and r.status=='ALREADY_COMMITTED')
          assert(r.receipt==plan and r.city==city:GetID() and T.control(city).investmentCount==1 and fixtureStats().kills==1)
        """)

    def test_investment_rechecks_district_and_allows_cancellation(self):
        vm = investment()
        vm.execute("""
          local a=shared.InvestmentAction
          ux=dx;assert(a.Prepare(0,city,912,'cancel'):find('PREPARED'))
          local plan=shared.InvestmentPreview.token
          a.CancelPreview(0,912)
          assert(a.Confirm(0,city,plan):find('PREPARE_FIRST') and fixtureStats().kills==0)
          assert(a.Prepare(0,city,912,'again'):find('PREPARED'))
          ux=cx
          assert(a.Confirm(0,city,shared.InvestmentPreview.token):find('MOVE_SETTLER_TO_IDENTITY_DISTRICT'))
          assert(fixtureStats().kills==0 and T.control(city).potential==1 and not T.control(city).investmentPending)
        """)
