# OrderPulse MCP server

Exposes read-only tools over the Model Context Protocol so an AI assistant can
query OrderPulse orders. Not tied to any specific assistant product.

## Tools

| Tool | Input | Returns |
|---|---|---|
| `list_orders` | none | every current order |
| `get_order` | `order_id: str` | one order, or an error if unknown |

The JSON input schema is generated from the Python type hints, and the tool
description comes from the docstring. Both are part of the interface a model
reads, not just documentation:
## Run

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e .
ORDER_API=http://localhost:8088/api/orders python server.py
```

The server communicates over STDIO and will appear to hang. That is correct:
it is blocked waiting for a client on stdin. It has no HTTP endpoint.

## Test

```bash
python test_client.py <order-id>
```

`test_client.py` starts the server as a subprocess, performs the MCP
handshake, lists the advertised tools with their schemas, calls both, and
shuts the server down.

## STDIO discipline

stdout carries the protocol. A single stray print corrupts the message stream
and the client fails to parse the response. All diagnostics must go to stderr.

Verified: `grep -n "print(" server.py` returns nothing, and running the server
with empty stdin produces no stdout output.

## Security posture

Both tools are read-only. There is no create, update, or delete, so a
compromised or confused client cannot modify state. That is a real mitigation
but not a substitute for the controls below.

Before any remote deployment this needs:

- **Authentication** — the server trusts whoever connects to it
- **Authorization** — `list_orders` returns every order in the system with no
  per-caller scoping, so one customer's data is visible to any caller. This is
  the most serious gap.
- **Input validation** — `order_id` is interpolated into a URL unchecked
- **Rate limiting** — an unbounded `list_orders` is trivially abusable
- **Audit logging** — nothing records which tool was called, by whom, with
  what arguments

## Dependency note

Requires `mcp>=2.0.0`. The `Tool` model uses `input_schema` (snake case); older
examples using `inputSchema` will fail with an AttributeError.
