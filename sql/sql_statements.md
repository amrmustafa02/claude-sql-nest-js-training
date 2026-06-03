# SQL Statements — Deep Dive with Real-World Examples

SQL commands fall into **five families**, grouped by what they do. The family tells you the rules — whether the action auto-commits, whether it can be rolled back, and what it touches.

| Family | Stands for | Purpose | Key statements |
|--------|-----------|---------|----------------|
| **DDL** | Data Definition Language | Define/change *structure* | `CREATE`, `ALTER`, `DROP`, `TRUNCATE`, `RENAME` |
| **DML** | Data Manipulation Language | Change *data* in tables | `INSERT`, `UPDATE`, `DELETE`, `MERGE` |
| **DQL** | Data Query Language | *Read* data | `SELECT` |
| **DCL** | Data Control Language | Manage *permissions* | `GRANT`, `REVOKE` |
| **TCL** | Transaction Control Language | Manage *transactions* | `COMMIT`, `ROLLBACK`, `SAVEPOINT`, `SET TRANSACTION` |

> Running scenario: an online store with `CUSTOMER`, `PRODUCT`, `ORDERS`, and `ACCOUNT` tables.

![SQL statement families](diagrams/diagram_sql_families.svg)

---

# DDL — Data Definition Language

DDL builds and changes the **schema** (tables, columns, constraints). DDL statements **auto-commit**: once run, they're permanent and normally can't be rolled back. Plan them carefully.

## CREATE

Defines a new database object (table, index, view, etc.).

**Example 1 — a table with constraints**

```sql
CREATE TABLE CUSTOMER (
    id      INT          PRIMARY KEY,
    name    VARCHAR(100) NOT NULL,
    email   VARCHAR(255) UNIQUE NOT NULL,
    city    VARCHAR(50),
    points  INT          DEFAULT 0 CHECK (points >= 0),
    joined  DATE         DEFAULT (CURRENT_DATE)
);
```
*Real-world:* setting up the customers table when the store launches.

**Example 2 — an index to speed up searches**

```sql
-- Customers are searched by email constantly → index it
CREATE INDEX idx_customer_email ON CUSTOMER(email);
```
*Real-world:* login queries (`WHERE email = ?`) become far faster on a large table.

**Example 3 — a view (a saved query)**

```sql
CREATE VIEW vip_customers AS
SELECT id, name, points
FROM CUSTOMER
WHERE points > 1000;
```
*Real-world:* the marketing team queries `vip_customers` without re-writing the filter each time.

## ALTER

Changes the structure of an existing object.

**Example 1 — add a column**

```sql
ALTER TABLE CUSTOMER ADD COLUMN phone VARCHAR(20);
```
*Real-world:* the store starts collecting phone numbers.

**Example 2 — add a constraint to an existing table**

```sql
ALTER TABLE ORDERS
ADD CONSTRAINT fk_customer
FOREIGN KEY (customer_id) REFERENCES CUSTOMER(id) ON DELETE CASCADE;
```
*Real-world:* enforcing referential integrity that was missing originally.

**Example 3 — drop or rename a column**

```sql
ALTER TABLE CUSTOMER DROP COLUMN phone;          -- remove a column
ALTER TABLE CUSTOMER RENAME COLUMN city TO town; -- rename a column
```
*Real-world:* cleaning up the schema as requirements change.

## DROP

Permanently removes an entire object **and its data**. Irreversible.

**Example 1 — drop a table**

```sql
DROP TABLE ORDERS;
```

**Example 2 — drop an index or view**

```sql
DROP INDEX idx_customer_email;
DROP VIEW vip_customers;
```
*Real-world:* decommissioning a feature. Use `DROP TABLE IF EXISTS ORDERS;` in scripts to avoid errors when it's already gone.

## TRUNCATE

Removes **all rows** but keeps the empty table structure. Faster than `DELETE`, resets identity counters, usually can't be rolled back.

**Example 1 — clear a staging table**

```sql
TRUNCATE TABLE staging_import;
```

**Example 2 — reset before a reload**

```sql
TRUNCATE TABLE ORDERS;     -- empties orders, table & columns remain
```
*Real-world:* wiping a temp table before each nightly data import.

> **DROP vs TRUNCATE vs DELETE:** `DROP` removes the table itself; `TRUNCATE` empties it instantly (all rows, no `WHERE`); `DELETE` removes selected rows and can be rolled back.

---

# DML — Data Manipulation Language

DML changes the **rows** inside tables. These changes belong to a transaction and can be rolled back until committed.

## INSERT

Adds new rows.

**Example 1 — a single row (named columns)**

```sql
INSERT INTO CUSTOMER (id, name, email, city)
VALUES (1, 'Sara Ali', 'sara@x.com', 'Cairo');
```

**Example 2 — multiple rows in one statement**

```sql
INSERT INTO CUSTOMER (id, name, email, city) VALUES
    (2, 'Omar Nabil', 'omar@x.com', 'Giza'),
    (3, 'Lina Said',  'lina@x.com', 'Cairo');
```

**Example 3 — insert from a query (copy rows)**

```sql
INSERT INTO vip_archive (id, name)
SELECT id, name FROM CUSTOMER WHERE points > 1000;
```
*Real-world:* one `INSERT` per signup; bulk insert when importing; insert-select when archiving.

## UPDATE

Modifies existing rows. **Always scope with `WHERE`** or you change every row.

**Example 1 — update one row**

```sql
UPDATE CUSTOMER
SET city = 'Alexandria'
WHERE id = 1;
```

**Example 2 — update many rows with an expression**

```sql
-- Give every Cairo customer 50 bonus points
UPDATE CUSTOMER
SET points = points + 50
WHERE city = 'Cairo';
```

**Example 3 — update from another table (correlated)**

```sql
-- Mark customers who have placed an order
UPDATE CUSTOMER c
SET status = 'active'
WHERE EXISTS (SELECT 1 FROM ORDERS o WHERE o.customer_id = c.id);
```
*Real-world:* a customer moves city; a promotion awards points; a flag is recomputed from related data.

> **The classic disaster:** `UPDATE CUSTOMER SET points = 0;` with no `WHERE` zeroes **every** customer. Preview with a `SELECT` first.

## DELETE

Removes rows. Row-selective and rollback-able (unlike `TRUNCATE`).

**Example 1 — delete one row**

```sql
DELETE FROM CUSTOMER WHERE id = 3;
```

**Example 2 — delete a filtered set**

```sql
DELETE FROM ORDERS WHERE order_date < '2020-01-01';   -- purge old orders
```

**Example 3 — delete using a subquery**

```sql
-- Remove orders belonging to customers in Giza
DELETE FROM ORDERS
WHERE customer_id IN (SELECT id FROM CUSTOMER WHERE city = 'Giza');
```
*Real-world:* GDPR account deletion; archival cleanup; cascading business cleanups.

## MERGE (UPSERT)

"Insert if new, update if exists" in one statement.

**Example 1 — standard MERGE**

```sql
MERGE INTO CUSTOMER c
USING incoming i ON (c.id = i.id)
WHEN MATCHED THEN UPDATE SET c.email = i.email
WHEN NOT MATCHED THEN INSERT (id, name, email) VALUES (i.id, i.name, i.email);
```

**Example 2 — PostgreSQL/MySQL upsert syntax**

```sql
INSERT INTO CUSTOMER (id, name, email)
VALUES (1, 'Sara', 'sara@new.com')
ON CONFLICT (id) DO UPDATE SET email = EXCLUDED.email;
```
*Real-world:* syncing data from an external feed where some records are new and some already exist.

---

# DQL — Data Query Language (`SELECT`)

`SELECT` reads data without changing it. Its clauses execute in this **logical order**:

```
FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT
```

**Example 1 — basic projection & filter**

```sql
SELECT name, price FROM PRODUCT WHERE price < 100;
SELECT DISTINCT city FROM CUSTOMER;          -- unique values
```

**Example 2 — filtering operators**

```sql
SELECT name FROM PRODUCT WHERE price BETWEEN 10 AND 100;
SELECT name FROM CUSTOMER WHERE city IN ('Cairo','Giza');
SELECT name FROM CUSTOMER WHERE email LIKE '%@gmail.com';
SELECT name FROM CUSTOMER WHERE city IS NULL;   -- never use = NULL
```

**Example 3 — aggregation with grouping**

```sql
SELECT city, COUNT(*) AS customers, AVG(points) AS avg_pts
FROM CUSTOMER
WHERE joined >= '2026-01-01'
GROUP BY city
HAVING COUNT(*) > 5
ORDER BY customers DESC
LIMIT 10;
```

**Example 4 — joining tables**

```sql
SELECT c.name, o.order_id, o.amount
FROM CUSTOMER c
JOIN ORDERS o ON o.customer_id = c.id
WHERE o.amount > 500;
```
*Real-world:* product listings, dashboards, reports, "my orders" pages — almost every screen runs a `SELECT`.

---

# DCL — Data Control Language

DCL manages **who can do what** — database security.

## GRANT

Gives privileges to a user or role.

**Example 1 — read-only access**

```sql
GRANT SELECT ON ORDERS TO reporting_user;
```

**Example 2 — full data access**

```sql
GRANT SELECT, INSERT, UPDATE, DELETE ON CUSTOMER TO app_user;
```
*Real-world:* analytics tools get `SELECT` only; the application account gets full DML.

## REVOKE

Removes privileges previously granted.

**Example 1 — remove one privilege**

```sql
REVOKE DELETE ON CUSTOMER FROM app_user;
```

**Example 2 — remove all access**

```sql
REVOKE ALL PRIVILEGES ON CUSTOMER FROM temp_contractor;
```
*Real-world:* tightening access after a role change or an incident.

> **Principle of least privilege:** grant only the minimum each user needs. A reporting tool should almost never have `DELETE`.

---

# TCL — Transaction Control Language

A **transaction** groups DML statements into one **all-or-nothing** unit (the *A* in ACID). TCL controls when changes become permanent.

![Transaction flow — COMMIT vs ROLLBACK](diagrams/diagram_transaction_flow.svg)

## COMMIT

Makes all changes in the current transaction permanent.

**Example 1 — commit a successful change**

```sql
BEGIN;
UPDATE PRODUCT SET stock = stock - 1 WHERE id = 42;
INSERT INTO ORDERS (order_id, product_id) VALUES (500, 42);
COMMIT;     -- both changes saved together
```

**Example 2 — commit a batch import**

```sql
BEGIN;
INSERT INTO CUSTOMER (...) VALUES (...);   -- many rows
INSERT INTO CUSTOMER (...) VALUES (...);
COMMIT;     -- the whole import lands at once
```

## ROLLBACK

Undoes all changes since the transaction began — as if nothing happened.

**Example 1 — the bank transfer (must be atomic)**

```sql
BEGIN;
UPDATE ACCOUNT SET balance = balance - 100 WHERE id = 1;
UPDATE ACCOUNT SET balance = balance + 100 WHERE id = 2;
-- if the second update fails:
ROLLBACK;   -- the first debit is undone too → no money lost
```

**Example 2 — abort after a mistake**

```sql
BEGIN;
DELETE FROM ORDERS;          -- oops, forgot the WHERE
ROLLBACK;                    -- nothing was actually deleted
```
*Real-world:* a crash mid-transfer can't leave one account debited without the other credited.

## SAVEPOINT

A bookmark inside a transaction; you can roll back to it without discarding everything.

**Example 1 — partial rollback**

```sql
BEGIN;
INSERT INTO ORDERS VALUES (101, 1, 1200);
SAVEPOINT after_first;
INSERT INTO ORDERS VALUES (102, 1, 25);
ROLLBACK TO after_first;     -- undo only the 2nd insert
COMMIT;                      -- keep the 1st
```

**Example 2 — multiple savepoints in a batch**

```sql
BEGIN;
INSERT INTO PRODUCT VALUES (...);
SAVEPOINT sp1;
UPDATE PRODUCT SET price = price * 1.1;    -- price hike
SAVEPOINT sp2;
DELETE FROM PRODUCT WHERE stock = 0;
ROLLBACK TO sp2;             -- keep insert + price hike, undo the delete
COMMIT;
```
*Real-world:* long multi-step jobs where you want to undo just the last faulty step.

> **ACID** = **A**tomicity (all-or-nothing), **C**onsistency (rules stay valid), **I**solation (transactions don't interfere), **D**urability (committed data survives crashes).

---

# Quick Reference — Which Family?

| Statement | Family | Rolls back? | Affects |
|-----------|--------|-------------|---------|
| `CREATE` / `ALTER` / `DROP` / `TRUNCATE` | DDL | No (auto-commit) | Structure |
| `INSERT` / `UPDATE` / `DELETE` / `MERGE` | DML | Yes (until commit) | Data (rows) |
| `SELECT` | DQL | N/A (read-only) | Nothing |
| `GRANT` / `REVOKE` | DCL | No | Permissions |
| `COMMIT` / `ROLLBACK` / `SAVEPOINT` | TCL | — | Transactions |

## The golden safety rules

1. **Always include `WHERE`** on `UPDATE`/`DELETE` — and preview it with a `SELECT` first.
2. **Wrap multi-step changes in a transaction** so a failure can't leave data half-updated.
3. **Treat DDL as permanent** — it auto-commits; test on a copy before running on production.
4. **Least privilege** — grant only the access each user truly needs.
