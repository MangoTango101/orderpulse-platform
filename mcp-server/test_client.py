"""Minimal MCP client: lists the server's tools and calls each one."""
import asyncio
import os
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main(order_id: str) -> None:
    params = StdioServerParameters(
        command=sys.executable,
        args=["server.py"],
        env={**os.environ, "ORDER_API": "http://localhost:8088/api/orders"},
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            print("=== TOOLS EXPOSED ===")
            for tool in tools.tools:
                print(f"\n{tool.name}: {tool.description}")
                print(f"  input schema: {tool.input_schema}")

            print("\n=== list_orders ===")
            result = await session.call_tool("list_orders", {})
            print(str(result.content[0].text)[:300])

            print("\n=== get_order ===")
            result = await session.call_tool("get_order", {"order_id": order_id})
            print(str(result.content[0].text)[:300])


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
