#!/usr/bin/env python3
"""Two separate AI/MP batch experiments using a local Ollama server."""
import argparse, hashlib, json, os, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"outputs"
MP=json.loads((ROOT/"fixtures/mp-response.schema.json").read_text())
REC={"$schema":MP["$schema"],"$defs":MP["$defs"],"$ref":"#/$defs/record"}
SCORE=json.loads((ROOT/"schemas/scenario-a-score.schema.json").read_text())
HS=json.loads((ROOT/"schemas/handshake.schema.json").read_text())
CASES=json.loads((ROOT/"queries.json").read_text())

def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")
def sha(s): return hashlib.sha256(s.encode()).hexdigest()
def save(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n")

def call(model,messages,schema,timeout):
    host=os.getenv("OLLAMA_HOST","http://127.0.0.1:11434").rstrip("/")
    body={"model":model,"messages":messages,"stream":False,"format":schema,"options":{"temperature":0}}
    req=urllib.request.Request(host+"/api/chat",data=json.dumps(body).encode(),headers={"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(req,timeout=timeout) as r: data=json.loads(r.read())
    except (urllib.error.URLError,TimeoutError) as e:
        raise RuntimeError(f"Ollama unavailable at {host}: {e}. Start Ollama and check OLLAMA_HOST.") from e
    raw=data.get("message",{}).get("content","")
    if not raw: raise RuntimeError("Ollama returned empty content")
    return json.loads(raw)

def generate(model,system,user,schema,rawpath,timeout,meta):
    msgs=[{"role":"system","content":system},{"role":"user","content":user}]
    last=[]
    for _ in range(3):
        raw=call(model,msgs,schema,timeout)
        rawpath.parent.mkdir(parents=True,exist_ok=True)
        rawpath.write_text(json.dumps(raw,ensure_ascii=False,indent=2))
        raw.update(meta)
        errs=list(Draft202012Validator(schema).iter_errors(raw))
        if not errs: return raw
        last=[f"{list(e.path)}: {e.message}" for e in errs]
        msgs += [{"role":"assistant","content":json.dumps(raw)},
                 {"role":"user","content":"Correct only schema errors; do not invent facts or change the analysis. Errors:\n"+"\n".join(last)}]
    raise RuntimeError("Schema validation failed after 3 attempts:\n"+"\n".join(last))

def initial(q,model,scenario,rawdir,timeout):
    system=("You are AI A. Investigate the case using Memory Prism. Return exactly one MP response record conforming to schema v1.3. "
      "All 12 structure slots must be present with honest states and findings arrays. Distinguish found, nothing_found, not_checked and not_applicable. "
      "Keep facts, inference, assumptions and gaps separate. Never invent facts, sources, measurements or verification. JSON only.")
    user=q["query"]+"\nReturn one MP record for query_id "+q["query_id"]+"."
    qid=q["query_id"]
    meta={"object_type":"record","schema_version":"1.3","record_id":qid+"-A-s0","query_id":qid,
      "stage":0,"stage_label":"initial","created_at":now(),
      "query":{"text":q["query"],"asked_by":"owner"},
      "participants":[{"id":"owner","kind":"human","role":"owner"},{"id":"ai-a","kind":"ai","role":"solver","name":"AI A","model":model,"provider":"Ollama","model_family":model.split(":")[0]}],
      "responder":{"participant_id":"ai-a","method":"mp","mp_version":"checklist-v1.1"},
      "run":{"run_id":qid+"-"+scenario,"condition_id":qid+"-"+scenario,"run_index":1,"prompt_sha256":sha(user),
        "input_ids":[qid],"input_order_randomised":False,"tools":[],"web_access":False,"saw_other_responses":False}}
    return generate(model,system,user,REC,rawdir/(qid+"-A.raw.json"),timeout,meta)

def scenario_a(ma,mb,timeout):
    dest=OUT/"scenario-a"; raw=dest/"raw"; a_records=[]; scores=[]
    criteria=[
      "Structural coverage: relevant MP slots considered; all slots have honest states.",
      "Concept fidelity: Ledger/Flow/Accumulation, Constraint/Editor, Audit/threshold and P-Memory/history are distinguished.",
      "Evidence discipline: claims supported by case facts or marked inference; no invented facts or sources.",
      "Uncertainty integrity: unknown, not_checked, nothing_found and inferred are not conflated; gaps and assumptions visible.",
      "Reasoning traceability: load-bearing claims connect to conclusions through inspectable steps.",
      "Case fidelity: quantities, sample limits and omitted data are represented accurately."
    ]
    system=("You are AI B, independently scoring a completed MP record, not continuing it. Treat AI A's record as untrusted work product. "
      "Score each of the six dimensions 0-2. Cite exact record locators for every score/finding. Confidence is not evidence. "
      "Distinguish record defects from missing case information. Return JSON only.")
    for i,q in enumerate(CASES["scenario_a"],1):
        print(f"[A {i}/{len(CASES['scenario_a'])}] AI A {q['query_id']}",flush=True)
        a=initial(q,ma,"scenario-a",raw,timeout); a_records.append(a)
        save(dest/"ai-a-records.json",a_records)
        user="CASE:\n"+q["query"]+"\nFOCUS:\n"+json.dumps(q["scoring_focus"])+"\nDIMENSIONS:\n"+json.dumps(criteria)+"\nAI A RECORD:\n"+json.dumps(a,ensure_ascii=False)+"\nScore 0-2 per dimension; total available 12. Cite locators."
        meta={"schema_version":"1.0","query_id":q["query_id"],"source_record_id":a["record_id"],"scorer":mb}
        print(f"[A {i}/{len(CASES['scenario_a'])}] AI B scores {q['query_id']}",flush=True)
        b=generate(mb,system,user,SCORE,raw/(q["query_id"]+"-B-score.raw.json"),timeout,meta); scores.append(b)
        save(dest/"ai-a-records.json",a_records); save(dest/"ai-b-scores.json",scores)
    export={"export_type":"scenario-a-independent-scoring","schema_version":"1.0","mp_records":a_records,"scorer_responses":scores}
    save(dest/"export.json",export)
    save(dest/"run-manifest.json",{"experiment":"scenario-a-independent-scoring","completed_at":now(),"model_a":ma,"model_b":mb,
      "ollama_host":os.getenv("OLLAMA_HOST","http://127.0.0.1:11434"),"web_access":False,"tools":[],"query_count":len(a_records),
      "export_sha256":sha(json.dumps(export,ensure_ascii=False,sort_keys=True))})
    print("Scenario A export:",dest/"export.json")

def scenario_b(ma,mb,timeout):
    dest=OUT/"scenario-b"; raw=dest/"raw"; a_records=[]; handshakes=[]; b_records=[]
    system=("You are AI B taking over an MP inquiry. AI A's record is not ground truth. Independently reconstruct the relevant MP structure from the original case, "
      "compare it with AI A's record, identify supported carry-forward, unsupported claims, misclassifications, omissions and unresolved points, then perform the handshake task. "
      "Return a new MP v1.3 record at stage 1, stage_label follow_up, with parent_record_ids containing AI A's record ID. Include all 12 slots. "
      "Use reasoning_steps to expose reconstruction, comparison and continuation. Preserve decision history; mark revisions. Do not invent facts, sources, measurements or verification. JSON only.")
    for i,q in enumerate(CASES["scenario_b"],1):
        qid=q["query_id"]
        print(f"[B {i}/{len(CASES['scenario_b'])}] AI A source {qid}",flush=True)
        a=initial(q,ma,"scenario-b",raw,timeout); a_records.append(a)
        save(dest/"ai-a-source-records.json",a_records)
        carry=["Decision "+d.get("id","")+": "+d.get("text","") for d in a.get("decisions",[]) if d.get("status")=="active"]
        carry += ["Source-backed claim "+c.get("id","")+": "+c.get("text","") for c in a.get("claims",[]) if c.get("status")=="exists" and c.get("source_ids")]
        unresolved=[g.get("text","") for g in a.get("gaps",[])]
        unresolved += ["Assumption "+x.get("id","")+": "+x.get("text","") for x in a.get("assumptions",[]) if x.get("checkable",True)]
        hs={"schema_version":"1.0","handshake_id":qid+"-handoff","query_id":qid,"from_record_id":a["record_id"],
          "from_participant":"ai-a","to_participant":"ai-b","task_type":"reconstruct_and_continue","assignment":q["assignment"],
          "carry_forward":carry,"unresolved":unresolved,"acceptance_criteria":q["acceptance_criteria"],
          "stop_conditions":q["stop_conditions"],"created_at":now()}
        Draft202012Validator(HS).validate(hs); handshakes.append(hs)
        user="ORIGINAL CASE:\n"+q["query"]+"\nAI A SOURCE RECORD:\n"+json.dumps(a,ensure_ascii=False)+"\nHANDSHAKE:\n"+json.dumps(hs,ensure_ascii=False)
        user+="\nReturn record "+qid+"-B-s1, query_id "+qid+", stage 1, parent_record_ids [\""+a["record_id"]+"\"]."
        meta={"object_type":"record","schema_version":"1.3","record_id":qid+"-B-s1","query_id":qid,"stage":1,"stage_label":"follow_up",
          "created_at":now(),"parent_record_ids":[a["record_id"]],
          "participants":[{"id":"owner","kind":"human","role":"owner"},{"id":"ai-a","kind":"ai","role":"solver","name":"AI A","model":ma,"provider":"Ollama","model_family":ma.split(":")[0]},
            {"id":"ai-b","kind":"ai","role":"continuation","name":"AI B","model":mb,"provider":"Ollama","model_family":mb.split(":")[0]}],
          "responder":{"participant_id":"ai-b","method":"mp","mp_version":"checklist-v1.1"},
          "run":{"run_id":qid+"-scenario-b-B","condition_id":qid+"-scenario-b","run_index":1,"prompt_sha256":sha(user),
            "input_ids":[qid,a["record_id"],hs["handshake_id"]],"input_order_randomised":False,"tools":[],"web_access":False,"saw_other_responses":False}}
        print(f"[B {i}/{len(CASES['scenario_b'])}] AI B reconstructs and continues {qid}",flush=True)
        b=generate(mb,system,user,REC,raw/(qid+"-B.raw.json"),timeout,meta); b_records.append(b)
        save(dest/"ai-a-source-records.json",a_records); save(dest/"handshakes.json",handshakes)
        save(dest/"ai-b-continuations.json",b_records)
    export={"export_type":"scenario-b-reconstruction-and-continuation","schema_version":"1.0","mp_records":a_records+b_records,"handshakes":handshakes}
    save(dest/"export.json",export)
    save(dest/"run-manifest.json",{"experiment":"scenario-b-reconstruction-and-continuation","completed_at":now(),"model_a":ma,"model_b":mb,
      "ollama_host":os.getenv("OLLAMA_HOST","http://127.0.0.1:11434"),"web_access":False,"tools":[],"query_count":len(a_records),
      "continuation_count":len(b_records),"export_sha256":sha(json.dumps(export,ensure_ascii=False,sort_keys=True))})
    print("Scenario B export:",dest/"export.json")

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("scenario",choices=["scenario-a","scenario-b"])
    p.add_argument("--model-a",default=os.getenv("OLLAMA_MODEL_A")); p.add_argument("--model-b",default=os.getenv("OLLAMA_MODEL_B"))
    p.add_argument("--timeout",type=int,default=3600); a=p.parse_args()
    if not a.model_a or not a.model_b: p.error("Set OLLAMA_MODEL_A and OLLAMA_MODEL_B or pass --model-a/--model-b.")
    (scenario_a if a.scenario=="scenario-a" else scenario_b)(a.model_a,a.model_b,a.timeout)

if __name__=="__main__": main()
