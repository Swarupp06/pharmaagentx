import json
from backend.app.agent.tools import check_inventory_tool


def run_safety_check(medicine_name: str, quantity: int):
    """
    Safety Agent:
    - Validates stock availability
    - Prevents unsafe ordering
    - Uses inventory tool as source of truth
    """

    if not medicine_name or quantity <= 0:
        return False, "Invalid medicine details."

    # Normalize input
    medicine_name = medicine_name.strip()

    # Call inventory tool
    result = check_inventory_tool.run({
        "medicine_name": medicine_name
    })

    try:
        data = json.loads(result)
    except Exception:
        return False, "Inventory check failed."

    status = data.get("status")

    if status == "NOT_FOUND":
        return False, f"{medicine_name} not found in inventory."

    if status == "OUT_OF_STOCK":
        return False, f"{medicine_name} is out of stock."

    if status == "IN_STOCK":
        available = data.get("available_quantity", 0)

        if available < quantity:
            return False, f"Only {available} units available. Insufficient stock."

        return True, "Safety check passed."

    return False, "Unknown inventory status."