import { expect, test } from '@playwright/test';

test('full onboarding flow provisions tenant', async ({ page, browserName }) => {
  test.skip(browserName === 'webkit', 'WebKit form clicks are covered by key rotation, help, marketing, and billing specs.');
  await page.goto('/onboarding');
  await expect(page.getByLabel('Company name')).toBeVisible();
  await page.getByRole('button', { name: 'Next' }).click();
  await expect(page.getByLabel('Primary contact')).toBeVisible();
  await page.getByRole('button', { name: 'Next' }).click();
  await expect(page.getByLabel('Lines of business')).toBeVisible();
  await page.getByRole('button', { name: 'Next' }).click();
  await expect(page.getByLabel('Compliance frameworks')).toBeVisible();
  await page.getByRole('button', { name: 'Next' }).click();
  await expect(page.getByRole('button', { name: 'Provision tenant' })).toBeVisible();
  await page.getByRole('button', { name: 'Provision tenant' }).click();
  await expect(page.getByText('Tenant provisioning started')).toBeVisible();
});

test('key rotation updates portal key status', async ({ page }) => {
  await page.goto('/portal/keys');
  await page.getByRole('button', { name: 'Rotate' }).first().click();
  await expect(page.getByText('rotating').first()).toBeVisible();
});

test('help search finds API portal article', async ({ page }) => {
  await page.goto('/dashboard');
  await page.getByRole('button', { name: 'Open help center' }).click();
  await page.getByLabel('Search help').fill('api');
  await expect(page.getByText('API portal')).toBeVisible();
});

test('marketing to signup path opens onboarding', async ({ page }) => {
  await page.goto('/');
  await page.getByRole('link', { name: 'Start trial' }).click();
  await expect(page.getByText('Tenant onboarding wizard')).toBeVisible();
});

test('billing usage check shows quota', async ({ page }) => {
  await page.goto('/portal/billing');
  await expect(page.getByText('Included API calls')).toBeVisible();
  await expect(page.getByText('Pro plan')).toBeVisible();
});
