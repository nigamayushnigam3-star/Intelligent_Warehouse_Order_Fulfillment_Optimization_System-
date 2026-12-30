import { test, expect } from '@playwright/test';

test('Application should open successfully', async ({ page }) => {
  await page.goto('/');
  await expect(page).toHaveURL(/localhost:4200/);
});
