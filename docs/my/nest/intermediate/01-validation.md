# Validation နဲ့ DTO များ

Client ပို့တာကို ဘယ်တော့မှ မယုံပါနဲ့။ Request body မှာ field တွေ ပျောက်နေတာ၊ type မှားနေတာ၊ string အရှည်ကြီးတွေ ပါလာတာ၊ ဒါမှမဟုတ် `"isAdmin": true` လို field အပိုတွေ ပါလာတာ ဖြစ်နိုင်ပါတယ်။ API တိုင်းက သူ့ input ကို **validate** လုပ်ပြီး input မှားရင် ရှင်းလင်းတဲ့ message နဲ့ `400 Bad Request` ကို ဖြေရပါမယ်။

Nest မှာ validate လုပ်နည်း နှစ်မျိုး ရှိပြီး နှစ်မျိုးလုံး တကယ့် project တွေမှာ အသုံးများပါတယ်:

1. `ValidationPipe` က စစ်ပေးတဲ့ **`class-validator` decorator ပါ DTO class များ**: ရှေးရိုးနည်းလမ်းဖြစ်ပြီး ရှိပြီးသား Nest app အများစုက သုံးပါတယ်။
2. `StandardSchemaValidationPipe` က စစ်ပေးတဲ့ **Zod** လို library ကနေ **schema များ**: Nest 12 မှာ အသစ်ပါ။

DTO ကနေ စပြီး နှစ်မျိုးလုံး သင်ရပါမယ်။

## DTO များ

**DTO** (Data Transfer Object) ဆိုတာ request တစ်ခုရဲ့ data ကို ဖော်ပြတဲ့ class ပါ။ သူ့ decorator တွေက validation စည်းမျဉ်းတွေ ဖြစ်ပါတယ်:

<!-- check: file=src/tasks/dto/create-task.dto.ts -->
```ts
import { Type } from 'class-transformer';
import {
  ArrayMaxSize, IsDate, IsIn, IsOptional, IsString, Length, MaxLength,
} from 'class-validator';

export const PRIORITIES = ['low', 'medium', 'high'] as const;
export type Priority = (typeof PRIORITIES)[number];

export class CreateTaskDto {
  @IsString()
  @Length(1, 100)
  title: string;

  @IsOptional()
  @IsIn(PRIORITIES)
  priority?: Priority;

  @IsOptional()
  @IsString({ each: true })          // every item must be a string
  @MaxLength(20, { each: true })
  @ArrayMaxSize(5)
  tags?: string[];

  @IsOptional()
  @Type(() => Date)                  // turn "2026-03-01" into a Date object
  @IsDate()
  dueDate?: Date;
}
```

Library နှစ်ခုကို အရင် install လုပ်ပါ။ Nest ရဲ့ အစိတ်အပိုင်း မဟုတ်ဘဲ သီးသန့် package တွေပါ:

<!-- check: skip -->
```bash
npm install class-validator class-transformer @nestjs/mapped-types
```

အသုံးဝင်ဆုံး decorator တချို့:

| Decorator | စစ်တာ |
|---|---|
| `@IsString()`၊ `@IsInt()`၊ `@IsNumber()`၊ `@IsBoolean()` | type |
| `@Length(min, max)`၊ `@MinLength()`၊ `@MaxLength()` | string အရှည် |
| `@Min()`၊ `@Max()`၊ `@IsPositive()` | number အပိုင်းအခြား |
| `@IsEmail()`၊ `@IsUrl()`၊ `@IsUUID()` | အသုံးများတဲ့ format တွေ |
| `@IsIn([...])`၊ `@IsEnum(Enum)` | စာရင်းထဲက တန်ဖိုး တစ်ခု |
| `@IsOptional()` | တန်ဖိုးက `undefined` ဒါမှမဟုတ် `null` ဖြစ်ရင် ကျန်တဲ့ စည်းမျဉ်းတွေကို ကျော် |
| `@ArrayMinSize()`၊ `@ArrayMaxSize()`၊ `{ each: true }` | array နဲ့ သူ့ item တွေ |
| `@ValidateNested()` + `@Type(() => Child)` | object ထဲက object |
| `@Matches(/regex/)` | pattern တစ်ခု |

## ValidationPipe

Decorator တွေ ကိုယ်တိုင်က ဘာမှ မလုပ်ပါဘူး။ **`ValidationPipe`** က run ပေးပါတယ်: type က DTO class ဖြစ်တဲ့ `@Body()`၊ `@Query()` ဒါမှမဟုတ် `@Param()` တိုင်းအတွက် JSON ကို အဲဒီ class ရဲ့ instance အဖြစ် ပြောင်းပြီး validate လုပ်ပါတယ်။ Route တိုင်း ကာကွယ်ထားနိုင်အောင် **global** အဖြစ် register လုပ်ပါ:

```ts
import { NestFactory } from '@nestjs/core';
import { ValidationPipe } from '@nestjs/common';
import { AppModule } from './app.module.js';

const app = await NestFactory.create(AppModule);
app.useGlobalPipes(
  new ValidationPipe({
    whitelist: true,              // remove properties that have no decorator
    forbidNonWhitelisted: true,   // ...or rather: reject the request with 400
    transform: true,              // give handlers real DTO instances, with converted types
  }),
);
await app.listen(3000);
```

`main.ts` ထဲက `useGlobalPipes()` မှာ ပြဿနာ တစ်ခု ရှိပါတယ်: e2e test တွေက `main.ts` မပါဘဲ app ကို တည်ဆောက်တာမို့ setup ကို ထပ်မလုပ်ရင် pipe ကို မရပါဘူး။ Pipe ကို အထူး `APP_PIPE` token နဲ့ provider အဖြစ် register လုပ်ရင် ဒါကို ရှောင်နိုင်ပါတယ်။ Pipe က module ရဲ့ အစိတ်အပိုင်း ဖြစ်သွားတာမို့ အဲဒီ module ကနေ တည်ဆောက်တဲ့ app တိုင်း — တကယ့် app ရော test app ရော — တူတူ validate လုပ်ပါတယ်:

<!-- check: file=src/app.module.ts -->
```ts
import { Module, StandardSchemaValidationPipe, ValidationPipe } from '@nestjs/common';
import { APP_PIPE } from '@nestjs/core';
import { TasksModule } from './tasks/tasks.module.js';

@Module({
  imports: [TasksModule],
  providers: [
    {
      provide: APP_PIPE,
      useValue: new ValidationPipe({ whitelist: true, forbidNonWhitelisted: true, transform: true }),
    },
    { provide: APP_PIPE, useClass: StandardSchemaValidationPipe },   // for Zod schemas, see below
  ],
})
export class AppModule {}
```

Pipe ရှိနေရင် မှားနေတဲ့ request က handler ဆီ ဘယ်တော့မှ မရောက်ပါဘူး:

```
POST /tasks
{ "title": "", "priority": "urgent", "isAdmin": true }

400 Bad Request
{
  "message": [
    "property isAdmin should not exist",
    "title must be longer than or equal to 1 characters",
    "priority must be one of the following values: low, medium, high"
  ],
  "error": "Bad Request",
  "statusCode": 400
}
```

Message တိုင်းက property နာမည်နဲ့ စပြီး message တွေကို စိတ်ကြိုက် ပြောင်းလို့ရပါတယ်: `@Length(1, 100, { message: 'title must be 1-100 characters' })`။

## Mapped type နဲ့ update DTO များ

`PATCH` အတွက် DTO မှာ field တွေ အတူတူပဲ ပါပြီး အားလုံး optional ဖြစ်ကာ `done` ပါ ထပ်ပါပါတယ်။ Class ကို ကူးမယ့်အစား `@nestjs/mapped-types` က `PartialType()` နဲ့ ဆင့်ပွားပါ။ Validation စည်းမျဉ်းအားလုံးကို ထိန်းထားပြီး field တိုင်းမှာ `@IsOptional()` ထည့်ပေးပါတယ်:

<!-- check: file=src/tasks/dto/update-task.dto.ts -->
```ts
import { PartialType } from '@nestjs/mapped-types';
import { IsBoolean, IsOptional } from 'class-validator';
import { CreateTaskDto } from './create-task.dto.js';

export class UpdateTaskDto extends PartialType(CreateTaskDto) {
  @IsOptional()
  @IsBoolean()
  done?: boolean;
}
```

| Helper | ရလဒ် |
|---|---|
| `PartialType(Dto)` | field အားလုံး optional |
| `PickType(Dto, ['title'])` | ဖော်ပြထားတဲ့ field တွေပဲ |
| `OmitType(Dto, ['tags'])` | ဖော်ပြထားတာတွေ မှလွဲ field အားလုံး |
| `IntersectionType(A, B)` | နှစ်ခုလုံးရဲ့ field တွေ |

ပေါင်းစပ်သုံးလို့လည်း ရပါတယ်: `PartialType(OmitType(CreateTaskDto, ['title']))`။

## Query string များကို validate လုပ်ခြင်း

Query တန်ဖိုးတွေက အမြဲ string ပါ။ `transform: true` နဲ့ `@Type(() => Number)` ရှိရင် pipe က ပြောင်းပေးပြီး parameter မပါရင် class ထဲက default တန်ဖိုးကို သုံးပါတယ်:

<!-- check: file=src/tasks/dto/list-tasks.query.ts -->
```ts
import { Transform, Type } from 'class-transformer';
import { IsBoolean, IsInt, IsOptional, Max, Min } from 'class-validator';

export class ListTasksQuery {
  @IsOptional()
  @Type(() => Number)
  @IsInt()
  @Min(1)
  page: number = 1;

  @IsOptional()
  @Type(() => Number)
  @IsInt()
  @Min(1)
  @Max(50)
  limit: number = 10;

  @IsOptional()
  @Transform(({ value }) => (value === 'true' ? true : value === 'false' ? false : value))
  @IsBoolean()
  done?: boolean;
}
```

`done` အတွက် ဘာလို့ `@Type(() => Boolean)` မသုံးတာလဲ? ဘာလို့လဲဆိုတော့ အဲဒါက JavaScript ရဲ့ `Boolean('false')` ကို သုံးမှာဖြစ်ပြီး အဲဒါက `true` ပါ: အလွတ်မဟုတ်တဲ့ string မှန်သမျှ truthy ဖြစ်ပါတယ်။ အပေါ်က `@Transform()` က `true` နဲ့ `false` string အတိအကျကိုပဲ လက်ခံပြီး တခြားဟာတွေကို `@IsBoolean()` ငြင်းပယ်ဖို့ ချန်ထားပါတယ်။

## တန်ဖိုး တစ်ခုချင်းအတွက် built-in pipe များ

Parameter တစ်ခုတည်းအတွက်ဆိုရင် DTO ထက် built-in pipe က မကြာခဏ ပိုရိုးရှင်းပါတယ်:

```ts
import {
  Controller, DefaultValuePipe, Get, Param, ParseBoolPipe, ParseEnumPipe, ParseIntPipe,
  ParseUUIDPipe, Query,
} from '@nestjs/common';

enum Sort { Newest = 'newest', Oldest = 'oldest' }

@Controller('examples')
export class ExamplesController {
  @Get(':uuid')
  byUuid(
    @Param('uuid', ParseUUIDPipe) uuid: string,
    @Query('archived', new DefaultValuePipe(false), ParseBoolPipe) archived: boolean,
    @Query('sort', new DefaultValuePipe(Sort.Newest), new ParseEnumPipe(Sort)) sort: Sort,
    @Query('limit', new DefaultValuePipe(10), ParseIntPipe) limit: number,
  ) {
    return { uuid, archived, sort, limit };
  }
}
```

Pipe တွေက ဘယ်ကနေ ညာကို run ပါတယ်: `DefaultValuePipe` က ပျောက်နေတဲ့ တန်ဖိုးကို ဖြည့်ပြီးမှ parse pipe က ပြောင်းပါတယ်။

## Zod နဲ့ schema validation

Nest 12 က **Standard Schema** ကိုလည်း နားလည်ပါတယ်၊ Zod၊ Valibot နဲ့ ArkType အားလုံး implement လုပ်ထားတဲ့ ဘုံ interface ပါ။ စည်းမျဉ်းတွေကို decorator ပါတဲ့ class အစား schema object အဖြစ် ရေးပြီး TypeScript type ကို schema ကနေ `z.infer` နဲ့ ထုတ်ယူတာမို့ စည်းမျဉ်းနဲ့ type က ဘယ်တော့မှ မကွဲလွဲပါဘူး။

Schema ကို parameter decorator ထဲမှာ ပေးပါ: `@Body({ schema })`။ Decorator က schema ကို *ကပ်ပေးရုံ* ပါပဲ၊ `AppModule` မှာ register လုပ်ထားတဲ့ `StandardSchemaValidationPipe` က စစ်ပေးပါတယ်။

<!-- check: file=src/tasks/dto/bulk-create.schema.ts -->
```ts
import { z } from 'zod';

export const bulkCreateSchema = z.object({
  titles: z.array(z.string().trim().min(1).max(100)).min(1).max(20),
});

export type BulkCreate = z.infer<typeof bulkCreateSchema>;   // { titles: string[] }
```

Zod ရဲ့ `.trim()` က စစ်ရုံတင်မကဘဲ တန်ဖိုးကို ပြောင်းပါတယ်: handler က trim လုပ်ပြီးသား title တွေကို ရပါတယ်။ စစ်ဆေးမှု မအောင်ရင်လည်း `400` နဲ့ ဖြေပါတယ်:

```json
{ "message": ["titles: Too small: expected array to have >=1 items"], "error": "Bad Request", "statusCode": 400 }
```

ဘယ်ဟာ သုံးသင့်လဲ? ရှိပြီးသား project မှာဆိုရင် သူလုပ်ထားပြီးသားအတိုင်း လိုက်ပါ။ Project အသစ်အတွက် နှစ်မျိုးလုံး အဆင်ပြေပါတယ်: DTO class တွေက နောက်ပိုင်းမှာ တွေ့ရမယ့် Swagger plugin နဲ့ ကောင်းကောင်း တွဲအလုပ်လုပ်ပြီး Zod schema တွေကတော့ decorator မလိုဘဲ TypeScript frontend နဲ့ မျှသုံးလို့ရပါတယ်။

## Validation ပါတဲ့ Tasks API

အခု service က DTO တွေနဲ့ အလုပ်လုပ်ပါတယ်:

<!-- check: file=src/tasks/tasks.service.ts -->
```ts
import { Injectable, NotFoundException } from '@nestjs/common';
import { CreateTaskDto, Priority } from './dto/create-task.dto.js';
import { ListTasksQuery } from './dto/list-tasks.query.js';
import { UpdateTaskDto } from './dto/update-task.dto.js';

export interface Task {
  id: number;
  title: string;
  priority: Priority;
  tags: string[];
  dueDate: Date | null;
  done: boolean;
}

@Injectable()
export class TasksService {
  private tasks: Task[] = [];
  private nextId = 1;

  findAll({ page, limit, done }: ListTasksQuery) {
    const matching = done === undefined ? this.tasks : this.tasks.filter((t) => t.done === done);
    const start = (page - 1) * limit;
    return { items: matching.slice(start, start + limit), total: matching.length, page, limit };
  }

  findOne(id: number): Task {
    const task = this.tasks.find((t) => t.id === id);
    if (!task) throw new NotFoundException(`Task ${id} not found`);
    return task;
  }

  create(dto: CreateTaskDto): Task {
    const task: Task = {
      id: this.nextId++,
      title: dto.title,
      priority: dto.priority ?? 'medium',
      tags: dto.tags ?? [],
      dueDate: dto.dueDate ?? null,
      done: false,
    };
    this.tasks.push(task);
    return task;
  }

  update(id: number, dto: UpdateTaskDto): Task {
    const task = this.findOne(id);
    Object.assign(task, dto);
    return task;
  }
}
```

Controller က DTO type တွေကို ကြေညာပြီး ကျန်တာကို global pipe တွေက လုပ်ပေးပါတယ်:

<!-- check: file=src/tasks/tasks.controller.ts -->
```ts
import { Body, Controller, Get, Param, ParseIntPipe, Patch, Post, Query } from '@nestjs/common';
import { type BulkCreate, bulkCreateSchema } from './dto/bulk-create.schema.js';
import { CreateTaskDto } from './dto/create-task.dto.js';
import { ListTasksQuery } from './dto/list-tasks.query.js';
import { UpdateTaskDto } from './dto/update-task.dto.js';
import { TasksService } from './tasks.service.js';

@Controller('tasks')
export class TasksController {
  constructor(private readonly tasksService: TasksService) {}

  @Get()
  findAll(@Query() query: ListTasksQuery) {
    return this.tasksService.findAll(query);
  }

  @Post()
  create(@Body() dto: CreateTaskDto) {
    return this.tasksService.create(dto);
  }

  @Post('bulk')
  bulkCreate(@Body({ schema: bulkCreateSchema }) body: BulkCreate) {
    return body.titles.map((title) => this.tasksService.create({ title }));
  }

  @Patch(':id')
  update(@Param('id', ParseIntPipe) id: number, @Body() dto: UpdateTaskDto) {
    return this.tasksService.update(id, dto);
  }
}
```

`import { type BulkCreate, ... }` က `BulkCreate` ကို type-only import အဖြစ် မှတ်ပါတယ်။ `BulkCreate` က class မဟုတ်ဘဲ type ဖြစ်ပြီး project ရဲ့ `isolatedModules` setting က decorator ပါတဲ့ signature ထဲမှာ ပေါ်တဲ့ type တွေကို ဒီလို import လုပ်ဖို့ လိုအပ်လို့ပါ။

<!-- check: file=src/tasks/tasks.module.ts -->
```ts
import { Module } from '@nestjs/common';
import { TasksController } from './tasks.controller.js';
import { TasksService } from './tasks.service.js';

@Module({
  controllers: [TasksController],
  providers: [TasksService],
})
export class TasksModule {}
```

## Validation ကို test လုပ်ခြင်း

Validation စည်းမျဉ်းတွေက test လုပ်ထိုက်ပါတယ်: အောက်က test တစ်ခုချင်းက မှားနေတဲ့ input တစ်မျိုးကို ပို့ပြီး အဖြေကို စစ်ပါတယ်။

<!-- check: file=test/validation.e2e-spec.ts -->
```ts
import { Test } from '@nestjs/testing';
import { INestApplication } from '@nestjs/common';
import request from 'supertest';
import { App } from 'supertest/types.js';
import { AppModule } from '../src/app.module.js';

describe('Validation (e2e)', () => {
  let app: INestApplication<App>;

  beforeEach(async () => {
    const moduleRef = await Test.createTestingModule({ imports: [AppModule] }).compile();
    app = moduleRef.createNestApplication();
    await app.init();
  });

  afterEach(async () => {
    await app.close();
  });

  const post = (body: object) => request(app.getHttpServer()).post('/tasks').send(body);

  it('creates a task with defaults and converted types', async () => {
    const res = await post({ title: 'Plan the trip', tags: ['travel'], dueDate: '2026-03-01' }).expect(201);
    expect(res.body).toEqual({
      id: 1, title: 'Plan the trip', priority: 'medium', tags: ['travel'],
      dueDate: '2026-03-01T00:00:00.000Z', done: false,
    });
  });

  it('lists every problem in the body', async () => {
    const res = await post({ title: '', priority: 'urgent', isAdmin: true }).expect(400);
    expect(res.body.message).toEqual([
      'property isAdmin should not exist',
      'title must be longer than or equal to 1 characters',
      'priority must be one of the following values: low, medium, high',
    ]);
  });

  it('checks every item of an array', async () => {
    const res = await post({ title: 'x', tags: ['ok', 42] }).expect(400);
    expect(res.body.message).toContain('each value in tags must be a string');
  });

  it('converts and checks query strings', async () => {
    await post({ title: 'one' });
    await post({ title: 'two' });
    await request(app.getHttpServer()).patch('/tasks/2').send({ done: true }).expect(200);

    const res = await request(app.getHttpServer()).get('/tasks?done=false&limit=5').expect(200);
    expect(res.body).toMatchObject({ total: 1, page: 1, limit: 5 });
    expect(res.body.items[0].title).toBe('one');

    const bad = await request(app.getHttpServer()).get('/tasks?limit=500&done=maybe').expect(400);
    expect(bad.body.message).toEqual(['limit must not be greater than 50', 'done must be a boolean value']);
  });

  it('validates the Zod schema and uses its output', async () => {
    const res = await request(app.getHttpServer())
      .post('/tasks/bulk')
      .send({ titles: ['  wash   ', 'cook'] })
      .expect(201);
    expect(res.body.map((t: { title: string }) => t.title)).toEqual(['wash', 'cook']);

    const bad = await request(app.getHttpServer()).post('/tasks/bulk').send({ titles: [] }).expect(400);
    expect(bad.body.message).toEqual(['titles: Too small: expected array to have >=1 items']);
  });
});
```

## လေ့ကျင့်ခန်းများ

1. `CreateTaskDto` မှာ optional `description` ကို ထည့်ပါ: အများဆုံး စာလုံး 500 ရှိတဲ့ string ပါ။
2. `name` (စာလုံး 2–50)၊ `email` (မှန်ကန်တဲ့ email) နဲ့ `age` (13 ကနေ 120 အထိ optional integer) ပါတဲ့ `CreateUserDto` ကို ဖန်တီးပါ။
3. `PUT` အတွက် `ReplaceTaskDto` ကို ဖန်တီးပါ၊ `tags` မှလွဲ `CreateTaskDto` ရဲ့ field အားလုံးနဲ့ မဖြစ်မနေ လိုတဲ့ `done` ပါရပါမယ်။
4. လေ့ကျင့်ခန်း ၂ က `CreateUserDto` စည်းမျဉ်းတွေကို Zod schema အဖြစ် ရေးပြီး အဲဒါကို သုံးတဲ့ `POST /users` route တစ်ခု ရေးပါ။

## အဖြေများ

::: details အဖြေ ၁
```ts
import { IsOptional, IsString, MaxLength } from 'class-validator';

export class CreateTaskDto {
  // ...the existing fields

  @IsOptional()
  @IsString()
  @MaxLength(500)
  description?: string;
}
```
:::

::: details အဖြေ ၂
```ts
import { IsEmail, IsInt, IsOptional, IsString, Length, Max, Min } from 'class-validator';

export class CreateUserDto {
  @IsString()
  @Length(2, 50)
  name: string;

  @IsEmail()
  email: string;

  @IsOptional()
  @IsInt()
  @Min(13)
  @Max(120)
  age?: number;
}
```

`@IsInt()` က JSON body ထဲက `"25"` (string) ကို ငြင်းပယ်ပါတယ်။ အဲဒါက လိုချင်တဲ့အတိုင်းပါ: JSON မှာ တကယ့် number တွေ ရှိတာမို့ string ပို့တဲ့ client မှာ bug ရှိနေတာပါ။
:::

::: details အဖြေ ၃
```ts
import { OmitType } from '@nestjs/mapped-types';
import { IsBoolean } from 'class-validator';
import { CreateTaskDto } from './create-task.dto.js';

export class ReplaceTaskDto extends OmitType(CreateTaskDto, ['tags'] as const) {
  @IsBoolean()
  done: boolean;
}
```
:::

::: details အဖြေ ၄
```ts
import { Body, Controller, Post } from '@nestjs/common';
import { z } from 'zod';

export const createUserSchema = z.object({
  name: z.string().min(2).max(50),
  email: z.email(),
  age: z.number().int().min(13).max(120).optional(),
});

export type CreateUser = z.infer<typeof createUserSchema>;

@Controller('users')
export class UsersController {
  @Post()
  create(@Body({ schema: createUserSchema }) body: CreateUser) {
    return body;
  }
}
```

`z.email()` က Zod 4 ရဲ့ email စစ်ဆေးမှုပါ (Zod 3 မှာ `z.string().email()` လို့ ရေးခဲ့ပါတယ်)။
:::
