"""Edge-case tests with fake AWS responses — no real calls, $0."""
import os, sys, unittest, urllib.error
from unittest import mock
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "probes"))
import botocore
import run

def client_error(code, msg="boom"):
    return botocore.exceptions.ClientError({"Error": {"Code": code, "Message": msg}}, "Converse")

class Scrub(unittest.TestCase):
    def test_removes_account_ids_and_arns(self):
        raw = "role arn:aws:iam::123456789012:role/X failed for account 123456789012"
        out = run.scrub(raw)
        self.assertNotIn("123456789012", out); self.assertNotIn("arn:aws", out)
    def test_keeps_short_numbers(self):
        self.assertIn("403", run.scrub("HTTP 403 after 1424 ms"))

class Runner(unittest.TestCase):
    def test_happy_path_nova(self):
        fake = {"output": {"message": {"content": [{"text": "OK."}]}},
                "usage": {"inputTokens": 5, "outputTokens": 2}, "stopReason": "end_turn"}
        with mock.patch.object(run.S, "client") as c:
            c.return_value.converse.return_value = fake
            row = run.run_one("nova-2-lite")
        self.assertEqual(row["status"], "works"); self.assertEqual(row["out_tokens"], 2)
    def test_wrong_model_id_is_broken(self):  # edge 1
        with mock.patch.object(run.S, "client") as c:
            c.return_value.converse.side_effect = client_error("ValidationException", "The provided model identifier is invalid.")
            row = run.run_one("nova-2-lite")
        self.assertEqual(row["status"], "broken"); self.assertEqual(row["error_code"], "ValidationException")
    def test_throttling_is_retry_later_not_broken(self):  # edge 2
        with mock.patch.object(run.S, "client") as c:
            c.return_value.converse.side_effect = client_error("ThrottlingException")
            row = run.run_one("nova-2-lite")
        self.assertEqual(row["status"], "retry_later")
    def test_reasoning_only_reply_is_broken(self):  # edge 3: text None (all tokens spent thinking)
        fake = {"output": {"message": {"content": [{"reasoningContent": {"redactedContent": b"x"}}]}},
                "usage": {"inputTokens": 5, "outputTokens": 20}, "stopReason": "max_tokens"}
        with mock.patch.object(run.S, "client") as c:
            c.return_value.converse.return_value = fake
            row = run.run_one("nova-2-lite")
        self.assertEqual(row["status"], "broken"); self.assertIsNone(row["text"])
    def test_network_timeout_cma_is_broken_with_scrubbed_error(self):  # failure case
        with mock.patch.object(run.urllib.request, "urlopen", side_effect=urllib.error.URLError("timed out")):
            row = run.run_one("claude-managed-agents-bedrock")
        self.assertEqual(row["status"], "broken"); self.assertIn("timed out", row["error"])
    def test_cma_403_is_gated(self):
        err = urllib.error.HTTPError("u", 403, "Forbidden", {}, None)
        err.read = lambda: b'{"error":{"message":"This service is not available for this account (123456789012)"}}'
        with mock.patch.object(run.urllib.request, "urlopen", side_effect=err):
            row = run.run_one("claude-managed-agents-bedrock")
        self.assertEqual(row["status"], "gated"); self.assertNotIn("123456789012", row["error"])

class CmaIamDeny(unittest.TestCase):
    def test_iam_403_is_broken_not_gated(self):
        err = urllib.error.HTTPError("u", 403, "Forbidden", {}, None)
        err.read = lambda: b'{"message":"User is not authorized to perform: bedrock:ListAnthropicAgents"}'
        with mock.patch.object(run.urllib.request, "urlopen", side_effect=err):
            row = run.run_one("claude-managed-agents-bedrock")
        self.assertEqual(row["status"], "broken")

class Batch2(unittest.TestCase):
    def test_list_probe_works(self):
        with mock.patch.object(run.S, "client") as c:
            c.return_value.list_agent_contexts.return_value = {"items": []}
            self.assertEqual(run.run_one("aws-context")["status"], "works")
    def test_our_iam_deny_is_broken_not_gated(self):
        with mock.patch.object(run.S, "client") as c:
            c.return_value.list_agent_contexts.side_effect = client_error(
                "AccessDeniedException", "User: x is not authorized to perform: context:ListAgentContexts (preview)")
            self.assertEqual(run.run_one("aws-context")["status"], "broken")
    def test_service_gate_is_gated(self):
        with mock.patch.object(run.S, "client") as c:
            c.return_value.list_portals.side_effect = client_error(
                "AccessDeniedException", "This service is not available for this account 123456789012")
            row = run.run_one("api-gateway-api-portal")
        self.assertEqual(row["status"], "gated"); self.assertNotIn("123456789012", row["error"])
    def test_gpt6_not_available_is_gated(self):
        with mock.patch.object(run.S, "client") as c:
            c.return_value.converse.side_effect = client_error(
                "AccessDeniedException", "openai.gpt-6-astra is not available for this account.")
            self.assertEqual(run.run_one("openai-gpt-6-on-bedrock")["status"], "gated")
    def test_no_api_when_sdk_has_no_service(self):
        with mock.patch.object(run.S, "get_available_services", return_value=["ec2", "quicksight"]):
            self.assertEqual(run.run_one("aws-quick-docs")["status"], "no_api")

class Batch3(unittest.TestCase):
    def test_ec2_family_offered_here_works(self):
        with mock.patch.object(run.S, "client") as c:
            c.return_value.describe_instance_type_offerings.return_value = {"InstanceTypeOfferings": [{"InstanceType": "t9g.micro"}]}
            self.assertEqual(run.run_one("ec2-t9g")["status"], "works")
    def test_ec2_family_nowhere_is_gated(self):
        with mock.patch.object(run.S, "client") as c:
            c.return_value.describe_instance_type_offerings.return_value = {"InstanceTypeOfferings": []}
            self.assertEqual(run.run_one("ec2-c9gn")["status"], "gated")
    def test_devicefarm_android_only_is_snag(self):
        with mock.patch.object(run.S, "client") as c:
            c.return_value.list_devices.return_value = {"devices": [
                {"name": "Google Pixel 11 Emulator", "platform": "ANDROID", "type": "VIRTUAL"},
                {"name": "Apple iPhone 14", "platform": "IOS", "type": "PHONE"}]}
            row = run.run_one("device-farm-virtual-devices")
        self.assertEqual(row["status"], "snag"); self.assertIn("iOS simulators", row["fix"])
    def test_aurora_branching_other_region_is_snag(self):
        with mock.patch.object(run.S, "client") as c:
            c.return_value.describe_branches.side_effect = [
                client_error("InvalidAction", "DescribeBranches is not available in this region."), {}]
            self.assertEqual(run.run_one("aurora-database-branching")["status"], "snag")
    def test_p7_limit_is_gated(self):
        with mock.patch.object(run.S, "client") as c:
            c.return_value.describe_capacity_block_offerings.side_effect = client_error(
                "CapacityBlockDescribeLimitExceeded", "Your existing service limits are not sufficient")
            self.assertEqual(run.run_one("ec2-p7-rubin")["status"], "gated")

if __name__ == "__main__":
    unittest.main(verbosity=2)
