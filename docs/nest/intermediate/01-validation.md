# Validation & DTOs

Never trust what a client sends. A request body might miss fields, have wrong types, contain huge strings, or carry extra fields such as `"isAdmin": true`. Every API needs to **validate** its input, and to answer `400 Bad Request` with a clear message when the input is wrong.

Nest offers two ways to validate, and both are common in real projects:

1. **DTO classes with `class-validator` decorators** checked by `ValidationPipe`: the classic way, used by most existing Nest apps.
2. **Schemas** from a library such as **Zod**, checked by `StandardSchemaValidationPipe`: new in Nest 12.

You'll learn both, starting with DTOs.

## DTOs

A **DTO** (Data Transfer Object) is a class that describes the data of one request. Its decorators are the validation rules:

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

Install the two libraries first. They're separate packages, not part of Nest:

<!-- check: skip -->
```bash
npm install class-validator class-transformer @nestjs/mapped-types
```

Some of the most useful decorators:

| Decorator | Checks |
|---|---|
| `@IsString()`, `@IsInt()`, `@IsNumber()`, `@IsBoolean()` | the type |
| `@Length(min, max)`, `@MinLength()`, `@MaxLength()` | string length |
| `@Min()`, `@Max()`, `@IsPositive()` | number range |
| `@IsEmail()`, `@IsUrl()`, `@IsUUID()` | common formats |
| `@IsIn([...])`, `@IsEnum(Enum)` | one of a list of values |
| `@IsOptional()` | skip the other rules when the value is `undefined` or `null` |
| `@ArrayMinSize()`, `@ArrayMaxSize()`, `{ each: true }` | arrays and their items |
| `@ValidateNested()` + `@Type(() => Child)` | an object inside the object |
| `@Matches(/regex/)` | a pattern |

## ValidationPipe

The decorators do nothing on their own. **`ValidationPipe`** runs them: for every `@Body()`, `@Query()` or `@Param()` whose type is a DTO class, it turns the JSON into an instance of that class and validates it. Register it **globally**, so every route is protected:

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

`useGlobalPipes()` in `main.ts` has one catch: e2e tests build the app without `main.ts`, so they don't get the pipe unless you repeat the setup. Registering the pipe as a provider with the special `APP_PIPE` token avoids that. The pipe becomes part of the module, so every app built from it, the real one and the test one, validates the same way:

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

With the pipe in place, a bad request never reaches your handler:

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

Every message starts with the property name, and the messages can be customised: `@Length(1, 100, { message: 'title must be 1-100 characters' })`.

## Update DTOs with mapped types

The DTO for `PATCH` has the same fields, all optional, plus `done`. Instead of copying the class, derive it with `PartialType()` from `@nestjs/mapped-types`. It keeps all the validation rules and adds `@IsOptional()` to each field:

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

| Helper | Result |
|---|---|
| `PartialType(Dto)` | all fields optional |
| `PickType(Dto, ['title'])` | only the listed fields |
| `OmitType(Dto, ['tags'])` | all fields except the listed ones |
| `IntersectionType(A, B)` | the fields of both |

They can be combined: `PartialType(OmitType(CreateTaskDto, ['title']))`.

## Validating query strings

Query values are always strings. With `transform: true` and `@Type(() => Number)`, the pipe converts them, and a default value in the class is used when the parameter is missing:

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

Why not `@Type(() => Boolean)` for `done`? Because it would use JavaScript's `Boolean('false')`, which is `true`: any non-empty string is truthy. The `@Transform()` above only accepts the exact strings `true` and `false`, and leaves anything else for `@IsBoolean()` to reject.

## Built-in pipes for single values

For a single parameter, a built-in pipe is often simpler than a DTO:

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

Pipes run left to right: `DefaultValuePipe` fills in a missing value, then the parse pipe converts it.

## Schema validation with Zod

Nest 12 also understands **Standard Schema**, a common interface that Zod, Valibot and ArkType all implement. You write the rules as a schema object instead of a decorated class, and the TypeScript type comes from the schema with `z.infer`, so the rules and the type can never drift apart.

Pass the schema in the parameter decorator: `@Body({ schema })`. The decorator only *attaches* the schema; the `StandardSchemaValidationPipe` registered in `AppModule` does the checking.

<!-- check: file=src/tasks/dto/bulk-create.schema.ts -->
```ts
import { z } from 'zod';

export const bulkCreateSchema = z.object({
  titles: z.array(z.string().trim().min(1).max(100)).min(1).max(20),
});

export type BulkCreate = z.infer<typeof bulkCreateSchema>;   // { titles: string[] }
```

Zod's `.trim()` doesn't just check, it changes the value: the handler receives the trimmed titles. A failed check answers `400` too:

```json
{ "message": ["titles: Too small: expected array to have >=1 items"], "error": "Bad Request", "statusCode": 400 }
```

Which one should you use? In an existing project, follow what it already does. For a new project both are fine: DTO classes integrate well with the Swagger plugin you'll meet later, while Zod schemas need no decorators and can be shared with a TypeScript frontend.

## The Tasks API with validation

The service now works with DTOs:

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

The controller declares the DTO types, and the global pipes do the rest:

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

`import { type BulkCreate, ... }` marks `BulkCreate` as a type-only import. It's needed because `BulkCreate` is a type, not a class, and the project's `isolatedModules` setting requires types that appear in decorated signatures to be imported this way.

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

## Testing the validation

Validation rules are worth testing: each test below sends one kind of bad input and checks the answer.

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

## Exercises

1. Add an optional `description` to `CreateTaskDto`: a string of at most 500 characters.
2. Create a `CreateUserDto` with `name` (2–50 characters), `email` (a valid email) and `age` (an optional integer from 13 to 120).
3. Create `ReplaceTaskDto` for `PUT`, which must contain every field of `CreateTaskDto` except `tags`, plus a required `done`.
4. Write the `CreateUserDto` rules from exercise 2 as a Zod schema, and a route `POST /users` that uses it.

## Solutions

::: details Solution 1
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

::: details Solution 2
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

`@IsInt()` rejects `"25"` (a string) in a JSON body. That's what you want: JSON has real numbers, so a client that sends a string has a bug.
:::

::: details Solution 3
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

::: details Solution 4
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

`z.email()` is Zod 4's email check (Zod 3 wrote `z.string().email()`).
:::
