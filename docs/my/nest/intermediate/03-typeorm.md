# TypeORM နဲ့ Database

အခုထိ task တွေက array ထဲမှာ ရှိခဲ့တာမို့ app ပြန်စတိုင်း ပျောက်သွားပါတယ်။ တကယ့် app တွေက data ကို **database** ထဲမှာ သိမ်းပါတယ်။ ဒီသင်ခန်းစာမှာ Nest ကို SQL database နဲ့ **TypeORM** သုံးပြီး ချိတ်ပါမယ်၊ TypeORM က ORM (object-relational mapper) တစ်ခုပါ: ကိုယ်က TypeScript class နဲ့ object တွေနဲ့ အလုပ်လုပ်ပြီး TypeORM က SQL ကို ရေးပေးပါတယ်။

သင်ယူနေတုန်း **SQLite** ကို သုံးပါမယ်။ Database တစ်ခုလုံးက file တစ်ခုတည်း (ဒါမှမဟုတ် memory) ထဲမှာ ရှိတာမို့ install လုပ်စရာ ဘာမှ မလိုပါဘူး။ Production အတွက် **PostgreSQL** ကို ပြောင်းဖို့ဆိုရင် configuration စာကြောင်း အနည်းငယ်ပဲ ပြောင်းရပါတယ်။

## Setup

<!-- check: skip -->
```bash
npm install @nestjs/typeorm typeorm better-sqlite3
npm install pg                 # later, for PostgreSQL
```

Root module ထဲမှာ `TypeOrmModule.forRoot()` နဲ့ တစ်ကြိမ် ချိတ်ပါ:

```ts
import { Module } from '@nestjs/common';
import { TypeOrmModule } from '@nestjs/typeorm';

@Module({
  imports: [
    TypeOrmModule.forRoot({
      type: 'better-sqlite3',
      database: 'tasks.sqlite',      // a file; ':memory:' for a throw-away database
      autoLoadEntities: true,        // use every entity registered with forFeature()
      synchronize: true,             // create/alter tables from the entities — development only!
    }),
  ],
})
export class AppModule {}
```

PostgreSQL အတွက်ဆိုရင် connection option တွေပဲ ပြောင်းပါတယ်:

```ts
import { TypeOrmModule } from '@nestjs/typeorm';

const postgres = TypeOrmModule.forRoot({
  type: 'postgres',
  url: 'postgres://app:secret@localhost:5432/tasks',
  autoLoadEntities: true,
});
```

::: warning synchronize က development အတွက်ပါ
`synchronize: true` က app စတိုင်း table တွေကို entity တွေနဲ့ ကိုက်အောင် ပြောင်းပြီး အဲဒါလုပ်ဖို့ **column တွေနဲ့ သူတို့ရဲ့ data ကို ဖျက်ပစ်** နိုင်ပါတယ်။ Production မှာ `false` ထားပြီး schema ကို **migration** တွေနဲ့ ပြောင်းပါ: ကိုယ်တိုင် စစ်ဆေးပြီး ရည်ရွယ်ချက်ရှိရှိ run တဲ့ version ပါ script တွေပါ (ဒီသင်ခန်းစာ အဆုံးမှာ ကြည့်ပါ)။
:::

## Entity များ

**Entity** ဆိုတာ table တစ်ခုနဲ့ ကိုက်ညီတဲ့ class ပါ။ Decorator ပါတဲ့ property တိုင်းက column တစ်ခု ဖြစ်လာပါတယ်:

<!-- check: file=src/projects/project.entity.ts -->
```ts
import {
  Column, CreateDateColumn, Entity, OneToMany, PrimaryGeneratedColumn, type Relation,
} from 'typeorm';
import { Task } from '../tasks/task.entity.js';

@Entity('projects')                      // the table name
export class Project {
  @PrimaryGeneratedColumn()
  id: number;

  @Column({ length: 100, unique: true })
  name: string;

  @Column({ default: false })
  archived: boolean;

  @CreateDateColumn()
  createdAt: Date;

  @OneToMany(() => Task, (task) => task.project)
  tasks: Relation<Task[]>;
}
```

<!-- check: file=src/tasks/task.entity.ts -->
```ts
import {
  Column, Entity, Index, ManyToOne, PrimaryGeneratedColumn, type Relation, UpdateDateColumn,
} from 'typeorm';
import { Project } from '../projects/project.entity.js';

@Entity('tasks')
export class Task {
  @PrimaryGeneratedColumn()
  id: number;

  @Index()
  @Column({ length: 100 })
  title: string;

  @Column({ default: false })
  done: boolean;

  @Column({ type: 'varchar', length: 10, default: 'medium' })
  priority: 'low' | 'medium' | 'high';

  @Column({ type: 'int', nullable: true })
  projectId: number | null;

  @ManyToOne(() => Project, (project) => project.tasks, { onDelete: 'CASCADE' })
  project: Relation<Project>;

  @UpdateDateColumn()
  updatedAt: Date;
}
```

| Decorator | ဖန်တီးတာ |
|---|---|
| `@PrimaryGeneratedColumn()` | auto-increment `id` (UUID အတွက် `'uuid'`) |
| `@Column(options)` | column တစ်ခု၊ type ကို TypeScript type ကနေ ဒါမှမဟုတ် `type:` ကနေ ယူ |
| `@CreateDateColumn()`၊ `@UpdateDateColumn()` | အလိုအလျောက် ဖြည့်ပေးတဲ့ timestamp တွေ |
| `@ManyToOne()` | foreign key: task အများအပြားက project တစ်ခုနဲ့ သက်ဆိုင် |
| `@OneToMany()` | အဲဒီ relation ရဲ့ တစ်ဖက်ခြမ်း (ကိုယ်ပိုင် column မရှိ) |
| `@Index()`၊ `unique: true` | index တွေ |

သိထားသင့်တဲ့ အသေးစိတ် တချို့:

- `projectId` က `@ManyToOne` ဖန်တီးတဲ့ foreign key column ပါ။ Property အဖြစ်လည်း ကြေညာထားရင် project တစ်ခုလုံးကို load မလုပ်ဘဲ id ကို ဖတ်ပြီး set လုပ်လို့ရပါတယ်။
- Column က `null` ဖြစ်နိုင်ရင် သူ့ type ကို အတိအကျ ရေးပါ (`type: 'int'`): TypeScript ရဲ့ `number | null` က ဘယ် column type သုံးရမလဲ TypeORM ကို မပြောပြနိုင်ပါဘူး။
- **`Relation<...>`** က relation property ရဲ့ type ကို ထုပ်ပိုးပါတယ်။ Entity file နှစ်ခုက တစ်ခုနဲ့တစ်ခု import လုပ်ထားပြီး ES module မှာ အဲဒီ စက်ဝိုင်းက startup မှာ crash ဖြစ်စေနိုင်ပါတယ် (*Cannot access 'Project' before initialization*)၊ ဘာလို့လဲဆိုတော့ decorator metadata က class ကို စောလွန်းတဲ့အချိန်မှာ ရည်ညွှန်းမိလို့ပါ။ `Relation<>` က class ကို အဲဒီ metadata ကနေ ဖုံးထားပေးပါတယ်။ ESM project မှာ relation တိုင်းအတွက် သုံးပါ။

## Repository များ

Feature module ထဲက `TypeOrmModule.forFeature([Project])` က entity အတွက် **repository** တစ်ခု ဖန်တီးပါတယ်။ `@InjectRepository()` နဲ့ inject လုပ်ပါ:

```ts
import { Injectable } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { Project } from './project.entity.js';

@Injectable()
export class ProjectsService {
  constructor(@InjectRepository(Project) private readonly projects: Repository<Project>) {}

  findAll() {
    return this.projects.find({ order: { name: 'ASC' } });
  }
}
```

အသုံးအများဆုံး repository method တွေ:

| Method | လုပ်တာ |
|---|---|
| `create(data)` | entity object တစ်ခု ဖန်တီး (database ကို မထိ) |
| `save(entity)` | `INSERT` ဒါမှမဟုတ် `UPDATE`၊ သိမ်းပြီးသား entity ကို ပြန်ပေး |
| `find(options)` | row အများအပြား `SELECT` |
| `findOneBy({ id })`၊ `findOne(options)` | row တစ်ခု၊ ဒါမှမဟုတ် `null` |
| `findAndCount(options)` | pagination အတွက် row တွေနဲ့ စုစုပေါင်း အရေအတွက် |
| `update(criteria, changes)`၊ `delete(criteria)` | entity မ load ဘဲ မြန်မြန် ရေး |
| `count(options)`၊ `exists(options)` | ရေတွက်ခြင်း |

`find()` option တွေက ရိုးရိုး object တွေကို သုံးပြီး condition တွေအတွက် `Like`၊ `In`၊ `MoreThan` လို helper တွေ သုံးပါတယ်:

```ts
import { In, Like, MoreThan, Repository } from 'typeorm';
import { Task } from './task.entity.js';

async function examples(tasks: Repository<Task>) {
  await tasks.find({
    where: { done: false, priority: In(['high', 'medium']) },
    order: { updatedAt: 'DESC' },
    skip: 20,                        // OFFSET
    take: 10,                        // LIMIT
  });
  await tasks.find({ where: { title: Like('%report%') } });     // ILike in PostgreSQL ignores case
  await tasks.find({ where: { id: MoreThan(100) } });
  await tasks.findOne({ where: { id: 1 }, relations: { project: true } });   // JOIN the project
}
```

`where` ထဲက array က **OR** ကို ဆိုလိုပါတယ်: `where: [{ done: true }, { priority: 'high' }]`။

## Query builder

Grouping နဲ့ aggregate လို `find()` နဲ့ မဖော်ပြနိုင်တဲ့ query တွေအတွက် **query builder** ကို သုံးပါ။ SQL နီးပါး ဖတ်ရပါတယ်:

```ts
import { Repository } from 'typeorm';
import { Project } from './project.entity.js';

async function projectStats(projects: Repository<Project>) {
  return projects
    .createQueryBuilder('p')
    .leftJoin('p.tasks', 't')
    .select('p.id', 'id')
    .addSelect('p.name', 'name')
    .addSelect('COUNT(t.id)', 'total')
    .addSelect('SUM(CASE WHEN t.done THEN 1 ELSE 0 END)', 'done')
    .groupBy('p.id')
    .orderBy('p.name')
    .getRawMany();
}
```

`getRawMany()` က ရိုးရိုး row တွေကို ပြန်ပေးပါတယ်။ User input ကို SQL string ကိုယ်တိုင် တည်ဆောက်ပြီး ဘယ်တော့မှ မထည့်ပါနဲ့၊ အမြဲ **parameter** အဖြစ် ပေးပါ: `.where('t.title LIKE :q', { q: `%${search}%` })`။ TypeORM က parameter တွေကို escape လုပ်ပေးတာမို့ SQL injection ကို ကာကွယ်ပါတယ်။

## Transaction များ

ရေးတာ အများအပြားက **အတူတကွ** အောင်မြင်ရမယ် ဒါမှမဟုတ် ကျရှုံးရမယ်ဆိုရင် transaction ထဲမှာ run ပါ။ `dataSource.transaction()` က `EntityManager` တစ်ခု ပေးပါတယ်၊ အဲဒါကနေ လုပ်တာမှန်သမျှကို အဆုံးမှာ commit လုပ်ပြီး function က throw လုပ်ရင် rollback လုပ်ပါတယ်:

```ts
import { DataSource } from 'typeorm';
import { Project } from './project.entity.js';
import { Task } from '../tasks/task.entity.js';

async function archive(dataSource: DataSource, id: number) {
  await dataSource.transaction(async (manager) => {
    await manager.update(Task, { projectId: id }, { done: true });
    await manager.update(Project, { id }, { archived: true });
  });
}
```

Callback ထဲမှာ `manager` ကို သုံးပါ၊ transaction ပြင်ပမှာ အလုပ်လုပ်တဲ့ inject လုပ်ထားသော repository တွေကို **မသုံးပါနဲ့**။

## Projects နဲ့ Tasks API

Projects service က repository၊ query builder နဲ့ transaction ကို သုံးပါတယ်:

<!-- check: file=src/projects/projects.service.ts -->
```ts
import { ConflictException, Injectable, NotFoundException } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { DataSource, Repository } from 'typeorm';
import { Task } from '../tasks/task.entity.js';
import { Project } from './project.entity.js';

export interface ProjectStats {
  id: number;
  name: string;
  total: number;
  done: number;
}

@Injectable()
export class ProjectsService {
  constructor(
    @InjectRepository(Project) private readonly projects: Repository<Project>,
    private readonly dataSource: DataSource,
  ) {}

  async create(name: string): Promise<Project> {
    if (await this.projects.existsBy({ name })) {
      throw new ConflictException(`A project named "${name}" already exists`);
    }
    return this.projects.save(this.projects.create({ name }));
  }

  async findOne(id: number): Promise<Project> {
    const project = await this.projects.findOne({
      where: { id },
      relations: { tasks: true },
      order: { tasks: { id: 'ASC' } },
    });
    if (!project) throw new NotFoundException(`Project ${id} not found`);
    return project;
  }

  async stats(): Promise<ProjectStats[]> {
    const rows = await this.projects
      .createQueryBuilder('p')
      .leftJoin('p.tasks', 't')
      .select('p.id', 'id')
      .addSelect('p.name', 'name')
      .addSelect('COUNT(t.id)', 'total')
      .addSelect('COALESCE(SUM(CASE WHEN t.done THEN 1 ELSE 0 END), 0)', 'done')
      .groupBy('p.id')
      .orderBy('p.name')
      .getRawMany<{ id: number; name: string; total: string | number; done: string | number }>();
    // drivers may return aggregates as strings (PostgreSQL does), so convert
    return rows.map((r) => ({ id: r.id, name: r.name, total: Number(r.total), done: Number(r.done) }));
  }

  async archive(id: number): Promise<Project> {
    await this.findOne(id);
    await this.dataSource.transaction(async (manager) => {
      await manager.update(Task, { projectId: id }, { done: true });
      await manager.update(Project, { id }, { archived: true });
    });
    return this.findOne(id);
  }
}
```

Tasks service က `findAndCount` နဲ့ pagination ကို၊ entity ကို load လုပ်ပြီး ပြောင်းလဲမှုတွေကို တစ်ဆင့်တည်းနဲ့ ထည့်ပေးတဲ့ `preload` ကို ပြပါတယ်:

<!-- check: file=src/tasks/tasks.service.ts -->
```ts
import { BadRequestException, Injectable, NotFoundException } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Like, Repository } from 'typeorm';
import { Project } from '../projects/project.entity.js';
import { Task } from './task.entity.js';

export interface CreateTask {
  title: string;
  priority?: Task['priority'];
}

@Injectable()
export class TasksService {
  constructor(
    @InjectRepository(Task) private readonly tasks: Repository<Task>,
    @InjectRepository(Project) private readonly projects: Repository<Project>,
  ) {}

  async create(projectId: number, data: CreateTask): Promise<Task> {
    const project = await this.projects.findOneBy({ id: projectId });
    if (!project) throw new NotFoundException(`Project ${projectId} not found`);
    if (project.archived) throw new BadRequestException('Project is archived');
    return this.tasks.save(this.tasks.create({ ...data, projectId }));
  }

  async search(q: string | undefined, page: number, limit: number) {
    const [items, total] = await this.tasks.findAndCount({
      where: q ? { title: Like(`%${q}%`) } : {},
      order: { id: 'ASC' },
      skip: (page - 1) * limit,
      take: limit,
    });
    return { items, total, page, limit };
  }

  async update(id: number, changes: Partial<Pick<Task, 'title' | 'done' | 'priority'>>): Promise<Task> {
    const task = await this.tasks.preload({ id, ...changes });
    if (!task) throw new NotFoundException(`Task ${id} not found`);
    return this.tasks.save(task);
  }

  async remove(id: number): Promise<void> {
    const result = await this.tasks.delete({ id });
    if (result.affected === 0) throw new NotFoundException(`Task ${id} not found`);
  }
}
```

`Like()` က တန်ဖိုးကို **parameter** အဖြစ် ရတာမို့ `%' OR 1=1 --` ကို ရှာတာက ထူးဆန်းတဲ့ ရှာဖွေမှုတစ်ခုပဲ ဖြစ်ပြီး တိုက်ခိုက်မှု မဟုတ်ပါဘူး။

Controller တွေက ထုံးစံအတိုင်း ပါးလွှာပါတယ်:

<!-- check: file=src/projects/projects.controller.ts -->
```ts
import { Body, Controller, Get, HttpCode, Param, ParseIntPipe, Post } from '@nestjs/common';
import { type CreateTask, TasksService } from '../tasks/tasks.service.js';
import { ProjectsService } from './projects.service.js';

@Controller('projects')
export class ProjectsController {
  constructor(
    private readonly projectsService: ProjectsService,
    private readonly tasksService: TasksService,
  ) {}

  @Post()
  create(@Body() body: { name: string }) {
    return this.projectsService.create(body.name);
  }

  @Get('stats')
  stats() {
    return this.projectsService.stats();
  }

  @Get(':id')
  findOne(@Param('id', ParseIntPipe) id: number) {
    return this.projectsService.findOne(id);
  }

  @Post(':id/tasks')
  addTask(@Param('id', ParseIntPipe) id: number, @Body() body: CreateTask) {
    return this.tasksService.create(id, body);
  }

  @Post(':id/archive')
  @HttpCode(200)
  archive(@Param('id', ParseIntPipe) id: number) {
    return this.projectsService.archive(id);
  }
}
```

<!-- check: file=src/tasks/tasks.controller.ts -->
```ts
import {
  Body, Controller, DefaultValuePipe, Delete, Get, HttpCode, Param, ParseIntPipe, Patch, Query,
} from '@nestjs/common';
import { Task } from './task.entity.js';
import { TasksService } from './tasks.service.js';

@Controller('tasks')
export class TasksController {
  constructor(private readonly tasksService: TasksService) {}

  @Get()
  search(
    @Query('q') q: string | undefined,
    @Query('page', new DefaultValuePipe(1), ParseIntPipe) page: number,
    @Query('limit', new DefaultValuePipe(10), ParseIntPipe) limit: number,
  ) {
    return this.tasksService.search(q, page, Math.min(limit, 50));
  }

  @Patch(':id')
  update(@Param('id', ParseIntPipe) id: number, @Body() body: Partial<Pick<Task, 'title' | 'done' | 'priority'>>) {
    return this.tasksService.update(id, body);
  }

  @Delete(':id')
  @HttpCode(204)
  remove(@Param('id', ParseIntPipe) id: number) {
    return this.tasksService.remove(id);
  }
}
```

(Validation သင်ခန်းစာက DTO တွေကို ဒီ body တွေမှာလည်း ထည့်သင့်ပါတယ်။ Database ကိုပဲ အာရုံစိုက်နိုင်အောင် ဒီမှာ ချန်ထားပါတယ်။)

Feature နှစ်ခုက နီးနီးကပ်ကပ် ဆက်စပ်နေလို့ module တစ်ခုထဲမှာ ထားပါတယ်:

<!-- check: file=src/tasks/tasks.module.ts -->
```ts
import { Module } from '@nestjs/common';
import { TypeOrmModule } from '@nestjs/typeorm';
import { Project } from '../projects/project.entity.js';
import { ProjectsController } from '../projects/projects.controller.js';
import { ProjectsService } from '../projects/projects.service.js';
import { Task } from './task.entity.js';
import { TasksController } from './tasks.controller.js';
import { TasksService } from './tasks.service.js';

@Module({
  imports: [TypeOrmModule.forFeature([Project, Task])],
  controllers: [ProjectsController, TasksController],
  providers: [ProjectsService, TasksService],
})
export class TasksModule {}
```

Test တွေက in-memory database သုံးနိုင်အောင် root module က database file နာမည်ကို environment ကနေ ယူပါတယ်။ Factory ပါတဲ့ **`forRootAsync()`** ကို သတိပြုပါ: factory က app ဖန်တီးတဲ့အခါ run တာမို့ အဲဒီအချိန်က environment ကို မြင်ပါတယ်။ `forRoot({ database: process.env.DB_FILE })` နဲ့ဆိုရင် တန်ဖိုးကို file ကို ပထမဆုံး import လုပ်တဲ့အချိန်မှာ တစ်ကြိမ်ပဲ ဖတ်မှာဖြစ်ပြီး နောက်မှ `DB_FILE` ကို set လုပ်တဲ့ test က တကယ့် database file ကို သတိမထားမိဘဲ သုံးသွားပါလိမ့်မယ်။

<!-- check: file=src/app.module.ts -->
```ts
import { Module } from '@nestjs/common';
import { TypeOrmModule } from '@nestjs/typeorm';
import { TasksModule } from './tasks/tasks.module.js';

@Module({
  imports: [
    TypeOrmModule.forRootAsync({
      useFactory: () => ({
        type: 'better-sqlite3',
        database: process.env.DB_FILE ?? 'tasks.sqlite',
        autoLoadEntities: true,
        synchronize: true,
      }),
    }),
    TasksModule,
  ],
})
export class AppModule {}
```

နောက်သင်ခန်းစာမှာ factory က တန်ဖိုးတွေကို `process.env` အစား `ConfigService` ကနေ ယူပါမယ်။

## တကယ့် database နဲ့ test လုပ်ခြင်း

ဒီ e2e test တွေက **in-memory SQLite database** ပေါ်မှာ run ပါတယ်။ Test တိုင်း database အလွတ်အသစ် ရတာမို့ test တွေ မြန်ပြီး တစ်ခုနဲ့တစ်ခု မမှီခိုဘဲ mock မဟုတ်တဲ့ တကယ့် SQL ကို test လုပ်ပါတယ်:

<!-- check: file=test/projects.e2e-spec.ts -->
```ts
import { Test } from '@nestjs/testing';
import { INestApplication } from '@nestjs/common';
import request from 'supertest';
import { App } from 'supertest/types.js';
import { AppModule } from '../src/app.module.js';

describe('Projects & tasks (e2e)', () => {
  let app: INestApplication<App>;

  beforeEach(async () => {
    process.env.DB_FILE = ':memory:';
    const moduleRef = await Test.createTestingModule({ imports: [AppModule] }).compile();
    app = moduleRef.createNestApplication();
    await app.init();
  });

  afterEach(async () => {
    await app.close();
  });

  const api = () => request(app.getHttpServer());

  it('creates a project with tasks and loads them with the relation', async () => {
    const project = await api().post('/projects').send({ name: 'Website' }).expect(201);
    expect(project.body).toMatchObject({ id: 1, name: 'Website', archived: false });

    await api().post('/projects/1/tasks').send({ title: 'Design', priority: 'high' }).expect(201);
    await api().post('/projects/1/tasks').send({ title: 'Build' }).expect(201);

    const res = await api().get('/projects/1').expect(200);
    expect(res.body.tasks.map((t: { title: string; priority: string }) => [t.title, t.priority]))
      .toEqual([['Design', 'high'], ['Build', 'medium']]);
  });

  it('rejects a duplicate name and a missing project', async () => {
    await api().post('/projects').send({ name: 'Website' }).expect(201);
    const dup = await api().post('/projects').send({ name: 'Website' }).expect(409);
    expect(dup.body.message).toBe('A project named "Website" already exists');
    await api().post('/projects/9/tasks').send({ title: 'x' }).expect(404);
  });

  it('searches and paginates tasks', async () => {
    await api().post('/projects').send({ name: 'Reports' });
    for (const title of ['Q1 report', 'Q2 report', 'Team lunch', 'Q3 report']) {
      await api().post('/projects/1/tasks').send({ title });
    }
    const res = await api().get('/tasks?q=report&limit=2&page=2').expect(200);
    expect(res.body.total).toBe(3);
    expect(res.body.items.map((t: { title: string }) => t.title)).toEqual(['Q3 report']);
  });

  it('updates, deletes and counts', async () => {
    await api().post('/projects').send({ name: 'Home' });
    await api().post('/projects').send({ name: 'Garden' });
    await api().post('/projects/1/tasks').send({ title: 'Paint' });
    await api().post('/projects/1/tasks').send({ title: 'Clean' });

    await api().patch('/tasks/1').send({ done: true }).expect(200);
    await api().delete('/tasks/2').expect(204);
    await api().delete('/tasks/2').expect(404);

    const stats = await api().get('/projects/stats').expect(200);
    expect(stats.body).toEqual([
      { id: 2, name: 'Garden', total: 0, done: 0 },
      { id: 1, name: 'Home', total: 1, done: 1 },
    ]);
  });

  it('archives a project in one transaction', async () => {
    await api().post('/projects').send({ name: 'Old' });
    await api().post('/projects/1/tasks').send({ title: 'A' });
    await api().post('/projects/1/tasks').send({ title: 'B' });

    const res = await api().post('/projects/1/archive').expect(200);
    expect(res.body.archived).toBe(true);
    expect(res.body.tasks.every((t: { done: boolean }) => t.done)).toBe(true);

    await api().post('/projects/1/tasks').send({ title: 'C' }).expect(400);
  });
});
```

## Migration များ

`synchronize: false` နဲ့ဆိုရင် schema က **migration** တွေကနေ ပြောင်းလဲပါတယ်။ Migration ဆိုတာ ပြောင်းလဲမှုကို ထည့်တဲ့ `up()` method နဲ့ ပြန်ဖျက်တဲ့ `down()` method ပါတဲ့ class ပါ:

```ts
import { MigrationInterface, QueryRunner } from 'typeorm';

export class AddTaskNotes1767225600000 implements MigrationInterface {
  async up(queryRunner: QueryRunner): Promise<void> {
    await queryRunner.query(`ALTER TABLE "tasks" ADD "notes" text`);
  }

  async down(queryRunner: QueryRunner): Promise<void> {
    await queryRunner.query(`ALTER TABLE "tasks" DROP COLUMN "notes"`);
  }
}
```

TypeORM CLI က entity တွေကို database နဲ့ နှိုင်းယှဉ်ပြီး migration ကို **generate** လုပ်ပေးနိုင်ပြီး မ run ရသေးတဲ့ဟာတွေကို run ပေးပါတယ်။ ဘယ် migration တွေ run ပြီးပြီလဲဆိုတာကို TypeORM က `migrations` table ထဲမှာ မှတ်ထားပါတယ်။ ပုံမှန် လုပ်ငန်းစဉ်:

1. Entity တစ်ခုကို ပြောင်းပါ။
2. Migration ကို generate လုပ်ပြီး **ဖတ်ကြည့်ပါ**: generate လုပ်ထားတဲ့ code က data ကို ဖျက်နိုင်ပါတယ်။
3. Code ပြောင်းလဲမှုနဲ့ အတူ commit လုပ်ပါ။
4. Deploy လုပ်တဲ့အခါ version အသစ် မစခင် မ run ရသေးတဲ့ migration တွေကို run ပါ။

## လေ့ကျင့်ခန်းများ

1. `Task` မှာ အလွတ်ဖြစ်နိုင်တဲ့ `dueDate` column ကို ထည့်ပါ။ ဘယ် column option တွေ လိုလဲ?
2. Project တစ်ခုရဲ့ မပြီးသေးတဲ့ task တွေကိုပဲ အသစ်ဆုံးက အရင် ပြန်ပေးတဲ့ `GET /projects/:id/tasks?done=false` ကို ထည့်ပါ။
3. "မပြီးသေးတဲ့ task အများဆုံးရှိတဲ့ project ၅ ခု" အတွက် query builder code ရေးပါ။
4. Task အများအပြားကို **transaction တစ်ခုတည်း** ထဲမှာ ဖန်တီးတဲ့ `POST /projects/:id/tasks/bulk` ကို ထည့်ပါ: title တစ်ခု အလွတ်ဖြစ်နေရင် တစ်ခုမှ မသိမ်းရပါဘူး။ ဘာမှ မသိမ်းခဲ့ကြောင်း ဘယ်လို test လုပ်မလဲ?

## အဖြေများ

::: details အဖြေ ၁
```ts
import { Column, Entity, PrimaryGeneratedColumn } from 'typeorm';

@Entity('tasks')
export class Task {
  @PrimaryGeneratedColumn()
  id: number;

  @Column({ type: 'date', nullable: true })
  dueDate: string | null;
}
```

`nullable: true` က အလွတ်တန်ဖိုးတွေကို ခွင့်ပြုပြီး `| null` ကြောင့် `type` ကို အတိအကျ ရေးဖို့ လိုပါတယ်။ `date` column (အချိန်မပါ) ကို driver အများစုမှာ `'2026-03-01'` လို string အဖြစ် ပြန်ရပါတယ်၊ အချိန်အတိအကျ တစ်ခုအတွက်ဆိုရင် `type: 'datetime'` (PostgreSQL မှာ `'timestamptz'`) နဲ့ `Date` ကို သုံးပါ။
:::

::: details အဖြေ ၂
```ts
import { Controller, Get, Injectable, Param, ParseBoolPipe, ParseIntPipe, Query } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { Task } from './task.entity.js';

@Injectable()
export class ProjectTasksService {
  constructor(@InjectRepository(Task) private readonly tasks: Repository<Task>) {}

  list(projectId: number, done?: boolean) {
    return this.tasks.find({
      where: { projectId, ...(done === undefined ? {} : { done }) },
      order: { id: 'DESC' },
    });
  }
}

@Controller('projects/:id/tasks')
export class ProjectTasksController {
  constructor(private readonly service: ProjectTasksService) {}

  @Get()
  list(
    @Param('id', ParseIntPipe) id: number,
    @Query('done', new ParseBoolPipe({ optional: true })) done?: boolean,
  ) {
    return this.service.list(id, done);
  }
}
```

"အသစ်ဆုံးက အရင်" ကို ဒီမှာ `id DESC` နဲ့ လုပ်ထားပါတယ်၊ `createdAt` column နဲ့ စီလည်း ရပါတယ်။
:::

::: details အဖြေ ၃
```ts
import { Repository } from 'typeorm';
import { Project } from './project.entity.js';

async function busiestProjects(projects: Repository<Project>) {
  return projects
    .createQueryBuilder('p')
    .innerJoin('p.tasks', 't', 't.done = :done', { done: false })
    .select(['p.id AS id', 'p.name AS name'])
    .addSelect('COUNT(t.id)', 'open')
    .groupBy('p.id')
    .orderBy('open', 'DESC')
    .limit(5)
    .getRawMany();
}
```

Condition ပါတဲ့ `innerJoin` က မပြီးသေးတဲ့ task တွေကိုပဲ ထားပြီး အဲဒီလို task မရှိတဲ့ project တွေကို ချန်လှပ်ပါတယ်။
:::

::: details အဖြေ ၄
```ts
import { BadRequestException, Injectable } from '@nestjs/common';
import { DataSource } from 'typeorm';
import { Task } from './task.entity.js';

@Injectable()
export class BulkTasksService {
  constructor(private readonly dataSource: DataSource) {}

  createMany(projectId: number, titles: string[]) {
    return this.dataSource.transaction(async (manager) => {
      const saved: Task[] = [];
      for (const title of titles) {
        if (!title.trim()) throw new BadRequestException('Every title must be non-empty');
        saved.push(await manager.save(manager.create(Task, { title, projectId })));
      }
      return saved;
    });
  }
}
```

Callback ထဲမှာ throw လုပ်လိုက်ရင် သိမ်းပြီးသား task တွေကို rollback လုပ်ပါတယ်။ Test လုပ်ဖို့ `{ "titles": ["A", ""] }` ကို ပို့ပြီး `400` ကို မျှော်လင့်ပါ၊ ပြီးရင် `GET /projects/:id` လုပ်ပြီး `tasks` အလွတ် ဖြစ်နေတာကို စစ်ပါ။
:::
