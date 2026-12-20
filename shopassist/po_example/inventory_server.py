"""SECOND MCP SERVER (OEM). Shows a vendor the OEM's stock of the parts
that vendor supplies, so the vendor can see what is running low.
A vendor sees only its own parts. Prints nothing: it waits for a client."""
import sys
from mcp.server import MCPServer
from inventory_data import INVENTORY

server = MCPServer("oem-inventory")


def trace(msg):
    print(f"      [INVENTORY SERVER] {msg}", file=sys.stderr, flush=True)


def view(part_number, p):
    return {"part_number": part_number, "name": p["name"],
            "on_hand": p["on_hand"], "reorder_level": p["reorder_level"],
            "below_reorder_level": p["on_hand"] < p["reorder_level"]}


@server.tool()
def list_part_stock(vendor_id: str) -> dict:
    """List the OEM's stock level of every part this vendor supplies,
    and whether each part is below its reorder level."""
    trace(f"received call: list_part_stock vendor={vendor_id}")
    parts = [view(n, p) for n, p in INVENTORY.items()
             if p["vendor_id"] == vendor_id]
    return {"found": bool(parts), "parts": parts}


@server.tool()
def get_part_stock(vendor_id: str, part_number: str) -> dict:
    """Get the OEM's stock level of one part supplied by this vendor."""
    trace(f"received call: get_part_stock vendor={vendor_id} part={part_number}")
    p = INVENTORY.get(part_number)
    if p is None or p["vendor_id"] != vendor_id:
        return {"found": False,
                "message": "No such part for this vendor."}
    return {"found": True, **view(part_number, p)}


if __name__ == "__main__":
    server.run(transport="stdio")
