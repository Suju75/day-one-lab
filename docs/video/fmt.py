"""Pretty-print probe/Lambda results for the demo video. Usage: fmt.py cma|ergo|lambda < json"""
import json, sys
Y, C, G, R = "\033[1;33m", "\033[1;36m", "\033[1;32m", "\033[0m"
mode = sys.argv[1]
if mode == "lambda":
    r = json.load(open("/tmp/dol_inv.json"))
    print()
    for k, v in r["statuses"].items():
        color = G if v == "works" else Y
        print(f"  {k:32s} {color}{v}{R}")
    print(f"\n  AI explanations written today: {r['explained']}  (only when a status changes)\n")
else:
    row = json.loads(sys.stdin.read().splitlines()[0])
    if mode == "cma":
        err = row.get("error", "")
        try:
            err = json.loads(err)["error"]["message"]
        except Exception:
            pass
        print(f"\n  status : {Y}{row['status'].upper()}{R}   (HTTP {row.get('http')})")
        print(f"  error  : {err[:72]}\n")
    else:
        print(f"\n  status : {Y}WORKS WITH A SNAG{R}   answered {row.get('text')!r} in {row.get('latency_ms')} ms")
        print(f"  fix    : call us.amazon.ergo-1.0, give maxTokens >= 600\n")
