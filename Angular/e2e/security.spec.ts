/**
 * SECURITY TESTS — PW-22
 * Tests that an Admin cannot access warehouses belonging to another tenant.
 */

import { test, expect } from '@playwright/test';

// ─── PW-22: Cross-tenant warehouse access is denied ───────────────────────────
test('PW-22: Admin of tenant 2 cannot access a warehouse from a different tenant', async ({ page }) => {
  // Login as Admin of tenant 2
  const loginResponse = await page.request.post('http://localhost:8000/auth/login', {
    data: { email: 'Admin1@gmail.com', password: 'Admin@123' }
  });
  const { access_token } = await loginResponse.json();

  // Known warehouse IDs for tenant 2: 2, 3, 4, 5, 7
  // Try to access warehouse_id = 1 which does NOT belong to tenant 2
  const response = await page.request.get('http://localhost:8000/warehouses/1', {
    headers: { Authorization: `Bearer ${access_token}` }
  });

  // Should return 404 (not found in tenant's scope) or 403 (forbidden)
  expect([403, 404]).toContain(response.status());
});

test('PW-22b: Unauthenticated request to warehouses returns 401', async ({ page }) => {
  // No auth token
  const response = await page.request.get('http://localhost:8000/warehouses/');
  expect([401, 403]).toContain(response.status());
});

test('PW-22c: Customer cannot access another customer order via API', async ({ page }) => {
  // Login as customer (user_id=8)
  const loginResponse = await page.request.post('http://localhost:8000/auth/login', {
    data: { email: 'customer@gmail.com', password: 'Customer@123' }
  });
  const { access_token } = await loginResponse.json();

  // Order #9 belongs to customerr (user_id=9), not customer (user_id=8)
  const response = await page.request.get('http://localhost:8000/orders/9', {
    headers: { Authorization: `Bearer ${access_token}` }
  });

  // Should be forbidden
  expect([403, 404]).toContain(response.status());
});
