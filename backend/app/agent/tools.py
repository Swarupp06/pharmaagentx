from langchain.tools import StructuredTool
from pydantic import BaseModel
from datetime import datetime
from sqlalchemy.orm import Session
import threading
import json

from ..core.database import SessionLocal
from ..models.medicine import Medicine
from ..models.order import Order
from ..services.refill_predictor import predict_refills
from ..services.warehouse_service import trigger_fulfillment

# 🔥 NEW: Notification Utilities
from ..utils.notifications import (
    trigger_warehouse,
    send_email_notification,
    send_whatsapp_notification
)


# =====================================================
# 1️⃣ CHECK INVENTORY TOOL
# =====================================================

class InventoryInput(BaseModel):
    medicine_name: str


def check_inventory(medicine_name: str) -> str:
    db: Session = SessionLocal()
    try:
        med = db.query(Medicine).filter(
            Medicine.name.ilike(f"%{medicine_name}%")
        ).first()

        if not med:
            return json.dumps({
                "status": "NOT_FOUND",
                "message": "Medicine not found in inventory. Do NOT retry automatically."
            })

        if med.stock > 0:
            return json.dumps({
                "status": "IN_STOCK",
                "medicine_name": med.name,
                "available_quantity": med.stock
            })

        return json.dumps({
            "status": "OUT_OF_STOCK",
            "medicine_name": med.name,
            "available_quantity": 0
        })

    finally:
        db.close()


check_inventory_tool = StructuredTool.from_function(
    func=check_inventory,
    name="check_inventory",
    description=(
        "Check if a medicine exists and its stock. "
        "Returns structured JSON with status: NOT_FOUND, IN_STOCK, or OUT_OF_STOCK."
    ),
    args_schema=InventoryInput,
)


# =====================================================
# 2️⃣ CREATE ORDER TOOL (WITH EXECUTION LAYER)
# =====================================================

class CreateOrderInput(BaseModel):
    patient_id: int
    medicine_name: str
    quantity: int


def create_order(patient_id: int, medicine_name: str, quantity: int) -> str:
    db: Session = SessionLocal()
    try:
        med = db.query(Medicine).filter(
            Medicine.name.ilike(f"%{medicine_name}%")
        ).first()

        if not med:
            return json.dumps({
                "status": "FAILED",
                "reason": "Medicine not found. Order cannot be created."
            })

        if med.stock < quantity:
            return json.dumps({
                "status": "FAILED",
                "reason": "Insufficient stock."
            })

        # 🔐 (Optional) Prescription Enforcement Hook
        if getattr(med, "prescription_required", False):
            return json.dumps({
                "status": "FAILED",
                "reason": "Prescription required. Order blocked."
            })

        order = Order(
            patient_id=patient_id,
            medicine_id=med.id,
            quantity=quantity,
            order_date=datetime.utcnow(),
            daily_dosage=1
        )

        med.stock -= quantity

        db.add(order)
        db.commit()
        db.refresh(order)

        # ===============================
        # 🔥 REAL-WORLD EXECUTION LAYER
        # ===============================

        order_payload = {
            "order_id": order.id,
            "medicine": med.name,
            "quantity": quantity,
            "patient_id": patient_id
        }

        # Non-blocking execution
        def async_execution():
            trigger_warehouse(order_payload)
            send_email_notification(order_payload)
            send_whatsapp_notification(order_payload)

        threading.Thread(
            target=async_execution,
            daemon=True
        ).start()

        return json.dumps({
            "status": "SUCCESS",
            "order_id": order.id,
            "medicine_name": med.name,
            "quantity": quantity,
            "message": "Order placed and forwarded to warehouse. Notifications sent."
        })

    except Exception as e:
        db.rollback()
        return json.dumps({
            "status": "ERROR",
            "message": str(e)
        })

    finally:
        db.close()


create_order_tool = StructuredTool.from_function(
    func=create_order,
    name="create_order",
    description=(
        "Create an order ONLY if medicine exists, is in stock, "
        "and prescription rules are satisfied."
    ),
    args_schema=CreateOrderInput,
)


# =====================================================
# 3️⃣ PROACTIVE REFILL TOOL
# =====================================================

class RefillInput(BaseModel):
    patient_id: int


def proactive_refill_check(patient_id: int) -> str:
    db: Session = SessionLocal()
    try:
        predictions = predict_refills(db, patient_id)

        if not predictions:
            return json.dumps({
                "status": "NO_DATA",
                "message": "No refill history found."
            })

        urgent = []

        for p in predictions:
            if p["overdue"] or p["days_remaining"] <= 3:
                urgent.append({
                    "medicine_name": p["medicine_name"],
                    "expected_refill_date": p["expected_refill_date"],
                    "overdue": p["overdue"]
                })

        if not urgent:
            return json.dumps({
                "status": "NO_REFILL_NEEDED"
            })

        return json.dumps({
            "status": "REFILL_ALERT",
            "medicines": urgent
        })

    finally:
        db.close()


proactive_refill_tool = StructuredTool.from_function(
    func=proactive_refill_check,
    name="proactive_refill_check",
    description=(
        "Check if a patient needs urgent refill. "
        "Returns structured JSON with status REFILL_ALERT or NO_REFILL_NEEDED."
    ),
    args_schema=RefillInput,
)