from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.dependencies import get_supabase, require_admin
from app.schemas import ProductCreate, ProductUpdate
from app.supabase_client import SupabaseClient

router = APIRouter(prefix="/products", tags=["products"])


@router.get("")
async def list_products(
    supabase: Annotated[SupabaseClient, Depends(get_supabase)],
) -> list[dict]:
    return await supabase.select("products", "select=*&order=created_at.desc")


@router.get("/{product_id}")
async def get_product(
    product_id: str,
    supabase: Annotated[SupabaseClient, Depends(get_supabase)],
) -> dict:
    return await supabase.select("products", f"select=*&id=eq.{product_id}", single=True)


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_product(
    product: ProductCreate,
    supabase: Annotated[SupabaseClient, Depends(get_supabase)],
    _: Annotated[dict, Depends(require_admin)],
) -> dict:
    created = await supabase.insert("products", product.model_dump())
    return created[0] if isinstance(created, list) else created


@router.patch("/{product_id}")
async def update_product(
    product_id: str,
    product: ProductUpdate,
    supabase: Annotated[SupabaseClient, Depends(get_supabase)],
    _: Annotated[dict, Depends(require_admin)],
) -> dict:
    payload = product.model_dump(exclude_unset=True)
    updated = await supabase.update("products", f"id=eq.{product_id}", payload)
    return updated[0] if isinstance(updated, list) else updated


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: str,
    supabase: Annotated[SupabaseClient, Depends(get_supabase)],
    _: Annotated[dict, Depends(require_admin)],
) -> None:
    await supabase.delete("products", f"id=eq.{product_id}")
