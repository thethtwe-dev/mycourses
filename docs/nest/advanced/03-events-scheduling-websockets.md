# Events, Scheduling & WebSockets

So far, everything happened because a client sent a request. Real apps also need to:

- **react** when something happens inside the app ("a task was completed → update the stats, notify the team"): **events**
- **do work on a schedule** ("every night, clean up old tasks"): **scheduled jobs**
- **push** updates to clients the moment they happen ("a new task appears on everyone's screen"): **WebSockets**

This lesson adds all three to a Tasks app, and shows how they work together.

<!-- check: skip -->
```bash
npm install @nestjs/event-emitter @nestjs/schedule @nestjs/websockets @nestjs/platform-socket.io
```

## Events

Look at this method, written without events:

<!-- check: skip -->
```ts
async complete(id: number) {
  const task = this.markDone(id);
  await this.stats.recordCompletion(task);        // TasksService must know about stats...
  await this.mailer.sendCompletionEmail(task);    // ...and about email...
  this.gateway.broadcastCompleted(task);          // ...and about WebSockets
  return task;
}
```

Every new side effect means another dependency in `TasksService`. With **events**, the service only announces what happened, and other parts of the app **listen**. The service doesn't know who listens, or how many listeners there are.

An event is a plain class that carries the data. Event names are usually `noun.verb`, kept in constants so a typo is a compile error:

<!-- check: file=src/tasks/task.events.ts -->
```ts
export interface Task {
  id: number;
  title: string;
  done: boolean;
  completedAt: Date | null;
}

export const TaskEvents = {
  created: 'task.created',
  completed: 'task.completed',
} as const;

export class TaskCreatedEvent {
  constructor(public readonly task: Task) {}
}

export class TaskCompletedEvent {
  constructor(public readonly task: Task) {}
}
```

The service emits events with `EventEmitter2`, which `EventEmitterModule` provides:

<!-- check: file=src/tasks/tasks.service.ts -->
```ts
import { Injectable, NotFoundException } from '@nestjs/common';
import { EventEmitter2 } from '@nestjs/event-emitter';
import { Task, TaskCompletedEvent, TaskCreatedEvent, TaskEvents } from './task.events.js';

@Injectable()
export class TasksService {
  private tasks: Task[] = [];
  private nextId = 1;

  constructor(private readonly events: EventEmitter2) {}

  findAll(): Task[] {
    return this.tasks;
  }

  create(title: string): Task {
    const task: Task = { id: this.nextId++, title, done: false, completedAt: null };
    this.tasks.push(task);
    this.events.emit(TaskEvents.created, new TaskCreatedEvent(task));
    return task;
  }

  complete(id: number, now = new Date()): Task {
    const task = this.tasks.find((t) => t.id === id);
    if (!task) throw new NotFoundException(`Task ${id} not found`);
    task.done = true;
    task.completedAt = now;
    this.events.emit(TaskEvents.completed, new TaskCompletedEvent(task));
    return task;
  }

  /** Removes tasks that were completed more than `days` days ago. Returns how many. */
  removeCompletedBefore(days: number, now = new Date()): number {
    const limit = now.getTime() - days * 24 * 60 * 60 * 1000;
    const before = this.tasks.length;
    this.tasks = this.tasks.filter((t) => !t.completedAt || t.completedAt.getTime() >= limit);
    return before - this.tasks.length;
  }
}
```

Any provider can listen with `@OnEvent()`. With the `wildcard` option, `task.*` matches every task event:

<!-- check: file=src/stats/stats.service.ts -->
```ts
import { Injectable } from '@nestjs/common';
import { OnEvent } from '@nestjs/event-emitter';
import { TaskCompletedEvent, TaskEvents } from '../tasks/task.events.js';

@Injectable()
export class StatsService {
  completed = 0;
  readonly activity: string[] = [];

  @OnEvent(TaskEvents.completed)
  onCompleted(event: TaskCompletedEvent) {
    this.completed++;
    this.activity.push(`completed #${event.task.id}`);
  }

  @OnEvent('task.*')
  onAnyTaskEvent(event: { task: { id: number } }) {
    this.activity.push(`event for #${event.task.id}`);
  }
}
```

Things to know about events:

- `emit()` calls the listeners **synchronously**, right away, in the same request.
- A listener that throws doesn't break the request: Nest catches the error and logs it. (Set `suppressErrors: false` in the `@OnEvent()` options to let the error reach the emitter instead.)
- With `@OnEvent(name, { async: true })` the listener runs later, outside the request, and its errors don't reach the emitter.
- `await events.emitAsync(name, payload)` waits for all listeners, including `async` ones that return promises.
- Events stay **inside one process**. To reach other services or survive a restart, use a message queue (Nest has `@nestjs/bullmq` for queues and `@nestjs/microservices` for message brokers).

## Scheduled jobs

`@nestjs/schedule` runs methods on a timetable. Three decorators cover most needs:

| Decorator | Runs |
|---|---|
| `@Cron('0 3 * * *')` or `@Cron(CronExpression.EVERY_DAY_AT_3AM)` | on a calendar schedule |
| `@Interval(60_000)` | every 60 seconds, starting when the app starts |
| `@Timeout(5_000)` | once, 5 seconds after the app starts |

A **cron expression** has five fields (six with seconds at the front):

```
┌──────── minute (0-59)
│ ┌────── hour (0-23)
│ │ ┌──── day of month (1-31)
│ │ │ ┌── month (1-12)
│ │ │ │ ┌ day of week (0-6, Sunday = 0)
│ │ │ │ │
0 3 * * *      every day at 03:00
*/15 * * * *   every 15 minutes
0 9 * * 1-5    09:00 Monday to Friday
```

The `CronExpression` enum has ready-made ones, like `EVERY_HOUR` and `EVERY_WEEKDAY`.

<!-- check: file=src/cleanup/cleanup.service.ts -->
```ts
import { Injectable, Logger } from '@nestjs/common';
import { Cron, CronExpression } from '@nestjs/schedule';
import { TasksService } from '../tasks/tasks.service.js';

@Injectable()
export class CleanupService {
  private readonly logger = new Logger(CleanupService.name);

  constructor(private readonly tasks: TasksService) {}

  @Cron(CronExpression.EVERY_DAY_AT_3AM, { name: 'cleanup', timeZone: 'Asia/Yangon' })
  run(now = new Date()): number {
    const removed = this.tasks.removeCompletedBefore(30, now);
    this.logger.log(`removed ${removed} old completed tasks`);
    return removed;
  }
}
```

Two tips:

- Keep the job's logic in a normal method that you can call directly. Tests then call `run()` instead of waiting until 3 AM.
- Every app instance runs the schedule. With three instances behind a load balancer, the job runs **three times**. Use a lock so that only one instance runs it (Nest has `@nestjs/locks` for this), or run jobs in a separate worker process.

`SchedulerRegistry` lets you inspect and control jobs at runtime: `getCronJob('cleanup').stop()`, add intervals on the fly, and so on.

## WebSockets

HTTP is request → response: the server can't speak first. A **WebSocket** is a long-lived, two-way connection: once it's open, **both** sides can send messages at any time. That's what chat apps, live dashboards and multiplayer games use.

Nest supports WebSockets through **gateways**. With the `@nestjs/platform-socket.io` adapter, a gateway uses **Socket.IO**, a popular library that adds automatic reconnection, rooms and acknowledgements on top of WebSockets.

<!-- check: file=src/tasks/tasks.gateway.ts -->
```ts
import { Logger } from '@nestjs/common';
import { OnEvent } from '@nestjs/event-emitter';
import {
  ConnectedSocket, MessageBody, OnGatewayConnection, SubscribeMessage, WebSocketGateway, WebSocketServer,
} from '@nestjs/websockets';
import type { Server, Socket } from 'socket.io';
import { TaskCompletedEvent, TaskCreatedEvent, TaskEvents } from './task.events.js';
import { TasksService } from './tasks.service.js';

@WebSocketGateway({ cors: { origin: ['https://tasks.example.com'] } })
export class TasksGateway implements OnGatewayConnection {
  private readonly logger = new Logger(TasksGateway.name);

  @WebSocketServer()
  server: Server;

  constructor(private readonly tasks: TasksService) {}

  handleConnection(client: Socket) {
    this.logger.log(`client connected: ${client.id}`);
  }

  // client → server: the return value is sent back as the acknowledgement
  @SubscribeMessage('tasks:list')
  list() {
    return this.tasks.findAll();
  }

  @SubscribeMessage('tasks:watch')
  watch(@MessageBody() taskId: number, @ConnectedSocket() client: Socket) {
    void client.join(`task:${taskId}`);           // a room just for this task
    return { watching: taskId };
  }

  // server → clients: events from the service are pushed to everyone
  @OnEvent(TaskEvents.created)
  onCreated(event: TaskCreatedEvent) {
    this.server.emit('task:created', event.task);
  }

  @OnEvent(TaskEvents.completed)
  onCompleted(event: TaskCompletedEvent) {
    this.server.to(`task:${event.task.id}`).emit('task:completed', event.task);   // only watchers
  }
}
```

| In a gateway | Means |
|---|---|
| `@SubscribeMessage('name')` | handle a message from a client; the return value is the reply |
| `@MessageBody()`, `@ConnectedSocket()` | the message data, and the client's socket |
| `@WebSocketServer()` | the Socket.IO server, to send messages |
| `server.emit(...)` | send to every connected client |
| `server.to(room).emit(...)` | send only to the clients in a room |
| `client.join(room)` | add a client to a room |

Guards, pipes, interceptors and filters work in gateways too. A client connects from the browser with the `socket.io-client` package:

<!-- check: skip -->
```ts
import { io } from 'socket.io-client';

const socket = io('https://api.tasks.example.com');
socket.on('task:created', (task) => console.log('new task:', task.title));
const tasks = await socket.emitWithAck('tasks:list');
```

## Wiring it up

<!-- check: file=src/tasks/tasks.controller.ts -->
```ts
import { Body, Controller, Get, HttpCode, Param, ParseIntPipe, Post } from '@nestjs/common';
import { StatsService } from '../stats/stats.service.js';
import { TasksService } from './tasks.service.js';

@Controller()
export class TasksController {
  constructor(
    private readonly tasks: TasksService,
    private readonly stats: StatsService,
  ) {}

  @Post('tasks')
  create(@Body() body: { title: string }) {
    return this.tasks.create(body.title);
  }

  @Post('tasks/:id/complete')
  @HttpCode(200)
  complete(@Param('id', ParseIntPipe) id: number) {
    return this.tasks.complete(id);
  }

  @Get('stats')
  getStats() {
    return { completed: this.stats.completed, activity: this.stats.activity };
  }
}
```

<!-- check: file=src/app.module.ts -->
```ts
import { Module } from '@nestjs/common';
import { EventEmitterModule } from '@nestjs/event-emitter';
import { ScheduleModule } from '@nestjs/schedule';
import { CleanupService } from './cleanup/cleanup.service.js';
import { StatsService } from './stats/stats.service.js';
import { TasksController } from './tasks/tasks.controller.js';
import { TasksGateway } from './tasks/tasks.gateway.js';
import { TasksService } from './tasks/tasks.service.js';

@Module({
  imports: [EventEmitterModule.forRoot({ wildcard: true }), ScheduleModule.forRoot()],
  controllers: [TasksController],
  providers: [TasksService, StatsService, CleanupService, TasksGateway],
})
export class AppModule {}
```

A gateway is a provider: list it in `providers`. It shares the HTTP server's port by default, so `http://localhost:3000` serves both the REST API and the WebSocket connections.

## Testing

Unit tests call the job and the listeners directly:

<!-- check: file=src/cleanup/cleanup.service.spec.ts -->
```ts
import { EventEmitter2 } from '@nestjs/event-emitter';
import { TasksService } from '../tasks/tasks.service.js';
import { CleanupService } from './cleanup.service.js';

describe('CleanupService', () => {
  it('removes tasks completed more than 30 days ago', () => {
    const tasks = new TasksService(new EventEmitter2());
    tasks.create('old');
    tasks.create('recent');
    tasks.create('open');
    tasks.complete(1, new Date('2026-01-01'));
    tasks.complete(2, new Date('2026-02-20'));

    const removed = new CleanupService(tasks).run(new Date('2026-03-01'));

    expect(removed).toBe(1);
    expect(tasks.findAll().map((t) => t.title)).toEqual(['recent', 'open']);
  });
});
```

You can create services with `new` in unit tests, without a testing module, when that's simpler. Here a real `EventEmitter2` with no listeners is enough.

The e2e test starts a **real server** on a random free port (`listen(0)`), so a Socket.IO client can connect to it:

<!-- check: file=test/realtime.e2e-spec.ts -->
```ts
import { Test } from '@nestjs/testing';
import { INestApplication } from '@nestjs/common';
import { SchedulerRegistry } from '@nestjs/schedule';
import type { Server } from 'node:http';
import type { AddressInfo } from 'node:net';
import { io, type Socket } from 'socket.io-client';
import request from 'supertest';
import { AppModule } from '../src/app.module.js';

describe('Events, jobs & WebSockets (e2e)', () => {
  let app: INestApplication<Server>;      // a real Node.js HTTP server this time
  let client: Socket;

  beforeEach(async () => {
    const moduleRef = await Test.createTestingModule({ imports: [AppModule] }).compile();
    app = moduleRef.createNestApplication({ logger: false });
    await app.listen(0);
    const { port } = app.getHttpServer().address() as AddressInfo;
    client = io(`http://localhost:${port}`, { transports: ['websocket'] });
    await new Promise<void>((resolve) => client.on('connect', () => resolve()));
  });

  afterEach(async () => {
    client.disconnect();
    await app.close();
  });

  const nextMessage = <T>(name: string) => new Promise<T>((resolve) => client.once(name, resolve));

  it('pushes new tasks to connected clients', async () => {
    const pushed = nextMessage<{ id: number; title: string }>('task:created');
    await request(app.getHttpServer()).post('/tasks').send({ title: 'Live!' }).expect(201);
    expect(await pushed).toMatchObject({ id: 1, title: 'Live!', done: false });
  });

  it('answers messages with an acknowledgement', async () => {
    await request(app.getHttpServer()).post('/tasks').send({ title: 'A' });
    const tasks = await client.emitWithAck('tasks:list');
    expect(tasks.map((t: { title: string }) => t.title)).toEqual(['A']);
  });

  it('sends completions only to clients watching that task', async () => {
    await request(app.getHttpServer()).post('/tasks').send({ title: 'Watched' });
    expect(await client.emitWithAck('tasks:watch', 1)).toEqual({ watching: 1 });

    const completed = nextMessage<{ done: boolean }>('task:completed');
    await request(app.getHttpServer()).post('/tasks/1/complete').expect(200);
    expect((await completed).done).toBe(true);
  });

  it('runs the event listeners', async () => {
    await request(app.getHttpServer()).post('/tasks').send({ title: 'Count me' });
    await request(app.getHttpServer()).post('/tasks/1/complete');
    const res = await request(app.getHttpServer()).get('/stats').expect(200);
    expect(res.body).toEqual({
      completed: 1,
      activity: ['event for #1', 'completed #1', 'event for #1'],
    });
  });

  it('registers the cleanup job', () => {
    const job = app.get(SchedulerRegistry).getCronJob('cleanup');
    expect(job.cronTime.source).toBe('0 03 * * *');
  });
});
```

Look at the `activity` in the fourth test: creating the task fired only the wildcard listener, and completing it fired both listeners, `task.completed` first because it was registered first.

## Exercises

1. Add a `task.deleted` event with a `DELETE /tasks/:id` route. Make `StatsService` count deletions, and the gateway push `task:deleted` to everyone.
2. Add a job that logs the number of open tasks **every 10 minutes**. Write its cron expression by hand, and find the matching `CronExpression` value.
3. Make the `tasks:watch` handler reject anything that isn't a positive integer. (Hint: pipes work on `@MessageBody()` too; in gateways, throw `WsException` from `@nestjs/websockets`.)
4. Why is the WebSocket `cors` option needed, and what would `origin: '*'` allow?

## Solutions

::: details Solution 1
```ts
import { Delete, HttpCode, Injectable, Param, ParseIntPipe } from '@nestjs/common';
import { EventEmitter2, OnEvent } from '@nestjs/event-emitter';

export class TaskDeletedEvent {
  constructor(public readonly taskId: number) {}
}

@Injectable()
export class TasksService {
  private tasks: { id: number; title: string }[] = [];

  constructor(private readonly events: EventEmitter2) {}

  remove(id: number): void {
    this.tasks = this.tasks.filter((t) => t.id !== id);
    this.events.emit('task.deleted', new TaskDeletedEvent(id));
  }
}

// in StatsService:
export class StatsListener {
  deleted = 0;

  @OnEvent('task.deleted')
  onDeleted() {
    this.deleted++;
  }
}

// in the controller:
export class TasksController {
  constructor(private readonly tasks: TasksService) {}

  @Delete('tasks/:id')
  @HttpCode(204)
  remove(@Param('id', ParseIntPipe) id: number) {
    this.tasks.remove(id);
  }
}
```

In the gateway, add `@OnEvent('task.deleted') onDeleted(event: TaskDeletedEvent) { this.server.emit('task:deleted', { id: event.taskId }); }`. Note that the `task.*` wildcard listener in `StatsService` also receives this event, and it expects `event.task.id`, which a `TaskDeletedEvent` doesn't have. Either give every task event the same shape, or make the wildcard listener check what it got.
:::

::: details Solution 2
`*/10 * * * *` means "every minute that is divisible by 10". The enum value is `CronExpression.EVERY_10_MINUTES`.

```ts
import { Injectable, Logger } from '@nestjs/common';
import { Cron, CronExpression } from '@nestjs/schedule';
import { TasksService } from '../tasks/tasks.service.js';

@Injectable()
export class OpenTasksReporter {
  private readonly logger = new Logger(OpenTasksReporter.name);

  constructor(private readonly tasks: TasksService) {}

  @Cron(CronExpression.EVERY_10_MINUTES)
  report() {
    const open = this.tasks.findAll().filter((t) => !t.done).length;
    this.logger.log(`${open} open tasks`);
  }
}
```
:::

::: details Solution 3
```ts
import { ArgumentMetadata, Injectable, PipeTransform } from '@nestjs/common';
import { ConnectedSocket, MessageBody, SubscribeMessage, WebSocketGateway, WsException } from '@nestjs/websockets';
import type { Socket } from 'socket.io';

@Injectable()
export class WsPositiveIntPipe implements PipeTransform {
  transform(value: unknown, _metadata: ArgumentMetadata) {
    if (typeof value !== 'number' || !Number.isInteger(value) || value < 1) {
      throw new WsException('taskId must be a positive integer');
    }
    return value;
  }
}

@WebSocketGateway()
export class TasksGateway {
  @SubscribeMessage('tasks:watch')
  watch(@MessageBody(WsPositiveIntPipe) taskId: number, @ConnectedSocket() client: Socket) {
    void client.join(`task:${taskId}`);
    return { watching: taskId };
  }
}
```

A `WsException` doesn't produce an HTTP status. Nest's WebSocket exception filter sends an `exception` message to the client, with `status: 'error'` and `message: 'taskId must be a positive integer'`. Listen for it with `socket.on('exception', ...)`.
:::

::: details Solution 4
The Socket.IO connection starts with an HTTP request from the browser, and browsers apply CORS to it, like any cross-origin request. Without a CORS setting, a frontend on another domain can't connect. `origin: '*'` would let a page on **any** website open a connection to your server from a visitor's browser. That's fine for a public read-only feed, but not for anything that relies on the user's cookies or shows private data. List your own frontends' origins instead.
:::
