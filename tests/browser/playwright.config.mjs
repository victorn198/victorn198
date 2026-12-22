import { defineConfig } from '@playwright/test';
import path from 'node:path';
const root = path.resolve(import.meta.dirname,'../..');
const origin = process.env.PORTFOLIO_TEST_ORIGIN || 'http://127.0.0.1:4173';
if (!['127.0.0.1','localhost'].includes(new URL(origin).hostname)) throw Error('Portfolio browser checks require a local preview.');
export default defineConfig({
  testDir: '.', testMatch: '**/*.spec.mjs', timeout: 20000, workers: 1, retries: 0,
  reporter: 'list', use: { baseURL: origin + '/victorn198/', serviceWorkers: 'block', screenshot:'only-on-failure',
    viewport:{width:390,height:844}, launchOptions:{
      ...(process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE ? {executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE} : {})
    } },
  webServer: process.env.PORTFOLIO_TEST_ORIGIN ? undefined : {
    command:'python scripts/preview.py --root . --port 4173', cwd:root,
    url:origin+'/victorn198/', timeout:20000, reuseExistingServer:false
  }
});
