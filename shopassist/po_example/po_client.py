"""CLIENT (the vendor's program). Starts the OEM server and uses its tools.
Run:  python po_client.py
"""
import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER = StdioServerParameters(
    command=sys.executable,
    args=[str(Path(__file__).parent / "po_server.py")],
)


async def call(session, tool, **args):
    print(f"[CLIENT] -> send tool call: {tool} {args}", flush=True)
    result = await session.call_tool(tool, args)
    data = json.loads(result.content[0].text)
    print(f"[CLIENT] <- got reply: {json.dumps(data)}\n", flush=True)


async def main():
    async with stdio_client(SERVER) as (read, write):
        async with ClientSession(read, write) as session:
            print("[CLIENT] server started, sending handshake")
            await session.initialize()
            tools = await session.list_tools()
            print("[CLIENT] server offers:", [t.name for t in tools.tools], "\n")

            print("=== Vendor ACME looks at its purchase orders ===\n")
            await call(session, "list_purchase_orders", vendor_id="V-ACME")
            await call(session, "get_purchase_order",
                       vendor_id="V-ACME", po_number="PO-1001")

            print("=== ACME tries to read BOLT's order (must be refused) ===\n")
            await call(session, "get_purchase_order",
                       vendor_id="V-ACME", po_number="PO-2001")

            print("=== ACME acknowledges PO-1001, then tries again ===\n")
            await call(session, "acknowledge_purchase_order",
                       vendor_id="V-ACME", po_number="PO-1001")
            await call(session, "acknowledge_purchase_order",
                       vendor_id="V-ACME", po_number="PO-1001")


asyncio.run(main())
