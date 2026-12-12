<!-- DRAFT for LinkedIn. Sujal posts this himself. Attach docs/demo.gif or the video. -->
AWS re:Invent shipped a pile of new launches this month. I tried them from a normal account, and a lot of them didn't just work.

🔒 Claude Managed Agents for Bedrock: 403 "not available for this account", even after upgrading to the Paid plan.
⚠️ Amazon Ergo: its normal model ID is rejected, and its hidden reasoning ate my whole 80-token limit, so it returned no text.

So I built Day-One Lab: every new AWS launch, tested for real, every day.

A Lambda function sends one tiny real call to each launch every morning. Amazon Nova Micro turns the result into one plain-English line, but only when something changes. The site runs on Amplify Gen 3's $0 plan. Idle cost is about zero.

The best lesson: my first AI explainer made up a fix. Better prompts didn't solve it. A better design did: the model only describes the error, and code attaches the real fix word for word. On 15 real errors: 14/15, zero invented fixes.

Live: https://day-one-lab.amplify.app
Code: https://github.com/Suju75/day-one-lab

#AWS #AmazonBedrock #Serverless
