# Introduction & Setup

## What is NestJS?

Node.js lets you run JavaScript on a server. With plain Node.js or **Express**, you decide how to organise everything yourself: where routes go, where database code goes, and how the parts find each other. A small API stays tidy, but a big one often ends up as a tangle of files that import each other.

**NestJS** adds that structure for you. It runs on top of Express (or another HTTP library), so you can still use the whole Node.js ecosystem, and it gives every app the same layout:

| Building block | Job | Example |
|---|---|---|
| **Controller** | receives HTTP requests and returns responses | `GET /tasks` → list of tasks |
| **Provider** (service) | holds the logic and data access | `TasksService.findAll()` |
| **Module** | groups related controllers and providers | `TasksModule` |

Nest connects these pieces with **dependency injection**: a controller says "I need a `TasksService`", and Nest creates it and passes it in. You'll see how in lesson 3.

NestJS is a good choice when:

- the API will grow, or several developers work on it
- you want TypeScript types everywhere, from the request body to the database
- you like batteries included: validation, auth, OpenAPI docs, testing tools, WebSockets and queues all have official packages

For a tiny script or a single endpoint, plain Node.js is fine. Nest shines when there's more than a handful of routes.

## TypeScript in 10 minutes

Nest apps are written in **TypeScript**: JavaScript plus **types**. The TypeScript compiler (`tsc`) checks your types and removes them, so what runs is plain JavaScript.

### Types

```ts
let title: string = 'Buy rice';
let done = false;                 // TypeScript infers the type: boolean
const tags: string[] = ['home', 'food'];

function add(a: number, b: number): number {
  return a + b;
}

add(2, 3);        // 5
```

A wrong type is a compile error, found before the code ever runs:

<!-- check: error -->
```ts
let count: number = 5;
count = 'five';   // error TS2322: Type 'string' is not assignable to type 'number'.
```

### Interfaces and type aliases

Describe the shape of an object:

```ts
interface Task {
  id: number;
  title: string;
  done: boolean;
  dueDate?: string;               // ? means optional
}

type Status = 'todo' | 'doing' | 'done';   // only these three strings are allowed

const task: Task = { id: 1, title: 'Learn NestJS', done: false };
const status: Status = 'doing';
```

### Classes

Nest uses classes for almost everything. `private readonly` in the constructor is a shortcut that creates and sets a property:

```ts
class Counter {
  constructor(private readonly start: number) {}   // creates this.start

  next(step = 1): number {
    return this.start + step;
  }
}

const c = new Counter(10);
console.log(c.next());   // 11
```

### Generics

A **generic** is a type with a parameter, like `Array<string>` or `Promise<number>`:

```ts
function first<T>(items: T[]): T | undefined {
  return items[0];
}

const n = first([3, 1, 2]);          // n is number | undefined
const s = first(['a', 'b']);         // s is string | undefined

async function load(): Promise<string> {
  return 'data';
}
```

### Decorators

A **decorator** is a function that starts with `@` and attaches information to a class, method, property or parameter. Nest reads that information to wire your app together:

```ts
import { Controller, Get } from '@nestjs/common';

@Controller('hello')          // this class handles requests under /hello
export class HelloController {
  @Get()                      // this method handles GET /hello
  sayHello() {
    return 'Hello!';
  }
}
```

You'll write decorators like these all the time, but you rarely need to write your own decorator functions.

### ES modules

Nest 12 projects use **ES modules** (`import`/`export`). One rule surprises everyone at first: **relative imports end in `.js`**, even though the file on disk is `.ts`.

```ts
import { Controller } from '@nestjs/common';             // a package: no extension
import { AppService } from './app.service.js';           // your own file: .js
```

The reason: TypeScript doesn't rewrite import paths, and after compiling, the file that Node.js loads really is `app.service.js`.

## Installing the tools

1. Install **Node.js 24 LTS** from [nodejs.org](https://nodejs.org) (or with a version manager such as `nvm` or `fnm`). It comes with `npm`.
2. Install the Nest CLI:

<!-- check: skip -->
```bash
node --version             # v24.x
npm install -g @nestjs/cli
nest --version             # 12.x
```

3. Create a project:

<!-- check: skip -->
```bash
nest new hello-nest
```

The CLI asks two questions. Choose **npm** as the package manager, and **ESM (ES Modules)** as the module system: ESM projects come with Vitest for testing, which this course uses. Then it installs the packages.

4. Start the app in watch mode, which restarts it whenever you save a file:

<!-- check: skip -->
```bash
cd hello-nest
npm run start:dev
```

Open `http://localhost:3000` in your browser, or use curl:

<!-- check: skip -->
```bash
curl http://localhost:3000
# Hello World!
```

## A tour of the project

```
hello-nest/
├── src/
│   ├── main.ts                    # starts the app
│   ├── app.module.ts              # the root module
│   ├── app.controller.ts          # handles GET /
│   ├── app.service.ts             # the logic behind it
│   └── app.controller.spec.ts     # a unit test
├── test/
│   └── app.e2e-spec.ts            # an end-to-end test
├── package.json                   # "type": "module", scripts, dependencies
├── tsconfig.json                  # TypeScript settings
├── vitest.config.ts               # test settings
└── nest-cli.json                  # CLI settings
```

Let's read the four files in `src/`, starting from where the app begins.

`main.ts` creates the app from the root module and starts listening:

<!-- check: file=src/main.ts -->
```ts
import { NestFactory } from '@nestjs/core';
import { AppModule } from './app.module.js';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  await app.listen(process.env.PORT ?? 3000);
}
await bootstrap();
```

`app.module.ts` lists the module's controllers and providers. `@Module()` is the decorator that turns a plain class into a module:

<!-- check: file=src/app.module.ts -->
```ts
import { Module } from '@nestjs/common';
import { AppController } from './app.controller.js';
import { AppService } from './app.service.js';

@Module({
  imports: [],
  controllers: [AppController],
  providers: [AppService],
})
export class AppModule {}
```

`app.controller.ts` maps `GET /` to a method. The constructor asks for an `AppService`, and Nest passes one in:

<!-- check: file=src/app.controller.ts -->
```ts
import { Controller, Get } from '@nestjs/common';
import { AppService } from './app.service.js';

@Controller()
export class AppController {
  constructor(private readonly appService: AppService) {}

  @Get()
  getHello(): string {
    return this.appService.getHello();
  }
}
```

`app.service.ts` holds the logic. `@Injectable()` tells Nest it can create this class and inject it elsewhere:

<!-- check: file=src/app.service.ts -->
```ts
import { Injectable } from '@nestjs/common';

@Injectable()
export class AppService {
  getHello(): string {
    return 'Hello World!';
  }
}
```

The flow of a request is: **`GET /` → `AppController.getHello()` → `AppService.getHello()` → `"Hello World!"`**.

## Your first test

The project also comes with a unit test. `Test.createTestingModule()` builds a small Nest app just for the test:

<!-- check: file=src/app.controller.spec.ts -->
```ts
import { Test, TestingModule } from '@nestjs/testing';
import { AppController } from './app.controller.js';
import { AppService } from './app.service.js';

describe('AppController', () => {
  let appController: AppController;

  beforeEach(async () => {
    const app: TestingModule = await Test.createTestingModule({
      controllers: [AppController],
      providers: [AppService],
    }).compile();

    appController = app.get(AppController);
  });

  it('returns "Hello World!"', () => {
    expect(appController.getHello()).toBe('Hello World!');
  });
});
```

Run the tests:

<!-- check: skip -->
```bash
npm test             # unit tests (*.spec.ts)
npm run test:e2e     # end-to-end tests (test/*.e2e-spec.ts)
```

`describe`, `it`, `beforeEach` and `expect` come from **Vitest**. They are available everywhere without imports because the project config turns on Vitest's globals.

## Useful npm scripts

| Command | What it does |
|---|---|
| `npm run start:dev` | run the app and restart on every save |
| `npm run build` | compile TypeScript into `dist/` |
| `npm run start:prod` | run the compiled app: `node dist/main` |
| `npm test` | run the unit tests |
| `npm run test:e2e` | run the end-to-end tests |
| `npm run lint` | check the code with oxlint |

## Exercises

1. Change the greeting to `Mingalaba from NestJS!`. Which test fails now, and how do you fix it?
2. Add a method `getStatus()` to `AppService` that returns the object `{ status: 'ok' }`, and a route `GET /status` in `AppController` that returns it. What does the response look like in curl?
3. Write an interface `Book` with `title` (string), `pages` (number) and an optional `author`, then a function `totalPages(books: Book[]): number`.
4. Without running it, explain why `import { AppService } from './app.service';` fails in a Nest 12 ESM project.

## Solutions

::: details Solution 1
Change the string in `app.service.ts`:

```ts
import { Injectable } from '@nestjs/common';

@Injectable()
export class AppService {
  getHello(): string {
    return 'Mingalaba from NestJS!';
  }
}
```

The unit test in `app.controller.spec.ts` fails, because it still expects `'Hello World!'`. Update the expected value in `toBe(...)`. A failing test after a deliberate change is normal: the test documents what the code should do, so it changes too.
:::

::: details Solution 2
```ts
import { Controller, Get, Injectable } from '@nestjs/common';

@Injectable()
export class AppService {
  getHello(): string {
    return 'Hello World!';
  }

  getStatus() {
    return { status: 'ok' };
  }
}

@Controller()
export class AppController {
  constructor(private readonly appService: AppService) {}

  @Get('status')
  getStatus() {
    return this.appService.getStatus();
  }
}
```

When a handler returns an object or an array, Nest turns it into JSON and sets the `Content-Type: application/json` header:

```
$ curl -i http://localhost:3000/status
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8

{"status":"ok"}
```

A returned string is sent as-is, as `text/html`.
:::

::: details Solution 3
```ts
interface Book {
  title: string;
  pages: number;
  author?: string;
}

function totalPages(books: Book[]): number {
  return books.reduce((sum, book) => sum + book.pages, 0);
}

console.log(totalPages([
  { title: 'Clean Code', pages: 464 },
  { title: 'Refactoring', pages: 448, author: 'Martin Fowler' },
]));   // 912
```
:::

::: details Solution 4
In an ES module, Node.js loads the exact path you write and never guesses an extension. After compiling, the file on disk is `app.service.js`, so the import must say `./app.service.js`. TypeScript knows this rule too (`"moduleResolution": "nodenext"`), so it reports the error at compile time: *Relative import paths need explicit file extensions*.
:::
