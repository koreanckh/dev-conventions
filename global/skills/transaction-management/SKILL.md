---
name: transaction-management
description: When writing or modifying code that uses DB/transactional resources (boundaries, rollback, side effects, concurrency)
---

# Transaction management

Rules on **transaction boundaries, rollback, side effects, and concurrency** that protect data consistency. Only principles independent of language/framework are here. Concrete APIs (`@Transactional`, `BEGIN/COMMIT`, `tx.Rollback()`, etc.) differ per stack and are connected only through "Implementation mapping" at the bottom.

## Principles

- **One business operation = one transaction.** The several writes belonging to one logical operation are either all committed or all rolled back. Leave no code path that can produce a "half-applied state".
- **Keep transactions short.** Only DB reads/writes go inside the boundary. Move these out: external API/RPC calls, publishing messages/events, email/push notifications, file uploads, waiting for user input, heavy pure computation. Always be aware that a connection and locks are held while the transaction is open.
- **Side effects after the commit.** Publish events, send notifications, and call external services after the commit is final. Send them before the commit and a rollback leaves ghost events that already went out. Use an after-commit hook or the outbox pattern (write an outbox row in the same transaction and send it separately after the commit).
- **On failure, rollback is the default.** Do not swallow an exception and create a partial commit. If an exception has to be caught inside the transaction, mark the transaction rollback-only after catching it, or rethrow it so that it propagates to the boundary.
- **Open the boundary explicitly, in one place.** Do not scatter transaction start/commit points over several layers; start in one place, the service/use-case layer. Lower-level functions only "join the transaction already open" and never commit themselves.
- **If you read and then write, assume concurrency.** Read-modify-write causes lost updates. Prevent them with optimistic locking (a version column) or a conditional update (`UPDATE ... WHERE version = ?`), and use pessimistic locks (`SELECT ... FOR UPDATE`) only for the sections that truly need them.
- **Take locks in a consistent order** to avoid deadlocks. When one transaction locks several resources, lock them **always in the same order**, everywhere in the code.
- **Secure idempotency.** Make the result apply only once even with retries and duplicate requests. Absorb duplicates with a unique constraint + upsert, or an idempotency key. Once a network is involved, assume that retries from a state of "not knowing whether it succeeded" always happen.
- **Keep the default isolation level, and leave the reason when you raise it.** The DB/framework default is enough in most cases. Raise it only for sections that truly need protection from phantoms or logical inconsistency, and add a comment on why.
- **Avoid atomicity across several stores (distributed transactions/2PC).** First try a design that narrows the boundary to a single store; if it is unavoidable, reach eventual consistency with a saga + compensating transactions (compensation).

## Antipatterns / cautions

- **External calls inside a transaction** — calling HTTP/RPC inside a transaction holds the connection and locks for that latency, and if the other side is slow or times out, rollback handling becomes ambiguous.
- **Read-modify-write without a lock/transaction** — if you compute from a value you read and write it back, concurrent requests overwrite each other's updates (lost update).
- **Publishing events before the commit** — even after a rollback the event has already gone out, and consumers refer to data that does not exist.
- **Catching an exception and just continuing** — depending on the ORM the transaction is already marked rollback-only, and a later commit attempt fails instead.
- **Wrapping the whole request in one transaction** — the transaction stays open for the entire request and holds locks for a long time. Wrap only the actual write section.
- **A long batch in one transaction** — undo logs/locks swell. Split into chunks and commit each, and design it to be resumable when interrupted (idempotent).
- **Misunderstanding propagation** — "join the existing transaction" and "start a new transaction" are different. Use nested calls without knowing which one applies and you get unintended commit/rollback scopes.

## Implementation mapping

The concepts are the same; only the expression differs per stack. Refer to the one the target repo uses.

- **Spring / JPA·MyBatis** — `@Transactional` (boundary, propagation, isolation), `@Version` (optimistic lock), `@TransactionalEventListener(phase = AFTER_COMMIT)` or `TransactionSynchronization` (side effects after commit).
- **Node (TypeORM/Prisma/Knex)** — `dataSource.transaction(cb)` / `prisma.$transaction([...])` / `knex.transaction(cb)`. Side effects go outside the callback (after commit).
- **Django** — `with transaction.atomic():`, side effects after commit with `transaction.on_commit(cb)`.
- **Go (database/sql)** — `tx, _ := db.BeginTx(...)` + `defer tx.Rollback()`, then `tx.Commit()` on success.
- **Raw SQL** — `BEGIN` / `COMMIT` / `ROLLBACK`, locking with `SELECT ... FOR UPDATE`.

## Required project parameters

- `stack` — picks which line of "Implementation mapping" above to use.

Nothing else differs per project. This document holds principles only.
