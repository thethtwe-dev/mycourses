# Configuration & Testing

This lesson covers two things every production app needs: **configuration** (database URLs, secrets and ports must not be hard-coded) and a solid **testing** strategy.

## Configuration with environment variables

The same code runs on your laptop, in CI and in production, with different settings. Those settings come from **environment variables**, often loaded from a `.env` file during development:

<!-- check: skip -->
```bash
# .env  (never commit this file; commit a .env.example without secrets instead)
NODE_ENV=development
PORT=3000
APP_NAME=Tasks API
API_KEY=dev-key-change-me-1234
DB_FILE=tasks.sqlite
```

Nest's **`@nestjs/config`** package reads the `.env` file, merges it with the real environment (real variables win), and provides a `ConfigService`:

<!-- check: skip -->
```bash
npm install @nestjs/config zod
```

### Validate the configuration at startup

A missing or wrong variable should stop the app **at startup** with a clear message, not cause a strange error an hour later. `ConfigModule` accepts a **schema**. Any Standard Schema library works, and the Nest docs recommend Zod:

<!-- check: file=src/config/env.schema.ts -->
```ts
import { z } from 'zod';

export const envSchema = z.object({
  NODE_ENV: z.enum(['development', 'test', 'production']).default('development'),
  PORT: z.coerce.number().int().min(1).max(65535).default(3000),
  APP_NAME: z.string().default('Tasks API'),
  API_KEY: z.string().min(16),                       // required: no default
  DB_FILE: z.string().default('tasks.sqlite'),
  DB_LOGGING: z.stringbool().default(false),        // "true"/"false", "1"/"0", "yes"/"no"...
});

export type Env = z.infer<typeof envSchema>;
```

Environment variables are always strings. `z.coerce.number()` turns `"3000"` into `3000`, and `z.stringbool()` turns `"true"` into `true`. If `API_KEY` is missing, the app refuses to start:

```
Error: Config validation error: API_KEY: Invalid input: expected string, received undefined
```

### Namespaced config with registerAs

Group related settings with `registerAs()`. The result is a provider you can inject with full types:

<!-- check: file=src/config/database.config.ts -->
```ts
import { registerAs } from '@nestjs/config';

export const databaseConfig = registerAs('database', () => ({
  file: process.env.DB_FILE ?? 'tasks.sqlite',
  logging: process.env.DB_LOGGING === 'true',
}));
```

`registerAs` factories run **after** the schema has validated and filled in `process.env`, so the defaults from the schema are already there.

### Using the configuration

`ConfigModule.forRoot()` goes into the root module, with `isGlobal: true` so every module can inject `ConfigService`. Other modules then read their settings in a `forRootAsync()` factory:

<!-- check: file=src/app.module.ts -->
```ts
import { Module } from '@nestjs/common';
import { ConfigModule, type ConfigType } from '@nestjs/config';
import { TypeOrmModule } from '@nestjs/typeorm';
import { databaseConfig } from './config/database.config.js';
import { envSchema } from './config/env.schema.js';
import { InfoController } from './info.controller.js';
import { TasksModule } from './tasks/tasks.module.js';

@Module({
  imports: [
    ConfigModule.forRoot({
      isGlobal: true,
      validationSchema: envSchema,
      load: [databaseConfig],
    }),
    TypeOrmModule.forRootAsync({
      inject: [databaseConfig.KEY],
      useFactory: (db: ConfigType<typeof databaseConfig>) => ({
        type: 'better-sqlite3',
        database: db.file,
        logging: db.logging,
        autoLoadEntities: true,
        synchronize: true,
      }),
    }),
    TasksModule,
  ],
  controllers: [InfoController],
})
export class AppModule {}
```

In a class, inject `ConfigService`. Giving it the `Env` type, with `true` as the second type argument, makes `get()` type-safe. Typos in names are compile errors, and the return type is right:

<!-- check: file=src/info.controller.ts -->
```ts
import { Controller, Get } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import type { Env } from './config/env.schema.js';

@Controller('info')
export class InfoController {
  constructor(private readonly config: ConfigService<Env, true>) {}

  @Get()
  info() {
    return {
      name: this.config.get('APP_NAME', { infer: true }),       // string
      environment: this.config.get('NODE_ENV', { infer: true }), // 'development' | 'test' | 'production'
    };
  }
}
```

And `main.ts` reads the port the same way:

```ts
import { NestFactory } from '@nestjs/core';
import { ConfigService } from '@nestjs/config';
import { AppModule } from './app.module.js';
import type { Env } from './config/env.schema.js';

const app = await NestFactory.create(AppModule);
const config = app.get<ConfigService<Env, true>>(ConfigService);
await app.listen(config.get('PORT', { infer: true }));
```

::: tip Secrets
Treat `.env` like a password: add it to `.gitignore`. In production, set real environment variables through your hosting platform or a secrets manager, never through a committed file.
:::

## A strategy for testing

| Kind | Tests | Speed | Example |
|---|---|---|---|
| **Unit** | one function or class, dependencies replaced by fakes | milliseconds | `TasksService` with a mock repository |
| **Integration** | several real parts together | fast | a service with a real in-memory database |
| **End-to-end (e2e)** | the whole app over HTTP | slower | `POST /tasks` with supertest |

A healthy project has many unit tests, a good number of integration tests, and e2e tests for the important flows. Let's write all three kinds for a small Tasks app.

## The app

A pure function holds a business rule. It needs no Nest at all:

<!-- check: file=src/tasks/sort-tasks.ts -->
```ts
export type Priority = 'low' | 'medium' | 'high';

const rank: Record<Priority, number> = { high: 0, medium: 1, low: 2 };

/** Open tasks first, then by priority (high first), then by id. */
export function sortTasks<T extends { id: number; done: boolean; priority: Priority }>(tasks: T[]): T[] {
  return [...tasks].sort(
    (a, b) => Number(a.done) - Number(b.done) || rank[a.priority] - rank[b.priority] || a.id - b.id,
  );
}
```

The entity, and a `Mailer` provider behind an abstract class, so tests can swap it out:

<!-- check: file=src/tasks/task.entity.ts -->
```ts
import { Column, Entity, PrimaryGeneratedColumn } from 'typeorm';
import type { Priority } from './sort-tasks.js';

@Entity('tasks')
export class Task {
  @PrimaryGeneratedColumn()
  id: number;

  @Column()
  title: string;

  @Column({ type: 'varchar', default: 'medium' })
  priority: Priority;

  @Column({ default: false })
  done: boolean;
}
```

<!-- check: file=src/tasks/mailer.ts -->
```ts
import { Injectable, Logger } from '@nestjs/common';

export abstract class Mailer {
  abstract send(to: string, subject: string): Promise<void>;
}

@Injectable()
export class LogMailer extends Mailer {
  private readonly logger = new Logger(LogMailer.name);

  async send(to: string, subject: string): Promise<void> {
    this.logger.log(`mail to ${to}: ${subject}`);   // a real app would call an email API
  }
}
```

<!-- check: file=src/tasks/tasks.service.ts -->
```ts
import { Injectable, NotFoundException } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { Mailer } from './mailer.js';
import { Priority, sortTasks } from './sort-tasks.js';
import { Task } from './task.entity.js';

@Injectable()
export class TasksService {
  constructor(
    @InjectRepository(Task) private readonly tasks: Repository<Task>,
    private readonly mailer: Mailer,
  ) {}

  async list(): Promise<Task[]> {
    return sortTasks(await this.tasks.find());
  }

  create(title: string, priority: Priority = 'medium'): Promise<Task> {
    return this.tasks.save(this.tasks.create({ title, priority }));
  }

  async complete(id: number): Promise<Task> {
    const task = await this.tasks.findOneBy({ id });
    if (!task) throw new NotFoundException(`Task ${id} not found`);
    task.done = true;
    const saved = await this.tasks.save(task);
    await this.mailer.send('team@example.com', `Done: ${task.title}`);
    return saved;
  }
}
```

<!-- check: file=src/tasks/tasks.controller.ts -->
```ts
import { Body, Controller, Get, HttpCode, Param, ParseIntPipe, Post } from '@nestjs/common';
import type { Priority } from './sort-tasks.js';
import { TasksService } from './tasks.service.js';

@Controller('tasks')
export class TasksController {
  constructor(private readonly tasksService: TasksService) {}

  @Get()
  list() {
    return this.tasksService.list();
  }

  @Post()
  create(@Body() body: { title: string; priority?: Priority }) {
    return this.tasksService.create(body.title, body.priority);
  }

  @Post(':id/complete')
  @HttpCode(200)
  complete(@Param('id', ParseIntPipe) id: number) {
    return this.tasksService.complete(id);
  }
}
```

<!-- check: file=src/tasks/tasks.module.ts -->
```ts
import { Module } from '@nestjs/common';
import { TypeOrmModule } from '@nestjs/typeorm';
import { LogMailer, Mailer } from './mailer.js';
import { Task } from './task.entity.js';
import { TasksController } from './tasks.controller.js';
import { TasksService } from './tasks.service.js';

@Module({
  imports: [TypeOrmModule.forFeature([Task])],
  controllers: [TasksController],
  providers: [TasksService, { provide: Mailer, useClass: LogMailer }],
})
export class TasksModule {}
```

## Unit tests

**A pure function** is the easiest thing to test: call it, check the result.

<!-- check: file=src/tasks/sort-tasks.spec.ts -->
```ts
import { sortTasks } from './sort-tasks.js';

describe('sortTasks', () => {
  it('puts open tasks first, then sorts by priority and id', () => {
    const sorted = sortTasks([
      { id: 1, done: true, priority: 'high' as const },
      { id: 2, done: false, priority: 'low' as const },
      { id: 3, done: false, priority: 'high' as const },
      { id: 4, done: false, priority: 'low' as const },
    ]);
    expect(sorted.map((t) => t.id)).toEqual([3, 2, 4, 1]);
  });

  it('does not change the input array', () => {
    const input = [{ id: 2, done: false, priority: 'low' as const }, { id: 1, done: false, priority: 'low' as const }];
    sortTasks(input);
    expect(input[0].id).toBe(2);
  });
});
```

**A service with a mock repository.** `getRepositoryToken(Task)` is the token behind `@InjectRepository(Task)`, so you can provide a fake there:

<!-- check: file=src/tasks/tasks.service.spec.ts -->
```ts
import { NotFoundException } from '@nestjs/common';
import { Test } from '@nestjs/testing';
import { getRepositoryToken } from '@nestjs/typeorm';
import { Mailer } from './mailer.js';
import { Task } from './task.entity.js';
import { TasksService } from './tasks.service.js';

describe('TasksService (unit)', () => {
  const repo = { findOneBy: vi.fn(), save: vi.fn(), find: vi.fn(), create: vi.fn() };
  const mailer = { send: vi.fn() };
  let service: TasksService;

  beforeEach(async () => {
    vi.resetAllMocks();
    const moduleRef = await Test.createTestingModule({
      providers: [
        TasksService,
        { provide: getRepositoryToken(Task), useValue: repo },
        { provide: Mailer, useValue: mailer },
      ],
    }).compile();
    service = moduleRef.get(TasksService);
  });

  it('completes a task and sends one email', async () => {
    repo.findOneBy.mockResolvedValue({ id: 1, title: 'Ship it', priority: 'high', done: false });
    repo.save.mockImplementation(async (task: Task) => task);

    const result = await service.complete(1);

    expect(result.done).toBe(true);
    expect(mailer.send).toHaveBeenCalledExactlyOnceWith('team@example.com', 'Done: Ship it');
  });

  it('does not send email for a missing task', async () => {
    repo.findOneBy.mockResolvedValue(null);
    await expect(service.complete(9)).rejects.toThrow(NotFoundException);
    expect(mailer.send).not.toHaveBeenCalled();
  });
});
```

`mockResolvedValue(x)` makes the mock return a promise of `x`, the same as an `async` method would.

**The configuration schema** can be tested directly too, without starting anything:

<!-- check: file=src/config/env.schema.spec.ts -->
```ts
import { envSchema } from './env.schema.js';

describe('envSchema', () => {
  it('fills in defaults and converts types', () => {
    const env = envSchema.parse({ API_KEY: 'a-long-enough-key', PORT: '8080', DB_LOGGING: 'yes' });
    expect(env).toMatchObject({ NODE_ENV: 'development', PORT: 8080, DB_LOGGING: true, APP_NAME: 'Tasks API' });
  });

  it('rejects a short API key and a bad port', () => {
    const result = envSchema.safeParse({ API_KEY: 'short', PORT: '99999' });
    expect(result.success).toBe(false);
    expect(result.error?.issues.map((i) => i.path.join('.'))).toEqual(['PORT', 'API_KEY']);
  });
});
```

## End-to-end tests with overrides

The e2e test runs the whole app, with a real (in-memory) database, but replaces the mailer, because tests must never send real emails. **`overrideProvider()`** swaps a provider anywhere in the app:

<!-- check: file=test/tasks.e2e-spec.ts -->
```ts
import { Test } from '@nestjs/testing';
import { INestApplication } from '@nestjs/common';
import request from 'supertest';
import { App } from 'supertest/types.js';
import { AppModule } from '../src/app.module.js';
import { Mailer } from '../src/tasks/mailer.js';

describe('Tasks (e2e)', () => {
  let app: INestApplication<App>;
  const sent: string[] = [];

  beforeEach(async () => {
    sent.length = 0;
    const moduleRef = await Test.createTestingModule({ imports: [AppModule] })
      .overrideProvider(Mailer)
      .useValue({ send: async (_to: string, subject: string) => void sent.push(subject) })
      .compile();
    app = moduleRef.createNestApplication();
    await app.init();
  });

  afterEach(async () => {
    await app.close();
  });

  it('reads the configuration', async () => {
    await request(app.getHttpServer())
      .get('/info')
      .expect(200)
      .expect({ name: 'Tasks API', environment: 'test' });
  });

  it('creates, sorts and completes tasks', async () => {
    const api = () => request(app.getHttpServer());
    await api().post('/tasks').send({ title: 'Low', priority: 'low' }).expect(201);
    await api().post('/tasks').send({ title: 'High', priority: 'high' }).expect(201);
    await api().post('/tasks/2/complete').expect(200);

    const res = await api().get('/tasks').expect(200);
    expect(res.body.map((t: { title: string }) => t.title)).toEqual(['Low', 'High']);
    expect(sent).toEqual(['Done: High']);
  });
});
```

Where does `NODE_ENV=test` come from, and the API key that the schema requires? `ConfigModule.forRoot()` reads the environment as soon as `app.module.ts` is **imported**, which happens before any line of the test runs. So the test environment is set in the Vitest config, which runs first:

<!-- check: file=vitest.config.ts -->
```ts
import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    globals: true,
    root: './',
    include: ['**/*.spec.ts', '**/*.e2e-spec.ts'],
    env: {
      NODE_ENV: 'test',
      API_KEY: 'test-key-0123456789',
      DB_FILE: ':memory:',
    },
  },
});
```

## Useful test commands

<!-- check: skip -->
```bash
npm test                          # unit tests once
npm run test:watch                # re-run tests on every save
npx vitest run src/tasks          # only tests under a folder
npx vitest run -t "sends one"     # only tests whose name matches
npm run test:cov                  # coverage report: which lines ran during the tests
npm run test:e2e                  # e2e tests
```

Coverage is a useful guide to find untested code, but 100% coverage is not the goal. A test that checks the right *behaviour* is worth more than one that only executes lines.

## Exercises

1. Add a required `ADMIN_EMAIL` variable (a valid email) to the schema, and use it as the recipient in `TasksService.complete()` instead of the hard-coded address.
2. Write a unit test for `TasksService.list()` that checks it returns the repository's tasks **sorted**.
3. Write an e2e test checking that `POST /tasks/99/complete` returns `404` and sends no email.
4. Add a `MAX_OPEN_TASKS` setting (a number, default `50`). `create()` throws `ConflictException` when there are already that many open tasks. Test it with a unit test that sets a small limit.

## Solutions

::: details Solution 1
Add `ADMIN_EMAIL: z.email()` to `envSchema` (and to the `env` of the Vitest config). Then inject `ConfigService`:

```ts
import { Injectable } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { Mailer } from './mailer.js';
import { Task } from './task.entity.js';

type Env = { ADMIN_EMAIL: string };

@Injectable()
export class TasksService {
  constructor(
    @InjectRepository(Task) private readonly tasks: Repository<Task>,
    private readonly mailer: Mailer,
    private readonly config: ConfigService<Env, true>,
  ) {}

  async notifyDone(task: Task) {
    await this.mailer.send(this.config.get('ADMIN_EMAIL', { infer: true }), `Done: ${task.title}`);
  }
}
```

In the unit test, provide `{ provide: ConfigService, useValue: { get: () => 'admin@example.com' } }`.
:::

::: details Solution 2
```ts
it('returns the tasks sorted', async () => {
  repo.find.mockResolvedValue([
    { id: 1, title: 'A', priority: 'low', done: false },
    { id: 2, title: 'B', priority: 'high', done: false },
  ]);
  const result = await service.list();
  expect(result.map((t: { id: number }) => t.id)).toEqual([2, 1]);
});
```
:::

::: details Solution 3
```ts
it('answers 404 for a missing task and sends nothing', async () => {
  const res = await request(app.getHttpServer()).post('/tasks/99/complete').expect(404);
  expect(res.body.message).toBe('Task 99 not found');
  expect(sent).toEqual([]);
});
```
:::

::: details Solution 4
Add `MAX_OPEN_TASKS: z.coerce.number().int().positive().default(50)` to the schema.

```ts
import { ConflictException, Injectable } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { Task } from './task.entity.js';

@Injectable()
export class TasksService {
  constructor(
    @InjectRepository(Task) private readonly tasks: Repository<Task>,
    private readonly config: ConfigService<{ MAX_OPEN_TASKS: number }, true>,
  ) {}

  async create(title: string): Promise<Task> {
    const open = await this.tasks.countBy({ done: false });
    const max = this.config.get('MAX_OPEN_TASKS', { infer: true });
    if (open >= max) throw new ConflictException(`You already have ${max} open tasks`);
    return this.tasks.save(this.tasks.create({ title }));
  }
}
```

In the unit test, provide `ConfigService` as `{ get: () => 2 }` and the repository mock with `countBy: vi.fn().mockResolvedValue(2)`, then expect `service.create('x')` to reject with `ConflictException`.
:::
