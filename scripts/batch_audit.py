"""Offline editorial batch audit. No network access or automatic approval."""
import argparse
import hashlib
import json
import os
import tempfile
from collections import Counter
from pathlib import Path
from import_cards import validate, official
from validate_cards import audit

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def key(c):
    return tuple(c[f].strip() for f in ("code","language","edition"))

def stats(cards):
    return {"total":len(cards),"distinctNames":len({c["name"].casefold() for c in cards}),
            "nation":dict(sorted(Counter(c.get("nation") or "Unknown" for c in cards).items())),
            "edition":dict(sorted(Counter(c["edition"] for c in cards).items()))}

def plan(catalog, pending, payload):
    audit(catalog["cards"],pending["cards"])
    if payload.get("schemaVersion") != 1 or payload.get("authorizedExport") is not True or not isinstance(payload.get("cards"),list):
        raise ValueError("Authorized schemaVersion 1 export required")
    existing={key(c):c for c in catalog["cards"]}
    queued={key(c) for c in pending["cards"]}
    groups={}
    rejected=[]
    for i,c in enumerate(payload["cards"]):
        try:
            if not isinstance(c,dict): raise ValueError("Expected object")
            candidate=dict(c,verified=True)
            validate(candidate)
            if c.get("imageVerified") is True: raise ValueError("Images require separate authorization workflow")
            groups.setdefault(key(candidate),[]).append(candidate)
        except (ValueError,TypeError,AttributeError,KeyError) as e:
            rejected.append({"index":i,"reason":str(e)})
    entries=[]
    duplicates=0
    for k,rows in sorted(groups.items()):
        c=rows[0]
        if any(x!=c for x in rows):
            rejected.append({"key":list(k),"reason":"Conflicting duplicate in batch"})
            continue
        duplicates+=len(rows)-1
        before=existing.get(k)
        changes={f:{"before":before.get(f),"after":v} for f,v in c.items() if before is not None and before.get(f)!=v}
        status="pending_overlap" if k in queued else "new" if before is None else "changed" if changes else "unchanged"
        entries.append({"id":digest(c),"key":list(k),"status":status,"candidate":c,"changes":changes,
                        "sameNameOtherCodes":[list(j) for j,x in existing.items() if j!=k and x["name"].casefold()==c["name"].casefold()]})
    return {"schemaVersion":1,"catalogHash":digest(catalog),"pendingHash":digest(pending),"batchHash":digest(payload),
            "entries":entries,"rejected":rejected,"duplicates":duplicates,"current":stats(catalog["cards"]),
            "incoming":stats([e["candidate"] for e in entries]),"statuses":dict(Counter(e["status"] for e in entries))}

def apply(catalog,pending,payload,report,approval):
    fresh=plan(catalog,pending,payload)
    if fresh!=report or approval.get("reportHash")!=digest(fresh): raise ValueError("Stale or altered report")
    if not isinstance(approval.get("reviewer"),str) or not approval["reviewer"].strip(): raise ValueError("Reviewer required")
    decisions=approval.get("decisions")
    if not isinstance(decisions,list) or not decisions: raise ValueError("Explicit decisions required")
    entries={e["id"]:e for e in fresh["entries"]}
    merged={key(c):c for c in catalog["cards"]}
    seen=set()
    for decision in decisions:
        ident=decision["id"]
        if ident in seen or ident not in entries: raise ValueError("Unknown or repeated decision")
        seen.add(ident)
        e=entries[ident]
        if decision.get("action")=="reject": continue
        if decision.get("action")!="approve" or e["status"] not in ("new","changed"): raise ValueError("Entry cannot be approved")
        if not isinstance(decision.get("evidence"),str) or not official(decision["evidence"]) or not decision.get("note","").strip(): raise ValueError("Official evidence and review note required")
        c=dict(merged.get(tuple(e["key"]),{}),**e["candidate"])
        c.update(verified=True,source=decision["evidence"],editorialReview={"reviewer":approval["reviewer"],"note":decision["note"],"batchHash":fresh["batchHash"]})
        validate(c)
        merged[key(c)]=c
    result=dict(catalog,cards=[merged[k] for k in sorted(merged)])
    audit(result["cards"],pending["cards"])
    return result

def write(path,value):
    with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",dir=path.parent,delete=False) as f:
        temp=Path(f.name)
        json.dump(value,f,ensure_ascii=False,indent=2)
        f.write("\n")
    try: os.replace(temp,path)
    finally: temp.unlink(missing_ok=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("batch",type=Path)
    p.add_argument("--catalog",type=Path,default=Path("community/catalog.json"))
    p.add_argument("--pending",type=Path,default=Path("community/catalog-pending.json"))
    p.add_argument("--report",type=Path,required=True)
    p.add_argument("--approval",type=Path)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    c,q,b=map(load,(a.catalog,a.pending,a.batch))
    if a.approval:
        if not a.output or a.output.exists() or a.output.resolve() in {x.resolve() for x in (a.catalog,a.pending,a.batch,a.report,a.approval)}: p.error("New output path required")
        result=apply(c,q,b,load(a.report),load(a.approval))
        write(a.output,result)
        print(json.dumps(stats(result["cards"]),ensure_ascii=False))
    else:
        if a.report.exists(): p.error("New report path required")
        report=plan(c,q,b)
        write(a.report,report)
        print(json.dumps({"reportHash":digest(report),"current":report["current"],"incoming":report["incoming"],"statuses":report["statuses"],"rejected":len(report["rejected"]),"duplicates":report["duplicates"]},ensure_ascii=False))
if __name__=="__main__": main()
