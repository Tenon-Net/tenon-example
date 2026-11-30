# TenonAdmin 0.7.3 public demo deployment

Deployed on 2026-10-26 UTC (Asia/Shanghai: 09:06). The user explicitly requested
server deployment after the [local upgrade validation](upgrade-tenonadmin-0.7.3.md).
Public HTTP and real Chromium acceptance passed after the switch.

## Release and target

- Demo: <https://tenonadmin.52moyu.net/login>.
- Server: `154.12.54.208`; application `/root/opt/tenon/tenon-example`.
- Framework: stable `v0.7.3`, commit
  `8b5d641d390d190c08d259be0020dbd054165620`; runtime Core/Excel/Workflow
  and all seven installed `TenonAdmin*` packages are exactly `0.7.3`.
- Templates: matching `TenonAdmin.Templates@0.7.3` artifact verified in the local
  upgrade record; not a runtime dependency.
- Vue: matching fixed-tag changes, retained consumer CRM/brand/quick login, and
  generated consumer API contract. The public login footer reports `v0.7.3`.
- Consumer source is the validated working-tree snapshot based on Git commit
  `005ee73c26945f5ec8e12ce999afcdd7b83bca50`, rather than a new Git commit.
  Server Git HEAD remains at that base. No commit, push or package publication
  was performed. The immutable archive and per-file SHA-256 manifest identify
  the actual build source; follow-up deployment documentation is synced separately.

Source archive SHA-256:
`a66573326a6d5b2a3f5984080fce404758080416467a976ace4b67dbd7f849f1`.

Release directory: `/root/opt/tenon/releases/tenon-example-073-20261026-005706`.
The source archive, manifest and extracted clean build context remain there.
Existing server credentials and Compose/Caddy settings were excluded from the
uploaded source and retained in their original locations.

| Image | Verified ID |
| --- | --- |
| Running backend | `sha256:b62d244ba16262294360e5d5516745cd08ae12dd17a94de3035e5b831c1d0eff` |
| Running frontend | `sha256:a753fde1963fd979b8c1f7264f969886784dd959a805627878b535c36766ef2f` |
| Retained 0.7.1 backend | `sha256:b2c1229b817a7a1c1a3d56d565b0aac1f94dcdd7be23ca443ec10fd60c1f903f` |
| Retained 0.7.1 frontend | `sha256:e17a15d119b1b70ba913779cb0ce3be9aa14d0c768eb168ad4415669736520b6` |

The new images have version/framework/source-archive labels and immutable local
release tags `tenon-example-app:073-a66573326a6d` and
`tenon-example-web:073-a66573326a6d`. Compose's existing image tags were moved to
those verified image IDs for the rollout.

## Backup and rollout

Private server backup: `/root/opt/tenon/backup-example-073-20261026-005706`.

It retains the consistent pre-migration database dump and checksum, source-before
archive, original Git commit/diff, environment/Compose files, host Caddyfile,
container inventory, original row snapshots, image tags, runnable verification and
rollback scripts, build logs and startup logs. An additional off-host source and
SQL backup was downloaded and its SQL checksum rechecked in the private local
`/tmp/tenon-deploy-073-vetcglsz/offhost-backup/` directory. Credentials and raw data are outside Git.

Database dump SHA-256:
`635b0abb8b17a27f7157c5b9558cec3d3050d37611af9080e1c52a01b2c567e2`.

Old images are retained as:

- `tenon-example-app:pre-073-20261026-005706`
- `tenon-example-web:pre-073-20261026-005706`

Order of operations:

1. Verify the existing 0.7.1 policy and real trial logins, save visible customer ID
   sets, scope DTOs and module preferences, and back up source/configuration.
2. Upload the validated source archive; verify its checksum and every manifest
   entry. Build backend and frontend sequentially in the clean release directory.
3. Take a consistent MySQL snapshot into an owned, separately named database;
   start the new backend against that copy with independent memory cache,
   WorkerId 63 and job scheduling disabled. Verify migration, public HTTP behavior,
   exact original rows, new menu permissions and indexes. Remove the preflight
   container and, after successful production acceptance, its owned database.
   Retain the dump and before/after evidence.
4. Stop the old production backend, then take the complete consistent
   `mysqldump --single-transaction --routines --triggers --no-tablespaces
   --databases tenon_example` backup. Verify success and SHA-256 before migration.
5. Extract only the release's manifested source files into the existing app
   checkout, preserving server-local environment, Compose files and host routing.
6. Tag the verified new images for the existing Compose project and run
   `docker compose -p tenon-example up -d --no-deps --no-build app web`.
7. Verify readiness, exact data preservation, real HTTP logins/read-only/dry-run,
   installed package versions and public Chromium logins.

The stop instruction was issued at `2026-10-26T01:06:13.109965+00:00`; public-loopback
readiness returned at `2026-10-26T01:06:27.536737+00:00` (about 14.4 seconds).
Old and new backend replicas did not run against the production database together.
MySQL, Redis and persistent volumes were retained; their original container IDs
are unchanged. Server `.env`, both Compose files and the host Caddyfile compare
byte-for-byte with their backups. No host proxy reload or routing change was needed.

## Acceptance evidence

| Check | Result / private evidence |
| --- | --- |
| Backend and frontend images | Both builds exit 0; `build-app.log`, `build-web.log` |
| Actual runtime packages | All seven `TenonAdmin*` libraries end in `/0.7.3`; `runtime-tenon-packages.json` |
| Isolated MySQL upgrade | Original data and HTTP baseline preserved; 17 workflow tables, 35 menus, both new job-log indexes; `clone-*.json`, `http-clone.log`, `clone-host.log` |
| Production row comparison | 9 users including password hashes, 3 consumer roles, 8 consumer orgs, 42 original consumer/workflow menus, 156 role-menu associations, 3 user-role and 3 role-scope records, and all 215 raw customers preserved; `production-{before,after,after-final}.json` |
| Structural additions | Precisely menu IDs 48043/48044/48045 added for force-transfer/terminate/skip; 35 workflow menus, 17 workflow tables, zero trial-role workflow grants |
| Job-log indexes | `idx_sys_job_log_job_end(JobId, EndTime)` and `idx_sys_job_log_end_start(EndTime, StartTime)` exist |
| HTTP data scopes | Same visible ID sets and scope DTOs, totals **214/128/42**, cross-scope detail refused; `crm-{before,after}.json`, `http-after.log` |
| Public Chromium | All three real logins pass; footer 0.7.3, correct scope banners/totals, hidden CRM CRUD buttons, import/export visible, no uncaught errors; local `logs/browser.log`, `browser-results.json`, `browser-{214,128,42}.png` |
| Read-only protection | CRM, system config and Workflow writes return HTTP 403 / code 41002; import returns `dryRun=true`, inserted=1 and unchanged row total; exports return XLSX |
| HTTPS | `/health`, `/health/ready` and `/login` all return 200 |
| Runtime policy | Production + Redis, `TenonAdmin__DemoMode=false`, `CrmDemo__ReadOnly=true`, `CrmDemo__ImportDryRun=true`; `unless-stopped` retained |
| Runtime stability | App/web running, 0 restarts, no OOM; database and Redis healthy at final inspection |

The raw customer count was already 215; the trial-visible sets remain 214/128/42.
HQ's existing default module `1` is retained; the other two remain `1000`.
Data comparison excludes mutable login/update timestamps and updater IDs. Existing
password hashes and all original menu fields/associations are checked; only the
three published new menu rows are allowed as structural additions.

The first preflight verifier compared total menu lists for exact equality and
therefore rejected the expected three new rows. It now checks every original row
unchanged and permits exactly the three published IDs. Original failure evidence
is retained; this verifier correction did not modify application code or live data.

Public screenshots and full raw logs remain private under `/tmp/tenon-deploy-073-vetcglsz/` locally and the
server backup directory above. A sanitized summary is checked in as
[deployment validation log](deployment-validation-tenonadmin-0.7.3.log).
The existing six npm advisories and unmapped SignalR notification endpoint retain
the limitations documented in the local upgrade record. Workflow writes remain
blocked in the public demo; no new trial permissions or writable approval sandbox
were introduced. Production OpenAPI remains disabled.

## Rollback

Rollback was prepared and syntax checked, but not executed. The script is bound to
this backup's own `state.json`; it validates the dump checksum, stops app/web,
captures the then-current SQL, restores the predeployment database and source,
retags the retained 0.7.1 images and starts only app/web. It does not remove volumes
or replace MySQL/Redis containers. Restoring images alone would not restore the
pre-upgrade seed/index state.

```bash
python3 /root/opt/tenon/backup-example-073-20261026-005706/rollback.py
```

After rollback, repeat health and the three trial-account checks. For the next
upgrade, use the recorded source manifest and running image labels: Git HEAD alone
does not identify this working-tree deployment. Keep server-local environment and
Compose overrides when integrating future source updates.
