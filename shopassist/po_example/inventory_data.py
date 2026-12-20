"""DATA: the OEM's stock of parts it buys from vendors.
No MCP, no logic, just records."""

INVENTORY = {
    "BRK-220": {"vendor_id": "V-ACME", "name": "brake pad", "on_hand": 120, "reorder_level": 300},
    "BRK-310": {"vendor_id": "V-ACME", "name": "rotor", "on_hand": 450, "reorder_level": 150},
    "BRK-400": {"vendor_id": "V-ACME", "name": "caliper", "on_hand": 30, "reorder_level": 40},
    "FAS-010": {"vendor_id": "V-BOLT", "name": "bolt M8", "on_hand": 9000, "reorder_level": 5000},
}
