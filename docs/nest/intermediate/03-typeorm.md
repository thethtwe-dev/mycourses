# Databases with TypeORM

Until now the tasks lived in an array, so they vanished whenever the app restarted. Real apps keep their data in a **database**. In this lesson you'll connect Nest to a SQL database with **TypeORM**, an ORM (object-relational mapper): you work with TypeScript classes and objects, and TypeORM writes the SQL.

You'll use **SQLite** while learning. It's a whole database in a single file (or in memory), so there's nothing to install. Switching to **PostgreSQL** for production is a change of a few lines of configuration.

## Setup

<!-- check: skip -->
```bash
npm install @nestjs/typeorm typeorm better-sqlite3
npm install pg                 # later, for PostgreSQL
```

Connect once, in the root module, with `TypeOrmModule.forRoot()`:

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

For PostgreSQL, only the connection options change:

```ts
import { TypeOrmModule } from '@nestjs/typeorm';

const postgres = TypeOrmModule.forRoot({
  type: 'postgres',
  url: 'postgres://app:secret@localhost:5432/tasks',
  autoLoadEntities: true,
});
```

::: warning synchronize is for development
`synchronize: true` changes the tables to match your entities every time the app starts, and it may **drop columns and their data** to do it. In production, set it to `false` and change the schema with **migrations**: versioned scripts that you review and run on purpose (see the end of this lesson).
:::

## Entities

An **entity** is a class that maps to a table. Each decorated property becomes a column:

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

| Decorator | Creates |
|---|---|
| `@PrimaryGeneratedColumn()` | an auto-increment `id` (`'uuid'` for UUIDs) |
| `@Column(options)` | a column; the type comes from the TypeScript type, or `type:` |
| `@CreateDateColumn()`, `@UpdateDateColumn()` | timestamps filled in automatically |
| `@ManyToOne()` | a foreign key: many tasks belong to one project |
| `@OneToMany()` | the other side of that relation (no column of its own) |
| `@Index()`, `unique: true` | indexes |

A few details are worth knowing:

- `projectId` is the foreign key column that `@ManyToOne` creates. Declaring it as a property too lets you read and set the id without loading the whole project.
- When a column can be `null`, write its type explicitly (`type: 'int'`): TypeScript's `number | null` can't tell TypeORM which column type to use.
- **`Relation<...>`** wraps the type of a relation property. The two entity files import each other, and in an ES module that circle can crash at startup (*Cannot access 'Project' before initialization*), because the decorator metadata would refer to the class too early. `Relation<>` hides the class from that metadata. Use it for every relation in an ESM project.

## Repositories

`TypeOrmModule.forFeature([Project])` in a feature module creates a **repository** for the entity. Inject it with `@InjectRepository()`:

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

The most used repository methods:

| Method | Does |
|---|---|
| `create(data)` | makes an entity object (doesn't touch the database) |
| `save(entity)` | `INSERT` or `UPDATE`, returns the saved entity |
| `find(options)` | `SELECT` many rows |
| `findOneBy({ id })`, `findOne(options)` | one row, or `null` |
| `findAndCount(options)` | rows plus the total count, for pagination |
| `update(criteria, changes)`, `delete(criteria)` | quick writes without loading entities |
| `count(options)`, `exists(options)` | counting |

`find()` options use plain objects, and helpers like `Like`, `In` and `MoreThan` for conditions:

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

An array in `where` means **OR**: `where: [{ done: true }, { priority: 'high' }]`.

## Query builder

For queries that `find()` can't express, such as grouping and aggregates, use the **query builder**. It reads almost like SQL:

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

`getRawMany()` returns plain rows. Always pass user input as **parameters**, never by building SQL strings yourself: `.where('t.title LIKE :q', { q: `%${search}%` })`. TypeORM escapes parameters, which prevents SQL injection.

## Transactions

When several writes must succeed or fail **together**, run them in a transaction. `dataSource.transaction()` gives you an `EntityManager`; everything done through it is committed at the end, or rolled back if the function throws:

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

Use `manager` inside the callback, **not** the injected repositories, which work outside the transaction.

## The Projects & Tasks API

The projects service uses the repository, the query builder and a transaction:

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

The tasks service shows pagination with `findAndCount`, and `preload`, which loads an entity and applies changes in one step:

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

`Like()` gets the value as a **parameter**, so a search for `%' OR 1=1 --` is just a strange search, not an attack.

The controllers are thin, as usual:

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

(The validation lesson's DTOs belong on these bodies too. They're left out here to keep the focus on the database.)

One module holds both features, because they're closely tied:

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

The root module takes the database file name from the environment, so tests can use an in-memory database. Note **`forRootAsync()`** with a factory: the factory runs when the app is created, so it sees the environment at that moment. With `forRoot({ database: process.env.DB_FILE })`, the value would be read once, when the file is first imported, and a test that sets `DB_FILE` afterwards would silently use the real database file.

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

In the next lesson the factory will get its values from `ConfigService` instead of `process.env`.

## Testing with a real database

These e2e tests run against an **in-memory SQLite database**. Every test gets a fresh, empty database, so tests are fast and independent, and they test the real SQL, not a mock:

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

## Migrations

With `synchronize: false`, the schema changes through **migrations**. A migration is a class with an `up()` method that applies a change and a `down()` method that undoes it:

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

The TypeORM CLI can **generate** a migration by comparing your entities with the database, and then run the pending ones. TypeORM remembers which migrations already ran in a `migrations` table. The usual workflow:

1. Change an entity.
2. Generate a migration and **read it**: generated code can drop data.
3. Commit it with the code change.
4. Run the pending migrations when deploying, before the new version starts.

## Exercises

1. Add a `dueDate` column to `Task` that can be empty. Which column options do you need?
2. Add `GET /projects/:id/tasks?done=false`, which returns only the open tasks of a project, newest first.
3. Write the query builder code for "the 5 projects with the most open tasks".
4. Add `POST /projects/:id/tasks/bulk` that creates several tasks in **one transaction**: if one title is empty, none of them are saved. How would you test that nothing was saved?

## Solutions

::: details Solution 1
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

`nullable: true` allows empty values, and the explicit `type` is needed because of `| null`. A `date` column (without time) comes back as a string like `'2026-03-01'` with most drivers; use `type: 'datetime'` (`'timestamptz'` in PostgreSQL) and `Date` for a point in time.
:::

::: details Solution 2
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

"Newest first" uses `id DESC` here; ordering by a `createdAt` column would also work.
:::

::: details Solution 3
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

The `innerJoin` with the condition keeps only open tasks, and leaves out projects that have none.
:::

::: details Solution 4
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

Throwing inside the callback rolls back the tasks that were already saved. To test it, send `{ "titles": ["A", ""] }`, expect `400`, then `GET /projects/:id` and check that `tasks` is empty.
:::
