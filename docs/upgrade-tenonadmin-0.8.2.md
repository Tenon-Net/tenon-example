# TenonAdmin 0.8.2 consumer upgrade

Validation date: 2026-12-09 (Asia/Shanghai). The consumer moves directly from the local `0.8.0` baseline to the published **`0.8.2`** release (`Tenon-Net/TenonAdmin` tag `v0.8.2`, commit `a92759053d6acd41d2e7116416a68ee947eb14da`) and adds interactive showcase coverage for the `0.8.1`–`0.8.2` capabilities. This is a local upgrade and verification pass; the public demo continues running `0.7.3` until separately deployed.

## Fixed release and provenance

| Item | Value |
| --- | --- |
| Source tag | `v0.8.2` |
| Source commit | `a92759053d6acd41d2e7116416a68ee947eb14da` |
| Runtime references | `TenonAdmin`, `TenonAdmin.Excel`, `TenonAdmin.Workflow` (`0.8.2`) |
| Template package | `TenonAdmin.Templates@0.8.2` (not a runtime dependency) |
| Frontend | Vue `web/` synced from `TenonAdmin/web#v0.8.2`, package version `0.8.2`, 148 offline icons |

## Consumer changes

- **Backend dependencies & seeds**:
  - Updated `tenon-example.csproj` to pin `TenonAdmin`, `TenonAdmin.Excel`, and `TenonAdmin.Workflow` to `0.8.2`.
  - Added `CrmMenuSeed.ComponentShowcasePageMenuId = 1009` (`组件与特性演示`, `/crm/showcase`, `crm/showcase/index`) and appended it to the end of `CrmRoleMenuSeed.MenuIds` (`2008`, `2028`, `2048` — all three trial roles).
  - Appended `0.8.2` built-in system menu IDs (`158..167`: Permission Insight `/system/permission-insight` + 5 lookup endpoints, Role matrix batch update + Role copy, Unmounted routes batch-add, and User audited sensitive reveal) to the end of `CrmHqAdminSystemMenuSeed.SystemMenuIds` so existing `SysRoleMenu.Id` assignments never shift.
  - Extended `tests/tenon-example.Tests/CrmSeedIdempotencyTests.cs` to verify seed `1009`, trial-role access to `1009`, and `总部管理员` grants for `158` and `167`.
- **Vue frontend sync & dependencies**:
  - Updated `web/package.json` to `0.8.2` and added TipTap 3 (`@tiptap/vue-3`, `starter-kit`, `extension-image`, `extensions`, `pm`), `@vant/area-data`, `dompurify`, and `@types/dompurify`.
  - Synced `0.8.1`–`0.8.2` runtime, locales, and views (`MenuSearch` `?` permission shortcuts, `ImportWizard` pagination/msgKey, `Job`/`JobConfig`/`JobMonitor` log mode & online status, `PermissionInsight`, `RolePermissionMatrix` & role copy, `User` multi-org/expiring roles/masked fields/reveal, `Menu` unmounted routes import & C# `ISeedData` export, `ImageUpload`, `RichTextEditor`/`RichTextView`, `RegionCascader`, `SensitiveText`, `CopyText`, `feishu.svg`).
  - Kept `integration` / `49xxx` stripped from `src/api/index.ts`, `src/locales/zh-CN.ts`, and `src/locales/en-US.ts`. Preserved `LoginForm.vue` trial quick-login buttons, `TenonLogo.vue` brand mark, `ph:*` icons, and `useRealtime.spec.ts`.
  - Regenerated `src/api/schema.d.ts` from `http://127.0.0.1:58082/openapi/v1.json` and `src/assets/icons.generated.json` (148 icons, including `ph:sparkle-duotone`).
- **Interactive feature demonstrations**:
  - Created `/crm/showcase` (`web/src/views/crm/showcase/index.vue` + symmetric zh/en i18n in `web/src/locales/ext/{zh-CN,en-US}/showcase.ts` + Vitest spec `web/src/views/crm/showcase/index.spec.ts`):
    1. `0.8.1`–`0.8.2` system governance shortcuts (for `总部管理员`, cleanly enters `system` module and navigates to `/system/permission-insight`, `/system/role`, `/system/user`, `/system/menu`, `/system/job-monitor`).
    2. `ImageUpload` circular avatar crop + 16:9 multi-image wall with read-only sandbox preview toggle (object URL preview cleanup on unmount) vs. real `/api/v1/sys/file/upload` mode.
    3. `RichTextEditor` & `RichTextView` with interactive XSS payload injection testing `DOMPurify` allowlist & URI scheme filtering.
    4. `RegionCascader` offline 3-level and 2-level area pickers.
    5. `SensitiveText` (all 6 `maskKind` variants + `canReveal=false` comparison) and `CopyText`.
  - Enhanced `/crm/customer` (`web/src/views/crm/customer/index.vue`) to render the `Phone` column with `<SensitiveText mask-kind="phone" copyable />`.

## Commands and verification results

All heavy checks ran serially on Linux (`DOTNET_HOSTBUILDER__RELOADCONFIGONCHANGE=false`; Playwright used `CHOKIDAR_USEPOLLING=1 CHOKIDAR_INTERVAL=1000` and `/usr/bin/google-chrome`):

| Gate | Command | Result |
| --- | --- | --- |
| Restore | `dotnet restore tenon-example.csproj` | Passed (resolved `TenonAdmin* 0.8.2`) |
| Release build | `dotnet build tenon-example.csproj -c Release --no-restore` | Passed (0 warnings / 0 errors) |
| Backend tests | `DOTNET_HOSTBUILDER__RELOADCONFIGONCHANGE=false dotnet test tests/tenon-example.Tests -c Release` | Passed: 32 passed, 0 failed, 0 skipped |
| API contract | `TENON_API_TARGET=http://127.0.0.1:58082 npm run gen:api` | Passed (`src/api/schema.d.ts`) |
| Offline icons | `npm run gen:icons` | Passed (148 referenced icons) |
| Type checking | `npm run typecheck` | Passed (`vue-tsc --noEmit`) |
| Lint | `npm run lint` | Passed (0 warnings / 0 errors across 334 files) |
| Vue unit tests | `npm test -- --maxWorkers=1` | Passed: 86 test files / 431 tests |
| Production build | `npm run build` | Passed (`2.81s`) |
| Browser E2E | `CHOKIDAR_USEPOLLING=1 CHOKIDAR_INTERVAL=1000 TENON_E2E_BROWSER=/usr/bin/google-chrome DOTNET_HOSTBUILDER__RELOADCONFIGONCHANGE=false npm run test:e2e` | Passed: 21 passed (`4.6m`, including `/crm/showcase` & `总部管理员` -> `/system/permission-insight` plus `verify_upgrade.py` HTTP `seed`/`crm`/`workflow`) |
