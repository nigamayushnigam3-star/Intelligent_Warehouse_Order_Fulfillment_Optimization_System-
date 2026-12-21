# TEST AUTH — Authentication endpoint tests
# Tests:
#   1. Health check
#   2. Login success
#   3. Login fail (wrong password)
#   4. Login fail (wrong email)
#   5. Get current user (/auth/me)
#   6. No token → 401
#   7. Invalid token → 401 


import requests
import pytest
from tests.conftest import BASE_URL, get_token, auth_headers


class TestHealth:

    def test_health_check(self, server_running):
        """Backend chal raha hai."""
        resp = requests.get(f"{BASE_URL}/api/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "healthy"


class TestLogin:

    def test_login_success(self, server_running, admin_token):
        """Valid credentials → 200 + token milta hai."""
        assert admin_token is not None
        assert len(admin_token) > 10

    def test_login_wrong_password(self, server_running):
        """Wrong password → 401."""
        resp = requests.post(f"{BASE_URL}/auth/login", json={
            "email":    "AYUSHNIGAM@gmail.com",
            "password": "completely_wrong_password_xyz"
        })
        assert resp.status_code == 401
        assert "Invalid" in resp.json()["detail"]

    def test_login_wrong_email(self, server_running):
        """Non-existent email → 401."""
        resp = requests.post(f"{BASE_URL}/auth/login", json={
            "email":    "nonexistent_user_xyz@fake.com",
            "password": "anypassword"
        })
        assert resp.status_code == 401

    def test_login_missing_fields(self, server_running):
        """Missing password → 422 validation error."""
        resp = requests.post(f"{BASE_URL}/auth/login", json={
            "email": "test@test.com"
        })
        assert resp.status_code == 422


class TestGetMe:

    def test_get_me_success(self, server_running, admin_headers):
        """Valid token → /auth/me returns user info."""
        resp = requests.get(f"{BASE_URL}/auth/me", headers=admin_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert "user_id" in data
        assert "email" in data
        assert "roles" in data
        assert isinstance(data["roles"], list)
        assert len(data["roles"]) > 0

    def test_get_me_no_token(self, server_running):
        """No token → 401."""
        resp = requests.get(f"{BASE_URL}/auth/me")
        assert resp.status_code == 401

    def test_get_me_invalid_token(self, server_running):
        """Fake/invalid token → 401."""
        resp = requests.get(
            f"{BASE_URL}/auth/me",
            headers={"Authorization": "Bearer this.is.a.fake.token"}
        )
        assert resp.status_code == 401

    def test_admin_has_admin_role(self, server_running, admin_headers):
        """Admin login karo → roles mein 'Admin' hona chahiye."""
        resp = requests.get(f"{BASE_URL}/auth/me", headers=admin_headers)
        assert resp.status_code == 200
        roles = resp.json()["roles"]
        assert "Admin" in roles
