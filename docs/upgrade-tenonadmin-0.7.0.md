# TenonAdmin 0.7.0 consumer upgrade

Historical 0.7.0 results below are preserved. The published fix and current acceptance
are recorded separately in [0.7.1 revalidation](upgrade-tenonadmin-0.7.1.md);
this record does not imply that the old 0.7.0 package was repaired in place.

Validation date: 2026-09-30. At this historical validation gate, changes were **local and uncommitted**;
no commit, push, PR, tag, package publication, merge, deployment or production
database access was performed. The online demonstration has not been upgraded.

**Result: partially complete, not merge-ready.** Package/host/frontend integration,
CRM regressions and isolated human approval are implemented. The published `0.7.0`
definition menu grants do not authorize ordinary managers' detail/version reads.
The failing HTTP/browser regression is retained; no consumer authorization bypass
or framework implementation copy was introduced.

## Fixed baseline and release evidence

| Item | Verified value |
| --- | --- |
| Consumer baseline | fetched `Tenon-Net/tenon-example` `origin/dev`, `2bf90a0d55d9c40936f2453ef66aa05eb1fc7627` |
| Validation branch | `validate/tenonadmin-0.7.0` |
| Prior packages | `TenonAdmin` / `TenonAdmin.Excel` `0.6.0`; no Workflow reference |
| Target packages | `TenonAdmin` / `TenonAdmin.Excel` / `TenonAdmin.Workflow` **`0.7.0`**, exact declarations |
| Target source | `Tenon-Net/TenonAdmin` tag `v0.7.0`, commit `63c773ffe2725a708390407466d6b696a49914d9` |
| Prior frontend source | `v0.6.0`, commit `c7da8a0cb1a92e04aecba370371e65b746a0dc7f` |
| Template artifact | `TenonAdmin.Templates@0.7.0` checked because READMEs describe it; not added as a runtime dependency, not installed globally |
| Runtime | .NET SDK `10.0.401`, `net10.0` unchanged; Node `22.23.2`, npm `10.9.8` |

Release selection was not inferred from README or `dev`:

- NuGet flat-container indices for all three packages list `0.7.0` as the latest
  common stable version. The three `.nupkg` files were downloaded successfully.
- GitHub release `v0.7.0` is non-prerelease, published `2026-09-30T08:08:28Z`.
  `git ls-remote` and GitHub's tag-ref API resolve to the source SHA above.
- All four inspected NuGet nuspec repository commits match that SHA. Core depends
  on `TenonAdmin.AspNetCore 0.7.0`; Workflow depends on the same package; Excel
  depends on `TenonAdmin.Core 0.7.0`, OpenXml `3.5.1`, MiniExcel `1.45.0` and
  DI abstractions `10.0.5`. Dependency groups target `net10.0`.
- Real restore and `obj/project.assets.json` confirm all seven restored TenonAdmin
  packages (including transitive Core/Services/SqlSugar/AspNetCore) are `0.7.0`.
  There were no `NU1603` or other NuGet resolution warnings. No package locks or
  central version file existed in this consumer.
- Reviewed the fixed tag's `CHANGELOG.md`, `backend/samples/MinimalHost/Program.cs`,
  `WorkflowSetup.cs`, `WorkflowMenuSeed.cs`, workflow controllers/models,
  `docs/workflow/README.md` and `site/zh/guide/workflow.md`. The target stayed fixed
  throughout implementation; no moving branch was used as frontend source.

Primary evidence URLs:

- `https://api.nuget.org/v3-flatcontainer/{tenonadmin,tenonadmin.excel,tenonadmin.workflow}/index.json`
- `https://github.com/Tenon-Net/TenonAdmin/releases/tag/v0.7.0`
- `https://github.com/Tenon-Net/TenonAdmin/tree/63c773ffe2725a708390407466d6b696a49914d9`

Downloaded package SHA-256:

```text
tenonadmin.0.7.0.nupkg: 5f3dab3af59982bafeaae85102036428a02eecf294c038e9c926a15f0c727c73
tenonadmin.excel.0.7.0.nupkg: f173abaa871b9d380c64ccca84c05ae0e0b2296808b1aa14323a8a6e359c943e
tenonadmin.templates.0.7.0.nupkg: 54972a83db9804337e487ce0eb2416040fe86d22c37daae26e508d314fe09573
tenonadmin.workflow.0.7.0.nupkg: e3609f61af2dddb276db848368561f7772f62daab0f80b95d9ed2ca4b8b90acd
```

## Baseline isolation and implementation

The original workspace was `dev` at the baseline SHA, with only untracked `.omx/`.
That directory was preserved, not cleaned, staged or overwritten. The validation
branch was created from the freshly checked `origin/dev`. An independent detached
worktree under `/tmp/tenon-example-upgrade-0.7.0-3xtw0S/baseline` ran the old host.
Every database, upload directory, account fixture and MySQL resource was created
specifically for this validation. Existing services/ports/containers were not stopped.

The old frontend was byte-identical to upstream `v0.6.0` except for:

- consumer CRM API/types/page and zh/en locale extensions;
- `LoginForm.vue`'s three trial quick-login entries (superadmin credentials remain unpublished).

Backend changes were made in two stages:

1. Upgrade core and Excel, restore/build/run the original tests, then run CRM HTTP
   regression on a consistent copy of the old fixture database with the core-only binary.
2. Add Workflow and its pre-core registration; add `UseWorkflow()` to the **same**
   `AddTenonAdmin` callback that still adds the consumer assembly. All CRM services,
   import/export profiles, ten seed registrations, the conditional demo filter and
   `app.MapTenonAdmin()` remain present. No framework source was copied into the host.

The Web SDK was also prevented from treating `tests/**` as publishable Content.
Repeated builds had started recursively copying test runtime/deps JSON into host
output and producing `MSB3026` retries. This complements the existing Compile
exclusion; it does not exclude tests from execution.

Vue migration is **not a whole-app replacement**:

- Workflow API, generated-contract type aliases, model/form/runtime helpers,
  designer/components and nine menu pages were taken from the fixed target tag,
  including their shipped unit tests.
- Required shared changes include API-envelope validation, safe attachment download
  errors/filenames, scoped organization-leader input, UserPicker's real typed rows,
  ApiSelect unmount cancellation and dynamic deep-link restoration.
- Only the workflow/common/org zh/en locale delta was adopted. Integration pages,
  API, types, language namespace and its npm/e2e scripts were not added.
- Existing brand assets, trial login, CRM, proxy ports and tooling/dependency ranges
  were retained. Workflow needs no new frontend library: it uses the already installed
  Vue/Naive UI/table packages. The package/lock version changed to `0.7.0`; no bulk
  NuGet/npm upgrade or lockfile replacement was performed.
- The target's configurable `scripts/gen-api.mjs` is used by **this repo's** `npm run
  gen:api`. `schema.d.ts` was generated from the upgraded consumer on `127.0.0.1:25170`,
  not copied from MinimalHost and never edited by hand: **10 CRM and 35 Workflow paths**,
  no Integration paths. The final regeneration on `127.0.0.1:25175` uses the final
  Release host again and is checked for byte-identical output.

## Authorization and demonstration protection

Workflow uses its published menu rules: governance root `48000` belongs to framework
System (`ModuleId=1`); employee root `48050` belongs to the already-existing framework
Business (`ModuleId=2`). The 32 menu IDs do not collide with CRM `1000..1008` or its
roles/users/orgs. CRM keeps `code=crm`, `ModuleId=1000`; no second consumer business
module or CRM-specific workflow seed was introduced.

No existing trial role received a workflow grant. Only disposable local accounts
were granted validation roles:

- manager: definition page/detail/version/create/update/publish and hidden designer;
  no global monitor/admin bypass. The old local picker fixture mistakenly granted
  user-detail/org-create IDs rather than scoped picker reads; that path was blocked
  earlier by the definition GET defect. The fixture correction and successful picker
  verification are recorded in 0.7.1; no public grants were involved;
- applicant/approver/outsider: selected employee pages/read buttons, organization scope;
  no definition-management grants. Runtime commands use the framework's actual
  `ActiveSession`, initiator-scope and participant/assignee checks.
- superadmin was used to provision local roles/accounts and for read-only component
  discovery, **not** to substitute for ordinary users in the approval chain.

The existing `DemoReadOnlyFilter` and appsettings policy were not changed. With
`CrmDemo:ReadOnly=true` and `ImportDryRun=true`, workflow create/publish/start/approve
returns **403 / 41002**, including for superadmin; auth and CRM import remain
allowlisted. CRM import does not write, and export retains the list's data scope.
No workflow path was allowlisted, no public role was elevated, and no global demo
switch was substituted.

No external transport, SMS, model provider or fake-success adapter was added.
The DI-resolved default outbox transport is tested to return `TerminalFailure` /
`48047` (not configured). This local manual workflow does not need external delivery.

## Commands and results

Heavy backend and frontend commands were run **sequentially**. During browser runs
only the necessary consumer host and Vite process were retained. Evidence logs are
private under the validation directory's `logs/`; raw logs/traces/databases contain
local account/session material and are deliberately **not** included in git. The
sanitized summaries below and checked-in runnable tests are the reviewable evidence.

| Gate | Command / check | Result / private evidence |
| --- | --- | --- |
| Baseline restore/build | `dotnet restore`; `dotnet build -c Release --no-restore` in old worktree | 0 warnings/errors; `baseline-{restore,build}.log` |
| Baseline tests | `dotnet test tests/tenon-example.Tests -c Release` | **26 passed**, 0 skipped; `baseline-tests.log` |
| Baseline Vue | `npm install`; `npm run typecheck`; `npm run lint`; `npm test -- --maxWorkers=1`; `npm run build` | **22 files / 90 tests**; all scripts exit 0; `baseline-*.log` |
| Baseline browser | Chromium against old preview `35170` / host `25170` | real login/CRM page and scopes for all three trials; `baseline-browser.log` |
| Old fixture | `python3 tests/verify_upgrade.py seed` then `crm`, against 0.6.0 | representative data created by HTTP; IDs/scope DTOs saved privately; `baseline-{fixture,crm}.log` |
| Core/Excel only | restore, Release build, original tests, `verify_upgrade.py crm` | **26 passed**, same CRM sets; `core-excel-*.log` |
| Final backend | restore, Release build, `dotnet test tests/tenon-example.Tests -c Release --no-restore` | **32 passed**, 0 skipped, 0 build warnings/errors; `final-{restore,build,backend-tests}.log` |
| Resolved packages | `dotnet list package --include-transitive`; assets inspection | exact `0.7.0`, no resolution warnings; `packages.log` |
| Consumer contract | `TENON_API_TARGET=http://127.0.0.1:25170 npm run gen:api`; final repeat at `25175` | generated CRM + Workflow, final output byte-identical; `gen-api.log`, `final-gen-api.log` |
| Target Vue | `npm install`; `npm run typecheck`; `npm run lint`; `npm test -- --maxWorkers=1`; `npm run build` | **36 files / 202 tests**, all scripts exit 0; final repeat `final-{npm-install,typecheck,lint,vitest,web-build}.log` |
| Existing SQLite | `verify_sqlite_upgrade.py old.db upgraded.db`; real HTTP `crm`, `workflow`, restart `persisted` | preserved data + approval/rejection/idempotency/authorization; `sqlite-upgrade.log`, `upgraded-crm.log`, `workflow-http.log`, `workflow-restart.log` |
| Demo policy | `verify_upgrade.py demo` with local read-only overrides | all checks pass; `demo-http.log` |
| Browser/fresh DB | `TENON_E2E_API_PORT=25173 TENON_E2E_WEB_PORT=35173 TENON_E2E_BROWSER=<installed Chromium> npm run test:e2e` | **17 passed / 1 failed / 0 skipped**, exit 1; `playwright-fifth.log`; ordinary designer authorization blocker, not accepted as all-green |
| Deployment dialect | independent MySQL **8.0.46**, new DB and consistent 0.6.0 copy → 0.7.0 | passed fresh/restart, row preservation, scopes, approval/rejection, persistence and demo; `mysql-{baseline,upgrade,fresh}-validation.log`, `mysql-{crm,workflow,persisted,demo}.log` |
| Ordinary definition RBAC | `python3 tests/verify_upgrade.py definition-rbac` | **fails**: granted detail/version reads both return **403 / 41001**; `mysql-definition-rbac.log`; framework defect below |

Baseline and target builds both produce inherited chunk-size/dynamic-import warnings.
`npm audit --json` on the unchanged lock dependency graph reports **9 inherited
vulnerabilities (5 high, 4 moderate)**: Redocly/js-yaml/brace-expansion/nanoid/postcss
tooling and Vitest/markdown-it/md-editor-v3 advisories. They were not hidden or
auto-fixed by upgrading unrelated packages. Record a separately scoped security
patch decision before production acceptance.

### Test harness findings (not suppressed)

- The old Playwright config referenced a nonexistent consumer path
  `../backend/samples/MinimalHost`. It now runs this repository's already-built
  Release host, uses unique temporary SQLite/upload paths and random private credentials,
  fails on port conflicts and never reuses an arbitrary existing server.
- Enabling TOTP for real MFA testing also enforces `RequireReauth` on user/role writes.
  Initial browser runs correctly returned **40024**, rather than falsely succeeding.
  HTTP fixtures and shared admin-login helpers now perform real password reauthentication;
  the safety gate stays enabled. Created ordinary accounts perform real first-password
  change instead of bypassing the browser's password-change route.
- The old RBAC toast selector matched two success messages during save/restore.
  It now also asserts the real authorization response and identifies the latest matching
  success toast; the original selected-user/restore assertions remain.
- The increased login workload exercised **429 / 40008**. Helpers honor the server's
  bounded retry-after window; neither rate limiting nor assertions were disabled.
  These failed runs are retained privately as `playwright{,-second}.log`.
- Worker restart originally regenerated fixture paths/passwords even though the host
  stayed alive; the parent-issued resource environment is now reused within one run.
  New test runs still allocate new isolated resources. Reauthentication, like login,
  honors bounded server backoff. Browser contexts receive the real run's `baseURL`.
- The designer timeout was reduced to a real definition-GET assertion, exposing
  the `403` instead of waiting for a DOM element. The independent employee-browser
  check uses a definition created/published by the **ordinary HTTP manager**, so a
  blocked designer does not suppress unrelated UI verification or use a superadmin
  in the approval chain. The intended ordinary designer test remains red.

## Database upgrade procedure and evidence

Never use these instructions against production without a separate deployment
approval and database-specific backup/rollback plan.

1. Start the **baseline binary** with an independent database/upload directory and
   local seed credentials. Create the representative fixtures through real APIs.
   Record the trial users' exact customer-ID sets and scope DTOs.
2. Stop the old writer. For SQLite, use `sqlite3.Connection.backup()` to make a
   consistent independent copy (not a filesystem copy that might omit WAL). Keep
   the original. For MySQL, use a consistent `--single-transaction` dump and import
   into a newly created database in the isolated local container.
3. Start the upgraded binary against the copy, preserving business configuration.
   Development CodeFirst adds schema; production deliberately requires the existing
   explicit `EnableCodeFirstInProduction` gate. Schema/structural seed version is
   **4 → 8**. New framework seeds can synchronize; arbitrary customizations to
   framework-owned seed IDs therefore require an explicit operator review.
4. Verify health/readiness/OpenAPI, persisted rows/config/grants/scopes and workflow
   tables/menus. Complete approval plus rejection with minimally granted normal users.
5. Stop/restart the upgraded host; compare entity/seed/workflow row counts and exact
   pending/history state again. Rollback requires restoring the original database
   backup **and** old binary; merely downgrading packages does not undo schema/seed changes.

The SQLite old fixture contained 215 customers (214 seeds plus one genuinely added
local customer), eight consumer/test users, four consumer/test roles, nine consumer/test
organizations, twelve custom/CRM menus and 168 original role-menu associations.
All original consumer/customer rows were preserved; custom config `keep-me`, scoped
writer grants and password hashes remained intact. CRM ID sets/DTOs matched the
baseline, not hardcoded seed totals: **215 / 129 / 43** with this fixture. A separate
unmodified fresh seed retains the advertised seed counts.

The upgraded SQLite host discovers **49 entities**, including all **17 `wf_*` tables**;
OpenAPI exposes CRM and Workflow simultaneously. The second startup's entity/seed/
workflow counts were exactly unchanged. Approved/rejected histories and an intentionally
pending task survived restart. The automated fresh-host idempotency test also retains
the seed-only CRM `214 / 128 / 42` and verifies no workflow trial-role grants.

The committed deployment compose uses **MySql** (`mysql:8.0`), not SQLite.
Validation therefore also created a separate memory-limited MySQL **8.0.46**
container `tenon-example-upgrade-070-3xtw0s`, loopback port `33570`, with a private
data directory/password. No pre-existing database container was reused or changed.

- `tenon_baseline`: the original 0.6.0 binary created schema/seeds; the same HTTP
  fixture and CRM baseline checks ran with independent MySQL fixture IDs.
- With the writer stopped, `mysqldump --single-transaction --routines --triggers
  --no-tablespaces tenon_baseline` made a consistent private backup. It was imported
  into newly created **`tenon_upgraded`**, retaining the original database.
- The upgraded host preserved every old consumer/custom row in the same nine
  compared tables: **8 users, 4 roles, 9 orgs, 12 menus, 168 role-menu grants,
  4 user-role links, 4 role-data-scope links, 1 config and 215 customers**. Comparison
  uses the old column list (the newly added nullable `sys_org.LeaderUserId` is not
  mistaken for a changed old field) and excludes login/update timestamps only.
  Password hashes, custom menu/grant/config values and exact customer data remained.
- All **17 Workflow tables**, **32 menus**, CRM module `1000` and zero workflow
  grants on trial roles were checked. HTTP CRM ID sets/scope DTOs remained equal
  to the independently recorded MySQL baseline (**215 / 129 / 43** for this fixture).
  Manual approve/reject, start/handle idempotency, ordinary-user authorization,
  persistent pending/history data and read-only demo checks passed against MySQL too.
- The second upgraded startup preserved business/seed/workflow row counts. Runtime
  session/log/job telemetry and actively delivered outbox state are excluded from
  this seed-idempotency comparison, not deleted. The first count probe correctly
  observed new startup job logs; that was a comparison-harness issue, not seed drift.
- A separately created **`tenon_fresh`** ran the upgraded binary directly: 214 seeded
  customers, 17 Workflow tables, 32 menus, health/readiness and both OpenAPI surfaces;
  second-start business/seed counts were stable.

Commands used the same checked-in HTTP phases with `DbType=MySql`, independent
`TENON_VALIDATION_STATE` and loopback host `25174`. Only connection strings/passwords
were supplied privately. SQL dump, original-row snapshots and raw logs stay outside
git. The owned container was stopped after validation, not removed; its data and
backup remain private for review. This proves local MySQL migration compatibility,
**not** a production migration or knowledge of production data/custom overrides.

## Published-package blocker: ordinary definition reads

Minimal real-host reproduction (normal, non-demo mode):

1. Install the three exact `0.7.0` packages and register Workflow as in `Program.cs`.
2. Create an enabled non-superadmin manager and grant the published definition menu
   buttons `48002..48007` plus its pages/root; do not grant administrative bypass.
3. That manager successfully calls definition `page`, `add` and `publish`.
   Their personal permissions contain `GET:/api/v1/workflow/definition/{id}` and
   `GET:/api/v1/workflow/definition/versions/{id}` from seed IDs **48003/48004**.
4. `GET /api/v1/workflow/definition/<created-id>` and `versions/<created-id>` both
   return **HTTP 403**, envelope **41001**. Consequently the ordinary manager's
   shipped designer cannot load the draft it just created.

Fixed-tag source explains the evidence: `WfDefinitionController` declares
`{id:long}` routes, while `WorkflowMenuSeed` stores `{id}` permission codes.
`RolePermissionAttribute` uses `PermissionCode.Build`, which lowercases/prefixes the
route template but **does not strip route constraints**. The resulting permission
codes differ. Browser trace confirms the requested ID equals the newly returned ID;
this is not numeric precision, missing grants or a fake-service issue. Independent
HTTP reproduction on MySQL and the browser reproduction on SQLite agree.

```bash
# After the local seed/workflow phases, using their private environment:
python3 tests/verify_upgrade.py definition-rbac
# Observed (exit 1; these checks intentionally still assert the required success):
# grant=GET:/api/v1/workflow/definition/{id}, HTTP=403, code=41001
# grant=GET:/api/v1/workflow/definition/versions/{id}, HTTP=403, code=41001
cd web
npm run test:e2e -- --grep 'ordinary manager designs'
```

No seed rewriting, extra all-access role, copied controller, permission-provider
override or security-disable workaround was added. The ordinary manager's browser
create/edit/publish chain is **not accepted**. The exact version/SHA and reproduction
are ready for an independently authorized upstream dogfood issue; no issue or PR
was automatically created. Any future patched version must be separately pinned
and revalidated rather than following `dev` during this run.

### Re-run the checked-in HTTP checks

Use newly created resources only. Set credentials outside git; never paste real
values into committed files or publish raw traces.

```bash
export TENON_VALIDATION_API=http://127.0.0.1:25170
export TENON_VALIDATION_STATE="$VALIDATION_DIR/state.json"
# Supply TENON_VALIDATION_ADMIN_PASSWORD and TENON_VALIDATION_PASSWORD privately.
python3 tests/verify_upgrade.py seed       # Once, against 0.6.0 on a NEW local DB
python3 tests/verify_upgrade.py crm        # Save baseline ID sets; repeat after upgrade
# Stop writer, consistent backup, start 0.7.0 on the COPY.
python3 tests/verify_sqlite_upgrade.py "$OLD_DB" "$UPGRADE_DB"
python3 tests/verify_upgrade.py crm
python3 tests/verify_upgrade.py workflow   # Local roles/accounts only; once per fixture
python3 tests/verify_upgrade.py definition-rbac # Currently exposes the published-package blocker
# Restart the upgraded host on the same DB.
python3 tests/verify_upgrade.py persisted
# Restart with CrmDemo__ReadOnly=true and CrmDemo__ImportDryRun=true.
python3 tests/verify_upgrade.py demo
```

For browser tests first build the backend, then run the frontend scripts (not in
parallel). `npm run test:e2e` provisions its own local resources and roles; the
approval test never uses a shared trial role or superadmin as applicant/approver.

## Boundaries, risks and next stage

- Production was neither contacted nor migrated; local MySQL cannot prove the state
  of the actual deployment, its operator overrides, load or rollback procedure.
- Only the requested minimum human flow and representative permissions were exercised.
  Large datasets, multi-instance runtime, Redis, external delivery, AI, all advanced
  parallel/delegation/timeout combinations and all four database dialects are not
  acceptance claims of this consumer upgrade.
- Frontend dependency/branding modernization from upstream was intentionally not
  adopted; retained tooling passed the migrated pages. Inherited audit findings still
  need a separate security decision. No CI workflow existed to update.
- **Do not merge yet:** ordinary manager designer/detail/version authorization is a
  reproducible published-package blocker. Fix upstream under separate authorization,
  select a verified patched release and rerun the retained red checks and regressions.
  Build/API/database successes do not substitute for this required page/permission gate.
- Next authorized business stage still needs a customer-change draft/snapshot and
  business key, a form binder, atomic completion/writeback with current CRM scope
  enforcement, idempotent rejection/cancellation/re-submit handling and business tests.
  None of that business approval behavior was implemented here. A writable public
  approval sandbox would require a separate isolation/protection design, not relaxing
  this demo filter.
