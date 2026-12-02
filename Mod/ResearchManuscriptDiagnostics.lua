-- Optional, deletable observer for D0068 研究手稿 / 洞见突破. Production calls it
-- only through a pcall tap and never reads anything back. Delete this file and
-- its two modinfo entries to remove it; nothing else changes.
-- Records reuse the existing B205 trace line, so the collector already reads them.
SPCResearchManuscriptDiagnostics={ENABLED=true}
local M=SPCResearchManuscriptDiagnostics
local trace
function M.Record(P,stage,data)
 if not trace then
  if not SPCExpeditionTrainingDiagnostics then include('ExpeditionTrainingDiagnostics')end
  trace=SPCExpeditionTrainingDiagnostics.New(P,'RESEARCH_MANUSCRIPT')
 end
 trace.Record(stage,data)
end
