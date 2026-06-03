# Advanced Database & SQL — Architect's Deep Dive

*The topics that turn "I can model and query" into "I can run this in production." Each section explains the concept, the failure mode it addresses, and runnable examples. Running tables: `CUSTOMER(id, name, city, points)`, `ORDERS(order_id, customer_id, amount, order_date)`, `ACCOUNT(id, balance)`, `EMPLOYEE(id, name, dept, salary)`.*

---

# 1. Indexing & Query Performance

## What an index is

An index is a **separate sorted data structure** (usually a **B-tree**) that lets the database find rows without scanning the whole table. Without one, `WHERE email = 'x'` reads every row (a **full table scan**, O(n)); with one, it's a tree lookup (O(log n)).

Think of it like the index at the back of a book: instead of reading every page to find "normalization," you jump straight to page 142.

```sql
CREATE INDEX idx_customer_email ON CUSTOMER(email);
```

![Full table scan vs B-tree index scan](diagrams/diagram_index_scan.svg)

## The trade-off (why you don't index everything)

Every index **speeds up reads but slows down writes** — each `INSERT`/`UPDATE`/`DELETE` must also update every index on the table. Indexes also consume disk. So you index columns you **filter, join, or sort on**, not every column.

| Good index candidates | Poor candidates |
|-----------------------|-----------------|
| Foreign keys (joined constantly) | Columns rarely queried |
| Columns in frequent `WHERE` | Low-cardinality columns (e.g. boolean `is_active`) |
| Columns in `ORDER BY` / `GROUP BY` | Tables that are write-heavy, read-rarely |

## Index types

**Composite (multi-column) index** — order matters. Follows the **leftmost-prefix rule**: an index on `(city, points)` helps `WHERE city = ?` and `WHERE city = ? AND points > ?`, but **not** `WHERE points = ?` alone.

```sql
CREATE INDEX idx_city_points ON CUSTOMER(city, points);
```

**Covering index** — includes every column a query needs, so the database answers from the index alone without touching the table ("index-only scan").

```sql
-- This query is fully covered by idx_city_points
SELECT city, points FROM CUSTOMER WHERE city = 'Cairo';
```

**Unique index** — enforces uniqueness *and* speeds lookups (a `UNIQUE` constraint creates one automatically).

## Reading the plan — `EXPLAIN`

`EXPLAIN` (or `EXPLAIN ANALYZE`) shows *how* the database will run a query — the single most important performance tool.

```sql
EXPLAIN ANALYZE
SELECT * FROM CUSTOMER WHERE email = 'sara@x.com';
```

What you're looking for:
- **`Seq Scan` / full table scan** on a large table in a hot query → a missing index (bad).
- **`Index Scan` / `Index Seek`** → the index is being used (good).
- Big gaps between *estimated* and *actual* rows → stale statistics; run `ANALYZE`.

> **Architect's rule:** don't guess at performance. Reproduce the slow query, run `EXPLAIN ANALYZE`, and add indexes based on what the planner actually does.

---

# 2. Transactions, Concurrency & Isolation Levels

## What a transaction really is

A **transaction** is a sequence of one or more operations treated as a **single logical unit of work**. Either *all* of its operations take effect, or *none* of them do — there is no in-between. This is the foundation of reliable data.

The textbook example is a **bank transfer**: debit account A, credit account B. These are two separate `UPDATE`s, but logically they're *one* action. If the system crashes after the debit but before the credit, money has simply vanished. A transaction guarantees that can't happen: both succeed together (`COMMIT`) or both are erased (`ROLLBACK`).

```sql
BEGIN;                                                    -- transaction starts
  UPDATE ACCOUNT SET balance = balance - 100 WHERE id = 1;  -- debit
  UPDATE ACCOUNT SET balance = balance + 100 WHERE id = 2;  -- credit
COMMIT;                                                   -- both saved atomically
```

## The transaction lifecycle (states)

A transaction moves through well-defined states:

1. **Active** — executing its statements.
2. **Partially committed** — the last statement has run, but changes aren't yet permanent (still in memory / write-ahead log).
3. **Committed** — `COMMIT` succeeded; changes are durable and visible to others.
4. **Failed** — an error or constraint violation occurred.
5. **Aborted** — rolled back; the database is restored to its state before the transaction began.

The only two ways a transaction ends are **COMMIT** (success, made permanent) or **ROLLBACK/ABORT** (undo everything).

![Transaction state lifecycle](diagrams/diagram_txn_states.svg)

## ACID — the four guarantees, explained

Transactions are defined by four properties:

- **Atomicity** — *all or nothing.* Every operation in the transaction completes, or none does. Implemented via the **undo log**: if anything fails, the database reverses partial work. *Example:* the transfer never debits without crediting.
- **Consistency** — a transaction moves the database from one **valid state to another**, never violating constraints, types, or rules. *Example:* a `CHECK (balance >= 0)` can't be left broken; if a step would violate it, the whole transaction is rejected.
- **Isolation** — concurrent transactions don't see each other's *incomplete* work; the result is as if they ran one after another. Controlled by **isolation levels** (below). *Example:* two simultaneous transfers from the same account can't both read the old balance and overdraw it.
- **Durability** — once **committed**, data survives crashes, power loss, restarts. Implemented via the **write-ahead log (WAL)**: changes are written to a durable log *before* being applied, so they can be replayed after a crash. *Example:* an order confirmed to the customer is still there after the server reboots.

> **How it's enforced under the hood:** the **WAL/redo log** gives you Durability (replay committed work after a crash) and the **undo log** gives you Atomicity (reverse uncommitted work). Together they make "all-or-nothing, and it stays" possible.

## Autocommit & transaction boundaries

By default, most databases run in **autocommit** mode: every single statement is its own transaction, committed immediately. To group statements you must open an explicit transaction:

```sql
BEGIN;            -- or START TRANSACTION
  ... statements ...
COMMIT;           -- or ROLLBACK
```

*Why it matters:* if you run two `UPDATE`s in autocommit and the second fails, the **first is already permanent** — your data is now inconsistent. Wrapping them in `BEGIN ... COMMIT` makes them atomic.

## Concurrency — where it gets hard

ACID's Atomicity, Consistency, and Durability are about a *single* transaction. The hard part in production is **Isolation**: many transactions running at the same time. Without control, they corrupt each other's view of the data.

## The three classic read anomalies

- **Dirty read** — you read another transaction's *uncommitted* change, which may be rolled back. You acted on data that never really existed.
- **Non-repeatable read** — you read a row twice in one transaction and get **different values**, because another transaction updated and committed it in between.
- **Phantom read** — you run the same `WHERE` twice and get **different rows**, because another transaction inserted/deleted matching rows.

## Isolation levels — the dial that controls them

Higher isolation = more correctness, less concurrency (slower). The SQL standard defines four:

| Level | Dirty read | Non-repeatable read | Phantom read |
|-------|:---------:|:-------------------:|:------------:|
| **Read Uncommitted** | possible | possible | possible |
| **Read Committed** *(common default)* | prevented | possible | possible |
| **Repeatable Read** | prevented | prevented | possible* |
| **Serializable** | prevented | prevented | prevented |

\*Some engines (e.g. PostgreSQL) prevent phantoms at Repeatable Read too via MVCC.

```sql
SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;
BEGIN;
  SELECT balance FROM ACCOUNT WHERE id = 1;
  UPDATE ACCOUNT SET balance = balance - 100 WHERE id = 1;
COMMIT;
```

## Locking, deadlocks & MVCC

- **Locks** — a transaction locks rows it changes so others wait. Shared (read) vs exclusive (write) locks.
- **Deadlock** — Tx A holds row 1 and wants row 2; Tx B holds row 2 and wants row 1. Both wait forever. The database detects this and **kills one transaction** (it gets a deadlock error and must retry). *Prevention:* always acquire locks in a **consistent order** (e.g. always lock the lower account id first).
- **MVCC (Multi-Version Concurrency Control)** — used by PostgreSQL, Oracle, MySQL/InnoDB. Instead of readers blocking writers, the database keeps **multiple versions** of a row so readers see a consistent snapshot while writers proceed. This is why "readers don't block writers" in modern databases.

> **Architect's note:** pick the *lowest* isolation level that's still correct for the use case. Use `SERIALIZABLE` for money movement; `READ COMMITTED` is fine for most reads. And always design retry logic for deadlocks — they're normal, not a bug.

---

# 3. Window Functions

The biggest gap in most SQL learning. A **window function** performs a calculation **across a set of rows related to the current row**, but — unlike `GROUP BY` — **keeps every row**. You get the aggregate *and* the detail in the same result.

The syntax: `function() OVER (PARTITION BY ... ORDER BY ...)`.
- `PARTITION BY` = the group the window covers (like `GROUP BY`, but rows aren't collapsed).
- `ORDER BY` = ordering within the window (needed for ranking and running totals).

![GROUP BY collapses rows; window functions keep them](diagrams/diagram_window_vs_groupby.svg)

## Ranking — `ROW_NUMBER`, `RANK`, `DENSE_RANK`

```sql
-- Rank employees by salary WITHIN each department
SELECT name, dept, salary,
       ROW_NUMBER() OVER (PARTITION BY dept ORDER BY salary DESC) AS row_num,
       RANK()       OVER (PARTITION BY dept ORDER BY salary DESC) AS rnk,
       DENSE_RANK() OVER (PARTITION BY dept ORDER BY salary DESC) AS dense_rnk
FROM EMPLOYEE;
```

- `ROW_NUMBER` — 1,2,3,4 (always unique).
- `RANK` — 1,2,2,4 (ties share a rank, then skip).
- `DENSE_RANK` — 1,2,2,3 (ties share, no skip).

*Real-world:* "top 3 earners per department" = wrap the above in a subquery and filter `WHERE rnk <= 3`.

## Running totals & moving averages

```sql
-- Running total of order amounts over time
SELECT order_date, amount,
       SUM(amount) OVER (ORDER BY order_date) AS running_total
FROM ORDERS;
```

## Comparing to other rows — `LAG` / `LEAD`

```sql
-- Each month's revenue vs the previous month (growth)
SELECT month, revenue,
       LAG(revenue) OVER (ORDER BY month)        AS prev_month,
       revenue - LAG(revenue) OVER (ORDER BY month) AS change
FROM MONTHLY_SALES;
```

*Real-world:* month-over-month growth, "previous order amount per customer," gap detection.

## Aggregate without collapsing

```sql
-- Show each employee AND their department's average salary on the same row
SELECT name, dept, salary,
       AVG(salary) OVER (PARTITION BY dept) AS dept_avg,
       salary - AVG(salary) OVER (PARTITION BY dept) AS diff_from_avg
FROM EMPLOYEE;
```

`GROUP BY` would give you one row per department; the window keeps every employee and adds the average alongside.

---

# 4. CTEs — Common Table Expressions (`WITH`)

A CTE is a **named temporary result set** defined with `WITH`, used to make complex queries readable by naming each step. It's the clean alternative to deeply nested subqueries.

## Basic CTE

```sql
WITH high_value AS (
    SELECT customer_id, SUM(amount) AS total
    FROM ORDERS
    GROUP BY customer_id
    HAVING SUM(amount) > 1000
)
SELECT c.name, h.total
FROM high_value h
JOIN CUSTOMER c ON c.id = h.customer_id
ORDER BY h.total DESC;
```

You can chain several CTEs, each building on the last — far more readable than nesting the same logic in `FROM (SELECT ... )`.

## Recursive CTE — for hierarchies

The killer feature: querying tree/graph data (org charts, category trees, bill-of-materials). Self-references until a stop condition.

![Recursive CTE walking a hierarchy](diagrams/diagram_recursive_cte.svg)

```sql
-- Walk an org chart: everyone under manager #1
WITH RECURSIVE org AS (
    SELECT id, name, manager_id, 1 AS level
    FROM EMPLOYEE WHERE id = 1                 -- anchor: the top manager
  UNION ALL
    SELECT e.id, e.name, e.manager_id, o.level + 1
    FROM EMPLOYEE e
    JOIN org o ON e.manager_id = o.id          -- recursive: their reports
)
SELECT * FROM org;
```

*Real-world:* "show the full reporting chain," "all sub-categories of Electronics," "every part inside this assembly."

---

# 5. `CASE` Expressions — Conditional Logic in SQL

`CASE` is SQL's if/else. It returns a value based on conditions, usable anywhere an expression is allowed.

## In SELECT — label or bucket data

```sql
SELECT name, salary,
       CASE
           WHEN salary >= 10000 THEN 'High'
           WHEN salary >= 5000  THEN 'Mid'
           ELSE 'Entry'
       END AS salary_band
FROM EMPLOYEE;
```

## Conditional aggregation (a pivot)

```sql
-- Count orders per status in ONE row per customer
SELECT customer_id,
       COUNT(CASE WHEN status = 'shipped'   THEN 1 END) AS shipped,
       COUNT(CASE WHEN status = 'pending'   THEN 1 END) AS pending,
       COUNT(CASE WHEN status = 'cancelled' THEN 1 END) AS cancelled
FROM ORDERS
GROUP BY customer_id;
```

*Real-world:* turning rows into columns (pivoting) for reports, custom sorting, and tier labels.

---

# 6. Views & Materialized Views

## View — a saved query (a "virtual table")

A view stores **the query, not the data**. Every time you select from it, the underlying query runs against live tables.

```sql
CREATE VIEW customer_orders AS
SELECT c.name, o.order_id, o.amount
FROM CUSTOMER c JOIN ORDERS o ON o.customer_id = c.id;

SELECT * FROM customer_orders WHERE amount > 500;   -- query it like a table
```

Why: hide join complexity, expose a simplified/secured slice of data (grant access to a view, not the raw tables), and centralize business logic.

## Materialized view — a cached result

A materialized view **stores the actual rows** on disk and must be **refreshed**. Reads are instant (no recomputation), but data can be stale between refreshes.

```sql
CREATE MATERIALIZED VIEW daily_revenue AS
SELECT order_date, SUM(amount) AS revenue
FROM ORDERS GROUP BY order_date;

REFRESH MATERIALIZED VIEW daily_revenue;   -- recompute (e.g. nightly)
```

> **View vs materialized view:** a view is always fresh but recomputed every read; a materialized view is fast to read but only as fresh as its last refresh. Use materialized views for expensive aggregations on dashboards.

---

# 7. NULL & Three-Valued Logic

`NULL` means **"unknown / missing,"** not zero and not empty string. This breaks normal logic in ways that cause real bugs.

## The core trap

Any comparison with `NULL` yields **UNKNOWN**, not true/false:

```sql
SELECT * FROM CUSTOMER WHERE city = NULL;     -- returns NOTHING (always unknown)
SELECT * FROM CUSTOMER WHERE city IS NULL;    -- CORRECT way to test for null
```

SQL uses **three-valued logic**: `TRUE`, `FALSE`, `UNKNOWN`. A `WHERE` keeps only rows where the condition is `TRUE` — so `UNKNOWN` rows are silently dropped.

## NULL-handling functions

```sql
-- COALESCE: first non-null value (great for defaults)
SELECT name, COALESCE(city, 'Unknown') AS city FROM CUSTOMER;

-- NULLIF: returns NULL if the two args are equal (avoids divide-by-zero)
SELECT revenue / NULLIF(orders, 0) AS avg_order_value FROM STATS;
```

## Other gotchas

- `NOT IN (subquery)` returns **no rows** if the subquery contains any `NULL` — use `NOT EXISTS` instead.
- Aggregates **ignore** `NULL` (except `COUNT(*)`): `AVG(salary)` skips nulls, it doesn't treat them as 0.
- `NULL` values don't violate `UNIQUE` constraints the way real values do (multiple NULLs are usually allowed).

---

# 8. Stored Procedures & Functions

Reusable code stored **in the database** and run on the server (close to the data).

## Stored procedure — a callable routine

```sql
CREATE PROCEDURE transfer_funds(IN from_id INT, IN to_id INT, IN amt DECIMAL)
BEGIN
    START TRANSACTION;
    UPDATE ACCOUNT SET balance = balance - amt WHERE id = from_id;
    UPDATE ACCOUNT SET balance = balance + amt WHERE id = to_id;
    COMMIT;
END;

CALL transfer_funds(1, 2, 100);
```

## Function — returns a value, usable inside queries

```sql
CREATE FUNCTION order_count(cust_id INT) RETURNS INT
BEGIN
    RETURN (SELECT COUNT(*) FROM ORDERS WHERE customer_id = cust_id);
END;

SELECT name, order_count(id) AS orders FROM CUSTOMER;
```

> **Procedure vs function:** a function *returns a value* and can be used inside a `SELECT`; a procedure *performs actions* (often multi-statement transactions) and is `CALL`ed. **Trade-off:** server-side logic is fast and centralized, but harder to version-control and debug than application code — keep core business workflows in the app, use procedures for data-heavy, performance-critical operations.

---

# 9. Brief but Important — Round Out the Picture

**Partitioning** — splitting one huge table into physical pieces (e.g. orders by month). Queries that filter on the partition key scan only the relevant piece ("partition pruning"). Essential past tens of millions of rows.

**Sharding / replication** — *sharding* spreads data across multiple servers (horizontal scale); *replication* copies data to read-replicas (scale reads, high availability). The realm of distributed systems and the **CAP theorem** (under a network partition, you choose consistency *or* availability).

**Security** — beyond `GRANT`: defend against **SQL injection** (always use parameterized queries, never string-concatenate user input), encrypt data at rest and in transit, and use **roles** rather than per-user grants.

**Backup & recovery** — full vs incremental backups, point-in-time recovery via the write-ahead log, and *testing* your restores (an untested backup is not a backup).

**Data types** — choose deliberately: `DECIMAL` (not `FLOAT`) for money to avoid rounding errors; store timestamps in **UTC**; pick the smallest integer type that fits; prefer native date/JSON types over strings.

---

# Priority Order (if you study these in sequence)

1. **Indexing + `EXPLAIN`** — biggest performance payoff.
2. **Window functions** — most-used "advanced" SQL feature.
3. **Transaction isolation levels** — correctness under concurrency.
4. **CTEs** (incl. recursive) — readability and hierarchies.
5. **NULL / three-valued logic** — silent-bug prevention.
6. Views, `CASE`, stored procedures — rounding out daily SQL.
7. Partitioning, sharding, security, backups — operational maturity.
