"""DATA: the OEM's purchase orders. No MCP, no logic, just records.
In a real system this would be the OEM's ERP / database."""

PURCHASE_ORDERS = {
    "PO-1001": {
        "vendor_id": "V-ACME",
        "status": "open",
        "due_date": "2026-12-20",
        "lines": [
            {"part": "BRK-220 brake pad", "qty": 500, "unit_price": 12.50},
            {"part": "BRK-310 rotor", "qty": 200, "unit_price": 48.00},
        ],
    },
    "PO-1002": {
        "vendor_id": "V-ACME",
        "status": "acknowledged",
        "due_date": "2027-01-15",
        "lines": [{"part": "BRK-400 caliper", "qty": 100, "unit_price": 95.00}],
    },
    "PO-2001": {
        "vendor_id": "V-BOLT",
        "status": "open",
        "due_date": "2026-12-28",
        "lines": [{"part": "FAS-010 bolt M8", "qty": 10000, "unit_price": 0.12}],
    },
}
