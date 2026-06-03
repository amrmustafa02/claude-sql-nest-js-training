# ERDs & SQL Schemas — Reference for the 10 Use Cases

The reference solution for the design portion of **`database_exercises.html`**. Each section has the **ERD diagram** and the **SQL `CREATE TABLE` statements** (PostgreSQL syntax) to build that schema.

> **ERD legend:** **PK** = primary key (green), **FK** = foreign key (red). Lines show relationships; `1` / `N` mark cardinality. Junction tables resolve M:N relationships.

---

## 1. Library Management

![Library ERD](diagrams/erd_01_library.svg)

```sql
CREATE TABLE MEMBER (
    member_id  SERIAL PRIMARY KEY,
    name       VARCHAR(100) NOT NULL,
    email      VARCHAR(255) UNIQUE NOT NULL,
    join_date  DATE DEFAULT CURRENT_DATE
);

CREATE TABLE BOOK (
    book_id    SERIAL PRIMARY KEY,
    title      VARCHAR(200) NOT NULL,
    author     VARCHAR(100),
    isbn       VARCHAR(20) UNIQUE
);

CREATE TABLE LOAN (
    loan_id    SERIAL PRIMARY KEY,
    member_id  INT NOT NULL REFERENCES MEMBER(member_id) ON DELETE CASCADE,
    book_id    INT NOT NULL REFERENCES BOOK(book_id),
    loan_date  DATE NOT NULL DEFAULT CURRENT_DATE,
    due_date   DATE NOT NULL,
    CHECK (due_date >= loan_date)
);
```

---

## 2. Online Store

![Online Store ERD](diagrams/erd_02_store.svg)

```sql
CREATE TABLE CUSTOMER (
    customer_id SERIAL PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    email       VARCHAR(255) UNIQUE NOT NULL,
    city        VARCHAR(50)
);

CREATE TABLE PRODUCT (
    product_id  SERIAL PRIMARY KEY,
    name        VARCHAR(150) NOT NULL,
    price       DECIMAL(10,2) NOT NULL CHECK (price >= 0),
    stock       INT NOT NULL DEFAULT 0 CHECK (stock >= 0)
);

CREATE TABLE ORDERS (
    order_id    SERIAL PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES CUSTOMER(customer_id),
    order_date  TIMESTAMP NOT NULL DEFAULT NOW(),
    status      VARCHAR(20) DEFAULT 'pending'
);

CREATE TABLE ORDER_ITEM (
    order_id    INT NOT NULL REFERENCES ORDERS(order_id) ON DELETE CASCADE,
    product_id  INT NOT NULL REFERENCES PRODUCT(product_id),
    quantity    INT NOT NULL CHECK (quantity > 0),
    unit_price  DECIMAL(10,2) NOT NULL,    -- price captured at purchase time
    PRIMARY KEY (order_id, product_id)
);
```

---

## 3. University Enrollment

![University ERD](diagrams/erd_03_university.svg)

```sql
CREATE TABLE DEPARTMENT (
    dept_id    SERIAL PRIMARY KEY,
    dept_name  VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE STUDENT (
    student_id  SERIAL PRIMARY KEY,
    national_id VARCHAR(20) UNIQUE NOT NULL,   -- candidate key
    email       VARCHAR(255) UNIQUE NOT NULL,  -- candidate key
    name        VARCHAR(100) NOT NULL,
    dept_id     INT NOT NULL REFERENCES DEPARTMENT(dept_id)  -- total participation
);

CREATE TABLE COURSE (
    course_id  SERIAL PRIMARY KEY,
    title      VARCHAR(150) NOT NULL,
    credits    INT NOT NULL CHECK (credits BETWEEN 1 AND 6),
    dept_id    INT NOT NULL REFERENCES DEPARTMENT(dept_id)
);

CREATE TABLE ENROLLMENT (
    student_id INT NOT NULL REFERENCES STUDENT(student_id) ON DELETE CASCADE,
    course_id  INT NOT NULL REFERENCES COURSE(course_id),
    semester   VARCHAR(20) NOT NULL,
    grade      VARCHAR(2),
    PRIMARY KEY (student_id, course_id, semester)
);
```

---

## 4. Hospital Appointments

![Hospital ERD](diagrams/erd_04_hospital.svg)

```sql
CREATE TABLE DOCTOR (
    doctor_id  SERIAL PRIMARY KEY,
    name       VARCHAR(100) NOT NULL,
    specialty  VARCHAR(80)
);

CREATE TABLE PATIENT (
    patient_id SERIAL PRIMARY KEY,
    name       VARCHAR(100) NOT NULL,
    birth_date DATE
);

CREATE TABLE APPOINTMENT (
    appt_id    SERIAL PRIMARY KEY,
    doctor_id  INT NOT NULL REFERENCES DOCTOR(doctor_id),
    patient_id INT NOT NULL REFERENCES PATIENT(patient_id),
    appt_time  TIMESTAMP NOT NULL,
    UNIQUE (doctor_id, appt_time)            -- a doctor can't be double-booked
);

-- Weak entity: identified by its owner (patient_id) + partial key (dep_name)
CREATE TABLE DEPENDENT (
    patient_id   INT NOT NULL REFERENCES PATIENT(patient_id) ON DELETE CASCADE,
    dep_name     VARCHAR(100) NOT NULL,
    relationship VARCHAR(40),
    PRIMARY KEY (patient_id, dep_name)
);
```

---

## 5. Banking

![Banking ERD](diagrams/erd_05_banking.svg)

```sql
CREATE TABLE CUSTOMER (
    customer_id SERIAL PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    ssn         VARCHAR(20) UNIQUE NOT NULL
);

CREATE TABLE ACCOUNT (
    account_id  SERIAL PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES CUSTOMER(customer_id),
    balance     DECIMAL(14,2) NOT NULL DEFAULT 0 CHECK (balance >= 0),
    type        VARCHAR(20) DEFAULT 'checking'
);

CREATE TABLE TXN (
    txn_id     SERIAL PRIMARY KEY,
    account_id INT NOT NULL REFERENCES ACCOUNT(account_id) ON DELETE CASCADE,
    amount     DECIMAL(14,2) NOT NULL CHECK (amount <> 0),
    txn_date   TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Atomic transfer (Query task 4)
-- BEGIN;
--   UPDATE ACCOUNT SET balance = balance - 100 WHERE account_id = 1;
--   UPDATE ACCOUNT SET balance = balance + 100 WHERE account_id = 2;
-- COMMIT;   -- ROLLBACK on any failure

-- Audit trigger sketch (Query task 3)
-- CREATE TRIGGER log_balance AFTER UPDATE OF balance ON ACCOUNT
-- FOR EACH ROW WHEN (OLD.balance <> NEW.balance) EXECUTE FUNCTION audit_balance();
```

---

## 6. Hotel Reservations

![Hotel ERD](diagrams/erd_06_hotel.svg)

```sql
CREATE TABLE ROOM_TYPE (
    type_id    SERIAL PRIMARY KEY,
    type_name  VARCHAR(50) NOT NULL,
    rate       DECIMAL(10,2) NOT NULL CHECK (rate >= 0)
);

CREATE TABLE ROOM (
    room_id    SERIAL PRIMARY KEY,
    room_no    VARCHAR(10) NOT NULL UNIQUE,
    type_id    INT NOT NULL REFERENCES ROOM_TYPE(type_id)
);

CREATE TABLE GUEST (
    guest_id   SERIAL PRIMARY KEY,
    name       VARCHAR(100) NOT NULL,
    phone      VARCHAR(30)
);

CREATE TABLE RESERVATION (
    res_id     SERIAL PRIMARY KEY,
    guest_id   INT NOT NULL REFERENCES GUEST(guest_id),
    room_id    INT NOT NULL REFERENCES ROOM(room_id),
    check_in   DATE NOT NULL,
    check_out  DATE NOT NULL,
    CHECK (check_out > check_in)
);
-- Overlap check (Query task 3): two reservations on the same room overlap when
--   r1.check_in < r2.check_out AND r1.check_out > r2.check_in
```

---

## 7. Social Media

![Social Media ERD](diagrams/erd_07_social.svg)

```sql
CREATE TABLE USERS (
    user_id    SERIAL PRIMARY KEY,
    username   VARCHAR(50) UNIQUE NOT NULL,
    email      VARCHAR(255) UNIQUE NOT NULL
);

-- Self-referencing M:N
CREATE TABLE FOLLOWS (
    follower_id INT NOT NULL REFERENCES USERS(user_id) ON DELETE CASCADE,
    followee_id INT NOT NULL REFERENCES USERS(user_id) ON DELETE CASCADE,
    PRIMARY KEY (follower_id, followee_id),
    CHECK (follower_id <> followee_id)        -- can't follow yourself
);

CREATE TABLE POST (
    post_id    SERIAL PRIMARY KEY,
    user_id    INT NOT NULL REFERENCES USERS(user_id) ON DELETE CASCADE,
    content    TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE COMMENT (
    comment_id SERIAL PRIMARY KEY,
    post_id    INT NOT NULL REFERENCES POST(post_id) ON DELETE CASCADE,
    user_id    INT NOT NULL REFERENCES USERS(user_id),
    text       TEXT NOT NULL
);

CREATE TABLE LIKES (
    user_id    INT NOT NULL REFERENCES USERS(user_id) ON DELETE CASCADE,
    post_id    INT NOT NULL REFERENCES POST(post_id) ON DELETE CASCADE,
    PRIMARY KEY (user_id, post_id)            -- one like per user per post
);
```

---

## 8. Company HR

![Company HR ERD](diagrams/erd_08_hr.svg)

```sql
CREATE TABLE DEPARTMENT (
    dept_id    SERIAL PRIMARY KEY,
    dept_name  VARCHAR(100) NOT NULL,
    mgr_id     INT            -- FK added after EMPLOYEE exists (see below); nullable = partial
);

CREATE TABLE EMPLOYEE (
    emp_id     SERIAL PRIMARY KEY,
    name       VARCHAR(100) NOT NULL,
    salary     DECIMAL(12,2) NOT NULL CHECK (salary > 0),
    dept_id    INT REFERENCES DEPARTMENT(dept_id),
    manager_id INT REFERENCES EMPLOYEE(emp_id)   -- self-reference; NULL for the top boss
);

-- Add the 1:1 department-manager FK now that EMPLOYEE exists
ALTER TABLE DEPARTMENT
  ADD CONSTRAINT fk_dept_mgr FOREIGN KEY (mgr_id) REFERENCES EMPLOYEE(emp_id);
```

---

## 9. Streaming / Movies

![Movies ERD](diagrams/erd_09_movies.svg)

```sql
CREATE TABLE GENRE (
    genre_id   SERIAL PRIMARY KEY,
    name       VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE MOVIE (
    movie_id   SERIAL PRIMARY KEY,
    title      VARCHAR(200) NOT NULL,
    year       INT CHECK (year >= 1888),
    genre_id   INT REFERENCES GENRE(genre_id)
);

CREATE TABLE ACTOR (
    actor_id   SERIAL PRIMARY KEY,
    name       VARCHAR(100) NOT NULL
);

CREATE TABLE MOVIE_CAST (
    movie_id   INT NOT NULL REFERENCES MOVIE(movie_id) ON DELETE CASCADE,
    actor_id   INT NOT NULL REFERENCES ACTOR(actor_id),
    role       VARCHAR(100),
    PRIMARY KEY (movie_id, actor_id)
);

CREATE TABLE RATING (
    user_id    INT NOT NULL,                 -- references a USERS table in a full app
    movie_id   INT NOT NULL REFERENCES MOVIE(movie_id) ON DELETE CASCADE,
    score      INT NOT NULL CHECK (score BETWEEN 1 AND 10),
    PRIMARY KEY (user_id, movie_id)
);
```

---

## 10. Airline Bookings

![Airline ERD](diagrams/erd_10_airline.svg)

```sql
CREATE TABLE AIRPORT (
    airport_code CHAR(3) PRIMARY KEY,         -- natural key (e.g. 'CAI')
    name         VARCHAR(120) NOT NULL,
    city         VARCHAR(80) NOT NULL
);

CREATE TABLE FLIGHT (
    flight_id    SERIAL PRIMARY KEY,
    origin       CHAR(3) NOT NULL REFERENCES AIRPORT(airport_code),
    destination  CHAR(3) NOT NULL REFERENCES AIRPORT(airport_code),
    depart_time  TIMESTAMP NOT NULL,
    CHECK (origin <> destination)
);

CREATE TABLE PASSENGER (
    passenger_id SERIAL PRIMARY KEY,
    name         VARCHAR(100) NOT NULL,
    passport     VARCHAR(20) UNIQUE NOT NULL
);

CREATE TABLE BOOKING (
    flight_id    INT NOT NULL REFERENCES FLIGHT(flight_id) ON DELETE CASCADE,
    passenger_id INT NOT NULL REFERENCES PASSENGER(passenger_id),
    seat         VARCHAR(5) NOT NULL,
    price        DECIMAL(10,2) NOT NULL CHECK (price >= 0),
    PRIMARY KEY (flight_id, passenger_id)
);

-- Index to speed up "find all flights from Cairo" (Design task 3)
CREATE INDEX idx_flight_origin ON FLIGHT(origin);
```

---

## 11. E-Learning Platform (Complex)

![E-Learning ERD](diagrams/erd_11_lms.svg)

```sql
CREATE TABLE INSTRUCTOR (
    instructor_id SERIAL PRIMARY KEY,
    name          VARCHAR(100) NOT NULL,
    email         VARCHAR(255) UNIQUE NOT NULL
);

CREATE TABLE STUDENT (
    student_id    SERIAL PRIMARY KEY,
    name          VARCHAR(100) NOT NULL,
    email         VARCHAR(255) UNIQUE NOT NULL
);

CREATE TABLE COURSE (
    course_id     SERIAL PRIMARY KEY,
    instructor_id INT NOT NULL REFERENCES INSTRUCTOR(instructor_id),
    title         VARCHAR(200) NOT NULL,
    price         DECIMAL(10,2) NOT NULL DEFAULT 0 CHECK (price >= 0)
);

-- 3-level content hierarchy: COURSE -> MODULE -> LESSON
CREATE TABLE MODULE (
    module_id     SERIAL PRIMARY KEY,
    course_id     INT NOT NULL REFERENCES COURSE(course_id) ON DELETE CASCADE,
    title         VARCHAR(150) NOT NULL,
    position      INT NOT NULL,
    UNIQUE (course_id, position)
);

CREATE TABLE LESSON (
    lesson_id     SERIAL PRIMARY KEY,
    module_id     INT NOT NULL REFERENCES MODULE(module_id) ON DELETE CASCADE,
    title         VARCHAR(150) NOT NULL,
    video_url     VARCHAR(255)
);

CREATE TABLE ENROLLMENT (
    student_id    INT NOT NULL REFERENCES STUDENT(student_id) ON DELETE CASCADE,
    course_id     INT NOT NULL REFERENCES COURSE(course_id) ON DELETE CASCADE,
    enrolled_at   TIMESTAMP NOT NULL DEFAULT NOW(),
    progress      INT NOT NULL DEFAULT 0 CHECK (progress BETWEEN 0 AND 100),
    PRIMARY KEY (student_id, course_id)
);

CREATE TABLE PAYMENT (
    payment_id    SERIAL PRIMARY KEY,
    student_id    INT NOT NULL REFERENCES STUDENT(student_id),
    course_id     INT NOT NULL REFERENCES COURSE(course_id),
    amount        DECIMAL(10,2) NOT NULL CHECK (amount >= 0),
    paid_at       TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE REVIEW (
    student_id    INT NOT NULL REFERENCES STUDENT(student_id) ON DELETE CASCADE,
    course_id     INT NOT NULL REFERENCES COURSE(course_id) ON DELETE CASCADE,
    rating        INT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment       TEXT,
    PRIMARY KEY (student_id, course_id)        -- one review per student per course
);

-- Self-referencing M:N: a course requires other courses first
CREATE TABLE COURSE_PREREQ (
    course_id     INT NOT NULL REFERENCES COURSE(course_id) ON DELETE CASCADE,
    prereq_id     INT NOT NULL REFERENCES COURSE(course_id),
    PRIMARY KEY (course_id, prereq_id),
    CHECK (course_id <> prereq_id)             -- a course can't require itself
);
```

---

## 12. Ride-Sharing Platform (Complex)

![Ride-Sharing ERD](diagrams/erd_12_rideshare.svg)

```sql
CREATE TABLE USERS (
    user_id     SERIAL PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    email       VARCHAR(255) UNIQUE NOT NULL,
    role        VARCHAR(20) NOT NULL DEFAULT 'rider'   -- 'rider' | 'driver' | 'both'
);

-- 1:1 specialization of USERS
CREATE TABLE DRIVER (
    driver_id   SERIAL PRIMARY KEY,
    user_id     INT NOT NULL UNIQUE REFERENCES USERS(user_id) ON DELETE CASCADE,
    license_no  VARCHAR(40) UNIQUE NOT NULL
);

CREATE TABLE VEHICLE (
    vehicle_id  SERIAL PRIMARY KEY,
    driver_id   INT NOT NULL REFERENCES DRIVER(driver_id) ON DELETE CASCADE,
    plate       VARCHAR(15) UNIQUE NOT NULL,
    model       VARCHAR(80)
);

CREATE TABLE TRIP (
    trip_id     SERIAL PRIMARY KEY,
    rider_id    INT NOT NULL REFERENCES USERS(user_id),    -- the passenger
    driver_id   INT NOT NULL REFERENCES DRIVER(driver_id),
    fare        DECIMAL(10,2) NOT NULL CHECK (fare >= 0),
    status      VARCHAR(20) NOT NULL DEFAULT 'requested',
    trip_date   TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE PAYMENT (
    payment_id  SERIAL PRIMARY KEY,
    trip_id     INT NOT NULL REFERENCES TRIP(trip_id) ON DELETE CASCADE,
    amount      DECIMAL(10,2) NOT NULL CHECK (amount >= 0),
    method      VARCHAR(20) NOT NULL DEFAULT 'card'
);

-- Bidirectional rating: both rater and ratee are USERS
CREATE TABLE RATING (
    trip_id     INT NOT NULL REFERENCES TRIP(trip_id) ON DELETE CASCADE,
    rater_id    INT NOT NULL REFERENCES USERS(user_id),
    ratee_id    INT NOT NULL REFERENCES USERS(user_id),
    score       INT NOT NULL CHECK (score BETWEEN 1 AND 5),
    PRIMARY KEY (trip_id, rater_id),
    CHECK (rater_id <> ratee_id)               -- can't rate yourself
);

CREATE TABLE PROMO (
    promo_id    SERIAL PRIMARY KEY,
    code        VARCHAR(30) UNIQUE NOT NULL,
    discount    DECIMAL(5,2) NOT NULL CHECK (discount >= 0)
);

CREATE TABLE TRIP_PROMO (
    trip_id     INT NOT NULL REFERENCES TRIP(trip_id) ON DELETE CASCADE,
    promo_id    INT NOT NULL REFERENCES PROMO(promo_id),
    PRIMARY KEY (trip_id, promo_id)
);
```

---

## Cross-Reference

| # | Schema | Key teaching points in the SQL |
|---|--------|--------------------------------|
| 1 | Library | M:N via `LOAN`, `CHECK` on dates, cascade |
| 2 | Store | Composite PK on `ORDER_ITEM`, captured `unit_price` |
| 3 | University | Candidate keys, total-participation FK `NOT NULL`, composite enrollment PK |
| 4 | Hospital | Weak-entity composite PK, cascade, `UNIQUE` to prevent double-booking |
| 5 | Banking | `CHECK (balance >= 0)`, transaction & trigger sketches |
| 6 | Hotel | Date `CHECK`, overlap logic |
| 7 | Social | Self-referencing M:N, `CHECK` against self-follow |
| 8 | HR | Self-reference + deferred 1:1 FK via `ALTER TABLE` |
| 9 | Movies | Two junction tables, ranged `CHECK` on score |
| 10 | Airline | Two FKs to one table, natural key, index |
| 11 | E-Learning | 3-level hierarchy, multiple M:N, self-ref prerequisites, progress |
| 12 | Ride-Sharing | 1:1 specialization, bidirectional ratings, promos, multi-FK to USERS |
