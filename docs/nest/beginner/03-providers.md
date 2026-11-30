# Providers & Dependency Injection

In the last lesson the controller did everything: it handled HTTP *and* stored the tasks. That works for a demo, but it mixes two jobs. In Nest, a controller should stay thin. It reads the request, calls a **service**, and returns the result. The service holds the logic and the data access.

## Services

A service is a class marked with `@Injectable()`:

```ts
import { Injectable } from '@nestjs/common';

@Injectable()
export class TasksService {
  private tasks = [{ id: 1, title: 'Learn NestJS', done: false }];

  findAll() {
    return this.tasks;
  }
}
```

Generate one with the CLI:

<!-- check: skip -->
```bash
nest g service tasks        # short form: nest g s tasks
```

## Dependency injection

The controller doesn't create the service with `new`. It **asks** for one in its constructor:

```ts
import { Controller, Get } from '@nestjs/common';
import { TasksService } from './tasks.service.js';

@Controller('tasks')
export class TasksController {
  constructor(private readonly tasksService: TasksService) {}

  @Get()
  findAll() {
    return this.tasksService.findAll();
  }
}
```

When the app starts, Nest:

1. sees that `TasksController` needs a `TasksService` (it reads the constructor's parameter types),
2. finds `TasksService` in the module's `providers` list,
3. creates **one** `TasksService` and passes it to the controller.

This is **dependency injection (DI)**, and Nest's DI system is called the **IoC container** (inversion of control: the framework creates objects, not you).

Why bother?

- **Sharing**: by default every provider is a **singleton**. Every class that asks for `TasksService` gets the same instance, so they all see the same tasks.
- **Testing**: in a test you can hand the controller a *fake* service. You'll do exactly that below.
- **Swapping**: you can replace an implementation (say, an in-memory store with a database) by changing one line in a module, without touching the classes that use it.

A provider must be listed in a module's `providers` array, otherwise Nest can't create it:

```
Nest can't resolve dependencies of the TasksController (?).
Please make sure that the argument TasksService at index [0] is available in the AppModule module.
```

The `?` marks the parameter that Nest couldn't resolve. The full message also lists likely fixes.

When you see this error, check the `providers` (and, after the next lesson, the `imports`) of your module.

## Custom providers

Writing `providers: [TasksService]` is short for:

```ts
const provider = { provide: TasksService, useClass: TasksService };
```

`provide` is the **token**: the key that others use to ask for the dependency. The second property says how to create the value. There are four options:

| Option | Gives | Typical use |
|---|---|---|
| `useClass` | a new instance of a class | pick an implementation, e.g. a fake in tests |
| `useValue` | a ready-made value | constants, config objects, mocks |
| `useFactory` | whatever a function returns (may be `async`) | values built from other providers or config |
| `useExisting` | another provider under a second token | aliases |

```ts
import { Module } from '@nestjs/common';

export const APP_NAME = 'APP_NAME';          // a string token

@Module({
  providers: [
    { provide: APP_NAME, useValue: 'Tasks API' },
    {
      provide: 'START_TIME',
      useFactory: () => new Date(),
    },
    {
      provide: 'BANNER',
      useFactory: (name: string) => `Welcome to ${name}!`,
      inject: [APP_NAME],                      // passed to the factory
    },
  ],
})
export class AppModule {}
```

A class token can be injected just by its type, but a string token needs `@Inject()`:

```ts
import { Inject, Injectable } from '@nestjs/common';

@Injectable()
export class BannerService {
  constructor(@Inject('BANNER') private readonly banner: string) {}

  show() {
    return this.banner;
  }
}
```

### Abstract classes as tokens

String tokens are easy to mistype, and TypeScript can't check what type they carry. A neat alternative is an **abstract class**: it describes the shape, *and* it can be used as a token, so no `@Inject()` is needed. Here's a clock, which makes code that depends on the current time easy to test:

<!-- check: file=src/clock.ts -->
```ts
export abstract class Clock {
  abstract now(): Date;
}

export class SystemClock extends Clock {
  now(): Date {
    return new Date();
  }
}
```

The module decides which clock the app uses: `{ provide: Clock, useClass: SystemClock }`. A test can provide a fixed clock instead.

## The Tasks API with a service

Let's refactor the Tasks API from the last lesson. The task type goes into its own file:

<!-- check: file=src/tasks/task.ts -->
```ts
export interface Task {
  id: number;
  title: string;
  done: boolean;
  createdAt: Date;
}
```

The service owns the data and the rules. It throws `NotFoundException` itself, so every caller gets the same behaviour:

<!-- check: file=src/tasks/tasks.service.ts -->
```ts
import { Injectable, NotFoundException } from '@nestjs/common';
import { Clock } from '../clock.js';
import { Task } from './task.js';

@Injectable()
export class TasksService {
  private tasks: Task[] = [];
  private nextId = 1;

  constructor(private readonly clock: Clock) {}

  findAll(done?: boolean): Task[] {
    return done === undefined ? this.tasks : this.tasks.filter((t) => t.done === done);
  }

  findOne(id: number): Task {
    const task = this.tasks.find((t) => t.id === id);
    if (!task) throw new NotFoundException(`Task ${id} not found`);
    return task;
  }

  create(title: string): Task {
    const task: Task = { id: this.nextId++, title, done: false, createdAt: this.clock.now() };
    this.tasks.push(task);
    return task;
  }

  update(id: number, changes: Partial<Pick<Task, 'title' | 'done'>>): Task {
    const task = this.findOne(id);
    Object.assign(task, changes);
    return task;
  }

  remove(id: number): void {
    this.findOne(id);
    this.tasks = this.tasks.filter((t) => t.id !== id);
  }
}
```

The controller now only translates between HTTP and the service:

<!-- check: file=src/tasks/tasks.controller.ts -->
```ts
import {
  Body, Controller, Delete, Get, HttpCode, Param, ParseIntPipe, Patch, Post, Query,
} from '@nestjs/common';
import { TasksService } from './tasks.service.js';

@Controller('tasks')
export class TasksController {
  constructor(private readonly tasksService: TasksService) {}

  @Get()
  findAll(@Query('done') done?: string) {
    return this.tasksService.findAll(done === undefined ? undefined : done === 'true');
  }

  @Get(':id')
  findOne(@Param('id', ParseIntPipe) id: number) {
    return this.tasksService.findOne(id);
  }

  @Post()
  create(@Body() body: { title: string }) {
    return this.tasksService.create(body.title);
  }

  @Patch(':id')
  update(@Param('id', ParseIntPipe) id: number, @Body() body: { title?: string; done?: boolean }) {
    return this.tasksService.update(id, body);
  }

  @Delete(':id')
  @HttpCode(204)
  remove(@Param('id', ParseIntPipe) id: number) {
    this.tasksService.remove(id);
  }
}
```

And the module wires it all up:

<!-- check: file=src/app.module.ts -->
```ts
import { Module } from '@nestjs/common';
import { Clock, SystemClock } from './clock.js';
import { TasksController } from './tasks/tasks.controller.js';
import { TasksService } from './tasks/tasks.service.js';

@Module({
  controllers: [TasksController],
  providers: [TasksService, { provide: Clock, useClass: SystemClock }],
})
export class AppModule {}
```

## Unit testing a service

A **unit test** checks one class on its own. To test `TasksService`, give it a fixed clock with `useValue`, so the dates in the test never change:

<!-- check: file=src/tasks/tasks.service.spec.ts -->
```ts
import { Test } from '@nestjs/testing';
import { NotFoundException } from '@nestjs/common';
import { Clock } from '../clock.js';
import { TasksService } from './tasks.service.js';

describe('TasksService', () => {
  const fixedDate = new Date('2026-01-15T09:00:00Z');
  let service: TasksService;

  beforeEach(async () => {
    const moduleRef = await Test.createTestingModule({
      providers: [TasksService, { provide: Clock, useValue: { now: () => fixedDate } }],
    }).compile();
    service = moduleRef.get(TasksService);
  });

  it('creates tasks with an id and the current time', () => {
    const task = service.create('Buy rice');
    expect(task).toEqual({ id: 1, title: 'Buy rice', done: false, createdAt: fixedDate });
    expect(service.create('Cook').id).toBe(2);
  });

  it('filters by done', () => {
    service.create('A');
    service.create('B');
    service.update(2, { done: true });
    expect(service.findAll(true).map((t) => t.title)).toEqual(['B']);
    expect(service.findAll(false).map((t) => t.title)).toEqual(['A']);
  });

  it('throws NotFoundException for a missing task', () => {
    expect(() => service.findOne(99)).toThrow(NotFoundException);
    expect(() => service.remove(99)).toThrow('Task 99 not found');
  });
});
```

## Unit testing a controller with a mock

To test the controller **without** the real service, give it a **mock**: an object whose methods are `vi.fn()` spies. A spy records how it was called, and you decide what it returns:

<!-- check: file=src/tasks/tasks.controller.spec.ts -->
```ts
import { Test } from '@nestjs/testing';
import { TasksController } from './tasks.controller.js';
import { TasksService } from './tasks.service.js';

describe('TasksController', () => {
  const tasksService = {
    findAll: vi.fn(),
    create: vi.fn(),
  };
  let controller: TasksController;

  beforeEach(async () => {
    vi.resetAllMocks();
    const moduleRef = await Test.createTestingModule({
      controllers: [TasksController],
      providers: [{ provide: TasksService, useValue: tasksService }],
    }).compile();
    controller = moduleRef.get(TasksController);
  });

  it('turns the done query string into a boolean', () => {
    tasksService.findAll.mockReturnValue([]);
    controller.findAll('true');
    expect(tasksService.findAll).toHaveBeenCalledWith(true);
    controller.findAll(undefined);
    expect(tasksService.findAll).toHaveBeenLastCalledWith(undefined);
  });

  it('passes the title to the service', () => {
    tasksService.create.mockReturnValue({ id: 7, title: 'Mocked', done: false });
    expect(controller.create({ title: 'Mocked' })).toEqual({ id: 7, title: 'Mocked', done: false });
    expect(tasksService.create).toHaveBeenCalledWith('Mocked');
  });
});
```

`vi` comes from Vitest, like `describe` and `expect`. In a Jest project the same code uses `jest.fn()`.

## Provider scope

Almost every provider should be a singleton: one instance for the whole app, created at startup. Nest also supports two other scopes, set with `@Injectable({ scope: Scope.REQUEST })` or `Scope.TRANSIENT`:

| Scope | Instances |
|---|---|
| `DEFAULT` (singleton) | one, shared by everything |
| `REQUEST` | a new one for every incoming request |
| `TRANSIENT` | a new one for every class that injects it |

Request-scoped providers are slower (and make everything that depends on them request-scoped too), so use them only when you truly need per-request state.

## Exercises

1. Add `toggle(id)` to `TasksService`: it flips `done` and returns the task. Add a route `POST /tasks/:id/toggle`.
2. Write a unit test for `toggle` that toggles twice and checks `done` after each call.
3. Create an abstract class `IdGenerator` with `next(): number`, a `SequentialIdGenerator` that counts from 1, and use it in `TasksService` instead of `nextId`. Register it in the module.
4. Provide a `MAX_TASKS` value of `100` with a string token and inject it into `TasksService`. Make `create` throw a `BadRequestException` when the limit is reached.

## Solutions

::: details Solution 1
```ts
import { Controller, HttpCode, Injectable, Param, ParseIntPipe, Post } from '@nestjs/common';

interface Task { id: number; title: string; done: boolean }

@Injectable()
export class TasksService {
  private tasks: Task[] = [];

  findOne(id: number): Task {
    return this.tasks.find((t) => t.id === id)!;
  }

  toggle(id: number): Task {
    const task = this.findOne(id);
    task.done = !task.done;
    return task;
  }
}

@Controller('tasks')
export class TasksController {
  constructor(private readonly tasksService: TasksService) {}

  @Post(':id/toggle')
  @HttpCode(200)              // it changes an existing task, so 200 fits better than 201
  toggle(@Param('id', ParseIntPipe) id: number) {
    return this.tasksService.toggle(id);
  }
}
```
:::

::: details Solution 2
```ts
it('toggles done', () => {
  const task = service.create('Read');
  expect(service.toggle(task.id).done).toBe(true);
  expect(service.toggle(task.id).done).toBe(false);
});
```
:::

::: details Solution 3
```ts
import { Injectable, Module } from '@nestjs/common';

export abstract class IdGenerator {
  abstract next(): number;
}

export class SequentialIdGenerator extends IdGenerator {
  private current = 0;
  next(): number {
    return ++this.current;
  }
}

@Injectable()
export class TasksService {
  private tasks: { id: number; title: string }[] = [];

  constructor(private readonly ids: IdGenerator) {}

  create(title: string) {
    const task = { id: this.ids.next(), title };
    this.tasks.push(task);
    return task;
  }
}

@Module({
  providers: [TasksService, { provide: IdGenerator, useClass: SequentialIdGenerator }],
})
export class TasksModule {}
```

In a test you could now provide `{ provide: IdGenerator, useValue: { next: () => 42 } }`.
:::

::: details Solution 4
```ts
import { BadRequestException, Inject, Injectable, Module } from '@nestjs/common';

export const MAX_TASKS = 'MAX_TASKS';

@Injectable()
export class TasksService {
  private tasks: { id: number; title: string }[] = [];

  constructor(@Inject(MAX_TASKS) private readonly maxTasks: number) {}

  create(title: string) {
    if (this.tasks.length >= this.maxTasks) {
      throw new BadRequestException(`You can have at most ${this.maxTasks} tasks`);
    }
    const task = { id: this.tasks.length + 1, title };
    this.tasks.push(task);
    return task;
  }
}

@Module({
  providers: [TasksService, { provide: MAX_TASKS, useValue: 100 }],
})
export class AppModule {}
```

Exporting the token as a constant (`MAX_TASKS`) means a typo becomes a compile error instead of a runtime "can't resolve dependencies" error.
:::
