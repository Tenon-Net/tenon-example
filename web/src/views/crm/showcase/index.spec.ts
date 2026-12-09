import { afterEach, describe, expect, it, vi } from 'vitest'
import { createApp, h, nextTick, type App } from 'vue'
import { NMessageProvider } from 'naive-ui'
import { createPinia, setActivePinia } from 'pinia'
import { i18n } from '@/locales'
import ShowcaseView from './index.vue'

vi.mock('vue-router', async (importOriginal) => {
  const actual = await importOriginal<typeof import('vue-router')>()
  return {
    ...actual,
    useRouter: () => ({ push: vi.fn(), replace: vi.fn() }),
  }
})

vi.mock('@/composables/useModule', () => ({
  useModule: () => ({ enter: vi.fn(), switchModule: vi.fn(), enterInitial: vi.fn(), setDefault: vi.fn() }),
}))

let app: App<Element> | undefined

async function flush() {
  await vi.dynamicImportSettled()
  await Promise.resolve()
  await nextTick()
  await Promise.resolve()
  await nextTick()
}

function mountView() {
  const host = document.createElement('div')
  document.body.appendChild(host)
  const pinia = createPinia()
  setActivePinia(pinia)
  app = createApp({ render: () => h(NMessageProvider, null, { default: () => h(ShowcaseView) }) })
  app.use(pinia)
  app.use(i18n)
  app.mount(host)
  return host
}

afterEach(async () => {
  app?.unmount()
  app = undefined
  await vi.dynamicImportSettled()
  document.body.replaceChildren()
})

describe('CRM 0.8.2 component showcase view', () => {
  it('renders all 5 feature showcase sections and strips XSS payload in sanitized preview', async () => {
    const host = mountView()
    await flush()

    expect(host.querySelector('[data-testid="showcase-nav"]')).not.toBeNull()
    expect(host.querySelector('[data-testid="showcase-image-upload"]')).not.toBeNull()
    expect(host.querySelector('[data-testid="showcase-rich-text"]')).not.toBeNull()
    expect(host.querySelector('[data-testid="showcase-region"]')).not.toBeNull()
    expect(host.querySelector('[data-testid="showcase-sensitive"]')).not.toBeNull()

    const injectBtn = host.querySelector<HTMLButtonElement>('[data-testid="inject-xss-btn"]')
    expect(injectBtn).not.toBeNull()
    injectBtn!.click()
    await flush()

    const htmlOut = host.querySelector('[data-testid="richtext-sanitized-html"]')?.textContent ?? ''
    expect(htmlOut).toContain('客户方案摘要')
    expect(htmlOut).not.toContain('<script')
    expect(htmlOut).not.toContain('onerror')
    expect(htmlOut).not.toContain('javascript:')
  })

  it('reveals and hides masked SensitiveText values in the showcase card', async () => {
    const host = mountView()
    await flush()

    const sensitiveCard = host.querySelector('[data-testid="showcase-sensitive"]')!
    expect(sensitiveCard.textContent).toContain('138****8000')
    expect(sensitiveCard.textContent).not.toContain('13800138000')

    const revealBtn = Array.from(sensitiveCard.querySelectorAll('button')).find((b) =>
      /查看|Reveal/i.test(b.getAttribute('aria-label') ?? ''),
    )
    expect(revealBtn).toBeDefined()
    revealBtn!.click()
    await flush()

    expect(sensitiveCard.textContent).toContain('13800138000')
  })
})
