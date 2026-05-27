const { execFileSync } = require('node:child_process');
const routes = ['/', '/dashboard', '/lobs'];
for (const route of routes) {
  const name = route === '/' ? 'landing' : route.slice(1);
  execFileSync('npx', ['lighthouse', `http://127.0.0.1:3000${route}`, '--only-categories=performance,accessibility,best-practices', '--preset=desktop', '--chrome-flags=--headless', '--output=json', `--output-path=.lighthouse-${name}.json`], { stdio: 'inherit', shell: true });
}
