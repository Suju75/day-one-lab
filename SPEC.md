# Day-One Lab — SPEC v1 (Dec 12, 2026) — STATUS: awaiting Sujal's approval

## Problem
AWS announces dozens of launches (re:Invent 2026 alone: Ergo, Claude Managed Agents, Bedrock Gateway, Amplify Gen 3...).
Announcements say what *should* work. Builders waste hours finding out what *actually* works in a normal account:
gated previews, wrong model IDs, hidden quotas, surprise costs. AWS's own "Capabilities by Region" shows availability, not reality.

## Who it's for
AWS builders, students and AWS Community Builders who want to try a new launch on day one without burning an evening
(real example: Sujal lost a night to CMA's "not available for this account" 403).

## Demo moment (first 10 seconds)
Open the site → a wall of launch cards. "Claude Managed Agents for Bedrock — 🔒 GATED: 403 'not available for this account',
even on Paid plan. Last tested 2h ago." Next card: "Amazon Ergo — ⚠️ WORKS WITH SNAG: on-demand ID fails, use us.amazon.ergo-1.0;
reasoning eats small max-token limits. 1.7 s, 254 output tokens." Every status re-checked automatically once a day.

## Inputs → outputs
- Input: a "probe" per launch = one cheap, real API call (e.g. Converse with 50 tokens, a list/describe call, an empty create that should 403).
- Output per launch: status (✅ works / ⚠️ snag / 🔒 gated / ❌ broken), exact error text (trimmed, no IDs), the fix, latency,
  measured cost of the probe, last-tested time, history of status changes ("went from 🔒 to ✅ on Jan 9").
- Each card links to a short write-up (Builder Center post = the Day-One Lab post series).

## AWS services (simplest version that works)
| Service | Why |
|---|---|
| EventBridge Scheduler | runs probes once a day (no servers) |
| Lambda (Python) | one function runs all probes, uses least-privilege role per probe |
| DynamoDB (on-demand) | stores probe results + history (free tier: 25 GB) |
| Amazon Bedrock (Ergo / Nova) | the AI probes themselves; plus a small model writes the plain-English "what this means" line from the raw error |
| AWS Amplify (Gen 3, $0 plan) | hosts the public site; required by the Amplify Your Ideas hackathon |
| CloudWatch Logs (7-day expiry) | debugging only |
Infra as code: CDK (TypeScript) for backend, Amplify for frontend. Region us-west-2. Profile `personal` (role sujal-build).

## Monthly cost estimate (ESTIMATE — verify at M2)
- Idle: ~$0 (Lambda, DynamoDB, EventBridge, Amplify $0 plan all inside free usage).
- CREDIT BUDGET RULE (Sujal, Dec 12): keep credit use minimal — $120 must cover many projects.
- Probes: once/day. Prefer $0 probes (list calls, "does the API exist" checks). AI probes: tiny prompt, ~300 tokens.
- AI explainer (Nova Micro) runs ONLY when a card's status changes, never on every run.
- Target: < $0.10/month. Ergo price not yet confirmed → log real tokens and compute.
- Per 1,000 visitors: ~$0 (static site, reads are cached; no AI runs triggered by visitors).
- Rule: no probe runs on a visitor's click. Visitors only read stored results → a viral day cannot spend money.

## Out of scope (v1)
User accounts, user-submitted probes, probing paid-by-the-hour services (Bedrock provisioned throughput, EC2, OpenSearch,
NAT, AgentCore sessions that bill runtime). Those get a one-time manual test + written card, never a scheduled probe.

## Risks
- A probe accidentally creates a billable resource → every probe is reviewed, tagged, and must be read-only or fail-before-create; daily cost check.
- Leaking account IDs/ARNs in stored error text → scrub 12-digit numbers and arn:aws strings before saving.
- "Gated" may depend on account age/plan → each card says "tested in a brand-new (Dec 11, 2026) Paid-plan personal account".
- Hackathon rules: needs Agent Toolkit Amplify-skill proof, live URL, repo, <3 min video, 500+ word article, category tag
  (#workplace-efficiency). Deadline Jan 15, 2027 11:59 PM PST. Overlaps BUAN 6312 final.
- Amplify Gen 3 is 12 days old → itself a Day-One Lab card; fall back to Amplify Hosting if the $0 plan has a blocker.

## Milestones
M1 Local: probe runner on Mac, 5 real probes (Ergo, Nova 2 Lite, CMA, Bedrock Gateway, Amplify Gen 3), results to JSON. Eval: statuses match manual checks.
M2 Deployed: Lambda + EventBridge + DynamoDB live; cost check.
M3 AI: plain-English explainer line per error; eval on 15 real error messages.
M4 Polish: Amplify site, README, diagram, demo GIF.
SHIP → TELL: Builder Center article (hackathon entry) + LinkedIn.
