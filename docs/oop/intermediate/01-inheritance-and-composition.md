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
