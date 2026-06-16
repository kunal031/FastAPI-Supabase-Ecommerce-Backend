from typing import Annotated, Any

from fastapi import APIRouter, Depends, status

from app.dependencies import get_current_user, get_supabase
from app.schemas import CartItemCreate, CartItemUpdate
from app.supabase_client import SupabaseClient

router = APIRouter(prefix="/cart", tags=["cart"])


@router.get("")
async def get_cart(
    current_user: Annotated[dict[str, Any], Depends(get_current_user)],
    supabase: Annotated[SupabaseClient, Depends(get_supabase)],
) -> list[dict]:
    query = (
        "select=id,user_id,product_id,quantity,product:products(*)"
        f"&user_id=eq.{current_user['id']}&order=created_at.desc"
    )
    return await supabase.select("cart_items", query)


@router.post("", status_code=status.HTTP_201_CREATED)
async def add_to_cart(
    item: CartItemCreate,
    current_user: Annotated[dict[str, Any], Depends(get_current_user)],
    supabase: Annotated[SupabaseClient, Depends(get_supabase)],
) -> dict:
    payload = item.model_dump() | {"user_id": current_user["id"]}
    created = await supabase.insert("cart_items", payload)
    return created[0] if isinstance(created, list) else created


@router.patch("/{cart_item_id}")
async def update_cart_item(
    cart_item_id: str,
    item: CartItemUpdate,
    current_user: Annotated[dict[str, Any], Depends(get_current_user)],
    supabase: Annotated[SupabaseClient, Depends(get_supabase)],
) -> dict:
    updated = await supabase.update(
        "cart_items",
        f"id=eq.{cart_item_id}&user_id=eq.{current_user['id']}",
        item.model_dump(),
    )
    return updated[0] if isinstance(updated, list) else updated


@router.delete("/{cart_item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_cart_item(
    cart_item_id: str,
    current_user: Annotated[dict[str, Any], Depends(get_current_user)],
    supabase: Annotated[SupabaseClient, Depends(get_supabase)],
) -> None:
    await supabase.delete("cart_items", f"id=eq.{cart_item_id}&user_id=eq.{current_user['id']}")
