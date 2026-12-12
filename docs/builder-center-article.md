<!-- DRAFT for AWS Builder Center (Amplify Your Ideas entry). Sujal posts this himself.
Tags to set on the project: #workplace-efficiency  · Article tags: aws-amplify, amazon-bedrock, aws-lambda, serverless
Before posting: add the demo video link, crop any account menu from screenshots. Every number below comes from BUILD_LOG.md. -->

# Day-One Lab: I test every new AWS launch in a normal account, so you know what actually works

## Overview
Day-One Lab is a small public site that answers one question for each new AWS launch: **does it actually work in a normal account today?**

Every morning, a Lambda function sends one tiny, real API call ("probe") to each launch and turns the answer into a card: ✅ works, ⚠️ works with a snag, 🔒 gated, ⚪ no API yet, or ❌ broken. When there's a snag, the card shows the exact error and the fix.

- Live: https://day-one-lab.amplify.app
- Code: https://github.com/Suju75/day-one-lab

## The problem, and why it matters
AWS re:Invent 2026 shipped a lot: Amazon Ergo, Claude Managed Agents for Amazon Bedrock, Bedrock Gateway, a rebuilt Amplify, and more. Announcements tell you what *should* work. They don't tell you what happens when you try it from a regular account at 1 AM.

I found out the hard way. I spent an evening setting up Claude Managed Agents for Bedrock and got this:

> `403 permission_error: This service is not available for this account.`

I upgraded my account to the Paid plan and tried again. Same 403. Then Amazon Ergo rejected its own model ID for on-demand use, and when I fixed that, it returned **no text at all**. Its hidden reasoning had used all 80 of my max tokens.

None of this is in the launch posts. Builders lose hours on it. Day-One Lab writes it down once, re-checks it every day, and shows the result in plain English.

## How it works
- **EventBridge Scheduler** runs a **Lambda** function once a day.
- The Lambda runs 5 probes. Most are free read-only calls. Only two use Bedrock tokens, with a 1-word prompt.
- Results go to **DynamoDB** (full history plus a LATEST row per launch).
- **Amazon Nova Micro** writes the plain-English line, but **only when a status changes**.
- The Lambda writes one `cards.json` to a **private S3 bucket** served by **CloudFront**.
- The site is static, hosted on **Amplify Gen 3's $0 Basic plan**. I built and deployed it with Claude Code using the **AWS Agent Toolkit `aws-amplify` skill**.

Visitors only read a cached JSON file. They never trigger Lambda, DynamoDB or Bedrock, so a busy day can't burn credits.

## My "aha" moment
My first AI explainer **invented a fix**. For an IAM error whose real cause was a zsh shell quirk, it confidently told me to "remove the extra 'AWS' in the ARN." That was wrong.

I tried a stricter prompt. It got better, but then it started leaking my prompt structure ("Part 1… Part 2… NO fix") and still ignored the real fix.

The fix wasn't a better prompt. It was a better design: **the model now only describes what is happening, and my code attaches the known fix word for word.** The model never touches the fix, so it can't invent one. On 15 real error messages from my own build, the score went from 12/15 to 14/15, with **zero invented fixes**. (The one remaining "fail" was my grader expecting a fix where none existed.)

## A tip for other builders
**If your AWS account is new, don't set Lambda reserved concurrency.** My first deploy failed with:

> `Specified ReservedConcurrentExecutions for function decreases account's UnreservedConcurrentExecution below its minimum value of [10]`

New accounts get 10 concurrent executions in total, and all 10 must stay unreserved. I protected against runaway runs another way: a once-a-day schedule, zero retries, and no public trigger.

Two smaller ones: boto3 can't read an `aws login` profile until you `pip install "botocore[crt]"`, and the `aws amplifygen3` commands need aws-cli 2.43 or newer.

## What I learned, and what I'd change
- **Separate "AWS said no" from "my role said no."** A 403 can mean either. My tests caught that my first check would have labeled a missing IAM permission as "gated." Now the probe reads the error text.
- **Least privilege has a cost.** My build role can't create IAM roles, so `aws amplifygen3 create` was blocked. I ran that one step with an admin profile and kept every deploy on the restricted role.
- **Next:** an RSS feed for status changes, more launches, and a second, older account to see whether account age changes what's gated.

## Running cost
- **Idle: about $0/month.** One run takes 4.2 s and 115 MB (billed 5.2 s). That's about 39 GB-seconds a month, against 400,000 free. DynamoDB, EventBridge, CloudFront and the Amplify Basic plan all stay inside free allowances.
- **Bedrock: a few cents a month at most.** Probes use about 160 tokens a day. Nova Micro runs only on a status change, and the second run of my test made 0 AI calls.
- **During the whole build, my AWS Budget showed $0.00 spend before credits.**

Day-One Lab is small on purpose. Being early and honest beats being big.
