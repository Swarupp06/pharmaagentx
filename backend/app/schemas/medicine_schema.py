"""Pydantic schemas for Medicine inventory."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class MedicineCreateRequest(BaseModel):
    name: str = Field(..., min_length=2)
    generic_name: Optional[str] = None
    brand: Optional[str] = None
    category: Optional[str] = None
    requires_prescription: bool = False
    description: Optional[str] = None
    dosage_form: Optional[str] = None
    strength: Optional[str] = None
    unit: str = "units"
    price_per_unit: float = Field(..., ge=0)
    stock_quantity: int = Field(0, ge=0)
    reorder_level: int = 10
    max_stock: int = 500
    controlled_substance: bool = False
    common_allergies: Optional[str] = None


class MedicineUpdateRequest(BaseModel):
    price_per_unit: Optional[float] = None
    stock_quantity: Optional[int] = None
    reorder_level: Optional[int] = None
    is_active: Optional[bool] = None
    description: Optional[str] = None


class MedicineResponse(BaseModel):
    id: int
    name: str
    generic_name: Optional[str]
    brand: Optional[str]
    category: Optional[str]
    requires_prescription: bool
    dosage_form: Optional[str]
    strength: Optional[str]
    unit: str
    price_per_unit: float
    stock_quantity: int
    reorder_level: int
    controlled_substance: bool
    common_allergies: Optional[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class StockAlertResponse(BaseModel):
    medicine_id: int
    medicine_name: str
    current_stock: int
    reorder_level: int
    deficit: int
