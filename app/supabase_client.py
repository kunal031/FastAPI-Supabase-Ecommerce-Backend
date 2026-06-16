from typing import Any

import httpx
from fastapi import HTTPException, status

from app.config import Settings


class SupabaseClient:
    def __init__(self, settings: Settings) -> None:
        if not settings.supabase_ready:
            raise RuntimeError(
                "Supabase is not configured. Set SUPABASE_URL, "
                "SUPABASE_ANON_KEY, and SUPABASE_SERVICE_ROLE_KEY."
            )
        self.base_url = str(settings.supabase_url).rstrip("/")
        self.anon_key = settings.supabase_anon_key or ""
        self.service_role_key = settings.supabase_service_role_key or ""

    def _auth_headers(self, bearer_token: str | None = None) -> dict[str, str]:
        headers = {
            "apikey": self.anon_key,
            "Content-Type": "application/json",
        }
        if bearer_token:
            headers["Authorization"] = f"Bearer {bearer_token}"
        return headers

    def _service_headers(self) -> dict[str, str]:
        return {
            "apikey": self.service_role_key,
            "Authorization": f"Bearer {self.service_role_key}",
            "Content-Type": "application/json",
            "Prefer": "return=representation",
        }

    async def signup(self, email: str, password: str, full_name: str) -> dict[str, Any]:
        payload = {
            "email": email,
            "password": password,
            "data": {"full_name": full_name, "role": "customer"},
        }
        return await self._request(
            "POST",
            "/auth/v1/signup",
            json=payload,
            headers=self._auth_headers(),
            auth_error_status=status.HTTP_400_BAD_REQUEST,
        )

    async def login(self, email: str, password: str) -> dict[str, Any]:
        return await self._request(
            "POST",
            "/auth/v1/token?grant_type=password",
            json={"email": email, "password": password},
            headers=self._auth_headers(),
            auth_error_status=status.HTTP_401_UNAUTHORIZED,
        )

    async def get_user(self, access_token: str) -> dict[str, Any]:
        return await self._request(
            "GET",
            "/auth/v1/user",
            headers=self._auth_headers(access_token),
            auth_error_status=status.HTTP_401_UNAUTHORIZED,
        )

    async def select(
        self,
        table: str,
        query: str = "select=*",
        *,
        user_token: str | None = None,
        single: bool = False,
    ) -> Any:
        headers = self._auth_headers(user_token) if user_token else self._service_headers()
        if single:
            headers["Accept"] = "application/vnd.pgrst.object+json"
        return await self._request("GET", f"/rest/v1/{table}?{query}", headers=headers)

    async def insert(self, table: str, payload: dict[str, Any] | list[dict[str, Any]]) -> Any:
        return await self._request(
            "POST",
            f"/rest/v1/{table}",
            json=payload,
            headers=self._service_headers(),
        )

    async def update(self, table: str, query: str, payload: dict[str, Any]) -> Any:
        return await self._request(
            "PATCH",
            f"/rest/v1/{table}?{query}",
            json=payload,
            headers=self._service_headers(),
        )

    async def delete(self, table: str, query: str) -> Any:
        return await self._request(
            "DELETE",
            f"/rest/v1/{table}?{query}",
            headers=self._service_headers(),
        )

    async def _request(
        self,
        method: str,
        path: str,
        *,
        headers: dict[str, str],
        json: Any | None = None,
        auth_error_status: int | None = None,
    ) -> Any:
        async with httpx.AsyncClient(base_url=self.base_url, timeout=15) as client:
            try:
                response = await client.request(method, path, headers=headers, json=json)
            except httpx.HTTPError as exc:
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail=f"Supabase request failed: {exc}",
                ) from exc

        if response.status_code >= 400:
            detail = response.text
            try:
                detail = response.json().get("msg") or response.json().get("message") or response.json()
            except ValueError:
                pass
            raise HTTPException(
                status_code=auth_error_status or response.status_code,
                detail=detail,
            )

        if response.status_code == status.HTTP_204_NO_CONTENT or not response.content:
            return None
        return response.json()
