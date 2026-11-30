# OpenAPI၊ Versioning နဲ့ Rate Limiting

ကိုယ့် API အလုပ်လုပ်ပါပြီ။ ဒီသင်ခန်းစာက အဲဒါကို **တခြားလူတွေ** အတွက်နဲ့ **production** အတွက် အသင့်ဖြစ်အောင် လုပ်ပါတယ်: code ကနေ generate လုပ်တဲ့ interactive documentation၊ ရှိပြီးသား client တွေကို မပျက်စေဘဲ API ကို ပြောင်းနိုင်ဖို့ version ပါတဲ့ URL၊ အလွဲသုံးစားမှုကို ကာကွယ်တဲ့ rate limit နဲ့ deploy လုပ်တဲ့ app တိုင်း လိုအပ်တဲ့ setting တွေ။

## App setup အတွက် နေရာ တစ်ခုတည်း

Setting တချို့က module နဲ့ မဆိုင်ဘဲ **app object** နဲ့ ဆိုင်ပါတယ်: global prefix၊ versioning၊ CORS နဲ့ docs။ အဲဒါတွေကို `main.ts` ထဲ တိုက်ရိုက် ထည့်ရင် e2e test တွေ (`main.ts` ကို ဘယ်တော့မှ မ run) က deploy လုပ်တဲ့ app နဲ့ မတူတဲ့ app ကို test လုပ်နေမှာပါ။ နှစ်ခုလုံး သုံးတဲ့ function တစ်ခုထဲ ထည့်ပါ:

<!-- check: file=src/setup.ts -->
```ts
import { INestApplication, ValidationPipe, VersioningType } from '@nestjs/common';
import { DocumentBuilder, SwaggerModule } from '@nestjs/swagger';

export function configureApp(app: INestApplication): INestApplication {
  app.setGlobalPrefix('api', { exclude: ['health'] });       // /api/..., but /health stays at the root
  app.enableVersioning({ type: VersioningType.URI, defaultVersion: '1' });   // /api/v1/...
  app.enableCors({ origin: ['https://tasks.example.com'] });
  app.useGlobalPipes(new ValidationPipe({ whitelist: true, forbidNonWhitelisted: true, transform: true }));
  app.enableShutdownHooks();                                  // run onApplicationShutdown on SIGTERM

  const config = new DocumentBuilder()
    .setTitle('Tasks API')
    .setDescription('Manage your tasks')
    .setVersion('1.0')
    .addBearerAuth()
    .build();
  const document = SwaggerModule.createDocument(app, config);
  SwaggerModule.setup('docs', app, document);                 // UI at /docs, JSON at /docs-json
  return app;
}
```

<!-- check: file=src/main.ts -->
```ts
import { NestFactory } from '@nestjs/core';
import { AppModule } from './app.module.js';
import { configureApp } from './setup.js';

const app = configureApp(await NestFactory.create(AppModule));
await app.listen(process.env.PORT ?? 3000);
```

## Swagger နဲ့ OpenAPI documentation

**OpenAPI** ဆိုတာ API တစ်ခုရဲ့ path၊ parameter၊ body နဲ့ response တွေကို ဖော်ပြတဲ့ standard format ပါ။ အဲဒီ ဖော်ပြချက်ကနေ tool တွေက interactive docs၊ client library နဲ့ test တွေကို generate လုပ်ပါတယ်။ `@nestjs/swagger` package က ဖော်ပြချက်ကို **ကိုယ့် code ကနေ** တည်ဆောက်တာမို့ API တကယ်လုပ်တာနဲ့ ကွဲလွဲမသွားနိုင်ပါဘူး။

<!-- check: skip -->
```bash
npm install @nestjs/swagger
```

`SwaggerModule.setup('docs', ...)` ပြီးရင် **Swagger UI** အတွက် `http://localhost:3000/docs` ကို ဖွင့်ပါ: endpoint တိုင်းကို "Try it out" ခလုတ်နဲ့ တွေ့ရပါမယ်။ မူရင်း OpenAPI JSON က `/docs-json` မှာ ရှိပါတယ်၊ frontend developer တွေ ဒါမှမဟုတ် client generator ကို ပေးပါ။

Swagger က route နဲ့ parameter တွေကို ကိုယ်တိုင် ရှာတွေ့ပါတယ်။ TypeScript type တွေက runtime မှာ မရှိတာမို့ DTO property တွေမှာ `@ApiProperty()` လိုပါတယ်:

<!-- check: file=src/tasks/task.dto.ts -->
```ts
import { ApiProperty, ApiPropertyOptional, PartialType } from '@nestjs/swagger';
import { IsBoolean, IsIn, IsOptional, IsString, Length } from 'class-validator';

export class CreateTaskDto {
  @ApiProperty({ example: 'Write the release notes', minLength: 1, maxLength: 100 })
  @IsString()
  @Length(1, 100)
  title: string;

  @ApiPropertyOptional({ enum: ['low', 'medium', 'high'], default: 'medium' })
  @IsOptional()
  @IsIn(['low', 'medium', 'high'])
  priority?: 'low' | 'medium' | 'high';
}

export class UpdateTaskDto extends PartialType(CreateTaskDto) {
  @ApiPropertyOptional()
  @IsOptional()
  @IsBoolean()
  done?: boolean;
}

export class TaskDto {
  @ApiProperty({ example: 1 })
  id: number;

  @ApiProperty({ example: 'Write the release notes' })
  title: string;

  @ApiProperty({ enum: ['low', 'medium', 'high'] })
  priority: 'low' | 'medium' | 'high';

  @ApiProperty()
  done: boolean;
}
```

`PartialType` (နဲ့ `PickType`၊ `OmitType`) ကို `@nestjs/mapped-types` အစား **`@nestjs/swagger`** ကနေ import လုပ်ပါ။ အလုပ်လုပ်ပုံ အတူတူပေမဲ့ `@ApiProperty()` အချက်အလက်ကိုပါ ကူးပေးပါတယ်။

ကျန်တာကို controller decorator တွေက ဖော်ပြပါတယ်: အုပ်စုနာမည်၊ authentication နဲ့ ဖြစ်နိုင်တဲ့ response တွေ:

| Decorator | Document လုပ်တာ |
|---|---|
| `@ApiTags('tasks')` | UI ထဲမှာ route တွေကို အုပ်စုဖွဲ့ |
| `@ApiBearerAuth()` | route က bearer token လို |
| `@ApiOkResponse({ type: TaskDto })`၊ `@ApiCreatedResponse(...)` | အောင်မြင်တဲ့ response နဲ့ သူ့ body |
| `@ApiNotFoundResponse()`၊ `@ApiBadRequestResponse()` ... | error response တွေ |
| `@ApiOperation({ summary: '...' })` | ဖော်ပြချက် အတို |
| `@ApiQuery()`၊ `@ApiParam()` | parameter တွေအကြောင်း အသေးစိတ် |

::: tip Swagger CLI plugin
Property တိုင်းမှာ `@ApiProperty()` ရေးရတာ ငြီးငွေ့စရာ ဖြစ်လာပါတယ်။ Nest CLI မှာ TypeScript type နဲ့ comment တွေကနေ အလိုအလျောက် ထည့်ပေးတဲ့ plugin တစ်ခု ရှိပါတယ်။ `nest-cli.json` မှာ `"compilerOptions": { "plugins": ["@nestjs/swagger"] }` နဲ့ ဖွင့်ပါ၊ `nest build` နဲ့ build လုပ်တဲ့အခါ အလုပ်လုပ်ပါတယ်။
:::

## Versioning

တခြား app တွေက ကိုယ့် API ကို သုံးပြီဆိုရင် response ပုံစံကို သူတို့ကို မထိခိုက်စေဘဲ ပြောင်းလို့ မရတော့ပါဘူး။ **Versioning** က ပုံစံအဟောင်းနဲ့ အသစ်ကို ဘေးချင်းယှဉ် ရှိနေစေပါတယ်။ `VersioningType.URI` နဲ့ဆိုရင် version က path ရဲ့ အစိတ်အပိုင်း ဖြစ်ပါတယ် — `/api/v1/tasks` နဲ့ `/api/v2/tasks`၊ မြင်ရ test လုပ်ရ အလွယ်ဆုံး အမျိုးအစားပါ။

`defaultVersion: '1'` က route တိုင်းကို version 1 ထဲ ထည့်ပါတယ်။ Route တစ်ခုက `@Version()` နဲ့၊ controller တစ်ခုလုံးက `@Controller({ path, version })` နဲ့ တခြား version ကို ရွေးပါတယ်။ `VERSION_NEUTRAL` က "path ထဲမှာ version မပါ" လို့ ဆိုလိုပြီး health check လို route တွေအတွက်ပါ။

ဒီမှာ list endpoint ရဲ့ version 2 က ရိုးရိုး array အစား pagination ပါတဲ့ object ကို ပြန်ပေးပါတယ်:

<!-- check: file=src/tasks/tasks.controller.ts -->
```ts
import {
  Body, Controller, Get, NotFoundException, Param, ParseIntPipe, Patch, Post, Version,
} from '@nestjs/common';
import {
  ApiBearerAuth, ApiCreatedResponse, ApiNotFoundResponse, ApiOkResponse, ApiOperation, ApiTags,
} from '@nestjs/swagger';
import { Throttle } from '@nestjs/throttler';
import { CreateTaskDto, TaskDto, UpdateTaskDto } from './task.dto.js';

@ApiTags('tasks')
@ApiBearerAuth()
@Controller('tasks')
export class TasksController {
  private tasks: TaskDto[] = [];

  @Get()
  @ApiOkResponse({ type: [TaskDto] })
  findAll(): TaskDto[] {
    return this.tasks;
  }

  @Version('2')
  @Get()
  @ApiOperation({ summary: 'List tasks with the total count' })
  findAllV2() {
    return { items: this.tasks, total: this.tasks.length };
  }

  @Post()
  @Throttle({ default: { limit: 3, ttl: 60_000 } })     // stricter: 3 per minute
  @ApiCreatedResponse({ type: TaskDto })
  create(@Body() dto: CreateTaskDto): TaskDto {
    const task: TaskDto = { id: this.tasks.length + 1, title: dto.title, priority: dto.priority ?? 'medium', done: false };
    this.tasks.push(task);
    return task;
  }

  @Patch(':id')
  @ApiOkResponse({ type: TaskDto })
  @ApiNotFoundResponse({ description: 'No task with this id' })
  update(@Param('id', ParseIntPipe) id: number, @Body() dto: UpdateTaskDto): TaskDto {
    const task = this.tasks.find((t) => t.id === id);
    if (!task) throw new NotFoundException(`Task ${id} not found`);
    return Object.assign(task, dto);
  }
}
```

Version အဟောင်းတွေကို client တွေ ရွှေ့ပြီးတဲ့အထိ ထားပါ၊ ရပ်မယ့်ရက်ကို ကြေညာပြီးမှ ဖယ်ပါ။ Version ဆိုတာ သုံးနေသူတွေကို ပေးထားတဲ့ ကတိပါ။

## Rate limiting

ကန့်သတ်ချက် မရှိရင် client တစ်ခု (bug ပါတဲ့ script ဒါမှမဟုတ် တိုက်ခိုက်သူ) က တစ်စက္ကန့်ကို request ထောင်ချီ ပို့နိုင်ပါတယ်: password ခန့်မှန်းတာ၊ data ခိုးကူးတာ ဒါမှမဟုတ် server ကို ဝန်ပိစေရုံသက်သက်။ **`@nestjs/throttler`** က client IP တစ်ခုချင်းအလိုက် request တွေကို ရေတွက်ပြီး limit ကျော်ရင် **`429 Too Many Requests`** နဲ့ ဖြေပါတယ်။

<!-- check: skip -->
```bash
npm install @nestjs/throttler
```

<!-- check: file=src/app.module.ts -->
```ts
import { Module } from '@nestjs/common';
import { APP_GUARD } from '@nestjs/core';
import { ThrottlerGuard, ThrottlerModule } from '@nestjs/throttler';
import { HealthController } from './health.controller.js';
import { TasksController } from './tasks/tasks.controller.js';

@Module({
  imports: [
    ThrottlerModule.forRoot([{ ttl: 60_000, limit: 100 }]),   // 100 requests per minute per IP
  ],
  controllers: [TasksController, HealthController],
  providers: [{ provide: APP_GUARD, useClass: ThrottlerGuard }],
})
export class AppModule {}
```

`@Throttle()` က route ဒါမှမဟုတ် controller တစ်ခုအတွက် limit ကို ပြောင်းပြီး (login နဲ့ signup route တွေမှာ ပိုတင်းကျပ်တဲ့ limit သင့်တော်ပါတယ်) `@SkipThrottle()` က ပိတ်ပါတယ်။ Response တိုင်းက limit ကို header ထဲမှာ ထည့်ပေးတာမို့ အပြုအမူကောင်းတဲ့ client တွေက ကိုယ်တိုင် နှေးနှေး လုပ်နိုင်ပါတယ်:

```
X-RateLimit-Limit: 3
X-RateLimit-Remaining: 0
X-RateLimit-Reset: 60
```

ပိတ်ခံရတဲ့ request က စောင့်ရမယ့် စက္ကန့်ပါတဲ့ `Retry-After` header ကို ရပါတယ်။

::: warning Proxy နောက်ကွယ်မှာ၊ server အများအပြားနဲ့
Load balancer ဒါမှမဟုတ် reverse proxy နောက်ကွယ်မှာဆိုရင် request တိုင်းက proxy ရဲ့ IP ကနေ လာသလို ထင်ရပါတယ်။ Express မှာ `app.set('trust proxy', 1)` က အဲဒီအစား `X-Forwarded-For` header ထဲက client IP ကို သုံးစေပါတယ်။ Default storage က memory ထဲမှာ ရှိတာမို့ app instance အများအပြား ရှိရင် တစ်ခုချင်း သီးခြား ရေတွက်ပါတယ်၊ Redis လို မျှသုံးတဲ့ store က ဒါကို ဖြေရှင်းပါတယ်။
:::

## Health check များ

Load balancer၊ Docker နဲ့ Kubernetes တွေက app ကို "အသက်ရှင်သေးလား?" လို့ ပုံမှန် မေးပါတယ်။ Global prefix နဲ့ rate limiting ကနေ ချန်လှပ်ထားတဲ့၊ version မပါတဲ့ ပေါ့ပါးတဲ့ endpoint တစ်ခုနဲ့ ဖြေပါ:

<!-- check: file=src/health.controller.ts -->
```ts
import { Controller, Get, VERSION_NEUTRAL } from '@nestjs/common';
import { ApiExcludeController } from '@nestjs/swagger';
import { SkipThrottle } from '@nestjs/throttler';

@ApiExcludeController()              // not part of the public API docs
@SkipThrottle()
@Controller({ path: 'health', version: VERSION_NEUTRAL })
export class HealthController {
  @Get()
  check() {
    return { status: 'ok' };
  }
}
```

Database ဒါမှမဟုတ် တခြား service တွေကိုပါ စစ်တဲ့ check တွေအတွက် official `@nestjs/terminus` package က အသင့်သုံး health indicator တွေ ပေးပါတယ်။

## အားလုံးကို test လုပ်ခြင်း

Test က `main.ts` နဲ့ အတူတူ `configureApp()` ကို ခေါ်ပါတယ်:

<!-- check: file=test/app.e2e-spec.ts -->
```ts
import { Test } from '@nestjs/testing';
import { INestApplication } from '@nestjs/common';
import request from 'supertest';
import { App } from 'supertest/types.js';
import { AppModule } from '../src/app.module.js';
import { configureApp } from '../src/setup.js';

describe('Production setup (e2e)', () => {
  let app: INestApplication<App>;
  const api = () => request(app.getHttpServer());

  beforeEach(async () => {
    const moduleRef = await Test.createTestingModule({ imports: [AppModule] }).compile();
    app = configureApp(moduleRef.createNestApplication({ logger: false }));
    await app.init();
  });

  afterEach(async () => {
    await app.close();
  });

  it('serves versioned routes under /api', async () => {
    await api().post('/api/v1/tasks').send({ title: 'Ship v2' }).expect(201);
    await api().get('/api/v1/tasks').expect(200).expect([{ id: 1, title: 'Ship v2', priority: 'medium', done: false }]);
    const v2 = await api().get('/api/v2/tasks').expect(200);
    expect(v2.body.total).toBe(1);
    await api().get('/api/tasks').expect(404);      // no version, no route
  });

  it('keeps /health outside the prefix and the versions', async () => {
    await api().get('/health').expect(200).expect({ status: 'ok' });
  });

  it('publishes an OpenAPI document generated from the code', async () => {
    const res = await api().get('/docs-json').expect(200);
    const doc = res.body;
    expect(doc.info.title).toBe('Tasks API');
    expect(Object.keys(doc.paths).sort()).toEqual(['/api/v1/tasks', '/api/v1/tasks/{id}', '/api/v2/tasks']);
    expect(doc.components.schemas.CreateTaskDto.required).toEqual(['title']);
    expect(doc.components.schemas.UpdateTaskDto.properties).toHaveProperty('priority');   // copied by PartialType
    expect(doc.paths['/api/v1/tasks/{id}'].patch.responses).toHaveProperty('404');
  });

  it('limits POST /tasks to 3 requests per minute', async () => {
    for (let i = 1; i <= 3; i++) {
      const res = await api().post('/api/v1/tasks').send({ title: `Task ${i}` }).expect(201);
      expect(res.headers['x-ratelimit-remaining']).toBe(String(3 - i));
    }
    const blocked = await api().post('/api/v1/tasks').send({ title: 'One too many' }).expect(429);
    expect(blocked.body.message).toBe('ThrottlerException: Too Many Requests');
    expect(blocked.headers['retry-after']).toBeDefined();
  });

  it('allows the configured CORS origin', async () => {
    const res = await api().get('/api/v1/tasks').set('Origin', 'https://tasks.example.com').expect(200);
    expect(res.headers['access-control-allow-origin']).toBe('https://tasks.example.com');
  });
});
```

## Production checklist

| ခေါင်းစဉ် | လုပ်ရမှာ |
|---|---|
| **Build** | `npm run build` က `dist/` ထဲ compile လုပ်ပါတယ်၊ `node dist/main.js` (ဒါမှမဟုတ် `npm run start:prod`) နဲ့ run ပါ။ Production မှာ `start:dev` ကို ဘယ်တော့မှ မ run ပါနဲ့။ |
| **Configuration** | အားလုံး environment variable ကနေ၊ startup မှာ validate လုပ် ([သင်ခန်းစာ](../intermediate/04-config-and-testing)) |
| **Database** | `synchronize: false`၊ deploy လုပ်တဲ့အခါ migration run |
| **Security header** | `helmet` middleware ထည့်ပါ: `app.use(helmet())` |
| **CORS** | ကိုယ့် frontend တွေရဲ့ origin ကိုပဲ ခွင့်ပြု |
| **Limit** | rate limiting၊ body size ကိုလည်း ကန့်သတ် (Nest ရဲ့ default JSON limit က 100 kB) |
| **Log** | `NestFactory.create(AppModule, { logger: new ConsoleLogger({ json: true }) })` က စာကြောင်းတစ်ကြောင်းကို JSON object တစ်ခု ရေးတာမို့ log tool တွေက ရှာဖွေနိုင် |
| **Shutdown** | `app.enableShutdownHooks()`၊ ဒါမှ `docker stop` က request တွေ ပြီးဆုံးခွင့်ပေးပြီး connection တွေကို ပိတ် |
| **Health** | load balancer အတွက် `/health` endpoint |
| **Error** | stack trace ဒါမှမဟုတ် အတွင်းပိုင်း message တွေကို client ဆီ ဘယ်တော့မှ မပို့ |

ဒါတွေထဲက အများအပြားကို နောက်ဆုံး project မှာ လက်တွေ့ လုပ်ရပါမယ်၊ ပြီးတော့ [Docker & Deployment](/my/docker/) course က ship လုပ်နည်းကို ပြပါတယ်။

## လေ့ကျင့်ခန်းများ

1. `TasksController` ရဲ့ route တိုင်းမှာ `@ApiOperation({ summary })` ကို၊ `search` query parameter အတွက် `@ApiQuery` docs ကို ထည့်ပါ။
2. `@Controller({ path: 'tasks', version: '2' })` နဲ့ `TasksV2Controller` အသစ်ထဲမှာ controller တစ်ခုလုံးကို version 2 လုပ်ပါ။ Controller နှစ်ခုလုံးက `GET /api/v2/tasks` ကို သတ်မှတ်ထားရင် ဘာဖြစ်မလဲ?
3. `GET` request တွေကို တစ်မိနစ် 300 ဆိုတဲ့ သီးခြား ပိုကြီးတဲ့ limit ပေးပြီး တခြား method တွေကို 100 ဆက်ထားပါ။ (Hint: `ThrottlerModule.forRoot` က နာမည်ပါတဲ့ throttler အများအပြားကို လက်ခံပြီး throttler မှာ `skipIf` option ရှိပါတယ်။)
4. `configureApp()` ထဲ `helmet` middleware ကို ထည့်ပါ။ ဘယ် response header တွေ ပေါ်လာလဲ?

## အဖြေများ

::: details အဖြေ ၁
```ts
import { Controller, Get, Query } from '@nestjs/common';
import { ApiOkResponse, ApiOperation, ApiQuery, ApiTags } from '@nestjs/swagger';
import { TaskDto } from './task.dto.js';

@ApiTags('tasks')
@Controller('tasks')
export class TasksController {
  private tasks: TaskDto[] = [];

  @Get()
  @ApiOperation({ summary: 'List tasks' })
  @ApiQuery({ name: 'search', required: false, description: 'Only tasks whose title contains this text' })
  @ApiOkResponse({ type: [TaskDto] })
  findAll(@Query('search') search?: string): TaskDto[] {
    return search ? this.tasks.filter((t) => t.title.includes(search)) : this.tasks;
  }
}
```
:::

::: details အဖြေ ၂
```ts
import { Controller, Get } from '@nestjs/common';

@Controller({ path: 'tasks', version: '2' })
export class TasksV2Controller {
  @Get()
  findAll() {
    return { items: [], total: 0 };
  }
}
```

Method၊ path နဲ့ version တူတဲ့ handler နှစ်ခုက ပဋိပက္ခ ဖြစ်ပါတယ်: အရင် register လုပ်တဲ့ဟာက အနိုင်ရတာမို့ v1 controller ထဲက `findAllV2` ကို ဖယ်ပါ။ Version တစ်ခုစီကို controller သီးသန့် ထားရင် version တစ်ခုချင်းရဲ့ code က အတူတကွ ရှိနေတာမို့ နောက်မှ ဖျက်ရ လွယ်ပါတယ်။
:::

::: details အဖြေ ၃
```ts
import { Module } from '@nestjs/common';
import { ThrottlerModule } from '@nestjs/throttler';
import type { Request } from 'express';

const isGet = (context: import('@nestjs/common').ExecutionContext) =>
  context.switchToHttp().getRequest<Request>().method === 'GET';

@Module({
  imports: [
    ThrottlerModule.forRoot([
      { name: 'reads', ttl: 60_000, limit: 300, skipIf: (context) => !isGet(context) },
      { name: 'writes', ttl: 60_000, limit: 100, skipIf: isGet },
    ]),
  ],
})
export class AppModule {}
```

Request တိုင်းကို သူ့ကို skip မလုပ်တဲ့ throttler တိုင်းနဲ့ စစ်ပါတယ်။
:::

::: details အဖြေ ၄
<!-- check: skip -->
```ts
import helmet from 'helmet';

export function configureApp(app: INestApplication): INestApplication {
  app.use(helmet());
  // ...the rest as before
  return app;
}
```

`npm install helmet` ပြီးရင် response တွေမှာ `Content-Security-Policy`၊ `Strict-Transport-Security`၊ `X-Content-Type-Options: nosniff` နဲ့ `X-Frame-Options: SAMEORIGIN` လို header တွေ ပါလာပြီး `X-Powered-By: Express` header ပျောက်သွားပါတယ်။ အဲဒါတွေက clickjacking နဲ့ content-type sniffing လို အဖြစ်များတဲ့ တိုက်ခိုက်မှုတွေကို ပိတ်ဖို့ browser တွေကို ပြောပါတယ်။ Swagger UI page က ပိုလျော့ထားတဲ့ `Content-Security-Policy` လိုတာကို သတိပြုပါ၊ app အများအပြားက docs ကို production ပြင်ပမှာပဲ ဖွင့်ကြပါတယ်။
:::
