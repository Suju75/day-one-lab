"""Lambda entry: run probes, store history + LATEST per launch.
Credit rule: the AI explainer runs ONLY if the status changed or the card has no explanation yet."""
import os, json, boto3
from decimal import Decimal
import run, explain

TABLE = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])
S3 = boto3.client("s3")
PUBLIC_FIELDS = ["launch", "status", "explanation", "tested_at", "status_since", "latency_ms",
                 "in_tokens", "out_tokens", "http", "fix"]

def to_ddb(v):
    if isinstance(v, float):
        return Decimal(str(v))
    if isinstance(v, dict):
        return {k: to_ddb(x) for k, x in v.items()}
    if isinstance(v, list):
        return [to_ddb(x) for x in v]
    return v

def error_text(r):
    return r.get("error") or r.get("direct_id_error") or r.get("note") or f"status {r['status']}"

def handler(event, context):
    rows = run.run_all()
    explained, tin, tout = 0, 0, 0
    for r in rows:
        prev = TABLE.get_item(Key={"pk": r["launch"], "sk": "LATEST"}).get("Item", {})
        if r["status"] == "retry_later" and prev:
            continue  # busy AWS minute: keep yesterday's card, write nothing
        changed = prev.get("status") != r["status"]
        if changed or not prev.get("explanation"):
            if r["status"] == "works" and not r.get("fix"):
                r["explanation"] = "Works as announced in a normal account."  # no AI call needed
            else:
                r["explanation"], a, b = explain.explain(run.S, r["launch"], r["status"], error_text(r), r.get("fix"))
                explained += 1; tin += a; tout += b
        else:
            r["explanation"] = prev["explanation"]
        r["status_since"] = r["tested_at"] if changed else prev.get("status_since", r["tested_at"])
        item = to_ddb(r)
        TABLE.put_item(Item={**item, "pk": r["launch"], "sk": r["tested_at"]})
        TABLE.put_item(Item={**item, "pk": r["launch"], "sk": "LATEST"})
    cards = [{k: r[k] for k in PUBLIC_FIELDS if k in r} for r in rows if r["status"] != "retry_later"]
    if os.environ.get("DATA_BUCKET") and cards:
        body = {"generated_at": rows[0]["tested_at"], "account_note": "Tested in a brand-new personal AWS account (created Dec 11, 2026, Paid plan), us-west-2.",
                "cards": cards}
        S3.put_object(Bucket=os.environ["DATA_BUCKET"], Key="cards.json", Body=json.dumps(body, indent=1).encode(),
                      ContentType="application/json", CacheControl="max-age=300")
    summary = {"statuses": {r["launch"]: r["status"] for r in rows},
               "explained": explained, "explain_tokens_in": tin, "explain_tokens_out": tout}
    print(summary)
    return summary
