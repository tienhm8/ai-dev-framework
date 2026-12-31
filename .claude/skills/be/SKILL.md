---
name: be
description: "Implement, test, or review NestJS changes on aisoft-backend or a project derived from it. Entry point for backend work: checks which Base version the repo is on, loads the company handbook skill `aisoft-backend-coding` when installed, and adds guidance on transports, Observer logging, jobs, files, settings, health, and older Base versions."
---

# Backend on aisoft-backend

## Start here

1. **Load the handbook skill.** If the repo is built from aisoft-backend (it has `src/config/controller/base-controller-factory.ts`) and `aisoft-backend-coding` is installed, load it with the Skill tool. It is the main source for writing code on the Base: modules, DTOs, controllers, access, services, transactions, queries, migrations, tests. If it is not installed, say so once, then work from this skill and the source. For a NestJS repo not built from the Base, do not load it; follow that repo's own patterns.
2. **Check the Base version.** The handbook describes the current Base (NestJS 12); many projects are still on an older one. Before using a Base API, confirm it exists in this repo:

   ```bash
   grep -m1 '"@nestjs/core"' package.json
   for s in withTransaction withDefaultPaging IsQueryField AllowSsoRoles SsoPermissionInput CacheArgs BaseControllerFactoryV2 BaseServiceV2 ImportJobHandlerProvider StrV7Uuid UuidPrimaryKey StrObjectId; do
     printf '%-26s %s\n' "$s" "$(grep -rlw "$s" src | wc -l)"
   done
   ```

   A count of 0 means the API is not available here: use the fallback below. Check each symbol, because projects take parts of the Base at different times. Do not copy Base files in, and do not upgrade the Base or dependencies as part of another task; report the gap.
3. Check the approved task and the nearest working module, then make the change.

| Missing | Use instead |
|---|---|
| `withTransaction` | `startTransaction`, then one `commitTransaction` at the end of `try` and one `abortTransaction` in `catch`, then rethrow; pass `{ transaction }` to every call |
| `withDefaultPaging` | Set `page`, `limit`, and `skip` explicitly before `getPage` |
| `IsQueryField` | An allow-list of field names in the DTO |
| `AllowSsoRoles`, `SsoPermissionInput` | The role decorator and guard the nearest controller uses; see [authentication and data partition](references/authentication.md) |
| `CacheArgs` | The project's existing Redis access; no new cache layer |
| `BaseControllerFactoryV2`, `BaseServiceV2`, `ImportJobHandlerProvider` | `BaseControllerFactory` and `BaseImportService` |
| `StrV7Uuid` | The key decorator the repo's models use; see [primary key](references/postgres-sequelize.md#primary-key-_id) |

## When sources disagree

Highest first:
1. The approved task and design, and the rules in `.claude/rules/`. Branch, commit, and PR steps come from the framework skills, not the handbook.
2. The source of this repo: what exists, and the convention its modules already follow.
3. This skill, for logging ([Observer](references/logging-observer.md)) and the topics listed in the table below.
4. `aisoft-backend-coding`, for everything else.

The references here were written against NestJS 11.2.7, so verify file-level statements in them against the source. Report a difference that affects the task.

## Always

- **Controller → service → repository.** Every state-changing handler carries `@Operation`; services log through an `@Observer`-injected `TelemetryFacade`, not the Nest `Logger`, when the installed Observer version supports it.
- Check the adapter the module actually binds; a SQL or Mongo file alone is not evidence that it is active.
- A guard does not scope a repository query. Apply the data-partition policy, and do not expose raw entities, credentials, or database errors.
- In a project repo, do not edit Base code (`src/config/`, `src/common/`, built-in modules). If a change there is unavoidable, stop and tell the user.
- Run checks that fit the diff: `npm run build`, focused Jest via `npm test -- --runInBand <spec-path>`, `npm run start:di-check` for provider changes, `npm run test:e2e` when HTTP behavior changes. `start:di-check` connects to, and may alter, the database in `.env`: confirm it is disposable first. `npm run lint` modifies files; do not use it as a read-only check.

## Load more only when the task needs it

Handbook files are in the `aisoft-backend-coding` skill. Open its file first where one is listed; add the `be` reference for the extra detail named, or when the handbook is not installed.

| Task | Handbook file | Reference in this skill |
|---|---|---|
| Add a module, entity, model, or DTO; wire DI | `module-and-model.md` | [Module design](references/module-design.md), [dependency injection](references/dependency-injection.md), [DTO validation](references/dto-validation.md), [UserModule example](examples/module-example.md) |
| Primary key, or a column that refers to another record | `module-and-model.md` | [Primary key `_id`](references/postgres-sequelize.md#primary-key-_id): choose by what the repo has |
| Route, role, permission, data partition, audit log | `controller-and-access.md` | [Authentication and data partition](references/authentication.md); load `authentication` or `authorization` when that mechanism changes (see [skill-routing](../../rules/skill-routing.md)) |
| Service, transaction, generated code, error code | `service-and-transaction.md` | [Controller, service, and repository](references/controller-service-repository.md), [exception handling](references/exception-handling.md) |
| Query, populate, paging, row lock, soft delete | `query-and-repository.md` | [PostgreSQL with Sequelize](references/postgres-sequelize.md); the `postgresql`, `mongodb`, or `redis` skill only for engine-specific work |
| Project on MongoDB, or with internal JWT login | `mongodb.md` | |
| Table design, index, slow query | `database-design.md` | Skill `db-design` for a new design |
| Migration, seeder | `migration-and-testing.md` | Skill `db-migration` when data already exists |
| Tests | `migration-and-testing.md` | [Testing](references/testing.md), [repository-token Jest example](examples/testing-example.md) |
| Queue, cron, push notification, topic | `infrastructure.md` | [Jobs, notifications, and scheduling](references/jobs-and-notifications.md) |
| Upload, object storage, import/export | `infrastructure.md` | [Files and imports](references/files-and-imports.md) |
| Settings, sequences, bulk data operation | `infrastructure.md` (settings) | [Settings, sequences, and batch data](references/settings-and-batch-data.md) |
| gRPC, custom TCP, internal HTTP | `infrastructure.md` (calling a service) | [Microservice transports](references/microservice-transports.md); a service boundary or cross-service contract is the user's decision |
| Log, business event, operation record, span | | [Logging with Observer](references/logging-observer.md) |
| Health checks, logging setup, tracing | | [Health, logging, and tracing](references/health-and-observability.md) |
| Whether the Base already has something; merging a new Base | `reuse-base.md` | [Backend module map](references/backend-module-map.md) |
| Working in the aisoft-backend repo itself | `base-branches.md` | |
| Final self-check, code review | `review-checklist.md` | Skill `code-review` |
