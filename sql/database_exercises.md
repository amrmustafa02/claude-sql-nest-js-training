# Database Practice — 10 Use-Case Exercises

A set of 10 real-world scenarios to practice **everything** you've studied: ER design, keys, mapping, normalization, constraints, joins, subqueries, aggregates & grouping, set operators, window functions, CTEs, transactions, triggers, and indexing.

> **How to use this:** for each use case, first **design** (sketch the ERD and write the `CREATE TABLE`s yourself), then **answer the query tasks** in SQL. When done, check your design against the companion file **`database_erds.html`**, which has the ERD diagram and reference SQL schema for every use case.

## Topic Coverage Map

| # | Use Case | Headline topics it drills |
|---|----------|---------------------------|
| 1 | Library | 1:N & M:N, junction table, basic joins, constraints |
| 2 | Online Store | M:N with attributes, aggregates, grouping, subqueries |
| 3 | University | Participation (total/partial), candidate keys, normalization |
| 4 | Hospital | Weak entity, composite key, ternary thinking, cascade |
| 5 | Banking | CHECK constraints, transactions, triggers, running totals |
| 6 | Hotel | Date constraints, overlap checks, LEFT JOIN, availability |
| 7 | Social Media | Self-referencing M:N, recursive CTE, set operators |
| 8 | Company HR | Self-join, 1:1, window functions (RANK), org-chart CTE |
| 9 | Streaming/Movies | M:N cast & ratings, HAVING, top-N per group |
| 10 | Airline | Two FKs to one table, composite PK, UNION, indexing |
| 11 | E-Learning (complex) | Deep hierarchy, many M:N, prerequisites (recursive), progress analytics |
| 12 | Ride-Sharing (complex) | Role modeling, bidirectional ratings, promos, multi-step transactions |

---

## Use Case 1 — Library Management

**Scenario:** A library lends books to members. A member can borrow many books over time; each loan records when a book was borrowed and when it's due. The same book title can be borrowed by many members (across different loans).

**Entities:** `MEMBER`, `BOOK`, `LOAN`.

**Design tasks**
1. Draw the ERD. Identify the cardinality between MEMBER–LOAN and BOOK–LOAN.
2. Why is `LOAN` needed as a separate table to model the M:N between members and books?
3. Choose a primary key for each table and identify all foreign keys.
4. Add a constraint so `due_date` can't be before `loan_date`.

**Query tasks**
5. List every loan with the member's name and the book's title (INNER JOIN).
6. List **all members and their loans, including members who never borrowed** (LEFT JOIN).
7. Count how many books each member has currently borrowed (GROUP BY + COUNT).
8. Find members who have borrowed **more than 3** books (HAVING).
9. Find books that have **never** been loaned (subquery / NOT EXISTS).

---

## Use Case 2 — Online Store

**Scenario:** Customers place orders; each order contains one or more products with a quantity and the price at purchase time. A product appears in many orders.

**Entities:** `CUSTOMER`, `ORDERS`, `ORDER_ITEM`, `PRODUCT`.

**Design tasks**
1. Draw the ERD. Note the M:N between ORDERS and PRODUCT resolved by `ORDER_ITEM`.
2. Why store `unit_price` on `ORDER_ITEM` rather than reading it from `PRODUCT`?
3. Define the primary key of `ORDER_ITEM` (composite).

**Query tasks**
4. Total revenue per order (SUM over order items, GROUP BY order).
5. Top 5 best-selling products by total quantity sold (GROUP BY + ORDER BY + LIMIT).
6. Each customer's lifetime spend, highest first (join + aggregate).
7. Customers who spent **more than the average customer** (subquery in HAVING/WHERE).
8. Products that have **never been ordered** (LEFT JOIN ... IS NULL).
9. Average order value per city (multi-table join + GROUP BY).

---

## Use Case 3 — University Enrollment

**Scenario:** Students belong to a department and enroll in many courses; a course is offered by a department and taken by many students. Every student **must** belong to a department, but a course **may** have zero enrolled students.

**Entities:** `DEPARTMENT`, `STUDENT`, `COURSE`, `ENROLLMENT`.

**Design tasks**
1. Draw the ERD and mark **total vs partial participation** for STUDENT–DEPARTMENT and COURSE–ENROLLMENT.
2. `STUDENT` has columns `(student_id, national_id, email)`. List the candidate keys and pick a primary key; explain super key vs candidate key here.
3. A friend stores enrollments as a comma-separated `courses` column on STUDENT. Which normal form does that violate, and how do you fix it?

**Query tasks**
4. All courses a given student is enrolled in this semester (join).
5. Number of students enrolled per course (GROUP BY); include courses with **zero** students (LEFT JOIN).
6. Average grade per department (multi-join + AVG + GROUP BY).
7. Students enrolled in **every** course offered by their department (advanced — division/`NOT EXISTS`).

---

## Use Case 4 — Hospital Appointments

**Scenario:** Doctors see patients via appointments. Each patient may register dependents (a dependent has no identity outside its patient). An appointment links one doctor and one patient at a time.

**Entities:** `DOCTOR`, `PATIENT`, `APPOINTMENT`, `DEPENDENT` (weak entity).

**Design tasks**
1. Draw the ERD. Mark `DEPENDENT` as a **weak entity** and show its identifying relationship to `PATIENT`.
2. What is the primary key of `DEPENDENT`? (partial key + owner key).
3. Set up `ON DELETE CASCADE` so deleting a patient removes their dependents — and explain why that's appropriate here.

**Query tasks**
4. All appointments for a given doctor on a given day (join + date filter).
5. Patients with **no appointments yet** (NOT EXISTS).
6. Busiest doctor by number of appointments (GROUP BY + ORDER BY + LIMIT).
7. Count of dependents per patient (GROUP BY) including patients with none.

---

## Use Case 5 — Banking

**Scenario:** Customers own accounts; accounts have transactions (deposits/withdrawals). Money transfers must be atomic, balances can't go negative, and salary/balance changes should be auditable.

**Entities:** `CUSTOMER`, `ACCOUNT`, `TXN`.

**Design tasks**
1. Draw the ERD.
2. Add a `CHECK` constraint so `balance >= 0` and `amount <> 0`.
3. Describe a trigger that writes an audit row whenever `balance` changes.

**Query tasks**
4. Write a **transaction** that transfers $100 from account 1 to account 2 (BEGIN/COMMIT/ROLLBACK) — explain what happens on failure.
5. Current balance per customer across all their accounts (join + SUM).
6. **Running balance** of a single account ordered by date (window function `SUM() OVER (ORDER BY ...)`).
7. The single largest transaction per account (window `ROW_NUMBER`/`RANK` or correlated subquery).
8. Accounts whose balance is below the average balance (subquery).

---

## Use Case 6 — Hotel Reservations

**Scenario:** Guests reserve rooms for a date range. Each room is of a room type with a nightly rate. A room can't be double-booked for overlapping dates.

**Entities:** `GUEST`, `ROOM_TYPE`, `ROOM`, `RESERVATION`.

**Design tasks**
1. Draw the ERD.
2. Add a `CHECK` so `check_out > check_in`.
3. Explain (in words/SQL) how you'd detect an **overlapping** booking for the same room.

**Query tasks**
4. All reservations with guest name, room number, and room type (3-table join).
5. Rooms that are **free** for a given date range (LEFT JOIN / NOT EXISTS against reservations).
6. Revenue per room type (rate × nights), highest first (aggregate + date math).
7. Guests with more than one active reservation (GROUP BY + HAVING).

---

## Use Case 7 — Social Media

**Scenario:** Users follow other users (a user follows many, and is followed by many), post content, comment on posts, and like posts.

**Entities:** `USERS`, `FOLLOWS` (self-referencing M:N), `POST`, `COMMENT`, `LIKES` (M:N).

**Design tasks**
1. Draw the ERD. Model `FOLLOWS` as a **self-referencing M:N** on `USERS`.
2. What's the primary key of `FOLLOWS` and of `LIKES`?
3. How would you prevent a user from following themselves? (CHECK constraint).

**Query tasks**
4. All followers of a given user, and separately everyone they follow (self-join twice).
5. **Recursive CTE:** the "follow chain" — everyone reachable from user X within 3 hops.
6. Users who follow X **and also** are followed by X (mutual follows) using `INTERSECT`.
7. Users X follows **but who don't follow back** using `EXCEPT`.
8. Most-liked post per user (GROUP BY + window or subquery).

---

## Use Case 8 — Company HR

**Scenario:** Employees belong to a department and report to a manager (who is also an employee). Each department has exactly one managing employee.

**Entities:** `DEPARTMENT`, `EMPLOYEE` (self-referencing manager; 1:1 manages department).

**Design tasks**
1. Draw the ERD. Show the **self-referencing** `manager_id` on EMPLOYEE and the **1:1** DEPARTMENT.manager.
2. Why might `mgr_id` on DEPARTMENT be nullable (partial participation)?

**Query tasks**
3. Each employee with their manager's name (**self-join**).
4. Employees who earn more than the average **in their own department** (correlated subquery or window `AVG() OVER (PARTITION BY dept)`).
5. **Rank** employees by salary within each department (`RANK() OVER (PARTITION BY dept_id ORDER BY salary DESC)`); return the **top 3 per department**.
6. Each employee's salary vs the previous-ranked salary in their dept (`LAG`).
7. **Recursive CTE:** the full reporting chain under a given manager (org chart).

---

## Use Case 9 — Streaming / Movies

**Scenario:** Movies belong to a genre, feature many actors, and are rated by many users. An actor appears in many movies.

**Entities:** `GENRE`, `MOVIE`, `ACTOR`, `MOVIE_CAST` (M:N), `RATING` (M:N user↔movie).

**Design tasks**
1. Draw the ERD with both M:N relationships resolved by junction tables.
2. Define the composite primary key of `MOVIE_CAST` and `RATING`.

**Query tasks**
3. Average rating per movie, only movies with **≥ 10 ratings** (GROUP BY + HAVING).
4. Top-rated movie **per genre** (window `RANK` per partition, or correlated subquery).
5. Actors who have appeared in **more than 5** movies (join + GROUP BY + HAVING).
6. Movies an actor and a given co-actor **both** appear in (self-join on MOVIE_CAST / INTERSECT).
7. Highest-rated genre overall (multi-join + aggregate).

---

## Use Case 10 — Airline Bookings

**Scenario:** Flights go from an origin airport to a destination airport (both reference the same airport table). Passengers book seats on flights.

**Entities:** `AIRPORT`, `FLIGHT` (two FKs to AIRPORT), `PASSENGER`, `BOOKING` (M:N).

**Design tasks**
1. Draw the ERD. Show **two foreign keys** (`origin`, `destination`) from FLIGHT to the same `AIRPORT` table.
2. Define the composite primary key of `BOOKING`.
3. Which columns would you **index** to speed up "find all flights from Cairo," and why?

**Query tasks**
4. All flights with origin and destination **city names** (join AIRPORT **twice** with aliases).
5. Passengers on a given flight (join).
6. All airports that are used as an origin **or** a destination, no duplicates (`UNION`).
7. Number of bookings per flight, busiest first (GROUP BY + ORDER BY).
8. Flights that are **fully booked** vs have free seats (aggregate vs capacity — subquery).

---

## Use Case 11 — E-Learning Platform (Complex)

**Scenario:** Instructors create courses. A course is split into **modules**, and each module into **lessons** (a 3-level content hierarchy). Students enroll in courses (paying for them), track their **progress**, leave **reviews**, and earn certificates. A course can have **prerequisite** courses (a course requires others first). This one combines almost everything.

**Entities:** `INSTRUCTOR`, `COURSE`, `MODULE`, `LESSON`, `STUDENT`, `ENROLLMENT`, `PAYMENT`, `REVIEW`, `COURSE_PREREQ` (self-referencing M:N on COURSE).

**Design tasks**
1. Draw the ERD. Identify the **3-level hierarchy** COURSE → MODULE → LESSON and the cascade behavior you'd choose for each level.
2. `ENROLLMENT`, `REVIEW`, and `PAYMENT` all link STUDENT and COURSE. Why are they **separate tables** rather than one? (Think: different facts, different lifecycles — and normalization.)
3. Model `COURSE_PREREQ` as a self-referencing M:N. What's its primary key, and what `CHECK` stops a course being its own prerequisite?
4. Is this schema in 3NF? Justify briefly for `ENROLLMENT`.

**Query tasks**
5. Full course outline: every lesson under a course, ordered by module position then lesson (multi-level join + ORDER BY).
6. Each student's **completion %** per enrolled course (aggregate completed vs total lessons; CASE + GROUP BY).
7. Top 3 highest-grossing courses by total payments (join + SUM + ORDER BY + LIMIT).
8. Average review rating per instructor, only instructors with **≥ 20 reviews** (multi-join + HAVING).
9. **Recursive CTE:** for a given course, list the *full prerequisite chain* (prereqs of prereqs).
10. **Window function:** rank courses by revenue **within each instructor** (`RANK() OVER (PARTITION BY instructor_id ORDER BY revenue DESC)`).
11. Students enrolled in a course but who have **made no payment** (anti-join / NOT EXISTS) — i.e. free/comp access.
12. Month-over-month enrollment growth (GROUP BY month + `LAG`).

---

## Use Case 12 — Ride-Sharing Platform (Complex)

**Scenario:** Users sign up; some users are also **drivers** (a driver *is* a user). Drivers own vehicles. A **trip** has a rider (user) and a driver, a fare, and a status. Each trip has a payment and **two ratings** — the rider rates the driver and the driver rates the rider (bidirectional, both reference the trip and two users). Promo codes can be applied to trips.

**Entities:** `USERS`, `DRIVER` (1:1 with USERS), `VEHICLE`, `TRIP`, `PAYMENT`, `RATING` (references trip + rater + ratee), `PROMO`, `TRIP_PROMO`.

**Design tasks**
1. Draw the ERD. Model `DRIVER` as a **1:1 specialization** of `USERS` (a driver has extra attributes like `license_no`).
2. `TRIP` has **two foreign keys to people**: `rider_id` → USERS and `driver_id` → DRIVER. Explain why ratings need **rater_id and ratee_id** both pointing at USERS.
3. What's the primary key of `RATING` and of `TRIP_PROMO`?
4. Add `CHECK`s: `fare >= 0`, `score BETWEEN 1 AND 5`, and a rule that a rater can't rate themselves.

**Query tasks**
5. A driver's average rating (only ratings where they were the **ratee**), and separately a rider's average (join RATING with role logic).
6. Each driver's total earnings and trip count, highest earners first (join + SUM + COUNT + GROUP BY).
7. **Transaction:** completing a trip should, atomically, set the trip to `completed`, insert a `PAYMENT`, and apply any promo discount — describe the BEGIN/COMMIT/ROLLBACK steps and what must roll back together.
8. Busiest hour of day by trip count (date-part extraction + GROUP BY).
9. Riders who used a promo code **and** rated their driver 5 (INTERSECT or join of two conditions).
10. **Window function:** each driver's trips with a **running total** of earnings ordered by date (`SUM(fare) OVER (PARTITION BY driver_id ORDER BY trip_date)`).
11. Drivers with **no trips** in the last 30 days (anti-join / NOT EXISTS) — churn candidates.
12. Top-rated driver **per city** (join + window `RANK` per partition).

---

## Suggested Order & Tips

Work them roughly in number order — they ramp from basic joins (1–2) to participation/normalization (3–4), constraints/transactions (5–6), the advanced query features (7–10: recursion, window functions, set operators), and finally the two **complex capstones (11–12)** that combine many entities and every technique at once. Don't attempt 11–12 until the earlier ones feel comfortable.

For each: **(1)** design the schema from scratch, **(2)** write the SQL queries, **(3)** compare with `database_erds.html`. Try to write each query before peeking — struggling a little is where the learning sticks.
