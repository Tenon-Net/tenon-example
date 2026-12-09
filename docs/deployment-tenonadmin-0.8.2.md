# TenonAdmin 0.8.2 public demo deployment

Deployed on 2026-12-09 UTC (Asia/Shanghai: 09:12). The user explicitly requested committing, pushing, and deploying the [locally validated 0.8.2 upgrade](upgrade-tenonadmin-0.8.2.md) to the public demo server. Public HTTPS API checks and real headless Chromium acceptance passed after cutover.

## Release and target

- Demo: <https://tenonadmin.52moyu.net/login>
- Server: `154.12.54.208`; application directory `/root/opt/tenon/tenon-example`
- Deployed consumer commit: `eb07c5dc6591f1df0487b9ef9ad08ca2f5e758af` (built on `f0de3bf`, branch `dev`)
- TenonAdmin source & NuGet baseline: `v0.8.2` (`a92759053d6acd41d2e7116416a68ee947eb14da`); all seven `TenonAdmin*` libraries in `/app/tenon-example.deps.json` resolve to `0.8.2`
- Login page footer displays `v0.8.2`

| Image | Verified ID |
| --- | --- |
| Running backend (`tenon-example-app:latest`) | `sha256:aabd5364a22d9d2e9444566fc89cf3e7bdd3543b065506330bc2b732bc719189` |
| Running frontend (`tenon-example-web:latest`) | `sha256:ea915abd97d03625e272f3791066fe0da8dba20d9f3129a9e7f213336e49b677` |
| Retained 0.7.3 backend (`tenon-example-app:pre-082-20261209-010927`) | `sha256:b62d244ba16262294360e5d5516745cd08ae12dd17a94de3035e5b831c1d0eff` |
| Retained 0.7.3 frontend (`tenon-example-web:pre-082-20261209-010927`) | `sha256:a1305ef815f762e44407d7be5a19da992cab4eda6894231b5907392e7d24e904` |

## Backup and rollout

- Server backup directory: `/root/opt/tenon/backup-example-082-20261209-010927` (retains `.env`, `docker-compose.override.yml`, host `/etc/caddy/Caddyfile`, pre-upgrade `HEAD` / status / container state / `source-before.tar.gz`, and consistent MySQL dump).
- Pre-cutover consistent MySQL dump SHA-256 (`tenon_example.sql.gz`, `gzip -t` verified):
  `f7e08bb5e11d61f03766f21d6d58b362e80738715463baeb562307a623d9dde9`
- Rollout order:
  1. Tagged existing images (`pre-082-20261209-010927`), backed up server files/config, synced `/root/opt/tenon/tenon-example` cleanly to `eb07c5dc6591f1df0487b9ef9ad08ca2f5e758af` (verified `.env` and `docker-compose.override.yml` unchanged via `cmp -s`).
  2. Built `app` and `web` images serially while existing containers remained live.
  3. Stopped `app` at `2026-12-09T01:12:15Z`, captured consistent `mysqldump` of `tenon_example`, and cut over `app` + `web` without recreating `db` or `redis` volumes (`READY=1` at `2026-12-09T01:12:35Z`).
  4. Startup logs confirm CodeFirst created/verified 50 entities (including `SysUserOrg` and the three `sys_job_log` indexes) and inserted 25 new seed rows (`CrmMenuSeed` `1009`, `CrmRoleMenuSeed` grants for roles `1000..1002`, and `CrmHqAdminSystemMenuSeed` `158..167`).

## Live acceptance evidence

- **Public HTTPS health & login**: `/health`, `/health/ready`, and `/login` all return `200`.
- **Trial accounts & scopes**:
  - `总部管理员`: total `214`, `/crm/showcase` present in `/api/v1/personal/menu?moduleId=1000`, `GET /api/v1/sys/rbac/insight/overview` returns HTTP `200` / `code = 0`.
  - `华南区域经理`: total `128`, `/crm/showcase` present.
  - `深圳专员`: total `42`, `/crm/showcase` present.
- **Public safety gates**:
  - `TenonAdmin__DemoMode=false`, `CrmDemo__ReadOnly=true`, `CrmDemo__ImportDryRun=true` preserved.
  - `POST /api/v1/biz/customer/add` and `POST /api/v1/workflow/definition/add` return HTTP `403` / `code = 41002`.
  - `POST /api/v1/biz/customer/import/commit` returns `dryRun: true`, leaving `深圳专员` customer total unchanged at `42`.
- **Real headless Chromium (`google-chrome`)**:
  - `/login` renders `v0.8.2` footer, 3 trial quick-login buttons, and hides `superAdmin`.
  - `总部管理员` switches to CRM (`214`), opens `/crm/showcase` (all 5 showcase cards render, `SensitiveText` reveals `13800138000` from `138****8000`, XSS test payload strips `<script>` / `onerror` / `javascript:`), and navigates via shortcut directly to `/system/permission-insight` with real backend overview data and zero uncaught `pageerror` exceptions.

## Rollback

```bash
cd /root/opt/tenon/tenon-example
docker compose -p tenon-example stop app web
set -a && . ./.env && set +a
gunzip -c /root/opt/tenon/backup-example-082-20261209-010927/tenon_example.sql.gz \
  | docker exec -i -e MYSQL_PWD="$TENON_DB_PASSWORD" tenon-example-db-1 mysql -u root
docker tag tenon-example-app:pre-082-20261209-010927 tenon-example-app:latest
docker tag tenon-example-web:pre-082-20261209-010927 tenon-example-web:latest
docker compose -p tenon-example up -d --no-deps --no-build app web
```
