from typing import Annotated, Any

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import get_settings
from app.supabase_client import SupabaseClient

security = HTTPBearer()


def get_supabase() -> SupabaseClient:
    try:
        return SupabaseClient(get_settings())
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    supabase: Annotated[SupabaseClient, Depends(get_supabase)],
) -> dict[str, Any]:
    user = await supabase.get_user(credentials.credentials)
    return user


def require_admin(current_user: Annotated[dict[str, Any], Depends(get_current_user)]) -> dict[str, Any]:
    user_metadata = current_user.get("user_metadata") or {}
    app_metadata = current_user.get("app_metadata") or {}
    if user_metadata.get("role") != "admin" and app_metadata.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required.",
        )
    return current_user
