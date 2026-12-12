"""Plain-English line for a card. Runs ONLY when a card's status changes (credit rule).
Design: the model writes only WHAT IS HAPPENING. The fix is attached by code, word for word,
so the model can never invent or distort a fix."""
import json, re
MODEL = "us.amazon.nova-micro-v1:0"
SYSTEM = ("Rewrite an AWS error as one short plain-English sentence (max 18 words) saying what is happening. "
          "Use only facts in the error. Do not suggest any fix or next step. Do not guess causes. "
          "Output only the sentence.")

def explain(session, launch, status, error, fix=None):
    br = session.client("bedrock-runtime")
    r = br.converse(modelId=MODEL, system=[{"text": SYSTEM}],
                    messages=[{"role": "user", "content": [{"text": f"Error from {launch}: {error}"}]}],
                    inferenceConfig={"maxTokens": 60, "temperature": 0})
    what = next(b["text"] for b in r["output"]["message"]["content"] if "text" in b).strip()
    what = re.sub(r"^(part\s*\d+:|sentence:)\s*", "", what, flags=re.I).strip().rstrip(".") + "."
    line = f"{what} Fix: {fix}" if fix else what
    return line, r["usage"]["inputTokens"], r["usage"]["outputTokens"]
