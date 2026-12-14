# BUILD_LOG — Day-One Lab (append-only)

- 2026-12-12 DECISION: Project = Day-One Lab. Rejected (already exist): LP "Bar Raiser" scorer (Amazon Resume Optimizer, Edesy, FinalRound), PR/FAQ generator, repo→launch-post (Shipmate, WhatDidIBuild, Code Tweet), Bedrock leaderboard (Artificial Analysis), AI hackathon judge (DoraHacks, Devfolio). Rejected HackOdds: Devpost ToS Section 4 bans automated scraping.
- 2026-12-12 ERROR: CMA POST /agents → 403 permission_error "This service is not available for this account" (Paid plan, us-west-2, model us.anthropic.claude-sonnet-4-6).
- 2026-12-12 ERROR: Converse amazon.ergo-1.0 → ValidationException "on-demand throughput isn't supported. Retry ... inference profile".
- 2026-12-12 FIX: use inference profile us.amazon.ergo-1.0 → works.
- 2026-12-12 ERROR: Ergo maxTokens=80 → text null (all 80 output tokens spent on hidden reasoning).
- 2026-12-12 FIX: maxTokens=600 → answer returned.
- 2026-12-12 METRIC: Ergo one call: 79 in / 254 out tokens, latencyMs 1665 (single run, n=1 — small sample).
- 2026-12-12 DECISION: profile `personal` → role sujal-build (PowerUser + IAM read-only + assume cdk-*), not root.

## Snags
| What I saw | Why | Fix |
|---|---|---|
| CMA 403 "not available for this account" | preview gated for this account (not only Free plan) | none yet; AWS Sales form |
| Ergo on-demand ID rejected | Ergo only served via inference profiles | use us.amazon.ergo-1.0 |
| Ergo returned no text | reasoning tokens used up maxTokens | raise maxTokens (≥600) |
| zsh ate "u" in "$A:user" | zsh `:u` modifier | use ${A} |
| boto3 can't read `aws login` profile | needs CRT extra | pip install "botocore[crt]" |
| Lambda reserved concurrency rejected | new accounts: 10 total, all must stay unreserved | drop it; guard with schedule + 0 retries |
| AI explainer invented fixes | model was asked to write the fix | code attaches known fix verbatim; model only describes |
| amplifygen3 create blocked | needs IAM role creation; build role has none | one-time create with admin, deploys with sujal-build |
| Bedrock Gateway: nothing to call | gated preview, no SDK ops yet | mark no_api, re-check daily |
- 2026-12-12 DECISION: credit budget rule — probes once/day, explainer only on status change (Nova Micro), prefer $0 probes; target < $0.10/month.
- 2026-12-12 ERROR: boto3 with profile→admin (aws login session) → MissingDependencyException "Using the login credential provider requires ... botocore[crt]"; follow-on InfiniteLoopConfigError.
- 2026-12-12 FIX: pip install "botocore[crt]" in .venv.
- 2026-12-12 METRIC: M1 first full run (n=1 each): CMA gated 403 (305 ms, GET /agents read-only); Bedrock Gateway no_api (boto3 1.44.23 has no gateway ops); Amplify Gen 3 works (ListApps, 0 apps, 430 ms); Ergo snag (73 in / 35 out tokens, 1424 ms); Nova 2 Lite works (53 in / 3 out, 705 ms). Total AI tokens this run: 126 in / 38 out.
- 2026-12-12 FIX: tests caught a fake 403 message that didn't match the real one; CMA probe now separates "gated" (body says "not available for this account") from IAM-deny 403 (= broken). 9/9 tests pass.
- 2026-12-12 DECISION: Lambda asset bundles boto3 1.44.23 (built-in Lambda boto3 may not know amplifygen3). Asset 33 MB.
- 2026-12-12 TIMING: cdk bootstrap (admin) 58 s.
- 2026-12-12 ERROR: cdk deploy → Lambda CREATE_FAILED "Specified ReservedConcurrentExecutions for function decreases account's UnreservedConcurrentExecution below its minimum value of [10]".
- 2026-12-12 FIX: new account Lambda concurrency quota is 10 and all 10 must stay unreserved → removed reservedConcurrentExecutions; runaway guard = daily schedule + retryAttempts 0 + maxEventAge 10 min + no public trigger.
- 2026-12-12 DECISION: deleted empty ROLLBACK_COMPLETE stack DayOneLab (all resources already DELETE_COMPLETE) with Sujal's OK, then redeployed.
- 2026-12-12 TIMING: cdk deploy (2nd try) 62.85 s.
- 2026-12-12 METRIC: M2 live check (Lambda invoke, n=1): all 5 statuses match M1 — ergo snag 1402 ms, nova-2-lite works 515 ms, CMA gated 214 ms, amplify-gen3 works 197 ms, bedrock-gateway no_api. Rows written to DynamoDB (history + LATEST).
- 2026-12-12 METRIC: explainer eval v1 (Nova Micro, model writes line + fix): keyword 12/15; human review 12/15 — 1 hallucinated fix (#10 "remove the extra AWS"), 1 wrong cause (#4 "too low"), 1 invented fix (#8 "contact support").
- 2026-12-12 METRIC: eval v2 (stricter prompt): 13/15; model leaked prompt structure ("Part 1/Part 2"), still ignored known_fix on #10.
- 2026-12-12 DECISION: model writes ONLY "what is happening" (≤18 words); code appends the known fix verbatim → model can never invent/distort a fix.
- 2026-12-12 METRIC: eval v3: 14/15 (the 1 fail = outdated grader expecting a fix where none was given). Human review: 0 invented fixes; 1 minor overclaim (#11 "has not yet been ingested" vs error's "might not"). Latency p50 0.61 s / p95 0.85 s over 15 calls (small sample). Tokens 1,182 in / 207 out for all 15.
- 2026-12-12 METRIC: M3 live: invoke #1 explained 3 cards (315 in / 41 out tokens), invoke #2 explained 0 → credit rule verified. "works" cards use a fixed line (no AI call).
- 2026-12-12 DECISION: no Amplify Gen 3 database (Basic plan pauses a backend after 7 idle days and won't auto-wake). Site stays static; data = cards.json in a PRIVATE S3 bucket served by CloudFront (OAC). Visitors never trigger Lambda/DynamoDB/Bedrock.
- 2026-12-12 TIMING: cdk deploy with new CloudFront distribution 216.83 s.
- 2026-12-12 METRIC: public check: cards.json HTTP 200, cache-control max-age=300, 5 cards, 0 IDs/ARNs (grep), direct S3 URL → 403, CORS header present when Origin sent. Lambda run made 0 AI calls (no status change).
- 2026-12-12 ERROR: aws-cli 2.42.3 has no `amplifygen3` commands (needed for `aws amplifygen3 deploy`); brew offers 2.43.7.
- 2026-12-12 FIX: brew upgrade awscli 2.42.3 → 2.43.7 → `aws amplifygen3` available.
- 2026-12-12 ERROR: `aws agent-toolkit search-skills` → NoRegion "You must specify a region". FIX: pass --region us-east-1.
- 2026-12-12 DECISION: installed Agent Toolkit skill `aws-amplify` into Claude Code; frontend will be built + deployed by Claude Code using that skill (hackathon proof).
- 2026-12-12 ERROR: headless Claude Code run → "Failed to authenticate: this login reached its time limit". FIX: Sujal ran `claude auth login`.
- 2026-12-12 DECISION: frontend built by Claude Code (headless) using Agent Toolkit skill aws-amplify (log: proof/claude-code-amplify-run.jsonl shows it reading SKILL.md + references first). Plain HTML/CSS/JS in site/public, 10.6 KB, 0 IDs/ARNs.
- 2026-12-12 ERROR: `aws amplifygen3 create` blocked — needs iam:CreateRole/AttachRolePolicy/PassRole/GetRole; sujal-build has no IAM write (by design). Nothing was created.
- 2026-12-12 METRIC: local check: page loads live cards.json from CloudFront, renders 5 cards correctly (screenshot).
- 2026-12-12 DECISION: with Sujal's OK, ran `aws amplifygen3 create --name day-one-lab` once with profile admin (creates app + roles; Basic $0 plan). amplify.jsonc has no IDs.
- 2026-12-12 TIMING: `aws amplifygen3 deploy --prebuilt public` with profile personal (sujal-build): preview 4.0 s, production 3.9 s. No extra IAM needed for deploys.
- 2026-12-12 METRIC: LIVE https://day-one-lab.amplify.app → HTTP 200, renders 5 live cards from CloudFront in Chrome, 0 console errors.
- 2026-12-12 COST: AWS Budget actual spend (before credits) $0.00; Free Tier credits $160 (was $120 at session start — API doesn't say why; likely "explore services" onboarding credits). All Day-One Lab resources tagged project=day-one-lab (Lambda x2, DynamoDB, S3, logs, CloudFormation, CloudFront). Amplify Gen 3 app not tagged (CLI has no tag option seen). Nothing unused to remove. Parked: claude-managed-agents stack + ECR image (kept per Launch Sprint rule 4).
- 2026-12-12 DECISION: README, docs/demo.gif (6 frames, Chrome), docs/demo-script.md, docs/builder-center-article.md (~870 words), docs/linkedin-post.md drafted from this log.
- 2026-12-12 METRIC: secret scan before push: gitleaks (staged) no leaks; grep 5 hits = templates/placeholders only, 0 real IDs. Raw Claude Code log contains the account ID → only a redacted copy is committed.
- 2026-12-12 DECISION: GitHub repo Suju75/day-one-lab created PRIVATE and pushed. Going public waits for Sujal's OK.
- 2026-12-12 FIX: README Mermaid showed 'Unable to render rich display' on GitHub → quoted all node/edge labels.
- 2026-12-12 DECISION: with Sujal's OK, final scan (gitleaks full history: no leaks; 0 real 12-digit IDs; no address/personal email) → repo made PUBLIC; homepage + topics set.
- 2026-12-12 ERROR: GitHub README Mermaid shows "Unable to render rich display" in headless Chrome screenshots. Quoting labels didn't change headless; real Chrome renders it fine → headless-only (GitHub draws Mermaid in an iframe).
- 2026-12-12 DECISION: demo video = 75 s captioned MP4, no voice (Sujal's choice): 9 shots (site, CMA card, Ergo card, cards.json, diagram, explainer lesson, snags table, cost, end card). ffmpeg encode 15 s, 9.6 MB, 720p30. docs/day-one-lab-demo.mp4.
- 2026-12-12 DECISION: Builder Center article draft created in Sujal's account (title, description, 808-word body via Markdown paste, cover image, 5 tags: amazon-bedrock, aws-amplify, aws-lambda, serverless, amazon-dynamodb). NOT published.
- 2026-12-12 ERROR: browser `type` into Builder Center dropped letters in title/description ("norml", "ne", "etry"). Pasted body was intact. FIX: set field values directly (form_input) → preview verified correct.
- 2026-12-12 DECISION: LinkedIn post typed into composer, text verified complete. NOT posted. Hackathon "Join" left for Sujal (accepting contest rules).
- 2026-12-12 ERROR: live recording take 1: region 1280x800 on a 1512x982-pt screen (too small), Terminal bounds applied to the wrong window (another session visible), Claude app visible at the end, f-string quoting crash, Chrome "controlled by automated test software" bar. Take deleted.
- 2026-12-12 FIX: helpers moved to docs/video/fmt.py; zsh `print -rn --` (typed hyphens were dropped); dry run without recording + full-screen window test first; Safari instead of Chrome.
- 2026-12-12 ERROR: take 2: Terminal window lookup by bounds failed (macOS set y=33 not 25) → demo never ran. Take deleted. FIX: track window by id; abort + delete if demo doesn't start in 4 s.
- 2026-12-12 DECISION: take 3 used. Raw screen recording trimmed at 54 s (before windows close), top strip cropped (menu bar, Safari toolbar), raw file deleted. Captions + end card added. Final docs/day-one-lab-demo.mp4: 67.3 s, 1920x1136, 2.1 MB (replaces the slideshow version).
- 2026-12-12 DECISION: Sujal prefers the slideshow version → docs/day-one-lab-demo.mp4 restored to the 75 s captioned slideshow (main, linked in article). Live recording kept as docs/day-one-lab-live-demo.mp4.
- 2026-12-12 FIX: slideshow end slide now says 'Built by Sujal Jethva' (credit was missing).
- 2026-12-12 DECISION: Builder Center article PUBLISHED (Sujal's OK): https://builder.aws.com/content/3NMtZlu7AQvUz1yay3ZzPPWDhbb/day-one-lab-i-test-every-new-aws-launch-in-a-normal-account-so-you-know-what-actually-works (no inline photos yet; can be added by editing).
- 2026-12-12 METRIC: old CMA article at check time: 35 likes, 22 comments; 2 were questions (abdennour, Alok Debnath), both answered.
- 2026-12-12 ERROR: Sonnet 5.5 cross-region TPM quota request (filed Dec 11) → CASE_CLOSED; applied value still 0.

## 2026-12-12 — SHIP: hackathon submission
- DECISION: joined "Amplify Your Ideas" (user OK) and published Day-One Lab as the project.
- Project page: https://builder.aws.com/project/3NNNM7RGJo7gUihJ9WKKGFt0lA8/day-one-lab-every-new-aws-launch-tested-for-real
- Fields: live URL, repo, video, article, Agent Toolkit proof link, cover image, tags #workplace-efficiency + #aws-amplify. The agent-toolkit tag didn't stick (only 2 tags saved).
- The site's pre-publish checks (broken links, malicious links, profanity) passed. "Published successfully" shown.

## 2026-12-12 — Batch 2: 5 → 19 launches
- DECISION: added 14 re:Invent 2026 launches. 13 are $0 read-only list calls or SDK checks; 1 (GPT-6) is a tiny model call.
- FINDING: GPT-6 on Bedrock is listed ACTIVE with an inference profile, but the call returns "not available for this account" → gated. (I first guessed "profile snag" from metadata; the real call proved otherwise.)
- FINDING: Nova Act has no us-west-2 endpoint; works in us-east-1 → snag with fix.
- FINDING: Greenlight, Quick Docs, Project C2 have no SDK service yet → no_api.
- TESTS: 14/14 (5 new: list works, our-IAM-deny = broken, service gate = gated, GPT-6 gated, no_api).
- DEPLOY: IAM-only change + code. Live invoke 200. 19 cards, no IDs/ARNs. Explainer ran 5× (436 in / 72 out tokens).
- COST: still ~$0/month; daily run adds ~14 list calls (free) + 1 refused GPT-6 call (no tokens billed).

## 2026-12-12 08:40 — Batch 3: 19 → 36 launches (scorecard step 1 of 3)
- Added 17 re:Invent 2026 launches, all $0 read-only describe/list calls (EC2 offerings, list/describe ops).
- New findings: Aurora DB branching only in us-east-2 (snag); Device Farm lists 2 Android emulators but no iOS simulators though both were announced (snag); P7-Rubin blocked by Capacity Blocks limit (gated); EC2 at the edge API in SDK but rejected (gated); C9gn / M9i / C9a / U8inh / Mac M6 not offered to this account in us-west-2, us-east-1, us-east-2 (gated).
- Live run: 36 cards — works 19, gated 9, snag 4, no_api 4, broken 0. No IDs/ARNs. Explainer ran 9× (765 in / 144 out tokens).
- Tests 19/19. Deploy: IAM read-only additions + code.
- Note for scorecard: Nova 2 Lite isn't a re:Invent 2026 launch — exclude it from the re:Invent totals.

## 2026-12-13 01:00 CT — Scheduled publish: blocked
- Scheduled 1 AM run opened the draft; title/body/tags verified unchanged (incl. "On Dec 12" fix).
- Publish click was blocked by auto mode (posting publicly under Sujal's name). Not retried another way.
- Draft stays ready under Your drafts; Sujal to click Publish.
- 01:04 CT: Sujal said "Publish". Published. Site checks passed (links, malicious links, profanity, title, description). "You're live!" shown.
- Live: https://builder.aws.com/content/3NNPaLbLwNiOjN1D5zuL9kRitfa/gpt-6-is-listed-on-amazon-bedrock-my-normal-account-cant-call-it

## 2026-12-13 01:20 CT — Bedrock third-party models blocked: diagnosis + support case
- Tested: Claude Haiku/Sonnet/Opus 5.5, Fable 5.1, Opus 5, GPT-6 astra/luna, GPT-5.6 → all "not available for this account". Nova Micro, Nova 2 Lite, gpt-oss-20b work.
- Availability API: AUTHORIZED / entitlement AVAILABLE / region AVAILABLE, but agreement NOT_AVAILABLE. Anthropic FTU form on file.
- DECISION (Sujal OK): accepted the Bedrock agreement for anthropic.claude-haiku-5-5 → agreement AVAILABLE, call still blocked. So it's an account-level restriction.
- Opened AWS Support case 179714644200503 (Account and billing → Account → Other Account Issues, General question, web/email). Status: Work in progress. Text in docs/support-case-bedrock-access.md.

## 2026-12-14 00:45 CT — Scorecard step 2 of 3
- Scorecard image built from the Dec 13 run: 35 re:Invent-season launches (Nova 2 Lite excluded) → 18 works, 4 snag, 9 gated, 4 no API. docs/scorecard/day-one-lab-scorecard.png (+ scorecard.py to regenerate).
- Platform drafts written: docs/scorecard/posts.md (LinkedIn, r/aws, HN Show HN, X thread, Builder Center). Every claim checked against probe results.
- Also: replied to Alok Debnath's question on the CMA article (support gave no reason; account-level block). AWS case 179714644200503 still unassigned; Haiku/Sonnet 5.5/GPT-6 still blocked on Dec 14 retest.

## 2026-12-14 00:55 CT — Bedrock block: AWS's real answer found + public correction
- ERROR (mine): told Alok publicly "no reason given" without reading the old quota case. FIX: read case 179705355900635 — AWS's automated reply says access "may depend on ... account history, and usage patterns", "unable to approve at this time", "subject to change automatically as time passes". Posted a correction reply under Alok's thread (+ answered his timeline question: none yet).
- Posted update on case 179714644200503 (still Unassigned). Reply form on an existing case offers Web or Phone only, no chat.
- Conclusion: third-party Bedrock models are an account-history gate on AWS's side; nothing in settings fixes it.

## 2026-12-14 01:00 CT — Account-age correction
- ERROR (mine): I'd described the account as "~1-month-old" (site note, README, SPEC, GPT-6 article caveat, scorecard, drafts, support case). IAM credential report: root created 2026-12-11T23:32:20Z → the account is ~2 days old.
- FIX: site account_note, README, SPEC, scorecard.py, posts.md, post-gpt6 draft now say "brand-new personal account (created Dec 11, 2026, Paid plan)". Deployed + invoked; S3 cards.json verified.
- This also explains the Bedrock block: AWS's reply cites account history.
