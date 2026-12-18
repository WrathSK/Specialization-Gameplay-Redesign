-- P0-A read facade. EffectiveFacts remains the existing progression authority.
SPCCurrentSpecializationFacts={}
function SPCCurrentSpecializationFacts.Read(P,shared,pid,city)
 local ok,f=pcall(shared.EffectiveFacts.Read,pid,city)
 if not ok then return {validity='UNKNOWN',reason=tostring(f)} end
 return {validity='VERIFIED',identity=f.specialization,potential=f.potential,active=f.active,
  activeStatus=f.activeStatus,token=f.token,first=f.first and SPCDistrictCompleteness.Clone(f.first)}
end

-- Read-only projection shares the real EffectiveFacts phase and freshness guard.
function SPCCurrentSpecializationFacts.Inspect(P,shared,pid,city,project)
 return shared.EffectiveFacts.Inspect(pid,city,function(f,workers,anchors)
  local current={validity='VERIFIED',identity=f.specialization,potential=f.potential,active=f.active,
   activeStatus=f.activeStatus,token=f.token,first=f.first and SPCDistrictCompleteness.Clone(f.first)}
  return project(current,workers,anchors)
 end)
end
