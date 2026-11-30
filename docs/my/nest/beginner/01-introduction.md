# မိတ်ဆက်နဲ့ Setup

## NestJS ဆိုတာ ဘာလဲ?

Node.js က JavaScript ကို server ပေါ်မှာ run ခွင့်ပေးပါတယ်။ ရိုးရိုး Node.js ဒါမှမဟုတ် **Express** နဲ့ဆိုရင် အရာအားလုံးကို ဘယ်လို စီစဉ်မလဲ ကိုယ်တိုင် ဆုံးဖြတ်ရပါတယ် — route တွေ ဘယ်မှာထားမလဲ၊ database code ဘယ်မှာထားမလဲ၊ အစိတ်အပိုင်းတွေ တစ်ခုနဲ့တစ်ခု ဘယ်လို ရှာတွေ့မလဲ။ API သေးသေးလေးဆိုရင် သပ်သပ်ရပ်ရပ် ရှိနေပေမဲ့ ကြီးလာရင် တစ်ခုနဲ့တစ်ခု import လုပ်ထားတဲ့ file တွေ ရှုပ်ထွေးသွားတတ်ပါတယ်။

**NestJS** က အဲဒီ ဖွဲ့စည်းပုံကို ထည့်ပေးပါတယ်။ Express (ဒါမှမဟုတ် တခြား HTTP library) ပေါ်မှာ run တာမို့ Node.js ecosystem တစ်ခုလုံးကို ဆက်သုံးနိုင်ပြီး app တိုင်းကို layout တစ်မျိုးတည်း ပေးပါတယ်:

| အစိတ်အပိုင်း | တာဝန် | ဥပမာ |
|---|---|---|
| **Controller** | HTTP request တွေကို လက်ခံပြီး response ပြန်ပေး | `GET /tasks` → task စာရင်း |
| **Provider** (service) | logic နဲ့ data access ကို ကိုင်ထား | `TasksService.findAll()` |
| **Module** | ဆက်စပ်တဲ့ controller နဲ့ provider တွေကို စုထား | `TasksModule` |

Nest က ဒီအစိတ်အပိုင်းတွေကို **dependency injection** နဲ့ ချိတ်ဆက်ပါတယ်: controller က "`TasksService` တစ်ခု လိုတယ်" လို့ ပြောရင် Nest က အဲဒါကို ဖန်တီးပြီး ထည့်ပေးပါတယ်။ ဘယ်လိုလဲဆိုတာ သင်ခန်းစာ ၃ မှာ တွေ့ရပါမယ်။

NestJS က ဒီလို အခြေအနေတွေမှာ ကောင်းတဲ့ ရွေးချယ်မှုပါ:

- API ကြီးလာမယ်၊ ဒါမှမဟုတ် developer အများအပြား အတူတူ လုပ်ကြမယ်
- request body ကနေ database အထိ နေရာတိုင်းမှာ TypeScript type တွေ လိုချင်တယ်
- လိုတာ အကုန်ပါပြီးသား ဖြစ်တာကို ကြိုက်တယ်: validation၊ auth၊ OpenAPI docs၊ testing tool၊ WebSocket နဲ့ queue အားလုံးအတွက် official package တွေ ရှိပါတယ်

Script သေးသေးလေး ဒါမှမဟုတ် endpoint တစ်ခုတည်းအတွက်ဆိုရင် ရိုးရိုး Node.js နဲ့ လုံလောက်ပါတယ်။ Route အနည်းငယ်ထက် ပိုလာတဲ့အခါ Nest က ပိုထင်ရှားလာပါတယ်။

## TypeScript ၁၀ မိနစ်

Nest app တွေကို **TypeScript** နဲ့ ရေးပါတယ်: JavaScript နဲ့ **type** တွေ ပေါင်းထားတာပါ။ TypeScript compiler (`tsc`) က type တွေကို စစ်ပြီး ဖယ်ထုတ်လိုက်တာမို့ တကယ် run တာက ရိုးရိုး JavaScript ပါ။

### Type များ

```ts
let title: string = 'Buy rice';
let done = false;                 // TypeScript infers the type: boolean
const tags: string[] = ['home', 'food'];

function add(a: number, b: number): number {
  return a + b;
}

add(2, 3);        // 5
```

Type မှားရင် compile error ဖြစ်ပြီး code မ run ခင်ကတည်းက တွေ့ရပါတယ်:

<!-- check: error -->
```ts
let count: number = 5;
count = 'five';   // error TS2322: Type 'string' is not assignable to type 'number'.
```

### Interface နဲ့ type alias

Object တစ်ခုရဲ့ ပုံသဏ္ဌာန်ကို ဖော်ပြပါ:

```ts
interface Task {
  id: number;
  title: string;
  done: boolean;
  dueDate?: string;               // ? means optional
}

type Status = 'todo' | 'doing' | 'done';   // only these three strings are allowed

const task: Task = { id: 1, title: 'Learn NestJS', done: false };
const status: Status = 'doing';
```

### Class များ

Nest က အရာအားလုံးနီးပါးအတွက် class တွေကို သုံးပါတယ်။ Constructor ထဲက `private readonly` က property တစ်ခုကို ဖန်တီးပြီး တန်ဖိုးထည့်ပေးတဲ့ shortcut ပါ:

```ts
class Counter {
  constructor(private readonly start: number) {}   // creates this.start

  next(step = 1): number {
    return this.start + step;
  }
}

const c = new Counter(10);
console.log(c.next());   // 11
```

### Generic များ

**Generic** ဆိုတာ `Array<string>` ဒါမှမဟုတ် `Promise<number>` လိုမျိုး parameter ပါတဲ့ type ပါ:

```ts
function first<T>(items: T[]): T | undefined {
  return items[0];
}

const n = first([3, 1, 2]);          // n is number | undefined
const s = first(['a', 'b']);         // s is string | undefined

async function load(): Promise<string> {
  return 'data';
}
```

### Decorator များ

**Decorator** ဆိုတာ `@` နဲ့ စပြီး class၊ method၊ property ဒါမှမဟုတ် parameter တစ်ခုမှာ အချက်အလက် ကပ်ပေးတဲ့ function ပါ။ Nest က အဲဒီအချက်အလက်ကို ဖတ်ပြီး app ကို ချိတ်ဆက်ပါတယ်:

```ts
import { Controller, Get } from '@nestjs/common';

@Controller('hello')          // this class handles requests under /hello
export class HelloController {
  @Get()                      // this method handles GET /hello
  sayHello() {
    return 'Hello!';
  }
}
```

ဒီလို decorator တွေကို အမြဲ ရေးရပါမယ်၊ ဒါပေမဲ့ ကိုယ်ပိုင် decorator function ရေးဖို့ လိုခဲပါတယ်။

### ES module များ

Nest 12 project တွေက **ES module** (`import`/`export`) ကို သုံးပါတယ်။ စစချင်း လူတိုင်းကို အံ့ဩစေတဲ့ စည်းကမ်း တစ်ခု ရှိပါတယ်: disk ပေါ်က file က `.ts` ဖြစ်နေပေမဲ့ **relative import တွေဟာ `.js` နဲ့ ဆုံးရပါတယ်**။

```ts
import { Controller } from '@nestjs/common';             // a package: no extension
import { AppService } from './app.service.js';           // your own file: .js
```

အကြောင်းရင်း: TypeScript က import path တွေကို ပြင်မရေးပေးပါဘူး၊ compile ပြီးရင် Node.js က load လုပ်တဲ့ file က တကယ်ကို `app.service.js` ဖြစ်ပါတယ်။

## Tool များ install လုပ်ခြင်း

1. **Node.js 24 LTS** ကို [nodejs.org](https://nodejs.org) ကနေ (ဒါမှမဟုတ် `nvm`၊ `fnm` လို version manager နဲ့) install လုပ်ပါ။ `npm` ပါပြီးသား ပါလာပါတယ်။
2. Nest CLI ကို install လုပ်ပါ:

<!-- check: skip -->
```bash
node --version             # v24.x
npm install -g @nestjs/cli
nest --version             # 12.x
```

3. Project တစ်ခု ဖန်တီးပါ:

<!-- check: skip -->
```bash
nest new hello-nest
```

CLI က မေးခွန်း နှစ်ခု မေးပါတယ်။ Package manager အဖြစ် **npm** ကို၊ module system အဖြစ် **ESM (ES Modules)** ကို ရွေးပါ: ESM project တွေမှာ testing အတွက် Vitest ပါလာပြီး ဒီ course က အဲဒါကို သုံးပါတယ်။ ပြီးရင် package တွေကို install လုပ်ပေးပါတယ်။

4. File save တိုင်း ပြန်စတဲ့ watch mode နဲ့ app ကို စပါ:

<!-- check: skip -->
```bash
cd hello-nest
npm run start:dev
```

Browser မှာ `http://localhost:3000` ကို ဖွင့်ပါ၊ ဒါမှမဟုတ် curl သုံးပါ:

<!-- check: skip -->
```bash
curl http://localhost:3000
# Hello World!
```

## Project ကို လှည့်ကြည့်ခြင်း

```
hello-nest/
├── src/
│   ├── main.ts                    # starts the app
│   ├── app.module.ts              # the root module
│   ├── app.controller.ts          # handles GET /
│   ├── app.service.ts             # the logic behind it
│   └── app.controller.spec.ts     # a unit test
├── test/
│   └── app.e2e-spec.ts            # an end-to-end test
├── package.json                   # "type": "module", scripts, dependencies
├── tsconfig.json                  # TypeScript settings
├── vitest.config.ts               # test settings
└── nest-cli.json                  # CLI settings
```

App စတဲ့နေရာကနေ စပြီး `src/` ထဲက file လေးခုကို ဖတ်ကြည့်ရအောင်။

`main.ts` က root module ကနေ app ကို ဖန်တီးပြီး listen စလုပ်ပါတယ်:

<!-- check: file=src/main.ts -->
```ts
import { NestFactory } from '@nestjs/core';
import { AppModule } from './app.module.js';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  await app.listen(process.env.PORT ?? 3000);
}
await bootstrap();
```

`app.module.ts` က module ရဲ့ controller နဲ့ provider တွေကို စာရင်းပြုစုထားပါတယ်။ `@Module()` က ရိုးရိုး class တစ်ခုကို module ဖြစ်အောင် လုပ်တဲ့ decorator ပါ:

<!-- check: file=src/app.module.ts -->
```ts
import { Module } from '@nestjs/common';
import { AppController } from './app.controller.js';
import { AppService } from './app.service.js';

@Module({
  imports: [],
  controllers: [AppController],
  providers: [AppService],
})
export class AppModule {}
```

`app.controller.ts` က `GET /` ကို method တစ်ခုနဲ့ ချိတ်ပါတယ်။ Constructor က `AppService` တစ်ခု တောင်းပြီး Nest က ထည့်ပေးပါတယ်:

<!-- check: file=src/app.controller.ts -->
```ts
import { Controller, Get } from '@nestjs/common';
import { AppService } from './app.service.js';

@Controller()
export class AppController {
  constructor(private readonly appService: AppService) {}

  @Get()
  getHello(): string {
    return this.appService.getHello();
  }
}
```

`app.service.ts` က logic ကို ကိုင်ထားပါတယ်။ `@Injectable()` က Nest ကို ဒီ class ကို ဖန်တီးပြီး တခြားနေရာတွေမှာ inject လုပ်လို့ရတယ်လို့ ပြောပါတယ်:

<!-- check: file=src/app.service.ts -->
```ts
import { Injectable } from '@nestjs/common';

@Injectable()
export class AppService {
  getHello(): string {
    return 'Hello World!';
  }
}
```

Request တစ်ခုရဲ့ စီးဆင်းပုံက: **`GET /` → `AppController.getHello()` → `AppService.getHello()` → `"Hello World!"`**။

## ပထမဆုံး test

Project မှာ unit test တစ်ခုလည်း ပါလာပါတယ်။ `Test.createTestingModule()` က test အတွက်ပဲ Nest app သေးသေးလေး တစ်ခု တည်ဆောက်ပေးပါတယ်:

<!-- check: file=src/app.controller.spec.ts -->
```ts
import { Test, TestingModule } from '@nestjs/testing';
import { AppController } from './app.controller.js';
import { AppService } from './app.service.js';

describe('AppController', () => {
  let appController: AppController;

  beforeEach(async () => {
    const app: TestingModule = await Test.createTestingModule({
      controllers: [AppController],
      providers: [AppService],
    }).compile();

    appController = app.get(AppController);
  });

  it('returns "Hello World!"', () => {
    expect(appController.getHello()).toBe('Hello World!');
  });
});
```

Test တွေကို run ပါ:

<!-- check: skip -->
```bash
npm test             # unit tests (*.spec.ts)
npm run test:e2e     # end-to-end tests (test/*.e2e-spec.ts)
```

`describe`၊ `it`၊ `beforeEach` နဲ့ `expect` တွေက **Vitest** ကနေ လာတာပါ။ Project config က Vitest ရဲ့ global တွေကို ဖွင့်ထားလို့ import မလုပ်ဘဲ နေရာတိုင်းမှာ သုံးလို့ရပါတယ်။

## အသုံးဝင်တဲ့ npm script များ

| Command | လုပ်တာ |
|---|---|
| `npm run start:dev` | app ကို run ပြီး save တိုင်း ပြန်စ |
| `npm run build` | TypeScript ကို `dist/` ထဲ compile လုပ် |
| `npm run start:prod` | compile လုပ်ပြီးသား app ကို run: `node dist/main` |
| `npm test` | unit test တွေ run |
| `npm run test:e2e` | end-to-end test တွေ run |
| `npm run lint` | oxlint နဲ့ code ကို စစ် |

## လေ့ကျင့်ခန်းများ

1. နှုတ်ဆက်စာကို `Mingalaba from NestJS!` လို့ ပြောင်းပါ။ အခု ဘယ် test fail သွားလဲ၊ ဘယ်လို ပြင်မလဲ?
2. `AppService` မှာ `{ status: 'ok' }` object ကို ပြန်ပေးတဲ့ `getStatus()` method တစ်ခု၊ `AppController` မှာ အဲဒါကို ပြန်ပေးတဲ့ `GET /status` route တစ်ခု ထည့်ပါ။ curl မှာ response က ဘယ်လို ပုံစံ ပေါ်လဲ?
3. `title` (string)၊ `pages` (number) နဲ့ optional `author` ပါတဲ့ `Book` interface တစ်ခု၊ ပြီးရင် `totalPages(books: Book[]): number` function တစ်ခု ရေးပါ။
4. မ run ကြည့်ဘဲ Nest 12 ESM project မှာ `import { AppService } from './app.service';` က ဘာကြောင့် fail ဖြစ်လဲ ရှင်းပြပါ။

## အဖြေများ

::: details အဖြေ ၁
`app.service.ts` ထဲက string ကို ပြောင်းပါ:

```ts
import { Injectable } from '@nestjs/common';

@Injectable()
export class AppService {
  getHello(): string {
    return 'Mingalaba from NestJS!';
  }
}
```

`app.controller.spec.ts` ထဲက unit test က `'Hello World!'` ကို မျှော်လင့်နေဆဲမို့ fail ဖြစ်ပါတယ်။ `toBe(...)` ထဲက မျှော်လင့်ထားတဲ့ တန်ဖိုးကို update လုပ်ပါ။ ရည်ရွယ်ချက်ရှိရှိ ပြောင်းလဲပြီးနောက် test fail ဖြစ်တာ ပုံမှန်ပါပဲ: test က code ဘာလုပ်သင့်လဲဆိုတာကို မှတ်တမ်းတင်ထားတာမို့ သူလည်း လိုက်ပြောင်းရပါတယ်။
:::

::: details အဖြေ ၂
```ts
import { Controller, Get, Injectable } from '@nestjs/common';

@Injectable()
export class AppService {
  getHello(): string {
    return 'Hello World!';
  }

  getStatus() {
    return { status: 'ok' };
  }
}

@Controller()
export class AppController {
  constructor(private readonly appService: AppService) {}

  @Get('status')
  getStatus() {
    return this.appService.getStatus();
  }
}
```

Handler က object ဒါမှမဟုတ် array ကို ပြန်ပေးရင် Nest က JSON အဖြစ် ပြောင်းပြီး `Content-Type: application/json` header ကို set လုပ်ပါတယ်:

```
$ curl -i http://localhost:3000/status
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8

{"status":"ok"}
```

String ကို ပြန်ပေးရင်တော့ ဒီအတိုင်း `text/html` အဖြစ် ပို့ပါတယ်။
:::

::: details အဖြေ ၃
```ts
interface Book {
  title: string;
  pages: number;
  author?: string;
}

function totalPages(books: Book[]): number {
  return books.reduce((sum, book) => sum + book.pages, 0);
}

console.log(totalPages([
  { title: 'Clean Code', pages: 464 },
  { title: 'Refactoring', pages: 448, author: 'Martin Fowler' },
]));   // 912
```
:::

::: details အဖြေ ၄
ES module မှာ Node.js က ကိုယ်ရေးတဲ့ path အတိအကျကို load လုပ်ပြီး extension ကို ဘယ်တော့မှ ခန့်မှန်းမပေးပါဘူး။ Compile ပြီးရင် disk ပေါ်က file က `app.service.js` ဖြစ်တာမို့ import မှာ `./app.service.js` လို့ ရေးရပါမယ်။ TypeScript ကလည်း ဒီစည်းကမ်းကို သိပါတယ် (`"moduleResolution": "nodenext"`)၊ ဒါကြောင့် compile လုပ်ချိန်မှာပဲ error ပြပါတယ်: *Relative import paths need explicit file extensions*။
:::
