import * as cdk from "aws-cdk-lib";
import { DayOneLabStack } from "../lib/stack";
const app = new cdk.App();
const stack = new DayOneLabStack(app, "DayOneLab", { env: { region: "us-west-2", account: process.env.CDK_DEFAULT_ACCOUNT } });
cdk.Tags.of(stack).add("project", "day-one-lab");
cdk.Tags.of(stack).add("owner", "sujal");
cdk.Tags.of(stack).add("env", "demo");
