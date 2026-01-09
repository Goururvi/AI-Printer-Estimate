from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import verify_api_key
from app.models import OrderCreate, OrderResponse, OrderApproval
from app.schemas import Order, Estimate
from app.services.llm_extractor import extract_specs
from app.services.estimator import calculate_estimate
from app.services.validator import validate_specs
from app.services.email_service import send_order_confirmation, send_order_approved, send_order_rejected

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("/", response_model=OrderResponse)
def create_order(
    order: OrderCreate,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Submit a new print order for estimation."""

    # Extract specs using LLM
    specs = extract_specs(order.raw_input)

    # Validate specs
    is_valid, issues = validate_specs(specs)

    # Calculate estimate
    breakdown = calculate_estimate(specs)

    # Save order
    db_order = Order(
        raw_input=order.raw_input,
        input_type=order.input_type,
        customer_email=order.customer_email,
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
    db.refresh(db_estimate)

    # Send email notification if customer email provided
    if order.customer_email:
        send_order_confirmation(
            to_email=order.customer_email,
            order_id=db_order.id,
            total_price=breakdown.total,
            specs=specs.model_dump()
        )

    return db_order


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Get order details with estimate."""

    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.post("/{order_id}/approve", response_model=OrderResponse)
def approve_order(
    order_id: int,
    approval: OrderApproval,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Approve or reject an order estimate."""

    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    order.status = "approved" if approval.approved else "rejected"
    db.commit()
    db.refresh(order)

    # Send email notification if customer email exists
    if order.customer_email:
        if approval.approved:
            send_order_approved(
                to_email=order.customer_email,
                order_id=order.id,
                total_price=order.estimate.total_price if order.estimate else 0
            )
        else:
            send_order_rejected(
                to_email=order.customer_email,
                order_id=order.id,
                notes=approval.notes
            )

    return order


@router.get("/", response_model=list[OrderResponse])
def list_orders(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """List all orders."""

    orders = db.query(Order).offset(skip).limit(limit).all()
    return orders
