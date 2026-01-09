from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class PrintSpecs(BaseModel):
    quantity: Optional[int] = None
    size: Optional[str] = None
    paper_type: Optional[str] = None
    print_type: Optional[str] = None  # digital, offset
    color: Optional[str] = None  # full_color, black_white
    finishing: Optional[list[str]] = None  # lamination, folding, binding, etc.
    turnaround_days: Optional[int] = None


class PriceBreakdown(BaseModel):
    material_cost: float
    print_method: str
    print_cost: float
    setup_cost: float
    finishing_cost: float
    subtotal: float
    margin: float
    rush_fee: float
    total: float


class OrderCreate(BaseModel):
    raw_input: str
    input_type: str = "text"
    customer_email: Optional[str] = None


class EstimateResponse(BaseModel):
    id: int
    order_id: int
    breakdown: PriceBreakdown
    total_price: float
    is_valid: bool
    issues: Optional[list[str]] = None

    class Config:
        from_attributes = True


class OrderResponse(BaseModel):
    id: int
    raw_input: str
    input_type: str
    customer_email: Optional[str] = None
    extracted_specs: Optional[PrintSpecs] = None
    status: str
    created_at: datetime
    estimate: Optional[EstimateResponse] = None

    class Config:
        from_attributes = True


class OrderApproval(BaseModel):
    approved: bool
    notes: Optional[str] = None


class DashboardStats(BaseModel):
    total_orders: int
    total_revenue: float
    pending_orders: int
    approved_orders: int
    rejected_orders: int
    estimated_orders: int
    avg_order_value: float
    orders_today: int
    revenue_today: float
