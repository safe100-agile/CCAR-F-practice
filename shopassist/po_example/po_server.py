"""SERVER (runs at the OEM). Offers purchase-order tools to vendors.
The key rule: a vendor may only see its OWN purchase orders.
It prints nothing: it waits for a client. Test it with po_client.py."""
import json
import sys
from pathlib import Path
from mcp.server import MCPServer
from po_data import PURCHASE_ORDERS

server = MCPServer("oem-purchase-orders")
CALL_LOG = Path(__file__).parent / "po_calls.jsonl"


def trace(msg):
    """Show the flow in the terminal. Goes to stderr: stdout is reserved
    for the MCP messages, so a print() there would break the protocol."""
    print(f"      [SERVER] {msg}", file=sys.stderr, flush=True)


def log(tool, vendor_id, po_number=None):
    trace(f"received call: {tool} vendor={vendor_id} po={po_number}")
    with open(CALL_LOG, "a") as f:
        f.write(json.dumps({"tool": tool, "vendor_id": vendor_id,
                            "po_number": po_number}) + "\n")


def total(po):
    return round(sum(l["qty"] * l["unit_price"] for l in po["lines"]), 2)


def own_po(vendor_id, po_number):
    """The PO if it exists AND belongs to this vendor, else None.
    A vendor asking for someone else's PO gets the same answer as
    for a PO that does not exist, so it cannot probe other vendors."""
    po = PURCHASE_ORDERS.get(po_number)
    trace(f"[DATA] read {po_number}: "
          f"{'missing' if po is None else 'owner=' + po['vendor_id']}")
    if po is None or po["vendor_id"] != vendor_id:
        trace(f"vendor check FAILED for {vendor_id}")
        return None
    trace(f"vendor check OK for {vendor_id}")
    return po


@server.tool()
def list_purchase_orders(vendor_id: str) -> dict:
    """List the purchase orders placed with this vendor:
    PO number, status, due date and total value."""
    log("list_purchase_orders", vendor_id)
    trace("[DATA] scan all POs, keep those of this vendor")
    orders = [
        {"po_number": n, "status": p["status"],
         "due_date": p["due_date"], "total": total(p)}
        for n, p in PURCHASE_ORDERS.items() if p["vendor_id"] == vendor_id
    ]
    return {"found": bool(orders), "purchase_orders": orders}


@server.tool()
def get_purchase_order(vendor_id: str, po_number: str) -> dict:
    """Get the full detail of one purchase order of this vendor,
    including every line (part, quantity, unit price)."""
    log("get_purchase_order", vendor_id, po_number)
    po = own_po(vendor_id, po_number)
    if po is None:
        return {"found": False,
                "message": "No purchase order with this number for this vendor."}
    return {"found": True, "po_number": po_number, "total": total(po), **po}


@server.tool()
def acknowledge_purchase_order(vendor_id: str, po_number: str) -> dict:
    """Vendor confirms it accepts an open purchase order."""
    log("acknowledge_purchase_order", vendor_id, po_number)
    po = own_po(vendor_id, po_number)
    if po is None:
        return {"found": False,
                "message": "No purchase order with this number for this vendor."}
    if po["status"] != "open":
        return {
            "isError": True,
            "errorCategory": "business",
            "isRetryable": False,
            "customerMessage": f"This purchase order is already {po['status']}.",
            "developerMessage": f"status={po['status']}, expected open",
        }
    po["status"] = "acknowledged"
    return {"acknowledged": True, "po_number": po_number}


if __name__ == "__main__":
    server.run(transport="stdio")
