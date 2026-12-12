import * as cdk from "aws-cdk-lib";
import { Construct } from "constructs";
import * as ddb from "aws-cdk-lib/aws-dynamodb";
import * as lambda from "aws-cdk-lib/aws-lambda";
import * as iam from "aws-cdk-lib/aws-iam";
import * as logs from "aws-cdk-lib/aws-logs";
import * as scheduler from "aws-cdk-lib/aws-scheduler";
import * as targets from "aws-cdk-lib/aws-scheduler-targets";
import * as s3 from "aws-cdk-lib/aws-s3";
import * as cloudfront from "aws-cdk-lib/aws-cloudfront";
import * as origins from "aws-cdk-lib/aws-cloudfront-origins";

export class DayOneLabStack extends cdk.Stack {
  constructor(scope: Construct, id: string, props?: cdk.StackProps) {
    super(scope, id, props);
    const { region, account } = cdk.Stack.of(this);

    // On-demand table: pay per request, $0 when idle. Demo data, so it is removed with the stack.
    const table = new ddb.Table(this, "Results", {
      partitionKey: { name: "pk", type: ddb.AttributeType.STRING },
      sortKey: { name: "sk", type: ddb.AttributeType.STRING },
      billingMode: ddb.BillingMode.PAY_PER_REQUEST,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });

    // Private bucket: only CloudFront can read it (no public bucket, no Block Public Access changes).
    const site = new s3.Bucket(this, "PublicData", {
      blockPublicAccess: s3.BlockPublicAccess.BLOCK_ALL,
      enforceSSL: true,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
      autoDeleteObjects: true,
    });
    const cors = new cloudfront.ResponseHeadersPolicy(this, "Cors", {
      corsBehavior: { accessControlAllowOrigins: ["*"], accessControlAllowMethods: ["GET", "HEAD"],
        accessControlAllowHeaders: ["*"], accessControlAllowCredentials: false, originOverride: true },
    });
    const cdn = new cloudfront.Distribution(this, "DataCdn", {
      defaultBehavior: {
        origin: origins.S3BucketOrigin.withOriginAccessControl(site),
        viewerProtocolPolicy: cloudfront.ViewerProtocolPolicy.REDIRECT_TO_HTTPS,
        allowedMethods: cloudfront.AllowedMethods.ALLOW_GET_HEAD,
        cachePolicy: cloudfront.CachePolicy.CACHING_OPTIMIZED,
        responseHeadersPolicy: cors,
      },
      priceClass: cloudfront.PriceClass.PRICE_CLASS_100,
    });

    const logGroup = new logs.LogGroup(this, "ProbeLogs", {
      retention: logs.RetentionDays.ONE_WEEK,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });

    const fn = new lambda.Function(this, "ProbeRunner", {
      runtime: lambda.Runtime.PYTHON_3_13,
      architecture: lambda.Architecture.ARM_64,
      handler: "handler.handler",
      code: lambda.Code.fromAsset("../build/lambda"),
      memorySize: 256,
      timeout: cdk.Duration.seconds(90),
      // New accounts have only 10 concurrency and must keep all 10 unreserved, so no reservedConcurrentExecutions.
      // Runaway protection instead: once-a-day schedule, zero retries, no public trigger.
      retryAttempts: 0,
      logGroup,
      environment: { TABLE_NAME: table.tableName, DATA_BUCKET: site.bucketName },
    });
    table.grantReadWriteData(fn);
    site.grantPut(fn, "cards.json"); // write ONE file only

    // Least privilege: only the two models we probe (cross-region profiles route to us-* regions).
    fn.addToRolePolicy(new iam.PolicyStatement({
      actions: ["bedrock:InvokeModel"],
      resources: [
        `arn:aws:bedrock:${region}:${account}:inference-profile/us.amazon.ergo-1.0`,
        `arn:aws:bedrock:${region}:${account}:inference-profile/us.amazon.nova-2-lite-v1:0`,
        "arn:aws:bedrock:us-*::foundation-model/amazon.ergo-1.0",
        "arn:aws:bedrock:us-*::foundation-model/amazon.nova-2-lite-v1:0",
        // explainer model (runs only on status change)
        `arn:aws:bedrock:${region}:${account}:inference-profile/us.amazon.nova-micro-v1:0`,
        "arn:aws:bedrock:us-*::foundation-model/amazon.nova-micro-v1:0",
      ],
    }));
    // Claude Managed Agents: read-only list, never create.
    fn.addToRolePolicy(new iam.PolicyStatement({
      actions: ["bedrock:ListAnthropicAgents"],
      resources: [`arn:aws:bedrock:${region}:${account}:project/*`],
    }));
    // Amplify Gen 3: read-only list.
    fn.addToRolePolicy(new iam.PolicyStatement({ actions: ["amplifygen3:ListApps"], resources: ["*"] }));
    // Batch 2 (Dec 12): read-only list calls only. No create/update/delete anywhere.
    fn.addToRolePolicy(new iam.PolicyStatement({
      actions: [
        "context:ListAgentContexts", "lambda:ListWebFunctions", "lambda:ListManagedMicrovmImages",
        "lambda:ListRuntimes", "apiportal:ListPortals", "continuum:ListEnvironments",
        "aidevops:ListAgentSpaces", "credentialbroker:ListCredentialProviderPools",
        "neptune-graph:ListGraphs", "nova-act:ListWorkflowDefinitions",
      ],
      resources: ["*"],
    }));
    // Batch 3 (Dec 12): read-only describe/list calls only.
    fn.addToRolePolicy(new iam.PolicyStatement({
      actions: [
        "elasticloadbalancing:ListProxies", "assurance:ListEnvironments", "bedrock-agentcore:ListAgentRuntimes",
        "athena:ListEngineVersions", "rds:DescribeBranches", "devicefarm:ListDevices",
        "ecr-public:DescribePremiumRepositories", "ec2:DescribeVirtualEdgeNetworkGateways",
        "ec2:DescribeInstanceTypeOfferings", "ec2:DescribeCapacityBlockOfferings",
      ],
      resources: ["*"],
    }));
    // GPT-6 probe: one tiny call (currently returns "not available for this account").
    fn.addToRolePolicy(new iam.PolicyStatement({
      actions: ["bedrock:InvokeModel"],
      resources: [
        `arn:aws:bedrock:${region}:${account}:inference-profile/us.openai.gpt-6-astra`,
        "arn:aws:bedrock:us-*::foundation-model/openai.gpt-6-astra",
      ],
    }));

    // Once a day (credit rule). 14:00 UTC = 8 AM Dallas.
    new scheduler.Schedule(this, "Daily", {
      schedule: scheduler.ScheduleExpression.cron({ minute: "7", hour: "14" }),
      target: new targets.LambdaInvoke(fn, { retryAttempts: 0, maxEventAge: cdk.Duration.minutes(10) }),
    });

    new cdk.CfnOutput(this, "TableName", { value: table.tableName });
    new cdk.CfnOutput(this, "CardsUrl", { value: `https://${cdn.distributionDomainName}/cards.json` });
    new cdk.CfnOutput(this, "FunctionName", { value: fn.functionName });
  }
}
