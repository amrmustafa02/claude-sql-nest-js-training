# NestJS Learning Plan — 2-Week Intensive Sprint

**Your profile:** comfortable with TypeScript, solid SQL background, picking up Node concepts as you go.
**Stack:** NestJS + PostgreSQL + Prisma.
**Pace:** intensive — finish in **2 weeks**. Plan ~**2.5–3.5 hrs/day**, ~1–2 lessons/day, 6 days/week (one rest day per week).
**Philosophy:** learn the 20% you'll use 80% of the time. We skip advanced topics (microservices, GraphQL, CQRS, WebSockets) and focus on shipping a real REST API fast.

> **How we'll work:** each numbered lesson is one focused session. When you're ready, ask me — *"explain Lesson 3"* — and I'll create an HTML walkthrough for it (concepts, code, diagrams, and a small exercise). Follow them in order; each builds on the last.

> 📌 **Note:** Each time I create a lesson's HTML walkthrough, I'll add a link to it in the **Lesson Files** index below (and mark it ✅), so this plan stays your single table of contents. Lessons not yet created show *“pending.”*

> 🎨 **Every lesson is always supported with:** clear **diagrams** to visualize the concept, **deep-dive “under-the-hood” explanations**, **runnable code examples**, and a **hands-on exercise** at the end. No lesson is just text — each one shows you *how it works*, not only *what it is*.

## Lesson Files (index)

Links appear here as each walkthrough is created. Open them from the same folder as this file.

| Lesson | Walkthrough file | Status |
|--------|------------------|--------|
| 1 — First App | [nestjs_lesson_01.html](nestjs_lesson_01.html) | ✅ done |
| 2 — Controllers & Routing | [nestjs_lesson_02.html](nestjs_lesson_02.html) | ✅ done |
| 3 — DI & Services ⭐ | — | ⏳ pending |
| 4 — Modules | — | ⏳ pending |
| 5 — DTOs & Validation | — | ⏳ pending |
| 6 — Prisma Setup | — | ⏳ pending |
| 7 — PrismaService & CRUD | — | ⏳ pending |
| 8 — Relations & Querying | — | ⏳ pending |
| 9 — Error Handling | — | ⏳ pending |
| 10 — JWT Auth ⭐ | — | ⏳ pending |
| 11 — Guards & Authorization | — | ⏳ pending |
| 12 — Config & Environment | — | ⏳ pending |
| 13 — Testing | — | ⏳ pending |
| 14 — Docs & Deployment | — | ⏳ pending |

> **The project that ties it together:** you'll build a **Task Manager API** — users register, log in, and manage their own tasks. By day 12 you'll have a complete, authenticated, tested, deployed backend.

---

## 2-Week Schedule at a Glance

| Day | Lessons | Focus |
|-----|---------|-------|
| **Day 1** | 1, 2 | Setup, first app, controllers & routing |
| **Day 2** | 3 ⭐ | Providers, services & dependency injection (keystone — take your time) |
| **Day 3** | 4, 5 | Modules + DTOs & validation |
| **Day 4** | 6 | Prisma setup, first schema & migration |
| **Day 5** | 7 | PrismaService & real CRUD |
| **Day 6** | 8 | Relations & querying (User ↔ Task) |
| **Day 7** | — | **Rest / catch-up & review Week 1** |
| **Day 8** | 9 | Error handling & exception filters |
| **Day 9** | 10 ⭐ | JWT authentication (keystone — the biggest day) |
| **Day 10** | 11 | Guards & authorization |
| **Day 11** | 12, 13 | Config/env + testing essentials |
| **Day 12** | 14 | API docs (Swagger) & deployment — **ship it** |
| **Day 13** | — | Buffer: polish, fix bugs, redo any weak lesson |
| **Day 14** | — | **Capstone:** add one feature on your own (no walkthrough) to prove it stuck |

> **Sprint survival tips:** code every "Build" step (don't just read), keep one rest/buffer day per week so a hard topic doesn't derail you, and don't perfect early lessons — momentum beats polish in a 2-week sprint. The two ⭐ lessons (DI and JWT) are where to spend any extra time.

---

## Module 1 — Foundations (Day 1–2)

### Lesson 1 — What NestJS Is & First App
- Why NestJS exists (structure, scalability, DI) and how it sits on top of Node/Express.
- Installing the Nest CLI; generating and running your first project.
- Tour of the project structure: `main.ts`, `app.module.ts`, controllers, services.
- **Node bits you'll absorb here:** `npm`, `package.json`, running scripts, how the dev server works.
- **Build:** get the starter app running and return "Hello World" from an endpoint.

### Lesson 2 — Controllers & Routing
- Controllers, route decorators (`@Get`, `@Post`, `@Put`, `@Delete`), route params, query params, request body.
- HTTP status codes and returning responses.
- **Build:** a `tasks` controller with placeholder CRUD routes.

### Lesson 3 — Providers, Services & Dependency Injection ⭐
- The single most important NestJS concept: **dependency injection**.
- `@Injectable()` services, how Nest wires them into controllers, why this matters.
- Separation of concerns: controllers handle HTTP, services hold logic.
- **Build:** move task logic into a `TasksService` injected into the controller.

---

## Module 2 — Structure & Data Validation (Day 3)

### Lesson 4 — Modules & Application Architecture
- How modules organize a Nest app; feature modules vs the root module.
- `imports`, `providers`, `exports` — what each does.
- **Build:** wrap tasks into a proper `TasksModule`.

### Lesson 5 — DTOs, Validation & Pipes
- Data Transfer Objects (DTOs) to shape incoming data.
- `class-validator` + `class-transformer` and the global `ValidationPipe`.
- Validating request bodies declaratively (`@IsString`, `@IsNotEmpty`, etc.).
- **Build:** `CreateTaskDto` / `UpdateTaskDto` with validation rules.

---

## Module 3 — Database with Prisma (Day 4–6) — *your SQL shines here*

### Lesson 6 — Prisma Setup & Your First Schema
- What an ORM is and how Prisma works; connecting to PostgreSQL.
- The `schema.prisma` file: models map to **tables**, fields to **columns** — your SQL knowledge maps 1:1.
- Running your first **migration**.
- **Build:** define the `Task` model and migrate it into Postgres.

### Lesson 7 — The Prisma Service & CRUD
- Wrapping Prisma Client in a Nest `PrismaService`.
- Real CRUD: `create`, `findMany`, `findUnique`, `update`, `delete`.
- How Prisma queries map to the SQL you already know.
- **Build:** make the Task API persist to the real database.

### Lesson 8 — Relations & Querying
- Modeling relations in Prisma (`User` ↔ `Task`, a one-to-many — exactly your FK/cardinality knowledge).
- Nested reads, filtering, pagination, ordering.
- **Build:** add a `User` model and relate tasks to their owner.

---

## Module 4 — Authentication & Robustness (Day 8–11)

### Lesson 9 — Error Handling & Exception Filters
- Built-in HTTP exceptions (`NotFoundException`, `BadRequestException`...).
- Consistent error responses; custom exception filters.
- **Build:** return proper 404s/400s across the Task API.

### Lesson 10 — Authentication with JWT ⭐
- Hashing passwords (bcrypt), user registration & login.
- JSON Web Tokens: issuing and verifying them.
- Passport integration in Nest (`@nestjs/passport`, `@nestjs/jwt`).
- **Build:** `/auth/register` and `/auth/login` endpoints.

### Lesson 11 — Guards & Authorization
- Guards and the `AuthGuard`; protecting routes.
- Reading the current user from the request; scoping tasks to their owner.
- **Build:** lock task routes so users only see their own tasks.

### Lesson 12 — Configuration & Environment
- `@nestjs/config`, `.env` files, keeping secrets (DB URL, JWT secret) out of code.
- Config per environment (dev vs prod).
- **Build:** move all secrets/config to environment variables.

---

## Module 5 — Quality & Shipping (Day 11–12)

### Lesson 13 — Testing Essentials
- Unit testing services with Jest (Nest's default).
- Mocking dependencies; a basic e2e test of an endpoint.
- **Build:** tests for `TasksService` and the auth flow.

### Lesson 14 — API Docs & Deployment
- Auto-generating Swagger/OpenAPI docs with `@nestjs/swagger`.
- Build for production; deploy options (Railway/Render/Fly) with a managed Postgres.
- **Build:** publish your documented Task Manager API live.

---

## After this plan (optional next steps)

Once you have working knowledge, natural deep-dives are: caching (Redis), background jobs/queues, file uploads, rate limiting, WebSockets, and microservices — pick based on what your projects need.

## How to get the most out of it

1. **Code every "Build" step** — don't just read; type it out and run it.
2. **One lesson at a time, in order** — ask me to *"explain Lesson N"* and I'll produce the HTML walkthrough.
3. **Lean on your SQL** — when we hit Prisma, you'll recognize tables, keys, relations, and joins immediately.
4. **Pay extra attention to Lessons 3 (DI) and 10 (JWT auth)** — they're the conceptual keystones.
