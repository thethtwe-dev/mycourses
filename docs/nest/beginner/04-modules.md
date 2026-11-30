# Modules

So far everything lived in `AppModule`. A real app has many features (users, tasks, payments, notifications), and putting them all in one module quickly becomes messy. **Modules** split the app into features, each with its own controllers and providers.

## Feature modules

A module is a class with `@Module()`. It has four lists:

| Property | Meaning |
|---|---|
| `controllers` | controllers that belong to this module |
| `providers` | providers that Nest creates for this module |
| `exports` | the providers that **other** modules may use |
| `imports` | other modules whose exported providers this module needs |

Providers are **private to their module** by default. If `TasksService` needs `UsersService`, then `UsersModule` must **export** it, and `TasksModule` must **import** `UsersModule`:

```
           ┌──────────────── AppModule ────────────────┐
           │ imports: UsersModule, TasksModule          │
           └────────────────────────────────────────────┘
                │                            │
   ┌────────── UsersModule ─────────┐   ┌────────── TasksModule ─────────┐
   │ controllers: UsersController   │   │ imports: UsersModule           │
   │ providers:   UsersService      │◀──│ controllers: TasksController   │
   │ exports:     UsersService      │   │ providers:   TasksService      │
   └────────────────────────────────┘   └────────────────────────────────┘
```

The CLI creates the module and registers it in `AppModule`:

<!-- check: skip -->
```bash
nest g module users
nest g controller users
nest g service users
# or all at once, with CRUD boilerplate:
nest g resource users
```

A good rule: **one module per feature**, in its own folder:

```
src/
├── app.module.ts
├── common/          # shared helpers (CommonModule)
├── users/           # users.module.ts, users.controller.ts, users.service.ts
└── tasks/           # tasks.module.ts, tasks.controller.ts, tasks.service.ts
```

## The users feature

Let's add users to the Tasks API, so a task can have an **assignee**. The users module owns the users and exports its service:

<!-- check: file=src/users/users.service.ts -->
```ts
import { Injectable, NotFoundException } from '@nestjs/common';

export interface User {
  id: number;
  name: string;
}

@Injectable()
export class UsersService {
  private readonly users: User[] = [
    { id: 1, name: 'Aye Aye' },
    { id: 2, name: 'Ko Ko' },
  ];

  findAll(): User[] {
    return this.users;
  }

  findOne(id: number): User {
    const user = this.users.find((u) => u.id === id);
    if (!user) throw new NotFoundException(`User ${id} not found`);
    return user;
  }

  exists(id: number): boolean {
    return this.users.some((u) => u.id === id);
  }
}
```

<!-- check: file=src/users/users.controller.ts -->
```ts
import { Controller, Get, Param, ParseIntPipe } from '@nestjs/common';
import { UsersService } from './users.service.js';

@Controller('users')
export class UsersController {
  constructor(private readonly usersService: UsersService) {}

  @Get()
  findAll() {
    return this.usersService.findAll();
  }

  @Get(':id')
  findOne(@Param('id', ParseIntPipe) id: number) {
    return this.usersService.findOne(id);
  }
}
```

<!-- check: file=src/users/users.module.ts -->
```ts
import { Module } from '@nestjs/common';
import { UsersController } from './users.controller.js';
import { UsersService } from './users.service.js';

@Module({
  controllers: [UsersController],
  providers: [UsersService],
  exports: [UsersService],          // other modules may inject UsersService
})
export class UsersModule {}
```

## Shared and global modules

Some providers are needed almost everywhere, like the `Clock` from the last lesson. Put them in a **shared module** and export them:

<!-- check: file=src/common/clock.ts -->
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

Adding `@Global()` makes the exports available in **every** module without importing `CommonModule` each time:

<!-- check: file=src/common/common.module.ts -->
```ts
import { Global, Module } from '@nestjs/common';
import { Clock, SystemClock } from './clock.js';

@Global()
@Module({
  providers: [{ provide: Clock, useClass: SystemClock }],
  exports: [Clock],
})
export class CommonModule {}
```

Use `@Global()` sparingly. Explicit `imports` show which features depend on which, and that's valuable when the app grows. Global modules are for true app-wide basics: config, logging, the database connection.

## Dynamic modules

Some modules need **options**: a database module needs a connection URL, a mail module needs a sender address. Such modules have a static method, by convention `forRoot()`, that returns a **dynamic module**: the usual module properties, built at runtime.

Here's a small notifications module. The options are provided under a token, so the service can inject them:

<!-- check: file=src/notifications/notifications.module.ts -->
```ts
import { DynamicModule, Inject, Injectable, Module } from '@nestjs/common';

export interface NotificationsOptions {
  sender: string;
}

export const NOTIFICATIONS_OPTIONS = 'NOTIFICATIONS_OPTIONS';

@Injectable()
export class NotificationsService {
  readonly sent: string[] = [];

  constructor(@Inject(NOTIFICATIONS_OPTIONS) private readonly options: NotificationsOptions) {}

  notify(message: string): string {
    const text = `[${this.options.sender}] ${message}`;
    this.sent.push(text);           // a real app would send an email or a push message here
    return text;
  }
}

@Module({})
export class NotificationsModule {
  static forRoot(options: NotificationsOptions): DynamicModule {
    return {
      module: NotificationsModule,
      global: true,
      providers: [{ provide: NOTIFICATIONS_OPTIONS, useValue: options }, NotificationsService],
      exports: [NotificationsService],
    };
  }
}
```

You'll use plenty of official dynamic modules later in the course: `ConfigModule.forRoot()`, `TypeOrmModule.forRoot()`, `JwtModule.register()`. The convention is `forRoot()` for app-wide setup, done once, and `forFeature()` for per-module additions.

## The tasks feature

`TasksService` now injects three providers from three different modules:

<!-- check: file=src/tasks/tasks.service.ts -->
```ts
import { BadRequestException, Injectable, NotFoundException } from '@nestjs/common';
import { Clock } from '../common/clock.js';
import { NotificationsService } from '../notifications/notifications.module.js';
import { UsersService } from '../users/users.service.js';

export interface Task {
  id: number;
  title: string;
  done: boolean;
  assigneeId: number | null;
  createdAt: Date;
}

@Injectable()
export class TasksService {
  private tasks: Task[] = [];
  private nextId = 1;

  constructor(
    private readonly users: UsersService,              // from UsersModule (imported)
    private readonly clock: Clock,                     // from CommonModule (global)
    private readonly notifications: NotificationsService, // from NotificationsModule (global)
  ) {}

  findAll(): Task[] {
    return this.tasks;
  }

  findOne(id: number): Task {
    const task = this.tasks.find((t) => t.id === id);
    if (!task) throw new NotFoundException(`Task ${id} not found`);
    return task;
  }

  create(title: string, assigneeId?: number): Task {
    if (assigneeId !== undefined && !this.users.exists(assigneeId)) {
      throw new BadRequestException(`User ${assigneeId} does not exist`);
    }
    const task: Task = {
      id: this.nextId++,
      title,
      done: false,
      assigneeId: assigneeId ?? null,
      createdAt: this.clock.now(),
    };
    this.tasks.push(task);
    if (assigneeId !== undefined) {
      const user = this.users.findOne(assigneeId);
      this.notifications.notify(`${user.name}, you have a new task: ${title}`);
    }
    return task;
  }
}
```

<!-- check: file=src/tasks/tasks.controller.ts -->
```ts
import { Body, Controller, Get, Param, ParseIntPipe, Post } from '@nestjs/common';
import { TasksService } from './tasks.service.js';

@Controller('tasks')
export class TasksController {
  constructor(private readonly tasksService: TasksService) {}

  @Get()
  findAll() {
    return this.tasksService.findAll();
  }

  @Get(':id')
  findOne(@Param('id', ParseIntPipe) id: number) {
    return this.tasksService.findOne(id);
  }

  @Post()
  create(@Body() body: { title: string; assigneeId?: number }) {
    return this.tasksService.create(body.title, body.assigneeId);
  }
}
```

`TasksModule` imports `UsersModule`. It doesn't import `CommonModule` or `NotificationsModule`, because those are global:

<!-- check: file=src/tasks/tasks.module.ts -->
```ts
import { Module } from '@nestjs/common';
import { UsersModule } from '../users/users.module.js';
import { TasksController } from './tasks.controller.js';
import { TasksService } from './tasks.service.js';

@Module({
  imports: [UsersModule],
  controllers: [TasksController],
  providers: [TasksService],
})
export class TasksModule {}
```

The root module now only assembles features. It has no controllers or providers of its own:

<!-- check: file=src/app.module.ts -->
```ts
import { Module } from '@nestjs/common';
import { CommonModule } from './common/common.module.js';
import { NotificationsModule } from './notifications/notifications.module.js';
import { TasksModule } from './tasks/tasks.module.js';
import { UsersModule } from './users/users.module.js';

@Module({
  imports: [
    CommonModule,
    NotificationsModule.forRoot({ sender: 'Tasks App' }),
    UsersModule,
    TasksModule,
  ],
})
export class AppModule {}
```

## Testing the whole app

The e2e test boots `AppModule`, so it checks the wiring of all four modules. `app.get()` returns any provider from the app, which lets the test look at the notifications that were "sent":

<!-- check: file=test/app.e2e-spec.ts -->
```ts
import { Test } from '@nestjs/testing';
import { INestApplication } from '@nestjs/common';
import request from 'supertest';
import { App } from 'supertest/types.js';
import { AppModule } from '../src/app.module.js';
import { NotificationsService } from '../src/notifications/notifications.module.js';

describe('Tasks with users (e2e)', () => {
  let app: INestApplication<App>;

  beforeEach(async () => {
    const moduleRef = await Test.createTestingModule({ imports: [AppModule] }).compile();
    app = moduleRef.createNestApplication();
    await app.init();
  });

  afterEach(async () => {
    await app.close();
  });

  it('lists users from UsersModule', async () => {
    const res = await request(app.getHttpServer()).get('/users').expect(200);
    expect(res.body.map((u: { name: string }) => u.name)).toEqual(['Aye Aye', 'Ko Ko']);
  });

  it('assigns a task and sends a notification', async () => {
    const res = await request(app.getHttpServer())
      .post('/tasks')
      .send({ title: 'Review the design', assigneeId: 2 })
      .expect(201);
    expect(res.body).toMatchObject({ id: 1, assigneeId: 2, done: false });

    const notifications = app.get(NotificationsService);
    expect(notifications.sent).toEqual(['[Tasks App] Ko Ko, you have a new task: Review the design']);
  });

  it('rejects an unknown assignee', async () => {
    const res = await request(app.getHttpServer())
      .post('/tasks')
      .send({ title: 'Lost task', assigneeId: 9 })
      .expect(400);
    expect(res.body.message).toBe('User 9 does not exist');
  });
});
```

## Lifecycle hooks

A provider can run code when the app starts or stops, by implementing a hook interface:

```ts
import { Injectable, OnApplicationShutdown, OnModuleInit } from '@nestjs/common';

@Injectable()
export class CacheService implements OnModuleInit, OnApplicationShutdown {
  private cache = new Map<string, string>();

  onModuleInit() {
    this.cache.set('greeting', 'hello');   // e.g. load data or open a connection
  }

  onApplicationShutdown(signal?: string) {
    console.log(`closing (${signal})`);    // e.g. close connections
  }
}
```

| Hook | Runs |
|---|---|
| `onModuleInit()` | after the module's providers are created |
| `onApplicationBootstrap()` | after all modules are initialised, before listening |
| `onModuleDestroy()`, `beforeApplicationShutdown()`, `onApplicationShutdown()` | when the app closes |

Hooks may be `async`, and Nest waits for them. Shutdown hooks only run on `Ctrl+C` or a `docker stop` if you call `app.enableShutdownHooks()` in `main.ts`.

## Circular dependencies

If `UsersModule` imports `TasksModule` *and* `TasksModule` imports `UsersModule`, Nest can't decide which to create first. `forwardRef(() => UsersModule)` works around it, but a cycle usually means the design needs another look. Often the shared part belongs in a third module that both import.

## Exercises

1. Add `GET /users/:id/tasks`, which returns the tasks assigned to a user. Which module does the route belong in, and what must be imported or exported?
2. Make `NotificationsModule.forRoot()` accept an optional `prefix` (default `'📣'`) that is added before the sender: `📣 [Tasks App] ...`.
3. `NotificationsModule` is global. Remove `global: true`. What breaks, and what's the fix?
4. Write a unit test for `TasksService` that provides a fake `UsersService` (`exists` returns `true`, `findOne` returns a user) and checks that `create` calls `notifications.notify` once.

## Solutions

::: details Solution 1
Put the route in the **tasks** feature, as `GET /users/:id/tasks` in `TasksController` or in a new `UserTasksController` inside `TasksModule`. It's about tasks, and `TasksModule` already imports `UsersModule`. Putting it in `UsersModule` would make `UsersModule` import `TasksModule`: a circular dependency.

```ts
import { Controller, Get, Injectable, Param, ParseIntPipe } from '@nestjs/common';

@Injectable()
export class TasksService {
  private tasks: { id: number; title: string; assigneeId: number | null }[] = [];

  findByAssignee(userId: number) {
    return this.tasks.filter((t) => t.assigneeId === userId);
  }
}

@Controller('users/:userId/tasks')
export class UserTasksController {
  constructor(private readonly tasksService: TasksService) {}

  @Get()
  findAll(@Param('userId', ParseIntPipe) userId: number) {
    return this.tasksService.findByAssignee(userId);
  }
}
```

Add `UserTasksController` to the `controllers` of `TasksModule`. To answer `404` for an unknown user, call `usersService.findOne(userId)` first.
:::

::: details Solution 2
```ts
import { DynamicModule, Inject, Injectable, Module } from '@nestjs/common';

export interface NotificationsOptions {
  sender: string;
  prefix?: string;
}

export const NOTIFICATIONS_OPTIONS = 'NOTIFICATIONS_OPTIONS';

@Injectable()
export class NotificationsService {
  constructor(@Inject(NOTIFICATIONS_OPTIONS) private readonly options: Required<NotificationsOptions>) {}

  notify(message: string): string {
    return `${this.options.prefix} [${this.options.sender}] ${message}`;
  }
}

@Module({})
export class NotificationsModule {
  static forRoot(options: NotificationsOptions): DynamicModule {
    const withDefaults = { prefix: '📣', ...options };
    return {
      module: NotificationsModule,
      global: true,
      providers: [{ provide: NOTIFICATIONS_OPTIONS, useValue: withDefaults }, NotificationsService],
      exports: [NotificationsService],
    };
  }
}
```
:::

::: details Solution 3
The app fails to start: `Nest can't resolve dependencies of the TasksService (UsersService, Clock, ?)`. `TasksModule` can no longer see `NotificationsService`. Importing `NotificationsModule.forRoot(...)` in `TasksModule` would work, but it would create a **second** set of options and a second service. The usual fix is to keep one `forRoot()` call and export the configured module:

```ts
import { Module } from '@nestjs/common';

// notifications/notifications.config.ts — configured once
export const ConfiguredNotifications = NotificationsModule.forRoot({ sender: 'Tasks App' });

@Module({
  imports: [ConfiguredNotifications],     // in TasksModule (and AppModule)
})
export class TasksModule {}
```

Nest recognises it's the same dynamic module and creates it only once. For app-wide services like this one, `global: true` is the simpler choice.
:::

::: details Solution 4
```ts
import { Test } from '@nestjs/testing';
import { Clock } from '../common/clock.js';
import { NotificationsService } from '../notifications/notifications.module.js';
import { UsersService } from '../users/users.service.js';
import { TasksService } from './tasks.service.js';

describe('TasksService', () => {
  it('notifies the assignee', async () => {
    const notifications = { notify: vi.fn() };
    const moduleRef = await Test.createTestingModule({
      providers: [
        TasksService,
        { provide: UsersService, useValue: { exists: () => true, findOne: () => ({ id: 1, name: 'Su' }) } },
        { provide: Clock, useValue: { now: () => new Date(0) } },
        { provide: NotificationsService, useValue: notifications },
      ],
    }).compile();

    moduleRef.get(TasksService).create('Plan the trip', 1);

    expect(notifications.notify).toHaveBeenCalledTimes(1);
    expect(notifications.notify).toHaveBeenCalledWith('Su, you have a new task: Plan the trip');
  });
});
```
:::
