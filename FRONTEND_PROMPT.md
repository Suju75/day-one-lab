# Frontend build — run this in Claude Code (needed for the hackathon's Agent Toolkit proof)

## One-time setup (Terminal, ~3 min)
1. `brew upgrade awscli`            # 2.42.3 → 2.43.x, adds `aws amplifygen3`
2. `aws configure agent-toolkit`     # wizard: pick Claude Code, accept default AWS skills
3. DONE by Claude (Dec 12, 3:40 AM): `aws agent-toolkit add-skill --skill-name aws-amplify --agent claude-code --region us-east-1` (aws-cli upgraded to 2.43.7; step 1 also done)
4. `aws agent-toolkit list-installed-skills`   # SCREENSHOT this (proof #1)

## Then in Claude Code (cd ~/projects/day-one-lab/site && claude)
Paste:
> Using the AWS Amplify skill from the Agent Toolkit, build a static single-page site for "Day-One Lab — every new AWS launch, tested for real".
> Data: fetch https://d202ep2rjaz9ph.cloudfront.net/cards.json (fields: launch, status, explanation, tested_at, status_since, latency_ms).
> One card per launch. Status badge: works=✅ green, snag=⚠️ amber, gated=🔒 grey, no_api=⚪ light grey, broken=❌ red.
> Show "last tested X hours ago" and "status since <date>". Header line: the account_note from the JSON.
> Plain, fast, mobile-friendly, no framework needed (or Vite if the skill prefers). No backend, no database, no auth.
> Deploy with `aws amplifygen3 deploy` on the Basic ($0) plan, AWS profile `personal`, region us-west-2. Tags: project=day-one-lab, owner=sujal, env=demo.
> Never put account IDs or ARNs in the page.
SCREENSHOT the moment Claude Code loads the Amplify skill (proof #2) and the deploy output with the live URL (proof #3).
