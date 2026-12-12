# Day-One Lab — 60–75 sec demo script (hackathon video must be < 3 min)

Record: screen (QuickTime → New Screen Recording) + your voice. Crop out any AWS console account menu/IDs.

| Time | Screen | Say (simple English) |
|---|---|---|
| (old slideshow script, replaced by live recording — see docs/video/) 0–8 s | https://day-one-lab.amplify.app — point at the 🔒 Claude Managed Agents card | "AWS launched Claude Managed Agents on Bedrock 11 days ago. I tried it. My account gets a 403. This site tells you that before you lose an evening." |
| 8–20 s | Point at Amazon Ergo ⚠️ card | "Amazon Ergo works, but with a snag: the normal model ID fails, and its hidden reasoning eats small token limits. The card shows the exact fix." |
| 20–32 s | Open the cards.json URL | "Every morning a Lambda function sends one tiny real call to each new launch and writes the result here." |
| 32–45 s | README architecture diagram on GitHub | "EventBridge runs it daily. Results go to DynamoDB. Nova Micro writes the plain-English line, but only when a status changes, so most days it costs nothing." |
| 45–55 s | BUILD_LOG snags table | "The best bug: my first AI explainer invented a fix. So the model now only describes the error, and code attaches the real fix, word for word. Zero invented fixes in my 15-error test." |
| 55–70 s | Back to the site | "Idle cost is about zero. Visitors only read a cached file, so even a busy day can't burn credits. Day-One Lab. Every new AWS launch, tested for real." |
