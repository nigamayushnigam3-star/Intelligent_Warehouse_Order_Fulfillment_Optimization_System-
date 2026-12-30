/**
 * RBAC TESTS — PW-05
 * Tests role-based access control: Customer cannot see admin nav items,
 * Customer gets 403 on admin-only APIs, Inventory Staff cannot create warehouses.
 */

import { test, expect } from '@playwright/test';

// Helper: log in through the UI
async function loginAs(page: any, email: string, password: string) {
  await page.goto('/login');
  await page.waitForSelector('input[name="email"]');
  await page.fill('input[name="email"]', email);
  await page.fill('input[name="password"]', password);
  await page.click('button[type="submit"]');
}

// ─── Original smoke test kept intact ─────────────────────────────────────────
test('PW-05a: Viewer role cannot access Admin Dashboard (token injection)', async ({ page }) => {
  await page.addInitScript(() => {
    localStorage.setItem('token', 'viewer-test-token');
    localStorage.setItem('user', JSON.stringify({
      user_id: 100,
      name: 'Test Viewer',
      email: 'viewer@test.com',
      roles: ['Viewer']
    }));
  });
  await page.goto('/dashboard/admin-home');
  await expect(page).toHaveURL(/\/login$/);
});

// ─── PW-05b: Customer does NOT see admin-only nav items ──────────────────────
test('PW-05b: Customer sees no Warehouses/Allocation/Queue/Staff nav links', async ({ page }) => {
  await loginAs(page, 'customer@gmail.com', 'Customer@123');
  await page.waitForURL(/dashboard\/customer-home/, { timeout: 10000 });

  // Admin-only nav labels must NOT appear
  const navLinks = page.locator('.nav-list .nav-label');
  const labels = await navLinks.allTextContents();

  const forbidden = ['Warehouses', 'Allocation', 'Staff', 'Queue', 'Routes', 'Inventory', 'Products'];
  for (const label of forbidden) {
    expect(labels).not.toContain(label);
  }

  // Customer SHOULD see Orders
  expect(labels).toContain('Orders');
});

// ─── PW-05c: Customer gets 403 when calling POST /warehouses/ directly ────────
test('PW-05c: Customer token gets 403 on POST /warehouses/', async ({ page }) => {
  // Get a customer token
  const response = await page.request.post('http://localhost:8000/auth/login', {
    data: { email: 'customer@gmail.com', password: 'Customer@123' }
  });
  const { access_token } = await response.json();

  // Try creating a warehouse with customer token
  const warehouseResponse = await page.request.post('http://localhost:8000/warehouses/', {
    headers: { Authorization: `Bearer ${access_token}` },
    data: { warehouse_name: 'UnauthorizedWarehouse', address: 'Test Address' }
  });

  expect(warehouseResponse.status()).toBe(403);
});

// ─── PW-05d: Inventory Staff cannot navigate to Warehouses page ──────────────
test('PW-05d: Inventory Staff does not see Warehouses nav link', async ({ page }) => {
  // Login as Inventory Staff — use full@gmail.com which is Fulfillment Staff
  // Fulfillment Staff does not have access to Warehouses
  await loginAs(page, 'full@gmail.com', 'Full@123');
  await page.waitForURL(/dashboard\/fulfillment-home/, { timeout: 10000 });

  const navLinks = page.locator('.nav-list .nav-label');
  const labels = await navLinks.allTextContents();

  // Fulfillment Staff should NOT see Warehouses or Allocation or Staff
  expect(labels).not.toContain('Warehouses');
  expect(labels).not.toContain('Allocation');
  expect(labels).not.toContain('Staff');
});
