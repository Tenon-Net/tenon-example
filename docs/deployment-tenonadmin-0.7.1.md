# TenonAdmin 0.7.1 demo deployment

Deployed 2026-09-30 UTC; final verification 2026-10-01 UTC. The user explicitly
requested deployment to the demo server using the credentials in the parent
directory. This supersedes the deployment exclusion in the earlier, historical
[local validation record](upgrade-tenonadmin-0.7.1.md).

## Release and target

- Demo: <https://tenonadmin.52moyu.net/login>.
- Server: `154.12.54.208`, application `/root/opt/tenon/tenon-example`.
- Consumer: `dev` / `005ee73c26945f5ec8e12ce999afcdd7b83bca50`, fast-forwarded
  from live `2bf90a0d55d9c40936f2453ef66aa05eb1fc7627` using a Git bundle.
  No remote push or package publication.
- Core/Excel/Workflow: stable `0.7.1`; all seven installed TenonAdmin packages
  verified in the running image's `tenon-example.deps.json`.
- Matching Templates artifact: `0.7.1`, as verified during local validation.
- Framework: `v0.7.1` / `e0e6e8fb2d699a9f573e218d1c6b3ecc3baff6fc`.
  Vue provenance remains the fixed-tag migration recorded in the ledger.

Image IDs (Docker's local image identifiers):

| Image | ID |
| --- | --- |
| New backend | `sha256:b2c1229b817a7a1c1a3d56d565b0aac1f94dcdd7be23ca443ec10fd60c1f903f` |
| New frontend | `sha256:e17a15d119b1b70ba913779cb0ce3be9aa14d0c768eb168ad4415669736520b6` |
| Retained backend | `sha256:988711dd00bc228be23344c87c3b1397acb92208f60228b3abe24e1d7cbafd61` |
| Retained frontend | `sha256:df40f60e8ed2ca0744e975b94ba13a891789d57f7f4458bf6d685c77f62bc765` |

## Backup and rollout

Private server backup:
`/root/opt/tenon/backup-example-071-20260930-134827/`.
It contains `.env`, Compose files, the host Caddyfile, original working diff and
commit, consistent `mysql-before.sql`, its SHA-256, old container inventory,
build/startup logs and the runnable verification scripts. Credentials, raw dumps
and screenshots stay outside Git. Old images are retained as
`tenon-example-app:pre-071` and `tenon-example-web:pre-071`.

Backup SQL SHA-256, rechecked successfully after deployment:
`797a157d2388e9daca09e9c20f18d1ba45ecc9fbe6006797d776adaab9c2b88a`.

Commands, in order (inside the existing application directory):

```bash
git fetch /root/opt/tenon/tenon-example-071.bundle HEAD
git merge --ff-only FETCH_HEAD
docker compose -p tenon-example build app
docker compose -p tenon-example build web
docker compose -p tenon-example stop app
docker compose -p tenon-example exec -T db sh -c \
  'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysqldump -uroot --single-transaction --routines --triggers --no-tablespaces --databases tenon_example' \
  > /root/opt/tenon/backup-example-071-20260930-134827/mysql-before.sql
docker compose -p tenon-example up -d --no-deps --no-build app web
```

Backend and frontend builds ran sequentially. The old backend was stopped before
the backup and migration; no mixed-version application replicas ran. MySQL,
Redis, persistent volumes and unrelated services were retained. Server-local
`restart: unless-stopped`, credentials and Compose overrides were preserved.
The host Caddyfile compares byte-for-byte with its backup; no proxy cutover or
reload was needed. Backend remains bound only to `127.0.0.1:8091`.

Effective runtime settings verified: `Production`, Redis cache,
`TenonAdmin__DemoMode=false`, `CrmDemo__ReadOnly=true`,
`CrmDemo__ImportDryRun=true`.

## Validation evidence

| Check | Observed result | Private evidence |
| --- | --- | --- |
| Backend image | Restore and Release publish succeeded | `build-app.log` |
| Vue image | `npm ci`, type checking and Vite build succeeded | `build-web.log` |
| Migration | Seed version 4→9, 49 entities, 17 Workflow tables, 32 Workflow menus; four repaired permission codes | `app-startup.log`, `migration.log` |
| Public access | HTTPS login and readiness both 200 | final external curl checks |
| Three real Chromium logins | 214/128/42, correct scope banners, hidden customer CRUD buttons, no uncaught errors | local `/tmp/tenon-demo-071-evidence/browser.log`, `browser-{214,128,42}.png` |
| HTTP comparison | Same customer IDs, scope DTOs, module access and defaults; cross-scope detail refused | `http-before.log`, `http-after.log`, `crm-{before,after}.json` |
| Write protection | System config and Workflow definition writes rejected with HTTP 403 / code 41002 | `http-after.log` |
| Import | Commit returns `dryRun=true`, reported inserted=1, Shenzhen remains 42 | `http-after.log` |
| Original records | All 215 raw customers, 9 users/password hashes, 8 consumer orgs, 3 roles/scopes/user-role records, 156 role-menu records and 10 consumer menus preserved | `data-preservation.log`, `mysql-{before,after}.sql` |
| Public permissions | Zero trial grants to Workflow menus | `migration.log` |
| Stability | App/web still running about 13 hours later; app OOM=false, Restarts=0; DB/Redis healthy | final Docker inspection |

The raw customer total was already 215 before deployment; the trial-visible sets
remain exactly 214/128/42. The existing HQ user's default module is `1`, retained
as a live preference; the other two remain `1000`. All three are enabled,
`MustChangePassword=false`, with a non-null password-change time.

Data comparison ignores mutable login/update timestamps and updater IDs, as the
existing upgrade verifier does. The existing CRM `SyncOnUpgrade` seed intentionally
repairs only `IsDelegatable=NULL`→`true` for role IDs 1000–1002; this expected
change is explicitly checked. No user, password hash, customer or association
was reset to make validation pass.

Production `/openapi/v1.json` correctly returns 404: the framework exposes it
only in Development. An initial probe assumed it was available; deployment was
already healthy, and subsequent checks confirmed the intended production behavior.
Initial public scripted probes also hit intermittent TLS/Cloudflare failures;
server-loopback HTTP checks, real public Chromium logins and final external curl
checks passed. Inherited build warnings and npm advisories retain the acceptance
boundary documented in the earlier validation record.

## Rollback if needed

Rollback has not been executed. Retained images and the completed, checksummed
pre-migration dump are available. Restore the database together with the old
application images; starting 0.6.0 against the upgraded seed state is insufficient.
The commands below restore only this demo database to its predeployment state;
save any later data before using them. Do not remove Compose volumes.

```bash
set -eu
cd /root/opt/tenon/tenon-example
deploy_backup=/root/opt/tenon/backup-example-071-20260930-134827
sha256sum -c "$deploy_backup/mysql-before.sha256"
docker compose -p tenon-example stop app web
docker compose -p tenon-example exec -T db sh -c \
  'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysqldump -uroot --single-transaction --routines --triggers --no-tablespaces --databases tenon_example' \
  > "$deploy_backup/mysql-before-rollback.sql"
docker compose -p tenon-example exec -T db sh -c \
  'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot -e "DROP DATABASE tenon_example"'
docker compose -p tenon-example exec -T db sh -c \
  'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot' < "$deploy_backup/mysql-before.sql"
docker tag tenon-example-app:pre-071 tenon-example-app:latest
docker tag tenon-example-web:pre-071 tenon-example-web:latest
docker compose -p tenon-example up -d --no-deps --no-build app web
curl -fsS http://127.0.0.1:8090/health/ready
```

Recheck the three public accounts after rollback. Working-tree source remains at
the deployed commit, so do not rebuild it expecting 0.6.0; its original commit
is recorded in the backup. Host routing and server secrets need no changes.

Workflow integration is now deployed, while public trial accounts retain their
existing permissions and read-only policy. No customer-change approval or writable
public approval sandbox was introduced.
