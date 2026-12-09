<!-- 本文件为 README 的中文基准版；README.md、README.ja.md 以本文件为准同步 -->

[English](README.md) | 简体中文 | [日本語](README.ja.md)

<h1 align="center">Tenon Example</h1>

<p align="center">
  <em>TenonAdmin 的公开参考应用：一个装了包、部署上线、能直接点进去的真实后台。</em>
</p>

<p align="center">
  <a href="https://tenonadmin.52moyu.net/login"><strong>🔗 在线演示</strong></a>&nbsp;&nbsp;·&nbsp;&nbsp;<a href="https://github.com/Tenon-Net/TenonAdmin"><strong>📦 TenonAdmin 内核</strong></a>&nbsp;&nbsp;·&nbsp;&nbsp;<a href="docs/app-ledger.md"><strong>📋 执行台账</strong></a>
</p>

---

## 🎨 这是什么？

一个装了 TenonAdmin 包的普通业务系统。它不是内核的一部分，代码里没有一行是「为了演示」才那么写的，你接入 TenonAdmin 之后写出来的东西就长这样。

存在的理由是省掉「先读三天文档才知道值不值得试」这一步：线上有部署可以直接点，仓库可以直接克隆跑起来。CRM 是它的第一个业务模块，后面还会长出别的。这里不开发任何可复用的内核能力，那属于 [TenonAdmin](https://github.com/Tenon-Net/TenonAdmin) 仓库。

## 🔍 头条：同一个查询，三个数字

用下面任意一个账号登录[在线演示](https://tenonadmin.52moyu.net/login)，打开**客户管理**：

| 账号 | 密码 | 数据范围 | 看到几条 | 还能看到 |
| --- | --- | --- | --- | --- |
| `总部管理员` | `Trial@123456` | 全部机构 | 214 | CRM ＋ 整套系统管理菜单 |
| `华南区域经理` | `Trial@123456` | 华南大区及其下属分部 | 128 | 只有 CRM |
| `深圳专员` | `Trial@123456` | 仅深圳分部 | 42 | 只有 CRM |
| `superAdmin` | 不公开（本地由 `TenonAdmin:Seed:AdminPassword` 决定） | 不受限 | 214 | 全部模块，全部按钮 |

![总部管理员看到全部 214 行](docs/assets/hq-admin-214.png)
![华南区域经理看到 128 行](docs/assets/south-manager-128.png)
![深圳专员看到 42 行](docs/assets/shenzhen-specialist-42.png)

三个数字来自同一个接口、同一段前端代码，而查询它的 `CustomerService` 里翻不出一行机构过滤。那行过滤是内核在业务代码之外挂上去的，[《同一个查询，三个数字》](docs/showcase-multi-org-data-scope.md)讲了它挂在哪、以及为什么这比「少写几行代码」值钱得多。

三个账号在客户接口上只有读权限，页面上根本不渲染增删改按钮。总部管理员额外拿到了内核自带的整套系统管理菜单，走的是正常角色授权而非超管绕过——这个仓库要展示的正是这条路径，所以 `superAdmin` 不参与在线演示：它绕过 `[RolePermission]`，密码公开就等于把超管交给所有人。登录页对上面三个账号有一键登录按钮，不用手打密码。

## 🚀 跑起来

需要 .NET 10 SDK；跑前端还需要 Node.js 22。

### Docker

```bash
docker compose up -d --build
```

MySQL、Redis、后端、Caddy 托管的前端一起起来，前端监听 `TENON_WEB_PORT`（默认 `8090`），并把 `/api` 和 `/health*` 反代给后端。密钥和端口放在 `docker-compose.yml` 旁边的 `.env` 里覆盖（`TENON_DB_PASSWORD`、`TENON_JWT_SECRET`、`TENON_ADMIN_PASSWORD`、`TENON_API_PORT`、`TENON_WEB_PORT`），真实值不要提交。

### 本地开发

```powershell
dotnet restore
dotnet build -c Release
dotnet run
```

默认走 SQLite，不用先装数据库。首次启动自动建表、灌种子数据，并在控制台打印一串随机超管密码。起来之后 `/health`、`/health/ready`、`/openapi/v1.json` 都可以直接访问。

`Properties/launchSettings.json` 别删。它固定了 `ASPNETCORE_ENVIRONMENT=Development`；缺了它宿主按 `Production` 解析，CodeFirst 自动建表会按设计关掉，启动时直接因为找不到种子表而失败。这个坑的来龙去脉在 [v0.3.2 升级记录](docs/v0.3.2-upgrade.md)。

前端另开一个终端，别和后端的校验进程抢内存：

```powershell
Set-Location web
npm install
npm run gen:api
npm run dev
```

dev server 会把 API 和 OpenAPI 契约代理到 `http://localhost:5100`。`npm run typecheck` 和 `npm run lint` 是提交前该跑的两条。

## 🔒 演示模式与导入体验

客户导入走 **dry-run**（`CrmDemo:ImportDryRun`，默认 `true`）：试用账号可以完整走上传 / 预览 / 校验 / 提交，提交结果会标明「未写入数据库」，避免脏数据。导出与列表同源，仍受数据权限过滤。

公开部署另外打开 `CrmDemo:ReadOnly`（`DemoReadOnlyFilter`）：除登录和导入外，一切非 GET 返回 `403` / `41002`。菜单、按钮、表单照常渲染，点得动，只是写不进库——**上面三个试用账号的密码是公开的，线上就是靠这道闸门而不是靠密码**。别用内核的 `TenonAdmin:DemoMode` 代替它：那个没有放行名单，会把导入 POST 一起拦掉。

本地默认 `ReadOnly=false`，四个账号（含超管）的增删改查都是真的；再把 `ImportDryRun` 设为 `false`，导入也会真的落库。

## 审批工作流与新特性演示（本地应用能力）

宿主接入 `TenonAdmin.Workflow@0.8.2`，Vue 包含定义/设计器、发起、待办、抄送、我发起的、我已办的、监控与长期委托页面。沿用框架菜单归属：治理在**系统**、员工审批在**业务中心**；CRM 仍为模块 `1000`。

CRM 模块新增 **组件与特性演示**（`/crm/showcase`，三个试用账号均可见，演示模式只读下提供本地沙盒交互），集中展示 `0.8.1`–`0.8.2` 新特性：
- **业务组件与脱敏**：`ImageUpload`（纯 Canvas 圆形/16:9 裁剪、灯箱与排序）、`RichTextEditor` / `RichTextView`（离线 TipTap 3 + DOMPurify XSS 测试）、`RegionCascader`（离线 `@vant/area-data` 二/三级联动）、`SensitiveText` / `CopyText`（受控揭敏与行内复制；客户列表联系电话列也已接入 `SensitiveText`）。
- **系统治理新页面（`总部管理员` 可直接从 `/crm/showcase` 快捷入口跳转）**：权限视图（`/system/permission-insight`）、角色权限对比矩阵与复制、用户多组织兼职/临时角色/脱敏明文查看、菜单未挂载路由批量导入与 Seed 代码导出，以及 `0.8.1` 定时任务日志模式与监控。

按需给独立本地角色授予工作流菜单；公开试用账号**不新增工作流授权**，`CrmDemo:ReadOnly` 同样拒绝工作流写入。本次隔离人工审批验证不是客户资料变更审批；本地 `0.8.2` 升级尚未部署至线上演示（线上仍运行 `0.7.3` 并保留现有只读策略，见[部署记录](docs/deployment-tenonadmin-0.7.3.md)）。`0.8.2` 验证证据与命令见[升级记录](docs/upgrade-tenonadmin-0.8.2.md)。

`0.7.0` 的普通管理员权限阻塞已由正式 `0.7.1` 及后续版本包及配套 Vue 权限检查修复。普通管理员设计、指定审批人和发布已在本地复验；完整验收边界见升级记录。

## 📌 版本对齐

当前锁定在稳定版 `0.8.2`：NuGet 上的 `TenonAdmin` / `TenonAdmin.Excel` / `TenonAdmin.Workflow` / `TenonAdmin.Templates` 都是 `0.8.2`，对应源码 tag `v0.8.2`；共享组件、系统治理与工作流页面及必要公共差异从 `Tenon-Net/TenonAdmin/web#v0.8.2` 迁入现有 Vue 应用，保留 CRM、快捷登录、品牌与工具链。升级与验证见 [v0.8.2 升级记录](docs/upgrade-tenonadmin-0.8.2.md)。

公开演示当前仍运行 `0.7.3`（2026-10-26 部署），见[部署记录](docs/deployment-tenonadmin-0.7.3.md)。

`tenon-example.csproj` 里的版本号必须和上面这段严格一致。内核每发一个版本，这里跟着 bump 一次并重验一遍——这个仓库同时也是内核的永久集成金丝雀，版本落后就等于金丝雀没在笼子里。

基础模板产物示例（模板不含 CRM 与工作流接线；运行本参考应用请克隆本仓库）：
以下命令只在新的空目录执行，禁止覆盖本应用定制的 `web/`；工作流还需要升级记录中的宿主注册。

```powershell
dotnet new install TenonAdmin.Templates@0.8.2
dotnet new tenon-app --output tenon-example
Set-Location tenon-example
dotnet add package TenonAdmin --version 0.8.2
dotnet add package TenonAdmin.Excel --version 0.8.2
dotnet add package TenonAdmin.Workflow --version 0.8.2
npx degit Tenon-Net/TenonAdmin/web#v0.8.2 web
```

然后照上面「跑起来」两节走。分阶段的实现记录、验证证据和踩坑清单都在 `docs/`。
