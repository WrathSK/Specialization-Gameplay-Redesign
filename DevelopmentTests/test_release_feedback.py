"""Release feedback on actual reply channels and in-game text, without P0 or UnitSites."""
import unittest
from xml.etree import ElementTree as ET

from test_network_hold_overdue import M, runtime, stuck_city, texts
from test_refactor_s6h import ui
from test_refactor_s9c3 import real_panel


class Feedback(unittest.TestCase):
    def test_native_notification_contains_its_own_evidence_in_both_languages(self):
        for language, detail, route in (
                ('zh_Hans_CN', 'C4（自第1回合起，城市信息待确认，暂用上次结果）', '整个专业网络（自第1回合起，贸易路线待确认）'),
                ('en_US', 'C4 (since turn 1) — City status unavailable, showing the last result',
                 'Entire specialization network (since turn 1) — Trade Routes unconfirmed')):
            with self.subTest(language=language):
                l = runtime(observer=None, language=language)
                stuck_city(l)
                l.execute("turnTo(2);assert(#notes==0);turnTo(3);turnTo(4);assert(#notes==1)")
                self.assertIn(detail, l.eval("notes[1].summary"))
                self.assertIn(detail, l.eval("net.OverdueText(0)"))
                self.assertNotRegex(l.eval("notes[1].summary"), r"LOC_SPC|网络概况|overview|P0")
                l = runtime(False, observer=None, language=language)
                l.execute("fire('LoadScreenClose');turnTo(1);turnTo(2);assert(#notes==0);turnTo(3)")
                self.assertIn(route, l.eval("notes[1].summary"))

    def test_uncertain_debit_stays_visible_after_the_unit_is_gone(self):
        v = real_panel()
        v.execute("""
          Controls.PrepareButton.click();publishPanel()
          local q=c:GetBuildQueue()
          q.AddProgress=function(_,n)q.adds[#q.adds+1]=n;error('NATIVE_UNKNOWN')end
          Controls.ConfirmButton.click();publishPanel()
          assert(C.units[20001]==nil and #q.adds==1 and shared.PlayerActionReplies.Count()==0)
          assert(Controls.ActionGroup.hide and not Controls.ActionWarning.hide)
          assert(Controls.ActionWarningText.text=='LOC_SPC_UNIT_ACTION_UNCONFIRMED')
          assert(ExposedMembers.SPC_UnitPanelStatus:find('HELD:',1,true))
          local found=false
          for _,entry in ipairs(shared.ErrorLog.entries)do
           if entry.label=='UnitAction:UNIT_ACTION_CONFIRM' then
            assert(entry.text:find('NATIVE_UNKNOWN',1,true) and #entry.text<=400 and entry.count==1)
            found=true
           end
          end
          assert(found)
          local n=#requests
          for i=1,1000 do publishPanel()end
          assert(not Controls.ActionWarning.hide and #requests==n and #q.adds==1)
          Controls.ActionWarningClose.click()
          assert(Controls.ActionWarning.hide and #requests==n and actionCount('UNIT_ACTION_CONFIRM')==1)
        """)

    def test_rejected_prepare_has_a_stable_reason_and_no_raw_lua_path(self):
        v = real_panel()
        v.execute("""
          shared.CrewProjects.UseTarget=function()error('CREW_WONDER_REQUIRED')end
          Controls.PrepareButton.click();publishPanel()
          assert(not Controls.ActionWarning.hide)
          assert(Controls.ActionWarningText.text=='LOC_SPC_UNIT_ACTION_CREW_WONDER_REQUIRED')
          assert(ExposedMembers.SPC_UnitPanelStatus:find('CREW_WONDER_REQUIRED',1,true))
          assert(shared.PlayerActionReplies.Count()==0 and C.units[20001]~=nil)
          assert(actionCount('UNIT_ACTION_CONFIRM')==0 and #c:GetBuildQueue().adds==0)
        """)

    def test_timeout_warns_once_without_polling_or_replaying(self):
        for lang, no_repeat in [('en_US','Do not repeat the action'),('zh_Hans_CN','切勿重复操作')]:
            c = ui(translations=texts()[lang])
            c.execute("""
              autoReply=false;Controls.PrepareButton.click()
              local n=#requests;resetCounts()
              tick(10);assert(Controls.ActionWarning.hide~=false)
              tick(.1);assert(not Controls.ActionWarning.hide)
              assert(counts.getters==0 and counts.selected==0 and #requests==n and counts.layout==0)
              local lookups=counts.locale
              for i=1,1000 do tick(.1)end
              assert(lookups==counts.locale and counts.getters==0 and #requests==n)
              deliver()
              assert(actionCount('UNIT_ACTION_PREPARE')==1 and actionCount('UNIT_ACTION_CONFIRM')==0)
              assert(not Controls.ActionWarning.hide)
              Events.LocalPlayerChanged.Fire();assert(Controls.ActionWarning.hide)
            """)
            self.assertIn(no_repeat, c.eval("Controls.ActionWarningText.text"))
            self.assertEqual(c.eval("Controls.ActionWarningText.text"), texts()[lang]['LOC_SPC_UNIT_ACTION_TIMEOUT'])

    def test_dispatch_error_invalid_receipt_and_channel_unavailable_are_distinct(self):
        for mode in ('send', 'receipt', 'missing'):
            c = ui()
            c.globals().modeName = mode
            c.execute("""
              local d=ExposedMembers.SPC_P0.PlayerActionReplies
              if modeName=='send'then dispatchFailure=true
              elseif modeName=='receipt'then
               local take=d.Take;d.Take=function(...)local r=take(...);r.unitID=99;return r end
              else ExposedMembers.SPC_P0.PlayerActionReplies=nil end
              Controls.PrepareButton.click();publish()
              assert(not Controls.ActionWarning.hide)
              assert(Controls.ActionWarningText.text=='LOC_SPC_UNIT_ACTION_'..
                 (modeName=='missing' and 'NOT_SENT' or 'UNCONFIRMED'))
              local n=actionCount('UNIT_ACTION_PREPARE')
              assert(n==(modeName=='missing' and 0 or 1))
              idle(1000);assert(actionCount('UNIT_ACTION_PREPARE')==n and actionCount('UNIT_ACTION_CONFIRM')==0)
              shutdown();assert(Controls.ActionWarning.hide)
            """)
        panel = ET.parse(M/'UI/UnitPanelActions.xml')
        self.assertIsNotNone(panel.find("./Container[@ID='ActionWarning'][@Hidden='1']"))
        self.assertIsNotNone(panel.find(".//GridButton[@ID='ActionWarningClose']"))
        for values in texts().values():
            for key in ('NAME_CONFIRMING', 'NORMAL_PREFLIGHT_UNKNOWN', 'NORMAL_FAILURE_CREATION',
                        'NORMAL_FAILURE_TARGET', 'NORMAL_FAILURE_NATIVE', 'NORMAL_FAILURE_UNKNOWN',
                        'ACTIVITY_BLOCKED', 'NAME_NOT_STARTED', 'NAME_STOPPED', 'TRAINING_ERROR'):
                self.assertNotRegex(values['LOC_SPC_EXPEDITION_SPY_'+key], 'P0|[Vv]erification report|验证报告')
