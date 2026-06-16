from typing import Annotated, Any

from fastapi import APIRouter, Depends

from app.dependencies import get_current_user, get_supabase
from app.schemas import AuthResponse, LoginRequest, SignupRequest
from app.supabase_client import SupabaseClient

router = APIRouter(tags=["auth"])


def _auth_response(payload: dict[str, Any]) -> AuthResponse:
    return AuthResponse(
        access_token=payload["access_token"],
        refresh_token=payload.get("refresh_token"),
        expires_in=payload.get("expires_in"),
        user=payload.get("user", {}),
    )


# @router.post("/signup", response_model=AuthResponse, status_code=201)
@router.post("/auth/signup", response_model=AuthResponse, status_code=201)
async def signup(
    request: SignupRequest,
    supabase: Annotated[SupabaseClient, Depends(get_supabase)],
) -> AuthResponse:
    payload = await supabase.signup(request.email, request.password, request.full_name)
    return _auth_response(payload)


# @router.post("/login", response_model=AuthResponse)
@router.post("/auth/login", response_model=AuthResponse)
async def login(
    request: LoginRequest,
    supabase: Annotated[SupabaseClient, Depends(get_supabase)],
) -> AuthResponse:
    payload = await supabase.login(request.email, request.password)
    return _auth_response(payload)


# @router.get("/me")
@router.get("/auth/me")
async def me(current_user: Annotated[dict[str, Any], Depends(get_current_user)]) -> dict[str, Any]:
    return current_user
