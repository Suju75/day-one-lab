"""Day-One Lab probe runner (M1, local).
Each probe = one cheap, real call. Statuses: works / snag / gated / broken / no_api.
Credit rule: AI probes use tiny prompts; everything else is a $0 read-only call."""
import json, os, re, sys, time, urllib.request, urllib.error
from datetime import datetime, timezone
import boto3, botocore
from botocore.auth import SigV4Auth
from botocore.awsrequest import AWSRequest

REGION = os.environ.get("AWS_REGION", "us-west-2")
# Local: use the `personal` profile. In Lambda: use the function's own role (no profile).
PROFILE = None if os.environ.get("AWS_LAMBDA_FUNCTION_NAME") else os.environ.get("DOL_PROFILE", "personal")
S = boto3.session.Session(profile_name=PROFILE, region_name=REGION)
RETRYABLE = {"ThrottlingException", "TooManyRequestsException", "ServiceUnavailableException", "InternalServerException"}

def scrub(text):
    """Remove account IDs and ARNs before anything is stored."""
    text = re.sub(r"arn:aws[\w-]*:[^\s\"']+", "<arn>", str(text))
    return re.sub(r"\b\d{12}\b", "<acct>", text)[:400]

def timed(fn):
    t = time.perf_counter(); out = fn(); return out, round((time.perf_counter() - t) * 1000)

def converse_probe(model_id, max_tokens):
    br = S.client("bedrock-runtime")
    r, ms = timed(lambda: br.converse(modelId=model_id,
        messages=[{"role": "user", "content": [{"text": "Reply with the single word OK."}]}],
        inferenceConfig={"maxTokens": max_tokens}))
    texts = [b["text"] for b in r["output"]["message"]["content"] if "text" in b]
    u = r["usage"]
    return {"text": (texts[0] if texts else None), "in_tokens": u["inputTokens"],
            "out_tokens": u["outputTokens"], "latency_ms": ms, "stop": r["stopReason"]}

def probe_ergo():
    # Snag we already know: on-demand ID fails, needs inference profile; reasoning eats small limits.
    try:
        S.client("bedrock-runtime").converse(modelId="amazon.ergo-1.0",
            messages=[{"role": "user", "content": [{"text": "OK"}]}], inferenceConfig={"maxTokens": 1})
        direct = "on-demand id works"
    except botocore.exceptions.ClientError as e:
        direct = scrub(e.response["Error"]["Message"])
    r = converse_probe("us.amazon.ergo-1.0", 600)
    status = "snag" if r["text"] and "on-demand" in direct.lower() else ("works" if r["text"] else "broken")
    return status, {"direct_id_error": direct, **r,
                    "fix": "Call it through the inference profile us.amazon.ergo-1.0; give maxTokens >= 600 (hidden reasoning uses tokens)."}

def probe_nova2lite():
    r = converse_probe("us.amazon.nova-2-lite-v1:0", 20)
    return ("works" if r["text"] else "broken"), r

def probe_cma():
    # Read-only: GET /agents. Never creates anything.
    creds = S.get_credentials().get_frozen_credentials()
    url = f"https://bedrock.{REGION}.amazonaws.com/anthropic/v1/agents"
    req = AWSRequest(method="GET", url=url, headers={"anthropic-version": "2023-06-01",
                     "anthropic-beta": "managed-agents-2026-04-01"})
    SigV4Auth(creds, "bedrock", REGION).add_auth(req)
    t = time.perf_counter()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=dict(req.headers)), timeout=20) as resp:
            body, code = resp.read().decode(), resp.status
    except urllib.error.HTTPError as e:
        body, code = e.read().decode(), e.code
    ms = round((time.perf_counter() - t) * 1000)
    # A 403 can mean "AWS gated this service" OR "our own role lacks permission". Never confuse the two.
    if code == 200:
        status = "works"
    elif code == 403 and "not available for this account" in body:
        status = "gated"
    else:
        status = "broken"
    return status, {"http": code, "error": scrub(body), "latency_ms": ms}

def probe_bedrock_gateway():
    # $0: does any public API surface exist in the newest SDK?
    names = []
    for svc in S.get_available_services():
        if "bedrock" in svc:
            ops = S.client(svc).meta.service_model.operation_names
            names += [f"{svc}:{o}" for o in ops if "gateway" in o.lower() and "agentcore" not in svc]
    if names:
        return "works", {"sdk_ops": names[:10]}
    return "no_api", {"boto3": boto3.__version__,
                      "note": "No Bedrock Gateway operations in the SDK yet (gated preview). Nothing to call."}

def probe_amplify_gen3():
    # $0 read-only list call.
    c = S.client("amplifygen3")
    try:
        r, ms = timed(lambda: c.list_apps())
        return "works", {"apps": len(r.get("apps", r.get("Apps", []))), "latency_ms": ms}
    except botocore.exceptions.ClientError as e:
        code = e.response["Error"]["Code"]
        st = "gated" if code in ("AccessDeniedException", "UnauthorizedException", "SubscriptionRequiredException") else "broken"
        return st, {"error_code": code, "error": scrub(e.response["Error"]["Message"])}
    except Exception as e:
        return "broken", {"error": scrub(repr(e))}

PROBES = {"amazon-ergo": probe_ergo, "nova-2-lite": probe_nova2lite,
          "claude-managed-agents-bedrock": probe_cma, "bedrock-gateway": probe_bedrock_gateway,
          "amplify-gen3": probe_amplify_gen3}

# ---- Batch 2 (Dec 12): re:Invent 2026 launches. All $0 read-only list calls, except one tiny GPT-6 call. ----
GATED_HINTS = ("not available for this account", "SubscriptionRequired", "not authorized to use this service",
               "is not enabled for", "preview")

def list_probe(service, method, region=None, **kwargs):
    """One read-only list call. works / gated / broken. Never creates anything."""
    c = S.client(service, region_name=region or REGION)
    try:
        r, ms = timed(lambda: getattr(c, method)(**kwargs))
        return "works", {"latency_ms": ms, "call": f"{service}.{method}"}
    except botocore.exceptions.ClientError as e:
        code, msg = e.response["Error"]["Code"], e.response["Error"]["Message"]
        if code in RETRYABLE:
            raise
        # AccessDenied from OUR role is a bug in our policy, not AWS gating: only call it gated on a clear hint.
        gated = any(h.lower() in (code + " " + msg).lower() for h in GATED_HINTS) and "is not authorized to perform" not in msg
        return ("gated" if gated else "broken"), {"error_code": code, "error": scrub(msg), "call": f"{service}.{method}"}

def no_api_probe(keywords, label):
    """$0: is there any SDK service for this launch yet?"""
    hits = [svc for svc in S.get_available_services() if any(svc == k or svc.startswith(k + "-") for k in keywords)]
    if hits:
        return "works", {"sdk_services": hits}
    return "no_api", {"boto3": boto3.__version__, "note": f"No {label} API in the AWS SDK yet. Announced, but nothing to call."}

def probe_nova_act():
    # Snag: no endpoint in us-west-2; the service lives in us-east-1 only.
    try:
        list_west = S.client("nova-act").list_workflow_definitions()
        return "works", {"note": f"Works in {REGION}."}
    except botocore.exceptions.EndpointConnectionError as e:
        west_err = scrub(str(e))
    st, d = list_probe("nova-act", "list_workflow_definitions", region="us-east-1")
    if st == "works":
        return "snag", {**d, "direct_id_error": west_err,
                        "fix": "Create the Nova Act client in us-east-1 (region_name='us-east-1'); it has no endpoint in us-west-2."}
    return st, {**d, "direct_id_error": west_err}

def probe_gpt6():
    # Same trap as Ergo? Try the plain model ID first, then the us. inference profile.
    try:
        S.client("bedrock-runtime").converse(modelId="openai.gpt-6-astra",
            messages=[{"role": "user", "content": [{"text": "OK"}]}], inferenceConfig={"maxTokens": 1})
        direct = "on-demand id works"
    except botocore.exceptions.ClientError as e:
        direct = scrub(e.response["Error"]["Message"])
    try:
        r = converse_probe("us.openai.gpt-6-astra", 400)
    except botocore.exceptions.ClientError as e:
        msg = e.response["Error"]["Message"]
        if "not available for this account" in msg:
            return "gated", {"direct_id_error": direct, "error_code": e.response["Error"]["Code"], "error": scrub(msg),
                             "fix": "No self-serve fix: AWS lists the model, but a normal account gets 'not available'. AWS points to Sales."}
        raise
    status = "snag" if r["text"] and direct != "on-demand id works" else ("works" if r["text"] else "broken")
    return status, {"direct_id_error": direct, **r,
                    "fix": "Call it through the inference profile us.openai.gpt-6-astra, not the plain model ID."}

BATCH2 = {
    "aws-context": lambda: list_probe("context", "list_agent_contexts"),
    "lambda-web-functions": lambda: list_probe("lambda-web", "list_web_functions"),
    "lambda-microvms": lambda: list_probe("lambda-microvms", "list_managed_microvm_images"),
    "lambda-core-runtimes": lambda: list_probe("lambda-core", "list_runtimes"),
    "api-gateway-api-portal": lambda: list_probe("apiportal", "list_portals"),
    "aws-continuum": lambda: list_probe("continuum", "list_environments"),
    "aws-devops-ops-agent": lambda: list_probe("devops-agent", "list_agent_spaces"),
    "iam-credential-broker": lambda: list_probe("credentialbroker-control", "list_credential_provider_pools"),
    "neptune-graph-sessions": lambda: list_probe("neptune-graph", "list_graphs"),
    "amazon-nova-act": probe_nova_act,
    "openai-gpt-6-on-bedrock": probe_gpt6,
    "aws-greenlight": lambda: no_api_probe(["greenlight"], "AWS Greenlight"),
    "aws-quick-docs": lambda: no_api_probe(["quick-docs", "quickdocs"], "Quick Docs"),
    "project-code-confidence-c2": lambda: no_api_probe(["codeconfidence", "code-confidence", "projectc2"], "Project C2"),
}
PROBES.update(BATCH2)

def run_one(name):
    """Run one probe. A throttling/5xx error is 'retry_later', so a busy AWS minute never flips a card to broken."""
    try:
        status, detail = PROBES[name]()
    except botocore.exceptions.ClientError as e:
        code = e.response.get("Error", {}).get("Code", "")
        status = "retry_later" if code in RETRYABLE else "broken"
        detail = {"error_code": code, "error": scrub(e.response.get("Error", {}).get("Message", ""))}
    except Exception as e:
        status, detail = "broken", {"error": scrub(repr(e))}
    return {"launch": name, "status": status,
            "tested_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), **detail}

def run_all(names=None):
    return [run_one(n) for n in (names or list(PROBES))]

if __name__ == "__main__":
    out = run_all(sys.argv[1:] or None)
    for row in out:
        print(json.dumps(row))
    stamp = datetime.now().strftime("%Y%m%d-%H%M")
    json.dump(out, open(f"results/run-{stamp}.json", "w"), indent=2)
