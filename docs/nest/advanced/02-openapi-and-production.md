# OpenAPI, Versioning & Rate Limiting

Your API works. This lesson gets it ready for **other people** and for **production**: interactive documentation that's generated from the code, versioned URLs so you can change the API without breaking existing clients, rate limits against abuse, and the settings every deployed app needs.

## One place for app setup

Some settings belong to the **app object**, not to a module: the global prefix, versioning, CORS and the docs. If you put them straight into `main.ts`, your e2e tests (which never run `main.ts`) test a different app from the one you deploy. Put them in a function that both use:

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

## OpenAPI documentation with Swagger

**OpenAPI** is a standard format that describes an API: its paths, parameters, bodies and responses. From that description, tools generate interactive docs, client libraries and tests. The `@nestjs/swagger` package builds the description **from your code**, so it can't drift away from what the API really does.

<!-- check: skip -->
```bash
npm install @nestjs/swagger
```

After `SwaggerModule.setup('docs', ...)`, open `http://localhost:3000/docs` for the **Swagger UI**: every endpoint, with a "Try it out" button. The raw OpenAPI JSON is at `/docs-json`; give it to frontend developers or to a client generator.

Swagger finds routes and parameters by itself. DTO properties need `@ApiProperty()`, because TypeScript types don't exist at runtime:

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

Import `PartialType` (and `PickType`, `OmitType`) from **`@nestjs/swagger`** instead of `@nestjs/mapped-types`. They work the same, but they also copy the `@ApiProperty()` information.

Controller decorators describe the rest: a group name, authentication, and the possible responses:

| Decorator | Documents |
|---|---|
| `@ApiTags('tasks')` | groups the routes in the UI |
| `@ApiBearerAuth()` | the route needs a bearer token |
| `@ApiOkResponse({ type: TaskDto })`, `@ApiCreatedResponse(...)` | the success response and its body |
| `@ApiNotFoundResponse()`, `@ApiBadRequestResponse()` ... | error responses |
| `@ApiOperation({ summary: '...' })` | a short description |
| `@ApiQuery()`, `@ApiParam()` | extra details on parameters |

::: tip The Swagger CLI plugin
Writing `@ApiProperty()` on every property gets tedious. The Nest CLI has a plugin that adds it automatically from your TypeScript types and comments. Enable it in `nest-cli.json` with `"compilerOptions": { "plugins": ["@nestjs/swagger"] }`; it works when you build with `nest build`.
:::

## Versioning

Once other apps use your API, you can't change a response shape without breaking them. **Versioning** lets old and new shapes live side by side. With `VersioningType.URI` the version is part of the path, `/api/v1/tasks` and `/api/v2/tasks`, which is the easiest kind to see and test.

`defaultVersion: '1'` puts every route into version 1. A route opts into another version with `@Version()`, or a whole controller with `@Controller({ path, version })`. `VERSION_NEUTRAL` means "no version in the path", for routes like health checks.

Here, version 2 of the list endpoint returns a paginated object instead of a plain array:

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

Keep old versions around until their clients have moved, announce the end date, and then remove them. A version is a promise to the people using it.

## Rate limiting

Without limits, one client (a buggy script or an attacker) can send thousands of requests per second: guessing passwords, scraping data, or simply overloading the server. **`@nestjs/throttler`** counts requests per client IP and answers **`429 Too Many Requests`** above the limit.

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

`@Throttle()` changes the limit for one route or controller (stricter limits fit login and signup routes), and `@SkipThrottle()` turns it off. Every response carries the limit in headers, so well-behaved clients can slow down by themselves:

```
X-RateLimit-Limit: 3
X-RateLimit-Remaining: 0
X-RateLimit-Reset: 60
```

and a blocked request gets a `Retry-After` header with the seconds to wait.

::: warning Behind a proxy, and with several servers
Behind a load balancer or reverse proxy, every request seems to come from the proxy's IP. In Express, `app.set('trust proxy', 1)` makes it use the client IP from the `X-Forwarded-For` header instead. The default storage is in memory, so with several app instances each one counts separately; a shared store such as Redis fixes that.
:::

## Health checks

Load balancers, Docker and Kubernetes regularly ask an app "are you alive?". Answer with a cheap, unversioned endpoint, excluded from the global prefix and from rate limiting:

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

For checks that also test the database or other services, the official `@nestjs/terminus` package provides ready-made health indicators.

## Testing it all

The test calls the same `configureApp()` as `main.ts`:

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

## A production checklist

| Topic | What to do |
|---|---|
| **Build** | `npm run build` compiles to `dist/`; run `node dist/main.js` (or `npm run start:prod`). Never run `start:dev` in production. |
| **Configuration** | everything from environment variables, validated at startup ([lesson](../intermediate/04-config-and-testing)) |
| **Database** | `synchronize: false`, run migrations on deploy |
| **Security headers** | add the `helmet` middleware: `app.use(helmet())` |
| **CORS** | allow only your own frontends' origins |
| **Limits** | rate limiting; also limit body size (Nest's default JSON limit is 100 kB) |
| **Logs** | `NestFactory.create(AppModule, { logger: new ConsoleLogger({ json: true }) })` writes one JSON object per line, which log tools can search |
| **Shutdown** | `app.enableShutdownHooks()`, so `docker stop` lets requests finish and closes connections |
| **Health** | a `/health` endpoint for the load balancer |
| **Errors** | never send stack traces or internal messages to clients |

You'll put several of these into practice in the final project, and the [Docker & Deployment](/docker/) course shows how to ship it.

## Exercises

1. Add `@ApiOperation({ summary })` to every route of `TasksController`, and `@ApiQuery` docs for a `search` query parameter.
2. Make the whole controller version 2 in a new `TasksV2Controller` with `@Controller({ path: 'tasks', version: '2' })`. What happens to `GET /api/v2/tasks` if both controllers define it?
3. Give `GET` requests a separate, larger limit of 300 per minute, while other methods keep 100. (Hint: `ThrottlerModule.forRoot` accepts several named throttlers, and a throttler has a `skipIf` option.)
4. Add the `helmet` middleware to `configureApp()`. Which response headers appear?

## Solutions

::: details Solution 1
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

::: details Solution 2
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

Two handlers for the same method, path and version are a conflict: the one registered first wins, so remove `findAllV2` from the v1 controller. A separate controller per version keeps each version's code together, which makes it easy to delete later.
:::

::: details Solution 3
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

Every request is checked against each throttler that doesn't skip it.
:::

::: details Solution 4
<!-- check: skip -->
```ts
import helmet from 'helmet';

export function configureApp(app: INestApplication): INestApplication {
  app.use(helmet());
  // ...the rest as before
  return app;
}
```

After `npm install helmet`, responses get headers such as `Content-Security-Policy`, `Strict-Transport-Security`, `X-Content-Type-Options: nosniff` and `X-Frame-Options: SAMEORIGIN`, and the `X-Powered-By: Express` header disappears. They tell browsers to block common attacks like clickjacking and content-type sniffing. Note that the Swagger UI page needs a relaxed `Content-Security-Policy`; many apps only enable the docs outside production.
:::
