# Pipes, Guards, Interceptors & Filters

Before a request reaches your handler, and after the handler returns, Nest runs it through a **pipeline**. Each stage has one job, and you can plug your own classes into every stage. That's how you add logging, authentication, response headers or a custom error format **once**, instead of repeating the code in every handler.

## The request lifecycle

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

| Stage | Interface | Answers |
|---|---|---|
| Middleware | `NestMiddleware` | "do something with every request" |
| Guard | `CanActivate` | "is this request allowed?" |
| Interceptor | `NestInterceptor` | "what happens around the handler?" |
| Pipe | `PipeTransform` | "is this argument valid, and in which form?" |
| Exception filter | `ExceptionFilter` | "how does this error look to the client?" |

In this lesson you'll write one of each for a small Tasks API.

## Middleware

**Middleware** runs first, before Nest has even picked a handler. It's the same idea as Express middleware: a function that gets the request and response, and calls `next()` to continue.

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

Middleware isn't listed in `@Module()`. A module applies it in a `configure()` method, choosing the routes:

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

`Logger` is Nest's built-in logger. It prints the timestamp, the level and the context (`HTTP` here), in colour.

## Pipes

You already use pipes: `ParseIntPipe` and `ValidationPipe`. A custom pipe is a class with a `transform()` method. It returns the (possibly converted) value, or throws:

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

Use it like a built-in pipe: `@Param('id', ParsePositiveIntPipe) id: number`.

## Guards

A **guard** decides whether a request may reach the handler. `canActivate()` returns `true` to continue; returning `false` gives a `403 Forbidden`, and throwing lets you pick the error.

The guard gets an **`ExecutionContext`**, which knows the current request *and* which handler and controller it is about to run. That second part makes guards smarter than middleware: they can read **metadata** that decorators put on the handler.

Here is a guard that requires an API key on every route, except routes marked `@Public()`. First the decorator: `SetMetadata()` attaches a key/value pair to whatever it decorates:

<!-- check: file=src/common/public.decorator.ts -->
```ts
import { SetMetadata } from '@nestjs/common';

export const IS_PUBLIC_KEY = 'isPublic';
export const Public = () => SetMetadata(IS_PUBLIC_KEY, true);
```

The guard reads that metadata with the **`Reflector`** service. `getAllAndOverride()` looks at the method first, then at the class, so `@Public()` works on both:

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

## Interceptors

An **interceptor** wraps the handler. Code before `next.handle()` runs before the handler; the handler's result arrives as an RxJS **Observable**, and operators like `tap` and `map` work on it.

This one measures how long the handler took and sends it in a response header:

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

And this one **changes** the result, wrapping it in an envelope `{ data: ... }`:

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

Other common uses: caching (return a stored result *without* calling `next.handle()`), timeouts (the RxJS `timeout` operator) and mapping errors.

## Exception filters

Nest's built-in filter turns every `HttpException` into the familiar `{ message, error, statusCode }` JSON, and everything else into a `500`. A custom **exception filter** lets you handle your own error types too.

Services shouldn't need to know about HTTP. Here the service throws a plain **domain error**:

<!-- check: file=src/tasks/task-locked.error.ts -->
```ts
export class TaskLockedError extends Error {
  constructor(public readonly taskId: number) {
    super(`Task ${taskId} is locked and can't be changed`);
  }
}
```

and a filter, chosen with `@Catch(TaskLockedError)`, turns it into a `409 Conflict`:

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

`@Catch()` with no argument catches **everything**. That's useful for one app-wide format, but then the filter must also handle `HttpException`s and unknown errors itself.

## Binding: global, controller, method

Each kind of class can be applied at three levels:

| Level | How |
|---|---|
| one route | `@UseGuards(G)`, `@UseInterceptors(I)`, `@UsePipes(P)`, `@UseFilters(F)` on the method |
| one controller | the same decorators on the class |
| the whole app | a provider with `APP_GUARD`, `APP_INTERCEPTOR`, `APP_PIPE` or `APP_FILTER` |

Global classes registered as providers can inject other providers (the guard above injects `Reflector`), and e2e tests get them automatically.

## Putting it together

The service throws the domain error when someone deletes a locked task:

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

The controller uses the custom pipe, wraps its results in an envelope, and has one public route:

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

The root module registers the middleware and the global guard, interceptor and filter:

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

## Testing the pipeline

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

The third test shows the order of the lifecycle: without a key, `/tasks/abc` fails in the **guard** (`401`), so the **pipe** never runs; with a key, it gets past the guard and fails in the pipe (`400`).

## Exercises

1. Write a `TrimPipe` that trims every string property of a body object (one level deep), and use it with `@Body(TrimPipe)`.
2. Write a `MaintenanceGuard` that blocks every request with `503 Service Unavailable` when `process.env.MAINTENANCE === 'on'`. Which exception gives a 503?
3. Write an interceptor that adds the header `X-Powered-By: NestJS course` to every response.
4. Write a catch-all exception filter (`@Catch()`) that sends `{ "error": { "status": ..., "message": ... } }` for every error. For unknown errors it must send status `500` and the message `Internal server error`, never the real error message.

## Solutions

::: details Solution 1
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

List `TrimPipe` before validation, so the rules see the trimmed values: `@Body(TrimPipe, new ValidationPipe())`. Careful with a **global** `ValidationPipe`: global pipes run *before* parameter pipes, so it would check the values before they're trimmed.
:::

::: details Solution 2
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

Register it with `{ provide: APP_GUARD, useClass: MaintenanceGuard }`. With several global guards, they run in the order they're registered.
:::

::: details Solution 3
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

Setting the header *before* `next.handle()` is fine here, because the value doesn't depend on the result. Note that interceptors don't run when a guard rejects the request; middleware does.
:::

::: details Solution 4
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

Hiding unknown errors matters for security: a raw error message can reveal table names, file paths or library versions.
:::
