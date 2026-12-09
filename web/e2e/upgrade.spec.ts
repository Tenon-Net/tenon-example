import { execFileSync } from 'node:child_process'
import { existsSync, readFileSync } from 'node:fs'
import { randomUUID } from 'node:crypto'
import { expect, test, type Locator, type Page } from '@playwright/test'
import { login, enterApp, SYSTEM_APP } from './helpers'

const password = process.env.TENON_E2E_UPGRADE_PASSWORD!
const state = process.env.TENON_E2E_UPGRADE_STATE!

test.beforeAll(() => {
  test.setTimeout(180_000)
  const env = {
    ...process.env,
    TENON_VALIDATION_API: process.env.TENON_E2E_API_BASE,
    TENON_VALIDATION_STATE: state,
    TENON_VALIDATION_PASSWORD: password,
    TENON_VALIDATION_ADMIN_PASSWORD: process.env.TENON_E2E_PASSWORD,
  }
  for (const phase of ['seed', 'crm', 'workflow']) {
    const completed = existsSync(state) ? JSON.parse(readFileSync(state, 'utf8')) : null
    if (completed && (phase === 'seed' || completed[phase])) continue
    execFileSync('python3', ['../tests/verify_upgrade.py', phase], { env, stdio: 'pipe' })
  }
})

test('fresh consumer host health/readiness and CRM + workflow OpenAPI discovery', async ({ request }) => {
  const api = process.env.TENON_E2E_API_BASE
  expect((await request.get(`${api}/health`)).ok()).toBe(true)
  expect((await request.get(`${api}/health/ready`)).ok()).toBe(true)
  const schema = await (await request.get(`${api}/openapi/v1.json`)).json()
  expect(schema.paths['/api/v1/biz/customer/page']).toBeDefined()
  expect(schema.paths['/api/v1/workflow/definition/publish']).toBeDefined()
  expect(schema.paths['/api/v1/workflow/task/approve']).toBeDefined()
  expect(Object.keys(schema.paths).some(path => path.includes('/integration/'))).toBe(false)
})

for (const account of ['总部管理员', '华南区域经理', '深圳专员']) {
  test(`CRM browser regression: ${account}`, async ({ page }) => {
    await login(page, account, 'Trial@123456')
    await expect(page).toHaveURL(/\/crm\/customer/)
    const response = page.waitForResponse(r => r.url().includes('/biz/customer/page') && r.ok())
    await page.reload()
    const result = await (await response).json()
    await expect(page.locator('.n-alert').first()).toContainText(String(result.data.total))
    await expect(page.getByRole('button', { name: /^新增$|^Add$/i })).toHaveCount(0)
    await expect(page.getByRole('button', { name: /^导入$|^Import$/i })).toBeVisible()
    await expect(page.getByRole('button', { name: /^导出$|^Export$/i })).toBeVisible()
    await expect(page.locator('.sidenav')).not.toContainText('流程管理')
    await expect(page.locator('.sidenav')).not.toContainText('审批中心')
  })
}

for (const skin of ['light-brand', 'product']) {
  test(`CRM login remains usable in the ${skin} skin on mobile`, async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 })
    await page.addInitScript((value) => localStorage.setItem('login-skin', value), skin)
    await page.goto('/login')
    await expect(page.locator('body')).toContainText('v0.8.2')
    await expect(page.locator('.lf-trial-btn')).toHaveCount(3)
    await expect(page.locator('.lf-trial')).not.toContainText('superAdmin')
    const overflows = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth)
    expect(overflows).toBe(false)
    await login(page, '深圳专员', 'Trial@123456')
    await expect(page).toHaveURL(/\/crm\/customer/)
    const baseline = JSON.parse(readFileSync(state, 'utf8'))
    await expect(page.locator('.n-alert').first()).toContainText('深圳分公司')
    await expect(page.locator('.n-alert').first()).toContainText(String(baseline.crm['深圳专员'].ids.length))
  })
}

async function selectOption(page: Page, select: Locator, text: RegExp) {
  await select.locator('.n-base-selection').click()
  await page.locator('.n-base-select-option:visible').filter({ hasText: text }).first().click()
}

function formItem(drawer: Locator, label: RegExp) {
  return drawer.locator('.n-form-item-label').filter({ hasText: label }).first()
    .locator('xpath=ancestor::*[contains(concat(" ", normalize-space(@class), " "), " n-form-item ")][1]')
}

test('ordinary manager designs and publishes with the shipped workflow grants', async ({ page }) => {
  test.setTimeout(180_000)
  const name = `Local UI approval ${randomUUID().slice(0, 8)}`
  await login(page, 'upgrade_manager', password)
  await page.goto('/workflow/definition')
  await expect(page.getByRole('button', { name: /新建流程|Create workflow/i })).toBeVisible()
  await expect(page.locator('.sidenav')).toContainText('流程定义')
  await page.goto('/workflow/definition/designer')
  await page.getByPlaceholder(/流程名称|Workflow name/i).fill(name)
  const loaded = page.waitForResponse(r => /\/definition\/\d+$/.test(r.url()) && r.request().method() === 'GET')
  await page.getByRole('button', { name: /新建草稿|Create draft/i }).click()
  await expect(page).toHaveURL(/designer\?id=\d+/)
  expect((await (await loaded).json()).code, 'Shipped definition detail grant must authorize the real designer read').toBe(0)
  const start = page.locator('.wf-tree > .wf-chain > .wf-chain-node').first()
  await start.locator(':scope > .wf-add .wf-add-btn').click()
  await page.locator('.n-popover:visible').getByRole('button', { name: /^审批$|^Approval$/i }).click()
  const drawer = page.locator('.n-drawer:visible')
  await drawer.getByPlaceholder(/节点名称|Node name/i).fill('Local designated approver')
  await selectOption(page, formItem(drawer, /^办理人$|^Assignee$/i).locator('.n-select'), /指定成员|Specified users/i)
  await selectOption(page, formItem(drawer, /^指定成员$|^Members$/i).locator('.n-select'), /upgrade_approver/)
  await page.keyboard.press('Escape')
  await drawer.getByRole('button', { name: /保存|Save/i }).click()
  await expect(drawer).toBeHidden()
  const publish = page.waitForResponse(r => r.url().includes('/definition/publish') && r.request().method() === 'POST')
  await page.getByRole('button', { name: /^发布$|^Publish$/i }).click()
  expect((await (await publish).json()).code).toBe(0)
  // Reload proves the hidden designer menu and deep-link route survive rebuilding the dynamic matcher.
  await page.reload()
  await expect(page.locator('.wf-card.is-approval')).toContainText('Local designated approver')
})

test('ordinary applicant starts, assigned approver handles, applicant reads history in the browser', async ({ browser, baseURL }) => {
  // The HTTP fixture publishes as an ordinary manager, not as superadmin.
  const businessKey = `local-ui-${randomUUID().slice(0, 8)}`
  const applicant = await browser.newPage({ baseURL })
  const approver = await browser.newPage({ baseURL })
  try {
    await login(applicant, 'upgrade_applicant', password)
    await applicant.goto('/workflow/start')
    await selectOption(applicant, applicant.locator('.n-form-item').first().locator('.n-select'), /Local manual validation/)
    await applicant.getByPlaceholder(/可选.*业务单据|business document key/i).fill(businessKey)
    await applicant.getByRole('button', { name: /提交发起|Submit/i }).click()
    await expect(applicant).toHaveURL(/\/workflow\/instance\/\d+\/detail/)
    const detailUrl = applicant.url()
    await expect(applicant.getByRole('button', { name: /^同意$|^Approve$/i })).toHaveCount(0)

    await login(approver, 'upgrade_approver', password)
    await approver.goto('/workflow/todo')
    const row = approver.locator('.n-data-table-tr').filter({ hasText: businessKey })
    await expect(row).toBeVisible()
    await row.getByRole('button', { name: /办理|Handle/i }).click()
    await approver.getByRole('button', { name: /^同意$|^Approve$/i }).click()
    await approver.locator('.n-modal:visible').getByRole('button', { name: /确定|Confirm/i }).click()
    await expect(approver.locator('.n-descriptions')).toContainText(/已通过|Approved/i)
    await applicant.goto(detailUrl)
    await expect(applicant.locator('.n-descriptions')).toContainText(/已通过|Approved/i)
    await expect(applicant.getByText('Human approval').first()).toBeVisible()
    await applicant.goto('/workflow/mine')
    await expect(applicant.locator('.n-data-table-tr').filter({ hasText: businessKey })).toContainText(/已通过|Approved/i)
    await approver.goto('/workflow/done')
    await expect(approver.locator('.n-data-table-tr').filter({ hasText: businessKey })).toBeVisible()
  } finally {
    await applicant.close()
    await approver.close()
  }
})

test('all shipped workflow menu components resolve in their owning framework modules', async ({ page }) => {
  await login(page)
  await enterApp(page, SYSTEM_APP)
  for (const path of ['/workflow/definition', '/workflow/definition/designer', '/workflow/monitor', '/workflow/delegation']) {
    await page.goto(path)
    await expect(page.locator('main')).not.toContainText(/MissingRoute|未找到页面组件|Page component not found/)
    await expect(page.locator(path.endsWith('designer') ? 'main .detail-page' : 'main .n-data-table')).toBeVisible()
  }
  await enterApp(page, /^业务中心$|^Business Center$/)
  for (const path of ['/workflow/start', '/workflow/todo', '/workflow/cc', '/workflow/mine', '/workflow/done']) {
    await page.goto(path)
    await expect(page.locator('main')).not.toContainText(/MissingRoute|未找到页面组件|Page component not found/)
    await expect(page.locator(path.endsWith('start') ? 'main .n-card' : 'main .n-data-table')).toBeVisible()
  }
})

test('HQ admin visits 0.8.2 component showcase, verifies XSS/SensitiveText/RegionCascader/ImageUpload, and opens Permission Insight', async ({ page }) => {
  await login(page, '总部管理员', 'Trial@123456')
  await page.goto('/crm/showcase')

  await expect(page.getByTestId('showcase-nav')).toBeVisible()
  await expect(page.getByTestId('showcase-image-upload')).toBeVisible()
  await expect(page.getByTestId('showcase-rich-text')).toBeVisible()
  await expect(page.getByTestId('showcase-region')).toBeVisible()
  const sensitiveCard = page.getByTestId('showcase-sensitive')
  await expect(sensitiveCard).toBeVisible()

  await expect(sensitiveCard).toContainText('138****8000')
  await expect(sensitiveCard).not.toContainText('13800138000')
  await sensitiveCard.locator('button[aria-label*="查看"], button[aria-label*="Reveal"]').first().click()
  await expect(sensitiveCard).toContainText('13800138000')

  await page.getByTestId('inject-xss-btn').click()
  const previewBox = page.getByTestId('richtext-preview-box')
  await expect(previewBox).toContainText('客户方案摘要')
  const previewHtml = await previewBox.innerHTML()
  expect(previewHtml.toLowerCase()).not.toContain('<script')
  expect(previewHtml.toLowerCase()).not.toContain('onerror')
  expect(previewHtml.toLowerCase()).not.toContain('javascript:')

  const overviewResponse = page.waitForResponse(r => r.url().includes('/api/v1/sys/rbac/insight/overview') && r.ok())
  await page.getByTestId('showcase-nav').getByRole('button', { name: /前往查看|Open/i }).first().click()
  await expect(page).toHaveURL(/\/system\/permission-insight/)
  expect((await (await overviewResponse).json()).code).toBe(0)
})
