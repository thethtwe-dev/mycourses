# Controllers & Routing

A **controller** receives HTTP requests and returns responses. In this lesson you'll build a small **Tasks API** with all five common methods: `GET`, `POST`, `PATCH`, `PUT` and `DELETE`.

## Routes

`@Controller('tasks')` sets a **path prefix** for the class. Each method decorator adds the rest of the path:

```ts
import { Controller, Delete, Get, Patch, Post } from '@nestjs/common';

@Controller('tasks')
export class TasksController {
  @Get()             // GET    /tasks
  findAll() { return []; }

  @Get('today')      // GET    /tasks/today
  today() { return []; }

  @Post()            // POST   /tasks
  create() { return {}; }

  @Patch(':id')      // PATCH  /tasks/42
  update() { return {}; }

  @Delete(':id')     // DELETE /tasks/42
  remove() {}
}
```

The method name doesn't matter to Nest: only the decorators decide which request reaches which method. Pick names that say what the method does.

Generate a new controller with the CLI instead of typing the boilerplate. It creates the file and its test, and adds the controller to `AppModule`:

<!-- check: skip -->
```bash
nest generate controller tasks      # short form: nest g co tasks
```

## Reading the request

Parameter decorators pull pieces out of the request:

| Decorator | Reads | Example request |
|---|---|---|
| `@Param('id')` | a route parameter | `GET /tasks/42` → `'42'` |
| `@Query('done')` | a query string value | `GET /tasks?done=true` → `'true'` |
| `@Query()` | all query values as an object | `{ done: 'true', page: '2' }` |
| `@Body()` | the parsed JSON body | `{ "title": "Buy rice" }` |
| `@Headers('user-agent')` | a request header | `'curl/8.5.0'` |

```ts
import { Body, Controller, Get, Headers, Param, Post, Query } from '@nestjs/common';

@Controller('demo')
export class DemoController {
  @Get(':id')
  show(@Param('id') id: string, @Query('lang') lang?: string) {
    return { id, lang };
  }

  @Post()
  echo(@Body() body: Record<string, unknown>, @Headers('user-agent') agent: string) {
    return { received: body, agent };
  }
}
```

Route parameters and query values always arrive as **strings**: `/tasks/42` gives you `'42'`, not `42`. To get a number, use a **pipe**. `ParseIntPipe` converts the value, and answers `400 Bad Request` if the value isn't a number:

```ts
import { Controller, Get, Param, ParseIntPipe } from '@nestjs/common';

@Controller('tasks')
export class TasksController {
  @Get(':id')
  findOne(@Param('id', ParseIntPipe) id: number) {
    return { id, type: typeof id };   // { "id": 42, "type": "number" }
  }
}
```

```
$ curl localhost:3000/tasks/abc
{"message":"Validation failed (numeric string is expected)","error":"Bad Request","statusCode":400}
```

You'll learn more about pipes in the [request pipeline lesson](../intermediate/02-request-pipeline).

## Responses and status codes

Whatever a handler returns becomes the response body. Objects and arrays are sent as JSON. The default status code is **200**, except for `POST`, which defaults to **201 Created**.

Change the status code with `@HttpCode()`, and add headers with `@Header()`:

```ts
import { Controller, Delete, Header, HttpCode, HttpStatus, Get, Param } from '@nestjs/common';

@Controller('tasks')
export class TasksController {
  @Delete(':id')
  @HttpCode(HttpStatus.NO_CONTENT)      // 204 — success, no body
  remove(@Param('id') id: string) {}

  @Get('export')
  @Header('Content-Type', 'text/csv')
  export() {
    return 'id,title\n1,Buy rice\n';
  }
}
```

Handlers can be `async` and return a `Promise`. Nest waits for it before sending the response:

```ts
import { Controller, Get } from '@nestjs/common';

@Controller('slow')
export class SlowController {
  @Get()
  async wait() {
    await new Promise((resolve) => setTimeout(resolve, 100));
    return { waited: '100ms' };
  }
}
```

## Errors

To send an error response, **throw** one of Nest's HTTP exceptions. Nest catches it and builds the JSON for you:

```ts
import { Controller, Get, NotFoundException, Param } from '@nestjs/common';

@Controller('tasks')
export class TasksController {
  @Get(':id')
  findOne(@Param('id') id: string) {
    throw new NotFoundException(`Task ${id} not found`);
  }
}
```

```json
{ "message": "Task 7 not found", "error": "Not Found", "statusCode": 404 }
```

| Exception | Status |
|---|---|
| `BadRequestException` | 400 |
| `UnauthorizedException` | 401 |
| `ForbiddenException` | 403 |
| `NotFoundException` | 404 |
| `ConflictException` | 409 |
| `UnprocessableEntityException` | 422 |
| `InternalServerErrorException` | 500 |

Any other error that escapes your code becomes a `500 Internal Server Error`, and its details are only written to the server log, never sent to the client.

## Route order

Routes are matched **in the order they are declared**. A fixed path like `today` must come **before** `:id`, otherwise `:id` grabs it first:

<!-- check: skip -->
```ts
@Get(':id')    // ❌ GET /tasks/today matches here, with id = 'today'
findOne() {}

@Get('today')  // never reached
today() {}
```

## The Tasks API

Time to put it together. For now the tasks live in an array inside the controller; in the next lesson you'll move them into a service.

<!-- check: file=src/tasks.controller.ts -->
```ts
import {
  Body, Controller, Delete, Get, HttpCode, HttpStatus,
  NotFoundException, Param, ParseIntPipe, Patch, Post, Put, Query,
} from '@nestjs/common';

export interface Task {
  id: number;
  title: string;
  done: boolean;
}

@Controller('tasks')
export class TasksController {
  private tasks: Task[] = [
    { id: 1, title: 'Learn TypeScript', done: true },
    { id: 2, title: 'Learn NestJS', done: false },
  ];
  private nextId = 3;

  @Get()
  findAll(@Query('done') done?: string): Task[] {
    if (done === undefined) return this.tasks;
    return this.tasks.filter((t) => t.done === (done === 'true'));
  }

  @Get(':id')
  findOne(@Param('id', ParseIntPipe) id: number): Task {
    const task = this.tasks.find((t) => t.id === id);
    if (!task) throw new NotFoundException(`Task ${id} not found`);
    return task;
  }

  @Post()
  create(@Body() body: { title: string }): Task {
    const task = { id: this.nextId++, title: body.title, done: false };
    this.tasks.push(task);
    return task;
  }

  @Patch(':id')
  update(@Param('id', ParseIntPipe) id: number, @Body() body: Partial<Omit<Task, 'id'>>): Task {
    const task = this.findOne(id);
    Object.assign(task, body);
    return task;
  }

  @Put(':id')
  replace(@Param('id', ParseIntPipe) id: number, @Body() body: Omit<Task, 'id'>): Task {
    const task = this.findOne(id);
    task.title = body.title;
    task.done = body.done;
    return task;
  }

  @Delete(':id')
  @HttpCode(HttpStatus.NO_CONTENT)
  remove(@Param('id', ParseIntPipe) id: number): void {
    this.findOne(id);                                   // throws 404 if missing
    this.tasks = this.tasks.filter((t) => t.id !== id);
  }
}
```

`Partial<...>` and `Omit<...>` are TypeScript helper types: `Omit<Task, 'id'>` is a task without `id`, and `Partial` makes every field optional, which is exactly what a `PATCH` body is.

Register the controller in the module:

<!-- check: file=src/app.module.ts -->
```ts
import { Module } from '@nestjs/common';
import { TasksController } from './tasks.controller.js';

@Module({
  controllers: [TasksController],
})
export class AppModule {}
```

Try it with curl:

<!-- check: skip -->
```bash
curl localhost:3000/tasks
curl localhost:3000/tasks?done=false
curl -X POST localhost:3000/tasks -H 'Content-Type: application/json' -d '{"title":"Write tests"}'
curl -X PATCH localhost:3000/tasks/3 -H 'Content-Type: application/json' -d '{"done":true}'
curl -i -X DELETE localhost:3000/tasks/3      # HTTP/1.1 204 No Content
```

## Testing the API end to end

An **end-to-end (e2e) test** starts the real app in memory and sends real HTTP requests to it with **supertest**. Nothing listens on a port, so the tests are fast and can run in parallel.

<!-- check: file=test/tasks.e2e-spec.ts -->
```ts
import { Test } from '@nestjs/testing';
import { INestApplication } from '@nestjs/common';
import request from 'supertest';
import { App } from 'supertest/types.js';
import { AppModule } from '../src/app.module.js';

describe('Tasks API (e2e)', () => {
  let app: INestApplication<App>;

  beforeEach(async () => {
    const moduleRef = await Test.createTestingModule({ imports: [AppModule] }).compile();
    app = moduleRef.createNestApplication();
    await app.init();
  });

  afterEach(async () => {
    await app.close();
  });

  it('lists and filters tasks', async () => {
    const all = await request(app.getHttpServer()).get('/tasks').expect(200);
    expect(all.body).toHaveLength(2);

    const open = await request(app.getHttpServer()).get('/tasks?done=false').expect(200);
    expect(open.body).toEqual([{ id: 2, title: 'Learn NestJS', done: false }]);
  });

  it('creates, updates and deletes a task', async () => {
    const created = await request(app.getHttpServer())
      .post('/tasks')
      .send({ title: 'Write tests' })
      .expect(201);
    expect(created.body).toEqual({ id: 3, title: 'Write tests', done: false });

    await request(app.getHttpServer())
      .patch('/tasks/3')
      .send({ done: true })
      .expect(200)
      .expect({ id: 3, title: 'Write tests', done: true });

    await request(app.getHttpServer()).delete('/tasks/3').expect(204);
    await request(app.getHttpServer()).get('/tasks/3').expect(404);
  });

  it('rejects an id that is not a number', async () => {
    const res = await request(app.getHttpServer()).get('/tasks/abc').expect(400);
    expect(res.body.message).toBe('Validation failed (numeric string is expected)');
  });
});
```

`beforeEach` builds a fresh app for every test, so each test starts with the same two tasks and tests can't affect each other.

## Exercises

1. Add `GET /tasks/count`, which returns `{ total, done, open }`. Where in the class must it go?
2. Add a `search` query parameter to `GET /tasks`: `GET /tasks?search=nest` returns the tasks whose title contains `nest`, ignoring upper/lower case.
3. `POST /tasks` with an empty title currently creates a task. Throw a `BadRequestException` with the message `title is required` instead.
4. Write an e2e test for exercise 3.

## Solutions

::: details Solution 1
It must come **before** `@Get(':id')`, otherwise `count` is treated as an id (and `ParseIntPipe` answers 400).

```ts
import { Controller, Get } from '@nestjs/common';

@Controller('tasks')
export class TasksController {
  private tasks = [{ id: 1, title: 'Learn TypeScript', done: true }];

  @Get('count')
  count() {
    const done = this.tasks.filter((t) => t.done).length;
    return { total: this.tasks.length, done, open: this.tasks.length - done };
  }
}
```
:::

::: details Solution 2
```ts
import { Controller, Get, Query } from '@nestjs/common';

@Controller('tasks')
export class TasksController {
  private tasks = [{ id: 1, title: 'Learn NestJS', done: false }];

  @Get()
  findAll(@Query('done') done?: string, @Query('search') search?: string) {
    let result = this.tasks;
    if (done !== undefined) result = result.filter((t) => t.done === (done === 'true'));
    if (search) {
      const needle = search.toLowerCase();
      result = result.filter((t) => t.title.toLowerCase().includes(needle));
    }
    return result;
  }
}
```
:::

::: details Solution 3
```ts
import { BadRequestException, Body, Controller, Post } from '@nestjs/common';

@Controller('tasks')
export class TasksController {
  private tasks: { id: number; title: string; done: boolean }[] = [];
  private nextId = 1;

  @Post()
  create(@Body() body: { title?: string }) {
    const title = body.title?.trim();
    if (!title) throw new BadRequestException('title is required');
    const task = { id: this.nextId++, title, done: false };
    this.tasks.push(task);
    return task;
  }
}
```

In the [validation lesson](../intermediate/01-validation) you'll replace hand-written checks like this with declarative rules.
:::

::: details Solution 4
Add this test inside the `describe` block:

```ts
it('rejects an empty title', async () => {
  const res = await request(app.getHttpServer())
    .post('/tasks')
    .send({ title: '   ' })
    .expect(400);
  expect(res.body.message).toBe('title is required');
});
```
:::
