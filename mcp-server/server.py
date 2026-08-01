import asyncio
import json
import os
from urllib.request import urlopen
from mcp.server import MCPServer

mcp = MCPServer("orderpulse")
ORDER_API = os.getenv("ORDER_API", "http://localhost:8088/api/orders")


def _read_json(url: str) -> dict | list:
    with urlopen(url, timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


@mcp.tool()
async def get_order(order_id: str) -> dict:
    """Return one order by ID from the OrderPulse API."""
    return await asyncio.to_thread(_read_json, f"{ORDER_API}/{order_id}")


@mcp.tool()
async def list_orders() -> list[dict]:
    """Return all current orders from the OrderPulse API."""
    result = await asyncio.to_thread(_read_json, ORDER_API)
    return result if isinstance(result, list) else [result]


if __name__ == "__main__":
    mcp.run(transport="stdio")
