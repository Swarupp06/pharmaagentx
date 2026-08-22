"""
Pharma Agent - Mock Warehouse Webhook Service
Calls the internal warehouse_mock API to fulfill orders.
"""
import logging
from typing import Optional, Dict, Any
import httpx
from app.config import settings

logger = logging.getLogger(__name__)

WAREHOUSE_BASE = settings.WAREHOUSE_API_URL


def dispatch_order_to_warehouse(order_id: int, items: list, delivery_address: str) -> Optional[str]:
    """
    Send order to the internal warehouse API.

    Returns warehouse_order_id on success, None on failure.
    """
    payload = {
        "order_id": order_id,
        "items": items,
        "delivery_address": delivery_address,
    }
    try:
        response = httpx.post(
            f"{WAREHOUSE_BASE}/warehouse/dispatch",
            json=payload,
            timeout=10.0,
        )
        if response.status_code == 200:
            data = response.json()
            wh_order_id = data.get("warehouse_order_id")
            logger.info(f"🏭 Warehouse accepted order #{order_id} → WH-ID: {wh_order_id}")
            return wh_order_id
        else:
            logger.error(f"Warehouse dispatch failed {response.status_code}: {response.text}")
            return None
    except Exception as exc:
        logger.error(f"Warehouse API unreachable: {exc}")
        return None


def get_warehouse_stock(medicine_id: int) -> Optional[Dict[str, Any]]:
    """Fetch current stock info from warehouse API."""
    try:
        response = httpx.get(
            f"{WAREHOUSE_BASE}/warehouse/stock/{medicine_id}",
            timeout=5.0,
        )
        if response.status_code == 200:
            return response.json()
    except Exception:
        pass
    return None


def notify_warehouse_low_stock(medicine_id: int, medicine_name: str, deficit: int) -> bool:
    """Send reorder request to warehouse when stock is low."""
    payload = {"medicine_id": medicine_id, "medicine_name": medicine_name, "quantity_requested": deficit}
    try:
        response = httpx.post(
            f"{WAREHOUSE_BASE}/warehouse/reorder",
            json=payload,
            timeout=5.0,
        )
        return response.status_code == 200
    except Exception as exc:
        logger.warning(f"Warehouse reorder notification failed: {exc}")
        return False
