# OrderPulse MCP server

This server exposes read-only tools for the OrderPulse API. It does not depend on a specific AI product.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
python server.py
```

Use an MCP-compatible test client or the official SDK test utilities. Keep STDIO output clean: log to stderr and never print application messages to stdout.
