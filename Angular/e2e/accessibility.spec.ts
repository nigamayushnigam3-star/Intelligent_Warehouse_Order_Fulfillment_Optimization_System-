/**
 * ACCESSIBILITY TESTS — PW-24
 * Tests keyboard navigation on the login form.
 */

import { test, expect } from '@playwright/test';

// ─── PW-24: Keyboard navigation on login form ─────────────────────────────────
test('PW-24: Tab key navigates through login form fields and Enter submits', async ({ page }) => {
  await page.goto('/login');
  await page.waitForSelector('input[name="email"]');

  // Focus the email field directly (simulate clicking into form area)
  await page.locator('input[name="email"]').focus();
  expect(await page.locator('input[name="email"]').evaluate((el: HTMLElement) =>
    el === document.activeElement
  )).toBe(true);

  // Fill email
  await page.keyboard.type('Admin1@gmail.com');

  // Tab to password field
  await page.keyboard.press('Tab');

  // Password field should now be focused
  const passwordFocused = await page.locator('input[name="password"]').evaluate(
    (el: HTMLElement) => el === document.activeElement
  );
  expect(passwordFocused).toBe(true);

  // Fill password
  await page.keyboard.type('Admin@123');

  // Tab to submit button
  await page.keyboard.press('Tab');
  const submitFocused = await page.locator('button[type="submit"]').evaluate(
    (el: HTMLElement) => el === document.activeElement
  );
  expect(submitFocused).toBe(true);

  // Press Enter to submit
  await page.keyboard.press('Enter');

  // Should navigate to admin dashboard
  await page.waitForURL(/dashboard\/admin-home/, { timeout: 10000 });
  await expect(page).toHaveURL(/dashboard\/admin-home/);
});

test('PW-24b: Login form fields are reachable with Tab from page start', async ({ page }) => {
  await page.goto('/login');
  await page.waitForSelector('input[name="email"]');

  // Tab from the page start to find interactive elements
  // The back-logo link comes first, then form fields
  let emailFocused = false;

  // Keep pressing Tab until we hit the email input or run out of tabs
  for (let i = 0; i < 10; i++) {
    await page.keyboard.press('Tab');
    emailFocused = await page.locator('input[name="email"]').evaluate(
      (el: HTMLElement) => el === document.activeElement
    );
    if (emailFocused) break;
  }

  expect(emailFocused).toBe(true);

  // Tab to password
  await page.keyboard.press('Tab');
  const passwordFocused = await page.locator('input[name="password"]').evaluate(
    (el: HTMLElement) => el === document.activeElement
  );
  expect(passwordFocused).toBe(true);

  // Tab to submit
  await page.keyboard.press('Tab');
  const submitFocused = await page.locator('button[type="submit"]').evaluate(
    (el: HTMLElement) => el === document.activeElement
  );
  expect(submitFocused).toBe(true);
});
