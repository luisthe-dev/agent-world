# Deep Systems Reference: Concurrency, Idempotency & Database Optimization

This guide establishes the non-negotiable systems engineering standards for handling high-concurrency workloads, eliminating race conditions and deadlocks, enforcing request idempotency, and designing high-performance relational databases.

---

## 1. Concurrency Controls & Race Condition Elimination

### A. The Anatomy of a Financial Race Condition
Consider two simultaneous withdrawal requests of \$100 against an account with an available balance of \$100.
Without database concurrency controls:
```
Request 1: Read balance ($100) -> Balance >= $100 -> Wait (I/O)
Request 2: Read balance ($100) -> Balance >= $100 -> Deduct $100 -> Save balance ($0)
Request 1: Deduct $100 -> Save balance ($0)
Result: $200 withdrawn from a $100 balance. The system lost $100.
```
Application-level locks (e.g. in-memory mutexes) fail in multi-threaded, multi-worker, or multi-container server environments. Concurrency protection must be anchored in the database transaction engine.

### B. Pessimistic Row Locking (`SELECT ... FOR UPDATE`)
Pessimistic locking guarantees that only one transaction can read and mutate a row at a time.
```sql
BEGIN;

-- Acquires an exclusive row-level lock on the target wallet:
SELECT id, available_balance, locked_escrow_balance
FROM wallets
WHERE id = :wallet_id
FOR UPDATE;

-- Business validation:
-- If available_balance < :amount, ROLLBACK and return 422 Unprocessable Entity.

UPDATE wallets
SET available_balance = available_balance - :amount,
    updated_at = NOW()
WHERE id = :wallet_id;

-- Record double-entry ledger mutation:
INSERT INTO ledger_entries (id, wallet_id, amount, direction, balance_after, created_at)
VALUES (:uuid, :wallet_id, :amount, 'DEBIT', :new_balance, NOW());

COMMIT;
```

#### Row Locking Variants:
- `FOR UPDATE`: Blocks until the existing lock holder commits or rolls back. Default for financial balance updates.
- `FOR UPDATE NOWAIT`: If the row is currently locked by another transaction, abort immediately with an error (`55P03: lock_not_available`) rather than waiting. Useful for real-time APIs that prefer fast failure over queued latency.
- `FOR UPDATE SKIP LOCKED`: Skips rows that are currently locked by other transactions. This is the gold standard for high-throughput **Job Queues** and **Worker Processing Tables**:
  ```sql
  -- Worker dequeues the next 10 unassigned tasks without colliding with other workers:
  SELECT id, payload
  FROM task_queue
  WHERE status = 'pending'
  ORDER BY priority DESC, id ASC
  LIMIT 10
  FOR UPDATE SKIP LOCKED;
  ```

---

## 2. Mathematical Deadlock Prevention: Ascending Lock Order

### A. The Cyclical Wait-For Deadlock Problem
A deadlock occurs when Transaction A holds a lock on Resource 1 and waits for Resource 2, while Transaction B holds a lock on Resource 2 and waits for Resource 1:
```
Transaction A (Transfer $50 from Wallet 10 to Wallet 20):
  Locks Wallet 10 -> Attempts to lock Wallet 20 (Blocks!)

Transaction B (Transfer $30 from Wallet 20 to Wallet 10):
  Locks Wallet 20 -> Attempts to lock Wallet 10 (Blocks!)

Result: Circular dependency. Database detects deadlock (PostgreSQL 40P01) and aborts one transaction.
```

### B. The Ascending Lock Ordering Protocol
To eliminate deadlocks, all concurrent transactions MUST acquire multiple locks in a **globally uniform, deterministic order**.
By convention, always sort the entity IDs in **ascending alphanumeric / integer / UUID order** before requesting row locks:

```
Algorithm AscendingLockAcquisition(EntityIds):
  1. UniqueIds = Deduplicate(EntityIds)
  2. SortedIds = SortAscending(UniqueIds)
  3. BEGIN TRANSACTION
  4. FOR EACH id IN SortedIds:
       SELECT * FROM entities WHERE id = id FOR UPDATE;
  5. Execute business mutations
  6. COMMIT TRANSACTION
```

#### Multi-Account Transfer Implementation:
```sql
-- Transfer $50 from Wallet B (UUID: f47ac10b) to Wallet A (UUID: 123e4567):
-- Step 1: Compare identifiers: '123e4567' < 'f47ac10b'
-- Step 2: Lock Wallet A FIRST, then lock Wallet B SECOND:

BEGIN;

-- Lock Lower ID first:
SELECT id, available_balance FROM wallets WHERE id = '123e4567' FOR UPDATE;

-- Lock Higher ID second:
SELECT id, available_balance FROM wallets WHERE id = 'f47ac10b' FOR UPDATE;

-- Mutate balances:
UPDATE wallets SET available_balance = available_balance + 5000 WHERE id = '123e4567';
UPDATE wallets SET available_balance = available_balance - 5000 WHERE id = 'f47ac10b';

COMMIT;
```
Because all workers everywhere in the system follow the same ascending sort sequence, circular dependencies are mathematically impossible.

---

## 3. Optimistic Concurrency Control (OCC) & Version Stamping

### A. When to Use OCC
Pessimistic locks hold database connection locks during transaction execution, which reduces throughput when write contention is low.
Use Optimistic Concurrency Control when:
- Reads outnumber writes 100:1.
- Transactions span user interactions (e.g., user editing a form for 2 minutes).
- Row locking would hold open database connections too long.

### B. The Version Stamping (CAS) Pattern
Add an integer `version` or timestamp column to the table:
```sql
CREATE TABLE documents (
    id UUID PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    version INT NOT NULL DEFAULT 1,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

#### Mutation via Compare-And-Swap (CAS):
```sql
-- Step 1: Read document and current version:
SELECT id, title, content, version FROM documents WHERE id = :id;
-- Returns: version = 4

-- Step 2: Execute atomic update verifying version has not changed:
UPDATE documents
SET title = :new_title,
    content = :new_content,
    version = version + 1,
    updated_at = NOW()
WHERE id = :id AND version = 4;

-- Step 3: Check rows affected:
-- If RowsAffected == 1: SUCCESS.
-- If RowsAffected == 0: CONFLICT DETECTED! Another process updated this document.
--                       Abort and return HTTP 409 Conflict (or re-read and retry).
```

---

## 4. Distributed Locks via Redis (Redlock & Fencing)

When coordinating work across multiple server nodes outside a single relational database (e.g., executing a third-party payment gateway call, preventing duplicate scheduled cron executions):

### A. Safe Lock Acquisition
```redis
-- Atomically acquire lock if not already set, with 10-second TTL:
SET locks:payout:payout_123 <unique_ownership_token> NX EX 10
```
- `NX`: Only set if key does not exist.
- `EX 10`: Expire in 10 seconds to prevent permanent deadlocks if the worker crashes.
- `<unique_ownership_token>`: A random UUID for this acquisition, used only for compare-and-delete release; it is not a fencing token. A resumed worker can outlive its lease. Enforce monotonically increasing fencing at the protected resource, or use durable operation claims plus a stable provider idempotency key. Abort on lost ownership; never rely on lease TTL alone to prevent duplicate external payments.

### B. Atomic Lock Release (Lua Script)
Never release a lock with a simple `DEL` command. If the process took longer than 10 seconds, the lock may have expired and been acquired by another worker. Deleting it would release someone else's lock.
Release using an atomic Lua script:
```lua
if redis.call("get", KEYS[1]) == ARGV[1] then
    return redis.call("del", KEYS[1])
else
    return 0
end
```

---

## 5. Strict Idempotency Engine Architecture

Financial and mutation endpoints (`POST /api/v1/transfers`, `POST /api/v1/orders`) must be strictly idempotent to guard against network timeouts, client retries, and double clicks.

### A. Durable Idempotency State Machine

1. Authenticate/authorize the caller. Scope reservation and lookup by tenant/principal, method, normalized operation route and client key; compare a canonical request fingerprint before replay.
2. Atomically reserve the scoped operation in the authoritative database. For an existing operation, reject mismatched fingerprints, return a documented in-flight conflict, or replay the authorized completed result.
3. Commit the business mutation and replayable result with the operation identity in one transaction. If a provider call is needed, persist the pending operation and stable provider key first; reconcile an unknown outcome before finalizing the local effect. Do not hold a database transaction open across remote I/O.
4. Cache only the durable result in Redis. If caching fails or a worker crashes after commit, recover from the operation record rather than execute again.
5. Remove a reservation only after proving that no local or external effect committed. Timeouts are unknown outcomes, not proof of rollback. Retain durable deduplication for the supported retry/reconciliation horizon; an expired lease/cache entry is not a new operation.

### B. Storage Schema for Idempotency Records
```sql
CREATE TABLE idempotency_keys (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL,
    key VARCHAR(255) NOT NULL,
    user_id UUID NOT NULL,
    request_method VARCHAR(10) NOT NULL,
    request_path VARCHAR(255) NOT NULL,
    request_hash CHAR(64) NOT NULL, -- SHA-256 hash of payload to detect tampering
    status VARCHAR(20) NOT NULL DEFAULT 'PENDING', -- PENDING, RESOLVED
    response_code INT NULL,
    response_body JSONB NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    UNIQUE (tenant_id, user_id, request_method, request_path, key)
);

CREATE INDEX idx_idempotency_expiry ON idempotency_keys (expires_at);
```

Use an explicit non-null scope for platforms without organizations. Store normalized operation routes and a canonical fingerprint of all effect-relevant input. Expiry governs the documented retention/reconciliation policy; never delete unresolved operations solely because their cache TTL elapsed.

---

## 6. Database Optimization, Indexing & Storage Hygiene

### A. The B-Tree Index & The Leftmost Prefix Rule
A B-Tree index maintains sorted order. For a multi-column composite index:
```sql
CREATE INDEX idx_transactions_tenant_status_date
ON transactions (tenant_id, status, created_at);
```
Leading equality predicates usually constrain a multicolumn B-tree scan most effectively. Predicates on later columns can still use the index; compare plans for the project's database version, statistics and representative data before adding indexes. Column order influences scan cost, not a universal eligibility rule.

#### Column Order Strategy:
1. **First:** High-cardinality equality filter columns (e.g., `tenant_id`, `organization_id`).
2. **Second:** Low-cardinality equality filters (e.g., `status`, `type`).
3. **Third:** Range, inequality, or sorting columns (e.g., `created_at`, `due_date`).

### B. Covering Indexes (`INCLUDE` Clause)
When a query selects columns not present in the index, PostgreSQL must perform an expensive table heap lookup for every matching index entry.
A **Covering Index** includes additional payload columns directly in the leaf pages of the index:
```sql
CREATE INDEX idx_orders_customer_covering
ON orders (customer_id, status)
INCLUDE (total_cents, currency, created_at);
```
Query:
```sql
SELECT total_cents, currency, created_at
FROM orders
WHERE customer_id = :id AND status = 'COMPLETED';
```
`INCLUDE` makes an index-only scan possible when the query is covered. Planner choice, visibility-map coverage and table churn determine heap fetches and benefit. Measure using `EXPLAIN (ANALYZE, BUFFERS)` with representative data, and account for index storage and write cost.

### C. GIN Indexes for JSONB and Search
Standard B-Trees cannot efficiently index elements inside nested JSONB objects or document text:
```sql
-- GIN index for JSONB attribute filtering:
CREATE INDEX idx_users_metadata_gin ON users USING GIN (metadata jsonb_path_ops);

-- Optimized query using JSON containment operator (@>):
SELECT * FROM users WHERE metadata @> '{"role": "auditor", "tier": 2}';

-- GIN index for full-text search:
CREATE INDEX idx_articles_search ON articles USING GIN (to_tsvector('english', title || ' ' || content));
```

### D. Interpreting `EXPLAIN (ANALYZE, BUFFERS)`
Always verify execution plans before deploying queries to production:
```sql
EXPLAIN (ANALYZE, BUFFERS, VERBOSE)
SELECT * FROM orders WHERE tenant_id = '...' AND status = 'PENDING' ORDER BY created_at DESC LIMIT 20;
```
Key Warning Signs to Eliminate:
1. `Seq Scan on large_table`: Inspect rows visited, selectivity, buffers and competing plans; the scan may be appropriate, or an index may reduce cost. Measure before changing it.
2. `Rows Removed by Filter: 500,000`: Index was too generic; the engine had to discard half a million rows after reading.
3. `Buffers: shared read=12000`: High physical disk I/O. Desired state: `shared hit` (memory cache).
4. `Sort Method: external merge Disk`: Sort operations spilled from `work_mem` to disk.

---

## 7. Zero-Downtime Database Migrations (Expand/Contract)

Never alter, drop, or rename active columns in a single blocking migration. Follow the 4-phase Expand/Contract pattern:

### Phase 1: Expand
Add the new schema structure without breaking existing code.
```sql
-- Add new column as nullable:
ALTER TABLE users ADD COLUMN phone_number_e164 VARCHAR(20) NULL;
```
Deploy application code that writes to **both** `phone` (old) and `phone_number_e164` (new), but still reads from `phone`.

### Phase 2: Backfill
Run an asynchronous background script or chunked migration to backfill historical data:
```sql
-- Run in batches of 1,000 rows to avoid long transaction locks:
UPDATE users
SET phone_number_e164 = normalize_e164(phone)
WHERE id IN (
    SELECT id FROM users
    WHERE phone_number_e164 IS NULL AND phone IS NOT NULL
    LIMIT 1000
);
```

### Phase 3: Switch
Deploy application code that reads and writes exclusively to `phone_number_e164`. The legacy column `phone` is now idle.

### Phase 4: Contract
Drop the old column safely after verifying production stability:
```sql
ALTER TABLE users DROP COLUMN phone;
ALTER TABLE users ALTER COLUMN phone_number_e164 SET NOT NULL;
```
Result: Zero application downtime, zero dropped requests, zero schema lock contention.
