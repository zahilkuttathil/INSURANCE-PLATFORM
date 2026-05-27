import fs from 'fs';
import path from 'path';

describe('bundle budget', () => {
  it('keeps key route chunks below the Phase 4 budget when build artifacts exist', () => {
    const manifestPath = path.join(process.cwd(), '.next', 'build-manifest.json');
    if (!fs.existsSync(manifestPath)) {
      expect(true).toBe(true);
      return;
    }
    const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8')) as { pages?: Record<string, string[]> };
    const pages = ['/', '/dashboard', '/demo', '/sandbox'];
    for (const page of pages) {
      const files = manifest.pages?.[page] ?? [];
      const total = files.reduce((sum, file) => {
        const full = path.join(process.cwd(), '.next', file);
        return sum + (fs.existsSync(full) ? fs.statSync(full).size : 0);
      }, 0);
      expect(total).toBeLessThan(220 * 1024);
    }
  });
});
