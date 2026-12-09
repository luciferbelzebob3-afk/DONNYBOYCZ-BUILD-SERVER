"""Conservative SPDX license policy for translated FAP redistribution."""
import json
from pathlib import Path

POLICY=json.loads((Path(__file__).resolve().parents[1]/"config/license-policy.json").read_text())
LICENSES=set().union(*(set(v) for v in POLICY.values()))
GROUPS={license_id:group for group,ids in POLICY.items() for license_id in ids}

def classify(spdx):
    if not isinstance(spdx,str) or not spdx or spdx in {"NOASSERTION","NONE","OTHER"}:
        return {"status":"blocked","class":"unknown","reason":"No established SPDX license identifier"}
    if spdx not in LICENSES:
        return {"status":"blocked","class":"unlisted","reason":"License identifier is not in the reviewed project policy"}
    group=GROUPS[spdx]
    if group=="notice":
        return {"status":"review_required","class":group,"reason":"Preserve copyright and license notices; dependency and asset review is still required"}
    if group=="additional_notice":
        return {"status":"blocked_pending_review","class":group,"reason":"Additional attribution, notice, or source conditions require explicit review"}
    return {"status":"blocked_pending_review","class":group,"reason":"Reciprocal/source-disclosure obligations require explicit review"}
    
def publication_requirements(spdx):
    result=classify(spdx)
    if result["status"]!="review_required":
        raise ValueError(result["reason"]+": "+str(spdx))
    return result
