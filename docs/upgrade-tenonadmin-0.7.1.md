# TenonAdmin 0.7.1: published-package permission fix revalidation

Validation date: 2026-09-30. Validation completed with local, uncommitted changes.
The user subsequently authorized conventional commits and integration into local
`dev`; see the delivery procedure below. No push, PR, tag, package publication,
deployment or production database access is authorized or performed.
The online demo is unchanged. This continues the [0.7.0 validation](upgrade-tenonadmin-0.7.0.md)
that found a real ordinary-manager designer authorization blocker.

## Fixed release and workspace

| Item | Verified value |
| --- | --- |
| Consumer baseline | `origin/dev`, `2bf90a0d55d9c40936f2453ef66aa05eb1fc7627`; remote dev rechecked unchanged |
| Branch | `validate/tenonadmin-0.7.1`, created from the same baseline; carried prior uncommitted integration work |
| Before | original Core/Excel `0.6.0`; previous local validation Core/Excel/Workflow `0.7.0` |
| After | Core/Excel/Workflow exactly **0.7.1**, `net10.0` retained |
| Source | tag `v0.7.1`, **`e0e6e8fb2d699a9f573e218d1c6b3ecc3baff6fc`** |
| Frontend | preserved 0.6.0 consumer customizations + fixed-tag 0.7.0 Workflow migration; adopted the exact 0.7.1 definition-page delta |
| Templates | `0.7.1` downloadable artifact checked for README bootstrap; not a runtime reference or global install |

NuGet indices list installable stable `0.7.1` for all three runtime packages. Actual
nupkg downloads and all three nuspec repository commits match the tag SHA. GitHub
release is non-prerelease, published `2026-09-30T11:23:45Z`. `git ls-remote` and the
GitHub tag-ref API agree. Restore resolves all seven TenonAdmin packages to `0.7.1`
without dependency-resolution warnings. No ProjectReference or local package workaround.
Templates has no nuspec repository SHA; its artifact and the tagged source were
checked, rather than claiming metadata that does not exist.

Primary sources:

- NuGet flat-container `{tenonadmin,tenonadmin.excel,tenonadmin.workflow}/index.json`
- <https://github.com/Tenon-Net/TenonAdmin/releases/tag/v0.7.1>
- <https://github.com/Tenon-Net/TenonAdmin/blob/v0.7.1/docs/workflow-permission-fix-0.7.0.md>
- <https://github.com/Tenon-Net/TenonAdmin/tree/e0e6e8fb2d699a9f573e218d1c6b3ecc3baff6fc>

Downloaded SHA-256:

```text
TenonAdmin: fc6e78bc3f7f0c89ed6c198c76bd547b42bbf79742540b552115b8c0f0192790
TenonAdmin.Excel: 61ef3c5cce392f1ac1ef1a5e39b79d7a1e0ce58c6c20fb4611d6aaed5e9bce86
TenonAdmin.Workflow: e0d5f6cdb719e610ab3ebc2684fdc64327240cd2f530b5a4f83bce1dee43edf3
TenonAdmin.Templates: 954961993e5f772f82a8bbc23c9b864a549f0f7491c75d25e054e9ba393da0a8
```

Existing local work and `.omx/` were preserved. Before editing, a private binary diff
and all 74 reviewable local files were saved in the new validation directory
`/tmp/tenon-example-upgrade-0.7.1-u7kj6rh_`. Private credentials, SQLite backups,
MySQL dumps, uploads, raw host logs and browser traces stay there or in the isolated
browser run directories, never in git. The original 0.7.0 resources remain intact.

## Minimal consumer changes after 0.7.0

- Pin the three package references to `0.7.1`; package/lock root frontend version
  also `0.7.1`. Dependency graph/ranges unchanged, no bulk npm/NuGet update.
- `web/src/views/workflow/definition/index.vue`: adopt exactly the tagged two-line
  delta, detail and delete button checks use `{id:long}`. Other shipped workflow
  source is unchanged between the two tags; new upstream e2e is not redundantly
  copied over the stronger existing consumer test.
- `gen:api` runs against the upgraded **consumer** on `127.0.0.1:25176`; generated
  contract retains CRM and Workflow, not Integration. No generated file hand edits.
- Seed integration assertions cover all four corrected permission rows. HTTP
  `definition-rbac` remains red-capable for 0.7.0 and verifies successful 0.7.1
  reads plus refusal of ungranted users. SQLite comparison explicitly permits only
  these four framework-owned permission-field changes, retaining menu IDs/other
  fields and all original role associations.
- The first browser rerun passed definition reads (the old framework `403` was
  gone) but then timed out on the assignee picker: the local fixture's numeric
  grants `50/71` were user-detail/org-create, not picker reads. It now resolves
  actual `GET:/api/v1/sys/user/page` and `GET:/api/v1/sys/org/list` grants by their
  published codes, removing the unnecessary write grant. Only disposable test
  roles change; old-database preservation checks still use their original roles
  unchanged. Targeted ordinary-manager design/assign/save/publish passes **1/1**;
  `playwright-first.log` and `playwright-manager.log` retain both outcomes.
- During the first full unit run, all 202 assertions passed but four unhandled
  `EnvironmentTeardownError` rejections caused exit 1. The unchanged notification
  test fires asynchronous router/auth imports but only waits a microtask before
  teardown; a single-file run passed, confirming an intermittent lifecycle race.
  Its `afterEach` now uses Vitest's existing `vi.dynamicImportSettled()` to await
  actual imports. No runtime notification code, assertions or error checks changed.
  Initial failure remains in `vitest-first.log`; final rerun is recorded below.

The previous `Program.cs` Workflow registration and `UseWorkflow()` remain in the
same core callback with the consumer assembly. CRM services, import/export, all
seeds, routes, brand/login/proxy configuration, demo filter and appsettings were
not removed or relaxed. No new CRM business workflow, second module, React,
Integration, AI provider or framework backend source was added.

## What the published fix actually does

The framework keeps exact route constraints in `PermissionCode.Build`; it does
**not** strip `:long` or merge different constrained endpoints' authorization.
The four corrected framework-owned menu rows are:

| ID | Permission |
| --- | --- |
| 48003 | `GET:/api/v1/workflow/definition/{id:long}` |
| 48004 | `GET:/api/v1/workflow/definition/versions/{id:long}` |
| 48009 | `DELETE:/api/v1/workflow/definition/{id:long}` |
| 48042 | `POST:/api/v1/workflow/outbox/{id:long}/replay` |

Structure seed version is **9** (0.6.0: 4; 0.7.0: 8). `SyncOnUpgrade` updates
existing rows under the same menu IDs; existing role grants are retained, not
recreated. Core permission-cache keys are now `perm:{userId}:v2`, isolating old
cached values while preserving normal invalidation. This consumer uses the default
memory cache; live Redis cache migration is not claimed as locally tested.

## Database upgrade discipline

**Stop all old application replicas before starting the new version.** Do not
roll mixed 0.7.0/0.7.1 replicas: old initialization treats a different stored seed
version as an upgrade and can restore version 8 and the old permission codes.
Production remains untouched and needs a separately approved backup/rollback plan.

With seed enabled (this consumer's default), the migration occurs automatically.
Framework-owned structural fields with `SyncOnUpgrade=true` can be reset to their
seed values during a version bump: audit built-in menu title/order customizations.
Custom consumer menu/config/role/customer fixtures were checked for preservation.

For deployments with seed disabled or independently managed menu rows, do not
silently enable global seeding. Follow the upstream fix record to update the four
permission fields through the menu service, retaining IDs and role grants and
invalidating cache. Reload browser permissions and deploy the matching frontend.
No extra production CodeFirst enablement is needed solely for this permission fix.
Adding Workflow to a 0.6.0 deployment still requires creation of its tables under
the separately approved database initialization plan; the permission-only 8→9
seed update must not be confused with that first module schema integration.

SQLite cases use `sqlite3.Connection.backup()` from stopped writers, retaining
originals and upgrading independent copies. Both original 0.6.0 and previously
validated 0.7.0 fixtures are tested; the latter contains real granted ordinary
users, published definitions, approved/rejected histories and a pending task.
Their old accounts/grants are used directly after startup, not re-granted to hide
migration defects. Restart and read-only demo checks run again on each copy.

The deployment compose uses MySql, so SQLite was not substituted for deployment
dialect verification. The previous **owned validation** MySQL 8.0.46 container was
briefly started only to take consistent `mysqldump --single-transaction --routines
--triggers --no-tablespaces` backups of its stopped-writer 0.6.0 and 0.7.0 fixtures,
then stopped. No pre-existing production/framework/project container was changed.

A new owned container `tenon-example-upgrade-071-u7kj6rh`, loopback `33571`, private
data directory and credentials, imported each original dump into separate original
and upgrade databases. Its initial **600 MiB** limit caused a confirmed container
OOM (`OOMKilled=true`, exit 137) during import, not an application migration failure.
The interrupted copy and raw failure log were retained. Only this new container was
raised to **1 GiB**, with swap disabled; the same original consistent dumps were
imported into fresh `*_before_retry` / `*_upgraded_retry` databases. No old database
was deleted or reset, and no server integrity/security checks were disabled.

Both MySQL upgrade paths passed real HTTP CRM, corrected ordinary definition reads,
authorization refusal, pending/history persistence, second startup and demo checks.
The 0.6.0 path also ran the complete ordinary-user approve/reject/idempotency flow
after adding Workflow; the 0.7.0 path used its original grants and workflow histories
without re-granting users. Schema/seed version is 9; four corrected menu codes,
17 workflow tables, 32 menus and no workflow trial-role grants were verified.

Original consumer/custom rows preserved (old column list; only the four published
permission-field changes permitted, login/update timestamps excluded):

| Original fixture | Users | Roles | Orgs | Menus | Role-menu | User-role | Role-scope | Config | Customers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.6.0 | 8 | 4 | 9 | 12 | 168 | 4 | 4 | 1 | 215 |
| 0.7.0 with local Workflow roles | 8 | 8 | 9 | 44 | 200 | 8 | 8 | 1 | 215 |

The fresh MySQL case independently created the 0.7.1 schema, retained 214 seed-only
CRM customers and 17 workflow tables, exposed CRM/Workflow OpenAPI with healthy
readiness, and had stable business/seed counts on its second startup. The owned
container was stopped after validation; private original dumps/databases remain.

## Commands and actual results

Backend/frontend heavy tasks ran sequentially. Browser runs retain only their
isolated consumer host and Vite. Raw evidence is private under the new directory's
`logs/`; the following summaries and checked-in tests are reviewable.

| Gate | Command / check | Result / log |
| --- | --- | --- |
| Backend | `dotnet restore`; `dotnet build -c Release --no-restore`; `dotnet test tests/tenon-example.Tests -c Release --no-restore` | 0 build warnings/errors, **32 passed / 0 skipped**; final repeat `final-{restore,build,backend-tests}.log` |
| Packages | `obj/project.assets.json` inspection | all seven exact 0.7.1; no NU1603 |
| SQLite 0.7.0 → 0.7.1 | HTTP `crm`, `definition-rbac`, `persisted`; second start; `verify_sqlite_upgrade.py`; demo | passed; `sqlite-070-*.log` |
| SQLite 0.6.0 → 0.7.1 | same + HTTP `workflow` | passed; `sqlite-060-*.log` |
| Contract | `TENON_API_TARGET=http://127.0.0.1:25176 npm run gen:api` | generated from final consumer, byte-identical to prior contract; `gen-api.log` |
| Vue | `npm install`; `npm run typecheck`; `npm run lint`; `npm test -- --maxWorkers=1`; `npm run build` | all exit 0; **36 files / 202 tests**, no unhandled errors after teardown fix; final repeat `final-{typecheck,lint,vitest}.log`, install/build evidence `npm-install.log`, `web-build.log` |
| Browser | `TENON_E2E_API_PORT=25177 TENON_E2E_WEB_PORT=35177 TENON_E2E_BROWSER=<installed Chromium> npm run test:e2e` | **18/18 passed**, 0 skipped, exit 0, 3.2m; `playwright-final.log` |
| MySQL deployment dialect | independent MySQL 8.0.46, consistent backups/copies, both upgrade paths and new DB | passed, including second start/demo; `mysql-validation.log`, `mysql-{060,070}-*.log`; import OOM retained in `mysql-validation-first.log` |

SQLite ordinary-manager regression now returns **200/code 0** for both corrected
read routes, and ungranted ordinary accounts remain **403/41001**. The comparison
preserves customers and consumer/custom users, roles, organizations, configuration,
password hashes, menus and associations; 17 workflow tables / 32 menus / no trial
workflow grants. Fixed customer ID sets/scope DTOs remain unchanged, rather than
hardcoding displayed counts. Pending tasks and approved/rejected histories survive
restart. Restart comparisons exclude mutable login/session/refresh-token/job/operation
telemetry, not business or authorization records. The first comparison incorrectly
included token/operation telemetry produced by additional logins; its failure was
retained and the comparison corrected, without deleting records.

The same HTTP workflow checks cover ordinary manager/applicant/approver, approval
and rejection, non-assignee refusal, outsider participant isolation and idempotent
start/handling. Demo mode still rejects workflow writes with **403/41002**, including
superadmin; CRM import stays dry-run and export remains scoped. No fake outbox
transport was added; the default's terminal not-configured failure 48047 remains tested.

The ordinary-manager browser regression now completes create draft → read canvas
→ add human approval → choose the scoped designated approver → save/publish →
reload the designer. The ordinary employee browser regression separately completes
start → assigned approver handles → applicant sees approved result/history, without
using superadmin to perform approval. All nine workflow menu components resolve in
their original System/Business owning modules; three public CRM accounts retain
their default CRM entry and do not gain workflow menus.

## Acceptance and boundaries

**Completed within the authorized local scope; the 0.7.0 permission blocker is
resolved by installable 0.7.1 packages and the matching Vue delta.** Backend/unit,
HTTP authorization/approval, all 18 browser tests and SQLite/MySQL upgrade gates
pass separately. The changes are ready for scoped local integration following the
user's subsequent Git-delivery authorization, not production acceptance. Production still needs explicit
authorization, backup/rollback and replica-stop planning, plus the inherited
dependency-advisory decision. No customer-change approval was implemented.

- Existing npm audit findings remain **9** (5 high, 4 moderate); dependency graph
  unchanged. No security checks were disabled or unrelated audit-fix performed.
- No production migration/deployment, production overrides, multi-instance load,
  live Redis migration, external message delivery or all advanced workflow combinations
  are accepted by this local validation. Chunk-size and mixed dynamic/static-import
  build warnings remain inherited and separately scoped.
- Customer-change approval still requires a change snapshot/business key, form
  binding, transactional completion writeback under CRM scope, reject/cancel/re-submit
  idempotency and business regression tests. None were implemented here.
- A writable public approval sandbox still needs separate authorization/isolation;
  this upgrade does not relax demo protection or grant shared accounts approval rights.

## Authorized local Git delivery

After validation, the user requested commit organization and integration. Delivery
is limited to four independently reviewable English conventional commits on
`validate/tenonadmin-0.7.1`: consumer backend, matching Vue migration, validation
harness, and upgrade documentation. The original `.omx/`, databases, uploads,
credentials and raw validation logs are excluded. No hooks or checks are bypassed.

Code and validation commits prepared before this documentation commit:

- `0b6d1a9`: consumer backend and Workflow integration.
- `58eed85`: matching Vue migration and generated consumer contract.
- `c89a175`: isolated validation harness and test lifecycle fixes.

Recheck `origin/dev` and local `dev` against the recorded baseline before delivery;
integrate only by fast-forward, never reset or overwrite divergent work:

```bash
git switch dev
git merge --ff-only validate/tenonadmin-0.7.1
git log --oneline 2bf90a0d55d9c40936f2453ef66aa05eb1fc7627..dev
git status --short --branch
```

Git history and local refs identify the resulting commits without embedding this
document's own commit hash. Local integration does not imply a remote push, PR,
online-demo upgrade or production database migration; those remain unauthorized.
