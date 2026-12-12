import json
import subprocess
import sys
import unittest

from civic_review.operations import READS, invoke


def message(method, number=1, **params):
    return {"jsonrpc": "2.0", "method": method, "id": number, "params": params}


HELLO = message("initialize", protocolVersion="2025-06-18", capabilities={},
                clientInfo={"name": "client", "version": "1"})
READY = {"jsonrpc": "2.0", "method": "notifications/initialized"}


def client(mode, messages):
    wire = "".join((m if isinstance(m, str) else json.dumps(m)) + "\n" for m in messages)
    proc = subprocess.run([sys.executable, "-m", "civic_review.protocol", mode],
                          input=wire, capture_output=True, text=True, timeout=8)
    if proc.returncode or proc.stderr or "secret" in proc.stdout:
        raise AssertionError("unexpected process output")
    return list(map(json.loads, proc.stdout.splitlines()))


class ProtocolTests(unittest.TestCase):
    def test_full_session_and_callable_parity(self):
        calls = [message("tools/call", i, name=name, arguments={"case": "incomplete"})
                 for i, name in enumerate(READS, 3)]
        hello, tools, *results = client("mcp", [HELLO, READY, message("tools/list", 2), *calls])
        self.assertEqual(hello["result"]["protocolVersion"], "2025-06-18")
        specs = tools["result"]["tools"]
        self.assertEqual({t["name"] for t in specs}, set(READS))
        self.assertIn("appeal.propose", READS)
        self.assertTrue(all(t["annotations"]["readOnlyHint"] for t in specs))
        self.assertEqual(len(results), len(READS))
        for name, response in zip(READS, results):
            result = response["result"]
            self.assertEqual(result["structuredContent"], invoke(name, "incomplete"))
            self.assertEqual(json.loads(result["content"][0]["text"]), result["structuredContent"])

    def test_unsupported_and_premature_requests(self):
        call = message("tools/call", name="privacy.review", arguments={})
        errors = client("mcp", [call, HELLO, call, READY,
                                message("tools/call", name="appeal.apply", arguments={}),
                                message("tools/call", name="privacy.review",
                                        arguments={"person_id": "secret"}),
                                message("resources/read", uri="secret"),
                                {"jsonrpc": "2.0", "method": "tools/call", "params": {}},
                                message("ping", 9)])
        self.assertEqual(len(errors), 7)
        for idx in (0, 2, 3, 4, 5):
            self.assertIn("error", errors[idx])
        self.assertEqual(errors[-1]["result"], {})

    def test_local_json_no_implicit_writes(self):
        inputs = [{"operation": name, "case": "station"} for name in READS]
        bad = [{"operation": "apply"}, {"operation": "appeal.review", "file": "secret"},
               {"operation": "service.compare", "case": ["secret"]}, None, "{" * 1600,
               '{"operation":"secret","operation":"appeal.review"}', "secret" * 2500]
        outputs = client("api", bad + inputs)
        self.assertEqual(len(outputs), len(bad) + len(inputs))
        for error in outputs[:len(bad)]:
            self.assertEqual(error, {"error": "REFUSED"})
        self.assertEqual(outputs[len(bad):], [invoke(k) for k in READS])

    def test_agent_proposal_is_inert_and_replayable(self):
        from civic_review.appeals import new, preview
        response = invoke("appeal.propose")
        self.assertIn("disposition", preview(new(), response["proposal"])["changes"])
        self.assertEqual(invoke("appeal.review")["outcome"], "OPEN")
        self.assertEqual(response["proposal"]["change"], "UPHOLD")
        self.assertEqual(invoke("appeal.propose", "incomplete")["proposal"]["change"], "DEFER")

    def test_large_outbound_comparison_does_not_break_framing(self):
        call = message("tools/call", 2, name="service.compare", arguments={})
        _, response, pong = client("mcp", [HELLO, READY, call, message("ping", 3)])
        self.assertGreater(len(json.dumps(response, separators=(",", ":")).encode()), 4096)
        self.assertEqual(response["result"]["structuredContent"], invoke("service.compare"))
        self.assertEqual(pong["result"], {})
