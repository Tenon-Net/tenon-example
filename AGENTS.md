# AGENTS.md

## Product And Authorization Boundary

This repository is the TenonAdmin reference consumer application, not a kernel fork. CRM is its first flagship module; reusable engines move to TenonAdmin or a satellite package only after reproducible dogfood evidence and separate approval.

Use [the execution ledger](docs/app-ledger.md) as the source of truth for implemented stages and the current task's relevant upgrade/deployment record for acceptance history. Historical P0 limits do not erase the CRM application already shipped. A completed stage, a ledger entry, or a discovered kernel defect does not authorize the next business stage, kernel edits, a second module, a React frontend, deployment, or production writes.

The user's current instruction takes precedence over skill instructions and workflow preferences while preserving scope and authorization boundaries. Clarify uncertainties that affect business behavior or authorization. Confirm deletion, payments, and other irreversible actions before proceeding. Do not commit, push, deploy, publish, mutate production, or change another repository without explicit authorization for that action.

## Product Contracts

- Keep `TenonAdmin` and `TenonAdmin.Templates` on the same exact stable release. Extract `web/` from that matching tag or commit, never `dev`.
- Keep CRM work local. Only a reproducible kernel/template defect is a candidate for a TenonAdmin dogfood issue; opening the issue or changing the kernel remains separately authorized.
- CRM uses `code=crm`, `ModuleId=1000`; its route and menu belong to that module. The three trial users keep `DefaultModuleId=1000`, enabled non-super-admin accounts, `MustChangePassword=false`, non-null `LastPasswordChangeTime`, and no phone binding. Scope endpoints return structured DTOs; Vue creates localized zh/en range text.
- Preserve the public-demo read-only boundary and normal role authorization. Credentials, keys, private fixture data, and production configuration do not enter the repository.
- When commits are explicitly authorized, use one English Conventional Commit per independently reviewable task.

## Task Routing

- Read only the ledger section and upgrade/deployment record relevant to the requested change; historical records remain evidence and need not be reread for unrelated work.
- For backend behavior, inspect the affected service/controller, seeds, tests, and host setup. For Vue behavior, follow the [frontend contracts](web/CLAUDE.md) for the affected page, API, types, locales, and tests. For version upgrades or P0 revalidation, follow the complete checklist in [P0 validation](docs/p0-validation.md) or the applicable upgrade record.
- Preserve existing worktree changes and use current repository patterns. Heavy backend and frontend processes run sequentially because of local memory constraints.

## Verification

Choose the smallest verification that proves the changed behavior, then expand for shared contracts, dependency upgrades, failures, or unresolved risk. A focused code or documentation change does not require reinstalling both stacks or a real browser login unless it affects that path.

P0 bootstrap/revalidation remains a complete gate: run every gate required by [P0 validation](docs/p0-validation.md) or the applicable upgrade record, including its backend bootstrap/HTTP/OpenAPI and frontend generation/static/browser checks. Do not report P0 complete when any required check is skipped, simulated, or blocked.

Record release/version/tag/commit, commands, sanitized logs, results, gaps, and applicable validation evidence in `docs/`. Do not rewrite historical audit records to describe later results.
