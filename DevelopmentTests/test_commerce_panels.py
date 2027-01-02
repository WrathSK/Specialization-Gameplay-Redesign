"""B642. Real owner views, translated sidebar callbacks and simulated native controls."""
import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET

import test_b239_commerce as commercialization
import test_b241_capital as capital
import test_b246_development as development
import test_b252_sidebar as districts
import test_b261_commerce as fields
import test_b262_capital_sidebar as investments
import test_culture_network as network
import test_store_write_boundaries as store
from refactor_harness import TrackedLua51, legacy_source_observation
from test_current_localization import MOD, localized_rows
from test_network_details import cross


class CommercePanels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.strings = localized_rows(ET.parse(MOD / 'SpecializationP0.modinfo'), 'InGameActions')

    def setUp(self):
        self.enterContext(legacy_source_observation())
        for module in (fields, districts, store, network):
            self.enterContext(patch.object(module, 'LuaRuntime', TrackedLua51))

    def localized(self, panel, language='zh_Hans_CN'):
        vm = panel.ui()
        vm.globals().labels = vm.table_from(self.strings[language])
        vm.execute("""
          function Locale.Lookup(tag,...)
            local args={...}
            if not labels[tag] then
              assert(not tag:find('^LOC_SPC_'),tag)
              return tag
            end
            return (labels[tag]:gsub('{(%d+)}',function(n)
              return tostring(assert(args[tonumber(n)],tag..' missing '..n))
            end))
          end
          function resize(w)
            width=w
            Events.SystemUpdateUI.Fire(SystemUpdateUI.ScreenResize)
          end
        """)
        if panel == districts:
            vm.execute('LuaEvents.SPC_DevelopmentOpen(0,9);ack()')
        else:
            vm.execute('notify()')
        return vm

    def test_first_column_no_invented_workers_fields_or_reputation(self):
        game = commercialization.fixture()
        game.execute("""
          assert(toggle(2,'DISTRICT_CAMPUS',true))
          cities[2].potential=4;cities[2].active=2;com.Audit()
          assert(view(2).reason=='COMMERCE_ACTIVE_III_REQUIRED' and #view(2).domains==0)
        """)
        vm = self.localized(fields)
        vm.globals().sample = cross(vm, game.eval('view(2)'))
        vm.execute("""
          rows.items[1].Root.click()
          function deliver(v)
            v.reference=view.reference;v.revision=view.revision
            view=v;ExposedMembers.SPC_P0.Commerce.views['0:9']=v;notify()
          end
          deliver(sample)
          assert(#rows.items==0 and Controls.Reputation.hidden and Controls.Summary.hidden)
          assert(Controls.DetailColumn.hidden and Controls.Confirm.disabled)
          assert(Controls.Levels.text:find('潜力 IV') and Controls.Levels.text:find('已激活 II'))
          assert(not Controls.Notice.hidden and Controls.Notice.text:find('商业 III') and Controls.Notice.text:find('专业管理容量'))
          assert(#sent==0)
        """)
        game.execute("cities[2].active=3;com.Audit();assert(view(2).stage=='READY')")
        vm.globals().sample = cross(vm, game.eval('view(2)'))
        vm.execute("""
          deliver(sample)
          assert(#rows.items==5 and not Controls.Summary.hidden and Controls.Notice.hidden)
          assert(Controls.Levels.text:find('已激活 III'))
          rows.items[1].Root.click()
          assert(Controls.Value.text:find(tostring(view.domains[1].gold)) and not Controls.Confirm.disabled)
          view.stage='HELD';view.appliedRetained=true;view.reason='COMMERCE_QUALIFICATION_UNKNOWN'
          view.canConfigure=false;notify()
          assert(Controls.Levels.hidden and Controls.Status.text:find('正在确认') and Controls.Confirm.disabled)
          Controls.Confirm.click();assert(#sent==0)
        """)

    def test_capital_read_only_after_downgrade_survives_maturity(self):
        game = capital.runtime()
        game.execute("""
          assert(C.confirm(nil,'VENTURE') and moneyCalls==1)
          T.governor(2);cap.Refresh(0,source:GetID())
          local v=C.view()
          assert(v.reason=='CAPITAL_ACTIVE_III_REQUIRED' and v.potential==4 and v.active==2)
          assert(v.contracts.DISTRICT_CAMPUS.won==nil and #v.domains==0)
        """)
        for lang in self.strings:
            with self.subTest(lang=lang):
                vm = self.localized(investments,lang)
                vm.globals().copy = cross(vm, game.eval('C.view()'))
                vm.execute("""
                  capitalView=copy;capBackend.views['0:9']=copy;notify()
                  assert(Controls.Levels.text:find('II') and not Controls.Notice.hidden and Controls.Notice.text:find('III'))
                  assert(#managers.CapitalDomain.items==1 and Controls.Balance.hidden)
                  local n=#sent
                  managers.CapitalDomain.items[1].Root.click()
                  assert(Controls.ModeColumn.hidden and not Controls.DetailColumn.hidden and Controls.Footer.hidden)
                  assert(Controls.QuoteCard.hidden and Controls.BasisCard.hidden and Controls.ReturnsCard.hidden)
                  assert(Controls.Current.text:find('CITY_102') and Controls.Current.text:find('III'))
                  assert(Controls.Confirm.hidden and Controls.Confirm.disabled and Controls.Refresh.hidden)
                  assert(Controls.DetailColumn.x==Controls.DomainColumn.width+1 and #sent==n)
                  Controls.Confirm.click();Controls.More.click()
                  assert(Controls.MoreText.text:find('250.03125',1,true) and #sent==n)
                  resize(360);assert(Controls.DomainColumn.hidden and not Controls.DetailColumn.hidden)
                  Controls.Back.click();assert(not Controls.DomainColumn.hidden and Controls.DetailColumn.hidden and #sent==n)
                """)
        game.execute("T.turn(10);cap.Refresh(0,source:GetID());assert(C.contract().stage=='SETTLED' and moneyCalls==2)")
        vm.globals().copy = cross(vm, game.eval('C.view()'))
        vm.execute("""
          capitalView=copy;capBackend.views['0:9']=copy;notify()
          managers.CapitalDomain.items[1].Root.click()
          assert(Controls.Current.text:find(labels.LOC_SPC_CAPITAL_STAGE_SETTLED,1,true) and #sent==1)
          assert(Controls.Current.text:find(labels.LOC_SPC_CAPITAL_RESULT_SUCCESS,1,true))
        """)

    def test_signed_domain_opens_locked_terms_without_requesting_another_quote(self):
        game = capital.runtime()
        game.execute("""
          assert(C.confirm(nil,'VENTURE'));cap.Refresh(0,source:GetID())
          local row=C.view().domains[1]
          assert(not row.canSign and row.quote.principal==187.5234375 and row.reason=='CAPITAL_DOMAIN_OCCUPIED')
        """)
        vm = self.localized(investments)
        vm.globals().copy = cross(vm,game.eval('C.view()'))
        vm.execute("""
          capitalView=copy;capBackend.views['0:9']=copy;notify()
          managers.CapitalDomain.items[1].Root.click()
          assert(Controls.ModeColumn.hidden and Controls.QuoteCard.hidden and not Controls.CurrentCard.hidden)
          Controls.More.click()
          assert(Controls.MoreText.text:find('250.03125',1,true) and not Controls.MoreText.text:find('187.52',1,true))
          assert(Controls.Confirm.hidden and Controls.Confirm.disabled and #sent==1)
          Controls.Confirm.click();assert(#sent==1)
          pick(2,1)
          assert(#sent==2 and sent[2].Action=='CAPITAL_REFRESH' and not Controls.QuoteCard.hidden)
          assert(not Controls.Confirm.hidden and not Controls.Confirm.disabled)
        """)

    def test_development_level_and_contract_without_unread_slots(self):
        game = development.runtime()
        game.execute("""
          assert(sign() and active())
          T.governor(3);open();assert(view().reason=='DEVELOPMENT_ACTIVE_IV_REQUIRED')
          assert(view().workers==nil and view().active==3 and not view().canSign and active())
        """)
        vm = self.localized(districts)
        vm.globals().copy = cross(vm,game.eval('view()'))
        vm.execute("""
          copy.options=developmentView.options
          developmentView=copy;backend.views['0:9']=copy;notify()
          assert(Controls.Levels.text:find('已激活 III') and not Controls.EmptyCities.hidden)
          assert(Controls.EmptyCities.text:find('商业 IV') and Controls.EmptyCities.text:find('专业管理容量'))
          assert(Controls.Capacity.hidden and Controls.Error.hidden and #cityRows.items==1)
          pick(1);assert(Controls.Confirm.disabled and Controls.QuoteCard.hidden and not Controls.ContractCard.hidden)
          assert(Controls.Contract.text:find('执行中') and Controls.Error.hidden)
          Controls.Confirm.click();assert(#sent==1)
          developmentView.contracts={};notify()
          assert(#cityRows.items==0 and Controls.DetailColumn.hidden and Controls.DistrictColumn.hidden)
          assert(Controls.Capacity.hidden and not Controls.EmptyCities.hidden and #sent==1)
        """)
        game.execute("""
          T.governor(4);open();assert(view().active==4 and view().workers>0 and active() and moneyCalls==1)
        """)

    def test_unknown_and_departed_are_not_low_activation(self):
        # Inject the three supported qualification inputs at the owner read.
        # No claim about the game's ordering of these transitions.
        for factory,read in ((capital.runtime,'C.view()'),(development.runtime,'view()')):
            with self.subTest(owner=read):
                game=factory()
                game.execute("""
                  local facts=shared.EffectiveFacts
                  local function change(f)
                    if altered=='IDENTITY_REQUIRED' then f.specialization='INDUSTRY'
                    else f.investmentPending=true end
                    return f
                  end
                  local before=facts.Read
                  facts.Read=function(pid,c)return change(before(pid,c))end
                  local inspect=facts.Inspect
                  facts.Inspect=function(pid,c,fn)
                    return inspect(pid,c,function(f,...)return fn(change(f),...)end)
                  end
                """)
                is_cap = factory == capital.runtime
                prefix = 'CAPITAL_' if is_cap else 'DEVELOPMENT_'
                vm = self.localized(investments if is_cap else districts)
                for why in ('QUALIFICATION_PENDING','IDENTITY_REQUIRED'):
                    game.globals().altered=why
                    game.execute('cap.Refresh(0,source:GetID())' if is_cap else 'open()')
                    v=game.eval(read)
                    self.assertEqual(v.reason,prefix+why)
                    self.assertFalse(v.canSign)
                    vm.globals().copy=cross(vm,v)
                    vm.execute("capitalView=copy;capBackend.views['0:9']=copy;notify();msg=Controls.Notice" if is_cap else
                               "developmentView=copy;backend.views['0:9']=copy;notify();msg=Controls.EmptyCities")
                    self.assertFalse(vm.eval('msg.hidden'))
                    self.assertNotIn('专业管理容量',vm.eval('msg.text'))
                    vm.execute('assert(Controls.Levels.hidden and Controls.Confirm.disabled and #sent==1)')
                game.execute('assert(moneyCalls==0)')


    def test_capital_quote_precision_equal_cards_and_sources(self):
        game = capital.runtime()
        game.execute("""
          local v=C.view()
          local original=v.domains[1].quote
          local m=SPCCapitalInvestmentModel
          sample=m.PublicQuote(m.Quote({
            domain='DISTRICT_CAMPUS',source=original.source,sourceName='Washington',turn=45,balance=4961.4609375,
            D=6,commercialized=true,failureCount=0,reputationUse=SPCCommerceModel.ReputationUse(nil,{specialization='COMMERCE',active=3}),
            candidates={{reference=original.sSource,level=2,name='Baltimore'}}}))
        """)
        for lang in self.strings:
            vm = self.localized(investments,lang)
            vm.globals().offer=cross(vm,game.eval('sample'))
            vm.execute("""
              capitalView.balance=offer.balance;capitalView.domains[1].quote=offer;notify()
              pick(1,2)
              for _,w in ipairs({1400,820,700,360})do
                resize(w)
                local a,b=managers.CapitalMode.items[1],managers.CapitalMode.items[2]
                assert(a.Root.height==b.Root.height and a.Root.height>=math.max(a.State:GetSizeY(),b.State:GetSizeY())+48)
                assert(Controls.Window.width+16<=w)
                assert(a.State.text:find('1,814',1,true) and a.State.text:find('+574',1,true))
                assert(b.State.text:find('1,838',1,true) and b.State.text:find('+597',1,true))
                assert(Controls.Quote.text:find('1,240',1,true) and Controls.Quote.text:find('55'))
                local returns=Controls.Returns.text
                for _,n in ipairs({'52%','48%','+1,721','−620','2,961'})do assert(returns:find(n,1,true),n)end
                assert(Controls.Basis.text:find('Baltimore · II') and Controls.Basis.text:find('46.25%',1,true))
                assert(Controls.Basis.text:find('Washington') and not Controls.Basis.text:find('专业实力'))
                assert(Controls.MoreText.hidden and not Controls.Quote.text:find('365234'))
                Controls.More.click()
                local text=Controls.MoreText.text
                for _,n in ipairs({'1240.365234','1814.034155','2961.371997','620.182617','1837.601095'})do
                  assert(text:find(n,1,true),n)
                end
                assert(Controls.Details.height>=Controls.MoreText.y+Controls.MoreText:GetSizeY())
                Controls.More.click();assert(Controls.MoreText.hidden and #sent==2)
              end
              assert(offer.principal==4961.4609375/4 and offer.probability==.52 and offer.due==55)
              resize(1400);pick(2,1)
              assert(not Controls.Basis.text:find('Baltimore') and Controls.Basis.text:find('I'))
              assert(Controls.Basis.text:find(Locale.Lookup('LOC_SPC_CAPITAL_NO_SOURCE',labels.LOC_SPC_CAPITAL_CULTURE),1,true))
              Controls.Confirm.click();Controls.Confirm.click()
              assert(#sent==4 and sent[4].Mode=='STABLE' and not sent[4].Amount)
            """)

    def test_subunit_loss_and_unavailable_venture_are_distinct(self):
        for lang in self.strings:
            vm = self.localized(investments,lang)
            vm.execute("""
              local row=capitalView.domains[1];local q=row.quote
              q.net=-.125;pick(1,2)
              assert(Controls.Returns.text:find(labels.LOC_SPC_COMMERCE_LOSS_UNDER_ONE,1,true))
              assert(Controls.Returns.text:find(labels.LOC_SPC_CAPITAL_NEGATIVE_EV,1,true))
              assert(not Controls.Confirm.disabled)
              q.net=.125;notify()
              assert(Controls.Returns.text:find(labels.LOC_SPC_COMMERCE_GAIN_UNDER_ONE,1,true))
              assert(Controls.Returns.text:find(labels.LOC_SPC_CAPITAL_BELOW_SAFE,1,true))
              q.failure=nil;q.net=nil;q.expected=nil;q.reputationUse={status='UNKNOWN'}
              row.modes.VENTURE={canSign=false,reason='CAPITAL_REPUTATION_UNKNOWN'}
              notify();assert(Controls.Confirm.disabled)
              assert(Controls.Returns.text:find(labels.LOC_SPC_CAPITAL_REASON_REPUTATION_UNKNOWN,1,true))
              Controls.Confirm.click();assert(#sent==2)
              managers.CapitalMode.items[1].Root.click();assert(not Controls.Confirm.disabled)
            """)

    def test_development_centres_wrapped_rows_separates_effect_and_price(self):
        for lang in self.strings:
            vm = self.localized(districts,lang)
            vm.execute("""
              local row=developmentView.options[1]
              row.price=3600;row.cost=540;row.targetName='Baltimore'
              local cap=GameInfo.Districts.DISTRICT_CAMPUS
              cap.Name='Campus'
              notify();pick(1)
              for _,w in ipairs({1400,820,700,360})do
                resize(w)
                local item=domainRows.items[1]
                local bottom=item.State.y+item.State:GetSizeY()
                assert(item.Caption.y+item.Caption:GetSizeY()+5==item.State.y)
                assert(math.abs((item.Caption.y+bottom)-(2*item.IconFrame.y+55))<=1)
                assert(bottom<item.Root.height and item.Caption.y>7)
                assert(Controls.DetailTitle.text:find('Baltimore · Campus'))
                assert(Controls.Terms.text:find('540') and Controls.Terms.text:find('+50% [ICON_Production]',1,true))
                assert(Controls.Quote.text:find('3,600') and Controls.Quote.text:find('15%',1,true))
                assert(Controls.Help.text:find('Baltimore') and not Controls.Confirm.disabled)
                assert(Controls.TermsCard.y<Controls.QuoteCard.y and Controls.QuoteCard.y<Controls.HelpCard.y)
                assert(Controls.MoreText.hidden)
                Controls.More.click();assert(not Controls.MoreText.hidden and Controls.MoreText.text:find('3600'))
                Controls.More.click();assert(#sent==1)
              end
              cap.Name=string.rep('Long district ',8);notify()
              local item=domainRows.items[1]
              assert(item.Root.height>76 and item.State.y+item.State:GetSizeY()<=item.Root.height-10)
              assert(math.abs(2*item.IconFrame.y+55-item.Root.height)<=1)
              row.price=3601;row.cost=3601*.15;row.canSign=false;row.reason='DEVELOPMENT_GOLD_INSUFFICIENT'
              notify();assert(Controls.Confirm.disabled and not Controls.Error.hidden)
              Controls.More.click();assert(Controls.MoreText.text:find('540.15',1,true))
              Controls.Confirm.click();assert(#sent==1 and row.cost==3601*.15)
            """)

    def test_commercialization_real_text_detail_and_pending_write(self):
        for lang in self.strings:
            vm = self.localized(fields,lang)
            vm.execute("""
              local row=view.domains[1]
              row.X=50.703125;row.localD=6;row.gold=60;row.raw=60.2109375;view.totalGold=60
              view.reputationUse={status='NOT_APPLICABLE'}
              notify();rows.items[1].Root.click()
              assert(Controls.Value.text:find('+60',1,true) and not Controls.Value.text:find('60.21',1,true))
              assert(Controls.Source.text:find('CITY_SOURCE') and not Controls.Source.text:find('703125',1,true))
              assert(Controls.MoreText.hidden);Controls.More.click()
              assert(Controls.MoreText.text:find('50.703125',1,true) and Controls.MoreText.text:find('60.210938',1,true))
              assert(Controls.MoreText.text:find('0.5%',1,true) and #sent==0)
              view.stage='HELD';view.bindingUnconfirmed=true;view.canConfigure=false;view.totalGold=nil;notify()
              assert(Controls.Status.text:find(labels.LOC_SPC_COMMERCE_BINDING_WAIT,1,true))
              assert(not Controls.Value.text:find('60') and Controls.Confirm.disabled)
              view.bindingUnconfirmed=nil;view.writeUnconfirmed=true;notify()
              assert(Controls.Status.text:find(labels.LOC_SPC_COMMERCE_READBACK_UNKNOWN,1,true))
              Controls.Confirm.click();assert(#sent==0)
            """)
