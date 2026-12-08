import { defineConfig } from '@playwright/test';

// Prüft die gebaute öffentliche Seite (_site) mit dem installierten Google Chrome.
export default defineConfig({
  testDir: '.',
  timeout: 120_000,
  workers: 1,
  use: { channel: 'chrome', baseURL: 'http://127.0.0.1:8778', viewport: { width: 1280, height: 800 } },
  webServer: { command: 'cd .. && sh web/build.sh && python3 -m http.server 8778 --bind 127.0.0.1 -d _site', url: 'http://127.0.0.1:8778', reuseExistingServer: false, timeout: 120_000, stdout: 'ignore' },
});
