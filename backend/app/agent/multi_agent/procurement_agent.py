from backend.app.services.warehouse_service import trigger_fulfillment


def run_procurement(medicine_id: int, quantity: int = None):
    """
    Procurement Agent:
    Triggers warehouse restock using existing fulfillment logic.
    """

    print(f"[Procurement Agent] Triggering restock for medicine_id={medicine_id}")

    response = trigger_fulfillment(
        medicine_id=medicine_id,
        quantity=quantity
    )

    return response