import json
from pathlib import Path
POLICY=json.loads((Path(__file__).resolve().parents[1]/"config/license-policy.json").read_text())
LICENSES=set().union(*map(set,POLICY.values()))
def publication_requirements(spdx):
    if spdx not in LICENSES:raise ValueError("License not established")
    if spdx not in POLICY["notice"]:
        raise ValueError("Additional license obligations not yet verified: "+spdx)
