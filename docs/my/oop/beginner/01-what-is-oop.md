# OOP ဆိုတာ ဘာလဲ?

## Procedural ရေးဟန်

Procedural code မှာ data နဲ့ အဲဒီ data ကို သုံးတဲ့ function တွေက **သီးခြားစီ** ရှိပါတယ်:

```python
account_owner = "Su"
account_balance = 0

def deposit(balance, amount):
    return balance + amount

account_balance = deposit(account_balance, 100)
```

Program သေးသေးလေးတွေအတွက် အဆင်ပြေပါတယ်။ ဒါပေမဲ့ account ၅၀၊ ချေးငွေ၊ ကတ်နဲ့ customer တွေပါ ရှိလာရင် ဘယ် function က ဘယ် data နဲ့ သက်ဆိုင်လဲ သိရခက်လာပြီး ဘယ် code ကမဆို data ကို မမှန်တဲ့ အခြေအနေ (ဥပမာ အနုတ် balance) ထဲ ရောက်အောင် လုပ်မိဖို့ လွယ်လာပါတယ်။

## Object-oriented ရေးဟန်

OOP က **data နဲ့ အပြုအမူ (behaviour) ကို object တွေအဖြစ် အတူတကွ စုစည်း** ပေးပါတယ်:

::: code-group
```python [Python]
class BankAccount:
    def __init__(self, owner):
        self.owner = owner
        self.balance = 0

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be positive")
        self.balance += amount

acc = BankAccount("Su")
acc.deposit(100)
print(acc.balance)   # 100
```

```go [Go]
type BankAccount struct {
    Owner   string
    Balance float64
}

func (a *BankAccount) Deposit(amount float64) error {
    if amount <= 0 {
        return errors.New("amount must be positive")
    }
    a.Balance += amount
    return nil
}

func main() {
    acc := &BankAccount{Owner: "Su"}
    acc.Deposit(100)
    fmt.Println(acc.Balance)   // 100
}
```
:::

အခု account က ကိုယ့်ကိုယ်ကို **ဘယ်လို ငွေသွင်းရမလဲ သိပြီး** ကိုယ်ပိုင် စည်းမျဉ်းတွေကို ကျင့်သုံးပါတယ်။

## အဓိက ဝေါဟာရများ

| ဝေါဟာရ | အဓိပ္ပာယ် | ဥပမာ |
|---|---|---|
| **Class** / type | ပုံစံငယ် (blueprint) | `BankAccount` |
| **Object** / instance | ပုံစံငယ်ကနေ ဆောက်ထားတဲ့ အရာ | Su ရဲ့ account၊ Aung ရဲ့ account |
| **Attribute** / field | Object ထဲမှာ သိမ်းထားတဲ့ data | `owner`, `balance` |
| **Method** | Object နဲ့ သက်ဆိုင်တဲ့ function | `deposit()` |

Class တစ်ခု၊ object အများကြီး — မုန့်ပုံစံခွက် တစ်ခုနဲ့ မုန့်အများကြီး ထုတ်သလိုပါပဲ။ မုန့် (object) တစ်ခုချင်းစီမှာ ကိုယ်ပိုင် data ရှိပါတယ်။

## OOP ရဲ့ မဏ္ဍိုင် လေးခု

| မဏ္ဍိုင် | အယူအဆ | သင်ခန်းစာ |
|---|---|---|
| **Encapsulation** | အတွင်းပိုင်း အသေးစိတ်ကို ဖုံးကွယ်ပြီး data ကို method တွေနဲ့ ကာကွယ် | [Encapsulation](./03-encapsulation) |
| **Inheritance** | ရှိပြီးသား type တွေကနေ type အသစ်တွေ တည်ဆောက် | [Inheritance နဲ့ Composition](../intermediate/01-inheritance-and-composition) |
| **Polymorphism** | Type မတူတာတွေက method call တစ်ခုတည်းကို ကိုယ့်နည်းကိုယ့်ဟန်နဲ့ တုံ့ပြန် | [Polymorphism နဲ့ Interface များ](../intermediate/02-polymorphism-and-interfaces) |
| **Abstraction** | တစ်ခုခုက *ဘာ* လုပ်လဲကို ပြပြီး *ဘယ်လို* လုပ်လဲကို ဖုံးကွယ် | [Abstraction](../intermediate/03-abstraction) |

## Go က object-oriented လား?

Go FAQ က *"ဟုတ်လည်းဟုတ်၊ မဟုတ်လည်း မဟုတ်"* လို့ ဖြေပါတယ်။ Go မှာ:

- ✅ Method ပါတဲ့ type တွေ ရှိတယ်
- ✅ Encapsulation (exported နဲ့ unexported နာမည်များ) ရှိတယ်
- ✅ Polymorphism (interface များ) ရှိတယ်
- ❌ Class မရှိဘူး
- ❌ Inheritance မရှိဘူး — အဲဒီအစား **composition** (embedding) ကို သုံးတယ်

အတွေ့အကြုံရှိ developer အများအပြားက Go ရဲ့ ချဉ်းကပ်ပုံက OOP ရဲ့ အဖြစ်အများဆုံး ပြဿနာတွေ (နက်ရှိုင်းပြီး ကျိုးလွယ်တဲ့ class hierarchy တွေ) ကို ရှောင်နိုင်တယ်လို့ ယူဆကြပါတယ်။ ဘာကြောင့်လဲဆိုတာ Intermediate အဆင့်မှာ တွေ့ရပါလိမ့်မယ်။

## OOP ကို ဘာကြောင့် သင်သင့်လဲ?

- **Model လုပ်ခြင်း** — code က တကယ့်အရာတွေနဲ့ သဘာဝကျကျ ကိုက်ညီပါတယ်: user၊ order၊ game ထဲက ရန်သူ စတာတွေပါ။
- **စနစ်တကျ ဖြစ်ခြင်း** — ဆက်စပ်တဲ့ code တွေ အတူတူ ရှိနေပါတယ်။
- **ဘေးကင်းခြင်း** — object တွေက ကိုယ်ပိုင် data ကို ကာကွယ်ပါတယ်။
- **ပြန်သုံးခြင်းနဲ့ ချဲ့ထွင်ခြင်း** — code အဟောင်းကို ပြန်မရေးဘဲ type အသစ်တွေ ထည့်လို့ရပါတယ်။
- **Framework များ** — Django၊ NestJS၊ Spring၊ Unity နဲ့ game engine တွေကို OOP အယူအဆတွေပေါ်မှာ တည်ဆောက်ထားပါတယ်။

::: tip OOP က အမြဲတမ်း အဖြေ မဟုတ်ပါ
Script တိုတိုလေး တစ်ခုအတွက် function တွေနဲ့တင် လုံလောက်လေ့ရှိပါတယ်။ အတူတကွ ရှိသင့်တဲ့ **စည်းမျဉ်းနဲ့ အပြုအမူပါတဲ့ data** ရှိတဲ့အခါ object တွေကို သုံးပါ။
:::

## လေ့ကျင့်ခန်းများ

1. နေ့တိုင်း သုံးတဲ့ app တစ်ခု (ဥပမာ food delivery app) ကို စဉ်းစားပါ။ အဲဒီ app မှာ ရှိနိုင်တဲ့ object ၄ ခုကို attribute ၂ ခုနဲ့ method ၂ ခုစီနဲ့ စာရင်းပြုစုပါ။
2. ဒီ procedural code ကို method တွေပါတဲ့ class/struct အဖြစ် ပြန်ရေးပါ: `width`, `height`, `area()` နဲ့ `perimeter()` ပါတဲ့ `rectangle`။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁ — food delivery app
| Object | Attribute များ | Method များ |
|---|---|---|
| `Customer` | name, address | `place_order()`, `rate_rider()` |
| `Restaurant` | name, menu | `accept_order()`, `mark_ready()` |
| `Order` | items, status | `add_item()`, `total()` |
| `Rider` | name, location | `pick_up()`, `deliver()` |

အဖြေမှန် တစ်ခုတည်း မရှိပါဘူး — အရေးကြီးတာက **data** ကို အဲဒီ data ကို သုံးတဲ့ **အပြုအမူ** နဲ့ အုပ်စုဖွဲ့တာပါ။
:::

:::: details အဖြေ ၂
::: code-group
```python [Python]
class Rectangle:
    def __init__(self, width, height):
        self.width = width
        self.height = height

    def area(self):
        return self.width * self.height

    def perimeter(self):
        return 2 * (self.width + self.height)

r = Rectangle(3, 4)
assert r.area() == 12 and r.perimeter() == 14
```

```go [Go]
type Rectangle struct {
    Width, Height float64
}

func (r Rectangle) Area() float64      { return r.Width * r.Height }
func (r Rectangle) Perimeter() float64 { return 2 * (r.Width + r.Height) }

// Rectangle{3, 4}.Area() → 12
```
:::
::::
