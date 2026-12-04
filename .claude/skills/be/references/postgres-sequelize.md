# PostgreSQL with Sequelize

Open when a change touches a repository, model, query operator, transaction, or schema on the SQL adapter. Paths are relative to the backend checkout under `src/`. The adapter is the default for feature modules; MongoDB is kept for AuditLog only (project decision). Before assuming either way, read the module's `RepositoryProvider` and `TransactionProvider` lines. On 2026-12-03 the code still differed from that decision: `auth`, `sso` and `one-signal` bind `Entity.AUTH` to `AuthMongoRepository`, `auth` also uses `TransactionProvider(MongoTransaction)`, and `data-partition` still provides and exports `MongoTransaction` while binding `SqlTransaction`. Report such a mismatch; do not migrate it as part of an unrelated task.

## Wiring

- A feature repository extends `SqlRepository<E>` (`modules/repository/sequelize/sql.repository.ts`) and injects its model with `@InjectModel(XModel)`; the contract stays the feature's `X-repository.interface.ts`, which extends `BaseRepository<E>`.
- The module binds `RepositoryProvider(Entity.X, XSqlRepository)` and `TransactionProvider(SqlTransaction)`. The service still injects `@InjectRepository(Entity.X)` and `@InjectTransaction()`; it never imports Sequelize.
- A model lives in `modules/repository/sequelize/model/` with `@Table({ tableName: Entity.X })` and must be listed in `modules/repository/sequelize/common/sequelize-model.ts`, which feeds `SequelizeModule.forFeature`. A model file alone is not registration.
- Document-shaped fields use `JsonbColumn` (for example `ChinhSach.phamVi`, `noiDung`).

## Query and update operators

The base contract keeps Mongo-style operators, and `SqlRepository` translates them: `$inc`, `$unset`, `$setOnInsert`, `$exist` / `$exists`, and `$contains` (JSONB containment). Keep services on these operators; do not put Sequelize `Op` or raw SQL in a service. Check `modules/repository/common/base-repository.interface.ts` for what the contract allows before adding a new one.

## Transactions

- `SqlTransaction` opens `sequelize.transaction({ autocommit: false })`. Pass the same `transaction` option to every repository call in the unit of work, as `chayGiaoDich` in `chinh-sach` does.
- Inside a transaction, `updateOne` reads the row with `FOR UPDATE`, so concurrent writers on the same row run one after another.
- A transaction on PostgreSQL does not cover MongoDB (AuditLog), Redis, or remote calls.

## Errors

Map database failures in the service or `chay-giao-dich`, not in the controller. `common/utils/db-error.util.ts` exposes `isDuplicateKeyError` (SQLSTATE 23505) and `isWriteConflictError` (40001, 40P01). Do not return raw `Sequelize*` errors to the client.

## Schema changes

- Outside production, the app uses `synchronize` with `sync.alter` when it is the Redis-elected leader, and `SequelizeService.onModuleInit` drops older duplicate foreign-key and unique constraints. Starting the app, including `npm run start:di-check`, runs that against the database in `.env`. Point `.env` at a disposable database first.
- Production schema changes go through `sequelize/migrations` (`npm run db:migrate`), not `alter`. Follow the db-migration skill for the migration itself.

## Tests

- `modules/repository/sequelize/sql.repository.pg.spec.ts` checks `SqlRepository` on a real PostgreSQL. It runs only when `FIN_ACC_TEST_PG_URI` points at a dedicated test database (its tables are recreated) and is skipped otherwise; a skipped run is not a pass.
- Service specs use the in-memory `FakeRepo` and `FakeGiaoDich` (`modules/phan-quyen/dai-so/dai-so.test-utils.ts`). They prove service logic and abort paths, not SQL scope, JSONB behavior, locking, or rollback.
- `test/chinh-sach.e2e-spec.ts` runs HTTP end to end on a real PostgreSQL through `SequelizeModule.forRoot`, with the real `ValidationPipe`, `CommonExceptionFilter`, interceptor and `SystemRoleGuard` (only the JWT guard is faked). It needs `E2E_PG_URI` and is skipped without it. The URI must point at loopback port 5433 (not the dev database on 5432) and the account needs `CREATE DATABASE`. Each run creates a random `fin_acc_e2e_<uuid>` database and drops only that one. Example, with a throwaway container: `docker run -d --rm --name fin-acc-e2e-pg -p 127.0.0.1:5433:5432 -e POSTGRES_PASSWORD=<temp> postgres:15-alpine`, then `E2E_PG_URI=postgres://postgres:<temp>@127.0.0.1:5433/postgres npm run test:e2e -- chinh-sach`; remove the container afterwards.
- The harness uses a `TestRepositoryModule` with only the Sequelize part, because the real `RepositoryModule` also imports `MongooseModule` (AuditLog). Copy that approach for another module's e2e. `test/phan-quyen.e2e-spec.ts` still uses a Mongo harness (`E2E_MONGODB_URI`); do not cite it as evidence for the PostgreSQL path.
