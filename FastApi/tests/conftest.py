# =============================================
# CONFTEST.PY — Pytest Fixtures
# =============================================
# Yeh file test helpers provide karti hai:
#   - base_url: backend URL
#   - admin_token(): Admin ka JWT token
#   - customer_token(): Customer ka JWT token
#   - wm_token(): Warehouse Manager ka JWT token
#
# NOTE: Tests live server pe chalte hain
#       Server pehle start karo:
#       uvicorn app.main:app --reload
# =============================================

import pytest
import requests

BASE_URL = "http://localhost:8000"


def get_token(email: str, password: str) -> str | None:
    """Login karke token lo."""
    resp = requests.post(f"{BASE_URL}/auth/login", json={
        "email":    email,
        "password": password
    })
    if resp.status_code == 200:
        return resp.json().get("access_token")
    return None


def auth_headers(token: str) -> dict:
    """Authorization header banao."""
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(scope="session")
def base_url():
    return BASE_URL


@pytest.fixture(scope="session")
def server_running():
    """Check karo server chal raha hai."""
    try:
        resp = requests.get(f"{BASE_URL}/api/health", timeout=5)
        if resp.status_code == 200:
            return True
    except Exception:
        pass
    pytest.skip("Backend server not running. Start with: uvicorn app.main:app --reload")


# -----------------------------------------------
# Admin credentials — apna sahi email/password daalo
# -----------------------------------------------
ADMIN_EMAIL    = "AYUSHNIGAM@gmail.com"
ADMIN_PASSWORD = "Admin@12345"


@pytest.fixture(scope="session")
def admin_token(server_running, base_url):
    """Admin JWT token."""
    token = get_token(ADMIN_EMAIL, ADMIN_PASSWORD)
    if not token:
        pytest.skip(f"Could not login as admin ({ADMIN_EMAIL}). Check credentials in conftest.py")
    return token


@pytest.fixture(scope="session")
def admin_headers(admin_token):
    return auth_headers(admin_token)
