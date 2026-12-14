## GPT-6 is listed on Amazon Bedrock. My normal account can't call it.

I run a small daily tracker, Day-One Lab, that makes one tiny real call to each new AWS launch from a normal account and records what actually happens. On Dec 12 I added 14 re:Invent 2026 launches. Two results are worth knowing before you plan around them.

**1. OpenAI GPT-6 on Bedrock: 🔒 gated**
`bedrock get-foundation-model` shows `openai.gpt-6-astra` as **ACTIVE**, and there's a `us.openai.gpt-6-astra` inference profile. But the actual call returns `AccessDeniedException: ... is not available for this account`, and the message points to AWS Sales. So the model shows as active, but this account can't call it. That's not the same as available.

**2. Amazon Nova Act: ⚠️ works, with a snag**
The client fails in us-west-2 with `Could not connect to the endpoint URL`. The service only has an endpoint in **us-east-1**.
Fix: create the client with `region_name="us-east-1"`.

**Also from today's batch**
- ✅ Works from day one: AWS Context, Lambda Web Functions, Lambda MicroVMs, Lambda Core runtimes, API Portal, Continuum, DevOps/Ops Agent, IAM Credential Broker, Neptune Graph Sessions
- ⚪ No API in the SDK yet: AWS Greenlight, Quick Docs, Project C2

**Caveat:** these results come from one brand-new personal account (created Dec 11, 2026, Paid plan) in us-west-2, tested Dec 12, 2026. Older or enterprise accounts may see something different. If yours does, tell me in the comments and I'll note it on the card.

Live tracker (refreshes daily): https://day-one-lab.amplify.app
Code: https://github.com/Suju75/day-one-lab
