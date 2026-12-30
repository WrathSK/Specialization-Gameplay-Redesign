"""B621 return investigation. Supply one D notification either side of transfer.

The engine order, initialized receiver shells, other bindings and empty carriers
are simulated. Use the real progression store, EffectiveFacts, four AcceptFact
handlers, delivery and receipts. This cannot establish a native event order.
"""
import unittest

from test_investment_destruction import runtime


# Install only after choosing the observation point. Registering more exit
# handlers between departure and return would change the Store's own barrier.
RECEIVERS = """
shared.GreatWorkFacts={RegisterConsumer=function()end}
include('DistrictCompleteness')
include('ResearchCrossModel')
include('FactConsumerBindings')
local names={'ResearchCross','ResearchApply','ResearchExchange','CultureMeaning'}
local info,rows=P.Info,P.Rows
local def,yields,points={},{},{}
local function building(name,district)
 def[name]={Index=name,BuildingType=name,InternalOnly=1,PrereqDistrict=district or 'DISTRICT_CAMPUS',
            CitizenSlots=0,Housing=0}
end
P.Info=function(t,id)
 if t=='Buildings' and def[id]then return def[id]end
 return info(t,id)
end
P.Rows=function(t)
 if t=='Building_GreatPersonPoints'then return points end
 if t=='Building_CitizenYieldChanges'then return yields end
 return rows(t)
end
for _,n in ipairs(names)do
 include(n);_G['SPC'..n].Start(P,shared);shared[n].ready=true
end
for _,name in ipairs(SPCResearchCross.Retired)do building(name)end
for _,sign in ipairs({'POS','NEG'})do for i=0,SPCResearchCross.Bits-1 do
 building('BUILDING_SPC_RESEARCH_CROSS_'..sign..'_'..i)
end end
for _,name in ipairs(SPCCultureMeaningModel.Owned)do
 building(name,SPCCultureMeaningModel.CarrierDistrict[name] or 'DISTRICT_CITY_CENTER')
end
for i=0,SPCResearchExchange.Bits-1 do
 local name='BUILDING_SPC_RESEARCH_EXCHANGE_'..i
 building(name)
 points[#points+1]={BuildingType=name,GreatPersonClassType='GREAT_PERSON_CLASS_SCIENTIST',PointsPerTurn=2^i}
end
for yield,bits in pairs(SPCResearchApply.Bits)do for bit=0,bits-1 do
 local name='BUILDING_SPC_RESEARCH_APPLY_'..yield..'_'..bit
 building(name)
 yields[#yields+1]={BuildingType=name,YieldType='YIELD_'..yield,YieldChange=2^bit}
end end
local deliver={}
for _,name in ipairs(names)do deliver[name]=shared[name]end
for _,name in ipairs({'ResearchSupport','Lv2Housing','Lv2GPP','IndustrySupport',
 'ResearchInfrastructure','ResearchChair','CultureAesthetic','CultureNetwork'})do
 deliver[name]={AcceptFact=function()return true end}
end
local fc=SPCFactChanges.New(deliver);local binds=SPCFactConsumerBindings.New(deliver)
deliver.Commerce={AcceptFact=function(e)return fc.Receipt(e,'IRRELEVANT','FIXTURE_OUTSIDE_SCOPE')end}
"""


class ReturnObservation(unittest.TestCase):
    def test_same_notification_on_each_side_of_transfer(self):
        for committed in (False, True):
            with self.subTest(committed=committed):
                runtime().execute("""
local committed=...
local old=other:GetID()
mapTransfer(other,3,451);final(other,CityTransferTypes.BY_GIFT,0);publish()
mapTransfer(other,0,902)
if committed then final(other,CityTransferTypes.BY_GIFT,3)end
assert(saved(peer).stage==(committed and 'ACTIVE' or 'HELD_TRANSFER'))
assert(shared.CityProgressionStore.Owns(other))
-- Fixture FindID is exact. This cannot explain the native old-ID REFRESH.
assert(Players[0]:GetCities():FindID(old)==nil and dev.Refresh(0,old,false)==nil)
local v=dev.Refresh(0,902,false)
assert(committed and v.stage=='READY' or not committed and v.reason=='DEVELOPMENT_STATE_UNKNOWN')
""" + RECEIVERS + """
fc.Emit({owner=0,cityID=902,reference=peer.token,kinds={'D'},cause='FIXTURE_FACT'})
shared.EffectiveFacts.WithPhase('FACT_PROPAGATION',function()fc.Flush();binds.Flush()end)
for _,name in ipairs(names)do
 local errors=shared[name].errors
 local cause=name=='CultureMeaning' and errors['0:902'] or errors[0] and errors[0][902]
 local failure=fc.errors['Binding_'..name]
 if committed then
  assert(not failure and not cause,name)
 else
  assert(failure=='FACT_DELIVERY_UNACKNOWLEDGED',name)
  assert(cause:find(name=='CultureMeaning' and 'ME_FACT_UNKNOWN' or 'PROGRESSION_HELD',1,true),cause)
 end
end
for id in pairs(shared.ResearchExchange.errors[0])do assert(id==902)end
if not committed then
 local found=false
 for _,e in ipairs(shared.ErrorLog.entries)do
  if e.label=='ME_FACT_UNKNOWN:0:902' and e.text:find('PROGRESSION_HELD',1,true)then found=true end
 end
 assert(found,'missing original culture cause')
end
""", committed)
