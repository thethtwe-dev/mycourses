# Inheritance & Composition

There are two main ways to reuse code between types: **inheritance** ("is-a") and **composition** ("has-a").

## Inheritance (Python)

A **child class** inherits the attributes and methods of a **parent class**, and can add or change behaviour.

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

`super()` calls the parent's version of a method — useful to **extend** behaviour instead of replacing it:

```python
class LoudDog(Dog):
    def speak(self):
        return super().speak().upper() + "!!!"

print(LoudDog("Max").speak())   # MAX SAYS WOOF!!!
```

## Go has no inheritance — it uses embedding

Go **embeds** one struct in another. The embedded type's fields and methods are **promoted**, so they can be used directly.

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

It **looks** like inheritance, but there's an important difference: a `Dog` is **not** an `Animal`. You can't pass a `Dog` to a function that expects an `Animal`:

```go
func feed(a Animal) {}
// feed(d)          // ❌ compile error
feed(d.Animal)      // ✅ pass the embedded part explicitly
```

For "can be used as" relationships, Go uses **interfaces** (next lesson).

## The problem with deep inheritance

Inheritance hierarchies look neat at first:

```
Animal
├── Bird        (can fly)
│   ├── Eagle
│   └── Penguin   ← 🤔 can't fly!
└── Fish        (can swim)
    └── FlyingFish  ← 🤔 can fly, but it's under Fish
```

Real-world things rarely fit one tree. Problems with deep hierarchies:

- **Fragile base class:** changing the parent can break every child.
- **Forced inheritance:** `Penguin` inherits `fly()` that it shouldn't have.
- **Tight coupling:** children depend on parent internals.

## Composition: build from parts

Instead of *being* something, an object *has* parts that do the work.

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

## Favour composition over inheritance

This classic guideline (from the *Design Patterns* book) means:

| Use inheritance when... | Use composition when... |
|---|---|
| There's a true, stable **is-a** relationship | It's a **has-a** or **uses-a** relationship |
| The child really can do **everything** the parent does | You want to **swap** parts at runtime |
| The hierarchy is shallow (1–2 levels) | Behaviours combine in many ways |
| A framework requires it (e.g. Django models) | Almost every other time |

Go's designers made composition the **only** option — and Go codebases stay easy to change because of it.

## Exercises

1. Create `Employee` → `Manager` (Python inheritance). `Manager` has a list of reports and overrides `describe()` using `super()`.
2. Model a game character using composition: a `Character` has a `Weapon` and an `Armor`. Swap the weapon at runtime.
3. Redesign the Bird/Penguin problem using composition: give each animal a list of abilities (`Flyer`, `Swimmer`, `Walker`) instead of a hierarchy.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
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

:::: details Solution 2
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

:::: details Solution 3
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
