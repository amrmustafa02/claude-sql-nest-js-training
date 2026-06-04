# Database Design — Relationships & Participation

## 1. Relationships

A **relationship** is an association between two or more entities (tables). In an ER diagram it's drawn as a diamond connecting entities.

Example: `STUDENT` *enrolls in* `COURSE`.

### Cardinality (relationship types)

Cardinality describes **how many** instances of one entity relate to another.

| Type | Meaning | Example |
|------|---------|---------|
| **One-to-One (1:1)** | One row in A relates to at most one row in B | One `PERSON` has one `PASSPORT` |
| **One-to-Many (1:N)** | One row in A relates to many rows in B | One `DEPARTMENT` has many `EMPLOYEES` |
| **Many-to-Many (M:N)** | Many rows in A relate to many rows in B | Many `STUDENTS` take many `COURSES` |

> M:N relationships are implemented with a **junction (bridge) table** holding the two foreign keys.

### Diagram — Cardinality types

![Cardinality types](diagrams/diagram_cardinality.svg)

---

## 2. Participation Constraints

Participation answers: **must every instance of an entity take part in the relationship, or is it optional?**

### Total Participation (mandatory)

Every instance of the entity **must** participate in the relationship. There can be no row without a matching relationship.

- Drawn as a **double line** between the entity and the relationship.
- "At least one" is required.

**Example:** Every `EMPLOYEE` must work in a `DEPARTMENT`. An employee cannot exist without a department → `EMPLOYEE` has total participation.

### Partial Participation (optional)

Some instances **may or may not** participate in the relationship.

- Drawn as a **single line**.
- Participation is optional ("zero or more").

**Example:** Not every `DEPARTMENT` is managed by an employee at all times → `DEPARTMENT` has partial participation in the *manages* relationship.

### Diagram — Total vs Partial notation

![Participation notation](diagrams/diagram_participation.svg)

---

## 3. Total vs Partial — Side by Side

| | Total Participation | Partial Participation |
|---|---|---|
| **Meaning** | Every instance must participate | Participation is optional |
| **Minimum** | At least one (1) | Zero (0) allowed |
| **Notation** | Double line `=` | Single line `—` |
| **Keyword** | Mandatory | Optional |

---

## 4. Keys

A **key** is an attribute (or set of attributes) used to uniquely identify a row in a table.

### Super Key
Any attribute or **set of attributes that uniquely identifies a row** — even if it contains extra, unnecessary attributes.

- Example: in `STUDENT(id, email, name)`, these are all super keys: `{id}`, `{id, name}`, `{email, name}`, `{id, email, name}`.
- A super key is **not necessarily minimal** — it may include redundant attributes (e.g. `{id, name}` still identifies the row, but `name` is not needed).

### Candidate Key
A super key that is **minimal** — no attribute can be removed without losing uniqueness.

- Example: `{id}` and `{email}` are candidate keys (each alone is enough).
- `{id, name}` is **not** a candidate key, because `name` is redundant → it's only a super key.
- A table can have **several** candidate keys. One is chosen as the **primary key**; the rest are *alternate keys*.

> **Super key vs candidate key:** every candidate key is a super key, but not every super key is a candidate key. Candidate keys are the *minimal* super keys.

### Natural Key
A key formed from **real-world, meaningful data** that already exists in the entity.

- Examples: email address, national ID number, ISBN, country code.
- Pros: meaningful, no extra column needed.
- Cons: can change (people change email/name), may be large, or not always unique/available.

### Surrogate Key
An **artificial, system-generated** key with no business meaning, created just to identify rows.

- Examples: auto-increment `id`, UUID/GUID.
- Pros: never changes, always unique, compact, independent of business data.
- Cons: meaningless to humans, requires an extra column.

> Many designs use a **surrogate key as the primary key** while keeping a natural key (like email) as a *unique* constraint.

### Foreign Key
An attribute (or set) in one table that **refers to the primary key of another table**. It links the two tables and enforces **referential integrity** — you can't reference a row that doesn't exist.

- Example: `ORDER(id, customer_id, ...)` where `customer_id` is a foreign key pointing to `CUSTOMER(id)`.
- The value must either match an existing primary key in the referenced table, or be `NULL` (if optional).
- This is how relationships (1:N, M:N) are physically implemented in tables.
- Actions like `ON DELETE CASCADE` / `ON DELETE SET NULL` control what happens to child rows when the parent is deleted.

**CASCADE** makes the database *automatically propagate* a parent change to its children, so no orphaned references remain:

- `ON DELETE CASCADE` — delete the parent → its children are deleted too (delete a `CUSTOMER` → delete their `ORDERS`).
- `ON UPDATE CASCADE` — change the parent's PK → the children's FK is updated to match.

```sql
FOREIGN KEY (customer_id) REFERENCES CUSTOMER(id)
    ON DELETE CASCADE
    ON UPDATE CASCADE;
```

> Use `CASCADE` only where children can't exist without the parent; otherwise prefer `SET NULL` (orphan safely) or `RESTRICT` (block the delete). See Section 10 for the full list of referential actions.

> **Primary key vs foreign key:** the primary key identifies rows *within* its own table; the foreign key *links* to the primary key of another table.

### Keys at a Glance

| Key | Minimal? | From real data? | Notes |
|-----|----------|-----------------|-------|
| **Super key** | No (may have extras) | Either | Uniquely identifies, possibly with redundant attributes |
| **Candidate key** | Yes | Either | Minimal super key; PK is chosen from these |
| **Natural key** | Usually | Yes | Meaningful but can change |
| **Surrogate key** | Yes | No | Generated (e.g. auto-id, UUID); stable |
| **Foreign key** | — | — | Points to another table's PK; enforces referential integrity |

---

## 5. Mapping an ER Diagram into Tables

Mapping (logical design) is the process of converting an ER diagram into relational **tables** with primary keys (PK) and foreign keys (FK). The standard algorithm has **7 steps**, each handling a specific ER construct.

> **Notation used below:** `TABLE(PK, attr, _FK→OTHER_)`. Underlined-style `_FK_` marks a foreign key, **bold** marks the primary key.

### Deep Dive — How Mapping Actually Works

Before the worked example, understand the **principles** behind every rule. The relational model only has tables, columns, primary keys, and foreign keys — so every ER concept must be expressed using just those building blocks.

**1. Entities become tables, attributes become columns.**
An entity is a "thing" with properties; a table is rows of those things. So each entity type → one table, and each of its attributes → one column. Each row = one instance of the entity.

**2. Every table needs a primary key.**
A relational table must be able to identify each row uniquely. So mapping always assigns a PK — either a key that already exists in the entity (natural/candidate key) or a generated surrogate key.

**3. The relational model is "flat" — no nesting allowed.**
A table cell holds **one atomic value**. That single rule explains two mappings:
- A **composite** attribute (address = street+city+zip) can't be stored as one nested cell, so it is *flattened* into separate columns.
- A **multivalued** attribute (an employee with several phones) can't put many values in one cell, so it is *pulled out* into its own table with one row per value.

**4. Relationships are expressed only through matching key values (foreign keys).**
Tables have no "links" or pointers — the only way to connect two tables is to **repeat one table's primary key as a column in another** (a foreign key). To decide *where* the FK goes, ask **"how many?"** (cardinality):
- **1:N** — the "one" side's PK is copied into the "many" side, because each "many" row points to exactly one parent. (You can't go the other way: a single cell can't hold many parent keys.)
- **1:1** — same idea, but the FK can live on either side; you choose the side with **total participation** so the column is never NULL, and add `UNIQUE` to stop it becoming 1:N.
- **M:N** — neither side can hold the other's key in a single cell (both sides have "many"), so you **must create a third table** (a junction/bridge) whose rows pair the two keys. This is also where relationship attributes (like `hours`) live, because they belong to the *pairing*, not to either entity.

**5. Participation decides NULL vs NOT NULL.**
- **Total** participation = the entity *must* be in the relationship → the FK is `NOT NULL`.
- **Partial** participation = optional → the FK *may* be NULL.

**6. Weak entities borrow their identity.**
A weak entity can't be identified on its own, so its PK = **its own partial key + the owner's primary key**, and the owner's PK is added as a FK (usually with `ON DELETE CASCADE`).

**In short:** count the relationship (1:1 / 1:N / M:N) to decide FK placement or a new table; check participation to decide NULL/NOT NULL; flatten composites; break out multivalued attributes and M:N relationships into their own tables. The 7 steps below are just these principles applied construct-by-construct.

---

### The Running Use Case

We map a small **Company** schema that touches every rule:

- `EMPLOYEE` (strong entity): ssn, name, salary, birthdate
- `DEPARTMENT` (strong entity): dnumber, dname
- `PROJECT` (strong entity): pnumber, pname
- `DEPENDENT` (weak entity of EMPLOYEE): name, relationship
- Relationships:
  - `WORKS_FOR` — EMPLOYEE **N:1** DEPARTMENT, employee total participation
  - `MANAGES` — EMPLOYEE **1:1** DEPARTMENT (each dept has one manager)
  - `WORKS_ON` — EMPLOYEE **M:N** PROJECT, with attribute `hours`
  - `DEPENDENTS_OF` — EMPLOYEE **1:N** DEPENDENT (identifying)
- `EMPLOYEE` has a **multivalued** attribute `phone` and a **composite** attribute `address(street, city, zip)`.

---

### Step 1 — Strong (Regular) Entities

For each strong entity, create a table. Include all **simple** attributes. Choose a primary key.

- **Composite attribute** → flatten into its simple parts (store the leaves, not the parent).
- **Multivalued attribute** → do **not** put it here; it gets its own table in Step 6.

```
EMPLOYEE(**ssn**, name, salary, birthdate, street, city, zip)
DEPARTMENT(**dnumber**, dname)
PROJECT(**pnumber**, pname)
```

`address` became `street, city, zip`. `phone` (multivalued) is deferred.

### Step 2 — Weak Entities

For each weak entity, create a table including its attributes **plus the primary key of its owner (identifying) entity as a foreign key**. The PK of the weak entity = its **partial key + the owner's PK** (a composite key).

```
DEPENDENT(**_essn→EMPLOYEE_**, **name**, relationship)
```

Here the PK is `(essn, name)`. `ON DELETE CASCADE` is typical — delete the employee, delete their dependents.

### Step 3 — 1:1 Relationships

Three options; the **foreign-key approach** is usual. Put the FK on the side with **total participation** (so it's never NULL).

- `MANAGES` is 1:1; the department always has a manager (total on DEPARTMENT side), so put the FK in `DEPARTMENT`:

```
DEPARTMENT(**dnumber**, dname, _mgr_ssn→EMPLOYEE_)
```

Add `UNIQUE` on `mgr_ssn` to enforce the 1:1.

### Step 4 — 1:N Relationships

Put the **primary key of the "1" side** as a foreign key in the table on the **"N" side**. Any relationship attributes also go on the N side.

- `WORKS_FOR` is N:1 (many employees, one dept), so add the dept FK to `EMPLOYEE`:

```
EMPLOYEE(**ssn**, name, salary, birthdate, street, city, zip, _dno→DEPARTMENT_)
```

Because employee participation is **total**, `dno` is declared `NOT NULL`. (Partial participation → the FK is allowed to be NULL.)

### Step 5 — M:N Relationships

Create a **new junction (bridge) table**. Its primary key is the **combination of both entities' primary keys**, and it stores any **relationship attributes**.

- `WORKS_ON` (employee M:N project, with `hours`):

```
WORKS_ON(**_essn→EMPLOYEE_**, **_pno→PROJECT_**, hours)
```

PK = `(essn, pno)`. This is the only way to represent M:N in relational tables — you cannot use a single FK column.

### Step 6 — Multivalued Attributes

Create a **separate table** for each multivalued attribute. It contains the attribute plus the owner's PK as a FK; the PK is the **combination of both**.

```
EMP_PHONE(**_essn→EMPLOYEE_**, **phone**)
```

PK = `(essn, phone)`, so one employee can have many phones.

### Step 7 — N-ary Relationships (degree > 2)

For a relationship connecting **three or more** entities, create a table containing the **PK of each participating entity** (as FKs) plus any relationship attributes. The PK is normally the combination of all participating FKs.

```
SUPPLY(**_supplier_id→SUPPLIER_**, **_part_id→PART_**, **_project_id→PROJECT_**, quantity)
```

---

### (Bonus) Mapping Specialization / Generalization (ISA)

When an entity has subclasses (e.g. `EMPLOYEE` → `SECRETARY`, `ENGINEER`), common options:

1. **One table per subclass + superclass table** — each subclass table holds subclass attributes + FK to the superclass PK. Most flexible.
2. **Single table (one big table)** — all attributes in one table with a `type` discriminator column; unused columns are NULL. Fast, but sparse.
3. **Subclass tables only** — superclass attributes copied into each subclass table. Works only for total, disjoint specialization.

---

### Final Mapped Schema (the full use case)

```
EMPLOYEE(**ssn**, name, salary, birthdate, street, city, zip, _dno→DEPARTMENT_ NOT NULL)
DEPARTMENT(**dnumber**, dname, _mgr_ssn→EMPLOYEE_ UNIQUE)
PROJECT(**pnumber**, pname)
DEPENDENT(**_essn→EMPLOYEE_**, **name**, relationship)
WORKS_ON(**_essn→EMPLOYEE_**, **_pno→PROJECT_**, hours)
EMP_PHONE(**_essn→EMPLOYEE_**, **phone**)
```

### Mapping Rules — Cheat Sheet

| ER construct | What to do | Where the FK / PK goes |
|--------------|-----------|------------------------|
| Strong entity | New table | Choose a PK; flatten composite attrs |
| Weak entity | New table + owner's PK | PK = partial key + owner PK |
| 1:1 | FK on one side | Side with **total** participation; add `UNIQUE` |
| 1:N | FK on the **N** side | "1" side PK becomes FK on "N" side |
| M:N | New junction table | PK = both PKs + relationship attrs |
| Multivalued attr | New table | PK = owner PK + the attribute |
| N-ary (≥3) | New table | PK = all participating PKs + attrs |
| Composite attr | No new table | Store the simple sub-parts as columns |

---

## 6. Joins

Mapping splits data across many tables (Section 5), so a **join** recombines them by matching a **foreign key** to a **primary key**. The join condition is usually `ON child.fk = parent.pk`.

### Sample Data

`EMPLOYEE`

| ssn | name | dno |
|-----|------|-----|
| 1 | Sara | 10 |
| 2 | Omar | 20 |
| 3 | Lina | NULL |

`DEPARTMENT`

| dnumber | dname |
|---------|-------|
| 10 | Sales |
| 20 | IT |
| 30 | HR |

Note: Lina has no department (`dno = NULL`); HR (30) has no employees. These edge rows reveal how each join behaves.

### Diagram — Join Types

![Join types](diagrams/diagram_joins.svg)

### INNER JOIN — only matching rows

Returns rows that have a match on **both** sides.

```sql
SELECT e.name, d.dname
FROM EMPLOYEE e
INNER JOIN DEPARTMENT d ON e.dno = d.dnumber;
```

| name | dname |
|------|-------|
| Sara | Sales |
| Omar | IT |

Lina (no dept) and HR (no employees) are **excluded**.

### LEFT JOIN — all left rows + matches

Keeps **every** row of the left table; fills `NULL` where the right has no match.

```sql
SELECT e.name, d.dname
FROM EMPLOYEE e
LEFT JOIN DEPARTMENT d ON e.dno = d.dnumber;
```

| name | dname |
|------|-------|
| Sara | Sales |
| Omar | IT |
| Lina | NULL |

Lina is kept even though she has no department.

### RIGHT JOIN — all right rows + matches

Mirror of LEFT: keeps every row of the right table.

```sql
SELECT e.name, d.dname
FROM EMPLOYEE e
RIGHT JOIN DEPARTMENT d ON e.dno = d.dnumber;
```

| name | dname |
|------|-------|
| Sara | Sales |
| Omar | IT |
| NULL | HR |

HR is kept even though no employee works there.

### FULL OUTER JOIN — everything

All rows from both tables; `NULL` filled on whichever side lacks a match.

```sql
SELECT e.name, d.dname
FROM EMPLOYEE e
FULL OUTER JOIN DEPARTMENT d ON e.dno = d.dnumber;
```

| name | dname |
|------|-------|
| Sara | Sales |
| Omar | IT |
| Lina | NULL |
| NULL | HR |

### CROSS JOIN — Cartesian product

Every row of A paired with every row of B (no `ON` condition). 3 employees × 3 departments = **9 rows**. Rarely used directly.

```sql
SELECT e.name, d.dname
FROM EMPLOYEE e
CROSS JOIN DEPARTMENT d;
```

### SELF JOIN — a table joined to itself

Used for hierarchies (e.g. employee → manager). Use aliases to treat one table as two.

```sql
SELECT e.name AS employee, m.name AS manager
FROM EMPLOYEE e
JOIN EMPLOYEE m ON e.manager_ssn = m.ssn;
```

### Joins Cheat Sheet

| Join | Keeps | Use when |
|------|-------|----------|
| **INNER** | Only matched rows | You want only related records |
| **LEFT** | All left + matches | Keep all of A, even unmatched |
| **RIGHT** | All right + matches | Keep all of B, even unmatched |
| **FULL OUTER** | All rows, both sides | Keep everything; see all gaps |
| **CROSS** | Every combination | Generate all pairings (Cartesian) |
| **SELF** | Table joined to itself | Hierarchies / comparing rows |

> **Tip:** to find *unmatched* rows only (e.g. employees with no department), use a LEFT JOIN with `WHERE d.dnumber IS NULL`.

---

## 7. Subqueries (Deep Dive)

A **subquery** is a `SELECT` nested inside another query. The inner query feeds a value, a list, or a virtual table to the outer query. It's the alternative to (and sometimes the complement of) a join, and it's how you ask questions that depend on the *result* of another question.

> All examples reuse the `EMPLOYEE(ssn, name, dno, salary)` and `DEPARTMENT(dnumber, dname)` tables from Section 6.

### Where a subquery can appear

- In `WHERE` / `HAVING` — to filter against a computed value or list.
- In `FROM` — as a *derived table* (a temporary result set you query further).
- In `SELECT` — as a *scalar subquery* returning one value per row.

### 1. Scalar subquery — returns exactly one value

Used where a single value is expected. Here we compare each salary to the company average.

```sql
SELECT name, salary
FROM EMPLOYEE
WHERE salary > (SELECT AVG(salary) FROM EMPLOYEE);
```

The inner query returns one number; the outer query filters against it. If a scalar subquery returns more than one row, the database throws an error.

### 2. Multi-row subquery — `IN` / `NOT IN`

Returns a **list**; the outer query tests membership.

```sql
-- Employees who work in a department located in 'Cairo'
SELECT name
FROM EMPLOYEE
WHERE dno IN (SELECT dnumber FROM DEPARTMENT WHERE city = 'Cairo');
```

> **Trap:** `NOT IN` with a list that contains `NULL` returns *no rows* — always filter `NULL`s out or use `NOT EXISTS`.

### 3. Correlated subquery — runs once per outer row

The inner query **references a column from the outer query**, so it can't run alone — it re-evaluates for each outer row. Powerful but slower.

```sql
-- Employees who earn more than the average in THEIR OWN department
SELECT e.name, e.salary
FROM EMPLOYEE e
WHERE e.salary > (SELECT AVG(s.salary)
                  FROM EMPLOYEE s
                  WHERE s.dno = e.dno);   -- e.dno links inner to outer
```

The `e.dno` reference makes it correlated: the inner average is recomputed per employee, against that employee's department.

### 4. `EXISTS` / `NOT EXISTS` — test for presence

Returns true/false rather than values. Often the most efficient way to ask "does a related row exist?"

```sql
-- Departments that HAVE at least one employee
SELECT d.dname
FROM DEPARTMENT d
WHERE EXISTS (SELECT 1 FROM EMPLOYEE e WHERE e.dno = d.dnumber);

-- Departments with NO employees
SELECT d.dname
FROM DEPARTMENT d
WHERE NOT EXISTS (SELECT 1 FROM EMPLOYEE e WHERE e.dno = d.dnumber);
```

### 5. Derived table — subquery in `FROM`

Treat a subquery's result as a temporary table you can join or filter.

```sql
-- Average salary per department, then keep only the high-paying ones
SELECT dept_avg.dno, dept_avg.avg_sal
FROM (SELECT dno, AVG(salary) AS avg_sal
      FROM EMPLOYEE
      GROUP BY dno) AS dept_avg
WHERE dept_avg.avg_sal > 5000;
```

### Subquery vs JOIN — which to use

| Use a **subquery** when | Use a **join** when |
|-------------------------|---------------------|
| You need an aggregate to compare against (avg, max) | You need columns from both tables in the output |
| Testing existence/membership (`EXISTS`, `IN`) | Combining rows for display |
| The logic reads more clearly as "a question inside a question" | Performance matters on large sets (joins often optimize better) |

> **Rule of thumb:** if you only need rows from one table but the *condition* depends on another, a subquery is natural. If you need data *from* multiple tables in the result, use a join. Many subqueries with `IN`/`EXISTS` can be rewritten as joins, and the optimizer often treats them similarly.

### Subqueries Cheat Sheet

| Type | Returns | Typical operator |
|------|---------|------------------|
| **Scalar** | One value | `=`, `>`, `<` |
| **Multi-row** | A list | `IN`, `ANY`, `ALL` |
| **Correlated** | Re-runs per outer row | references outer column |
| **EXISTS** | Boolean | `EXISTS`, `NOT EXISTS` |
| **Derived table** | A virtual table | used in `FROM` |

### Data-modifying CTEs — `INSERT ... RETURNING` (PostgreSQL)

A common real-world need: **insert a parent row, grab its auto-generated id, and use that id to insert child rows** — all in one safe statement. PostgreSQL lets a `WITH` clause contain a *data-modifying* statement (`INSERT`/`UPDATE`/`DELETE`) with `RETURNING`, and a later part of the same statement can read its output.

```sql
WITH new_order AS (
    INSERT INTO orders (customer_id)
    VALUES (6)
    RETURNING id
)
INSERT INTO order_item (order_id, product_id, unit_price, quantity)
SELECT id, 4, 100, 2
FROM new_order;
```

**Line-by-line:**

- **`WITH new_order AS ( ... )`** — defines a named, temporary result set (a CTE) called `new_order`. Here the CTE's body is itself an `INSERT`, not a `SELECT`. This is the *only* place a data-modifying statement is allowed to be nested — inside a `WITH`.
- **`INSERT INTO orders (customer_id) VALUES (6)`** — creates the parent order for customer 6. The `id` column is `SERIAL`/identity, so the database generates it automatically.
- **`RETURNING id`** — after inserting, hand back the **newly generated `id`** of that row. Without `RETURNING` there'd be no way to capture the auto id. The CTE `new_order` now holds one row: that id.
- **`INSERT INTO order_item (...) SELECT id, 4, 100, 2 FROM new_order`** — the second insert reads the id straight from the CTE and uses it as the `order_id`, pairing it with literal `product_id = 4`, `unit_price = 100`, `quantity = 2`. Using `SELECT ... FROM new_order` (not `VALUES`) is what lets you pull the captured id in.

**Why do it this way (and not a subquery):**

- It's **atomic** — both inserts run as one statement, so they succeed or fail together. You can never end up with an order that has no items, or items pointing at a half-made order.
- It's **concurrency-safe** — you use the exact id returned from *your* insert, not a guess like `MAX(id)` or `lastval()`, which can grab another session's row under load.
- A plain subquery **can't** do this: `VALUES ((INSERT ... RETURNING id), ...)` is a syntax error, because an `INSERT` may only appear inside a `WITH`, never as a value expression.

**Inserting several items for the one new order** — cross-join the returned id with a list of items:

```sql
WITH new_order AS (
    INSERT INTO orders (customer_id) VALUES (6)
    RETURNING id
)
INSERT INTO order_item (order_id, product_id, unit_price, quantity)
SELECT new_order.id, v.product_id, v.unit_price, v.quantity
FROM new_order,
     (VALUES (4, 100, 2),
             (7, 50, 1)) AS v(product_id, unit_price, quantity);
```

> **Rule of thumb:** whenever you need the auto-generated key of a row you just inserted in order to insert related rows, reach for a **data-modifying CTE with `RETURNING`** — not `lastval()` and not a `MAX(id)` subquery.

---

## 8. Aggregate Functions (Deep Dive)

An **aggregate function** collapses **many rows into a single summary value**. Instead of returning individual rows, it computes one number across a set of rows. This is how you answer "how many?", "what's the total?", "what's the average?".

> Examples use `EMPLOYEE(ssn, name, dno, salary)` from earlier sections.

### The five core aggregates

| Function | Returns | Real-world question |
|----------|---------|---------------------|
| `COUNT()` | Number of rows | "How many employees do we have?" |
| `SUM()` | Total of a numeric column | "What's our total payroll?" |
| `AVG()` | Average value | "What's the average salary?" |
| `MIN()` | Smallest value | "What's the lowest salary?" |
| `MAX()` | Largest value | "Who earns the most?" |

```sql
SELECT COUNT(*)      AS headcount,
       SUM(salary)   AS total_payroll,
       AVG(salary)   AS avg_salary,
       MIN(salary)   AS lowest,
       MAX(salary)   AS highest
FROM EMPLOYEE;
```

### Three things that trip people up

**1. `NULL` is ignored by aggregates (except `COUNT(*)`).**
- `COUNT(*)` counts every row, including those with NULLs.
- `COUNT(dno)` counts only rows where `dno` is **not** NULL.
- `AVG(salary)` averages only non-NULL salaries — it does **not** treat NULL as zero.

```sql
SELECT COUNT(*)   AS all_rows,      -- counts Lina too
       COUNT(dno) AS with_dept      -- excludes Lina (dno = NULL)
FROM EMPLOYEE;
```

**2. `COUNT(DISTINCT ...)` removes duplicates.**

```sql
-- How many DIFFERENT departments actually have employees?
SELECT COUNT(DISTINCT dno) AS active_depts FROM EMPLOYEE;
```

**3. You can't mix an aggregate with a plain column** unless that column is in `GROUP BY` (see next section). `SELECT name, AVG(salary)` without grouping is an error.

---

## 9. Grouping — `GROUP BY` & `HAVING` (Deep Dive)

`GROUP BY` splits rows into **buckets** that share a value, then applies an aggregate **per bucket** instead of over the whole table. This turns "average salary" into "average salary *per department*".

### Basic grouping

```sql
-- Average salary and headcount, per department
SELECT dno,
       COUNT(*)     AS headcount,
       AVG(salary)  AS avg_salary
FROM EMPLOYEE
GROUP BY dno;
```

Every column in the `SELECT` must either be **in the `GROUP BY`** or **wrapped in an aggregate**. That's the golden rule of grouping.

### `WHERE` vs `HAVING` — the key distinction

- **`WHERE`** filters **individual rows** *before* grouping.
- **`HAVING`** filters **groups** *after* the aggregate is computed.

```sql
-- Departments whose AVERAGE salary exceeds 5000,
-- considering only full-time employees
SELECT dno, AVG(salary) AS avg_salary
FROM EMPLOYEE
WHERE status = 'full_time'      -- row filter, runs first
GROUP BY dno
HAVING AVG(salary) > 5000;      -- group filter, runs after
```

> You **cannot** put an aggregate in `WHERE` (`WHERE AVG(salary) > 5000` is invalid) — aggregates don't exist yet at the row-filter stage. Use `HAVING`.

### Logical order of execution

This is *why* the rules above hold. SQL evaluates clauses in this order, not top-to-bottom:

```
FROM  →  WHERE  →  GROUP BY  →  HAVING  →  SELECT  →  ORDER BY
```

So `WHERE` (step 2) can't see aggregates because grouping (step 3) hasn't happened yet, and column aliases from `SELECT` (step 5) aren't visible in `WHERE`.

### Real-world example — sales report

```sql
-- Total revenue per product category, best sellers first,
-- only categories that sold more than $10,000
SELECT category, SUM(amount) AS revenue, COUNT(*) AS orders
FROM SALES
WHERE order_date >= '2026-01-01'
GROUP BY category
HAVING SUM(amount) > 10000
ORDER BY revenue DESC;
```

---

## 10. Constraints (Deep Dive)

A **constraint** is a rule the database enforces on the data itself. It's your **first and most reliable line of defense** for data integrity — the database guarantees it no matter which application, script, or person writes the data. Validation in app code can be bypassed; a constraint cannot.

### The six constraint types

| Constraint | Guarantees | Example |
|-----------|-------------|---------|
| `NOT NULL` | Column must have a value | An order must have a date |
| `UNIQUE` | No duplicate values | No two users share an email |
| `PRIMARY KEY` | Unique **and** not null (row identity) | `ssn` identifies an employee |
| `FOREIGN KEY` | Value must match a PK in another table | An order's `customer_id` must exist |
| `CHECK` | Value must satisfy a condition | `salary > 0`, `age >= 18` |
| `DEFAULT` | Auto-fills a value when none given | `status` defaults to `'active'` |

### A table that uses all of them

```sql
CREATE TABLE EMPLOYEE (
    ssn         INT          PRIMARY KEY,
    email       VARCHAR(255) UNIQUE NOT NULL,
    name        VARCHAR(100) NOT NULL,
    salary      DECIMAL(10,2) CHECK (salary > 0),
    age         INT          CHECK (age >= 18),
    status      VARCHAR(20)  DEFAULT 'active',
    dno         INT,
    FOREIGN KEY (dno) REFERENCES DEPARTMENT(dnumber)
        ON DELETE SET NULL
);
```

### Referential actions (what a FK does when the parent changes)

When you delete or update a referenced row, the FK decides what happens to the children:

- `ON DELETE CASCADE` — delete the children too (delete a customer → delete their orders).
- `ON DELETE SET NULL` — orphan them safely (delete a department → employees keep existing with `dno = NULL`).
- `ON DELETE RESTRICT` / `NO ACTION` — block the delete if children exist (the default; protects data).

#### CASCADE in detail

**`CASCADE`** tells the database to **automatically propagate** a change from a parent row to its child rows, so you never end up with orphaned foreign keys pointing at a row that no longer exists.

- **`ON DELETE CASCADE`** — delete the parent and all matching children are deleted too. *Example:* delete a `CUSTOMER` → all that customer's `ORDERS` are deleted automatically.
- **`ON UPDATE CASCADE`** — if the parent's primary key value changes, the new value is copied into the children's foreign key. *Example:* a department's `dnumber` changes 10 → 99, and every employee with `dno = 10` is updated to 99.

```sql
FOREIGN KEY (customer_id) REFERENCES CUSTOMER(id)
    ON DELETE CASCADE
    ON UPDATE CASCADE;
```

#### Worked example — `ON DELETE CASCADE`

Setup: `ORDERS.customer_id` is a FK to `CUSTOMER(id)` with `ON DELETE CASCADE`.

**Before**

`CUSTOMER`

| id | name |
|----|------|
| 1 | Sara |
| 2 | Omar |

`ORDERS`

| order_id | customer_id | amount |
|----------|-------------|--------|
| 101 | 1 | 1200 |
| 102 | 1 | 25 |
| 103 | 2 | 300 |

Now delete Sara:

```sql
DELETE FROM CUSTOMER WHERE id = 1;
```

**After** — orders 101 and 102 are removed automatically (they belonged to Sara):

`CUSTOMER`

| id | name |
|----|------|
| 2 | Omar |

`ORDERS`

| order_id | customer_id | amount |
|----------|-------------|--------|
| 103 | 2 | 300 |

> Without `CASCADE` (i.e. `RESTRICT`), the `DELETE` would have **failed** with a foreign-key error, because orders 101 and 102 still referenced Sara.

#### Worked example — `ON UPDATE CASCADE`

Change Omar's customer id from 2 to 99:

```sql
UPDATE CUSTOMER SET id = 99 WHERE id = 2;
```

The matching `ORDERS.customer_id` is updated automatically too:

`ORDERS`

| order_id | customer_id | amount |
|----------|-------------|--------|
| 103 | 99 | 300 |

#### Multi-level cascade (the chain)

Cascades follow the whole chain. If `CUSTOMER → ORDERS → ORDER_LINES` are all declared `ON DELETE CASCADE`, then:

```sql
DELETE FROM CUSTOMER WHERE id = 1;
```

deletes Sara → all her orders → and every line item of those orders, in one statement. This is exactly why it's powerful *and* risky.

> **Caution:** `ON DELETE CASCADE` is powerful but dangerous — one delete can silently wipe out long chains of related data (customer → orders → order lines → payments). Use it only where children genuinely can't exist without the parent (e.g. an employee's dependents), and prefer `RESTRICT` where the data is valuable and deletes should be deliberate.

> **Architect's note:** push integrity into constraints, not app code. If a rule must *always* hold, the database is the only place that can guarantee it across every code path.

---

## 11. Database Rules (Deep Dive)

"Rules" is an umbrella for the mechanisms that keep a database **correct and meaningful**. Four layers, from theoretical to practical:

### A. Integrity Rules — the three guarantees

These are the foundational rules every relational database enforces:

- **Entity integrity** — every table has a primary key, and **no part of a PK can be NULL**. (You can't have a row you can't identify.)
- **Referential integrity** — every foreign key value must either match an existing primary key, or be NULL. (No "dangling" references to rows that don't exist.)
- **Domain integrity** — every value must come from the column's allowed domain: correct data type, and satisfying any `CHECK`/`NOT NULL`. (A `salary` column can't hold `"banana"`.)

### B. CHECK / Business Rules — encoding policy in the schema

Business logic expressed declaratively so the database enforces it:

```sql
-- A discount can never exceed the price; ship date can't precede order date
ALTER TABLE SALES
  ADD CONSTRAINT chk_discount CHECK (discount <= price);

ALTER TABLE ORDERS
  ADD CONSTRAINT chk_dates CHECK (ship_date >= order_date);
```

Real-world: "a bank account balance cannot go below its overdraft limit," "a booking's end time must be after its start time." Encode these once, in the schema, and no buggy app can violate them.

### C. Triggers — procedural rules that fire automatically

A **trigger** is code that runs **automatically** in response to `INSERT`/`UPDATE`/`DELETE`. Use it when a rule is too complex for a `CHECK` (it needs other tables, audit logs, or derived values).

```sql
-- Keep an audit log whenever a salary changes
CREATE TRIGGER log_salary_change
AFTER UPDATE OF salary ON EMPLOYEE
FOR EACH ROW
WHEN (OLD.salary <> NEW.salary)
BEGIN
    INSERT INTO SALARY_AUDIT(ssn, old_salary, new_salary, changed_at)
    VALUES (OLD.ssn, OLD.salary, NEW.salary, NOW());
END;
```

Common uses: audit trails, auto-updating `last_modified` timestamps, maintaining denormalized aggregates (e.g. keeping `order_total` in sync), and enforcing rules that span multiple tables.

> **Trade-off:** triggers are powerful but *invisible* — logic hidden in the database can surprise developers debugging the app. Use them for integrity and auditing, not for core business workflows that belong in application code.

### D. Codd's Rules — the theory beneath it all

In 1985 E.F. Codd published **12 rules (numbered 0–12, so 13 total)** defining what makes a DBMS truly *relational*. You won't apply these daily, but they're the "constitution" of relational databases. Highlights:

- **Rule 1 — Information rule:** all data is represented as values in tables, nothing else.
- **Rule 2 — Guaranteed access:** every value is reachable by table + primary key + column.
- **Rule 3 — Systematic NULL treatment:** NULL means "missing/unknown," handled uniformly.
- **Rule 5 — Comprehensive sub-language:** one language (SQL) for definition, manipulation, and control.
- **Rule 12 — Non-subversion:** you can't bypass integrity rules through a low-level interface.

The takeaway: integrity and the table-as-the-only-structure are not optional extras — they're the *definition* of relational.

---

## 12. UNION & Set Operators (Deep Dive)

Where a **join** combines tables **side by side** (adds columns), a `UNION` stacks result sets **on top of each other** (adds rows). They're **set operators**: they treat query results as mathematical sets.

### The rule for all set operators

Both `SELECT` statements must have the **same number of columns**, in the **same order**, with **compatible data types**. Column names come from the first query.

### `UNION` vs `UNION ALL`

- `UNION` — combines and **removes duplicate rows** (does a distinct sort — slower).
- `UNION ALL` — combines and **keeps everything**, including duplicates (faster; use it when you know there are no overlaps).

```sql
-- All people in the company, from two separate tables
SELECT name, email FROM EMPLOYEE
UNION
SELECT name, email FROM CONTRACTOR;     -- duplicates removed

SELECT name, email FROM EMPLOYEE
UNION ALL
SELECT name, email FROM CONTRACTOR;     -- keeps all, faster
```

Real-world: merging current and archived orders into one report; combining results from regional tables (`SALES_US`, `SALES_EU`) into a global view.

### The other two set operators

- **`INTERSECT`** — rows that appear in **both** result sets.
- **`EXCEPT`** (called `MINUS` in Oracle) — rows in the first set but **not** the second.

```sql
-- Customers who are ALSO employees
SELECT email FROM CUSTOMER
INTERSECT
SELECT email FROM EMPLOYEE;

-- Customers who have NEVER placed an order
SELECT customer_id FROM CUSTOMER
EXCEPT
SELECT customer_id FROM ORDERS;
```

### UNION vs JOIN — don't confuse them

| | UNION | JOIN |
|--|-------|------|
| **Direction** | Stacks rows vertically | Combines columns horizontally |
| **Needs** | Same columns/types in each query | A matching key condition (`ON`) |
| **Answers** | "Give me A's rows *and* B's rows" | "Give me A's data *together with* B's" |

> **Tip:** `ORDER BY` goes only **once, at the very end**, after the final query — it sorts the combined result, not each part.

### Set Operators Cheat Sheet

| Operator | Returns |
|----------|---------|
| `UNION` | All rows from both, duplicates removed |
| `UNION ALL` | All rows from both, duplicates kept |
| `INTERSECT` | Only rows in both |
| `EXCEPT` / `MINUS` | Rows in the first but not the second |

---

## 13. Quick Memory Aid

- **Cardinality** = *how many* (1:1, 1:N, M:N)
- **Participation** = *must it / can it* take part (total = must, partial = optional)
- **Double line = total**, single line = partial.
- **Mapping FK placement:** 1:N → FK on the *many* side; 1:1 → FK on the *total* side; M:N → always a new table.
- **Aggregates ignore NULL** (except `COUNT(*)`); `WHERE` filters rows, `HAVING` filters groups.
- **Clause order:** FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY.
- **UNION stacks rows** (needs matching columns); **JOIN adds columns** (needs a key).

A complete relationship description combines both: e.g. "An employee **must** belong to **exactly one** department" = total participation + N:1 cardinality.
