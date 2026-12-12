"""Offline newline JSON API and a read-only subset of MCP over standard I/O."""
import json
import sys

from .arguments import Parser
from .exchange import MAX_BYTES, decode
from .operations import CASES, READS, invoke

VERSIONS = ("2025-11-25", "2025-06-18")
HELP = {
    "challenge.replay": "Check a prior fictional appeal against the current group and a control.",
    "service.compare": "Inspect aggregate obligations in three equal-cost fictional plans.",
    "equity.report": "Compare each fictional group with plan A, including unknown outcomes.",
    "privacy.review": "Review the information lost by grouping invented minutes.",
    "appeal.review": "Challenge a deliberately misleading mean-only recommendation.",
    "appeal.propose": "Suggest an inert appeal edit for a fresh fictional exercise.",
}


def api(obj):
    if type(obj) is not dict or set(obj) - {"operation", "case"}:
        raise ValueError("invalid call")
    return invoke(obj.get("operation"), obj.get("case", "station"))


def _tool(name):
    return {
        "name": name, "description": HELP[name],
        "inputSchema": {"type": "object", "additionalProperties": False,
                        "properties": {"case": {"type": "string", "enum": list(CASES),
                                                 "default": "station"}}},
        "annotations": {"readOnlyHint": True, "openWorldHint": False,
                        "destructiveHint": False, "idempotentHint": True},
    }


def _error(number, code, message):
    return {"jsonrpc": "2.0", "id": number, "error": {"code": code, "message": message}}


class Session:
    def __init__(self):
        self.state = "new"

    def handle(self, request):
        if (type(request) is not dict or request.get("jsonrpc") != "2.0"
                or type(request.get("method")) is not str):
            return _error(None, -32600, "Invalid request")
        method = request["method"]
        params = request.get("params", {})
        if "id" not in request:
            if (method == "notifications/initialized" and self.state == "starting"
                    and type(params) is dict):
                self.state = "ready"
            return None
        number = request["id"]
        if type(number) not in (str, int):
            return _error(None, -32600, "Invalid id")
        if (type(params) is not dict
                or set(request) - {"jsonrpc", "id", "method", "params"}):
            return _error(number, -32602, "Invalid parameters")
        params = {k: v for k, v in params.items() if k != "_meta"}
        if method == "ping":
            answer = {}
        elif method == "initialize" and self.state == "new":
            version = params.get("protocolVersion")
            if (type(version) is not str or type(params.get("clientInfo")) is not dict
                    or type(params.get("capabilities")) is not dict):
                return _error(number, -32602, "Invalid handshake")
            answer = {"protocolVersion": version if version in VERSIONS else VERSIONS[0],
                      "capabilities": {"tools": {"listChanged": False}},
                      "serverInfo": {"name": "civic-review", "version": "1.0.0"}}
            self.state = "starting"
        elif self.state != "ready":
            return _error(number, -32002, "Initialization required")
        elif method == "tools/list":
            if params:
                return _error(number, -32602, "No additional pages")
            answer = {"tools": [_tool(name) for name in READS]}
        elif method == "tools/call":
            args = params.get("arguments", {})
            if (set(params) - {"name", "arguments"} or type(args) is not dict
                    or set(args) - {"case"}):
                return _error(number, -32602, "Invalid arguments")
            try:
                data = invoke(params.get("name"), args.get("case", "station"))
            except ValueError:
                return _error(number, -32602, "Unknown tool or exercise")
            answer = {"content": [{"type": "text", "text": json.dumps(data, sort_keys=True)}],
                      "structuredContent": data, "isError": False}
        else:
            return _error(number, -32601, "Unknown method")
        return {"jsonrpc": "2.0", "id": number, "result": answer}


def serve(mode, source, sink):
    session = Session()
    while line := source.readline(MAX_BYTES + 1):
        if len(line) > MAX_BYTES:
            while line and not line.endswith(b"\n"):
                line = source.readline(MAX_BYTES + 1)
            line = b""
        try:
            request = decode(line)
            response = session.handle(request) if mode == "mcp" else api(request)
        except (ValueError, RecursionError):
            response = (_error(None, -32700, "Parse error") if mode == "mcp"
                        else {"error": "REFUSED"})
        if response is not None:
            print(json.dumps(response, sort_keys=True, allow_nan=False), file=sink, flush=True)


if __name__ == "__main__":
    parser = Parser(description=__doc__)
    parser.add_argument("mode", choices=("api", "mcp"))
    serve(parser.parse_args().mode, sys.stdin.buffer, sys.stdout)
