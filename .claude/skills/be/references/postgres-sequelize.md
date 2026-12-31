# PostgreSQL with Sequelize

Open when a change touches a repository, model, query operator, transaction, or schema on the SQL adapter. Paths are relative to the backend checkout under `src/`. The adapter is the default for feature modules; MongoDB is kept for AuditLog only (project decision). Before assuming either way, read the module's `RepositoryProvider` and `TransactionProvider` lines. On 2026-12-03 the code still differed from that decision: `auth`, `sso` and `one-signal` bind `Entity.AUTH` to `AuthMongoRepository`, `auth` also uses `TransactionProvider(MongoTransaction)`, and `data-partition` still provides and exports `MongoTransaction` while binding `SqlTransaction`. Report such a mismatch; do not migrate it as part of an unrelated task.

## Wiring

- A feature repository extends `SqlRepository<E>` (`modules/repository/sequelize/sql.repository.ts`) and injects its model with `@InjectModel(XModel)`; the contract stays the feature's `X-repository.interface.ts`, which extends `BaseRepository<E>`.
- The module binds `RepositoryProvider(Entity.X, XSqlRepository)` and `TransactionProvider(SqlTransaction)`. The service still injects `@InjectRepository(Entity.X)` and `@InjectTransaction()`; it never imports Sequelize.
- A model lives in `modules/repository/sequelize/model/` with `@Table({ tableName: Entity.X })` and must be listed in `modules/repository/sequelize/common/sequelize-model.ts`, which feeds `SequelizeModule.forFeature`. A model file alone is not registration.
- Document-shaped fields use `JsonbColumn` (for example `ChinhSach.phamVi`, `noiDung`).

## Primary key `_id`

**Choose by what the repo has** in `src/common/constant/constant.ts`, and never change the key type of a table that already exists:

| Repo exports | New PostgreSQL table | Column type of `_id` and of `<entity>Id` |
|---|---|---|
| `UuidPrimaryKey` | `@UuidPrimaryKey()` | `uuid`; the rest of this section applies |
| `StrV7Uuid` (current Base) | `@StrV7Uuid()` | String (`varchar`), value a UUIDv7 |
| Only `StrObjectId` (older Base) | `@StrObjectId()` | String (`varchar`), ObjectId value |

A foreign key always has the type of the `_id` it points to, including a reference from a new table to an older one. The rules on `:id`, `ma`, and the DTO apply to all three; `uuid` columns, `isUuidId`, and `newUuidId` apply only to the first.

Project decision for repos with `UuidPrimaryKey` (2026-12-07, replaces the 2026-12-06 `id BIGINT` and ObjectId-in-PostgreSQL conventions): every table keeps the key `_id`. Do not rename it to `id` and do not add an `id` alias.

- Every entity implements `BaseEntity` (`common/interface/base-entity.interface.ts`), whose key is `_id: string`. On a PostgreSQL model declare it with `@UuidPrimaryKey()` (`common/constant/constant.ts`): column type `UUID`, value a **UUIDv7** generated in Node (`uuid` v7, or `newUuidId()`), not by the database. Do not use `autoIncrement`/identity, a UUIDv4, or a database `DEFAULT` (PostgreSQL 15 has no `uuidv7()`). A seeder or a hand-written `INSERT` passes `_id` itself. A MongoDB schema (AuditLog) declares `_id` with `@MongoObjectId()` (ObjectId string, 24 hex characters).
- A column that refers to another record is named `<entity>Id` in camelCase (for example `nguonThuId`, `chinhSachId`) and has the same type as the target `_id`: `uuid`, Sequelize `DataType.UUID`. In a migration, declare the foreign key explicitly (`"userId" uuid NOT NULL REFERENCES "User" ("_id") ON DELETE RESTRICT`, as in `sequelize/migrations/20261207000000-khoi-tao-schema.js`), and index the column when it is joined or filtered. A reference to a MongoDB document (or from MongoDB to PostgreSQL, such as `AuditLog.uId`) is a plain string with no foreign key.
- The REST route parameter stays `:id` (`config/controller/base-controller-factory.ts`). The repository maps it to `_id` in `getById`, `updateById`, and `deleteById`, and responses return `_id` as a string UUID. Query conditions use `{ _id: ... }`.
- `_id` is a technical key, not a business code. A code that users see or that leaves the system (a bill code, a voucher number) needs its own `ma` column with `UNIQUE`. The bill module currently shows `_id` as "Mã bill" (`modules/bill/utils/sap-xep-bill.utils.ts`); do not copy that pattern.
- Before looking up an id that comes from input, check its format: `BaseService` already rejects a malformed id with 400 `error-invalid-id` through `repository.isValidId` (`isUuidId` for SQL, `isObjectIdString` for Mongo). In a custom service use `isUuidId`, or `@IsUUID()` in a DTO, before the query: PostgreSQL raises a syntax error for a non-UUID value in a `uuid` column. A malformed id must return 400 or 404, not a database error. Checking the format does not prove the record exists or that the caller may access it.
- `SqlRepository` adds `_id DESC` to every sort, and `getBatch` pages with `_id > lastId`. Both rely on UUIDv7 values increasing in creation order. That order holds across processes only to the millisecond and carries no business meaning, so sort business dates by `createdAt` or the business column, and keep `_id` only as the tie-breaker. To replace the pipe's default sort, follow `sortMacDinh` in `modules/phan-quyen/vai-tro/vai-tro.utils.ts`.
- Create DTOs omit the key with `OmitType(X, ["_id"])`; the code generator in `lib/@aisoft/cli` already does this. Raw SQL must quote the column as `"_id"` and bind values with replacements.
- AuditLog stays on MongoDB with its own `_id` (ObjectId string). A JWT issued before the key change (`sub` an ObjectId or a number) is rejected with 401: the user signs in again.
- UUIDv7 is not faster than `BIGINT` (the index is about 1.5 times larger); it is chosen so `_id` stays compatible with the frontend and other services, and ids do not collide across systems.
- Changing the name or type of the key means migrating every table, the API contract, and the frontend together. That needs a person's decision and the `db-migration` skill. It never belongs inside a feature task.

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
