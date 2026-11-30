# Project: Bookmarks API

Course တစ်ခုလုံးကို ပေါင်းစပ်ရမယ့် အချိန်ရောက်ပါပြီ။ **Bookmarks API** တစ်ခု တည်ဆောက်ပါမယ်: လူတွေ sign up လုပ်၊ login ဝင်ပြီး title နဲ့ tag တွေပါတဲ့ link တွေကို သိမ်းပါတယ်။ ကိုယ့် bookmark တွေကို ရှာဖွေနိုင်ပြီး တခြားသူရဲ့ဟာကို ဘယ်သူမှ မမြင်ရပါဘူး။ Project က course ထဲက အရာအားလုံးနီးပါးကို သုံးပါတယ်:

- dependency injection နဲ့ module၊ controller နဲ့ service တွေ
- DTO validation နဲ့ `@Public()` route တွေပါတဲ့ global guard
- `synchronize` အစား တကယ့် **migration** နဲ့ TypeORM
- JWT authentication၊ Zod နဲ့ validate လုပ်ထားတဲ့ configuration
- OpenAPI docs၊ rate limiting နဲ့ health check
- e2e test တွေနဲ့ production အတွက် **Dockerfile**

## API ဒီဇိုင်း

| Method | Path | Auth | လုပ်တာ |
|---|---|---|---|
| `POST` | `/api/auth/register` | public | account ဖန်တီး |
| `POST` | `/api/auth/login` | public | access token ရယူ (တစ်မိနစ် အများဆုံး ၅ ကြိမ်) |
| `GET` | `/api/bookmarks?q=&tag=&page=&limit=` | token | ကိုယ့် bookmark တွေကို စာရင်းပြ၊ ရှာ |
| `POST` | `/api/bookmarks` | token | bookmark တစ်ခု သိမ်း |
| `GET` | `/api/bookmarks/:id` | token | bookmark တစ်ခု |
| `PATCH` | `/api/bookmarks/:id` | token | bookmark တစ်ခု ပြင် |
| `DELETE` | `/api/bookmarks/:id` | token | bookmark တစ်ခု ဖျက် |
| `GET` | `/health` | public | load balancer နဲ့ Docker အတွက် |
| `GET` | `/docs` | public | Swagger UI |

တခြားသူရဲ့ bookmark က `403` မဟုတ်ဘဲ **`404`** နဲ့ ဖြေပါတယ်။ `403` ဆိုရင် အဲဒီ id ရှိတယ်ဆိုတာ အတည်ပြုသလို ဖြစ်ပြီး တိုက်ခိုက်သူကို တစ်ခုခု ပြောပြရာ ရောက်ပါတယ်။

## Project layout

`nest new bookmarks-api` (ESM) နဲ့ စပြီး ဒီ file တွေကို ထည့်ပါ:

```
bookmarks-api/
├── Dockerfile
├── .dockerignore
├── nest-cli.json
├── package.json
├── tsconfig.json
├── tsconfig.build.json
├── vitest.config.ts
├── src/
│   ├── main.ts
│   ├── setup.ts                  # prefix, validation, Swagger — shared by main.ts and tests
│   ├── app.module.ts
│   ├── health.controller.ts
│   ├── config/env.ts             # the Zod schema for the environment
│   ├── migrations/1767225600000-initial-schema.ts
│   ├── auth/                     # password hashing, JWT, the guard, register/login
│   ├── users/user.entity.ts
│   └── bookmarks/                # entity, DTOs, service, controller, module
└── test/
    └── bookmarks.e2e-spec.ts
```

## Project file များ

<!-- check: file=package.json -->
```json
{
  "name": "bookmarks-api",
  "version": "1.0.0",
  "private": true,
  "type": "module",
  "scripts": {
    "build": "nest build",
    "start": "nest start",
    "start:dev": "nest start --watch",
    "start:prod": "node dist/main",
    "test": "vitest run",
    "test:watch": "vitest"
  },
  "dependencies": {
    "@nestjs/common": "^12.6.3",
    "@nestjs/config": "^12.1.1",
    "@nestjs/core": "^12.6.3",
    "@nestjs/jwt": "^12.0.5",
    "@nestjs/platform-express": "^12.6.3",
    "@nestjs/swagger": "^12.1.3",
    "@nestjs/throttler": "^6.8.0",
    "@nestjs/typeorm": "^12.0.3",
    "better-sqlite3": "^12.11.1",
    "class-transformer": "^0.5.1",
    "class-validator": "^0.15.1",
    "reflect-metadata": "^0.2.2",
    "rxjs": "^7.8.2",
    "typeorm": "^1.1.3",
    "zod": "^4.6.7"
  },
  "devDependencies": {
    "@nestjs/cli": "^12.0.15",
    "@nestjs/testing": "^12.6.3",
    "@types/express": "^5.0.6",
    "@types/node": "^24.19.4",
    "@types/supertest": "^7.2.1",
    "supertest": "^7.3.2",
    "typescript": "^6.0.3",
    "vite": "^8.4.0",
    "vitest": "^4.1.12"
  },
  "allowScripts": {
    "better-sqlite3": true
  }
}
```

`allowScripts` က npm 11 ရဲ့ နောက်ပိုင်း version တွေအတွက်ပါ၊ အဲဒီ version တွေက ကိုယ်က ခွင့်မပြုရင် dependency တွေရဲ့ install script တွေကို မ run တော့ပါဘူး။ `better-sqlite3` က သူ့ native database engine ကို ရယူဖို့ ဒါမှမဟုတ် build လုပ်ဖို့ install script လိုပါတယ်။ npm version အဟောင်းတွေက ဒီ field ကို လျစ်လျူရှုပါတယ်။

<!-- check: file=tsconfig.json -->
```json
{
  "compilerOptions": {
    "module": "nodenext",
    "moduleResolution": "nodenext",
    "resolvePackageJsonExports": true,
    "esModuleInterop": true,
    "isolatedModules": true,
    "declaration": true,
    "removeComments": true,
    "emitDecoratorMetadata": true,
    "experimentalDecorators": true,
    "allowSyntheticDefaultImports": true,
    "target": "ES2023",
    "sourceMap": true,
    "outDir": "./dist",
    "rootDir": ".",
    "incremental": true,
    "skipLibCheck": true,
    "strict": true,
    "strictPropertyInitialization": false,
    "types": ["vitest/globals", "node"]
  }
}
```

Build က test တွေ မပါဘဲ `src/` ကိုပဲ compile လုပ်ပါတယ်:

<!-- check: file=tsconfig.build.json -->
```json
{
  "extends": "./tsconfig.json",
  "compilerOptions": { "rootDir": "./src" },
  "include": ["src"],
  "exclude": ["node_modules", "test", "dist", "**/*.spec.ts"]
}
```

<!-- check: file=nest-cli.json -->
```json
{
  "$schema": "https://json.schemastore.org/nest-cli",
  "collection": "@nestjs/schematics",
  "sourceRoot": "src",
  "compilerOptions": { "deleteOutDir": true }
}
```

## Configuration

<!-- check: file=src/config/env.ts -->
```ts
import { z } from 'zod';

export const envSchema = z.object({
  NODE_ENV: z.enum(['development', 'test', 'production']).default('development'),
  PORT: z.coerce.number().int().min(1).max(65535).default(3000),
  DB_PATH: z.string().default('data/bookmarks.sqlite'),
  JWT_SECRET: z.string().min(32),
  JWT_TTL_SECONDS: z.coerce.number().int().positive().default(900),   // 15 minutes
});

export type Env = z.infer<typeof envSchema>;
```

## User နဲ့ authentication

ဒီ file တွေက [authentication သင်ခန်းစာ](./01-authentication) အတိုင်း လိုက်ထားပြီး နည်းနည်း ပိုကျစ်လျစ်အောင် လုပ်ထားပါတယ်။

<!-- check: file=src/users/user.entity.ts -->
```ts
import { Column, CreateDateColumn, Entity, PrimaryGeneratedColumn } from 'typeorm';

@Entity('users')
export class User {
  @PrimaryGeneratedColumn()
  id: number;

  @Column({ unique: true })
  email: string;

  @Column()
  name: string;

  @Column({ select: false })
  passwordHash: string;

  @CreateDateColumn()
  createdAt: Date;
}
```

<!-- check: file=src/auth/password.ts -->
```ts
import { randomBytes, scrypt, timingSafeEqual } from 'node:crypto';
import { promisify } from 'node:util';

const scryptAsync = promisify(scrypt) as (password: string, salt: Buffer, keylen: number) => Promise<Buffer>;

export async function hashPassword(password: string): Promise<string> {
  const salt = randomBytes(16);
  const hash = await scryptAsync(password, salt, 64);
  return `${salt.toString('hex')}:${hash.toString('hex')}`;
}

export async function verifyPassword(password: string, stored: string): Promise<boolean> {
  const [saltHex, hashHex] = stored.split(':');
  const expected = Buffer.from(hashHex, 'hex');
  const actual = await scryptAsync(password, Buffer.from(saltHex, 'hex'), expected.length);
  return timingSafeEqual(actual, expected);
}
```

<!-- check: file=src/auth/auth.decorators.ts -->
```ts
import { createParamDecorator, ExecutionContext, SetMetadata } from '@nestjs/common';
import type { Request } from 'express';

export interface AuthUser {
  id: number;
  email: string;
}

export type AuthRequest = Request & { user?: AuthUser };

export const IS_PUBLIC_KEY = 'isPublic';
export const Public = () => SetMetadata(IS_PUBLIC_KEY, true);

export const CurrentUser = createParamDecorator(
  (_data: unknown, context: ExecutionContext) => context.switchToHttp().getRequest<AuthRequest>().user,
);
```

<!-- check: file=src/auth/auth.guard.ts -->
```ts
import { CanActivate, ExecutionContext, Injectable, UnauthorizedException } from '@nestjs/common';
import { Reflector } from '@nestjs/core';
import { JwtService } from '@nestjs/jwt';
import { type AuthRequest, IS_PUBLIC_KEY } from './auth.decorators.js';

@Injectable()
export class AuthGuard implements CanActivate {
  constructor(
    private readonly jwt: JwtService,
    private readonly reflector: Reflector,
  ) {}

  async canActivate(context: ExecutionContext): Promise<boolean> {
    if (this.reflector.getAllAndOverride<boolean>(IS_PUBLIC_KEY, [context.getHandler(), context.getClass()])) {
      return true;
    }
    const request = context.switchToHttp().getRequest<AuthRequest>();
    const [scheme, token] = request.headers.authorization?.split(' ') ?? [];
    if (scheme !== 'Bearer' || !token) throw new UnauthorizedException('Missing bearer token');
    try {
      const payload = await this.jwt.verifyAsync<{ sub: number; email: string }>(token);
      request.user = { id: payload.sub, email: payload.email };
      return true;
    } catch {
      throw new UnauthorizedException('Invalid or expired token');
    }
  }
}
```

<!-- check: file=src/auth/auth.dto.ts -->
```ts
import { ApiProperty } from '@nestjs/swagger';
import { IsEmail, IsString, Length, MaxLength } from 'class-validator';

export class RegisterDto {
  @ApiProperty({ example: 'su@example.com' })
  @IsEmail()
  email: string;

  @ApiProperty({ minLength: 8, maxLength: 72 })
  @IsString()
  @Length(8, 72)
  password: string;

  @ApiProperty({ example: 'Su Su' })
  @IsString()
  @Length(1, 50)
  name: string;
}

export class LoginDto {
  @ApiProperty({ example: 'su@example.com' })
  @IsEmail()
  email: string;

  @ApiProperty()
  @IsString()
  @MaxLength(72)
  password: string;
}

export class TokenDto {
  @ApiProperty()
  accessToken: string;
}
```

<!-- check: file=src/auth/auth.service.ts -->
```ts
import { ConflictException, Injectable, UnauthorizedException } from '@nestjs/common';
import { JwtService } from '@nestjs/jwt';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { User } from '../users/user.entity.js';
import { LoginDto, RegisterDto, TokenDto } from './auth.dto.js';
import { hashPassword, verifyPassword } from './password.js';

@Injectable()
export class AuthService {
  constructor(
    @InjectRepository(User) private readonly users: Repository<User>,
    private readonly jwt: JwtService,
  ) {}

  async register(dto: RegisterDto): Promise<Omit<User, 'passwordHash'>> {
    const email = dto.email.toLowerCase();
    if (await this.users.existsBy({ email })) throw new ConflictException('This email is already registered');
    const { passwordHash: _, ...user } = await this.users.save(
      this.users.create({ email, name: dto.name, passwordHash: await hashPassword(dto.password) }),
    );
    return user;
  }

  async login(dto: LoginDto): Promise<TokenDto> {
    const user = await this.users.findOne({
      where: { email: dto.email.toLowerCase() },
      select: { id: true, email: true, passwordHash: true },
    });
    if (!user || !(await verifyPassword(dto.password, user.passwordHash))) {
      throw new UnauthorizedException('Invalid email or password');
    }
    return { accessToken: await this.jwt.signAsync({ sub: user.id, email: user.email }) };
  }
}
```

Password ခန့်မှန်းတာကို ကာကွယ်ဖို့ login route က ပိုတင်းကျပ်တဲ့ rate limit ရပါတယ်:

<!-- check: file=src/auth/auth.controller.ts -->
```ts
import { Body, Controller, HttpCode, Post } from '@nestjs/common';
import { ApiCreatedResponse, ApiOkResponse, ApiTags, ApiTooManyRequestsResponse } from '@nestjs/swagger';
import { Throttle } from '@nestjs/throttler';
import { Public } from './auth.decorators.js';
import { LoginDto, RegisterDto, TokenDto } from './auth.dto.js';
import { AuthService } from './auth.service.js';

@ApiTags('auth')
@Public()
@Controller('auth')
export class AuthController {
  constructor(private readonly auth: AuthService) {}

  @Post('register')
  @ApiCreatedResponse({ description: 'The new user' })
  register(@Body() dto: RegisterDto) {
    return this.auth.register(dto);
  }

  @Post('login')
  @HttpCode(200)
  @Throttle({ default: { limit: 5, ttl: 60_000 } })
  @ApiOkResponse({ type: TokenDto })
  @ApiTooManyRequestsResponse({ description: 'More than 5 attempts per minute' })
  login(@Body() dto: LoginDto) {
    return this.auth.login(dto);
  }
}
```

Auth module က validate လုပ်ထားတဲ့ environment ကနေ `JwtModule` ကို configure လုပ်ပြီး guard က ဘယ်နေရာမှာမဆို သုံးနိုင်အောင် global လုပ်ပါတယ်:

<!-- check: file=src/auth/auth.module.ts -->
```ts
import { Module } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import { JwtModule } from '@nestjs/jwt';
import { TypeOrmModule } from '@nestjs/typeorm';
import type { Env } from '../config/env.js';
import { User } from '../users/user.entity.js';
import { AuthController } from './auth.controller.js';
import { AuthService } from './auth.service.js';

@Module({
  imports: [
    TypeOrmModule.forFeature([User]),
    JwtModule.registerAsync({
      global: true,
      inject: [ConfigService],
      useFactory: (config: ConfigService<Env, true>) => ({
        secret: config.get('JWT_SECRET', { infer: true }),
        signOptions: { expiresIn: config.get('JWT_TTL_SECONDS', { infer: true }) },
      }),
    }),
  ],
  controllers: [AuthController],
  providers: [AuthService],
})
export class AuthModule {}
```

## Bookmark များ

Tag တွေကို text column တစ်ခု (`simple-json`) ထဲမှာ JSON array အဖြစ် သိမ်းပါတယ်။ ရိုးရှင်းပြီး ကိုယ်ပိုင် bookmark စာရင်းအတွက် လုံလောက်ပါတယ်၊ app ကြီးတစ်ခုဆိုရင် သီးခြား `tags` table ကို သုံးပါလိမ့်မယ်။

<!-- check: file=src/bookmarks/bookmark.entity.ts -->
```ts
import {
  Column, CreateDateColumn, Entity, Index, ManyToOne, PrimaryGeneratedColumn, type Relation,
} from 'typeorm';
import { User } from '../users/user.entity.js';

@Entity('bookmarks')
export class Bookmark {
  @PrimaryGeneratedColumn()
  id: number;

  @Column({ length: 2000 })
  url: string;

  @Column({ length: 200 })
  title: string;

  @Column({ type: 'simple-json' })
  tags: string[];

  @Index()
  @Column()
  ownerId: number;

  @ManyToOne(() => User, { onDelete: 'CASCADE' })
  owner: Relation<User>;

  @CreateDateColumn()
  createdAt: Date;
}
```

<!-- check: file=src/bookmarks/bookmark.dto.ts -->
```ts
import { ApiProperty, ApiPropertyOptional, PartialType } from '@nestjs/swagger';
import { Transform, Type } from 'class-transformer';
import {
  ArrayMaxSize, IsInt, IsOptional, IsString, IsUrl, Length, Matches, Max, MaxLength, Min,
} from 'class-validator';

const normalizeTags = ({ value }: { value: unknown }) =>
  Array.isArray(value)
    ? [...new Set(value.map((t) => (typeof t === 'string' ? t.trim().toLowerCase() : t)))]
    : value;

export class CreateBookmarkDto {
  @ApiProperty({ example: 'https://docs.nestjs.com' })
  @IsUrl({ protocols: ['http', 'https'], require_protocol: true })
  @MaxLength(2000)
  url: string;

  @ApiProperty({ example: 'NestJS documentation' })
  @IsString()
  @Length(1, 200)
  title: string;

  @ApiPropertyOptional({ example: ['nestjs', 'docs'], description: 'Up to 10 tags: letters, digits, _ and -' })
  @IsOptional()
  @Transform(normalizeTags)
  @ArrayMaxSize(10)
  @Matches(/^[\w-]{1,30}$/, { each: true, message: 'each tag must be 1-30 letters, digits, _ or -' })
  tags?: string[];
}

export class UpdateBookmarkDto extends PartialType(CreateBookmarkDto) {}

export class ListBookmarksQuery {
  @ApiPropertyOptional({ description: 'Search in titles and URLs' })
  @IsOptional()
  @IsString()
  @MaxLength(100)
  q?: string;

  @ApiPropertyOptional({ description: 'Only bookmarks with this tag' })
  @IsOptional()
  @Matches(/^[\w-]{1,30}$/)
  tag?: string;

  @ApiPropertyOptional({ default: 1 })
  @IsOptional()
  @Type(() => Number)
  @IsInt()
  @Min(1)
  page: number = 1;

  @ApiPropertyOptional({ default: 20, maximum: 100 })
  @IsOptional()
  @Type(() => Number)
  @IsInt()
  @Min(1)
  @Max(100)
  limit: number = 20;
}
```

Service ထဲက query တိုင်းမှာ `ownerId` ပါပါတယ်။ Security model တစ်ခုလုံးက ဒါပါပဲ: user တစ်ယောက်က ကိုယ့် id ပါတဲ့ row တွေကိုပဲ ရောက်နိုင်ပါတယ်။

<!-- check: file=src/bookmarks/bookmarks.service.ts -->
```ts
import { Injectable, NotFoundException } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { Bookmark } from './bookmark.entity.js';
import { CreateBookmarkDto, ListBookmarksQuery, UpdateBookmarkDto } from './bookmark.dto.js';

@Injectable()
export class BookmarksService {
  constructor(@InjectRepository(Bookmark) private readonly bookmarks: Repository<Bookmark>) {}

  async list(ownerId: number, { q, tag, page, limit }: ListBookmarksQuery) {
    const query = this.bookmarks
      .createQueryBuilder('b')
      .where('b.ownerId = :ownerId', { ownerId })
      .orderBy('b.id', 'DESC')
      .skip((page - 1) * limit)
      .take(limit);
    if (q) query.andWhere('(b.title LIKE :q OR b.url LIKE :q)', { q: `%${q}%` });
    if (tag) query.andWhere('b.tags LIKE :tag', { tag: `%"${tag.toLowerCase()}"%` });
    const [items, total] = await query.getManyAndCount();
    return { items, total, page, limit };
  }

  async findOne(ownerId: number, id: number): Promise<Bookmark> {
    const bookmark = await this.bookmarks.findOneBy({ id, ownerId });
    if (!bookmark) throw new NotFoundException(`Bookmark ${id} not found`);
    return bookmark;
  }

  create(ownerId: number, dto: CreateBookmarkDto): Promise<Bookmark> {
    return this.bookmarks.save(this.bookmarks.create({ ...dto, tags: dto.tags ?? [], ownerId }));
  }

  async update(ownerId: number, id: number, dto: UpdateBookmarkDto): Promise<Bookmark> {
    const bookmark = await this.findOne(ownerId, id);
    return this.bookmarks.save(this.bookmarks.merge(bookmark, dto));
  }

  async remove(ownerId: number, id: number): Promise<void> {
    const result = await this.bookmarks.delete({ id, ownerId });
    if (!result.affected) throw new NotFoundException(`Bookmark ${id} not found`);
  }
}
```

<!-- check: file=src/bookmarks/bookmarks.controller.ts -->
```ts
import { Body, Controller, Delete, Get, HttpCode, Param, ParseIntPipe, Patch, Post, Query } from '@nestjs/common';
import { ApiBearerAuth, ApiNotFoundResponse, ApiTags } from '@nestjs/swagger';
import { type AuthUser, CurrentUser } from '../auth/auth.decorators.js';
import { CreateBookmarkDto, ListBookmarksQuery, UpdateBookmarkDto } from './bookmark.dto.js';
import { BookmarksService } from './bookmarks.service.js';

@ApiTags('bookmarks')
@ApiBearerAuth()
@Controller('bookmarks')
export class BookmarksController {
  constructor(private readonly bookmarks: BookmarksService) {}

  @Get()
  list(@CurrentUser() user: AuthUser, @Query() query: ListBookmarksQuery) {
    return this.bookmarks.list(user.id, query);
  }

  @Post()
  create(@CurrentUser() user: AuthUser, @Body() dto: CreateBookmarkDto) {
    return this.bookmarks.create(user.id, dto);
  }

  @Get(':id')
  @ApiNotFoundResponse()
  findOne(@CurrentUser() user: AuthUser, @Param('id', ParseIntPipe) id: number) {
    return this.bookmarks.findOne(user.id, id);
  }

  @Patch(':id')
  @ApiNotFoundResponse()
  update(@CurrentUser() user: AuthUser, @Param('id', ParseIntPipe) id: number, @Body() dto: UpdateBookmarkDto) {
    return this.bookmarks.update(user.id, id, dto);
  }

  @Delete(':id')
  @HttpCode(204)
  @ApiNotFoundResponse()
  remove(@CurrentUser() user: AuthUser, @Param('id', ParseIntPipe) id: number) {
    return this.bookmarks.remove(user.id, id);
  }
}
```

<!-- check: file=src/bookmarks/bookmarks.module.ts -->
```ts
import { Module } from '@nestjs/common';
import { TypeOrmModule } from '@nestjs/typeorm';
import { Bookmark } from './bookmark.entity.js';
import { BookmarksController } from './bookmarks.controller.js';
import { BookmarksService } from './bookmarks.service.js';

@Module({
  imports: [TypeOrmModule.forFeature([Bookmark])],
  controllers: [BookmarksController],
  providers: [BookmarksService],
})
export class BookmarksModule {}
```

## Migration

ဒီ project က `synchronize` ကို မသုံးပါဘူး။ Schema ကို **migration** တစ်ခုက ဖန်တီးပြီး အရင်က မ run ရသေးရင် startup မှာ အလိုအလျောက် (`migrationsRun: true`) run ပါတယ်။ SQL ကို SQLite အတွက် ရေးထားပါတယ်၊ PostgreSQL နဲ့ဆိုရင် migration တွေကို TypeORM CLI နဲ့ generate လုပ်ပါ။

<!-- check: file=src/migrations/1767225600000-initial-schema.ts -->
```ts
import { MigrationInterface, QueryRunner } from 'typeorm';

export class InitialSchema1767225600000 implements MigrationInterface {
  async up(queryRunner: QueryRunner): Promise<void> {
    await queryRunner.query(`
      CREATE TABLE "users" (
        "id" integer PRIMARY KEY AUTOINCREMENT NOT NULL,
        "email" varchar NOT NULL UNIQUE,
        "name" varchar NOT NULL,
        "passwordHash" varchar NOT NULL,
        "createdAt" datetime NOT NULL DEFAULT (datetime('now'))
      )`);
    await queryRunner.query(`
      CREATE TABLE "bookmarks" (
        "id" integer PRIMARY KEY AUTOINCREMENT NOT NULL,
        "url" varchar(2000) NOT NULL,
        "title" varchar(200) NOT NULL,
        "tags" text NOT NULL,
        "ownerId" integer NOT NULL REFERENCES "users" ("id") ON DELETE CASCADE,
        "createdAt" datetime NOT NULL DEFAULT (datetime('now'))
      )`);
    await queryRunner.query(`CREATE INDEX "IDX_bookmarks_ownerId" ON "bookmarks" ("ownerId")`);
  }

  async down(queryRunner: QueryRunner): Promise<void> {
    await queryRunner.query(`DROP TABLE "bookmarks"`);
    await queryRunner.query(`DROP TABLE "users"`);
  }
}
```

## Health check၊ app setup နဲ့ root module

Health check က query သေးသေးလေး တစ်ခု run တာမို့ database ကို မရောက်နိုင်ရင် fail ဖြစ်ပါတယ်:

<!-- check: file=src/health.controller.ts -->
```ts
import { Controller, Get, ServiceUnavailableException } from '@nestjs/common';
import { ApiExcludeController } from '@nestjs/swagger';
import { SkipThrottle } from '@nestjs/throttler';
import { DataSource } from 'typeorm';
import { Public } from './auth/auth.decorators.js';

@ApiExcludeController()
@Public()
@SkipThrottle()
@Controller('health')
export class HealthController {
  constructor(private readonly dataSource: DataSource) {}

  @Get()
  async check() {
    try {
      await this.dataSource.query('SELECT 1');
    } catch {
      throw new ServiceUnavailableException({ status: 'error', database: 'down' });
    }
    return { status: 'ok', database: 'up' };
  }
}
```

<!-- check: file=src/setup.ts -->
```ts
import { INestApplication, ValidationPipe } from '@nestjs/common';
import { DocumentBuilder, SwaggerModule } from '@nestjs/swagger';

export function configureApp(app: INestApplication): INestApplication {
  app.setGlobalPrefix('api', { exclude: ['health'] });
  app.useGlobalPipes(new ValidationPipe({ whitelist: true, forbidNonWhitelisted: true, transform: true }));
  app.enableShutdownHooks();
  const config = new DocumentBuilder()
    .setTitle('Bookmarks API')
    .setVersion('1.0')
    .addBearerAuth()
    .build();
  SwaggerModule.setup('docs', app, SwaggerModule.createDocument(app, config));
  return app;
}
```

<!-- check: file=src/app.module.ts -->
```ts
import { mkdirSync } from 'node:fs';
import { dirname } from 'node:path';
import { Module } from '@nestjs/common';
import { ConfigModule, ConfigService } from '@nestjs/config';
import { APP_GUARD } from '@nestjs/core';
import { ThrottlerGuard, ThrottlerModule } from '@nestjs/throttler';
import { TypeOrmModule } from '@nestjs/typeorm';
import { AuthGuard } from './auth/auth.guard.js';
import { AuthModule } from './auth/auth.module.js';
import { BookmarksModule } from './bookmarks/bookmarks.module.js';
import { type Env, envSchema } from './config/env.js';
import { HealthController } from './health.controller.js';
import { InitialSchema1767225600000 } from './migrations/1767225600000-initial-schema.js';

@Module({
  imports: [
    ConfigModule.forRoot({ isGlobal: true, validationSchema: envSchema }),
    TypeOrmModule.forRootAsync({
      inject: [ConfigService],
      useFactory: (config: ConfigService<Env, true>) => {
        const database = config.get('DB_PATH', { infer: true });
        if (database !== ':memory:') mkdirSync(dirname(database), { recursive: true });
        return {
          type: 'better-sqlite3',
          database,
          autoLoadEntities: true,
          synchronize: false,
          migrations: [InitialSchema1767225600000],
          migrationsRun: true,
        };
      },
    }),
    ThrottlerModule.forRoot([{ ttl: 60_000, limit: 100 }]),
    AuthModule,
    BookmarksModule,
  ],
  controllers: [HealthController],
  providers: [
    { provide: APP_GUARD, useClass: ThrottlerGuard },   // first: limit even requests without a token
    { provide: APP_GUARD, useClass: AuthGuard },
  ],
})
export class AppModule {}
```

Production မှာ `main.ts` က logger ကို log tool တွေ ရှာဖွေနိုင်တဲ့ JSON စာကြောင်းတွေအဖြစ် ပြောင်းပါတယ်:

<!-- check: file=src/main.ts -->
```ts
import { ConsoleLogger } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import { NestFactory } from '@nestjs/core';
import { AppModule } from './app.module.js';
import type { Env } from './config/env.js';
import { configureApp } from './setup.js';

const app = await NestFactory.create(AppModule, {
  logger: process.env.NODE_ENV === 'production' ? new ConsoleLogger({ json: true }) : undefined,
});
configureApp(app);
const config = app.get<ConfigService<Env, true>>(ConfigService);
await app.listen(config.get('PORT', { infer: true }));
```

Local မှာ run ကြည့်ပါ:

<!-- check: skip -->
```bash
echo "JWT_SECRET=$(node -e "console.log(require('node:crypto').randomBytes(48).toString('base64url'))")" > .env
npm run start:dev
# open http://localhost:3000/docs
```

## Test များ

<!-- check: file=vitest.config.ts -->
```ts
import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    globals: true,
    root: './',
    include: ['**/*.spec.ts', '**/*.e2e-spec.ts'],
    env: {
      NODE_ENV: 'test',
      DB_PATH: ':memory:',
      JWT_SECRET: 'test-secret-that-is-at-least-32-characters',
    },
  },
});
```

<!-- check: file=test/bookmarks.e2e-spec.ts -->
```ts
import { Test } from '@nestjs/testing';
import { INestApplication } from '@nestjs/common';
import request from 'supertest';
import { App } from 'supertest/types.js';
import { AppModule } from '../src/app.module.js';
import { configureApp } from '../src/setup.js';

describe('Bookmarks API (e2e)', () => {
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

  async function signUp(email: string): Promise<string> {
    await api().post('/api/auth/register').send({ email, password: 'password123', name: 'Test' }).expect(201);
    const res = await api().post('/api/auth/login').send({ email, password: 'password123' }).expect(200);
    return `Bearer ${res.body.accessToken}`;
  }

  it('is healthy, and documents the API', async () => {
    await api().get('/health').expect(200).expect({ status: 'ok', database: 'up' });
    const docs = await api().get('/docs-json').expect(200);
    expect(Object.keys(docs.body.paths)).toEqual(
      expect.arrayContaining(['/api/auth/login', '/api/bookmarks', '/api/bookmarks/{id}']),
    );
  });

  it('needs a token for bookmarks', async () => {
    await api().get('/api/bookmarks').expect(401);
  });

  it('creates, reads, updates and deletes bookmarks', async () => {
    const token = await signUp('su@example.com');
    const created = await api()
      .post('/api/bookmarks')
      .set('Authorization', token)
      .send({ url: 'https://docs.nestjs.com', title: 'Nest docs', tags: ['NestJS', ' docs ', 'nestjs'] })
      .expect(201);
    expect(created.body).toMatchObject({ id: 1, title: 'Nest docs', tags: ['nestjs', 'docs'], ownerId: 1 });

    await api().patch('/api/bookmarks/1').set('Authorization', token).send({ title: 'NestJS docs' }).expect(200);
    const one = await api().get('/api/bookmarks/1').set('Authorization', token).expect(200);
    expect(one.body.title).toBe('NestJS docs');
    expect(one.body.tags).toEqual(['nestjs', 'docs']);

    await api().delete('/api/bookmarks/1').set('Authorization', token).expect(204);
    await api().get('/api/bookmarks/1').set('Authorization', token).expect(404);
  });

  it('validates bookmarks', async () => {
    const token = await signUp('kyaw@example.com');
    const res = await api()
      .post('/api/bookmarks')
      .set('Authorization', token)
      .send({ url: 'javascript:alert(1)', title: '', tags: ['ok', 'not ok!'] })
      .expect(400);
    expect(res.body.message).toEqual([
      'url must be a URL address',
      'title must be longer than or equal to 1 characters',
      'each tag must be 1-30 letters, digits, _ or -',
    ]);
  });

  it('searches by text and tag, newest first, with pagination', async () => {
    const token = await signUp('mya@example.com');
    const add = (title: string, tags: string[]) =>
      api()
        .post('/api/bookmarks')
        .set('Authorization', token)
        .send({ url: `https://example.com/${title.toLowerCase().replaceAll(' ', '-')}`, title, tags })
        .expect(201);
    await add('TypeORM relations', ['orm', 'db']);
    await add('SQLite tips', ['db']);
    await add('Vitest guide', ['testing']);

    const byTag = await api().get('/api/bookmarks?tag=db').set('Authorization', token).expect(200);
    expect(byTag.body.items.map((b: { title: string }) => b.title)).toEqual(['SQLite tips', 'TypeORM relations']);

    const byText = await api().get('/api/bookmarks?q=vitest').set('Authorization', token).expect(200);
    expect(byText.body.total).toBe(1);

    const page2 = await api().get('/api/bookmarks?limit=2&page=2').set('Authorization', token).expect(200);
    expect(page2.body).toMatchObject({ total: 3, page: 2, limit: 2 });
    expect(page2.body.items.map((b: { title: string }) => b.title)).toEqual(['TypeORM relations']);
  });

  it("keeps everyone's bookmarks private", async () => {
    const aye = await signUp('aye@example.com');
    const ko = await signUp('ko@example.com');
    await api().post('/api/bookmarks').set('Authorization', aye).send({ url: 'https://a.example', title: 'Mine' });

    await api().get('/api/bookmarks/1').set('Authorization', ko).expect(404);
    await api().patch('/api/bookmarks/1').set('Authorization', ko).send({ title: 'Stolen' }).expect(404);
    await api().delete('/api/bookmarks/1').set('Authorization', ko).expect(404);
    const list = await api().get('/api/bookmarks').set('Authorization', ko).expect(200);
    expect(list.body.total).toBe(0);

    const still = await api().get('/api/bookmarks/1').set('Authorization', aye).expect(200);
    expect(still.body.title).toBe('Mine');
  });

  it('rate-limits login attempts', async () => {
    await signUp('hla@example.com');                     // uses 1 of the 5 attempts
    for (let i = 0; i < 4; i++) {
      await api().post('/api/auth/login').send({ email: 'hla@example.com', password: 'wrong-pass' }).expect(401);
    }
    await api().post('/api/auth/login').send({ email: 'hla@example.com', password: 'password123' }).expect(429);
  });
});
```

နောက်ဆုံး test က rate limit ဘာလို့ အရေးကြီးလဲ ပြပါတယ်: ငါးကြိမ် စမ်းပြီးနောက် password **မှန်** တာတောင် တစ်မိနစ်ကြာ ငြင်းပယ်ခံရတာမို့ password ခန့်မှန်းတာ အရမ်း နှေးသွားပါတယ်။

## Dockerfile

**Multi-stage build** ([Docker course](/my/docker/) ကို ကြည့်ပါ): ပထမ stage က အားလုံးကို install လုပ်ပြီး TypeScript ကို compile လုပ်ပါတယ်၊ နောက်ဆုံး image က compile လုပ်ပြီးသား `dist/` နဲ့ production dependency တွေကိုပဲ ရပြီး root မဟုတ်တဲ့ user အဖြစ် run ပါတယ်:

<!-- check: file=Dockerfile, smoke=/health, docker-env=JWT_SECRET=smoke-test-secret-that-is-long-enough -->
```dockerfile
# syntax=docker/dockerfile:1

# ---- build stage: dev dependencies + compiler ----
FROM node:24 AS build
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build && npm prune --omit=dev

# ---- runtime stage: only what's needed to run ----
FROM node:24-slim
ENV NODE_ENV=production \
    PORT=8080 \
    DB_PATH=/app/data/bookmarks.sqlite
WORKDIR /app
COPY --from=build /app/package.json ./
COPY --from=build /app/node_modules ./node_modules
COPY --from=build /app/dist ./dist
RUN mkdir -p /app/data && chown node:node /app/data
USER node
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s CMD ["node", "-e", "fetch('http://localhost:8080/health').then(r => process.exit(r.ok ? 0 : 1)).catch(() => process.exit(1))"]
CMD ["node", "dist/main.js"]
```

<!-- check: file=.dockerignore -->
```
node_modules
dist
data
.env
*.sqlite
```

တကယ့် project မှာ `package-lock.json` ကို commit လုပ်ပြီး `npm install` အစား `npm ci` ကို သုံးပါ၊ ဒါမှ image က ကိုယ် test လုပ်ခဲ့တဲ့ version အတိအကျကို ရပါမယ်။ Build လုပ်ပြီး run ပါ၊ secret ကို image ထဲ ဘယ်တော့မှ မထည့်ဘဲ runtime မှာ ပေးပါ:

<!-- check: skip -->
```bash
docker build -t bookmarks-api .
docker run -d --name bookmarks -p 8080:8080 \
  -e JWT_SECRET="$(openssl rand -base64 48)" \
  -v bookmarks-data:/app/data \
  bookmarks-api
curl localhost:8080/health
# {"status":"ok","database":"up"}
```

Container ကို အစားထိုးတဲ့အခါ volume က SQLite file ကို ထိန်းထားပေးပါတယ်။ Container အများအပြား ရှိရင် database တစ်ခုတည်းကို မျှသုံးနိုင်အောင် PostgreSQL ကို ပြောင်းပါ။

## ချဲ့ထွင်ဖို့ အကြံများ

1. **Folder များ**: `Folder` entity တစ်ခု၊ bookmark တစ်ခုက user တစ်ယောက်တည်းရဲ့ folder တစ်ခုထက် မပိုတဲ့ထဲမှာ ရှိရပါမယ်။
2. **Refresh token များ**: table ထဲ သိမ်းထားတဲ့ သက်တမ်းရှည် token တစ်ခု၊ `POST /api/auth/refresh` နဲ့ `POST /api/auth/logout` နဲ့အတူ။
3. **Link preview များ**: bookmark ဖန်တီးတဲ့အခါ event တစ်ခု emit လုပ်ပါ၊ listener က page ကို ယူပြီး သူ့ `<title>` နဲ့ ဖော်ပြချက်ကို သိမ်းပါတယ်။
4. **Import/export**: `GET /api/bookmarks/export` က bookmark အားလုံးကို JSON အဖြစ် ပြန်ပေးပါတယ်၊ `POST /api/bookmarks/import` က အဲဒီ format အတိုင်းကို (Zod schema နဲ့ validate လုပ်ပြီး) လက်ခံပါတယ်။
5. **PostgreSQL**: database ကို ပြောင်း၊ migration တွေကို TypeORM CLI နဲ့ generate လုပ်ပြီး Docker Compose နဲ့ run ပါ ([Docker course](/my/docker/) ကို ကြည့်ပါ)။
6. **Tag စာရင်းအင်း**: `GET /api/tags` က user ရဲ့ tag တိုင်းကို သူ့ အရေအတွက်နဲ့ ပြန်ပေးပါတယ်။

🎉 **ဂုဏ်ယူပါတယ် — NestJS course ကို ပြီးဆုံးသွားပါပြီ!** အခု production အဆင့် NestJS API တစ်ခုကို တည်ဆောက်၊ test လုပ်၊ document လုပ်၊ လုံခြုံအောင် လုပ်ပြီး ship လုပ်နိုင်ပါပြီ။ ဆက်တည်ဆောက်ပါ: ဒါတွေအားလုံးကို မှတ်မိနေဖို့ အကောင်းဆုံးနည်းက ကိုယ်ပိုင် project တစ်ခု လုပ်တာပါပဲ။
