# Authentication with JWT

Most APIs need to know **who** is calling (**authentication**) and **what they may do** (**authorization**). In this lesson you'll build both from the ground up: user registration with safely hashed passwords, login with **JSON Web Tokens (JWT)**, a global guard that protects every route by default, and **roles**.

The [Authentication lesson of the API course](/api/intermediate/02-authentication) explains the concepts (sessions vs tokens, what's inside a JWT). Here you'll implement them the Nest way.

## The plan

```
POST /auth/register  { email, password, name }      →  201 the new user (never the password!)
POST /auth/login     { email, password }            →  200 { accessToken }
GET  /auth/me        Authorization: Bearer <token>  →  200 the current user
GET  /admin/users    (admins only)                  →  200 all users
```

Every route needs a valid token **unless** it's marked `@Public()`. Protecting by default is safer: forgetting a decorator on a new route then makes it *too* private, not too public.

<!-- check: skip -->
```bash
npm install @nestjs/jwt
```

## Storing passwords safely

**Never store passwords.** Store a **hash**: the output of a one-way function that is deliberately slow, so an attacker who steals the database can't easily try millions of guesses. Use a password-hashing function such as **scrypt** (built into Node.js), **argon2** or **bcrypt**, never a fast hash like SHA-256. Each password gets a random **salt**, so two users with the same password get different hashes.

<!-- check: file=src/auth/password.ts -->
```ts
import { randomBytes, scrypt, timingSafeEqual } from 'node:crypto';
import { promisify } from 'node:util';

const scryptAsync = promisify(scrypt) as (password: string, salt: Buffer, keylen: number) => Promise<Buffer>;

export async function hashPassword(password: string): Promise<string> {
  const salt = randomBytes(16);
  const hash = await scryptAsync(password, salt, 64);
  return `${salt.toString('hex')}:${hash.toString('hex')}`;     // store salt and hash together
}

export async function verifyPassword(password: string, stored: string): Promise<boolean> {
  const [saltHex, hashHex] = stored.split(':');
  const expected = Buffer.from(hashHex, 'hex');
  const actual = await scryptAsync(password, Buffer.from(saltHex, 'hex'), expected.length);
  return timingSafeEqual(actual, expected);       // compare without leaking timing information
}
```

`timingSafeEqual` takes the same time whether the first byte or the last byte differs. A normal `===` stops at the first difference, and an attacker can measure that.

## The user entity

<!-- check: file=src/users/user.entity.ts -->
```ts
import { Column, CreateDateColumn, Entity, PrimaryGeneratedColumn } from 'typeorm';

export type Role = 'user' | 'admin';

@Entity('users')
export class User {
  @PrimaryGeneratedColumn()
  id: number;

  @Column({ unique: true })
  email: string;

  @Column()
  name: string;

  @Column({ select: false })        // not loaded unless asked for explicitly
  passwordHash: string;

  @Column({ type: 'varchar', default: 'user' })
  role: Role;

  @CreateDateColumn()
  createdAt: Date;
}

export type PublicUser = Omit<User, 'passwordHash'>;
```

`select: false` means normal queries never load the hash, so it can't leak into a response by accident. Login asks for it explicitly.

## The current user

After the guard has checked a token, it puts the user's data on the request. This file defines that shape, and a **custom parameter decorator** that reads it, so handlers can write `@CurrentUser() user`:

<!-- check: file=src/auth/current-user.decorator.ts -->
```ts
import { createParamDecorator, ExecutionContext } from '@nestjs/common';
import type { Request } from 'express';
import type { Role } from '../users/user.entity.js';

export interface AuthUser {
  id: number;
  email: string;
  role: Role;
}

export type AuthRequest = Request & { user?: AuthUser };

export const CurrentUser = createParamDecorator((_data: unknown, context: ExecutionContext) => {
  return context.switchToHttp().getRequest<AuthRequest>().user;
});
```

## Decorators for public routes and roles

<!-- check: file=src/auth/auth.decorators.ts -->
```ts
import { SetMetadata } from '@nestjs/common';
import { Reflector } from '@nestjs/core';
import type { Role } from '../users/user.entity.js';

export const IS_PUBLIC_KEY = 'isPublic';
export const Public = () => SetMetadata(IS_PUBLIC_KEY, true);

export const Roles = Reflector.createDecorator<Role[]>();     // usage: @Roles(['admin'])
```

`Reflector.createDecorator()` is a typed alternative to `SetMetadata`: the decorator *is* the metadata key, and TypeScript checks the value you pass.

## The guards

The **auth guard** checks the `Authorization: Bearer <token>` header. `JwtService.verifyAsync()` checks the signature *and* the expiry time, and throws if either is wrong:

<!-- check: file=src/auth/auth.guard.ts -->
```ts
import { CanActivate, ExecutionContext, Injectable, UnauthorizedException } from '@nestjs/common';
import { Reflector } from '@nestjs/core';
import { JwtService } from '@nestjs/jwt';
import { IS_PUBLIC_KEY } from './auth.decorators.js';
import type { AuthRequest, AuthUser } from './current-user.decorator.js';

interface TokenPayload {
  sub: number;
  email: string;
  role: AuthUser['role'];
}

@Injectable()
export class AuthGuard implements CanActivate {
  constructor(
    private readonly jwt: JwtService,
    private readonly reflector: Reflector,
  ) {}

  async canActivate(context: ExecutionContext): Promise<boolean> {
    const isPublic = this.reflector.getAllAndOverride<boolean>(IS_PUBLIC_KEY, [
      context.getHandler(),
      context.getClass(),
    ]);
    if (isPublic) return true;

    const request = context.switchToHttp().getRequest<AuthRequest>();
    const [scheme, token] = request.headers.authorization?.split(' ') ?? [];
    if (scheme !== 'Bearer' || !token) throw new UnauthorizedException('Missing bearer token');

    try {
      const payload = await this.jwt.verifyAsync<TokenPayload>(token);
      request.user = { id: payload.sub, email: payload.email, role: payload.role };
    } catch {
      throw new UnauthorizedException('Invalid or expired token');
    }
    return true;
  }
}
```

The **roles guard** runs after it. Routes without `@Roles()` are open to every logged-in user:

<!-- check: file=src/auth/roles.guard.ts -->
```ts
import { CanActivate, ExecutionContext, ForbiddenException, Injectable } from '@nestjs/common';
import { Reflector } from '@nestjs/core';
import { Roles } from './auth.decorators.js';
import type { AuthRequest } from './current-user.decorator.js';

@Injectable()
export class RolesGuard implements CanActivate {
  constructor(private readonly reflector: Reflector) {}

  canActivate(context: ExecutionContext): boolean {
    const required = this.reflector.getAllAndOverride(Roles, [context.getHandler(), context.getClass()]);
    if (!required?.length) return true;

    const user = context.switchToHttp().getRequest<AuthRequest>().user;
    if (!user || !required.includes(user.role)) {
      throw new ForbiddenException('You do not have permission to do this');
    }
    return true;
  }
}
```

Notice the two status codes: **401** means "we don't know who you are" (log in), **403** means "we know who you are, and the answer is no".

## Registration and login

<!-- check: file=src/auth/auth.dto.ts -->
```ts
import { IsEmail, IsString, Length, MaxLength } from 'class-validator';

export class RegisterDto {
  @IsEmail()
  email: string;

  @IsString()
  @Length(8, 72)
  password: string;

  @IsString()
  @Length(1, 50)
  name: string;
}

export class LoginDto {
  @IsEmail()
  email: string;

  @IsString()
  @MaxLength(72)
  password: string;
}
```

The service hashes on registration, and checks on login. Note that login gives the **same** error for an unknown email and a wrong password: a different message would tell an attacker which emails have accounts.

<!-- check: file=src/auth/auth.service.ts -->
```ts
import { ConflictException, Injectable, UnauthorizedException } from '@nestjs/common';
import { JwtService } from '@nestjs/jwt';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { PublicUser, User } from '../users/user.entity.js';
import { LoginDto, RegisterDto } from './auth.dto.js';
import { hashPassword, verifyPassword } from './password.js';

@Injectable()
export class AuthService {
  constructor(
    @InjectRepository(User) private readonly users: Repository<User>,
    private readonly jwt: JwtService,
  ) {}

  async register(dto: RegisterDto): Promise<PublicUser> {
    const email = dto.email.toLowerCase();
    if (await this.users.existsBy({ email })) {
      throw new ConflictException('This email is already registered');
    }
    const saved = await this.users.save(
      this.users.create({ email, name: dto.name, passwordHash: await hashPassword(dto.password) }),
    );
    const { passwordHash: _, ...user } = saved;      // never send the hash back
    return user;
  }

  async login(dto: LoginDto): Promise<{ accessToken: string }> {
    const user = await this.users.findOne({
      where: { email: dto.email.toLowerCase() },
      select: { id: true, email: true, role: true, passwordHash: true },
    });
    if (!user || !(await verifyPassword(dto.password, user.passwordHash))) {
      throw new UnauthorizedException('Invalid email or password');
    }
    const accessToken = await this.jwt.signAsync({ sub: user.id, email: user.email, role: user.role });
    return { accessToken };
  }

  async findById(id: number): Promise<User | null> {
    return this.users.findOneBy({ id });
  }

  findAll(): Promise<User[]> {
    return this.users.find({ order: { id: 'ASC' } });
  }
}
```

The controllers show the decorators in action:

<!-- check: file=src/auth/auth.controller.ts -->
```ts
import { Body, Controller, Get, HttpCode, NotFoundException, Post } from '@nestjs/common';
import { Public, Roles } from './auth.decorators.js';
import { LoginDto, RegisterDto } from './auth.dto.js';
import { AuthService } from './auth.service.js';
import { type AuthUser, CurrentUser } from './current-user.decorator.js';

@Controller('auth')
export class AuthController {
  constructor(private readonly auth: AuthService) {}

  @Public()
  @Post('register')
  register(@Body() dto: RegisterDto) {
    return this.auth.register(dto);
  }

  @Public()
  @Post('login')
  @HttpCode(200)
  login(@Body() dto: LoginDto) {
    return this.auth.login(dto);
  }

  @Get('me')
  async me(@CurrentUser() current: AuthUser) {
    const user = await this.auth.findById(current.id);
    if (!user) throw new NotFoundException();       // the account was deleted after login
    return user;
  }
}

@Controller('admin')
@Roles(['admin'])                                   // every route in this controller
export class AdminController {
  constructor(private readonly auth: AuthService) {}

  @Get('users')
  users() {
    return this.auth.findAll();
  }
}
```

## Wiring it up

`JwtModule.registerAsync()` reads the secret when the app is created. The two guards are registered globally, **in order**: authentication first, then roles:

<!-- check: file=src/app.module.ts -->
```ts
import { Module, ValidationPipe } from '@nestjs/common';
import { APP_GUARD, APP_PIPE } from '@nestjs/core';
import { JwtModule } from '@nestjs/jwt';
import { TypeOrmModule } from '@nestjs/typeorm';
import { AdminController, AuthController } from './auth/auth.controller.js';
import { AuthGuard } from './auth/auth.guard.js';
import { AuthService } from './auth/auth.service.js';
import { RolesGuard } from './auth/roles.guard.js';
import { User } from './users/user.entity.js';

@Module({
  imports: [
    TypeOrmModule.forRootAsync({
      useFactory: () => ({
        type: 'better-sqlite3',
        database: process.env.DB_FILE ?? 'app.sqlite',
        entities: [User],
        synchronize: true,
      }),
    }),
    TypeOrmModule.forFeature([User]),
    JwtModule.registerAsync({
      global: true,
      useFactory: () => {
        const secret = process.env.JWT_SECRET;
        if (!secret || secret.length < 32) throw new Error('JWT_SECRET must be at least 32 characters');
        return { secret, signOptions: { expiresIn: '15m' } };
      },
    }),
  ],
  controllers: [AuthController, AdminController],
  providers: [
    AuthService,
    { provide: APP_PIPE, useValue: new ValidationPipe({ whitelist: true, forbidNonWhitelisted: true }) },
    { provide: APP_GUARD, useClass: AuthGuard },
    { provide: APP_GUARD, useClass: RolesGuard },
  ],
})
export class AppModule {}
```

In a real app the secret comes from `ConfigModule` (previous lesson), and is a long random string that only the server knows:

<!-- check: skip -->
```bash
node -e "console.log(require('node:crypto').randomBytes(48).toString('base64url'))"
```

## Testing the auth flow

The test environment goes in the Vitest config, as in the last lesson:

<!-- check: file=vitest.config.ts -->
```ts
import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    globals: true,
    root: './',
    include: ['**/*.spec.ts', '**/*.e2e-spec.ts'],
    env: { DB_FILE: ':memory:', JWT_SECRET: 'test-secret-that-is-at-least-32-chars!' },
  },
});
```

<!-- check: file=src/auth/password.spec.ts -->
```ts
import { hashPassword, verifyPassword } from './password.js';

describe('password hashing', () => {
  it('verifies the right password only', async () => {
    const stored = await hashPassword('correct horse battery');
    expect(stored).not.toContain('correct horse');
    expect(await verifyPassword('correct horse battery', stored)).toBe(true);
    expect(await verifyPassword('wrong password', stored)).toBe(false);
  });

  it('uses a new salt every time', async () => {
    expect(await hashPassword('same')).not.toBe(await hashPassword('same'));
  });
});
```

<!-- check: file=test/auth.e2e-spec.ts -->
```ts
import { Test } from '@nestjs/testing';
import { INestApplication } from '@nestjs/common';
import { JwtService } from '@nestjs/jwt';
import { getRepositoryToken } from '@nestjs/typeorm';
import request from 'supertest';
import { App } from 'supertest/types.js';
import { Repository } from 'typeorm';
import { AppModule } from '../src/app.module.js';
import { User } from '../src/users/user.entity.js';

describe('Auth (e2e)', () => {
  let app: INestApplication<App>;
  const api = () => request(app.getHttpServer());

  beforeEach(async () => {
    const moduleRef = await Test.createTestingModule({ imports: [AppModule] }).compile();
    app = moduleRef.createNestApplication();
    await app.init();
  });

  afterEach(async () => {
    await app.close();
  });

  async function registerAndLogin(email: string): Promise<string> {
    await api().post('/auth/register').send({ email, password: 'secret-pass', name: 'Test' }).expect(201);
    const res = await api().post('/auth/login').send({ email, password: 'secret-pass' }).expect(200);
    return res.body.accessToken;
  }

  it('registers without exposing the password hash', async () => {
    const res = await api()
      .post('/auth/register')
      .send({ email: 'Su@Example.com', password: 'secret-pass', name: 'Su' })
      .expect(201);
    expect(res.body).toMatchObject({ id: 1, email: 'su@example.com', name: 'Su', role: 'user' });
    expect(res.body).not.toHaveProperty('passwordHash');

    await api().post('/auth/register').send({ email: 'su@example.com', password: 'other-pass', name: 'X' }).expect(409);
  });

  it('validates the registration body', async () => {
    const res = await api().post('/auth/register').send({ email: 'nope', password: 'short', name: '' }).expect(400);
    expect(res.body.message).toEqual([
      'email must be an email',
      'password must be longer than or equal to 8 characters',
      'name must be longer than or equal to 1 characters',
    ]);
  });

  it('logs in and reads /auth/me with the token', async () => {
    const token = await registerAndLogin('mya@example.com');
    const me = await api().get('/auth/me').set('Authorization', `Bearer ${token}`).expect(200);
    expect(me.body).toMatchObject({ email: 'mya@example.com', role: 'user' });
    expect(me.body).not.toHaveProperty('passwordHash');
  });

  it('gives one message for a wrong password and an unknown email', async () => {
    await registerAndLogin('kyaw@example.com');
    const wrong = await api().post('/auth/login').send({ email: 'kyaw@example.com', password: 'bad-pass' }).expect(401);
    const unknown = await api().post('/auth/login').send({ email: 'nobody@example.com', password: 'bad-pass' }).expect(401);
    expect(wrong.body.message).toBe('Invalid email or password');
    expect(unknown.body.message).toBe(wrong.body.message);
  });

  it('rejects missing, tampered and expired tokens', async () => {
    await api().get('/auth/me').expect(401);

    const token = await registerAndLogin('hla@example.com');
    await api().get('/auth/me').set('Authorization', `Bearer ${token}x`).expect(401);

    const expired = await app.get(JwtService).signAsync(
      { sub: 1, email: 'hla@example.com', role: 'user' },
      { expiresIn: -10 },                        // expired 10 seconds ago
    );
    const res = await api().get('/auth/me').set('Authorization', `Bearer ${expired}`).expect(401);
    expect(res.body.message).toBe('Invalid or expired token');
  });

  it('allows /admin only for admins', async () => {
    const userToken = await registerAndLogin('user@example.com');
    await api().get('/admin/users').set('Authorization', `Bearer ${userToken}`).expect(403);

    await registerAndLogin('boss@example.com');
    await app.get<Repository<User>>(getRepositoryToken(User)).update({ email: 'boss@example.com' }, { role: 'admin' });

    // the role is inside the token, so the user must log in again to get it
    const login = await api().post('/auth/login').send({ email: 'boss@example.com', password: 'secret-pass' });
    const res = await api().get('/admin/users').set('Authorization', `Bearer ${login.body.accessToken}`).expect(200);
    expect(res.body.map((u: User) => u.email)).toEqual(['user@example.com', 'boss@example.com']);
  });
});
```

## Security checklist

- Always use **HTTPS**; a token sent over plain HTTP can be stolen.
- Keep access tokens **short-lived** (minutes). For long sessions, add **refresh tokens**: long-lived, stored in the database, and revocable.
- A JWT can't be "logged out" before it expires: the server doesn't store it. Short expiry times limit the damage, and a deny-list or refresh-token rotation covers the rest.
- The role inside a token is a **copy**: after a role change, it's only up to date when the user gets a new token. For sensitive actions, load the user from the database.
- **Rate-limit** the login route, so nobody can try thousands of passwords (next lesson).
- Never log passwords or tokens.

Nest also has official packages for this: `@nestjs/authentication` for sign-in and `@nestjs/authorization` for permissions, and many existing apps use Passport through `@nestjs/passport`. Having built the pieces yourself, you'll recognise what those packages do for you.

## Exercises

1. Add `PATCH /admin/users/:id/role` with the body `{ "role": "admin" }`, for admins only. Validate the role with a DTO.
2. Add `POST /auth/change-password` (logged-in users) with `{ currentPassword, newPassword }`. It must check the current password first.
3. Make the `@CurrentUser()` decorator accept a property name, so `@CurrentUser('id') id: number` returns just the id.
4. Why does the test in "allows /admin only for admins" log in again after changing the role? What would happen with the old token?

## Solutions

::: details Solution 1
```ts
import { Body, Controller, NotFoundException, Param, ParseIntPipe, Patch } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { IsIn } from 'class-validator';
import { Repository } from 'typeorm';
import { Roles } from './auth.decorators.js';
import { type Role, User } from '../users/user.entity.js';

export class ChangeRoleDto {
  @IsIn(['user', 'admin'])
  role: Role;
}

@Controller('admin/users')
@Roles(['admin'])
export class AdminUsersController {
  constructor(@InjectRepository(User) private readonly users: Repository<User>) {}

  @Patch(':id/role')
  async changeRole(@Param('id', ParseIntPipe) id: number, @Body() dto: ChangeRoleDto) {
    const result = await this.users.update({ id }, { role: dto.role });
    if (result.affected === 0) throw new NotFoundException(`User ${id} not found`);
    return this.users.findOneBy({ id });
  }
}
```
:::

::: details Solution 2
```ts
import { Body, Controller, HttpCode, Injectable, Post, UnauthorizedException } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { IsString, Length } from 'class-validator';
import { Repository } from 'typeorm';
import { User } from '../users/user.entity.js';
import { type AuthUser, CurrentUser } from './current-user.decorator.js';
import { hashPassword, verifyPassword } from './password.js';

export class ChangePasswordDto {
  @IsString()
  currentPassword: string;

  @IsString()
  @Length(8, 72)
  newPassword: string;
}

@Injectable()
export class PasswordService {
  constructor(@InjectRepository(User) private readonly users: Repository<User>) {}

  async change(userId: number, dto: ChangePasswordDto): Promise<void> {
    const user = await this.users.findOne({ where: { id: userId }, select: { id: true, passwordHash: true } });
    if (!user || !(await verifyPassword(dto.currentPassword, user.passwordHash))) {
      throw new UnauthorizedException('Current password is wrong');
    }
    await this.users.update({ id: userId }, { passwordHash: await hashPassword(dto.newPassword) });
  }
}

@Controller('auth')
export class PasswordController {
  constructor(private readonly passwords: PasswordService) {}

  @Post('change-password')
  @HttpCode(204)
  change(@CurrentUser() user: AuthUser, @Body() dto: ChangePasswordDto) {
    return this.passwords.change(user.id, dto);
  }
}
```
:::

::: details Solution 3
The first argument of the factory is whatever is passed to the decorator:

```ts
import { createParamDecorator, ExecutionContext } from '@nestjs/common';
import type { AuthRequest, AuthUser } from './current-user.decorator.js';

export const CurrentUser = createParamDecorator(
  (property: keyof AuthUser | undefined, context: ExecutionContext) => {
    const user = context.switchToHttp().getRequest<AuthRequest>().user;
    return property ? user?.[property] : user;
  },
);
```
:::

::: details Solution 4
The token contains the role **at the moment it was signed**: `{ sub, email, role: 'user' }`. The guards trust the token and don't ask the database, so the old token would keep getting `403` until it expires. Logging in again creates a token with `role: 'admin'`. This is also why access tokens should be short-lived: a removed admin keeps their power only until the token expires.
:::
