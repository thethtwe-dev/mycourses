# Module များ

အခုထိ အားလုံးက `AppModule` ထဲမှာ ရှိခဲ့ပါတယ်။ တကယ့် app မှာ feature အများကြီး (user၊ task၊ ငွေပေးချေမှု၊ notification) ရှိပြီး အားလုံးကို module တစ်ခုတည်းထဲ ထည့်ရင် မြန်မြန် ရှုပ်ထွေးလာပါတယ်။ **Module** တွေက app ကို feature တွေအဖြစ် ခွဲပေးပြီး တစ်ခုချင်းမှာ ကိုယ်ပိုင် controller နဲ့ provider တွေ ရှိပါတယ်။

## Feature module များ

Module ဆိုတာ `@Module()` ပါတဲ့ class ပါ။ စာရင်း လေးခု ရှိပါတယ်:

| Property | အဓိပ္ပာယ် |
|---|---|
| `controllers` | ဒီ module နဲ့ သက်ဆိုင်တဲ့ controller တွေ |
| `providers` | ဒီ module အတွက် Nest က ဖန်တီးတဲ့ provider တွေ |
| `exports` | **တခြား** module တွေ သုံးခွင့်ရှိတဲ့ provider တွေ |
| `imports` | ဒီ module လိုအပ်တဲ့ export လုပ်ထားသော provider တွေ ပိုင်တဲ့ တခြား module တွေ |

Default အားဖြင့် provider တွေက **သူ့ module အတွက်ပဲ သီးသန့်** ပါ။ `TasksService` က `UsersService` ကို လိုရင် `UsersModule` က အဲဒါကို **export** လုပ်ရပြီး `TasksModule` က `UsersModule` ကို **import** လုပ်ရပါမယ်:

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

CLI က module ကို ဖန်တီးပြီး `AppModule` ထဲ register လုပ်ပေးပါတယ်:

<!-- check: skip -->
```bash
nest g module users
nest g controller users
nest g service users
# or all at once, with CRUD boilerplate:
nest g resource users
```

စည်းမျဉ်းကောင်း တစ်ခု: **feature တစ်ခုကို module တစ်ခု**၊ သူ့ folder သီးသန့်နဲ့:

```
src/
├── app.module.ts
├── common/          # shared helpers (CommonModule)
├── users/           # users.module.ts, users.controller.ts, users.service.ts
└── tasks/           # tasks.module.ts, tasks.controller.ts, tasks.service.ts
```

## Users feature

Task တစ်ခုမှာ **assignee** (တာဝန်ယူသူ) ရှိနိုင်အောင် Tasks API ထဲ user တွေ ထည့်ကြရအောင်။ Users module က user တွေကို ပိုင်ပြီး သူ့ service ကို export လုပ်ပါတယ်:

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

## Shared နဲ့ global module များ

ပြီးခဲ့တဲ့ သင်ခန်းစာက `Clock` လို provider တချို့ကို နေရာတိုင်းနီးပါး လိုပါတယ်။ အဲဒါတွေကို **shared module** ထဲ ထည့်ပြီး export လုပ်ပါ:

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

`@Global()` ထည့်လိုက်ရင် `CommonModule` ကို အကြိမ်တိုင်း import မလုပ်ဘဲ export တွေကို module **တိုင်း** မှာ သုံးလို့ရပါတယ်:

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

`@Global()` ကို ချင့်ချိန်ပြီး သုံးပါ။ ရှင်းရှင်းလင်းလင်း `imports` လုပ်ထားရင် ဘယ် feature က ဘယ် feature ပေါ် မှီခိုလဲ မြင်ရပြီး app ကြီးလာတဲ့အခါ အဲဒါက တန်ဖိုးရှိပါတယ်။ Global module တွေက app တစ်ခုလုံးအတွက် တကယ့် အခြေခံတွေ — config၊ logging၊ database connection — အတွက်ပါ။

## Dynamic module များ

Module တချို့က **option** တွေ လိုပါတယ်: database module က connection URL လိုပြီး mail module က ပို့သူ address လိုပါတယ်။ ဒီလို module တွေမှာ ထုံးစံအရ `forRoot()` လို့ နာမည်ပေးထားတဲ့ static method တစ်ခု ရှိပြီး **dynamic module** ကို ပြန်ပေးပါတယ်: ပုံမှန် module property တွေကို runtime မှာ တည်ဆောက်ထားတာပါ။

ဒါက notification module သေးသေးလေး တစ်ခုပါ။ Option တွေကို token တစ်ခုအောက်မှာ provide လုပ်ထားလို့ service က inject လုပ်နိုင်ပါတယ်:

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

ဒီ course ရဲ့ နောက်ပိုင်းမှာ official dynamic module အများကြီး သုံးရပါမယ်: `ConfigModule.forRoot()`၊ `TypeOrmModule.forRoot()`၊ `JwtModule.register()`။ ထုံးစံက app တစ်ခုလုံးအတွက် တစ်ကြိမ်တည်း setup လုပ်ဖို့ `forRoot()`၊ module တစ်ခုချင်းအလိုက် ထပ်ထည့်ဖို့ `forFeature()` ပါ။

## Tasks feature

အခု `TasksService` က module သုံးခုကနေ provider သုံးခုကို inject လုပ်ပါတယ်:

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

`TasksModule` က `UsersModule` ကို import လုပ်ပါတယ်။ `CommonModule` နဲ့ `NotificationsModule` တွေက global ဖြစ်လို့ import မလုပ်ပါဘူး:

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

အခု root module က feature တွေကို စုစည်းပေးရုံပါပဲ။ သူ့ကိုယ်ပိုင် controller ဒါမှမဟုတ် provider မရှိပါဘူး:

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

## App တစ်ခုလုံးကို test လုပ်ခြင်း

e2e test က `AppModule` ကို boot လုပ်တာမို့ module လေးခုလုံးရဲ့ ချိတ်ဆက်မှုကို စစ်ပါတယ်။ `app.get()` က app ထဲက ဘယ် provider ကိုမဆို ပြန်ပေးတာမို့ "ပို့ခဲ့တဲ့" notification တွေကို test က ကြည့်လို့ရပါတယ်:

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

## Lifecycle hook များ

Provider တစ်ခုက hook interface ကို implement လုပ်ပြီး app စတဲ့အခါ ဒါမှမဟုတ် ရပ်တဲ့အခါ code run လို့ရပါတယ်:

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

| Hook | Run တဲ့အချိန် |
|---|---|
| `onModuleInit()` | module ရဲ့ provider တွေ ဖန်တီးပြီးနောက် |
| `onApplicationBootstrap()` | module အားလုံး initialise လုပ်ပြီးနောက်၊ listen မလုပ်ခင် |
| `onModuleDestroy()`၊ `beforeApplicationShutdown()`၊ `onApplicationShutdown()` | app ပိတ်တဲ့အခါ |

Hook တွေက `async` ဖြစ်လို့ရပြီး Nest က စောင့်ပါတယ်။ `main.ts` မှာ `app.enableShutdownHooks()` ကို ခေါ်ထားမှသာ `Ctrl+C` ဒါမှမဟုတ် `docker stop` မှာ shutdown hook တွေ run ပါတယ်။

## Circular dependency များ

`UsersModule` က `TasksModule` ကို import လုပ်ပြီး `TasksModule` ကလည်း `UsersModule` ကို import လုပ်ရင် ဘယ်ဟာကို အရင် ဖန်တီးရမလဲ Nest က မဆုံးဖြတ်နိုင်ပါဘူး။ `forwardRef(() => UsersModule)` နဲ့ ကျော်လွှားလို့ရပေမဲ့ စက်ဝိုင်းဖြစ်နေတာက ဒီဇိုင်းကို ပြန်ကြည့်ဖို့ လိုတယ်ဆိုတဲ့ လက္ခဏာ ဖြစ်တတ်ပါတယ်။ မကြာခဏ မျှသုံးတဲ့အပိုင်းက နှစ်ခုလုံး import လုပ်တဲ့ တတိယ module ထဲမှာ ရှိသင့်ပါတယ်။

## လေ့ကျင့်ခန်းများ

1. User တစ်ယောက်ကို assign လုပ်ထားတဲ့ task တွေကို ပြန်ပေးတဲ့ `GET /users/:id/tasks` ကို ထည့်ပါ။ Route က ဘယ် module နဲ့ သက်ဆိုင်လဲ၊ ဘာကို import ဒါမှမဟုတ် export လုပ်ရမလဲ?
2. `NotificationsModule.forRoot()` က ပို့သူရဲ့ အရှေ့မှာ ထည့်မယ့် optional `prefix` (default `'📣'`) ကို လက်ခံအောင် လုပ်ပါ: `📣 [Tasks App] ...`။
3. `NotificationsModule` က global ဖြစ်ပါတယ်။ `global: true` ကို ဖယ်လိုက်ပါ။ ဘာပျက်သွားလဲ၊ ဘယ်လို ပြင်မလဲ?
4. အတု `UsersService` (`exists` က `true` ပြန်ပေး၊ `findOne` က user တစ်ယောက် ပြန်ပေး) ကို provide လုပ်ပြီး `create` က `notifications.notify` ကို တစ်ကြိမ် ခေါ်တာကို စစ်တဲ့ `TasksService` unit test တစ်ခု ရေးပါ။

## အဖြေများ

::: details အဖြေ ၁
Route ကို **tasks** feature ထဲမှာ `TasksController` ထဲက `GET /users/:id/tasks` အဖြစ်၊ ဒါမှမဟုတ် `TasksModule` ထဲက `UserTasksController` အသစ်မှာ ထားပါ။ Task တွေအကြောင်း ဖြစ်ပြီး `TasksModule` က `UsersModule` ကို import လုပ်ပြီးသားပါ။ `UsersModule` ထဲ ထည့်ရင် `UsersModule` က `TasksModule` ကို import လုပ်ရမှာမို့ circular dependency ဖြစ်ပါတယ်။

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

`UserTasksController` ကို `TasksModule` ရဲ့ `controllers` ထဲ ထည့်ပါ။ မသိတဲ့ user အတွက် `404` နဲ့ ဖြေချင်ရင် `usersService.findOne(userId)` ကို အရင် ခေါ်ပါ။
:::

::: details အဖြေ ၂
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

::: details အဖြေ ၃
App စလို့ မရတော့ပါဘူး: `Nest can't resolve dependencies of the TasksService (UsersService, Clock, ?)`။ `TasksModule` က `NotificationsService` ကို မမြင်ရတော့ပါဘူး။ `TasksModule` ထဲမှာ `NotificationsModule.forRoot(...)` ကို import လုပ်ရင် အလုပ်ဖြစ်ပေမဲ့ option အစုံ **ဒုတိယ** တစ်ခုနဲ့ service ဒုတိယ တစ်ခု ဖန်တီးသွားပါလိမ့်မယ်။ ပုံမှန် ဖြေရှင်းနည်းက `forRoot()` ကို တစ်ကြိမ်ပဲ ခေါ်ပြီး configure လုပ်ပြီးသား module ကို export လုပ်ထားတာပါ:

```ts
import { Module } from '@nestjs/common';

// notifications/notifications.config.ts — configured once
export const ConfiguredNotifications = NotificationsModule.forRoot({ sender: 'Tasks App' });

@Module({
  imports: [ConfiguredNotifications],     // in TasksModule (and AppModule)
})
export class TasksModule {}
```

Nest က အဲဒါ dynamic module တစ်ခုတည်း ဖြစ်တယ်ဆိုတာ သိပြီး တစ်ကြိမ်ပဲ ဖန်တီးပါတယ်။ ဒီလို app တစ်ခုလုံးသုံး service တွေအတွက်တော့ `global: true` က ပိုရိုးရှင်းတဲ့ ရွေးချယ်မှုပါ။
:::

::: details အဖြေ ၄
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
