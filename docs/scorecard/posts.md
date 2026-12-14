# re:Invent 2026 scorecard — posts (DRAFTS, post Tue Dec 15 morning)
Numbers below are from the Dec 13 run. Re-check them against Tuesday's run before posting.
Image: docs/scorecard/day-one-lab-scorecard.png

---------------------------------------------------------------------
## LinkedIn (Sujal posts himself, with the image)

I tested 35 new AWS launches from re:Invent 2026 season in a normal AWS account. Here's what actually works.

✅ 18 work as announced
⚠️ 4 work, but with a snag you only find by calling them
🔒 9 are gated for a normal account
⚪ 4 were announced with no API you can call yet

The 3 that surprised me most:
• GPT-6 on Amazon Bedrock is listed as ACTIVE, but the real call returns "not available for this account."
• Amazon Nova Act has no us-west-2 endpoint. It only works in us-east-1.
• AWS Device Farm announced iOS simulators. Only Android emulators are listed so far.

How I tested: one small, real API call per launch from a brand-new personal account (created Dec 11, 2026, Paid plan) in us-west-2, every day. No screenshots of docs, just what the API actually returns. Every card shows the exact error and the fix.

Live tracker (updates daily): https://day-one-lab.amplify.app
Code: https://github.com/Suju75/day-one-lab

If your account gets a different result on any of these, tell me. I'll add it to the card.

#AWS #reInvent #AmazonBedrock #CloudComputing #BuildInPublic

---------------------------------------------------------------------
## Reddit r/aws (Sujal posts himself; flair: discussion)
Title: I called 35 re:Invent 2026 launches from a normal account. 18 work, 9 are gated, 4 have no API yet.

Body:
I wanted to know which re:Invent launches you can actually use on day one, so I made one small real API call to each from a brand-new personal account (created Dec 11, 2026, Paid plan) (us-west-2). Results:

- 18 work as announced
- 4 work with a snag
- 9 gated for this account
- 4 announced, no API in the SDK yet

Things that tripped me up:
- **GPT-6 on Bedrock:** get-foundation-model says ACTIVE and there's a us. inference profile, but Converse returns "not available for this account". Same for Claude Haiku/Sonnet/Opus 5.5 on my account. Amazon models and gpt-oss work fine. Accepting the model agreement didn't help, so I think it's an account-level restriction on newer third-party models. I have a support case open.
- **Nova Act:** no endpoint in us-west-2. Create the client in us-east-1.
- **Aurora database branching (preview):** DescribeBranches says "not available in this region" everywhere I tried except us-east-2.
- **Device Farm virtual devices:** 2 Android emulators listed, no iOS simulators yet.
- **EC2:** C9gn, M9i, C9a, U8inh and Mac M6 aren't offered to my account in us-west-2, us-east-1 or us-east-2. P7-Rubin needs a Capacity Blocks limit a new account doesn't have.

Full list with the exact errors: https://day-one-lab.amplify.app (it re-runs daily). Code is on GitHub if you want to check how each probe works: https://github.com/Suju75/day-one-lab

Is anyone seeing different results on an older or enterprise account? Especially the Bedrock third-party models.

---------------------------------------------------------------------
## Hacker News (Sujal posts himself)
Title: Show HN: I call every new AWS launch from a normal account to see what works
URL: https://day-one-lab.amplify.app

First comment (Sujal):
AWS announces a lot at re:Invent, but "available" often means something different for a small account. Day-One Lab makes one small real API call per launch every day from a brand-new personal account (created Dec 11, 2026) and shows works / snag / gated / no API, with the exact error and fix. Of 35 launches this season: 18 work, 4 have a snag, 9 are gated, 4 have no API yet. The most surprising one: GPT-6 on Bedrock is listed ACTIVE but returns "not available for this account". It's a Lambda + DynamoDB + a static page; code is here: https://github.com/Suju75/day-one-lab. Happy to answer questions.

---------------------------------------------------------------------
## X / Twitter thread (Sujal posts himself, image on tweet 1)
1/ I tested 35 new AWS launches from re:Invent 2026 in a normal account.
18 work. 4 have a snag. 9 are gated. 4 have no API yet.
Here's what the announcements don't tell you 🧵

2/ GPT-6 on Amazon Bedrock is listed ACTIVE.
The real call: "not available for this account."

3/ Amazon Nova Act has no us-west-2 endpoint. Create the client in us-east-1.

4/ Device Farm announced iOS simulators. Only Android emulators are listed so far.

5/ Aurora database branching only answers in us-east-2.
P7-Rubin needs a Capacity Blocks limit a new account doesn't have.

6/ Every card shows the exact error + fix, re-tested daily:
https://day-one-lab.amplify.app
Code: https://github.com/Suju75/day-one-lab

---------------------------------------------------------------------
## Builder Center (article, cover = scorecard image)
Title: re:Invent 2026 scorecard: I called 35 new launches from a normal AWS account
Description: 18 work, 4 have a snag, 9 are gated and 4 have no API yet. Here's what the announcements don't tell you, with the exact error and fix for each.
Tags: reinvent, amazon-bedrock, aws-amplify
Body: use the r/aws body, with an extra line at the top linking the two earlier articles.
