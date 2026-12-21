# =============================================
# TEST RBAC — Role-Based Access Control tests
# =============================================
# Tests:
#   1. Admin can create staff ✅
#   2. No token → cannot create staff ❌
#   3. Customer token → cannot create staff ❌
#   4. Admin can list warehouses ✅
#   5. No token → cannot list warehouses ❌
#   6. Admin can list products ✅
#   7. No token → cannot list products ❌
#   8. Admin can run allocation ✅
#   9. No token → cannot run allocation ❌
# =============================================

import requests
import pytest
from tests.conftest import BASE_URL, auth_headers


class TestStaffCreation:

    def test_admin_can_access_create_staff(self, server_running, admin_headers):
        """Admin token se /admin/create-staff accessible hona chahiye."""
        # Duplicate email se test karo — 400 expected (not 401/403)
        resp = requests.post(
            f"{BASE_URL}/admin/create-staff",
            headers=admin_headers,
            json={
                "name":      "Test Staff",
                "email":     "AYUSHNIGAM@gmail.com",  # existing email
                "password":  "test1234",
                "role_name": "Inventory Staff"
            }
        )
        # 400 = email exists (admin got through auth) ✅
        # 401/403 = auth failed ❌
        assert resp.status_code != 401, "Admin should not get 401"
        assert resp.status_code != 403, "Admin should not get 403"

    def test_no_token_cannot_create_staff(self, server_running):
        """Token nahi → 401."""
        resp = requests.post(
            f"{BASE_URL}/admin/create-staff",
            json={
                "name":      "Test",
                "email":     "test@test.com",
                "password":  "test1234",
                "role_name": "Inventory Staff"
            }
        )
        assert resp.status_code == 401


class TestWarehouseAccess:

    def test_admin_can_list_warehouses(self, server_running, admin_headers):
        """Admin → GET /warehouses/ → 200."""
        resp = requests.get(f"{BASE_URL}/warehouses/", headers=admin_headers)
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_no_token_cannot_list_warehouses(self, server_running):
        """No token → 401."""
        resp = requests.get(f"{BASE_URL}/warehouses/")
        assert resp.status_code == 401

    def test_no_token_cannot_create_warehouse(self, server_running):
        """No token → cannot create warehouse → 401."""
        resp = requests.post(
            f"{BASE_URL}/warehouses/",
            json={"warehouse_name": "Test WH", "address": "Test"}
        )
        assert resp.status_code == 401


class TestProductAccess:

    def test_admin_can_list_products(self, server_running, admin_headers):
        """Admin → GET /products/ → 200."""
        resp = requests.get(f"{BASE_URL}/products/", headers=admin_headers)
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_no_token_cannot_list_products(self, server_running):
        """No token → 401."""
        resp = requests.get(f"{BASE_URL}/products/")
        assert resp.status_code == 401


class TestInventoryAccess:

    def test_admin_can_list_inventory(self, server_running, admin_headers):
        """Admin → GET /inventory/ → 200."""
        resp = requests.get(f"{BASE_URL}/inventory/", headers=admin_headers)
        assert resp.status_code == 200

    def test_no_token_cannot_list_inventory(self, server_running):
        """No token → 401."""
        resp = requests.get(f"{BASE_URL}/inventory/")
        assert resp.status_code == 401


class TestOrderAccess:

    def test_admin_can_list_orders(self, server_running, admin_headers):
        """Admin → GET /orders/ → 200."""
        resp = requests.get(f"{BASE_URL}/orders/", headers=admin_headers)
        assert resp.status_code == 200

    def test_no_token_cannot_list_orders(self, server_running):
        """No token → 401."""
        resp = requests.get(f"{BASE_URL}/orders/")
        assert resp.status_code == 401


class TestQueueAccess:

    def test_admin_can_view_queue(self, server_running, admin_headers):
        """Admin → GET /queue/ → 200."""
        resp = requests.get(f"{BASE_URL}/queue/", headers=admin_headers)
        assert resp.status_code == 200

    def test_no_token_cannot_view_queue(self, server_running):
        """No token → 401."""
        resp = requests.get(f"{BASE_URL}/queue/")
        assert resp.status_code == 401


class TestAdminOnlyEndpoints:

    def test_no_token_cannot_delete_warehouse(self, server_running):
        """No token → cannot delete warehouse → 401."""
        resp = requests.delete(f"{BASE_URL}/warehouses/999")
        assert resp.status_code == 401

    def test_no_token_cannot_delete_product(self, server_running):
        """No token → cannot delete product → 401."""
        resp = requests.delete(f"{BASE_URL}/products/999")
        assert resp.status_code == 401

    def test_no_token_cannot_update_priority(self, server_running):
        """No token → cannot update queue priority → 401."""
        resp = requests.patch(
            f"{BASE_URL}/queue/priority",
            json={"order_id": 1, "new_priority": 10}
        )
        assert resp.status_code == 401
