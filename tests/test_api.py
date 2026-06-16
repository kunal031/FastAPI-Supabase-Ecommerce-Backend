from fastapi.testclient import TestClient

from app.dependencies import get_supabase, require_admin
from app.main import app


class FakeSupabase:
    async def signup(self, email: str, password: str, full_name: str):
        return {
            "access_token": "signup-token",
            "refresh_token": "refresh",
            "expires_in": 3600,
            "user": {"id": "user-1", "email": email, "user_metadata": {"full_name": full_name}},
        }

    async def login(self, email: str, password: str):
        return {
            "access_token": "login-token",
            "refresh_token": "refresh",
            "expires_in": 3600,
            "user": {"id": "user-1", "email": email},
        }

    async def get_user(self, access_token: str):
        if access_token != "valid-token":
            raise AssertionError("Unexpected token")
        return {"id": "user-1", "email": "customer@example.com", "user_metadata": {"role": "customer"}}

    async def select(self, table: str, query: str = "select=*", **kwargs):
        if table == "products":
            return [{"id": "product-1", "name": "Desk Lamp", "price": 34.5, "inventory": 3}]
        return []


def override_supabase():
    return FakeSupabase()


app.dependency_overrides[get_supabase] = override_supabase
client = TestClient(app)


def test_signup():
    response = client.post(
        "/auth/signup",
        json={
            "email": "customer@example.com",
            "password": "secret123",
            "full_name": "Customer One",
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["access_token"] == "signup-token"
    assert body["user"]["email"] == "customer@example.com"


def test_root_signup_alias():
    response = client.post(
        "/signup",
        json={
            "email": "customer@example.com",
            "password": "secret123",
            "full_name": "Customer One",
        },
    )

    assert response.status_code == 201
    assert response.json()["access_token"] == "signup-token"


def test_login():
    response = client.post(
        "/auth/login",
        json={"email": "customer@example.com", "password": "secret123"},
    )

    assert response.status_code == 200
    assert response.json()["access_token"] == "login-token"


def test_root_login_alias():
    response = client.post(
        "/login",
        json={"email": "customer@example.com", "password": "secret123"},
    )

    assert response.status_code == 200
    assert response.json()["access_token"] == "login-token"


def test_me_requires_bearer_token():
    response = client.get("/auth/me")
    assert response.status_code == 403


def test_me_with_token():
    response = client.get("/auth/me", headers={"Authorization": "Bearer valid-token"})
    assert response.status_code == 200
    assert response.json()["id"] == "user-1"


def test_product_listing():
    response = client.get("/products")
    assert response.status_code == 200
    assert response.json()[0]["name"] == "Desk Lamp"


def test_admin_role_can_come_from_app_metadata():
    user = {
        "id": "admin-1",
        "user_metadata": {"full_name": "Admin User"},
        "app_metadata": {"role": "admin"},
    }

    assert require_admin(user) == user
