# Lesson 1 — What NestJS Is & Your First App

*Module 1 · Day 1 · ~1.5–2 hrs · Verified against NestJS v11 (June 2026)*

> **Goal of this lesson:** understand what NestJS is and why it's structured the way it is, install the tooling, scaffold your first project, understand every file the CLI generates, and serve a "Hello World" endpoint.

---

## 1. What is NestJS?

NestJS is a **framework for building server-side (backend) applications in Node.js**, written in and designed for **TypeScript**. You use it to build things like REST APIs, the backend behind a web or mobile app, or any service that handles HTTP requests and talks to a database.

Under the hood it runs on top of **Express** (the most popular Node web library) — but you rarely touch Express directly. Nest wraps it in a clean, organized structure.

### Why not just use Express directly?

Plain Express gives you a blank canvas: no required structure, no built-in way to organize code. That's fine for tiny apps, but as a project grows it becomes a tangle. NestJS gives you:

- **A consistent structure** — every Nest app is organized the same way, so you (and teammates) always know where things go.
- **Dependency injection** — a powerful pattern (Lesson 3) that keeps code modular and testable.
- **TypeScript-first** — full type safety, and heavy use of **decorators** (the `@Something()` syntax you know from TypeScript).
- **Batteries included** — validation, auth, testing, config, and database integration all have first-class support.

> **Mental model:** Express is a pile of building materials. NestJS is the same materials arranged as a house with labeled rooms. You'll move faster because you're never deciding *where* things go — only *what* they do.

### 🔬 Deep dive — what "built on top of Express" actually means

When a request hits your app, here's the real layering:

```
HTTP request
   ↓
Node.js http server        ← raw networking (Node core)
   ↓
Express                    ← parses URL, method, headers, body; matches routes
   ↓
NestJS                     ← organizes Express into modules/controllers, runs DI,
                             guards, pipes, interceptors, then calls your method
   ↓
Your controller method
```

Nest is an **abstraction layer**, not a replacement. It uses Express's routing and middleware engine but adds its own architecture on top. This matters in practice: occasionally you'll see Express concepts leak through (the `@Req()` request object, middleware), and you *can* drop down to raw Express if you ever need to. Nest can even swap Express for **Fastify** (a faster engine) without changing your controllers — because your code talks to Nest's abstraction, not Express directly. That decoupling is the whole point.

### 🔬 Deep dive — why TypeScript decorators are everywhere

A **decorator** (`@Something()`) is a TypeScript feature: a function that *attaches metadata to, or modifies,* a class, method, or parameter. NestJS is built almost entirely on them.

```typescript
@Controller('tasks')   // <- this is a function call that tags the class
export class TasksController {}
```

At startup, Nest **scans your classes, reads the metadata the decorators attached, and uses it to wire everything together** — which class is a controller, what route each method handles, what needs to be injected. So decorators are how you *declare intent* ("this class handles `/tasks`") and Nest does the plumbing. You're already comfortable with TypeScript, so the leap is just: *these specific decorators are instructions to the framework.*

---

## 2. The Core Building Blocks (the big picture)

Almost everything in a Nest app is one of three things. We'll learn each in its own lesson, but here's the map so the structure makes sense from day one:

- **Controller** — receives HTTP requests and returns responses. It defines your *routes* (e.g. `GET /tasks`). Think: the "front desk."
- **Service (Provider)** — holds the actual logic (and later, database calls). Controllers stay thin and delegate to services. Think: the "back office."
- **Module** — a container that groups related controllers and services and wires them together. Every app has at least a root `AppModule`.

![How a request flows through a NestJS app](diagrams/diagram_nest_architecture.svg)

A request flows: **Client → Controller → Service → (Database) → back to Client**, and a **Module** is what binds the controller and service together so Nest knows they exist.

---

## 3. Prerequisites & Installing the Tooling

You need **Node.js** installed (which gives you `npm`). Check in your terminal:

```bash
node -v     # should print something like v20.x or v22.x
npm -v
```

> If Node isn't installed, get the **LTS** version from nodejs.org. (This is the "Node bit" you'll absorb as we go — you don't need to study Node separately.)

Now install the **Nest CLI** — the command-line tool that scaffolds and runs Nest projects:

```bash
npm install -g @nestjs/cli
nest --version     # confirm it installed (should be 11.x)
```

> Don't want a global install? You can run it on demand with `npx @nestjs/cli@latest new my-app` instead.

---

## 4. Create Your First Project

```bash
nest new task-manager
```

The CLI will ask which **package manager** to use — choose **npm** (arrow keys + Enter) unless you prefer yarn/pnpm. It then creates a `task-manager` folder and installs everything.

Run it in development mode (auto-reloads when you save a file):

```bash
cd task-manager
npm run start:dev
```

Open **http://localhost:3000** in your browser — you'll see **"Hello World!"**. That's your Nest app already serving an HTTP response. 🎉

---

## 5. Tour of the Generated Files

The CLI creates a lot, but you only care about a handful inside `src/`. Here's what each does.

### `package.json` — the project's manifest
Lists your **dependencies** and **scripts**. The scripts are how you run things:

```json
"scripts": {
  "start:dev": "nest start --watch",   // dev mode, auto-reload
  "start:prod": "node dist/main",      // production
  "build": "nest build",
  "test": "jest"
}
```

You run any of these with `npm run <name>` (e.g. `npm run start:dev`).

### `src/main.ts` — the entry point
This is where the app **boots up**. Every Nest app starts here:

```typescript
import { NestFactory } from '@nestjs/core';
import { AppModule } from './app.module';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);  // build the app from the root module
  await app.listen(3000);                           // start the HTTP server on port 3000
}
bootstrap();
```

It does two things: create the app from your **root module**, and start listening for requests.

#### 🔬 Deep dive — the bootstrap process, step by step

`NestFactory.create(AppModule)` is doing a lot in that one line. In order:

1. **Reads `AppModule`'s metadata** — sees its `controllers`, `providers`, and `imports`.
2. **Recursively loads imported modules** — builds the full tree of every module in the app.
3. **Creates the DI container and instantiates providers** — Nest creates *one* instance of each service (a **singleton**) and figures out the order based on what depends on what. (This is dependency injection happening — Lesson 3.)
4. **Registers routes** — for every controller, it reads each method's route decorators (`@Get('ping')`) and maps them onto the underlying Express router.
5. Returns the ready `app` object.

Then `await app.listen(3000)` starts the HTTP server. Notice `bootstrap` is `async` and uses `await` — creating the app and binding the port are asynchronous operations (the `async/await` you know from TypeScript, now on the server). Nothing serves requests until `listen` resolves.

> **Takeaway:** by the time a single request arrives, Nest has *already* built the entire object graph and route table at startup. Requests are then fast because everything is pre-wired.

### `src/app.module.ts` — the root module
The container that registers your controllers and services:

```typescript
import { Module } from '@nestjs/common';
import { AppController } from './app.controller';
import { AppService } from './app.service';

@Module({
  imports: [],                 // other modules this one needs
  controllers: [AppController], // controllers in this module
  providers: [AppService],      // services in this module
})
export class AppModule {}
```

The `@Module()` decorator is just metadata telling Nest "here's what belongs together."

#### 🔬 Deep dive — the four properties of `@Module()`

Every module decorator can have four keys, and understanding them now saves confusion later:

- **`controllers`** — the controllers Nest should instantiate and route to *for this module*.
- **`providers`** — the services (and other injectables) available to be injected *within this module*.
- **`imports`** — other modules whose **exported** providers this module needs. (e.g. later, `TasksModule` will `import` a `PrismaModule` to use the database.)
- **`exports`** — which of *this* module's providers are made available to modules that import it. A provider is **private to its module** unless you export it.

This scoping is deliberate: it keeps features isolated. A service isn't globally available just because it exists — it must be provided in a module, and shared across modules only via explicit `exports`/`imports`. That's what keeps large Nest apps from turning into spaghetti.

### `src/app.controller.ts` — a controller (the routes)

```typescript
import { Controller, Get } from '@nestjs/common';
import { AppService } from './app.service';

@Controller()                       // marks this class as a controller
export class AppController {
  constructor(private readonly appService: AppService) {}  // service injected here (Lesson 3!)

  @Get()                            // handles GET requests to '/'
  getHello(): string {
    return this.appService.getHello();   // delegate to the service
  }
}
```

Notice the controller doesn't contain the logic — it **calls the service**. That separation is core to Nest.

#### 🔬 Deep dive — the constructor line is dependency injection

Look closely at this:

```typescript
constructor(private readonly appService: AppService) {}
```

You never write `new AppService()` anywhere. Yet `this.appService` works. **How?** This one line does three things at once:

1. **Declares a dependency** — "I need an `AppService`." Nest reads the *type* (`AppService`) from the constructor's metadata.
2. **Nest provides it** — at startup, Nest's DI container already created the single `AppService` instance and **passes it in** automatically when it constructs the controller.
3. **`private readonly` creates the field** — a TypeScript shorthand that declares and assigns `this.appService` in one go (no separate property declaration needed).

Why this matters: the controller doesn't know *how* `AppService` is built or *where* it comes from — it just asks for the type. This makes code **testable** (in a test you can inject a fake service) and **loosely coupled**. This is *the* concept that defines NestJS, and Lesson 3 is dedicated entirely to it. For now, just recognize: **constructor parameter = "please inject this."**

### `src/app.service.ts` — a service (the logic)

```typescript
import { Injectable } from '@nestjs/common';

@Injectable()                       // marks this class as injectable
export class AppService {
  getHello(): string {
    return 'Hello World!';
  }
}
```

### The rest (don't worry about these yet)
- `app.controller.spec.ts` — a test file (Lesson 13).
- `dist/` — compiled output (auto-generated; never edit).
- `node_modules/` — installed packages (auto-managed; never edit).
- `tsconfig.json`, `nest-cli.json`, `eslint`/`prettier` configs — tooling defaults that are fine as-is.

---

## 6. Make Your First Change

Let's prove the loop works. With `npm run start:dev` running, edit `src/app.service.ts`:

```typescript
getHello(): string {
  return 'Hello NestJS! My first backend.';
}
```

Save the file. The server **auto-reloads**, refresh the browser — your new message appears. This save → reload → refresh cycle is how you'll work all sprint.

---

## 7. Your Exercise (do this before Lesson 2)

1. Create the `task-manager` project and get it running (you'll keep using it the whole sprint).
2. Change the hello message to something of your own.
3. **Add a second route.** In `app.controller.ts`, add a method below `getHello`:

   ```typescript
   @Get('ping')
   ping(): string {
     return 'pong';
   }
   ```

   Save, then visit **http://localhost:3000/ping** — you should see `pong`.
4. *Bonus:* make `ping` return an object instead of a string (`return { status: 'ok' };`) and notice Nest automatically sends it as **JSON**.

---

## 7b. 🔬 Deep dive — what happens on a single request

When you visit `http://localhost:3000/ping`, here's the real sequence:

1. **Browser** sends `GET /ping` to your Node server.
2. **Express** (inside Nest) parses the method + path and finds the matching route Nest registered at startup.
3. **Nest's request pipeline** runs in a fixed order (you'll meet each piece in later lessons):
   `Middleware → Guards → Interceptors → Pipes → your Controller method → Interceptors (on the way out) → Exception filters (if anything threw)`.
   In this empty starter app most of those are no-ops, but the pipeline is always there — it's how auth (guards, Lesson 11), validation (pipes, Lesson 5), and error handling (filters, Lesson 9) plug in cleanly.
4. Your **controller method** runs (`ping()`), calling the **service** if needed.
5. Whatever you **return** becomes the response body. Return a string → plain text. Return an object/array → Nest **serializes it to JSON automatically** and sets `Content-Type: application/json`. (That's why the bonus exercise "just works.")
6. Nest sets a status code (200 for `GET`, 201 for `POST` by default) and Express sends the response back.

> **Key insight:** you write *only step 4* — the method. Everything around it (routing, parsing, serialization, the pipeline) is handled for you. The art of NestJS is learning to plug behavior into that pipeline rather than writing it by hand.

---

## 8. Recap

- NestJS is a **structured, TypeScript-first backend framework** built on top of Express.
- The three building blocks are **Controllers** (routes), **Services** (logic), and **Modules** (containers that wire them together).
- The CLI (`nest new`) scaffolds everything; `npm run start:dev` runs it with auto-reload.
- A request flows **Client → Controller → Service → back to Client**.
- You already saw **dependency injection** in action (the service injected into the controller's constructor) — that's the star of **Lesson 2 → Controllers & Routing**, then **Lesson 3 → DI** where it all clicks.

> **Next:** Lesson 2 — Controllers & Routing. Ask me *"explain Lesson 2"* when you're ready.
