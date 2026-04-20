"""Pydantic request/response schemas."""

from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, EmailStr, Field


class UserBase(BaseModel):
    """User base schema."""

    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    """User create schema."""

    password: str = Field(..., min_length=8)


class UserResponse(UserBase):
    """User response schema."""

    id: int
    is_active: bool
    tenant_id: str
    created_at: datetime

    class Config:
        from_attributes = True


class LoginRequest(BaseModel):
    """Login request schema."""

    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Token response schema."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class ProductBase(BaseModel):
    """Product base schema."""

    name: str
    description: Optional[str] = None
    price_cents: int = Field(..., gt=0)


class ProductCreate(ProductBase):
    """Product create schema."""

    pass


class ProductResponse(ProductBase):
    """Product response schema."""

    id: int
    seller_id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class OrderItemBase(BaseModel):
    """Order item base schema."""

    product_id: int
    quantity: int = Field(default=1, gt=0)


class OrderItemResponse(OrderItemBase):
    """Order item response schema."""

    id: int
    unit_price_cents: int
    subtotal_cents: int

    class Config:
        from_attributes = True


class OrderBase(BaseModel):
    """Order base schema."""

    total_amount_cents: int


class OrderCreate(BaseModel):
    """Order create schema."""

    items: List[OrderItemBase]


class OrderResponse(OrderBase):
    """Order response schema."""

    id: int
    order_number: str
    buyer_id: int
    status: str
    items: List[OrderItemResponse] = []
    created_at: datetime

    class Config:
        from_attributes = True


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    environment: str
    version: str
