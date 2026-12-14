Subject: Bedrock third-party models return "not available for this account" (new account restriction)

Hello,

My personal AWS account is on the Paid plan, in good standing, and has had active usage for about a month (Lambda, DynamoDB, S3, CloudFront, Amplify, Bedrock with Amazon Nova models).

Every third-party model I try on Amazon Bedrock in us-west-2 fails at runtime with:
AccessDeniedException: <model> is not available for this account. ... contact AWS Sales.

Affected models include anthropic.claude-haiku-5-5, anthropic.claude-sonnet-5-5, anthropic.claude-opus-5-5 and openai.gpt-6-astra (called through their us. inference profiles).

What I have already checked:
- get-foundation-model-availability: authorizationStatus AUTHORIZED, entitlement AVAILABLE, region AVAILABLE.
- The Anthropic first-time-use form is on file.
- I accepted the model agreement for anthropic.claude-haiku-5-5 (agreementAvailability is now AVAILABLE). The call still returns "not available for this account".
- Amazon models (Nova Micro, Nova 2 Lite, Ergo) and openai.gpt-oss-20b work normally, so credentials and IAM are fine.
- The Claude Sonnet 5.5 on-demand TPM quota (L-94A31E46) is still 0 after an earlier increase request was closed.

Could you please remove the new-account restriction on third-party Bedrock models for this account, or tell me what I need to do to qualify? My use is small, personal development and testing (a few calls per day).

Thank you,
Sujal Jethva
