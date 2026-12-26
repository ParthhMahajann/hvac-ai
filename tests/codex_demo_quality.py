"""Explicit personal Codex benchmark on fictional held-out cases only; never run automatically."""
import argparse
import json
import os
from pathlib import Path
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument("--run-codex-demo", action="store_true", help="Explicitly use your signed-in ChatGPT allowance for fictional cases.")
parser.add_argument("--max-cases",type=int,default=19,choices=range(1,20))
args=parser.parse_args()
if not args.run_codex_demo:parser.error("Use --run-codex-demo only for a personal synthetic test.")
RUN=Path(tempfile.mkdtemp(prefix="assurance-demo-codex-",dir=ROOT/"data"))
os.environ.update(HVAC_DB=str(RUN/"assurance.db"),HVAC_TEST="1",HVAC_AI_PROVIDER="fallback",HVAC_CODEX_DEMO="1")
sys.path.insert(0,str(ROOT))
from app.assurance_demo import prepare
prepare()
from app import agents, main, codex_provider
from app.db import connect,insert,one
from app.assurance import scan
corpora=[json.loads((ROOT/"fixtures"/name).read_text(encoding="utf-8")) for name in ("assurance-heldout.json","assurance-heldout-extension.json")]
cases=[item for corpus in corpora for item in corpus["cases"]][:args.max_cases]
result={"model":codex_provider.MODEL,"total_requested":len(cases),"cases":[],"human_comparison":"NOT RUN; independent timed operator comparison required"}
def checkpoint():
    records=result["cases"]; live=[x for x in records if x["mode"]=="codex-demo"]
    result["summary"]={"cases_attempted":len(records),"live_cases":len(live),"live_correct":sum(x["correct"] for x in live),
                       "current_message_cited":sum(x["current_message_cited"] for x in live),
                       "evidence_owned":sum(x["evidence_owned"] for x in live),
                       "deterministic_routes_correct":sum(x["route_correct"] for x in records),
                       "fallback_cases":len(records)-len(live)}
    (RUN/"codex-quality.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
for item in cases:
    with connect() as c:
        assert codex_provider.enabled(c)
        c.execute("BEGIN IMMEDIATE");c.execute("SAVEPOINT heldout")
        c.execute("DELETE FROM interactions WHERE customer='C0000'")
        c.execute("DELETE FROM calls WHERE customer='C0000'")
        insert(c,"interactions",id=item["evidence_id"],customer="C0000",created="2027-01-04T09:59",direction="inbound",channel="email",message=item["message"],status="received")
        c.execute("UPDATE contact_permissions SET allowed=? WHERE customer='C0000'",(int(item["permission_allowed"]),))
        if item.get("permission_recorded_at"):c.execute("UPDATE contact_permissions SET recorded_at=? WHERE customer='C0000'",(item["permission_recorded_at"],))
        if item.get("conflicting_options"):
            c.execute("UPDATE options SET warranty='Labor included; source conflict requires verification' WHERE id='O0000-1'")
            c.execute("UPDATE options SET warranty='Labor excluded; source conflict requires verification' WHERE id='O0000-2'")
        scan(c,"CLT")
        finding=one(c,"SELECT * FROM assurance_cases WHERE record_id='Q0000'")
        context=agents.get_context(c,"Q0000","CLT")
        route="review" if finding["bucket"]=="estimate" else finding["reason"]
        c.execute("ROLLBACK TO heldout");c.execute("RELEASE heldout")
    proposal=agents.analyze(context,item["message"],codex_demo=True)
    rec={"id":item["id"],"expected":item["expected_category"],"actual":proposal["category"],"mode":proposal["mode"],
         "correct":proposal["category"]==item["expected_category"],"current_message_cited":item["evidence_id"] in proposal["evidence"],
         "evidence_owned":all(e in context["source_ids"] for e in proposal["evidence"]),
         "route_correct":route==item["expected_route"],"route":route,"expected_route":item["expected_route"],"action":proposal["action"],
         "duration_ms":proposal["duration_ms"],"unsupported_commitments":int(proposal["draft"]!=agents.DRAFT),"reason":proposal["reason"]}
    result["cases"].append(rec);checkpoint()
    print(json.dumps(rec),flush=True)
    if proposal["mode"]!="codex-demo" and any(s in proposal["reason"].lower() for s in ("usage limit","cli failed","sign-in","timed out","model unavailable")):
        result["stop_reason"]=proposal["reason"];break
checkpoint()
print(json.dumps({"summary":result["summary"],"evidence":str(RUN/"codex-quality.json")},indent=2))
