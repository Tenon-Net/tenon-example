# TenonAdmin 0.7.3 consumer upgrade

Validation date: 2026-10-25 (Asia/Shanghai). The consumer moves from 0.7.1 to
the latest stable release, 0.7.3, published 2026-10-23. This is a local source
upgrade. The public demo was subsequently upgraded to 0.7.3 on 2026-10-26;
see the [deployment record](deployment-tenonadmin-0.7.3.md).

## Fixed release and provenance

| Item | Value |
| --- | --- |
| Consumer starting commit | `005ee73c26945f5ec8e12ce999afcdd7b83bca50` |
| Source tag | `v0.7.3` |
| Source commit | `8b5d641d390d190c08d259be0020dbd054165620` |
| Runtime references | `TenonAdmin`, `TenonAdmin.Excel`, `TenonAdmin.Workflow`, exactly `0.7.3` |
| Resolved packages | All seven `TenonAdmin*` packages resolve to `0.7.3` |
| Bootstrap template | Downloaded `TenonAdmin.Templates@0.7.3`; not a runtime dependency |
| Frontend | Vue `web/` runtime/shared deltas extracted from the fixed tag; package version `0.7.3` |

GitHub release metadata confirms a stable, non-prerelease release. All four
downloaded NuGet artifacts declare the same repository commit as the source tag,
including Templates. No kernel source edits or local package references are used.

Downloaded artifact SHA-256:

```text
tenonadmin: 2441122dddbd6a30deb1bd971f6c8d5b0abd73012ff73d99e581abe599d81933
tenonadmin.excel: 600562db44ee9be407596a5af9054c7da8c2d784d0f29772f793eadc23c26fa1
tenonadmin.workflow: 0fbff32b3877110c8b656e67e061d2fd1fbd9d7b63a0dbe97f8a554e5b6a2ff5
tenonadmin.templates: 0b740d376e271ad3fe71617aca8acc3b59b0db84c95273ede8dc7115aa3b393f
```

Sources:

- <https://github.com/Tenon-Net/TenonAdmin/releases/tag/v0.7.3>
- <https://github.com/Tenon-Net/TenonAdmin/blob/v0.7.3/CHANGELOG.md>
- <https://github.com/Tenon-Net/TenonAdmin/tree/8b5d641d390d190c08d259be0020dbd054165620>
- NuGet flat-container downloads for `tenonadmin`, `tenonadmin.excel`,
  `tenonadmin.workflow`, and `tenonadmin.templates`, version `0.7.3`.

Existing work in AGENTS.md, the three READMEs, the ledger, deployment documentation
and `.omx/` was retained. The original diff, source archives, package artifacts,
isolated databases, private credentials and full raw logs are under
`/tmp/tenon-example-073-fb5i83_r/`. Sanitized verification output is retained in
[the validation log](validation-tenonadmin-0.7.3.log).

## Consumer changes

- Pin all three runtime dependencies to 0.7.3 and align the README template and
  bootstrap commands across English, Chinese and Japanese.
- Merge matching Vue shared components, authentication recovery, request handling,
  motion settings, workflow validation, task actions, participant/history display
  and administrator intervention UI. No React or Integration module is added.
- Retain consumer CRM endpoints, seeds, data scopes, read-only policy, import
  dry-run, quick trial login, Phosphor icons, brand tokens, development proxy ports
  and isolated browser configuration.
- Adopt the upstream frontend dependency ranges, lifecycle icon generation and
  lockfile. Keep the consumer's explicit Phosphor/Lucide icon support. Generate
  the icon subset from the merged consumer so CRM icons remain available offline.
- Generate `src/api/schema.d.ts` from the upgraded consumer's actual OpenAPI,
  including CRM and Workflow. The long-ID contract now accepts numbers and decimal
  strings; CRM IDs, API arguments and edit state also use `ApiId` without coercion.
- Update the seed regression to require 35 workflow menus and the three new
  intervention permissions, while continuing to assert zero trial-role grants.
  Add mobile browser checks for both new login skins with the CRM login controls.

## Database and HTTP verification

A new loopback-only 0.7.1 host created a disposable SQLite baseline. Existing HTTP
checks created representative users, roles, organizations, a custom menu/config,
an extra customer and real published workflow definitions with approved, rejected
and pending instances. CRM, ordinary-manager authorization and workflow history
checks passed before upgrade. The old writer was stopped before SQLite's backup
API produced an independent upgrade copy.

Starting 0.7.3 against that copy passed real HTTP logins, CRM scope comparisons,
scoped exports, multipart import preview, validation, dry-run commit, cross-scope
refusal and definition detail/version authorization. Approved/rejected histories
and the pending task survived both migration and a second startup. A separate
read-only startup rejected CRM and workflow writes, including super-admin writes,
while preserving import dry-run and exports.

Read-only SQL comparison preserved all original consumer/custom records: 8 users,
8 roles, 9 organizations, 44 menus, 200 role-menu associations, 8 user-role
associations, 8 role scopes, 1 config and 215 customers (214 seeds plus the local
fixture). Password hashes are included in the comparison; login/update timestamps
are excluded. There are 17 workflow tables, 35 workflow menus, no trial workflow
grants, one CRM module and `integrity_check=ok`. The new
`idx_sys_job_log_job_end` and `idx_sys_job_log_end_start` indexes exist in both the
upgrade copy and the fresh database.

A separate empty database passed first startup, health/readiness/OpenAPI discovery,
the complete HTTP CRM and workflow lifecycle checks, ordinary-manager authorization
and history persistence checks. `/openapi/v1.json` includes CRM and Workflow and
does not expose Integration routes.

## Commands and results

Backend and frontend heavy commands ran sequentially. Browser runs use one worker,
a fresh SQLite database and installed Google Chrome, with real consumer HTTP login.

| Gate | Command | Result |
| --- | --- | --- |
| Restore | `dotnet restore` | passed; all seven TenonAdmin packages exactly 0.7.3 |
| Release build | `dotnet build -c Release --no-restore` | passed, 0 warnings / 0 errors |
| Backend tests | `dotnet test tests/tenon-example.Tests -c Release --no-restore` | 32 passed / 0 skipped |
| SQLite upgrade/restart/fresh/demo | `tests/verify_upgrade.py` phases and `tests/verify_sqlite_upgrade.py` | passed; details above |
| Frontend install | `npm install` | passed with the matching upstream lockfile in a clean dependency directory |
| API contract | `TENON_API_TARGET=http://127.0.0.1:53211 npm run gen:api` | passed, generated from this consumer |
| Offline icons | `npm run gen:icons` | passed, includes merged consumer icons |
| Type checking | `npm run typecheck` | passed |
| Lint | `npm run lint` | passed |
| Vue tests | `npm test -- --maxWorkers=1` | 69 files / 343 tests passed |
| Production bundle | `npm run build` | passed; existing large offline icon/chart chunk warnings remain |
| Browser | `TENON_E2E_BROWSER=/usr/bin/google-chrome npm run test:e2e` | 20 passed / 0 skipped, exit 0 (4.2m) |

The first backend test run identified the expected upstream menu count change,
32 to 35. The updated assertion checks the actual new permission IDs and does not
grant them to trial roles. Initial npm installation against the old dependency
tree failed inside npm 10.9.8 Arborist (`edgesOut` on null). The old dependency
directory was preserved outside the repository; installing the fixed-tag lockfile
into a clean directory succeeded, without disabling peer-dependency validation.

The initial browser run passed the existing 18 tests but failed the two new mobile
checks because their expected count omitted the fixture's extra Shenzhen customer.
The mobile checks now compare the displayed total with the saved baseline ID set.
The first failure traces are retained privately.

The host's pre-existing SignalR negotiation 404s remain visible in browser logs;
this pass does not claim real-time notification delivery validation. Direct HTTP
and browser workflow operations are validated separately.

`npm audit` reports 6 advisories (2 moderate, 4 high) in the shipped dependency
tree, including Vite, Vitest, happy-dom and markdown dependencies. No forced
dependency upgrade was applied. Full details are in the private `npm-audit.json`.

## Deployment considerations

The local pass above validated SQLite. The subsequent
[2026-10-26 deployment](deployment-tenonadmin-0.7.3.md) also verified an isolated
MySQL copy and the actual production migration. Review the 0.7.2/0.7.3 release
notes for future deployments:

- Stop old replicas and take a consistent backup before new structural seeding;
  retain the previous images and database together for rollback.
- Verify the WorkerId lease table permissions and continuous renewal access.
- For CodeFirst-managed databases, review the new job-log indexes and production
  schema-sync settings. DBA-managed MySQL deployments can use the fixed-tag
  [index upgrade guidance](https://github.com/Tenon-Net/TenonAdmin/blob/v0.7.3/docs/upgrades/job-log-indexes.md).
- Deploy the matching frontend with the backend for numeric/string ID support.
  Review older published workflow snapshots against strengthened assignee/form
  validation and republish invalid definitions.
- Retain `CrmDemo:ReadOnly=true` and `CrmDemo:ImportDryRun=true` for the public demo.
