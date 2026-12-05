import { defineConfig } from '@playwright/test';
export default defineConfig({
  testDir: './e2e', workers: 1, retries: 0, timeout: 30000,
  use: { baseURL: 'http://localhost:5173', channel: 'msedge', viewport: {width:1440,height:1050}, trace:'retain-on-failure' },
  webServer: [
    {command: '..\\backend\\.venv\\Scripts\\python.exe ..\\backend\\tests\\browser_server.py',url:'http://localhost:8000/ready',env:{PYTHONPATH:'../backend'},reuseExistingServer:false,timeout:60000},
    {command:'npm run dev',url:'http://localhost:5173',reuseExistingServer:false,timeout:60000},
  ],
});
