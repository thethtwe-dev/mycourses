# JWT နဲ့ Authentication

API အများစုက ခေါ်နေသူက **ဘယ်သူလဲ** (**authentication**) နဲ့ **ဘာလုပ်ခွင့်ရှိလဲ** (**authorization**) ကို သိဖို့ လိုပါတယ်။ ဒီသင်ခန်းစာမှာ နှစ်ခုလုံးကို အခြေကနေ တည်ဆောက်ပါမယ်: password တွေကို လုံခြုံစွာ hash လုပ်ပြီး user register လုပ်ခြင်း၊ **JSON Web Token (JWT)** နဲ့ login ဝင်ခြင်း၊ default အားဖြင့် route တိုင်းကို ကာကွယ်တဲ့ global guard တစ်ခုနဲ့ **role** တွေ။

[API course ရဲ့ Authentication သင်ခန်းစာ](/my/api/intermediate/02-authentication) က အယူအဆတွေ (session နဲ့ token၊ JWT ထဲမှာ ဘာပါလဲ) ကို ရှင်းပြထားပါတယ်။ ဒီမှာတော့ Nest နည်းနဲ့ implement လုပ်ပါမယ်။

## အစီအစဉ်

```
POST /auth/register  { email, password, name }      →  201 the new user (never the password!)
POST /auth/login     { email, password }            →  200 { accessToken }
GET  /auth/me        Authorization: Bearer <token>  →  200 the current user
GET  /admin/users    (admins only)                  →  200 all users
```

Route တိုင်းက `@Public()` လို့ မှတ်မထားရင် **မှန်ကန်တဲ့ token လိုပါတယ်**။ Default အားဖြင့် ကာကွယ်ထားတာက ပိုလုံခြုံပါတယ်: route အသစ်မှာ decorator ထည့်ဖို့ မေ့သွားရင် public *လွန်း* သွားတာ မဟုတ်ဘဲ private *လွန်း* သွားတာပဲ ဖြစ်ပါတယ်။

<!-- check: skip -->
```bash
npm install @nestjs/jwt
```

## Password ကို လုံခြုံစွာ သိမ်းခြင်း

**Password ကို ဘယ်တော့မှ မသိမ်းပါနဲ့။** **Hash** ကို သိမ်းပါ: ရည်ရွယ်ချက်ရှိရှိ နှေးအောင်လုပ်ထားတဲ့ one-way function ရဲ့ output ပါ၊ ဒါမှ database ကို ခိုးသွားတဲ့ တိုက်ခိုက်သူက ခန့်မှန်းချက် သန်းချီကို လွယ်လွယ် မစမ်းနိုင်ပါဘူး။ **scrypt** (Node.js ထဲ ပါပြီးသား)၊ **argon2** ဒါမှမဟုတ် **bcrypt** လို password-hashing function ကို သုံးပါ၊ SHA-256 လို မြန်တဲ့ hash ကို ဘယ်တော့မှ မသုံးပါနဲ့။ Password တိုင်း ကျပန်း **salt** တစ်ခုစီ ရတာမို့ password တူတဲ့ user နှစ်ယောက်က hash မတူပါဘူး။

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

`timingSafeEqual` က ပထမ byte ကွဲသည်ဖြစ်စေ နောက်ဆုံး byte ကွဲသည်ဖြစ်စေ အချိန် အတူတူ ယူပါတယ်။ ရိုးရိုး `===` က ပထမဆုံး ကွဲတဲ့နေရာမှာ ရပ်ပြီး တိုက်ခိုက်သူက အဲဒါကို တိုင်းတာနိုင်ပါတယ်။

## User entity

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

`select: false` ဆိုတာ ပုံမှန် query တွေက hash ကို ဘယ်တော့မှ load မလုပ်တာမို့ response ထဲ မတော်တဆ ပေါက်ကြားလို့ မရပါဘူး။ Login က အတိအကျ တောင်းယူပါတယ်။

## လက်ရှိ user

Guard က token ကို စစ်ပြီးရင် user ရဲ့ data ကို request ပေါ် တင်ပေးပါတယ်။ ဒီ file က အဲဒီ ပုံသဏ္ဌာန်နဲ့ အဲဒါကို ဖတ်ပေးတဲ့ **custom parameter decorator** ကို သတ်မှတ်ပါတယ်၊ ဒါမှ handler တွေမှာ `@CurrentUser() user` လို့ ရေးလို့ရပါတယ်:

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

## Public route နဲ့ role အတွက် decorator များ

<!-- check: file=src/auth/auth.decorators.ts -->
```ts
import { SetMetadata } from '@nestjs/common';
import { Reflector } from '@nestjs/core';
import type { Role } from '../users/user.entity.js';

export const IS_PUBLIC_KEY = 'isPublic';
export const Public = () => SetMetadata(IS_PUBLIC_KEY, true);

export const Roles = Reflector.createDecorator<Role[]>();     // usage: @Roles(['admin'])
```

`Reflector.createDecorator()` က `SetMetadata` ရဲ့ type ပါတဲ့ အစားထိုးပါ: decorator ကိုယ်တိုင်က metadata key *ဖြစ်ပြီး* ပေးလိုက်တဲ့ တန်ဖိုးကို TypeScript က စစ်ပါတယ်။

## Guard များ

**Auth guard** က `Authorization: Bearer <token>` header ကို စစ်ပါတယ်။ `JwtService.verifyAsync()` က signature *နဲ့* သက်တမ်းကုန်ချိန်ကို စစ်ပြီး တစ်ခုခု မှားရင် throw လုပ်ပါတယ်:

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

**Roles guard** က အဲဒါပြီးမှ run ပါတယ်။ `@Roles()` မပါတဲ့ route တွေက login ဝင်ထားတဲ့ user တိုင်းအတွက် ဖွင့်ထားပါတယ်:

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

Status code နှစ်ခုကို သတိပြုပါ: **401** က "မင်းဘယ်သူလဲ မသိဘူး" (login ဝင်ပါ)၊ **403** က "မင်းဘယ်သူလဲ သိတယ်၊ အဖြေက မရဘူး" ပါ။

## Register နဲ့ login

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

Service က register လုပ်တဲ့အခါ hash လုပ်ပြီး login မှာ စစ်ပါတယ်။ မသိတဲ့ email နဲ့ password မှားတာ နှစ်ခုလုံးအတွက် login က error **တူတူ** ပေးတာကို သတိပြုပါ: message မတူရင် ဘယ် email တွေမှာ account ရှိလဲဆိုတာ တိုက်ခိုက်သူကို ပြောပြသလို ဖြစ်သွားပါမယ်။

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

Controller တွေက decorator တွေ အလုပ်လုပ်ပုံကို ပြပါတယ်:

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

## ချိတ်ဆက်ခြင်း

`JwtModule.registerAsync()` က app ဖန်တီးတဲ့အခါ secret ကို ဖတ်ပါတယ်။ Guard နှစ်ခုကို global အဖြစ် **အစီအစဉ်အတိုင်း** register လုပ်ပါတယ်: authentication အရင်၊ ပြီးမှ role:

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

တကယ့် app မှာ secret က `ConfigModule` (ပြီးခဲ့တဲ့ သင်ခန်းစာ) ကနေ လာပြီး server တစ်ခုတည်းသာ သိတဲ့ ကျပန်း string အရှည်ကြီး ဖြစ်ပါတယ်:

<!-- check: skip -->
```bash
node -e "console.log(require('node:crypto').randomBytes(48).toString('base64url'))"
```

## Auth flow ကို test လုပ်ခြင်း

ပြီးခဲ့တဲ့ သင်ခန်းစာလိုပဲ test environment ကို Vitest config ထဲ ထည့်ပါတယ်:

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

- **HTTPS** ကို အမြဲ သုံးပါ၊ ရိုးရိုး HTTP နဲ့ ပို့တဲ့ token ကို ခိုးယူလို့ရပါတယ်။
- Access token တွေကို **သက်တမ်းတို** (မိနစ်ပိုင်း) ထားပါ။ Session ရှည်ရှည်အတွက် **refresh token** တွေ ထည့်ပါ: သက်တမ်းရှည်၊ database ထဲ သိမ်းထားပြီး ရုပ်သိမ်းလို့ရပါတယ်။
- JWT ကို သက်တမ်းမကုန်ခင် "logout" လုပ်လို့ မရပါဘူး: server က မသိမ်းထားလို့ပါ။ သက်တမ်းတိုတာက ထိခိုက်မှုကို ကန့်သတ်ပေးပြီး ကျန်တာကို deny-list ဒါမှမဟုတ် refresh-token rotation က ဖြေရှင်းပါတယ်။
- Token ထဲက role က **မိတ္တူ** ပါ: role ပြောင်းပြီးနောက် user က token အသစ် ရမှပဲ နောက်ဆုံးအခြေအနေ ဖြစ်ပါတယ်။ အရေးကြီးတဲ့ လုပ်ဆောင်ချက်တွေအတွက် user ကို database ကနေ load လုပ်ပါ။
- Password ထောင်ချီ ဘယ်သူမှ မစမ်းနိုင်အောင် login route ကို **rate-limit** လုပ်ပါ (နောက်သင်ခန်းစာ)။
- Password ဒါမှမဟုတ် token တွေကို ဘယ်တော့မှ log မထုတ်ပါနဲ့။

Nest မှာ ဒီအတွက် official package တွေလည်း ရှိပါတယ်: sign-in အတွက် `@nestjs/authentication`၊ permission အတွက် `@nestjs/authorization`၊ ရှိပြီးသား app အများအပြားကလည်း `@nestjs/passport` ကနေ Passport ကို သုံးကြပါတယ်။ အစိတ်အပိုင်းတွေကို ကိုယ်တိုင် တည်ဆောက်ဖူးပြီဆိုတော့ အဲဒီ package တွေက ဘာလုပ်ပေးလဲ မှတ်မိနိုင်ပါပြီ။

## လေ့ကျင့်ခန်းများ

1. Admin တွေအတွက်ပဲ `{ "role": "admin" }` body ပါတဲ့ `PATCH /admin/users/:id/role` ကို ထည့်ပါ။ Role ကို DTO နဲ့ validate လုပ်ပါ။
2. Login ဝင်ထားတဲ့ user တွေအတွက် `{ currentPassword, newPassword }` ပါတဲ့ `POST /auth/change-password` ကို ထည့်ပါ။ လက်ရှိ password ကို အရင် စစ်ရပါမယ်။
3. `@CurrentUser('id') id: number` က id ကိုပဲ ပြန်ပေးအောင် `@CurrentUser()` decorator က property နာမည်ကို လက်ခံအောင် လုပ်ပါ။
4. "allows /admin only for admins" test မှာ role ပြောင်းပြီးနောက် ဘာလို့ login ပြန်ဝင်တာလဲ? Token အဟောင်းနဲ့ဆိုရင် ဘာဖြစ်မလဲ?

## အဖြေများ

::: details အဖြေ ၁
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

::: details အဖြေ ၂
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

::: details အဖြေ ၃
Factory ရဲ့ ပထမ argument က decorator ကို ပေးလိုက်တဲ့ အရာပါ:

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

::: details အဖြေ ၄
Token ထဲမှာ **sign လုပ်ခဲ့တဲ့ အချိန်က** role ပါပါတယ်: `{ sub, email, role: 'user' }`။ Guard တွေက token ကို ယုံပြီး database ကို မမေးတာမို့ token အဟောင်းက သက်တမ်းမကုန်မချင်း `403` ကို ဆက်ရနေပါမယ်။ Login ပြန်ဝင်ရင် `role: 'admin'` ပါတဲ့ token အသစ် ရပါတယ်။ Access token တွေ သက်တမ်းတိုသင့်တဲ့ အကြောင်းရင်းလည်း ဒါပါပဲ: ဖယ်ရှားခံရတဲ့ admin က token သက်တမ်းကုန်တဲ့အထိပဲ အာဏာ ဆက်ရှိနေပါတယ်။
:::
