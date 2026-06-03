# Lesson 2 — Controllers & Routing

*Module 1 · Day 1 · ~1.5–2 hrs · Verified against NestJS v11 (June 2026)*

> **Goal:** make controllers do real work — define routes for every HTTP method, read data from the URL path, query string, and request body, and control status codes. By the end you'll have a full set of CRUD routes for `tasks` (still in-memory; the real database arrives in Module 3).

---

## 1. What a Controller Is (recap + depth)

A **controller** is a class whose job is to **receive HTTP requests and return responses**. It's the entry point for the outside world. Each *method* in the controller handles one *route* (a combination of an HTTP method + a path).

The controller's only responsibilities are: read the incoming request, call a service to do the work, and return the result. It should stay **thin** — no business logic, no database code. (That lives in services, Lesson 3.)

```typescript
import { Controller, Get } from '@nestjs/common';

@Controller('tasks')          // every route here is prefixed with /tasks
export class TasksController {
  @Get()                      // GET /tasks
  findAll() {
    return 'all tasks';
  }
}
```

> Generate one instantly with the CLI: `nest generate controller tasks` (or short: `nest g co tasks`). It creates the file **and** registers it in the module for you.

---

## 2. How a Route Is Built

A route's full path = **controller prefix + method path**. This two-level system keeps related routes grouped under one prefix.

![How the controller prefix and method path combine into a route](diagrams/diagram_route_anatomy.svg)

```typescript
@Controller('tasks')   // prefix: /tasks
export class TasksController {

  @Get()               // GET    /tasks
  @Post()              // POST   /tasks   (on a different method)
  @Get(':id')          // GET    /tasks/:id
  @Patch(':id')        // PATCH  /tasks/:id
  @Delete(':id')       // DELETE /tasks/:id
}
```

### The HTTP method decorators

| Decorator | HTTP verb | Typical use |
|-----------|-----------|-------------|
| `@Get()` | GET | Read data |
| `@Post()` | POST | Create something |
| `@Put()` | PUT | Replace an entire resource |
| `@Patch()` | PATCH | Update part of a resource |
| `@Delete()` | DELETE | Remove a resource |

> **REST convention:** the *same path* (`/tasks/:id`) means different things depending on the verb — `GET` reads it, `PATCH` updates it, `DELETE` removes it. The verb is half the meaning.

---

## 3. Reading Data From the Request

A request carries data in **three** places, and each has its own decorator to pull it into your method.

![The three sources of request data and their decorators](diagrams/diagram_request_parts.svg)

### Route parameters — `@Param()`
Dynamic segments of the **path**, marked with `:name`.

```typescript
@Get(':id')                              // GET /tasks/42
findOne(@Param('id') id: string) {
  return `task ${id}`;                   // id === '42'
}
```

> Route params are **always strings** — `/tasks/42` gives you `'42'`, not the number `42`. Converting/validating them is a job for **Pipes** (Lesson 5).

### Query string — `@Query()`
Optional key-value pairs after the `?`, used for filtering/sorting/pagination.

```typescript
@Get()                                   // GET /tasks?status=open&sort=asc
findAll(@Query('status') status: string,
        @Query('sort') sort: string) {
  return `tasks where status=${status}, sorted ${sort}`;
}
```

### Request body — `@Body()`
The JSON payload sent with `POST`/`PUT`/`PATCH`.

```typescript
@Post()                                  // POST /tasks  with JSON body
create(@Body() body: { title: string }) {
  return `created: ${body.title}`;
}
```

> Nest automatically parses incoming JSON into a JS object — no manual parsing needed. You can grab one field (`@Body('title')`) or the whole object (`@Body()`).

---

## 4. Returning Responses & Status Codes

Whatever you **return** becomes the response body. Return an object or array and Nest serializes it to **JSON** automatically.

```typescript
@Get()
findAll() {
  return [{ id: 1, title: 'Buy milk' }];   // sent as JSON
}
```

### Default status codes
- `GET`, `PATCH`, `DELETE`, `PUT` → **200 OK**
- `POST` → **201 Created**

Override when needed with `@HttpCode()`:

```typescript
import { HttpCode } from '@nestjs/common';

@Post()
@HttpCode(200)        // force 200 instead of the default 201
create() { ... }
```

> **Architect's note:** prefer returning plain values and letting Nest handle the response. Only reach for the raw response object (`@Res()`) when you truly need low-level control — using it disables Nest's automatic serialization, so avoid it as a beginner.

---

## 5. 🔬 Deep dive — how Nest turns decorators into routes

You write declarative decorators; here's what Nest actually does with them at **startup** (not per request):

1. It finds every class marked `@Controller()` (registered in a module's `controllers` array).
2. It reads the **prefix** from `@Controller('tasks')`.
3. For each method, it reads the **HTTP verb + path** from `@Get(':id')` etc.
4. It combines them (`/tasks/:id`) and **registers that route on the underlying Express router**, pointing it at your method.
5. It records which **parameter decorators** (`@Param`, `@Query`, `@Body`) each method uses, so at request time it knows *what to extract and in what order* to pass into your function.

So by the time the server is listening, there's a complete route table in memory. At request time Nest just: matches the route → extracts the declared params → calls your method → serializes the return value. **You declare; Nest dispatches.**

---

## 6. Putting It Together — full CRUD controller

This is the shape you'll build (logic still inline for now; it moves to a service in Lesson 3):

```typescript
import { Controller, Get, Post, Patch, Delete, Param, Query, Body } from '@nestjs/common';

@Controller('tasks')
export class TasksController {
  @Get()                                          // GET /tasks?status=open
  findAll(@Query('status') status?: string) {
    return `all tasks${status ? ` with status ${status}` : ''}`;
  }

  @Get(':id')                                     // GET /tasks/1
  findOne(@Param('id') id: string) {
    return `task ${id}`;
  }

  @Post()                                         // POST /tasks
  create(@Body() body: { title: string }) {
    return { message: 'created', title: body.title };
  }

  @Patch(':id')                                   // PATCH /tasks/1
  update(@Param('id') id: string, @Body() body: { title?: string }) {
    return { message: `updated ${id}`, changes: body };
  }

  @Delete(':id')                                  // DELETE /tasks/1
  remove(@Param('id') id: string) {
    return { message: `deleted ${id}` };
  }
}
```

---

## 7. Your Exercise (before Lesson 3)

In your `task-manager` project:

1. Generate the controller: `nest g co tasks`.
2. Add all five CRUD routes above.
3. Test them. `GET` routes work in the browser; for `POST`/`PATCH`/`DELETE` use **curl** or a tool like **Postman / Thunder Client (VS Code)**:

   ```bash
   curl -X POST http://localhost:3000/tasks \
     -H "Content-Type: application/json" \
     -d '{"title":"Buy milk"}'
   ```
4. Confirm: `GET /tasks?status=open` echoes the status, `GET /tasks/5` echoes the id, and `POST` returns your title.
5. *Bonus:* add a `@Query('page')` param to `findAll` and return it too — you've just built the start of pagination.

---

## 8. Recap

- A **controller** receives requests and returns responses; keep it thin.
- A route = **controller prefix + method path + HTTP verb** (`@Controller('tasks')` + `@Get(':id')` = `GET /tasks/:id`).
- Read request data with **`@Param()`** (path), **`@Query()`** (query string), **`@Body()`** (JSON body).
- **Return values become JSON automatically**; defaults are 200 (most verbs) / 201 (POST), overridable with `@HttpCode()`.
- Nest builds the entire **route table at startup**, then dispatches each request to the right method.

> **Next:** Lesson 3 — Providers, Services & Dependency Injection ⭐ (the keystone). We'll move all this inline logic into a `TasksService` and make the magic constructor injection finally click. Ask me *"explain Lesson 3"* when ready.
