# Classes & Objects

## Defining a type and creating objects

::: code-group
```python [Python]
class Student:
    def __init__(self, name, grade):
        self.name = name        # attributes
        self.grade = grade
        self.scores = []

    def add_score(self, score):  # method
        self.scores.append(score)

    def average(self):
        if not self.scores:
            return 0
        return sum(self.scores) / len(self.scores)


aung = Student("Aung", 10)     # create objects
su = Student("Su", 11)

aung.add_score(80)
aung.add_score(90)
print(aung.name, aung.average())   # Aung 85.0
print(su.average())                # 0
```

```go [Go]
type Student struct {
    Name   string
    Grade  int
    Scores []float64
}

// "constructor" — a plain function by convention
func NewStudent(name string, grade int) *Student {
    return &Student{Name: name, Grade: grade}
}

func (s *Student) AddScore(score float64) {
    s.Scores = append(s.Scores, score)
}

func (s *Student) Average() float64 {
    if len(s.Scores) == 0 {
        return 0
    }
    total := 0.0
    for _, sc := range s.Scores {
        total += sc
    }
    return total / float64(len(s.Scores))
}

func main() {
    aung := NewStudent("Aung", 10)
    su := NewStudent("Su", 11)

    aung.AddScore(80)
    aung.AddScore(90)
    fmt.Println(aung.Name, aung.Average())   // Aung 85
    fmt.Println(su.Average())                // 0
}
```
:::

## `self` and the receiver

When you call `aung.add_score(80)`, the method needs to know **which** student to update.

- In **Python**, the object is passed as the first parameter, named `self` by convention.
- In **Go**, the object is the **receiver** `(s *Student)` written before the method name.

Both mean "the object this method was called on".

## Constructors

| | Python | Go |
|---|---|---|
| Constructor | `__init__` runs automatically | A normal function, conventionally `NewXxx` |
| Called by | `Student("Aung", 10)` | `NewStudent("Aung", 10)` |
| Defaults | Parameter defaults `grade=1` | Zero values, or set in `NewXxx` |

## Class-level data

Sometimes data belongs to the **type**, not each object.

::: code-group
```python [Python]
class Student:
    school = "Yangon High School"   # class attribute — shared
    count = 0

    def __init__(self, name):
        self.name = name             # instance attribute — per object
        Student.count += 1

a = Student("Aung")
b = Student("Su")
print(a.school, b.school)   # same for both
print(Student.count)        # 2
```

```go [Go]
// Go uses package-level variables and constants instead
const School = "Yangon High School"

var studentCount int

func NewStudent(name string) *Student {
    studentCount++
    return &Student{Name: name}
}
```
:::

## Class methods and static methods (Python)

```python
class Temperature:
    def __init__(self, celsius):
        self.celsius = celsius

    @classmethod
    def from_fahrenheit(cls, f):           # alternative constructor
        return cls((f - 32) * 5 / 9)

    @staticmethod
    def is_freezing(celsius):              # utility, needs no object
        return celsius <= 0

t = Temperature.from_fahrenheit(212)
print(t.celsius)                          # 100.0
print(Temperature.is_freezing(-5))        # True
```

In Go, both are just ordinary functions in the package: `FromFahrenheit(f float64) Temperature` and `IsFreezing(c float64) bool`.

## Objects are references (Python) / values (Go)

::: code-group
```python [Python]
a = Student("Aung")
b = a            # same object, two names
b.name = "Kyaw"
print(a.name)    # Kyaw
```

```go [Go]
a := Student{Name: "Aung"}
b := a           // a COPY of the struct
b.Name = "Kyaw"
fmt.Println(a.Name)   // Aung

p := &a          // pointer: shares the same struct
p.Name = "Kyaw"
fmt.Println(a.Name)   // Kyaw
```
:::

This is why Go methods that change an object use a **pointer receiver** `(s *Student)`.

## Printing objects nicely

::: code-group
```python [Python]
class Student:
    def __init__(self, name, grade):
        self.name = name
        self.grade = grade

    def __repr__(self):
        return f"Student(name={self.name!r}, grade={self.grade})"

print(Student("Su", 11))   # Student(name='Su', grade=11)
```

```go [Go]
func (s Student) String() string {
    return fmt.Sprintf("Student(%s, grade %d)", s.Name, s.Grade)
}

fmt.Println(Student{Name: "Su", Grade: 11})   // Student(Su, grade 11)
```
:::

## Exercises

1. Create a `Book` type with `title`, `author`, `pages` and a `current_page`. Add `read(pages)` that never goes past the last page, and `progress()` that returns a percentage.
2. Create a `Product` type and an alternative constructor that builds a product from a dict/map like `{"name": "Tea", "price": 1500}`.
3. Keep count of how many `Product` objects have been created.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

:::: details Solution 1
::: code-group
```python [Python]
class Book:
    def __init__(self, title, author, pages):
        self.title = title
        self.author = author
        self.pages = pages
        self.current_page = 0

    def read(self, pages):
        self.current_page = min(self.pages, self.current_page + pages)

    def progress(self):
        return round(self.current_page / self.pages * 100, 1)

b = Book("Clean Code", "Robert C. Martin", 400)
b.read(100)
assert b.progress() == 25.0
b.read(1000)                 # can't go past the last page
assert b.current_page == 400 and b.progress() == 100.0
```

```go [Go]
type Book struct {
    Title, Author string
    Pages         int
    CurrentPage   int
}

func (b *Book) Read(pages int) {
    b.CurrentPage = min(b.Pages, b.CurrentPage+pages)
}

func (b *Book) Progress() float64 {
    return float64(b.CurrentPage) / float64(b.Pages) * 100
}
```
:::
::::

:::: details Solutions 2 & 3
::: code-group
```python [Python]
class Product:
    count = 0                         # class attribute shared by all products

    def __init__(self, name, price):
        self.name = name
        self.price = price
        Product.count += 1

    @classmethod
    def from_dict(cls, data):
        return cls(data["name"], data["price"])

tea = Product.from_dict({"name": "Tea", "price": 1500})
coffee = Product("Coffee", 3000)
assert tea.name == "Tea" and Product.count == 2
```

```go [Go]
type Product struct {
    Name  string
    Price float64
}

var productCount int

func NewProduct(name string, price float64) *Product {
    productCount++
    return &Product{Name: name, Price: price}
}

func ProductFromMap(m map[string]any) (*Product, error) {
    name, ok1 := m["name"].(string)
    price, ok2 := m["price"].(float64)
    if !ok1 || !ok2 {
        return nil, errors.New("map needs a string name and a float64 price")
    }
    return NewProduct(name, price), nil
}
```
:::
::::
