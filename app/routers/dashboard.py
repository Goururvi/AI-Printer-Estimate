from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.dependencies import verify_api_key
from app.models import DashboardStats
from app.schemas import Order, Estimate

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Get dashboard statistics."""

    # Total orders
    total_orders = db.query(func.count(Order.id)).scalar() or 0

    # Total revenue (from approved orders)
    total_revenue = db.query(func.sum(Estimate.total_price)).join(Order).filter(
        Order.status == "approved"
    ).scalar() or 0.0

    # Orders by status
    pending_orders = db.query(func.count(Order.id)).filter(Order.status == "pending").scalar() or 0
    approved_orders = db.query(func.count(Order.id)).filter(Order.status == "approved").scalar() or 0
    rejected_orders = db.query(func.count(Order.id)).filter(Order.status == "rejected").scalar() or 0
    estimated_orders = db.query(func.count(Order.id)).filter(Order.status == "estimated").scalar() or 0

    # Average order value
    avg_order_value = db.query(func.avg(Estimate.total_price)).scalar() or 0.0

    # Today's stats
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

    orders_today = db.query(func.count(Order.id)).filter(
        Order.created_at >= today_start
    ).scalar() or 0

    revenue_today = db.query(func.sum(Estimate.total_price)).join(Order).filter(
        Order.created_at >= today_start,
        Order.status == "approved"
    ).scalar() or 0.0

    return DashboardStats(
        total_orders=total_orders,
        total_revenue=round(total_revenue, 2),
        pending_orders=pending_orders,
        approved_orders=approved_orders,
        rejected_orders=rejected_orders,
        estimated_orders=estimated_orders,
        avg_order_value=round(avg_order_value, 2),
        orders_today=orders_today,
        revenue_today=round(revenue_today, 2)
    )
