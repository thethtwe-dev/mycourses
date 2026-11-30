# Pipe၊ Guard၊ Interceptor နဲ့ Filter များ

Request တစ်ခု handler ဆီ မရောက်ခင်နဲ့ handler က ပြန်ပေးပြီးနောက်မှာ Nest က အဲဒါကို **pipeline** တစ်ခုထဲ ဖြတ်သန်းစေပါတယ်။ အဆင့်တိုင်းမှာ တာဝန် တစ်ခုစီ ရှိပြီး အဆင့်တိုင်းကို ကိုယ်ပိုင် class တွေ ထည့်လို့ရပါတယ်။ Logging၊ authentication၊ response header ဒါမှမဟုတ် ကိုယ်ပိုင် error format ကို handler တိုင်းမှာ code ထပ်ခါထပ်ခါ မရေးဘဲ **တစ်ကြိမ်တည်း** ထည့်ရတဲ့ နည်းလမ်းပါ။

## Request lifecycle

```
request
   │
   ▼
Middleware ─────────── plain functions on the raw request (logging, CORS, body parsing)
   │
   ▼
Guards ─────────────── may this request continue? (authentication, roles)
   │
   ▼
Interceptors (before) ─ code around the handler (timing, caching)
   │
   ▼
Pipes ──────────────── validate and transform the arguments
   │
   ▼
Handler ────────────── your controller method
   │
   ▼
Interceptors (after) ── change the result (wrap it, add headers)
   │
   ▼
response   ◀── Exception filters turn any thrown error into a response
```

| အဆင့် | Interface | ဖြေတဲ့ မေးခွန်း |
|---|---|---|
| Middleware | `NestMiddleware` | "request တိုင်းနဲ့ တစ်ခုခု လုပ်ပါ" |
| Guard | `CanActivate` | "ဒီ request ကို ခွင့်ပြုသလား?" |
| Interceptor | `NestInterceptor` | "handler ရဲ့ ပတ်ဝန်းကျင်မှာ ဘာဖြစ်မလဲ?" |
| Pipe | `PipeTransform` | "ဒီ argument မှန်ရဲ့လား၊ ဘယ်ပုံစံနဲ့လဲ?" |
| Exception filter | `ExceptionFilter` | "ဒီ error က client အတွက် ဘယ်လို ပုံပေါ်မလဲ?" |

ဒီသင်ခန်းစာမှာ Tasks API သေးသေးလေး တစ်ခုအတွက် တစ်မျိုးစီ ရေးပါမယ်။

## Middleware

**Middleware** က Nest က handler ကို မရွေးရသေးခင်ကတည်းက အရင်ဆုံး run ပါတယ်။ Express middleware နဲ့ အယူအဆ အတူတူပါ: request နဲ့ response ကို ရပြီး ဆက်သွားဖို့ `next()` ကို ခေါ်တဲ့ function ပါ။

<!-- check: file=src/common/request-logger.middleware.ts -->
```ts
import { Injectable, Logger, NestMiddleware } from '@nestjs/common';
import type { NextFunction, Request, Response } from 'express';

@Injectable()
export class RequestLoggerMiddleware implements NestMiddleware {
  private readonly logger = new Logger('HTTP');

  use(req: Request, res: Response, next: NextFunction) {
    const start = Date.now();
    res.on('finish', () => {
      this.logger.log(`${req.method} ${req.originalUrl} ${res.statusCode} ${Date.now() - start}ms`);
    });
    next();
  }
}
```

Middleware ကို `@Module()` ထဲမှာ စာရင်းမသွင်းပါဘူး။ Module က `configure()` method ထဲမှာ route တွေကို ရွေးပြီး apply လုပ်ပါတယ်:

```ts
import { MiddlewareConsumer, Module, NestModule } from '@nestjs/common';
import { RequestLoggerMiddleware } from './common/request-logger.middleware.js';
import { TasksController } from './tasks/tasks.controller.js';

@Module({ controllers: [TasksController] })
export class AppModule implements NestModule {
  configure(consumer: MiddlewareConsumer) {
    consumer.apply(RequestLoggerMiddleware).forRoutes(TasksController);
  }
}
```

`Logger` က Nest ရဲ့ built-in logger ပါ။ အချိန်၊ level နဲ့ context (ဒီမှာ `HTTP`) ကို အရောင်နဲ့ print ထုတ်ပါတယ်။

## Pipe များ

Pipe တွေကို သုံးပြီးသားပါ: `ParseIntPipe` နဲ့ `ValidationPipe`။ Custom pipe ဆိုတာ `transform()` method ပါတဲ့ class ပါ။ (ပြောင်းထားနိုင်တဲ့) တန်ဖိုးကို ပြန်ပေးတယ်၊ ဒါမှမဟုတ် throw လုပ်ပါတယ်:

<!-- check: file=src/common/parse-positive-int.pipe.ts -->
```ts
import { BadRequestException, Injectable, PipeTransform } from '@nestjs/common';

@Injectable()
export class ParsePositiveIntPipe implements PipeTransform<string, number> {
  transform(value: string): number {
    const n = Number(value);
    if (!Number.isInteger(n) || n < 1) {
      throw new BadRequestException(`"${value}" is not a positive whole number`);
    }
    return n;
  }
}
```

Built-in pipe လိုပဲ သုံးပါ: `@Param('id', ParsePositiveIntPipe) id: number`။

## Guard များ

**Guard** က request တစ်ခု handler ဆီ ရောက်ခွင့်ရှိမရှိ ဆုံးဖြတ်ပါတယ်။ `canActivate()` က ဆက်သွားဖို့ `true` ပြန်ပေးပါတယ်၊ `false` ပြန်ပေးရင် `403 Forbidden` ရပြီး throw လုပ်ရင် error ကို ကိုယ်တိုင် ရွေးလို့ရပါတယ်။

Guard က **`ExecutionContext`** ကို ရပါတယ်၊ လက်ရှိ request ကို သိရုံသာမက ဘယ် handler နဲ့ controller ကို run တော့မလဲဆိုတာကို *ပါ* သိပါတယ်။ ဒုတိယအချက်ကြောင့် guard တွေက middleware ထက် ပိုထက်မြက်ပါတယ်: decorator တွေက handler ပေါ်မှာ ထားခဲ့တဲ့ **metadata** ကို ဖတ်နိုင်ပါတယ်။

ဒါက `@Public()` လို့ မှတ်ထားတဲ့ route တွေ မှလွဲ route တိုင်းမှာ API key တောင်းတဲ့ guard တစ်ခုပါ။ ပထမ decorator: `SetMetadata()` က decorate လုပ်တဲ့ အရာမှာ key/value တစ်စုံ ကပ်ပေးပါတယ်:

<!-- check: file=src/common/public.decorator.ts -->
```ts
import { SetMetadata } from '@nestjs/common';

export const IS_PUBLIC_KEY = 'isPublic';
export const Public = () => SetMetadata(IS_PUBLIC_KEY, true);
```

Guard က အဲဒီ metadata ကို **`Reflector`** service နဲ့ ဖတ်ပါတယ်။ `getAllAndOverride()` က method ကို အရင်ကြည့်ပြီးမှ class ကို ကြည့်တာမို့ `@Public()` က နှစ်ခုလုံးမှာ အလုပ်လုပ်ပါတယ်:

<!-- check: file=src/common/api-key.guard.ts -->
```ts
import { CanActivate, ExecutionContext, Injectable, UnauthorizedException } from '@nestjs/common';
import { Reflector } from '@nestjs/core';
import type { Request } from 'express';
import { IS_PUBLIC_KEY } from './public.decorator.js';

export const API_KEY = 'secret-key-123';     // in a real app: from configuration (next lesson)

@Injectable()
export class ApiKeyGuard implements CanActivate {
  constructor(private readonly reflector: Reflector) {}

  canActivate(context: ExecutionContext): boolean {
    const isPublic = this.reflector.getAllAndOverride<boolean>(IS_PUBLIC_KEY, [
      context.getHandler(),
      context.getClass(),
    ]);
    if (isPublic) return true;

    const request = context.switchToHttp().getRequest<Request>();
    if (request.header('x-api-key') !== API_KEY) {
      throw new UnauthorizedException('Missing or invalid API key');
    }
    return true;
  }
}
```

## Interceptor များ

**Interceptor** က handler ကို ထုပ်ပိုးထားပါတယ်။ `next.handle()` ရဲ့ အရှေ့က code က handler မတိုင်ခင် run ပါတယ်၊ handler ရဲ့ ရလဒ်က RxJS **Observable** အဖြစ် ရောက်လာပြီး `tap`၊ `map` လို operator တွေ သုံးလို့ရပါတယ်။

ဒီဟာက handler ဘယ်လောက်ကြာလဲ တိုင်းပြီး response header ထဲ ထည့်ပို့ပါတယ်:

<!-- check: file=src/common/timing.interceptor.ts -->
```ts
import { CallHandler, ExecutionContext, Injectable, NestInterceptor } from '@nestjs/common';
import type { Response } from 'express';
import { Observable, tap } from 'rxjs';

@Injectable()
export class TimingInterceptor implements NestInterceptor {
  intercept(context: ExecutionContext, next: CallHandler): Observable<unknown> {
    const start = performance.now();
    return next.handle().pipe(
      tap(() => {
        const ms = (performance.now() - start).toFixed(1);
        context.switchToHttp().getResponse<Response>().setHeader('X-Response-Time', `${ms}ms`);
      }),
    );
  }
}
```

ဒီဟာကတော့ ရလဒ်ကို **ပြောင်း** ပြီး `{ data: ... }` envelope ထဲ ထုပ်ပါတယ်:

<!-- check: file=src/common/envelope.interceptor.ts -->
```ts
import { CallHandler, ExecutionContext, Injectable, NestInterceptor } from '@nestjs/common';
import { map, Observable } from 'rxjs';

@Injectable()
export class EnvelopeInterceptor implements NestInterceptor {
  intercept(_context: ExecutionContext, next: CallHandler): Observable<{ data: unknown }> {
    return next.handle().pipe(map((data) => ({ data })));
  }
}
```

တခြား အသုံးများတဲ့ နေရာတွေ: caching (`next.handle()` ကို *မခေါ်ဘဲ* သိမ်းထားတဲ့ ရလဒ် ပြန်ပေး)၊ timeout (RxJS `timeout` operator) နဲ့ error တွေကို ပြောင်းခြင်း။

## Exception filter များ

Nest ရဲ့ built-in filter က `HttpException` တိုင်းကို ရင်းနှီးပြီးသား `{ message, error, statusCode }` JSON အဖြစ်၊ တခြားဟာ မှန်သမျှကို `500` အဖြစ် ပြောင်းပါတယ်။ Custom **exception filter** နဲ့ ကိုယ်ပိုင် error type တွေကိုပါ ကိုင်တွယ်လို့ရပါတယ်။

Service တွေက HTTP အကြောင်း သိစရာ မလိုသင့်ပါဘူး။ ဒီမှာ service က ရိုးရိုး **domain error** တစ်ခုကို throw လုပ်ပါတယ်:

<!-- check: file=src/tasks/task-locked.error.ts -->
```ts
export class TaskLockedError extends Error {
  constructor(public readonly taskId: number) {
    super(`Task ${taskId} is locked and can't be changed`);
  }
}
```

`@Catch(TaskLockedError)` နဲ့ ရွေးထားတဲ့ filter တစ်ခုက အဲဒါကို `409 Conflict` အဖြစ် ပြောင်းပါတယ်:

<!-- check: file=src/common/task-locked.filter.ts -->
```ts
import { ArgumentsHost, Catch, ExceptionFilter, HttpStatus } from '@nestjs/common';
import type { Request, Response } from 'express';
import { TaskLockedError } from '../tasks/task-locked.error.js';

@Catch(TaskLockedError)
export class TaskLockedFilter implements ExceptionFilter {
  catch(error: TaskLockedError, host: ArgumentsHost) {
    const http = host.switchToHttp();
    const request = http.getRequest<Request>();
    http.getResponse<Response>().status(HttpStatus.CONFLICT).json({
      statusCode: HttpStatus.CONFLICT,
      error: 'Conflict',
      message: error.message,
      path: request.url,
    });
  }
}
```

Argument မပါတဲ့ `@Catch()` က **အားလုံး** ကို ဖမ်းပါတယ်။ App တစ်ခုလုံးအတွက် format တစ်မျိုးတည်း လိုချင်ရင် အသုံးဝင်ပေမဲ့ အဲဒီအခါ filter က `HttpException` တွေနဲ့ မသိတဲ့ error တွေကိုပါ ကိုယ်တိုင် ကိုင်တွယ်ရပါမယ်။

## Binding: global၊ controller၊ method

Class အမျိုးအစားတိုင်းကို အဆင့် သုံးဆင့်မှာ apply လုပ်လို့ရပါတယ်:

| အဆင့် | ဘယ်လို |
|---|---|
| route တစ်ခု | method ပေါ်မှာ `@UseGuards(G)`၊ `@UseInterceptors(I)`၊ `@UsePipes(P)`၊ `@UseFilters(F)` |
| controller တစ်ခု | class ပေါ်မှာ အဲဒီ decorator တွေပဲ |
| app တစ်ခုလုံး | `APP_GUARD`၊ `APP_INTERCEPTOR`၊ `APP_PIPE` ဒါမှမဟုတ် `APP_FILTER` နဲ့ provider တစ်ခု |

Provider အဖြစ် register လုပ်ထားတဲ့ global class တွေက တခြား provider တွေကို inject လုပ်နိုင်ပြီး (အပေါ်က guard က `Reflector` ကို inject လုပ်ပါတယ်) e2e test တွေကလည်း အလိုအလျောက် ရပါတယ်။

## အားလုံး ပေါင်းစပ်ခြင်း

Lock လုပ်ထားတဲ့ task ကို တစ်ယောက်ယောက် ဖျက်ရင် service က domain error ကို throw လုပ်ပါတယ်:

<!-- check: file=src/tasks/tasks.service.ts -->
```ts
import { Injectable, NotFoundException } from '@nestjs/common';
import { TaskLockedError } from './task-locked.error.js';

export interface Task {
  id: number;
  title: string;
  locked: boolean;
}

@Injectable()
export class TasksService {
  private tasks: Task[] = [
    { id: 1, title: 'Set up the server', locked: true },
    { id: 2, title: 'Write the docs', locked: false },
  ];

  findAll(): Task[] {
    return this.tasks;
  }

  findOne(id: number): Task {
    const task = this.tasks.find((t) => t.id === id);
    if (!task) throw new NotFoundException(`Task ${id} not found`);
    return task;
  }

  remove(id: number): void {
    const task = this.findOne(id);
    if (task.locked) throw new TaskLockedError(id);
    this.tasks = this.tasks.filter((t) => t.id !== id);
  }
}
```

Controller က custom pipe ကို သုံးပြီး ရလဒ်တွေကို envelope ထဲ ထုပ်ကာ public route တစ်ခု ရှိပါတယ်:

<!-- check: file=src/tasks/tasks.controller.ts -->
```ts
import { Controller, Delete, Get, HttpCode, Param, UseInterceptors } from '@nestjs/common';
import { EnvelopeInterceptor } from '../common/envelope.interceptor.js';
import { ParsePositiveIntPipe } from '../common/parse-positive-int.pipe.js';
import { Public } from '../common/public.decorator.js';
import { TasksService } from './tasks.service.js';

@Controller('tasks')
@UseInterceptors(EnvelopeInterceptor)        // only this controller's responses are wrapped
export class TasksController {
  constructor(private readonly tasksService: TasksService) {}

  @Public()
  @Get()
  findAll() {
    return this.tasksService.findAll();
  }

  @Get(':id')
  findOne(@Param('id', ParsePositiveIntPipe) id: number) {
    return this.tasksService.findOne(id);
  }

  @Delete(':id')
  @HttpCode(204)
  remove(@Param('id', ParsePositiveIntPipe) id: number) {
    this.tasksService.remove(id);
  }
}
```

Root module က middleware နဲ့ global guard၊ interceptor၊ filter တွေကို register လုပ်ပါတယ်:

<!-- check: file=src/app.module.ts -->
```ts
import { MiddlewareConsumer, Module, NestModule } from '@nestjs/common';
import { APP_FILTER, APP_GUARD, APP_INTERCEPTOR } from '@nestjs/core';
import { ApiKeyGuard } from './common/api-key.guard.js';
import { RequestLoggerMiddleware } from './common/request-logger.middleware.js';
import { TaskLockedFilter } from './common/task-locked.filter.js';
import { TimingInterceptor } from './common/timing.interceptor.js';
import { TasksController } from './tasks/tasks.controller.js';
import { TasksService } from './tasks/tasks.service.js';

@Module({
  controllers: [TasksController],
  providers: [
    TasksService,
    { provide: APP_GUARD, useClass: ApiKeyGuard },
    { provide: APP_INTERCEPTOR, useClass: TimingInterceptor },
    { provide: APP_FILTER, useClass: TaskLockedFilter },
  ],
})
export class AppModule implements NestModule {
  configure(consumer: MiddlewareConsumer) {
    consumer.apply(RequestLoggerMiddleware).forRoutes(TasksController);
  }
}
```

## Pipeline ကို test လုပ်ခြင်း

<!-- check: file=test/pipeline.e2e-spec.ts -->
```ts
import { Test } from '@nestjs/testing';
import { INestApplication } from '@nestjs/common';
import request from 'supertest';
import { App } from 'supertest/types.js';
import { AppModule } from '../src/app.module.js';
import { API_KEY } from '../src/common/api-key.guard.js';

describe('Request pipeline (e2e)', () => {
  let app: INestApplication<App>;

  beforeEach(async () => {
    const moduleRef = await Test.createTestingModule({ imports: [AppModule] }).compile();
    app = moduleRef.createNestApplication({ logger: false });   // keep the test output quiet
    await app.init();
  });

  afterEach(async () => {
    await app.close();
  });

  it('lets anyone call a @Public() route, and wraps the result', async () => {
    const res = await request(app.getHttpServer()).get('/tasks').expect(200);
    expect(res.body.data).toHaveLength(2);
    expect(res.headers['x-response-time']).toMatch(/^\d+\.\dms$/);
  });

  it('requires the API key on other routes', async () => {
    const res = await request(app.getHttpServer()).get('/tasks/1').expect(401);
    expect(res.body.message).toBe('Missing or invalid API key');

    await request(app.getHttpServer())
      .get('/tasks/1')
      .set('X-API-Key', API_KEY)
      .expect(200)
      .expect({ data: { id: 1, title: 'Set up the server', locked: true } });
  });

  it('runs the guard before the pipe', async () => {
    // no key: the guard stops the request before the pipe sees the bad id
    await request(app.getHttpServer()).get('/tasks/abc').expect(401);
    const res = await request(app.getHttpServer()).get('/tasks/abc').set('X-API-Key', API_KEY).expect(400);
    expect(res.body.message).toBe('"abc" is not a positive whole number');
  });

  it('turns the domain error into 409 Conflict', async () => {
    const res = await request(app.getHttpServer()).delete('/tasks/1').set('X-API-Key', API_KEY).expect(409);
    expect(res.body).toEqual({
      statusCode: 409,
      error: 'Conflict',
      message: "Task 1 is locked and can't be changed",
      path: '/tasks/1',
    });
    await request(app.getHttpServer()).delete('/tasks/2').set('X-API-Key', API_KEY).expect(204);
  });
});
```

တတိယ test က lifecycle ရဲ့ အစီအစဉ်ကို ပြပါတယ်: key မပါရင် `/tasks/abc` က **guard** မှာ fail ဖြစ်တာမို့ (`401`) **pipe** က ဘယ်တော့မှ မ run ပါဘူး၊ key ပါရင် guard ကို ဖြတ်ကျော်ပြီး pipe မှာ fail ဖြစ်ပါတယ် (`400`)။

## လေ့ကျင့်ခန်းများ

1. Body object ရဲ့ string property တိုင်းကို (အဆင့်တစ်ဆင့်အထိ) trim လုပ်တဲ့ `TrimPipe` ကို ရေးပြီး `@Body(TrimPipe)` နဲ့ သုံးပါ။
2. `process.env.MAINTENANCE === 'on'` ဖြစ်ရင် request တိုင်းကို `503 Service Unavailable` နဲ့ ပိတ်တဲ့ `MaintenanceGuard` ကို ရေးပါ။ ဘယ် exception က 503 ပေးလဲ?
3. Response တိုင်းမှာ `X-Powered-By: NestJS course` header ထည့်တဲ့ interceptor တစ်ခု ရေးပါ။
4. Error တိုင်းအတွက် `{ "error": { "status": ..., "message": ... } }` ကို ပို့တဲ့ catch-all exception filter (`@Catch()`) ကို ရေးပါ။ မသိတဲ့ error တွေအတွက် status `500` နဲ့ `Internal server error` message ကို ပို့ရမယ်၊ တကယ့် error message ကို ဘယ်တော့မှ မပို့ရပါဘူး။

## အဖြေများ

::: details အဖြေ ၁
```ts
import { Injectable, PipeTransform } from '@nestjs/common';

@Injectable()
export class TrimPipe implements PipeTransform {
  transform(value: unknown) {
    if (typeof value !== 'object' || value === null || Array.isArray(value)) return value;
    const result: Record<string, unknown> = {};
    for (const [key, v] of Object.entries(value)) {
      result[key] = typeof v === 'string' ? v.trim() : v;
    }
    return result;
  }
}
```

စည်းမျဉ်းတွေက trim လုပ်ပြီးသား တန်ဖိုးတွေကို မြင်အောင် `TrimPipe` ကို validation ရဲ့ အရှေ့မှာ ထားပါ: `@Body(TrimPipe, new ValidationPipe())`။ **Global** `ValidationPipe` နဲ့ဆိုရင် သတိထားပါ: global pipe တွေက parameter pipe တွေ *မတိုင်ခင်* run တာမို့ trim မလုပ်ရသေးတဲ့ တန်ဖိုးတွေကို စစ်သွားပါလိမ့်မယ်။
:::

::: details အဖြေ ၂
```ts
import { CanActivate, Injectable, ServiceUnavailableException } from '@nestjs/common';

@Injectable()
export class MaintenanceGuard implements CanActivate {
  canActivate(): boolean {
    if (process.env.MAINTENANCE === 'on') {
      throw new ServiceUnavailableException('Down for maintenance, back soon');
    }
    return true;
  }
}
```

`{ provide: APP_GUARD, useClass: MaintenanceGuard }` နဲ့ register လုပ်ပါ။ Global guard အများအပြား ရှိရင် register လုပ်ထားတဲ့ အစီအစဉ်အတိုင်း run ပါတယ်။
:::

::: details အဖြေ ၃
```ts
import { CallHandler, ExecutionContext, Injectable, NestInterceptor } from '@nestjs/common';
import type { Response } from 'express';
import { Observable } from 'rxjs';

@Injectable()
export class PoweredByInterceptor implements NestInterceptor {
  intercept(context: ExecutionContext, next: CallHandler): Observable<unknown> {
    context.switchToHttp().getResponse<Response>().setHeader('X-Powered-By', 'NestJS course');
    return next.handle();
  }
}
```

ဒီမှာ တန်ဖိုးက ရလဒ်ပေါ် မမူတည်တာမို့ `next.handle()` *မတိုင်ခင်* header ကို set လုပ်တာ အဆင်ပြေပါတယ်။ Guard က request ကို ငြင်းပယ်ရင် interceptor တွေ မ run ဘဲ middleware ကတော့ run တယ်ဆိုတာ သတိပြုပါ။
:::

::: details အဖြေ ၄
```ts
import { ArgumentsHost, Catch, ExceptionFilter, HttpException, Logger } from '@nestjs/common';
import type { Response } from 'express';

@Catch()
export class AllExceptionsFilter implements ExceptionFilter {
  private readonly logger = new Logger(AllExceptionsFilter.name);

  catch(exception: unknown, host: ArgumentsHost) {
    const response = host.switchToHttp().getResponse<Response>();
    if (exception instanceof HttpException) {
      response.status(exception.getStatus()).json({
        error: { status: exception.getStatus(), message: exception.message },
      });
      return;
    }
    this.logger.error(exception);             // the details go to the log only
    response.status(500).json({ error: { status: 500, message: 'Internal server error' } });
  }
}
```

မသိတဲ့ error တွေကို ဖုံးထားတာ security အတွက် အရေးကြီးပါတယ်: မူရင်း error message က table နာမည်၊ file path ဒါမှမဟုတ် library version တွေကို ဖော်ပြသွားနိုင်ပါတယ်။
:::
