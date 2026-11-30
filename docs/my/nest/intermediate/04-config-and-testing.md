# Configuration နဲ့ Testing

ဒီသင်ခန်းစာက production app တိုင်း လိုအပ်တဲ့ အရာ နှစ်ခုကို လေ့လာပါတယ်: **configuration** (database URL၊ secret နဲ့ port တွေကို code ထဲ တိုက်ရိုက် မရေးရပါဘူး) နဲ့ ခိုင်မာတဲ့ **testing** နည်းဗျူဟာ။

## Environment variable များနဲ့ configuration

Code တစ်ခုတည်းက ကိုယ့် laptop၊ CI နဲ့ production မှာ setting မတူဘဲ run ပါတယ်။ အဲဒီ setting တွေက **environment variable** တွေကနေ လာပြီး development မှာ `.env` file ကနေ load လုပ်လေ့ ရှိပါတယ်:

<!-- check: skip -->
```bash
# .env  (never commit this file; commit a .env.example without secrets instead)
NODE_ENV=development
PORT=3000
APP_NAME=Tasks API
API_KEY=dev-key-change-me-1234
DB_FILE=tasks.sqlite
```

Nest ရဲ့ **`@nestjs/config`** package က `.env` file ကို ဖတ်ပြီး တကယ့် environment နဲ့ ပေါင်းကာ (တကယ့် variable တွေက အနိုင်ရ) `ConfigService` တစ်ခု ပေးပါတယ်:

<!-- check: skip -->
```bash
npm install @nestjs/config zod
```

### Startup မှာ configuration ကို validate လုပ်ခြင်း

ပျောက်နေတဲ့ ဒါမှမဟုတ် မှားနေတဲ့ variable က တစ်နာရီကြာမှ ထူးဆန်းတဲ့ error မဖြစ်စေဘဲ **startup မှာပဲ** ရှင်းလင်းတဲ့ message နဲ့ app ကို ရပ်စေသင့်ပါတယ်။ `ConfigModule` က **schema** တစ်ခုကို လက်ခံပါတယ်။ Standard Schema library မှန်သမျှ အလုပ်လုပ်ပြီး Nest docs က Zod ကို အကြံပြုပါတယ်:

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

Environment variable တွေက အမြဲ string ပါ။ `z.coerce.number()` က `"3000"` ကို `3000` အဖြစ်၊ `z.stringbool()` က `"true"` ကို `true` အဖြစ် ပြောင်းပါတယ်။ `API_KEY` မပါရင် app က စဖို့ ငြင်းပါတယ်:

```
Error: Config validation error: API_KEY: Invalid input: expected string, received undefined
```

### registerAs နဲ့ namespace ခွဲထားတဲ့ config

ဆက်စပ်တဲ့ setting တွေကို `registerAs()` နဲ့ အုပ်စုဖွဲ့ပါ။ ရလဒ်က type အပြည့်အစုံနဲ့ inject လုပ်လို့ရတဲ့ provider တစ်ခုပါ:

<!-- check: file=src/config/database.config.ts -->
```ts
import { registerAs } from '@nestjs/config';

export const databaseConfig = registerAs('database', () => ({
  file: process.env.DB_FILE ?? 'tasks.sqlite',
  logging: process.env.DB_LOGGING === 'true',
}));
```

`registerAs` factory တွေက schema က validate လုပ်ပြီး `process.env` ကို ဖြည့်ပြီး**နောက်မှ** run တာမို့ schema ရဲ့ default တွေ ရှိနေပြီးသားပါ။

### Configuration ကို သုံးခြင်း

`ConfigModule.forRoot()` ကို root module ထဲမှာ `isGlobal: true` နဲ့ ထည့်ပါ၊ ဒါမှ module တိုင်းက `ConfigService` ကို inject လုပ်နိုင်ပါမယ်။ ပြီးရင် တခြား module တွေက `forRootAsync()` factory ထဲမှာ သူတို့ setting တွေကို ဖတ်ပါတယ်:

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

Class ထဲမှာ `ConfigService` ကို inject လုပ်ပါ။ `Env` type နဲ့ ဒုတိယ type argument အဖြစ် `true` ကို ပေးရင် `get()` က type-safe ဖြစ်ပါတယ်။ နာမည် စာလုံးပေါင်းမှားရင် compile error ဖြစ်ပြီး return type လည်း မှန်ပါတယ်:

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

`main.ts` ကလည်း port ကို အဲဒီနည်းနဲ့ပဲ ဖတ်ပါတယ်:

```ts
import { NestFactory } from '@nestjs/core';
import { ConfigService } from '@nestjs/config';
import { AppModule } from './app.module.js';
import type { Env } from './config/env.schema.js';

const app = await NestFactory.create(AppModule);
const config = app.get<ConfigService<Env, true>>(ConfigService);
await app.listen(config.get('PORT', { infer: true }));
```

::: tip Secret များ
`.env` ကို password လို ဆက်ဆံပါ: `.gitignore` ထဲ ထည့်ပါ။ Production မှာ တကယ့် environment variable တွေကို hosting platform ဒါမှမဟုတ် secrets manager ကနေ set လုပ်ပါ၊ commit လုပ်ထားတဲ့ file ကနေ ဘယ်တော့မှ မလုပ်ပါနဲ့။
:::

## Testing နည်းဗျူဟာ

| အမျိုးအစား | Test လုပ်တာ | အမြန်နှုန်း | ဥပမာ |
|---|---|---|---|
| **Unit** | function ဒါမှမဟုတ် class တစ်ခု၊ dependency တွေကို အတုနဲ့ အစားထိုး | millisecond | mock repository နဲ့ `TasksService` |
| **Integration** | တကယ့် အစိတ်အပိုင်း အများအပြား အတူတူ | မြန် | တကယ့် in-memory database နဲ့ service |
| **End-to-end (e2e)** | HTTP ကနေ app တစ်ခုလုံး | ပိုနှေး | supertest နဲ့ `POST /tasks` |

ကျန်းမာတဲ့ project မှာ unit test အများကြီး၊ integration test အတော်များများနဲ့ အရေးကြီးတဲ့ flow တွေအတွက် e2e test တွေ ရှိပါတယ်။ Tasks app သေးသေးလေး တစ်ခုအတွက် သုံးမျိုးလုံး ရေးကြည့်ရအောင်။

## App

Pure function တစ်ခုက business rule တစ်ခုကို ကိုင်ထားပါတယ်။ Nest လုံးဝ မလိုပါဘူး:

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

Entity နဲ့ test တွေက အစားထိုးနိုင်အောင် abstract class နောက်ကွယ်မှာ ထားတဲ့ `Mailer` provider:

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

## Unit test များ

**Pure function** က test လုပ်ရ အလွယ်ဆုံးပါ: ခေါ်ပြီး ရလဒ်ကို စစ်ပါ။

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

**Mock repository ပါတဲ့ service။** `getRepositoryToken(Task)` က `@InjectRepository(Task)` ရဲ့ နောက်ကွယ်က token ဖြစ်တာမို့ အဲဒီမှာ အတု တစ်ခု provide လုပ်လို့ရပါတယ်:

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

`mockResolvedValue(x)` က mock ကို `async` method လိုပဲ `x` ရဲ့ promise ကို ပြန်ပေးစေပါတယ်။

**Configuration schema** ကိုလည်း ဘာမှ မစဘဲ တိုက်ရိုက် test လုပ်လို့ရပါတယ်:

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

## Override နဲ့ end-to-end test များ

e2e test က တကယ့် (in-memory) database နဲ့ app တစ်ခုလုံးကို run ပေမဲ့ test တွေက တကယ့် email ဘယ်တော့မှ မပို့ရတာမို့ mailer ကို အစားထိုးပါတယ်။ **`overrideProvider()`** က app ထဲ ဘယ်နေရာမှာမဆို provider တစ်ခုကို အစားထိုးပါတယ်:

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

`NODE_ENV=test` နဲ့ schema လိုအပ်တဲ့ API key က ဘယ်ကလာတာလဲ? `ConfigModule.forRoot()` က `app.module.ts` ကို **import** လုပ်လိုက်တာနဲ့ environment ကို ဖတ်ပြီး အဲဒါက test ရဲ့ ဘယ်စာကြောင်းမှ မ run ခင် ဖြစ်ပါတယ်။ ဒါကြောင့် test environment ကို အရင်ဆုံး run တဲ့ Vitest config ထဲမှာ set လုပ်ပါတယ်:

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

## အသုံးဝင်တဲ့ test command များ

<!-- check: skip -->
```bash
npm test                          # unit tests once
npm run test:watch                # re-run tests on every save
npx vitest run src/tasks          # only tests under a folder
npx vitest run -t "sends one"     # only tests whose name matches
npm run test:cov                  # coverage report: which lines ran during the tests
npm run test:e2e                  # e2e tests
```

Coverage က test မလုပ်ရသေးတဲ့ code ကို ရှာဖို့ အသုံးဝင်တဲ့ လမ်းညွှန်ပါ၊ ဒါပေမဲ့ 100% coverage က ပန်းတိုင် မဟုတ်ပါဘူး။ စာကြောင်းတွေကို run ရုံသက်သက် test ထက် မှန်ကန်တဲ့ *အပြုအမူ* ကို စစ်တဲ့ test က ပိုတန်ဖိုးရှိပါတယ်။

## လေ့ကျင့်ခန်းများ

1. Schema ထဲမှာ မဖြစ်မနေ လိုတဲ့ `ADMIN_EMAIL` variable (မှန်ကန်တဲ့ email) ကို ထည့်ပြီး `TasksService.complete()` မှာ code ထဲ တိုက်ရိုက်ရေးထားတဲ့ address အစား လက်ခံသူအဖြစ် သုံးပါ။
2. `TasksService.list()` က repository ရဲ့ task တွေကို **စီပြီးသား** ပြန်ပေးကြောင်း စစ်တဲ့ unit test တစ်ခု ရေးပါ။
3. `POST /tasks/99/complete` က `404` ပြန်ပေးပြီး email မပို့ကြောင်း စစ်တဲ့ e2e test တစ်ခု ရေးပါ။
4. `MAX_OPEN_TASKS` setting (number၊ default `50`) ကို ထည့်ပါ။ မပြီးသေးတဲ့ task အဲဒီအရေအတွက် ရှိပြီးသားဆိုရင် `create()` က `ConflictException` ကို throw လုပ်ရပါမယ်။ Limit သေးသေး set လုပ်တဲ့ unit test နဲ့ test လုပ်ပါ။

## အဖြေများ

::: details အဖြေ ၁
`envSchema` ထဲ (Vitest config ရဲ့ `env` ထဲလည်း) `ADMIN_EMAIL: z.email()` ကို ထည့်ပါ။ ပြီးရင် `ConfigService` ကို inject လုပ်ပါ:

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

Unit test မှာ `{ provide: ConfigService, useValue: { get: () => 'admin@example.com' } }` ကို provide လုပ်ပါ။
:::

::: details အဖြေ ၂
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

::: details အဖြေ ၃
```ts
it('answers 404 for a missing task and sends nothing', async () => {
  const res = await request(app.getHttpServer()).post('/tasks/99/complete').expect(404);
  expect(res.body.message).toBe('Task 99 not found');
  expect(sent).toEqual([]);
});
```
:::

::: details အဖြေ ၄
Schema ထဲ `MAX_OPEN_TASKS: z.coerce.number().int().positive().default(50)` ကို ထည့်ပါ။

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

Unit test မှာ `ConfigService` ကို `{ get: () => 2 }` အဖြစ်၊ repository mock ကို `countBy: vi.fn().mockResolvedValue(2)` နဲ့ provide လုပ်ပြီး `service.create('x')` က `ConflictException` နဲ့ reject ဖြစ်မယ်လို့ မျှော်လင့်ပါ။
:::
