"""MCP client: the calling program.
It starts mcp_server.py, asks which tools it offers, and calls them.
Run:  python mcp_client.py
"""
import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER = StdioServerParameters(command=sys.executable, args=["mcp_server.py"])

CALLS = [
    ("lookup_order", {"order_id": "ORD-12345678"}),
    ("lookup_order", {"order_id": "ORD-00000000"}),
    ("start_return", {"order_id": "ORD-12345678"}),
    ("start_return", {"order_id": "ORD-87654321"}),
]


async def main():
    async with stdio_client(SERVER) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("Server offers:", [t.name for t in tools.tools], "\n")
            for name, args in CALLS:
                result = await session.call_tool(name, args)
                print(f"{name}({args['order_id']})")
                print(result.content[0].text, "\n")


asyncio.run(main())
