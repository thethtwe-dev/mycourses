# Event၊ Scheduling နဲ့ WebSocket

အခုထိ အရာအားလုံးက client က request ပို့လို့ ဖြစ်ခဲ့တာပါ။ တကယ့် app တွေက ဒါတွေလည်း လုပ်ဖို့ လိုပါတယ်:

- app ထဲမှာ တစ်ခုခု ဖြစ်တဲ့အခါ **တုံ့ပြန်ခြင်း** ("task တစ်ခု ပြီးသွားပြီ → stats ကို update လုပ်၊ အဖွဲ့ကို အသိပေး"): **event**
- **အချိန်ဇယားအတိုင်း အလုပ်လုပ်ခြင်း** ("ညတိုင်း task အဟောင်းတွေကို ရှင်းလင်း"): **scheduled job**
- update တွေကို ဖြစ်တဲ့အချိန်မှာပဲ client တွေဆီ **push လုပ်ခြင်း** ("task အသစ်က လူတိုင်းရဲ့ screen ပေါ် ပေါ်လာ"): **WebSocket**

ဒီသင်ခန်းစာက သုံးမျိုးလုံးကို Tasks app ထဲ ထည့်ပြီး ဘယ်လို ပူးပေါင်းအလုပ်လုပ်လဲ ပြပါတယ်။

<!-- check: skip -->
```bash
npm install @nestjs/event-emitter @nestjs/schedule @nestjs/websockets @nestjs/platform-socket.io
```

## Event များ

Event မသုံးဘဲ ရေးထားတဲ့ ဒီ method ကို ကြည့်ပါ:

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

Side effect အသစ်တိုင်းက `TasksService` မှာ dependency တစ်ခု ထပ်တိုးတာပါ။ **Event** တွေနဲ့ဆိုရင် service က ဘာဖြစ်ခဲ့လဲ ကြေညာရုံပဲ လုပ်ပြီး app ရဲ့ တခြားအစိတ်အပိုင်းတွေက **နားထောင်** ပါတယ်။ ဘယ်သူ နားထောင်လဲ၊ listener ဘယ်နှစ်ခု ရှိလဲ service က မသိပါဘူး။

Event ဆိုတာ data ကို သယ်ဆောင်တဲ့ ရိုးရိုး class ပါ။ Event နာမည်တွေက များသောအားဖြင့် `noun.verb` ဖြစ်ပြီး စာလုံးပေါင်းမှားရင် compile error ဖြစ်အောင် constant တွေထဲ ထားပါတယ်:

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

Service က `EventEmitterModule` provide လုပ်ပေးတဲ့ `EventEmitter2` နဲ့ event တွေကို emit လုပ်ပါတယ်:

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

ဘယ် provider မဆို `@OnEvent()` နဲ့ နားထောင်နိုင်ပါတယ်။ `wildcard` option နဲ့ဆိုရင် `task.*` က task event တိုင်းနဲ့ ကိုက်ပါတယ်:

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

Event တွေအကြောင်း သိထားရမှာတွေ:

- `emit()` က listener တွေကို request တစ်ခုတည်းထဲမှာ ချက်ချင်း **synchronous** ခေါ်ပါတယ်။
- Throw လုပ်တဲ့ listener က request ကို မပျက်စေပါဘူး: Nest က error ကို ဖမ်းပြီး log ထုတ်ပါတယ်။ (Error ကို emitter ဆီ ရောက်စေချင်ရင် `@OnEvent()` option မှာ `suppressErrors: false` ထားပါ။)
- `@OnEvent(name, { async: true })` နဲ့ဆိုရင် listener က request ပြင်ပမှာ နောက်မှ run ပြီး သူ့ error တွေက emitter ဆီ မရောက်ပါဘူး။
- `await events.emitAsync(name, payload)` က promise ပြန်ပေးတဲ့ `async` listener တွေ အပါအဝင် listener အားလုံးကို စောင့်ပါတယ်။
- Event တွေက **process တစ်ခုတည်းအတွင်းမှာပဲ** ရှိပါတယ်။ တခြား service တွေဆီ ရောက်ဖို့ ဒါမှမဟုတ် restart ကို ကျော်လွန်ဖို့ message queue ကို သုံးပါ (Nest မှာ queue အတွက် `@nestjs/bullmq`၊ message broker အတွက် `@nestjs/microservices` ရှိပါတယ်)။

## Scheduled job များ

`@nestjs/schedule` က method တွေကို အချိန်ဇယားအတိုင်း run ပါတယ်။ Decorator သုံးခုက လိုအပ်ချက် အများစုကို ဖြည့်ဆည်းပါတယ်:

| Decorator | Run တဲ့အချိန် |
|---|---|
| `@Cron('0 3 * * *')` ဒါမှမဟုတ် `@Cron(CronExpression.EVERY_DAY_AT_3AM)` | ပြက္ခဒိန် အချိန်ဇယားအတိုင်း |
| `@Interval(60_000)` | app စတဲ့အချိန်ကနေ 60 စက္ကန့်တိုင်း |
| `@Timeout(5_000)` | app စပြီး 5 စက္ကန့်အကြာမှာ တစ်ကြိမ် |

**Cron expression** မှာ field ငါးခု (အရှေ့မှာ စက္ကန့်ပါရင် ခြောက်ခု) ရှိပါတယ်:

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

`CronExpression` enum မှာ `EVERY_HOUR`၊ `EVERY_WEEKDAY` လို အသင့်လုပ်ပြီးသား expression တွေ ရှိပါတယ်။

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

အကြံပြုချက် နှစ်ခု:

- Job ရဲ့ logic ကို တိုက်ရိုက် ခေါ်လို့ရတဲ့ ရိုးရိုး method ထဲမှာ ထားပါ။ ဒါမှ test တွေက မနက် 3 နာရီအထိ စောင့်မယ့်အစား `run()` ကို ခေါ်လို့ရပါတယ်။
- App instance တိုင်းက schedule ကို run ပါတယ်။ Load balancer နောက်မှာ instance သုံးခု ရှိရင် job က **သုံးကြိမ်** run ပါတယ်။ Instance တစ်ခုတည်းပဲ run အောင် lock ကို သုံးပါ (Nest မှာ ဒီအတွက် `@nestjs/locks` ရှိပါတယ်)၊ ဒါမှမဟုတ် job တွေကို သီးခြား worker process ထဲမှာ run ပါ။

`SchedulerRegistry` နဲ့ runtime မှာ job တွေကို စစ်ဆေး ထိန်းချုပ်နိုင်ပါတယ်: `getCronJob('cleanup').stop()`၊ interval တွေကို ချက်ချင်း ထည့်ခြင်း စသည်ဖြင့်။

## WebSocket များ

HTTP က request → response ပါ: server က အရင် စကားမပြောနိုင်ပါဘူး။ **WebSocket** ဆိုတာ သက်တမ်းရှည်တဲ့ နှစ်လမ်းသွား connection ပါ: ဖွင့်ပြီးတာနဲ့ **နှစ်ဖက်လုံး** က ဘယ်အချိန်မဆို message ပို့နိုင်ပါတယ်။ Chat app၊ live dashboard နဲ့ multiplayer game တွေက အဲဒါကို သုံးပါတယ်။

Nest က WebSocket ကို **gateway** တွေကနေ support လုပ်ပါတယ်။ `@nestjs/platform-socket.io` adapter နဲ့ဆိုရင် gateway က WebSocket ပေါ်မှာ အလိုအလျောက် ပြန်ချိတ်ခြင်း၊ room နဲ့ acknowledgement တွေ ထပ်ထည့်ပေးတဲ့ လူကြိုက်များ library **Socket.IO** ကို သုံးပါတယ်။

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

| Gateway ထဲမှာ | အဓိပ္ပာယ် |
|---|---|
| `@SubscribeMessage('name')` | client ကနေ message ကို ကိုင်တွယ်၊ return value က အဖြေ |
| `@MessageBody()`၊ `@ConnectedSocket()` | message data နဲ့ client ရဲ့ socket |
| `@WebSocketServer()` | message ပို့ဖို့ Socket.IO server |
| `server.emit(...)` | ချိတ်ထားတဲ့ client တိုင်းဆီ ပို့ |
| `server.to(room).emit(...)` | room တစ်ခုထဲက client တွေဆီပဲ ပို့ |
| `client.join(room)` | client ကို room ထဲ ထည့် |

Guard၊ pipe၊ interceptor နဲ့ filter တွေက gateway တွေမှာလည်း အလုပ်လုပ်ပါတယ်။ Client က browser ကနေ `socket.io-client` package နဲ့ ချိတ်ပါတယ်:

<!-- check: skip -->
```ts
import { io } from 'socket.io-client';

const socket = io('https://api.tasks.example.com');
socket.on('task:created', (task) => console.log('new task:', task.title));
const tasks = await socket.emitWithAck('tasks:list');
```

## ချိတ်ဆက်ခြင်း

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

Gateway ဆိုတာ provider တစ်ခုပါ: `providers` ထဲ စာရင်းသွင်းပါ။ Default အားဖြင့် HTTP server ရဲ့ port ကို မျှသုံးတာမို့ `http://localhost:3000` က REST API ရော WebSocket connection ရော နှစ်ခုလုံးကို ဆောင်ရွက်ပေးပါတယ်။

## Testing

Unit test တွေက job နဲ့ listener တွေကို တိုက်ရိုက် ခေါ်ပါတယ်:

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

ပိုရိုးရှင်းရင် unit test တွေမှာ testing module မပါဘဲ service တွေကို `new` နဲ့ ဖန်တီးလို့ရပါတယ်။ ဒီမှာ listener မရှိတဲ့ တကယ့် `EventEmitter2` တစ်ခုနဲ့ လုံလောက်ပါတယ်။

e2e test က Socket.IO client ချိတ်နိုင်အောင် ကျပန်း အားနေတဲ့ port (`listen(0)`) ပေါ်မှာ **တကယ့် server** ကို စပါတယ်:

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

စတုတ္ထ test ထဲက `activity` ကို ကြည့်ပါ: task ဖန်တီးတာက wildcard listener ကိုပဲ နှိုးပြီး ပြီးမြောက်တာက listener နှစ်ခုလုံးကို နှိုးပါတယ်၊ `task.completed` က အရင် register လုပ်ထားလို့ အရင် run ပါတယ်။

## လေ့ကျင့်ခန်းများ

1. `DELETE /tasks/:id` route နဲ့ `task.deleted` event ကို ထည့်ပါ။ `StatsService` က ဖျက်တာတွေကို ရေတွက်ပြီး gateway က `task:deleted` ကို လူတိုင်းဆီ push လုပ်အောင် လုပ်ပါ။
2. မပြီးသေးတဲ့ task အရေအတွက်ကို **10 မိနစ်တိုင်း** log ထုတ်တဲ့ job တစ်ခု ထည့်ပါ။ Cron expression ကို ကိုယ်တိုင် ရေးပြီး ကိုက်ညီတဲ့ `CronExpression` တန်ဖိုးကို ရှာပါ။
3. `tasks:watch` handler က positive integer မဟုတ်တာ မှန်သမျှကို ငြင်းပယ်အောင် လုပ်ပါ။ (Hint: pipe တွေက `@MessageBody()` မှာလည်း အလုပ်လုပ်ပါတယ်၊ gateway တွေမှာ `@nestjs/websockets` က `WsException` ကို throw လုပ်ပါ။)
4. WebSocket ရဲ့ `cors` option က ဘာလို့ လိုတာလဲ၊ `origin: '*'` က ဘာကို ခွင့်ပြုမှာလဲ?

## အဖြေများ

::: details အဖြေ ၁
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

Gateway ထဲမှာ `@OnEvent('task.deleted') onDeleted(event: TaskDeletedEvent) { this.server.emit('task:deleted', { id: event.taskId }); }` ကို ထည့်ပါ။ `StatsService` ထဲက `task.*` wildcard listener ကလည်း ဒီ event ကို ရပြီး `TaskDeletedEvent` မှာ မရှိတဲ့ `event.task.id` ကို မျှော်လင့်တာကို သတိပြုပါ။ Task event တိုင်းကို ပုံသဏ္ဌာန် တူအောင် လုပ်ပါ၊ ဒါမှမဟုတ် wildcard listener က ဘာရလဲ စစ်ပါစေ။
:::

::: details အဖြေ ၂
`*/10 * * * *` က "10 နဲ့ စားလို့ပြတ်တဲ့ မိနစ်တိုင်း" ကို ဆိုလိုပါတယ်။ Enum တန်ဖိုးက `CronExpression.EVERY_10_MINUTES` ပါ။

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

::: details အဖြေ ၃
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

`WsException` က HTTP status မထုတ်ပါဘူး။ Nest ရဲ့ WebSocket exception filter က client ဆီ `status: 'error'` နဲ့ `message: 'taskId must be a positive integer'` ပါတဲ့ `exception` message ကို ပို့ပါတယ်။ `socket.on('exception', ...)` နဲ့ နားထောင်ပါ။
:::

::: details အဖြေ ၄
Socket.IO connection က browser ကနေ HTTP request တစ်ခုနဲ့ စတာမို့ browser တွေက တခြား cross-origin request တွေလိုပဲ CORS ကို apply လုပ်ပါတယ်။ CORS setting မရှိရင် တခြား domain ပေါ်က frontend က ချိတ်လို့ မရပါဘူး။ `origin: '*'` က **ဘယ်** website ပေါ်က page ကမဆို visitor ရဲ့ browser ကနေ ကိုယ့် server ကို connection ဖွင့်ခွင့် ပေးပါလိမ့်မယ်။ Public read-only feed အတွက် အဆင်ပြေပေမဲ့ user ရဲ့ cookie ကို အားကိုးတဲ့ ဒါမှမဟုတ် private data ပြတဲ့ အရာအတွက် မသင့်တော်ပါဘူး။ ကိုယ့် frontend တွေရဲ့ origin ကိုပဲ စာရင်းပြုစုပါ။
:::
