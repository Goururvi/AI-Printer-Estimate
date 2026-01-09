from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from app.database import get_db
from app.schemas import Order

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


class N8NCallback(BaseModel):
    order_id: int
    action: str  # approved, rejected, escalated
    reviewer: Optional[str] = None
    notes: Optional[str] = None


class N8NOrderPayload(BaseModel):
    order_text: str
    input_type: str = "text"
    customer_email: Optional[str] = None


@router.post("/n8n/callback")
def n8n_callback(payload: N8NCallback, db: Session = Depends(get_db)):
    """Callback endpoint for n8n workflow decisions."""

    order = db.query(Order).filter(Order.id == payload.order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    if payload.action == "approved":
        order.status = "approved"
    elif payload.action == "rejected":
        order.status = "rejected"
    elif payload.action == "escalated":
        order.status = "escalated"
    else:
        raise HTTPException(status_code=400, detail=f"Invalid action: {payload.action}")

    db.commit()
    db.refresh(order)

    return {
        "success": True,
        "order_id": order.id,
        "new_status": order.status,
        "message": f"Order {payload.action} successfully"
    }


@router.post("/n8n/order")
def n8n_create_order(payload: N8NOrderPayload, db: Session = Depends(get_db)):
    """Simplified endpoint for n8n to create orders (no auth for webhook)."""
    from app.services.llm_extractor import extract_specs
    from app.services.estimator import calculate_estimate
    from app.services.validator import validate_specs
    from app.schemas import Estimate

    # Extract specs
    specs = extract_specs(payload.order_text)

    # Validate
    is_valid, issues = validate_specs(specs)

    # Calculate estimate
    breakdown = calculate_estimate(specs)

    # Save order
    db_order = Order(
        raw_input=payload.order_text,
        input_type=payload.input_type,
        customer_email=payload.customer_email,
        extracted_specs=specs.model_dump(),
        status="estimated"
    )
    db.add(db_order)
    db.commit()
    db.refresh(db_order)

    # Save estimate
    db_estimate = Estimate(
        order_id=db_order.id,
        breakdown=breakdown.model_dump(),
        total_price=breakdown.total,
        is_valid=is_valid,
        issues=issues if issues else None
    )
    db.add(db_estimate)
    db.commit()

    return {
        "order_id": db_order.id,
        "status": db_order.status,
        "is_valid": is_valid,
        "issues": issues,
        "total_price": breakdown.total,
        "breakdown": breakdown.model_dump(),
        "specs": specs.model_dump()
    }
