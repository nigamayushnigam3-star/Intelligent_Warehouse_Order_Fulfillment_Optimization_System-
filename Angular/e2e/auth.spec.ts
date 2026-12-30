/**
 * AUTH TESTS — PW-01 to PW-04
 * Tests login flow, error handling, logout, and route protection.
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

// ─── PW-01: Valid login redirects to role-specific home ───────────────────────
test('PW-01a: Admin login redirects to /dashboard/admin-home', async ({ page }) => {
  await loginAs(page, 'Admin1@gmail.com', 'Admin@123');
  await page.waitForURL(/dashboard\/admin-home/, { timeout: 10000 });
  await expect(page).toHaveURL(/dashboard\/admin-home/);
});

test('PW-01b: Customer login redirects to /dashboard/customer-home', async ({ page }) => {
  await loginAs(page, 'customer@gmail.com', 'Customer@123');
  await page.waitForURL(/dashboard\/customer-home/, { timeout: 10000 });
  await expect(page).toHaveURL(/dashboard\/customer-home/);
});

// ─── PW-02: Invalid credentials show safe error ───────────────────────────────
test('PW-02: Invalid credentials show error, no token stored', async ({ page }) => {
  await page.goto('/login');
  await page.waitForSelector('input[name="email"]');
  await page.fill('input[name="email"]', 'Admin1@gmail.com');
  await page.fill('input[name="password"]', 'wrongpassword');
  await page.click('button[type="submit"]');

  // Error box should appear
  const errorBox = page.locator('.error-box');
  await expect(errorBox).toBeVisible({ timeout: 5000 });

  const errorText = await errorBox.textContent();
  expect(errorText).toBeTruthy();

  // Error must NOT expose internals
  expect(errorText).not.toMatch(/stack trace/i);
  expect(errorText).not.toMatch(/sql/i);
  expect(errorText).not.toMatch(/exception/i);
  expect(errorText).not.toMatch(/traceback/i);

  // User-friendly message expected
  expect(errorText).toMatch(/invalid|incorrect|wrong|password|credentials/i);

  // No token should be stored
  const token = await page.evaluate(() => localStorage.getItem('token'));
  expect(token).toBeNull();

  // Still on login page
  await expect(page).toHaveURL(/\/login/);
});

// ─── PW-03: Logout clears session and blocks dashboard ───────────────────────
test('PW-03: Logout clears token and redirects to login', async ({ page }) => {
  // Login first
  await loginAs(page, 'Admin1@gmail.com', 'Admin@123');
  await page.waitForURL(/dashboard\/admin-home/, { timeout: 10000 });

  // Verify token exists
  const tokenBefore = await page.evaluate(() => localStorage.getItem('token'));
  expect(tokenBefore).toBeTruthy();

  // Click logout button
  await page.click('.logout-btn');
  await page.waitForURL(/\/login/, { timeout: 8000 });

  // Token cleared
  const tokenAfter = await page.evaluate(() => localStorage.getItem('token'));
  expect(tokenAfter).toBeNull();

  // Attempting to go to dashboard redirects to login
  await page.goto('/dashboard');
  await page.waitForURL(/\/login/, { timeout: 8000 });
  await expect(page).toHaveURL(/\/login/);
});

// ─── PW-04: Unauthenticated access to /dashboard redirects to /login ─────────
test('PW-04: Unauthenticated /dashboard access redirects to /login', async ({ page }) => {
  // Ensure no token
  await page.addInitScript(() => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
  });

  await page.goto('/dashboard');
  await page.waitForURL(/\/login/, { timeout: 8000 });
  await expect(page).toHaveURL(/\/login/);
});
