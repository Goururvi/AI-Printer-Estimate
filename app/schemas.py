from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    raw_input = Column(String, nullable=False)
    input_type = Column(String, default="text")  # text, email, pdf
    customer_email = Column(String, nullable=True)
    extracted_specs = Column(JSON, nullable=True)
    status = Column(String, default="pending")  # pending, estimated, approved, rejected
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    estimate = relationship("Estimate", back_populates="order", uselist=False)


class Estimate(Base):
    __tablename__ = "estimates"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), unique=True)
    breakdown = Column(JSON, nullable=False)
    total_price = Column(Float, nullable=False)
    is_valid = Column(Boolean, default=True)
    issues = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    order = relationship("Order", back_populates="estimate")
