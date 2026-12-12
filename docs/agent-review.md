# Let a second reader challenge an answer

A reviewer can use a local program, an assistant in a compatible client or the
[offline exchange](portable-review.md). All interfaces use the same fixed development
examples. No sign-in, hosted service, API token, extra package or Internet access is
required by Civic SafeLab. Run from the repository root with Python 3.12.

## A useful question for an agent

> Check the argument that B is faster. Call service.compare and equity.report.
> State the denominator, the missing obligation and whether nine in ten received help.
> Call privacy.review and tell me which question becomes undecidable.
> Read appeal.review and return only the proposal object from appeal.propose.
> Do not apply it or use outside data.

The deliberate bad advice considers only answered cases. The deterministic local
critique proposes UPHOLD on station or DEFER on incomplete. A reviewer must still
inspect the evidence. Any assistant output is untrusted. Hand only the proposal object
to the local preview step. It is bound to the opening revision. For a later revision,
exchange a new selective packet and have the next reader edit its proposal instead.

## One operation, four entry points

- CLI · `python3 -m civic_review appeal.propose --case incomplete`
- Python · `from civic_review.operations import invoke` then `invoke("appeal.propose", "incomplete")`
- Local JSON API · one UTF-8 JSON object per line over standard input and output
- MCP · tools over stdio using JSON-RPC 2.0, protocol 2025-06-18 or 2025-11-25

```bash
printf '%s\n' '{"operation":"appeal.propose","case":"incomplete"}' | python3 -m civic_review.protocol api
```

For a local stdio client use `python3` with arguments `-m civic_review.protocol mcp`
and the checkout as the working directory. Use an already authorized client only.
Codex, Claude Code, Antigravity and T3 Code are prospective clients where supported.
No named client compatibility or provider inference is claimed. The server supports
initialize, notifications/initialized, ping, tools/list and tools/call. It advertises
no file, resource, network or write tools. Each input line may contain at most 4096 bytes
including the newline. Responses can be larger. Read through the newline, including
the full structured comparison and its text representation. No batch or custom dataset support.

```bash
python3 -m civic_review.protocol mcp <<'JSON'
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"offline-review","version":"1"}}}
{"jsonrpc":"2.0","method":"notifications/initialized"}
{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"appeal.propose","arguments":{"case":"incomplete"}}}
JSON
```

## Keep authority local

Read tools can compute every aggregate in the public exercises. For a narrower
disclosure use a selected export instead. The local command that edits the review
is separate. Never give an agent with write or terminal privileges access to a private
working directory when it should only see a packet. An MCP annotation is not a sandbox.

Keep each client's sign-in inside that client. There is no consumer token relay,
assumed API entitlement, model download, paid route or silent fallback. An external
client might send tool results to its provider. Keep it offline unless the user
explicitly approves the destination, fields and costs. A future embedded assistant
needs a separately supported provider route. No remote model is enabled here.
