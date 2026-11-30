# Inheritance နဲ့ Composition

Type တွေကြား code ကို ပြန်သုံးဖို့ အဓိက နည်းလမ်း နှစ်ခု ရှိပါတယ်: **inheritance** ("ဖြစ်တယ်" — is-a) နဲ့ **composition** ("ရှိတယ်" — has-a)။

## Inheritance (Python)

**Child class** က **parent class** ရဲ့ attribute နဲ့ method တွေကို အမွေဆက်ခံပြီး အပြုအမူ အသစ်ထည့်တာ ဒါမှမဟုတ် ပြောင်းတာ လုပ်နိုင်ပါတယ်။

```python
class Animal:
    def __init__(self, name):
        self.name = name

    def eat(self):
        return f"{self.name} is eating"

    def speak(self):
        return "..."


class Dog(Animal):                 # Dog inherits from Animal
    def speak(self):               # override
        return f"{self.name} says woof"


class Cat(Animal):
    def __init__(self, name, indoor=True):
        super().__init__(name)     # call the parent constructor
        self.indoor = indoor

    def speak(self):
        return f"{self.name} says meow"


d = Dog("Buddy")
print(d.eat())                 # Buddy is eating   ← inherited
print(d.speak())               # Buddy says woof   ← overridden
print(isinstance(d, Animal))   # True — a Dog IS an Animal
```

### super()

`super()` က method ရဲ့ parent version ကို ခေါ်ပါတယ် — အပြုအမူကို အစားထိုးမယ့်အစား **ချဲ့ထွင်** ဖို့ အသုံးဝင်ပါတယ်:

```python
class LoudDog(Dog):
    def speak(self):
        return super().speak().upper() + "!!!"

print(LoudDog("Max").speak())   # MAX SAYS WOOF!!!
```

## Go မှာ inheritance မရှိပါ — embedding ကို သုံးပါတယ်

Go က struct တစ်ခုကို နောက်တစ်ခုထဲ **embed** လုပ်ပါတယ်။ Embed လုပ်ထားတဲ့ type ရဲ့ field နဲ့ method တွေက **အပေါ်ကို တက်လာ (promoted)** တာမို့ တိုက်ရိုက် သုံးလို့ ရပါတယ်။

```go
type Animal struct {
    Name string
}

func (a Animal) Eat() string {
    return a.Name + " is eating"
}

type Dog struct {
    Animal          // embedded — Dog HAS an Animal
    Breed string
}

func (d Dog) Speak() string {
    return d.Name + " says woof"   // d.Name is promoted from Animal
}

func main() {
    d := Dog{Animal: Animal{Name: "Buddy"}, Breed: "Shiba"}
    fmt.Println(d.Eat())     // Buddy is eating   ← promoted method
    fmt.Println(d.Speak())
}
```

Inheritance နဲ့ **တူသလို ထင်ရ** ပေမဲ့ အရေးကြီးတဲ့ ကွာခြားချက် ရှိပါတယ်: `Dog` က `Animal` **မဟုတ်ပါဘူး**။ `Animal` ကို မျှော်လင့်တဲ့ function ဆီ `Dog` ကို ပေးလို့ မရပါဘူး:

```go
func feed(a Animal) {}
// feed(d)          // ❌ compile error
feed(d.Animal)      // ✅ pass the embedded part explicitly
```

"အဖြစ် သုံးလို့ရတယ်" ဆိုတဲ့ ဆက်ဆံရေးအတွက် Go က **interface** တွေကို သုံးပါတယ် (နောက်သင်ခန်းစာ)။

## နက်ရှိုင်းတဲ့ inheritance ရဲ့ ပြဿနာ

Inheritance hierarchy တွေက အစမှာ သပ်သပ်ရပ်ရပ် ရှိသလို ထင်ရပါတယ်:

```
Animal
├── Bird        (can fly)
│   ├── Eagle
│   └── Penguin   ← 🤔 can't fly!
└── Fish        (can swim)
    └── FlyingFish  ← 🤔 can fly, but it's under Fish
```

လက်တွေ့ကမ္ဘာက အရာတွေက သစ်ပင်တစ်ပင်တည်းထဲ ကိုက်ညီတာ ရှားပါတယ်။ နက်ရှိုင်းတဲ့ hierarchy တွေရဲ့ ပြဿနာများ:

- **ကျိုးလွယ်တဲ့ base class:** parent ကို ပြင်ရင် child တိုင်း ပျက်သွားနိုင်တယ်။
- **အတင်းအကျပ် အမွေဆက်ခံရခြင်း:** `Penguin` က မရှိသင့်တဲ့ `fly()` ကို အမွေရသွားတယ်။
- **တင်းကျပ်စွာ ချိတ်မိခြင်း (tight coupling):** child တွေက parent ရဲ့ အတွင်းပိုင်းပေါ် မှီခိုနေတယ်။

## Composition: အစိတ်အပိုင်းတွေနဲ့ တည်ဆောက်ခြင်း

တစ်ခုခု *ဖြစ်* တာအစား object တစ်ခုမှာ အလုပ်လုပ်ပေးတဲ့ အစိတ်အပိုင်းတွေ *ရှိ* ပါတယ်။

::: code-group
```python [Python]
class Engine:
    def __init__(self, horsepower):
        self.horsepower = horsepower

    def start(self):
        return f"Engine ({self.horsepower} hp) started"


class GPS:
    def route(self, destination):
        return f"Route to {destination} calculated"


class Car:
    def __init__(self, engine, gps=None):
        self.engine = engine           # Car HAS an engine
        self.gps = gps                 # and maybe a GPS

    def drive(self, destination):
        steps = [self.engine.start()]
        if self.gps:
            steps.append(self.gps.route(destination))
        return steps


car = Car(Engine(150), GPS())
print(car.drive("Mandalay"))

electric = Car(Engine(300))            # mix and match parts freely
```

```go [Go]
type Engine struct {
    Horsepower int
}

func (e Engine) Start() string {
    return fmt.Sprintf("Engine (%d hp) started", e.Horsepower)
}

type GPS struct{}

func (GPS) Route(dest string) string {
    return "Route to " + dest + " calculated"
}

type Car struct {
    Engine Engine
    GPS    *GPS   // optional part
}

func (c Car) Drive(dest string) []string {
    steps := []string{c.Engine.Start()}
    if c.GPS != nil {
        steps = append(steps, c.GPS.Route(dest))
    }
    return steps
}

func main() {
    car := Car{Engine: Engine{150}, GPS: &GPS{}}
    fmt.Println(car.Drive("Mandalay"))
}
```
:::

## Inheritance ထက် composition ကို ပိုရွေးပါ

ဒီဂန္ထဝင် လမ်းညွှန်ချက် (*Design Patterns* စာအုပ်ကနေ) ရဲ့ အဓိပ္ပာယ်က:

| ဒီလိုဆိုရင် inheritance သုံးပါ... | ဒီလိုဆိုရင် composition သုံးပါ... |
|---|---|
| တကယ်ဖြစ်ပြီး တည်ငြိမ်တဲ့ **is-a** ဆက်ဆံရေး ရှိတယ် | **has-a** ဒါမှမဟုတ် **uses-a** ဆက်ဆံရေး ဖြစ်တယ် |
| Child က parent လုပ်နိုင်တာ **အားလုံး** ကို တကယ်လုပ်နိုင်တယ် | Run နေချိန်မှာ အစိတ်အပိုင်းတွေကို **လဲချင်** တယ် |
| Hierarchy က တိမ်တယ် (အဆင့် ၁–၂ ဆင့်) | အပြုအမူတွေက နည်းအမျိုးမျိုးနဲ့ ပေါင်းစပ်တယ် |
| Framework က လိုအပ်တယ် (ဥပမာ Django model များ) | ကျန်တဲ့ အချိန်တိုင်းနီးပါး |

Go ကို ဒီဇိုင်းဆွဲသူတွေက composition ကို **တစ်ခုတည်းသော** ရွေးချယ်စရာ ဖြစ်အောင် လုပ်ခဲ့ပါတယ် — အဲဒါကြောင့် Go codebase တွေက ပြင်ရလွယ်နေဆဲ ဖြစ်ပါတယ်။

## လေ့ကျင့်ခန်းများ

1. `Employee` → `Manager` (Python inheritance) ကို ဆောက်ပါ။ `Manager` မှာ လက်အောက်ငယ်သား list ရှိပြီး `super()` ကိုသုံးကာ `describe()` ကို override လုပ်ပါ။
2. Composition ကိုသုံးပြီး game character တစ်ခုကို model လုပ်ပါ: `Character` မှာ `Weapon` နဲ့ `Armor` ရှိတယ်။ Run နေချိန်မှာ weapon ကို လဲပါ။
3. Bird/Penguin ပြဿနာကို composition နဲ့ ပြန်ဒီဇိုင်းဆွဲပါ: hierarchy အစား တိရစ္ဆာန်တစ်ကောင်ချင်းစီကို စွမ်းရည် list (`Flyer`, `Swimmer`, `Walker`) ပေးပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```python
class Employee:
    def __init__(self, name, salary):
        self.name = name
        self.salary = salary

    def describe(self):
        return f"{self.name} earns {self.salary:,}"


class Manager(Employee):
    def __init__(self, name, salary, reports=None):
        super().__init__(name, salary)
        self.reports = reports or []

    def describe(self):
        names = ", ".join(r.name for r in self.reports) or "nobody"
        return super().describe() + f" and manages {names}"


team = [Employee("Su", 900_000), Employee("Kyaw", 850_000)]
boss = Manager("Hla", 1_500_000, team)
print(boss.describe())   # Hla earns 1,500,000 and manages Su, Kyaw
assert "manages Su, Kyaw" in boss.describe()
```
:::

:::: details အဖြေ ၂
::: code-group
```python [Python]
class Weapon:
    def __init__(self, name, damage):
        self.name, self.damage = name, damage

class Armor:
    def __init__(self, name, defense):
        self.name, self.defense = name, defense

class Character:
    def __init__(self, name, weapon, armor):
        self.name, self.weapon, self.armor = name, weapon, armor

    def attack(self, other):
        return max(0, self.weapon.damage - other.armor.defense)

hero = Character("Hero", Weapon("Stick", 5), Armor("Cloth", 1))
orc = Character("Orc", Weapon("Club", 8), Armor("Leather", 3))
assert hero.attack(orc) == 2
hero.weapon = Weapon("Sword", 15)       # swap at runtime
assert hero.attack(orc) == 12
```

```go [Go]
type Weapon struct {
    Name   string
    Damage int
}

type Armor struct {
    Name    string
    Defense int
}

type Character struct {
    Name   string
    Weapon Weapon
    Armor  Armor
}

func (c *Character) Attack(other *Character) int {
    return max(0, c.Weapon.Damage-other.Armor.Defense)
}

// hero.Weapon = Weapon{"Sword", 15}   // swap at runtime
```
:::
::::

:::: details အဖြေ ၃
::: code-group
```python [Python]
class Flyer:
    def move(self): return "flies"

class Swimmer:
    def move(self): return "swims"

class Walker:
    def move(self): return "walks"

class Animal:
    def __init__(self, name, abilities):
        self.name = name
        self.abilities = abilities

    def moves(self):
        return [a.move() for a in self.abilities]

eagle = Animal("Eagle", [Flyer(), Walker()])
penguin = Animal("Penguin", [Swimmer(), Walker()])     # no fly() to inherit by mistake
flying_fish = Animal("Flying fish", [Swimmer(), Flyer()])
assert penguin.moves() == ["swims", "walks"]
```

```go [Go]
type Ability interface{ Move() string }

type Flyer struct{}
type Swimmer struct{}
type Walker struct{}

func (Flyer) Move() string   { return "flies" }
func (Swimmer) Move() string { return "swims" }
func (Walker) Move() string  { return "walks" }

type Animal struct {
    Name      string
    Abilities []Ability
}

var penguin = Animal{"Penguin", []Ability{Swimmer{}, Walker{}}}
```
:::
::::
