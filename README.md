# Day-One Lab — every new AWS launch, tested for real

**AWS announcements tell you what *should* work. Day-One Lab tells you what *actually* works in a normal account, re-checked every day.**

![Day-One Lab demo](docs/demo.gif)

**Live:** https://day-one-lab.amplify.app

## What it does
Every day at 8:07 AM (Dallas), a small Lambda function sends one cheap, real API call ("probe") to each new AWS launch from a brand-new personal account (created Dec 11, 2026, Paid plan) in us-west-2. Each launch gets a card:

| Badge | Meaning |
|---|---|
| ✅ Works | Works as announced |
| ⚠️ Works with a snag | Works, but there's a gotcha. The card shows the exact error and the fix |
| 🔒 Gated | AWS returns "not available for this account" |
| ⚪ No API yet | Announced, but nothing in the SDK to call |
| ❌ Broken | Fails for another reason |

Launches tested now: **Amazon Ergo** (⚠️ needs the `us.` inference profile; hidden reasoning eats small token limits), **Claude Managed Agents for Amazon Bedrock** (🔒 403 even on a Paid plan), **Bedrock Gateway** (⚪ no SDK operations yet), **Amplify Gen 3** (✅), **Nova 2 Lite** (✅).

## Architecture
```mermaid
flowchart LR
  S["EventBridge Scheduler<br/>daily 14:07 UTC"] --> L["Lambda probe runner<br/>Python 3.13 arm64"]
  L -->|"1 tiny call each"| P["New AWS launches<br/>Bedrock, Amplify Gen 3, CMA"]
  L -->|"only if status changed"| N["Bedrock Nova Micro<br/>plain-English line"]
  L --> D[("DynamoDB<br/>history + LATEST")]
  L -->|"cards.json"| B[("S3 private bucket")]
  B --> C["CloudFront<br/>OAC, 5-min cache"]
  V["Visitor"] --> A["Amplify Gen 3<br/>static site, Basic plan"]
  A -->|"fetch cards.json"| C
```

## AWS services and why
| Service | Why |
|---|---|
| EventBridge Scheduler | Runs probes once a day, no servers |
| Lambda | One function runs every probe with a least-privilege role (it can only call the 3 models + 2 read-only actions it needs) |
| Amazon Bedrock | The probes themselves (Ergo, Nova 2 Lite) + **Nova Micro** writes the plain-English line, **only when a status changes** |
| DynamoDB (on-demand) | Every result + a LATEST row per launch; $0 when idle |
| S3 (private) + CloudFront | Serves one `cards.json`. Visitors never trigger Lambda, DynamoDB or Bedrock, so a busy day can't spend credits |
| Amplify Gen 3 | Hosts the static site on the $0 Basic plan (pauses instead of billing). Built and deployed by Claude Code using the AWS Agent Toolkit `aws-amplify` skill |
| CloudWatch Logs | 7-day retention |

## Setup (your own account)
```bash
git clone https://github.com/Suju75/day-one-lab && cd day-one-lab
python3 -m venv .venv && .venv/bin/pip install boto3 "botocore[crt]"
.venv/bin/python -m unittest tests/test_probes.py        # 9 tests, no AWS calls
AWS_PROFILE=<your-profile> .venv/bin/python probes/run.py # run probes locally

# deploy the backend (once per account: npx cdk bootstrap)
rm -rf build/lambda && mkdir -p build/lambda && cp probes/run.py probes/explain.py lambda/handler.py build/lambda/ \
  && .venv/bin/pip install -q --target build/lambda boto3
cd infra && npm install && npx cdk deploy --profile <your-profile>

# deploy the site (aws-cli >= 2.43): point site/public/app.js at your CardsUrl output first
cd ../site && aws amplifygen3 create --name day-one-lab && aws amplifygen3 deploy -e production --prebuilt public
```
No secrets are needed: the Lambda uses its own IAM role, and the site has no backend.

## Measured results (all from [BUILD_LOG.md](BUILD_LOG.md))
| What | Result | Method |
|---|---|---|
| Probe accuracy | 5/5 statuses match manual checks | Ran locally (M1) and in Lambda (M2), compared to hand-run CLI calls |
| Explainer quality | 14/15 on 15 real error messages, **0 invented fixes** | Keyword grader + my own read of every line. The 1 "fail" was an outdated grader expectation; 1 minor overclaim noted |
| Explainer latency | p50 0.61 s / p95 0.85 s | 15 calls (small sample) |
| Credit rule | 2nd run made **0** AI calls | Lambda invoked twice; returns `explained` count |
| Lambda run | 4.2 s, 115 MB, billed 5.2 s | CloudWatch REPORT line, 1 run |
| Site deploy | ~4 s | `aws amplifygen3 deploy` output |
| Tests | 9/9 pass | `unittest`, fake AWS responses |

## Cost
- **Idle: ~$0/month.** Lambda (~39 GB-s/month vs 400,000 free), DynamoDB, EventBridge, CloudFront and Amplify Basic all sit inside free/flat-$0 allowances.
- **Bedrock: a few cents/month at most.** ~160 tokens/day for probes; Nova Micro runs only when a status changes (most days: 0 calls).
- **Per 1,000 visitors: ~$0.** Visitors read a cached static file only.
- Measured during the build: total spend before credits $0.00 (AWS Budget). Ergo per-token price wasn't published at build time, so its cost is computed from logged tokens, not guessed.

## Snags I hit (and fixes)
| What I saw | Why | Fix |
|---|---|---|
| Claude Managed Agents: 403 "not available for this account" | Preview gated for this account (not only the Free plan) | None yet; logged as 🔒 |
| `amazon.ergo-1.0` rejected for on-demand | Ergo is served through inference profiles | Use `us.amazon.ergo-1.0` |
| Ergo returned no text | Hidden reasoning used all 80 max tokens | maxTokens ≥ 600 |
| Lambda "ReservedConcurrentExecutions … below its minimum value of [10]" | New accounts have 10 concurrency and must keep all 10 unreserved | Dropped it; guard = daily schedule + 0 retries + no public trigger |
| AI explainer invented a fix | The model was asked to write the fix | Model only describes; code attaches the known fix word for word |
| boto3 couldn't read an `aws login` profile | Needs the CRT extra | `pip install "botocore[crt]"` |
| `aws amplifygen3` missing | aws-cli 2.42.3 too old | Upgrade to 2.43.7 |
| `amplifygen3 create` blocked | Needs IAM role creation; my build role has none on purpose | One-time create with an admin profile, deploys with the build role |

## What I'd do next
- Add launches as they ship (each one is a new probe + card + a "day one with X" post).
- A "status changed" feed (RSS) so people get pinged when a 🔒 becomes ✅.
- Re-test gated launches from a second, older account to see if account age matters.

---
Built by [Sujal Jethva](https://github.com/Suju75) · UT Dallas MSBA (AI) · Not affiliated with AWS. Results reflect one personal account.
