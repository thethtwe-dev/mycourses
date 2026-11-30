# Struct များ

**Struct** က ဆက်စပ်နေတဲ့ value တွေကို type တစ်ခုတည်းထဲ စုစည်းပေးပါတယ်။ Go မှာ class မရှိပါဘူး — struct (နဲ့ နောက်အဆင့်မှာ သင်ရမယ့် method) တွေက အဲဒီနေရာကို ယူပါတယ်။

```go
type Student struct {
    Name  string
    Age   int
    Email string
}

func main() {
    s1 := Student{Name: "Aung", Age: 20, Email: "aung@example.com"}
    s2 := Student{Name: "Su"}          // missing fields get zero values

    fmt.Println(s1.Name)               // Aung
    s2.Age = 21
    fmt.Printf("%+v\n", s2)            // {Name:Su Age:21 Email:}
}
```

::: tip အကြံပြုချက်
Struct ဆောက်တဲ့အခါ field နာမည် (`Name: "Aung"`) ကို အမြဲ သုံးပါ။ နေရာအလိုက် ရေးတဲ့ပုံစံ `Student{"Aung", 20, "..."}` က တစ်ယောက်ယောက်က field အသစ် ထည့်လိုက်တာနဲ့ ပျက်သွားပါတယ်။
:::

## Struct တွေက value တွေပါ

Struct ကို assign လုပ်တာ ဒါမှမဟုတ် ပေးပို့တာက သူ့ကို **copy ကူး** ပါတယ်:

```go
a := Student{Name: "Aung"}
b := a
b.Name = "Kyaw"
fmt.Println(a.Name)   // Aung — a was not changed
```

Function တစ်ခုကို struct ကို ပြင်ခွင့်ပေးချင်ရင် **pointer** ကို ပေးပါ (နောက်သင်ခန်းစာ)။

## Constructor function များ

Go မှာ constructor မရှိပါဘူး။ ဓလေ့အရ `NewXxx` function တစ်ခု ရေးပါတယ်:

```go
type Account struct {
    Owner   string
    Balance float64
}

func NewAccount(owner string) *Account {
    return &Account{Owner: owner, Balance: 0}
}
```

## အထပ်ထပ် struct နဲ့ embedded struct

```go
type Address struct {
    City    string
    Country string
}

type Person struct {
    Name    string
    Address Address    // nested — access with p.Address.City
}

type Employee struct {
    Person             // embedded — fields are "promoted"
    Salary int
}

func main() {
    e := Employee{
        Person: Person{Name: "Hla", Address: Address{City: "Yangon"}},
        Salary: 1000,
    }
    fmt.Println(e.Name)              // promoted from Person
    fmt.Println(e.Address.City)
}
```

Embedding က Go မှာ type တွေကို **ပေါင်းစပ်** (compose) တဲ့ နည်းလမ်းပါ။ အဲဒါက inheritance ကို ဘယ်လို အစားထိုးလဲဆိုတာ OOP course မှာ တွေ့ရပါလိမ့်မယ်။

## Anonymous struct များ

Test case ဒါမှမဟုတ် JSON payload လို တစ်ခါသုံး data တွေအတွက်:

```go
point := struct {
    X, Y int
}{X: 1, Y: 2}
```

## Struct တွေကို နှိုင်းယှဉ်ခြင်း

Field အားလုံးက နှိုင်းယှဉ်လို့ရရင် struct တွေကို `==` နဲ့ နှိုင်းယှဉ်လို့ ရပါတယ်:

```go
type Point struct{ X, Y int }
fmt.Println(Point{1, 2} == Point{1, 2})   // true
```

နှိုင်းယှဉ်လို့ရတဲ့ struct တွေကို **map key** အဖြစ်လည်း သုံးလို့ ရပါတယ်:

```go
visited := map[Point]bool{}
visited[Point{0, 0}] = true
```

## Struct tag နဲ့ JSON

Tag တွေက `encoding/json` လို package တွေ သုံးတဲ့ metadata ပါ:

```go
import "encoding/json"

type User struct {
    ID       int    `json:"id"`
    Name     string `json:"name"`
    Password string `json:"-"`               // never included in JSON
    Bio      string `json:"bio,omitempty"`   // skipped if empty
}

func main() {
    u := User{ID: 1, Name: "Su", Password: "secret"}
    data, _ := json.Marshal(u)
    fmt.Println(string(data))   // {"id":1,"name":"Su"}

    var u2 User
    json.Unmarshal([]byte(`{"id":2,"name":"Kyaw"}`), &u2)
    fmt.Println(u2.Name)        // Kyaw
}
```

::: warning သတိပြုရန်
**Export လုပ်ထားတဲ့** (စာလုံးအကြီးနဲ့ စတဲ့) field တွေကိုပဲ JSON အဖြစ် ပြောင်းပါတယ်။ `name` (စာလုံးအသေး) လို့ နာမည်ပေးထားတဲ့ field ကို ဘာမှမပြောဘဲ လျစ်လျူရှုသွားပါတယ်။
:::

## လေ့ကျင့်ခန်းများ

1. `Book` struct (Title, Author, Year, Pages) တစ်ခုနဲ့ စာအုပ် ၃ အုပ်ပါတဲ့ slice တစ်ခု ဆောက်ပါ။ အဟောင်းဆုံး စာအုပ်ကို print ထုတ်ပါ။
2. `NewRectangle(w, h float64) Rectangle` နဲ့ `area(r Rectangle)`, `perimeter(r Rectangle)` function တွေကို ရေးပါ။
3. `Book` slice ကို JSON ပြောင်းပြီး `json.MarshalIndent` နဲ့ print ထုတ်ပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```go
package main

import "fmt"

type Book struct {
    Title  string
    Author string
    Year   int
    Pages  int
}

func main() {
    books := []Book{
        {Title: "The Go Programming Language", Author: "Donovan & Kernighan", Year: 2015, Pages: 380},
        {Title: "Clean Code", Author: "Robert C. Martin", Year: 2008, Pages: 464},
        {Title: "The Pragmatic Programmer", Author: "Hunt & Thomas", Year: 1999, Pages: 352},
    }

    oldest := books[0]
    for _, b := range books[1:] {
        if b.Year < oldest.Year {
            oldest = b
        }
    }
    fmt.Printf("Oldest: %s (%d)\n", oldest.Title, oldest.Year)
}
```
:::

::: details အဖြေ ၂
```go
type Rectangle struct {
    Width, Height float64
}

func NewRectangle(w, h float64) Rectangle {
    return Rectangle{Width: w, Height: h}
}

func area(r Rectangle) float64      { return r.Width * r.Height }
func perimeter(r Rectangle) float64 { return 2 * (r.Width + r.Height) }
```
:::

::: details အဖြေ ၃
```go
package main

import (
    "encoding/json"
    "fmt"
)

type Book struct {
    Title  string `json:"title"`
    Author string `json:"author"`
    Year   int    `json:"year"`
}

func main() {
    books := []Book{
        {"Clean Code", "Robert C. Martin", 2008},
        {"The Pragmatic Programmer", "Hunt & Thomas", 1999},
    }
    data, err := json.MarshalIndent(books, "", "  ")
    if err != nil {
        fmt.Println(err)
        return
    }
    fmt.Println(string(data))
}
```
:::
