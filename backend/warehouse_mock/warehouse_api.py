"""
Pharma Agent - Warehouse Mock API
Separate FastAPI micro-service simulating a real warehouse system.
Run on port 8001 independently of the main backend.

Endpoints:
  POST /warehouse/dispatch   → Accept and process an order
  GET  /warehouse/stock/{id} → Return stock levels
  POST /warehouse/reorder    → Accept restock request
"""
import uuid
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any
from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Pharma Warehouse Mock API",
    description="Internal warehouse simulation for Pharma Agent",
    version="1.0.0",
)

# In-memory store for demo
DISPATCHED_ORDERS: Dict[str, Any] = {}
REORDER_REQUESTS: List[Dict] = []
WAREHOUSE_STOCK: Dict[int, int] = {}  # medicine_id → stock


class DispatchRequest(BaseModel):
    order_id: int
    items: List[Dict[str, Any]]
    delivery_address: str


class ReorderRequest(BaseModel):
    medicine_id: int
    medicine_name: str
    quantity_requested: int


@app.post("/warehouse/dispatch")
def dispatch_order(payload: DispatchRequest):
    """Accept and register an order for dispatch."""
    warehouse_order_id = f"WH-{datetime.utcnow().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
    estimated_delivery = datetime.utcnow() + timedelta(days=2)

    DISPATCHED_ORDERS[warehouse_order_id] = {
        "warehouse_order_id": warehouse_order_id,
        "order_id": payload.order_id,
        "items": payload.items,
        "delivery_address": payload.delivery_address,
        "status": "processing",
        "estimated_delivery": estimated_delivery.isoformat(),
        "dispatched_at": datetime.utcnow().isoformat(),
    }
    logger.info(f"Warehouse: Order #{payload.order_id} dispatched as {warehouse_order_id}")
    return {
        "warehouse_order_id": warehouse_order_id,
        "status": "processing",
        "estimated_delivery": estimated_delivery.isoformat(),
    }


@app.get("/warehouse/dispatch/{warehouse_order_id}")
def get_dispatch_status(warehouse_order_id: str):
    """Get dispatch status of a warehouse order."""
    order = DISPATCHED_ORDERS.get(warehouse_order_id)
    if not order:
        return {"error": "Order not found"}
    return order


@app.get("/warehouse/stock/{medicine_id}")
def get_stock(medicine_id: int):
    """Return warehouse stock level for a medicine."""
    stock = WAREHOUSE_STOCK.get(medicine_id, 9999)
    return {"medicine_id": medicine_id, "warehouse_stock": stock}


@app.post("/warehouse/reorder")
def reorder_medicine(payload: ReorderRequest):
    """Accept a restock request from the main system."""
    REORDER_REQUESTS.append({
        "medicine_id": payload.medicine_id,
        "medicine_name": payload.medicine_name,
        "quantity": payload.quantity_requested,
        "requested_at": datetime.utcnow().isoformat(),
        "status": "queued",
    })
    logger.info(f"Warehouse: Reorder request for {payload.medicine_name} x{payload.quantity_requested}")
    return {"message": "Reorder request accepted.", "status": "queued"}


@app.get("/warehouse/reorders")
def list_reorders():
    return REORDER_REQUESTS


@app.get("/warehouse/health")
def health():
    return {"status": "ok", "service": "warehouse_mock", "orders_processed": len(DISPATCHED_ORDERS)}


if __name__ == "__main__":
    uvicorn.run("warehouse_api:app", host="0.0.0.0", port=8001, reload=True)
