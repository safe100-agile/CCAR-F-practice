"""Send ONE tool call to the PO server from the terminal.

  python po_call.py                                   list the tools
  python po_call.py list_purchase_orders vendor_id=V-ACME
  python po_call.py get_purchase_order vendor_id=V-ACME po_number=PO-1001
  python po_call.py get_purchase_order vendor_id=V-ACME po_number=PO-2001

Each run starts the server, makes the call, prints the reply and stops
the server. (So a status change, like an acknowledge, is not kept.)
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


async def main(tool, args):
    async with stdio_client(SERVER) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            if tool is None:
                for t in (await session.list_tools()).tools:
                    params = ", ".join(t.input_schema.get("properties", {}))
                    print(f"{t.name}({params})")
                return
            result = await session.call_tool(tool, args)
            print(json.dumps(json.loads(result.content[0].text), indent=2))


if __name__ == "__main__":
    tool = sys.argv[1] if len(sys.argv) > 1 else None
    try:
        args = dict(a.split("=", 1) for a in sys.argv[2:])
    except ValueError:
        sys.exit("Give arguments as name=value, e.g. vendor_id=V-ACME")
    asyncio.run(main(tool, args))
