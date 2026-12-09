<script setup lang="ts">
// 0.8.2 组件与特性演示页：展示系统治理解耦快捷入口及 ImageUpload / RichTextEditor / RegionCascader / SensitiveText / CopyText。
import { computed, onBeforeUnmount, ref, shallowRef } from 'vue'
import { useRouter } from 'vue-router'
import {
  NAlert, NButton, NCard, NDescriptions, NDescriptionsItem, NDivider, NGrid, NGridItem, NSpace, NSwitch, NTag, NText,
  useMessage,
} from 'naive-ui'
import { useI18n } from 'vue-i18n'
import AppIcon from '@/components/AppIcon.vue'
import CopyText from '@/components/CopyText/index.vue'
import ImageUpload from '@/components/ImageUpload/index.vue'
import RegionCascader from '@/components/RegionCascader/index.vue'
import RichTextEditor from '@/components/RichTextEditor/index.vue'
import RichTextView from '@/components/RichTextEditor/RichTextView.vue'
import { isDomPurifyActive, sanitizeRichHtml } from '@/components/RichTextEditor/sanitizeHtml'
import SensitiveText from '@/components/SensitiveText/index.vue'
import { useModule } from '@/composables/useModule'
import { useAuthStore } from '@/stores/auth'
import { useTabsStore } from '@/stores/tabs'
import type { RegionOption } from '@/utils/region'
import type { SensitiveMaskKind } from '@/utils/maskText'

type ShortcutItem = {
  key: string
  path: string
  icon: string
  titleKey: string
  descKey: string
  badge: string
}

type SensitiveSample = {
  key: string
  labelKey: string
  value: string
  maskKind: SensitiveMaskKind
  canReveal: boolean
}

const { t, locale } = useI18n()
const router = useRouter()
const auth = useAuthStore()
const tabs = useTabsStore()
const { enter } = useModule()

function useOptionalMessage() {
  try {
    return useMessage()
  } catch {
    return null
  }
}
const message = useOptionalMessage()

// ── 演示沙盒模式开关（在 ReadOnly 公开演示下免调文件写入接口） ──
const sandboxMode = shallowRef(true)
const createdObjectUrls = new Set<string>()

onBeforeUnmount(() => {
  for (const url of createdObjectUrls) {
    if (typeof URL !== 'undefined' && typeof URL.revokeObjectURL === 'function') {
      URL.revokeObjectURL(url)
    }
  }
  createdObjectUrls.clear()
})

async function sandboxUploadImage(file: File): Promise<string> {
  const url = URL.createObjectURL(file)
  createdObjectUrls.add(url)
  message?.info(t('showcase.sandboxUploaded'))
  return url
}

async function sandboxUploadRichTextImage(_file: File): Promise<string> {
  // isSafeImageUrl 只放行站内相对路径或 http(s)，拒绝 blob:，因此沙盒插图返回站内静态资源路径。
  message?.info(t('showcase.sandboxImageInserted'))
  return '/tenon-mark.png'
}

const activeImageUpload = computed(() => (sandboxMode.value ? sandboxUploadImage : undefined))
const activeRichTextUpload = computed(() => (sandboxMode.value ? sandboxUploadRichTextImage : undefined))

// ── Section 1: 0.8.2 系统治理快捷键 ──
const shortcuts: ShortcutItem[] = [
  {
    key: 'permission-insight',
    path: '/system/permission-insight',
    icon: 'ph:list-magnifying-glass-duotone',
    titleKey: 'showcase.nav.items.permissionInsight.title',
    descKey: 'showcase.nav.items.permissionInsight.desc',
    badge: '0.8.2',
  },
  {
    key: 'role-matrix',
    path: '/system/role',
    icon: 'ph:shield-check-duotone',
    titleKey: 'showcase.nav.items.roleMatrix.title',
    descKey: 'showcase.nav.items.roleMatrix.desc',
    badge: '0.8.2',
  },
  {
    key: 'user-governance',
    path: '/system/user',
    icon: 'ph:users-duotone',
    titleKey: 'showcase.nav.items.userGovernance.title',
    descKey: 'showcase.nav.items.userGovernance.desc',
    badge: '0.8.2',
  },
  {
    key: 'menu-tools',
    path: '/system/menu',
    icon: 'ph:list-dashes-duotone',
    titleKey: 'showcase.nav.items.menuTools.title',
    descKey: 'showcase.nav.items.menuTools.desc',
    badge: '0.8.2',
  },
  {
    key: 'job-obs',
    path: '/system/job-monitor',
    icon: 'ph:gauge-duotone',
    titleKey: 'showcase.nav.items.jobObs.title',
    descKey: 'showcase.nav.items.jobObs.desc',
    badge: '0.8.1',
  },
]

const navigatingPath = shallowRef<string | null>(null)
async function openSystemPage(item: ShortcutItem) {
  const sysModule = auth.modules.find((m) => m.code === 'system')
  if (!sysModule) {
    message?.info(t('showcase.nav.systemAccessDenied'))
    return
  }
  navigatingPath.value = item.path
  try {
    await enter(sysModule.id)
    tabs.clearTabs()
    await router.push(item.path)
  } finally {
    navigatingPath.value = null
  }
}

// ── Section 2: ImageUpload ──
const avatarUrl = ref<string | null>('/tenon-mark.png')
const cardWallUrls = ref<string[]>(['/tenon-mark.png', '/icon-192.png', '/icon-512.png'])

// ── Section 3: RichTextEditor & RichTextView ──
const XSS_SAMPLE =
  '<p>客户方案摘要</p><script>alert("xss")</scr' +
  'ipt><img src="x" onerror="alert(1)"><a href="javascript:alert(1)">危险链接</a>'

const DEFAULT_RICH_HTML_ZH =
  '<h3>企业客户季度跟进方案</h3><p>支持 <strong>加粗</strong>、<em>斜体</em>、<u>下划线</u>、有序/无序列表与签名图片直链，且严格屏蔽内联脚本。</p><ul><li>第 1 阶段：完成客户机构与数据范围核对</li><li>第 2 阶段：发起工作流审批并归档合同</li></ul>'
const DEFAULT_RICH_HTML_EN =
  '<h3>Enterprise Account Follow-up Plan</h3><p>Supports <strong>bold</strong>, <em>italic</em>, <u>underline</u>, ordered/unordered lists, signed image links, and strict script/handler stripping.</p><ul><li>Phase 1: Verify organization scope and primary contacts</li><li>Phase 2: Launch approval workflow and archive contract</li></ul>'

function defaultRichHtml(): string {
  return locale.value === 'en-US' ? DEFAULT_RICH_HTML_EN : DEFAULT_RICH_HTML_ZH
}

const richHtml = ref<string>(defaultRichHtml())
const sanitizedPreviewHtml = computed(() => sanitizeRichHtml(richHtml.value))
const domPurifyActive = computed(() => isDomPurifyActive())

function injectXssPayload() {
  richHtml.value = XSS_SAMPLE
}

function resetRichHtml() {
  richHtml.value = defaultRichHtml()
}

// ── Section 4: RegionCascader ──
const regionFull = ref<string[] | null>(['440000', '440300', '440305'])
const regionFullLabels = ref<string[]>([])
const regionCity = ref<string[] | null>(['330000', '330100'])
const regionCityLabels = ref<string[]>([])

function onFullRegionChange(_value: string[] | null, options: RegionOption[]) {
  regionFullLabels.value = options.map((o) => o.label)
}

function onCityRegionChange(_value: string[] | null, options: RegionOption[]) {
  regionCityLabels.value = options.map((o) => o.label)
}

// ── Section 5: SensitiveText & CopyText ──
const sensitiveSamples: SensitiveSample[] = [
  { key: 'phone', labelKey: 'showcase.sensitive.phone', value: '13800138000', maskKind: 'phone', canReveal: true },
  { key: 'email', labelKey: 'showcase.sensitive.email', value: 'director@tenonadmin.dev', maskKind: 'email', canReveal: true },
  { key: 'idCard', labelKey: 'showcase.sensitive.idCard', value: '44030519920815123X', maskKind: 'idCard', canReveal: true },
  { key: 'bankCard', labelKey: 'showcase.sensitive.bankCard', value: '6222021234567890123', maskKind: 'bankCard', canReveal: true },
  { key: 'name', labelKey: 'showcase.sensitive.name', value: '欧阳夏丹', maskKind: 'name', canReveal: true },
  { key: 'generic', labelKey: 'showcase.sensitive.generic', value: 'TENON-SECRET-2026-8899', maskKind: 'generic', canReveal: true },
  { key: 'readonly', labelKey: 'showcase.sensitive.readonly', value: '13912345678', maskKind: 'phone', canReveal: false },
]
</script>

<template>
  <div class="showcase-page">
    <n-card :bordered="true" class="showcase-hero">
      <div class="showcase-hero__head">
        <div>
          <h2 class="showcase-title">{{ t('showcase.title') }}</h2>
          <p class="showcase-subtitle">{{ t('showcase.subtitle') }}</p>
        </div>
        <div class="showcase-sandbox-toggle">
          <n-text depth="2">{{ t('showcase.sandboxLabel') }}</n-text>
          <n-switch v-model:value="sandboxMode" />
        </div>
      </div>
      <n-alert :type="sandboxMode ? 'info' : 'warning'" :show-icon="true">
        {{ sandboxMode ? t('showcase.sandboxHint') : t('showcase.realModeHint') }}
      </n-alert>
    </n-card>

    <!-- 1. 0.8.2 系统治理解耦快捷入口 -->
    <n-card :title="t('showcase.nav.title')" :bordered="true" data-testid="showcase-nav">
      <template #header-extra>
        <n-tag type="success" size="small">RBAC &amp; Ops</n-tag>
      </template>
      <p class="section-desc">{{ t('showcase.nav.desc') }}</p>
      <n-grid cols="1 s:2 l:3" responsive="screen" :x-gap="12" :y-gap="12">
        <n-grid-item v-for="item in shortcuts" :key="item.key">
          <div class="shortcut-card">
            <div class="shortcut-card__top">
              <div class="shortcut-card__title">
                <AppIcon :icon="item.icon" :size="18" />
                <span>{{ t(item.titleKey) }}</span>
              </div>
              <n-tag size="small" :bordered="false">{{ item.badge }}</n-tag>
            </div>
            <p class="shortcut-card__desc">{{ t(item.descKey) }}</p>
            <n-button
              size="small"
              secondary
              type="primary"
              :loading="navigatingPath === item.path"
              @click="openSystemPage(item)"
            >
              {{ t('showcase.nav.open') }}
            </n-button>
          </div>
        </n-grid-item>
      </n-grid>
    </n-card>

    <!-- 2. ImageUpload -->
    <n-card :title="t('showcase.image.title')" :bordered="true" data-testid="showcase-image-upload">
      <p class="section-desc">{{ t('showcase.image.desc') }}</p>
      <div class="image-grid">
        <div class="image-block">
          <div class="block-label">{{ t('showcase.image.avatarLabel') }}</div>
          <ImageUpload
            v-model:value="avatarUrl"
            shape="circle"
            :size="72"
            crop
            placeholder-text="T"
            :upload="activeImageUpload"
          />
          <div class="block-meta">
            <span>{{ t('showcase.image.avatarUrlLabel') }}:</span>
            <code>{{ avatarUrl ?? '—' }}</code>
          </div>
        </div>
        <div class="image-block image-block--wide">
          <div class="block-label">
            {{ t('showcase.image.wallLabel') }}
            <n-tag size="tiny" style="margin-left: 8px">
              {{ t('showcase.image.wallCountLabel', { count: cardWallUrls.length }) }}
            </n-tag>
          </div>
          <ImageUpload
            v-model:value="cardWallUrls"
            multiple
            :max-count="6"
            :aspect-ratio="16 / 9"
            crop
            sortable
            :upload="activeImageUpload"
          />
        </div>
      </div>
    </n-card>

    <!-- 3. RichTextEditor & RichTextView -->
    <n-card :title="t('showcase.richText.title')" :bordered="true" data-testid="showcase-rich-text">
      <template #header-extra>
        <n-space :size="8" align="center">
          <n-tag :type="domPurifyActive ? 'success' : 'warning'" size="small">
            {{ domPurifyActive ? t('showcase.richText.domPurifyActive') : t('showcase.richText.domPurifyFallback') }}
          </n-tag>
          <n-button size="small" type="warning" secondary data-testid="inject-xss-btn" @click="injectXssPayload">
            {{ t('showcase.richText.injectXss') }}
          </n-button>
          <n-button size="small" secondary data-testid="reset-richtext-btn" @click="resetRichHtml">
            {{ t('showcase.richText.resetContent') }}
          </n-button>
        </n-space>
      </template>
      <p class="section-desc">{{ t('showcase.richText.desc') }}</p>
      <div class="richtext-grid">
        <div>
          <div class="block-label">{{ t('showcase.richText.editorLabel') }}</div>
          <RichTextEditor
            v-model:value="richHtml"
            :min-height="200"
            :max-length="2000"
            :upload-image="activeRichTextUpload"
          />
        </div>
        <div>
          <div class="block-label">{{ t('showcase.richText.previewLabel') }}</div>
          <div class="richtext-preview" data-testid="richtext-preview-box">
            <RichTextView :value="richHtml" />
          </div>
          <n-divider style="margin: 12px 0" />
          <div class="block-label">{{ t('showcase.richText.rawHtmlLabel') }}</div>
          <pre class="html-output" data-testid="richtext-sanitized-html">{{ sanitizedPreviewHtml }}</pre>
        </div>
      </div>
    </n-card>

    <!-- 4. RegionCascader -->
    <n-card :title="t('showcase.region.title')" :bordered="true" data-testid="showcase-region">
      <p class="section-desc">{{ t('showcase.region.desc') }}</p>
      <n-grid cols="1 m:2" responsive="screen" :x-gap="16" :y-gap="16">
        <n-grid-item>
          <div class="block-label">{{ t('showcase.region.fullLabel') }}</div>
          <RegionCascader v-model="regionFull" @change="onFullRegionChange" />
          <div class="block-meta">
            <span>{{ t('showcase.region.codesLabel') }}:</span>
            <code>{{ JSON.stringify(regionFull) }}</code>
          </div>
          <div v-if="regionFullLabels.length" class="block-meta">
            <span>{{ t('showcase.region.namesLabel') }}:</span>
            <span>{{ regionFullLabels.join(' / ') }}</span>
          </div>
        </n-grid-item>
        <n-grid-item>
          <div class="block-label">{{ t('showcase.region.cityLabel') }}</div>
          <RegionCascader v-model="regionCity" :level="2" change-on-select @change="onCityRegionChange" />
          <div class="block-meta">
            <span>{{ t('showcase.region.codesLabel') }}:</span>
            <code>{{ JSON.stringify(regionCity) }}</code>
          </div>
          <div v-if="regionCityLabels.length" class="block-meta">
            <span>{{ t('showcase.region.namesLabel') }}:</span>
            <span>{{ regionCityLabels.join(' / ') }}</span>
          </div>
        </n-grid-item>
      </n-grid>
    </n-card>

    <!-- 5. SensitiveText & CopyText -->
    <n-card :title="t('showcase.sensitive.title')" :bordered="true" data-testid="showcase-sensitive">
      <p class="section-desc">{{ t('showcase.sensitive.desc') }}</p>
      <n-descriptions bordered :column="2" label-placement="left" size="small">
        <n-descriptions-item v-for="sample in sensitiveSamples" :key="sample.key" :label="t(sample.labelKey)">
          <SensitiveText
            :value="sample.value"
            :mask-kind="sample.maskKind"
            :can-reveal="sample.canReveal"
            copyable
          />
        </n-descriptions-item>
        <n-descriptions-item :label="t('showcase.sensitive.copyCustomerCode')">
          <CopyText value="TENON-CRM-2026-0820" monospace show-message />
        </n-descriptions-item>
        <n-descriptions-item :label="t('showcase.sensitive.copyLongToken')">
          <CopyText
            value="tn_live_082_a92759053d6acd41d2e7116416a68ee947eb14da"
            truncate
            monospace
            show-message
          />
        </n-descriptions-item>
      </n-descriptions>
    </n-card>
  </div>
</template>

<style scoped>
.showcase-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.showcase-hero__head {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 12px;
}

.showcase-title {
  margin: 0 0 6px;
  font-size: 18px;
  font-weight: 600;
}

.showcase-subtitle,
.section-desc {
  margin: 0 0 12px;
  font-size: 13px;
  color: var(--color-text-secondary);
}

.showcase-sandbox-toggle {
  display: flex;
  align-items: center;
  gap: 8px;
}

.shortcut-card {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  height: 100%;
  padding: 12px;
  border: 1px solid var(--color-border-subtle, rgba(128, 128, 128, 0.2));
  border-radius: 8px;
  background: var(--color-bg-subtle, rgba(128, 128, 128, 0.04));
}

.shortcut-card__top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 8px;
}

.shortcut-card__title {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-weight: 600;
}

.shortcut-card__desc {
  flex: 1;
  margin: 0 0 10px;
  font-size: 12px;
  color: var(--color-text-secondary);
}

.image-grid {
  display: grid;
  grid-template-columns: minmax(220px, 280px) minmax(0, 1fr);
  gap: 16px;
}

.richtext-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}

@media (max-width: 960px) {
  .image-grid,
  .richtext-grid {
    grid-template-columns: minmax(0, 1fr);
  }
}

.block-label {
  margin-bottom: 8px;
  font-size: 13px;
  font-weight: 500;
}

.block-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 8px;
  font-size: 12px;
  color: var(--color-text-secondary);
}

.richtext-preview {
  min-height: 140px;
  padding: 12px;
  border: 1px solid var(--color-border-subtle, rgba(128, 128, 128, 0.2));
  border-radius: 8px;
}

.html-output {
  max-height: 150px;
  overflow: auto;
  margin: 0;
  padding: 10px;
  border-radius: 6px;
  background: var(--color-bg-subtle, rgba(128, 128, 128, 0.06));
  font-size: 12px;
  white-space: pre-wrap;
  word-break: break-all;
}
</style>
