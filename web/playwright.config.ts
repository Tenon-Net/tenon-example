import { defineConfig } from '@playwright/test'
import { randomUUID } from 'node:crypto'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { mkdtempSync } from 'node:fs'
import { resolvePortPair } from './e2e/portPair.mjs'

/**
 * 收口配置:固定 127.0.0.1 + 本 run 端口;reuseExistingServer 恒 false。
 * 忽略 TENON_WEB_BASE。CI 必须注入唯一 TENON_E2E_*_PORT。
 */
const { apiPort, webPort } = await resolvePortPair({ apiMin: 21000, webMin: 32000, span: 4000 })
const webUrl = `http://127.0.0.1:${webPort}`
const apiUrl = `http://127.0.0.1:${apiPort}`
process.env.TENON_E2E_API_BASE = apiUrl
const adminPassword = process.env.TENON_E2E_PASSWORD ?? `${randomUUID()}Aa1!`
process.env.TENON_E2E_PASSWORD = adminPassword
const resources = process.env.TENON_E2E_RESOURCES ?? mkdtempSync(join(tmpdir(), 'tenon-example-e2e-'))
process.env.TENON_E2E_RESOURCES = resources
const databaseFile = join(resources, 'admin.db')
process.env.TENON_E2E_UPGRADE_STATE ??= join(resources, 'upgrade-state.json')
process.env.TENON_E2E_UPGRADE_PASSWORD ??= `${randomUUID()}Aa1!`

export default defineConfig({
  testDir: './e2e',
  timeout: 120_000, // Real rate-limit backoff can consume a one-minute window.
  fullyParallel: false,
  workers: 1,
  use: {
    baseURL: webUrl,
    trace: 'retain-on-failure',
    launchOptions: process.env.TENON_E2E_BROWSER ? { executablePath: process.env.TENON_E2E_BROWSER } : {},
  },
  webServer: [
    {
      // Build the consumer host before npm run test:e2e; never build both stacks concurrently.
      command: 'dotnet run --no-build -c Release --no-launch-profile --project ../tenon-example.csproj',
      url: `${apiUrl}/health`,
      reuseExistingServer: false,
      timeout: 120_000,
      env: {
        ASPNETCORE_URLS: apiUrl,
        ASPNETCORE_ENVIRONMENT: 'Development',
        TenonAdmin__Database__ConnectionString: `Data Source=${databaseFile}`,
        TenonAdmin__Seed__AdminPassword: adminPassword,
        TenonAdmin__Jwt__SecretKey: `${randomUUID()}${randomUUID()}`,
        TenonAdmin__Upload__RootPath: join(resources, 'upload'),
        TenonAdmin__Security__Totp__Enabled: 'true',
      },
    },
    {
      command: `node ./node_modules/vite/bin/vite.js --host 127.0.0.1 --port ${webPort} --strictPort`,
      url: webUrl,
      reuseExistingServer: false,
      timeout: 60_000,
      env: { TENON_API_TARGET: apiUrl },
    },
  ],
})
