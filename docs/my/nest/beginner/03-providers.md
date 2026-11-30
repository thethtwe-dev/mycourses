# Provider နဲ့ Dependency Injection

ပြီးခဲ့တဲ့ သင်ခန်းစာမှာ controller က အားလုံးကို လုပ်ခဲ့ပါတယ်: HTTP ကို ကိုင်တွယ်တာ *ရော* task တွေကို သိမ်းတာ *ရော*။ Demo အတွက် အလုပ်ဖြစ်ပေမဲ့ တာဝန်နှစ်ခုကို ရောနှောထားတာပါ။ Nest မှာ controller က ပါးလွှာနေသင့်ပါတယ်။ Request ကို ဖတ်၊ **service** ကို ခေါ်ပြီး ရလဒ်ကို ပြန်ပေးတာပဲ လုပ်ပါတယ်။ Logic နဲ့ data access ကို service က ကိုင်ထားပါတယ်။

## Service များ

Service ဆိုတာ `@Injectable()` နဲ့ မှတ်ထားတဲ့ class ပါ:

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

CLI နဲ့ generate လုပ်ပါ:

<!-- check: skip -->
```bash
nest g service tasks        # short form: nest g s tasks
```

## Dependency injection

Controller က service ကို `new` နဲ့ မဖန်တီးပါဘူး။ Constructor ထဲမှာ တစ်ခု **တောင်း** ပါတယ်:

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

App စတဲ့အခါ Nest က:

1. `TasksController` က `TasksService` လိုတယ်ဆိုတာ မြင်ပါတယ် (constructor ရဲ့ parameter type တွေကို ဖတ်ပါတယ်)၊
2. module ရဲ့ `providers` စာရင်းထဲမှာ `TasksService` ကို ရှာတွေ့ပါတယ်၊
3. `TasksService` **တစ်ခု** ဖန်တီးပြီး controller ကို ပေးပါတယ်။

ဒါကို **dependency injection (DI)** လို့ ခေါ်ပြီး Nest ရဲ့ DI system ကို **IoC container** လို့ ခေါ်ပါတယ် (inversion of control: object တွေကို ကိုယ်မဟုတ်ဘဲ framework က ဖန်တီးတယ်)။

ဘာလို့ ဒီလိုလုပ်တာလဲ?

- **မျှဝေခြင်း**: default အားဖြင့် provider တိုင်းက **singleton** ပါ။ `TasksService` ကို တောင်းတဲ့ class တိုင်း instance တစ်ခုတည်းကို ရတာမို့ task တွေကို အတူတူ မြင်ကြပါတယ်။
- **Testing**: test မှာ controller ကို *အတု* service ပေးလို့ရပါတယ်။ အောက်မှာ အတိအကျ အဲဒါ လုပ်ပါမယ်။
- **အစားထိုးခြင်း**: implementation တစ်ခု (ဥပမာ in-memory store ကို database နဲ့) ကို module ထဲက တစ်ကြောင်းပဲ ပြောင်းပြီး အစားထိုးလို့ရပါတယ်၊ အဲဒါကို သုံးတဲ့ class တွေကို မထိရပါဘူး။

Provider ကို module ရဲ့ `providers` array ထဲမှာ စာရင်းသွင်းထားရပါမယ်၊ မဟုတ်ရင် Nest က ဖန်တီးလို့ မရပါဘူး:

```
Nest can't resolve dependencies of the TasksController (?).
Please make sure that the argument TasksService at index [0] is available in the AppModule module.
```

`?` က Nest ရှာမတွေ့တဲ့ parameter ကို ပြပါတယ်။ Message အပြည့်အစုံမှာ ဖြစ်နိုင်တဲ့ ဖြေရှင်းနည်းတွေကိုလည်း ဖော်ပြထားပါတယ်။

ဒီ error တွေ့ရင် module ရဲ့ `providers` (နောက်သင်ခန်းစာပြီးရင် `imports` ကိုပါ) ကို စစ်ပါ။

## Custom provider များ

`providers: [TasksService]` လို့ ရေးတာက ဒါရဲ့ အတိုကောက်ပါ:

```ts
const provider = { provide: TasksService, useClass: TasksService };
```

`provide` က **token** ပါ: တခြားသူတွေ dependency ကို တောင်းတဲ့အခါ သုံးတဲ့ key ပါ။ ဒုတိယ property က တန်ဖိုးကို ဘယ်လို ဖန်တီးမလဲ ပြောပါတယ်။ ရွေးစရာ လေးမျိုး ရှိပါတယ်:

| Option | ပေးတာ | ပုံမှန် အသုံး |
|---|---|---|
| `useClass` | class တစ်ခုရဲ့ instance အသစ် | implementation ရွေးခြင်း၊ ဥပမာ test မှာ အတု |
| `useValue` | အသင့်လုပ်ပြီးသား တန်ဖိုး | constant၊ config object၊ mock |
| `useFactory` | function က ပြန်ပေးတဲ့ အရာ (`async` ဖြစ်လို့ရ) | တခြား provider ဒါမှမဟုတ် config ကနေ တည်ဆောက်တဲ့ တန်ဖိုး |
| `useExisting` | တခြား provider ကို ဒုတိယ token နဲ့ | alias |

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

Class token ကို type နဲ့တင် inject လုပ်လို့ရပေမဲ့ string token ကတော့ `@Inject()` လိုပါတယ်:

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

### Abstract class ကို token အဖြစ်

String token တွေကို စာလုံးပေါင်း မှားရလွယ်ပြီး ဘယ် type ပါလဲဆိုတာ TypeScript က မစစ်ပေးနိုင်ပါဘူး။ သပ်ရပ်တဲ့ အခြားနည်းက **abstract class** ပါ: ပုံသဏ္ဌာန်ကို ဖော်ပြပေး *ပြီး* token အဖြစ်လည်း သုံးလို့ရတာမို့ `@Inject()` မလိုပါဘူး။ ဒါက လက်ရှိအချိန်ပေါ် မူတည်တဲ့ code ကို test လုပ်ရလွယ်အောင် လုပ်ပေးတဲ့ clock တစ်ခုပါ:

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

App က ဘယ် clock ကို သုံးမလဲဆိုတာ module က ဆုံးဖြတ်ပါတယ်: `{ provide: Clock, useClass: SystemClock }`။ Test က အဲဒီအစား ပုံသေ clock တစ်ခု ပေးလို့ရပါတယ်။

## Service ပါတဲ့ Tasks API

ပြီးခဲ့တဲ့ သင်ခန်းစာက Tasks API ကို refactor လုပ်ကြရအောင်။ Task type ကို သူ့ file သီးသန့်ထဲ ထည့်ပါတယ်:

<!-- check: file=src/tasks/task.ts -->
```ts
export interface Task {
  id: number;
  title: string;
  done: boolean;
  createdAt: Date;
}
```

Service က data နဲ့ စည်းမျဉ်းတွေကို ပိုင်ပါတယ်။ `NotFoundException` ကို သူကိုယ်တိုင် throw လုပ်တာမို့ ခေါ်သူတိုင်း အပြုအမူ တူတူ ရပါတယ်:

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

အခု controller က HTTP နဲ့ service ကြား ဘာသာပြန်ပေးတာပဲ လုပ်ပါတော့တယ်:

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

Module က အားလုံးကို ချိတ်ဆက်ပေးပါတယ်:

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

## Service ကို unit test လုပ်ခြင်း

**Unit test** က class တစ်ခုကို သီးသန့် စစ်ပါတယ်။ `TasksService` ကို test လုပ်ဖို့ `useValue` နဲ့ ပုံသေ clock တစ်ခု ပေးပါ၊ ဒါမှ test ထဲက ရက်စွဲတွေ ဘယ်တော့မှ မပြောင်းပါဘူး:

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

## Mock နဲ့ controller ကို unit test လုပ်ခြင်း

Controller ကို တကယ့် service **မပါဘဲ** test လုပ်ဖို့ **mock** တစ်ခု ပေးပါ: method တွေက `vi.fn()` spy တွေ ဖြစ်တဲ့ object ပါ။ Spy က သူ့ကို ဘယ်လို ခေါ်ခဲ့လဲ မှတ်တမ်းတင်ပြီး ဘာပြန်ပေးမလဲ ကိုယ်က ဆုံးဖြတ်ပါတယ်:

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

`vi` က `describe` နဲ့ `expect` လိုပဲ Vitest ကနေ လာပါတယ်။ Jest project မှာ ဒီ code ကပဲ `jest.fn()` ကို သုံးပါတယ်။

## Provider scope

Provider အားလုံးနီးပါးက singleton ဖြစ်သင့်ပါတယ်: app တစ်ခုလုံးအတွက် instance တစ်ခု၊ startup မှာ ဖန်တီးတယ်။ Nest က တခြား scope နှစ်ခုကိုလည်း support လုပ်ပြီး `@Injectable({ scope: Scope.REQUEST })` ဒါမှမဟုတ် `Scope.TRANSIENT` နဲ့ သတ်မှတ်ပါတယ်:

| Scope | Instance များ |
|---|---|
| `DEFAULT` (singleton) | တစ်ခု၊ အားလုံး မျှသုံး |
| `REQUEST` | ဝင်လာတဲ့ request တိုင်းအတွက် အသစ်တစ်ခု |
| `TRANSIENT` | inject လုပ်တဲ့ class တိုင်းအတွက် အသစ်တစ်ခု |

Request-scoped provider တွေက ပိုနှေးပါတယ် (ပြီးတော့ သူ့အပေါ် မှီခိုတဲ့ အရာအားလုံးကိုပါ request-scoped ဖြစ်စေပါတယ်)၊ ဒါကြောင့် request တစ်ခုချင်းအလိုက် state တကယ်လိုမှပဲ သုံးပါ။

## လေ့ကျင့်ခန်းများ

1. `TasksService` မှာ `toggle(id)` ထည့်ပါ: `done` ကို ပြောင်းပြန်လှန်ပြီး task ကို ပြန်ပေးရပါမယ်။ `POST /tasks/:id/toggle` route တစ်ခု ထည့်ပါ။
2. `toggle` အတွက် နှစ်ခါ toggle လုပ်ပြီး ခေါ်တိုင်းပြီးနောက် `done` ကို စစ်တဲ့ unit test တစ်ခု ရေးပါ။
3. `next(): number` ပါတဲ့ abstract class `IdGenerator`၊ 1 ကနေ ရေတွက်တဲ့ `SequentialIdGenerator` တစ်ခု ဖန်တီးပြီး `TasksService` မှာ `nextId` အစား သုံးပါ။ Module ထဲ register လုပ်ပါ။
4. String token နဲ့ `100` တန်ဖိုးရှိတဲ့ `MAX_TASKS` ကို provide လုပ်ပြီး `TasksService` ထဲ inject လုပ်ပါ။ Limit ပြည့်သွားရင် `create` က `BadRequestException` ကို throw လုပ်အောင် လုပ်ပါ။

## အဖြေများ

::: details အဖြေ ၁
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

::: details အဖြေ ၂
```ts
it('toggles done', () => {
  const task = service.create('Read');
  expect(service.toggle(task.id).done).toBe(true);
  expect(service.toggle(task.id).done).toBe(false);
});
```
:::

::: details အဖြေ ၃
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

အခု test မှာ `{ provide: IdGenerator, useValue: { next: () => 42 } }` ကို ပေးလို့ရပါပြီ။
:::

::: details အဖြေ ၄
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

Token ကို constant (`MAX_TASKS`) အဖြစ် export လုပ်ထားရင် စာလုံးပေါင်းမှားတာက runtime မှာ "can't resolve dependencies" error ဖြစ်မယ့်အစား compile error ဖြစ်သွားပါတယ်။
:::
