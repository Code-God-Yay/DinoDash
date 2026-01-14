const { test, expect } = require('@playwright/test');

// NOTE: Start a static server before running tests: e.g. `python -m http.server 8000` from the `web/` folder
const BASE = process.env.BASE_URL || 'http://localhost:8000';

test('hero preview element and download links present', async ({ page }) => {
  await page.goto(BASE);
  // check that either video or canvas is visible (allow both present but one should be visible)
  const videoVisible = await page.locator('#hero-video').isVisible().catch(() => false);
  const canvasVisible = await page.locator('#gameCanvas').isVisible().catch(() => false);
  expect(videoVisible || canvasVisible).toBeTruthy();
  // image-track should contain at least one image
  const images = page.locator('#image-track .image');
  expect(await images.count()).toBeGreaterThan(0);
  // at least one download link should be present
  const downloads = page.locator('a.btn-download');
  expect(await downloads.count()).toBeGreaterThan(0);
  for (let i = 0; i < await downloads.count(); i++) {
    const href = await downloads.nth(i).getAttribute('href');
    expect(href).toBeTruthy();
    // href should point to /downloads or assets
    expect(href.startsWith('/downloads') || href.startsWith('/assets')).toBeTruthy();
  }
});
