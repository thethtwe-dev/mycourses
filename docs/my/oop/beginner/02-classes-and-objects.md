# Class နဲ့ Object များ

## Type သတ်မှတ်ပြီး object ဆောက်ခြင်း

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

## `self` နဲ့ receiver

`aung.add_score(80)` လို့ ခေါ်လိုက်ရင် method က **ဘယ်** ကျောင်းသားကို update လုပ်ရမလဲ သိဖို့ လိုပါတယ်။

- **Python** မှာ object ကို ပထမ parameter အဖြစ် ပေးပို့ပြီး ဓလေ့အရ `self` လို့ နာမည်ပေးပါတယ်။
- **Go** မှာ object က method နာမည်ရှေ့မှာ ရေးထားတဲ့ **receiver** `(s *Student)` ပါ။

နှစ်ခုလုံးက "ဒီ method ကို ခေါ်လိုက်တဲ့ object" လို့ ဆိုလိုပါတယ်။

## Constructor များ

| | Python | Go |
|---|---|---|
| Constructor | `__init__` က အလိုအလျောက် run တယ် | ရိုးရိုး function၊ ဓလေ့အရ `NewXxx` |
| ခေါ်ပုံ | `Student("Aung", 10)` | `NewStudent("Aung", 10)` |
| Default များ | Parameter default `grade=1` | Zero value များ၊ ဒါမှမဟုတ် `NewXxx` ထဲမှာ သတ်မှတ် |

## Class အဆင့် data

တခါတလေ data က object တစ်ခုချင်းစီနဲ့ မဟုတ်ဘဲ **type** နဲ့ သက်ဆိုင်ပါတယ်။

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

## Class method နဲ့ static method များ (Python)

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

Go မှာတော့ နှစ်ခုလုံးက package ထဲက ရိုးရိုး function တွေပါပဲ: `FromFahrenheit(f float64) Temperature` နဲ့ `IsFreezing(c float64) bool`။

## Object တွေက reference (Python) / value (Go)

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

ဒါကြောင့် object ကို ပြင်တဲ့ Go method တွေက **pointer receiver** `(s *Student)` ကို သုံးပါတယ်။

## Object တွေကို လှလှပပ print ထုတ်ခြင်း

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

## လေ့ကျင့်ခန်းများ

1. `title`, `author`, `pages` နဲ့ `current_page` ပါတဲ့ `Book` type တစ်ခု ဆောက်ပါ။ နောက်ဆုံးစာမျက်နှာကို ဘယ်တော့မှ မကျော်တဲ့ `read(pages)` နဲ့ ရာခိုင်နှုန်း ပြန်ပေးတဲ့ `progress()` ကို ထည့်ပါ။
2. `Product` type တစ်ခုနဲ့ `{"name": "Tea", "price": 1500}` လို dict/map ကနေ product ဆောက်ပေးတဲ့ အခြား constructor တစ်ခု ရေးပါ။
3. `Product` object ဘယ်နှခု ဆောက်ပြီးပြီလဲ ရေတွက်ထားပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

:::: details အဖြေ ၁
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

:::: details အဖြေ ၂ နဲ့ ၃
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
