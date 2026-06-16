from datetime import datetime
from typing import Any

from pydantic import BaseModel, EmailStr, Field, PositiveInt


class SignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    full_name: str = Field(min_length=1, max_length=120)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class AuthResponse(BaseModel):
    access_token: str
    refresh_token: str | None = None
    token_type: str = "bearer"
    expires_in: int | None = None
    user: dict[str, Any]


class UserProfile(BaseModel):
    id: str
    email: EmailStr | None = None
    full_name: str | None = None
    role: str = "customer"


class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    description: str | None = None
    price: float = Field(gt=0)
    inventory: int = Field(ge=0)
    image_url: str | None = None


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=160)
    description: str | None = None
    price: float | None = Field(default=None, gt=0)
    inventory: int | None = Field(default=None, ge=0)
    image_url: str | None = None


class Product(ProductCreate):
    id: str
    created_at: datetime | None = None


class CartItemCreate(BaseModel):
    product_id: str
    quantity: PositiveInt = 1


class CartItemUpdate(BaseModel):
    quantity: PositiveInt


class CartItem(BaseModel):
    id: str
    user_id: str
    product_id: str
    quantity: int
    product: dict[str, Any] | None = None


class OrderCreate(BaseModel):
    shipping_address: str = Field(min_length=5, max_length=500)


class Order(BaseModel):
    id: str
    user_id: str
    status: str
    total_amount: float
    shipping_address: str
    created_at: datetime | None = None
