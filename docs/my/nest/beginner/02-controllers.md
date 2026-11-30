# Controller နဲ့ Routing

**Controller** က HTTP request တွေကို လက်ခံပြီး response ပြန်ပေးပါတယ်။ ဒီသင်ခန်းစာမှာ အသုံးများတဲ့ method ငါးခုလုံး — `GET`၊ `POST`၊ `PATCH`၊ `PUT` နဲ့ `DELETE` — ပါတဲ့ **Tasks API** သေးသေးလေး တစ်ခု တည်ဆောက်ပါမယ်။

## Route များ

`@Controller('tasks')` က class အတွက် **path prefix** ကို သတ်မှတ်ပါတယ်။ Method decorator တစ်ခုချင်းက path ရဲ့ ကျန်တဲ့အပိုင်းကို ထပ်ပေါင်းပါတယ်:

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

Method နာမည်က Nest အတွက် အရေးမကြီးပါဘူး: ဘယ် request က ဘယ် method ကို ရောက်မလဲဆိုတာ decorator တွေကပဲ ဆုံးဖြတ်ပါတယ်။ Method က ဘာလုပ်လဲ ပြောပြတဲ့ နာမည်ကို ရွေးပါ။

Boilerplate ကို ကိုယ်တိုင် ရိုက်မယ့်အစား CLI နဲ့ controller အသစ် generate လုပ်ပါ။ File နဲ့ သူ့ test ကို ဖန်တီးပြီး controller ကို `AppModule` ထဲ ထည့်ပေးပါတယ်:

<!-- check: skip -->
```bash
nest generate controller tasks      # short form: nest g co tasks
```

## Request ကို ဖတ်ခြင်း

Parameter decorator တွေက request ထဲက အပိုင်းတွေကို ဆွဲထုတ်ပေးပါတယ်:

| Decorator | ဖတ်တာ | Request ဥပမာ |
|---|---|---|
| `@Param('id')` | route parameter တစ်ခု | `GET /tasks/42` → `'42'` |
| `@Query('done')` | query string တန်ဖိုး တစ်ခု | `GET /tasks?done=true` → `'true'` |
| `@Query()` | query တန်ဖိုး အားလုံးကို object အဖြစ် | `{ done: 'true', page: '2' }` |
| `@Body()` | parse လုပ်ပြီးသား JSON body | `{ "title": "Buy rice" }` |
| `@Headers('user-agent')` | request header တစ်ခု | `'curl/8.5.0'` |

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

Route parameter နဲ့ query တန်ဖိုးတွေက အမြဲ **string** အဖြစ် ရောက်လာပါတယ်: `/tasks/42` က `42` မဟုတ်ဘဲ `'42'` ကို ပေးပါတယ်။ Number လိုချင်ရင် **pipe** ကို သုံးပါ။ `ParseIntPipe` က တန်ဖိုးကို ပြောင်းပေးပြီး number မဟုတ်ရင် `400 Bad Request` နဲ့ ဖြေပါတယ်:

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

Pipe တွေအကြောင်း [request pipeline သင်ခန်းစာ](../intermediate/02-request-pipeline) မှာ ပိုသင်ရပါမယ်။

## Response နဲ့ status code များ

Handler က ဘာပဲ ပြန်ပေးပေး response body ဖြစ်လာပါတယ်။ Object နဲ့ array တွေကို JSON အဖြစ် ပို့ပါတယ်။ Default status code က **200** ပါ၊ `POST` ကတော့ default **201 Created** ပါ။

Status code ကို `@HttpCode()` နဲ့ ပြောင်းပြီး header တွေကို `@Header()` နဲ့ ထည့်ပါ:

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

Handler တွေက `async` ဖြစ်ပြီး `Promise` ပြန်ပေးလို့ရပါတယ်။ Nest က response မပို့ခင် အဲဒါကို စောင့်ပါတယ်:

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

## Error များ

Error response ပို့ချင်ရင် Nest ရဲ့ HTTP exception တစ်ခုကို **throw** လုပ်ပါ။ Nest က ဖမ်းပြီး JSON ကို တည်ဆောက်ပေးပါတယ်:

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

ကိုယ့် code ထဲက လွတ်ထွက်သွားတဲ့ တခြား error မှန်သမျှ `500 Internal Server Error` ဖြစ်သွားပြီး အသေးစိတ်ကို server log မှာပဲ ရေးပါတယ်၊ client ဆီ ဘယ်တော့မှ မပို့ပါဘူး။

## Route အစီအစဉ်

Route တွေကို **ကြေညာထားတဲ့ အစီအစဉ်အတိုင်း** တိုက်စစ်ပါတယ်။ `today` လို ပုံသေ path က `:id` ရဲ့ **အရှေ့မှာ** ရှိရပါမယ်၊ မဟုတ်ရင် `:id` က အရင် ဖမ်းယူသွားပါတယ်:

<!-- check: skip -->
```ts
@Get(':id')    // ❌ GET /tasks/today matches here, with id = 'today'
findOne() {}

@Get('today')  // never reached
today() {}
```

## Tasks API

အားလုံး ပေါင်းစပ်ကြည့်ရအောင်။ လောလောဆယ် task တွေကို controller ထဲက array မှာ ထားပါမယ်၊ နောက်သင်ခန်းစာမှာ service ထဲ ရွှေ့ပါမယ်။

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

`Partial<...>` နဲ့ `Omit<...>` တွေက TypeScript helper type တွေပါ: `Omit<Task, 'id'>` က `id` မပါတဲ့ task ဖြစ်ပြီး `Partial` က field တိုင်းကို optional ဖြစ်စေပါတယ် — `PATCH` body ဆိုတာ အတိအကျ အဲဒါပါပဲ။

Controller ကို module ထဲ register လုပ်ပါ:

<!-- check: file=src/app.module.ts -->
```ts
import { Module } from '@nestjs/common';
import { TasksController } from './tasks.controller.js';

@Module({
  controllers: [TasksController],
})
export class AppModule {}
```

curl နဲ့ စမ်းကြည့်ပါ:

<!-- check: skip -->
```bash
curl localhost:3000/tasks
curl localhost:3000/tasks?done=false
curl -X POST localhost:3000/tasks -H 'Content-Type: application/json' -d '{"title":"Write tests"}'
curl -X PATCH localhost:3000/tasks/3 -H 'Content-Type: application/json' -d '{"done":true}'
curl -i -X DELETE localhost:3000/tasks/3      # HTTP/1.1 204 No Content
```

## API ကို end to end test လုပ်ခြင်း

**End-to-end (e2e) test** က တကယ့် app ကို memory ထဲမှာ စပြီး **supertest** နဲ့ တကယ့် HTTP request တွေ ပို့ပါတယ်။ Port ပေါ်မှာ ဘာမှ listen မလုပ်တာမို့ test တွေ မြန်ပြီး တပြိုင်နက် run လို့ရပါတယ်။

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

`beforeEach` က test တိုင်းအတွက် app အသစ် တည်ဆောက်တာမို့ test တိုင်း task နှစ်ခုတည်းနဲ့ စပြီး test တွေ တစ်ခုနဲ့တစ်ခု မထိခိုက်ပါဘူး။

## လေ့ကျင့်ခန်းများ

1. `{ total, done, open }` ကို ပြန်ပေးတဲ့ `GET /tasks/count` ကို ထည့်ပါ။ Class ထဲမှာ ဘယ်နေရာမှာ ထားရမလဲ?
2. `GET /tasks` မှာ `search` query parameter ထည့်ပါ: `GET /tasks?search=nest` က title ထဲမှာ `nest` ပါတဲ့ task တွေကို စာလုံးအကြီးအသေး မခွဲဘဲ ပြန်ပေးရပါမယ်။
3. လောလောဆယ် title အလွတ်နဲ့ `POST /tasks` လုပ်ရင် task တစ်ခု ဖန်တီးသွားပါတယ်။ အဲဒီအစား `title is required` message နဲ့ `BadRequestException` ကို throw လုပ်ပါ။
4. လေ့ကျင့်ခန်း ၃ အတွက် e2e test တစ်ခု ရေးပါ။

## အဖြေများ

::: details အဖြေ ၁
`@Get(':id')` ရဲ့ **အရှေ့မှာ** ရှိရပါမယ်၊ မဟုတ်ရင် `count` ကို id အဖြစ် ယူသွားပါတယ် (ပြီးတော့ `ParseIntPipe` က 400 နဲ့ ဖြေပါတယ်)။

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

::: details အဖြေ ၂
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

::: details အဖြေ ၃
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

[Validation သင်ခန်းစာ](../intermediate/01-validation) မှာ ဒီလို လက်ရေး စစ်ဆေးမှုတွေကို declarative စည်းမျဉ်းတွေနဲ့ အစားထိုးပါမယ်။
:::

::: details အဖြေ ၄
ဒီ test ကို `describe` block ထဲ ထည့်ပါ:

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
