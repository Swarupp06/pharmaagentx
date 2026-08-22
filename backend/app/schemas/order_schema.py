"""Pydantic schemas for Order creation, update, and response."""
from datetime import datetime
from typing import Optional, List, Any
from pydantic import BaseModel


class OrderItemSchema(BaseModel):
    medicine_id: int
    medicine_name: str
    quantity: int
    price_per_unit: float
    subtotal: float


class OrderCreateRequest(BaseModel):
    items: List[OrderItemSchema]
    delivery_address: Optional[str] = None
    prescription_required: bool = False


class OrderStatusUpdateRequest(BaseModel):
    status: str  # approved | rejected | dispensed | delivered
    rejection_reason: Optional[str] = None
    prescription_verified: Optional[bool] = None


class OrderResponse(BaseModel):
    id: int
    patient_id: int
    items: List[Any]
    total_amount: float
    status: str
    rejection_reason: Optional[str]
    requires_prescription: bool
    prescription_verified: bool
    prescription_image_path: Optional[str]
    policy_passed: bool
    policy_notes: Optional[str]
    allergy_conflict: bool
    warehouse_order_id: Optional[str]
    delivery_address: Optional[str]
    email_sent: bool
    whatsapp_sent: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
