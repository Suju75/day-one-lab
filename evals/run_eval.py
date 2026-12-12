import json, sys, os, time
sys.path.insert(0, "probes")
import boto3
from explain import explain
S = boto3.session.Session(profile_name="personal", region_name="us-west-2")
cases = json.load(open("evals/errors.json"))
passed = tin = tout = 0; lat = []; rows = []
for i, c in enumerate(cases, 1):
    t = time.perf_counter()
    text, a, b = explain(S, c["launch"], c["status"], c["error"], c["fix"])
    lat.append(time.perf_counter() - t); tin += a; tout += b
    low = text.lower()
    ok = all(any(k in low for k in group) for group in c["must"]) and not any(k in low for k in c.get("must_not", []))
    words = len(text.split())
    ok = ok and words <= 45
    passed += ok
    rows.append({"case": i, "pass": ok, "words": words, "text": text})
    print(f"{'PASS' if ok else 'FAIL'} #{i:02d} ({words}w) {text}")
lat.sort()
print(json.dumps({"score": f"{passed}/{len(cases)}", "tokens_in": tin, "tokens_out": tout,
      "p50_s": round(lat[len(lat)//2], 2), "p95_s": round(lat[int(len(lat)*0.95)-1], 2)}))
json.dump(rows, open("evals/last_eval.json", "w"), indent=2)
