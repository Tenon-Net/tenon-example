<!-- Keep in sync with README.zh-CN.md (canonical) -->

English | [简体中文](README.zh-CN.md) | [日本語](README.ja.md)

<h1 align="center">Tenon Example</h1>

<p align="center">
  <em>TenonAdmin's public reference app: a real back office that installs the package, ships to production, and you can click through right now.</em>
</p>

<p align="center">
  <a href="https://tenonadmin.52moyu.net/login"><strong>🔗 Live demo</strong></a>&nbsp;&nbsp;·&nbsp;&nbsp;<a href="https://github.com/Tenon-Net/TenonAdmin"><strong>📦 TenonAdmin kernel</strong></a>&nbsp;&nbsp;·&nbsp;&nbsp;<a href="docs/app-ledger.md"><strong>📋 Execution ledger</strong></a>
</p>

---

## 🎨 What is this?

An ordinary business system that happens to have TenonAdmin installed. It is not part of the kernel, and not one line of it is written "for the demo" — this is what your own code looks like after you adopt TenonAdmin.

It exists to skip the "read three days of docs before you know whether it's worth trying" step: there's a deployment you can click, and a repo you can clone and run. CRM is its first business module and more will grow beside it. No reusable kernel capability is developed here; that belongs to the [TenonAdmin](https://github.com/Tenon-Net/TenonAdmin) repo.

## 🔍 The headline: one query, three numbers

Log in to the [live demo](https://tenonadmin.52moyu.net/login) with any account below and open **客户管理 (Customers)**:

| Account | Password | Data scope | Rows | Also gets |
| --- | --- | --- | --- | --- |
| `总部管理员` (HQ admin) | `Trial@123456` | Every organization | 214 | CRM + the whole system console |
| `华南区域经理` (South China manager) | `Trial@123456` | South China region and its branches | 128 | CRM only |
| `深圳专员` (Shenzhen specialist) | `Trial@123456` | Shenzhen branch only | 42 | CRM only |
| `superAdmin` | not published (locally: whatever `TenonAdmin:Seed:AdminPassword` says) | Unrestricted | 214 | Every module, every button |

![HQ admin sees all 214 rows](docs/assets/hq-admin-214.png)
![South China manager sees 128 rows](docs/assets/south-manager-128.png)
![Shenzhen specialist sees 42 rows](docs/assets/shenzhen-specialist-42.png)

Three numbers, one endpoint, one piece of frontend code — and the `CustomerService` behind it doesn't contain a single organization filter. The kernel attaches that filter outside your business code entirely. [One query, three numbers](docs/showcase-multi-org-data-scope.md) (in Chinese) walks through where it attaches, and why that's worth far more than saving a few lines.

The three trial accounts hold read-only permissions on the customer endpoints, so the add/edit/delete buttons never render at all. HQ admin additionally holds the kernel's full system-management menu through ordinary role grants, not a super-admin bypass — that path is exactly what this repo is here to show, which is why `superAdmin` sits out the live demo: it bypasses `[RolePermission]`, so publishing its password would hand every visitor a super admin. The login page has one-click buttons for the three, so nobody has to type a password.

## 🚀 Running it

You need the .NET 10 SDK, plus Node.js 22 if you want the frontend.

### Docker

```bash
docker compose up -d --build
```

Brings up MySQL, Redis, the backend, and a Caddy-served build of the frontend. The frontend listens on `TENON_WEB_PORT` (default `8090`) and reverse-proxies `/api` and `/health*` to the backend. Override secrets and ports in a `.env` file next to `docker-compose.yml` (`TENON_DB_PASSWORD`, `TENON_JWT_SECRET`, `TENON_ADMIN_PASSWORD`, `TENON_API_PORT`, `TENON_WEB_PORT`) and never commit the real values.

### Local development

```powershell
dotnet restore
dotnet build -c Release
dotnet run
```

Defaults to SQLite, so there's no database to install first. The first startup creates the schema, loads seed data, and prints a random super-admin password to the console. Once it's up, `/health`, `/health/ready`, and `/openapi/v1.json` are all reachable.

Don't delete `Properties/launchSettings.json`. It pins `ASPNETCORE_ENVIRONMENT=Development`; without it the host resolves to `Production`, where CodeFirst schema creation is disabled by design, and startup fails outright on the missing seed tables. The full story is in the [v0.3.2 upgrade record](docs/v0.3.2-upgrade.md).

Run the frontend in a separate terminal, and don't make it compete with the backend's verification processes for memory:

```powershell
Set-Location web
npm install
npm run gen:api
npm run dev
```

The dev server proxies the API and the OpenAPI contract to `http://localhost:5100`. `npm run typecheck` and `npm run lint` are the two to run before committing.

## 🔒 Demo mode and import experience

Customer import is **dry-run** by default (`CrmDemo:ImportDryRun=true`): trial accounts can complete upload / preview / validate / commit, and the commit result is clearly marked as not written to the database. Export uses the same query as the list and still respects data scope.

The public deploy additionally turns on `CrmDemo:ReadOnly` (`DemoReadOnlyFilter`): every non-GET except login and import returns `403` / `41002`. Menus, buttons and forms still render and still respond — they just can't reach the database. **The three trial passwords above are public; what protects the live demo is this gate, not the passwords.** Don't substitute the kernel's `TenonAdmin:DemoMode` for it: that one has no allowlist and would block the import POSTs too.

Locally `ReadOnly` defaults to `false`, so all four accounts (super admin included) really can add, edit and delete; set `ImportDryRun` to `false` as well and import writes for real.

## Approval workflow & new-feature showcase (local consumer capability)

The host registers `TenonAdmin.Workflow@0.8.2`, and Vue includes definition/designer, start, todo, CC, mine, done, monitor and delegation pages. Framework menu ownership stays unchanged: governance in **System**, employee approval in **Business**; CRM remains module `1000`.

The CRM module adds **Components & Feature Showcase** (`/crm/showcase`, visible to all three trial accounts, with a local sandbox toggle for read-only demos) highlighting `0.8.1`–`0.8.2` features:
- **Business components & masking**: `ImageUpload` (Canvas circle/16:9 crop, lightbox, reorder), `RichTextEditor` / `RichTextView` (offline TipTap 3 + interactive DOMPurify XSS payload test), `RegionCascader` (offline `@vant/area-data` 2/3-level picker), and `SensitiveText` / `CopyText` (controlled reveal & copy; the customer list `Phone` column also uses `SensitiveText`).
- **System governance pages (direct shortcuts on `/crm/showcase` for `总部管理员`)**: Permission Insight (`/system/permission-insight`), Role Permission Matrix & Clone, multi-org/expiring roles & audited reveal, unmounted route import & `SysMenu` seed export, plus `0.8.1` job log modes and monitoring.

Grant workflow menus to separate local roles as needed; the public trial accounts get **no new workflow grants**. `CrmDemo:ReadOnly` also blocks workflow writes. The isolated human-approval validation is not customer-change approval; the local `0.8.2` upgrade has not yet been deployed to the live demo (which continues running `0.7.3` with its existing read-only policy; see the [0.7.3 deployment record](docs/deployment-tenonadmin-0.7.3.md)). See the [0.8.2 upgrade evidence and local validation commands](docs/upgrade-tenonadmin-0.8.2.md).

The `0.7.0` ordinary-manager permission blocker is fixed by the published `0.7.1`+ packages and matching Vue permission checks. Ordinary-manager design/assignment/publishing has been revalidated locally; see the upgrade record for the complete acceptance boundary.

## 📌 Version alignment

Currently pinned to the stable `0.8.2` release: `TenonAdmin` / `TenonAdmin.Excel` / `TenonAdmin.Workflow` / `TenonAdmin.Templates` `0.8.2` on NuGet, source tag `v0.8.2`; shared components, system governance, workflow pages and required shared changes migrated from `Tenon-Net/TenonAdmin/web#v0.8.2` onto the existing Vue app (CRM, login, branding and tooling retained). Upgrade notes: [v0.8.2 upgrade record](docs/upgrade-tenonadmin-0.8.2.md).

The public demo still runs `0.7.3`, deployed on 2026-10-26; see the [deployment record](docs/deployment-tenonadmin-0.7.3.md).

The version in `tenon-example.csproj` must match that paragraph exactly. Every kernel release gets bumped and re-verified here — this repo doubles as the kernel's permanent integration canary, and a canary running an old version isn't in the cage.

Bootstrap artifacts only (the template does not wire CRM or workflow; clone this repository to run this consumer):
Run these only in a new empty directory, never over this consumer's customized `web/`. Workflow still needs the host registrations documented in the upgrade record.

```powershell
dotnet new install TenonAdmin.Templates@0.8.2
dotnet new tenon-app --output tenon-example
Set-Location tenon-example
dotnet add package TenonAdmin --version 0.8.2
dotnet add package TenonAdmin.Excel --version 0.8.2
dotnet add package TenonAdmin.Workflow --version 0.8.2
npx degit Tenon-Net/TenonAdmin/web#v0.8.2 web
```

Then follow the two sections above. Staged implementation records, verification evidence, and the list of things that bit us as a consumer all live in `docs/`.
