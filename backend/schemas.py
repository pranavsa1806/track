"""Pydantic schemas defining request and response contracts."""

from datetime import date, datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    employee_id: str
    password: str


class LoginResponse(BaseModel):
    role: str


class InspectionBase(BaseModel):
    inspector_name: str
    defect_type: str
    severity: str = Field(..., description="LOW, MEDIUM, or HIGH")
    remarks: Optional[str] = None
    track_section: str
    gps_location: Optional[str] = None


class InspectionCreate(InspectionBase):
    item_id: str


class InspectionResponse(InspectionBase):
    inspection_id: int
    item_id: str
    image_path: Optional[str] = None
    inspection_date: datetime
    risk_score: float
    risk_level: str

    class Config:
        from_attributes = True


class InspectionResult(InspectionResponse):
    recommendation: str


class ItemBase(BaseModel):
    item_id: str
    item_type: str
    vendor_name: str
    batch_no: str
    manufacture_date: date
    warranty_upto: date
    depot: Optional[str] = None
    available_stock: Optional[int] = None
    last_scanned_date: Optional[datetime] = None


class ItemResponse(ItemBase):
    warranty_status: str
    inspections: List[InspectionResponse] = []

    class Config:
        from_attributes = True


class DashboardSummary(BaseModel):
    vendor_performance: dict
    high_risk_count: int
    warranty_expired_count: int
    total_inspections: int
    defects_found: int


class InventoryItem(BaseModel):
    item_type: str
    depot: str
    available_stock: int
    last_scanned_date: Optional[datetime]
