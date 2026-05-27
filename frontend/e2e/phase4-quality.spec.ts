import { test, expect } from '@playwright/test';

test('full demo theater scenario 1 walkthrough', async ({ page }) => {
  await page.goto('/demo');
  await expect(page.getByRole('heading', { name: /Executive demo theater/i })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Medical claim adjudication with rules trace' })).toBeVisible();
  await page.getByRole('button', { name: 'Play' }).click();
  await expect(page.getByRole('button', { name: 'Pause' })).toBeVisible();
  await page.getByRole('button', { name: 'Skip' }).click();
  await expect(page.getByRole('heading', { name: 'Policy context' })).toBeVisible();
});

test('locale switch flow', async ({ page }) => {
  await page.goto('/dashboard');
  await page.getByLabel('Locale').selectOption('fr-CA');
  await expect(page.getByText('Assurance FSI')).toBeVisible();
});

test('dark-mode toggle persistence', async ({ page }) => {
  await page.goto('/dashboard');
  await page.getByLabel('Theme').selectOption('dark');
  await expect(page.locator('html')).toHaveClass(/dark/);
  await page.reload();
  await expect(page.locator('html')).toHaveClass(/dark/);
});

test('keyboard navigation through dashboard', async ({ page }) => {
  await page.goto('/dashboard');
  await expect(page.getByLabel('Search')).toBeVisible();
  await page.waitForTimeout(500);
  await page.evaluate(() => window.dispatchEvent(new KeyboardEvent('keydown', { key: '?' })));
  await expect(page.getByRole('dialog', { name: 'Keyboard shortcuts' })).toBeVisible();
  await page.keyboard.press('Escape');
  await page.keyboard.press('g');
  await page.keyboard.press('d');
  await expect(page).toHaveURL(/\/dashboard/);
  await page.keyboard.press('/');
  await expect(page.getByLabel('Search')).toBeFocused();
});

test('cookie consent can be accepted', async ({ page }) => {
  await page.goto('/dashboard');
  await expect(page.getByLabel('Cookie consent')).toBeVisible();
  await page.getByRole('button', { name: 'Accept' }).click();
  await expect(page.getByLabel('Cookie consent')).toBeHidden();
});

test('PWA install prompt happens when browser supports beforeinstallprompt', async ({ page }) => {
  await page.goto('/dashboard');
  await page.waitForTimeout(500);
  await page.evaluate(() => {
    const event = new Event('beforeinstallprompt', { cancelable: true }) as Event & { prompt: () => Promise<void>; userChoice: Promise<{ outcome: string }> };
    event.prompt = () => Promise.resolve();
    event.userChoice = Promise.resolve({ outcome: 'accepted' });
    window.dispatchEvent(event);
  });
  await expect(page.getByRole('button', { name: 'Install app' })).toBeVisible();
});
