from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_current_user, get_supabase
from app.schemas import OrderCreate
from app.supabase_client import SupabaseClient

router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("")
async def list_orders(
    current_user: Annotated[dict[str, Any], Depends(get_current_user)],
    supabase: Annotated[SupabaseClient, Depends(get_supabase)],
) -> list[dict]:
    return await supabase.select(
        "orders",
        f"select=*,order_items(*)&user_id=eq.{current_user['id']}&order=created_at.desc",
    )


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_order(
    order: OrderCreate,
    current_user: Annotated[dict[str, Any], Depends(get_current_user)],
    supabase: Annotated[SupabaseClient, Depends(get_supabase)],
) -> dict:
    user_id = current_user["id"]
    cart_items = await supabase.select(
        "cart_items",
        f"select=id,product_id,quantity,product:products(id,price,inventory)&user_id=eq.{user_id}",
    )
    if not cart_items:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cart is empty.")

    total = 0.0
    order_items = []
    for item in cart_items:
        product = item.get("product") or {}
        quantity = item["quantity"]
        if product.get("inventory", 0) < quantity:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Not enough inventory for product {item['product_id']}.",
            )
        unit_price = float(product["price"])
        total += unit_price * quantity
        order_items.append(
            {
                "product_id": item["product_id"],
                "quantity": quantity,
                "unit_price": unit_price,
            }
        )

    created_order = await supabase.insert(
        "orders",
        {
            "user_id": user_id,
            "status": "pending",
            "total_amount": round(total, 2),
            "shipping_address": order.shipping_address,
        },
    )
    created_order = created_order[0] if isinstance(created_order, list) else created_order
    order_id = created_order["id"]

    await supabase.insert(
        "order_items",
        [item | {"order_id": order_id} for item in order_items],
    )
    for cart_item in cart_items:
        product = cart_item["product"]
        await supabase.update(
            "products",
            f"id=eq.{cart_item['product_id']}",
            {"inventory": product["inventory"] - cart_item["quantity"]},
        )
    await supabase.delete("cart_items", f"user_id=eq.{user_id}")
    return created_order
