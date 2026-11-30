# Structs

A **struct** groups related values together into one type. Go has no classes — structs (plus methods, next level) fill that role.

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

::: tip
Always use field names (`Name: "Aung"`) when creating structs. Positional style `Student{"Aung", 20, "..."}` breaks when someone adds a field.
:::

## Structs are values

Assigning or passing a struct **copies** it:

```go
a := Student{Name: "Aung"}
b := a
b.Name = "Kyaw"
fmt.Println(a.Name)   // Aung — a was not changed
```

To let a function modify a struct, pass a **pointer** (next lesson).

## Constructor functions

Go has no constructors. By convention, write a `NewXxx` function:

```go
type Account struct {
    Owner   string
    Balance float64
}

func NewAccount(owner string) *Account {
    return &Account{Owner: owner, Balance: 0}
}
```

## Nested and embedded structs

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

Embedding is Go's way of **composing** types. You'll see how it replaces inheritance in the OOP course.

## Anonymous structs

For one-off data, like test cases or JSON payloads:

```go
point := struct {
    X, Y int
}{X: 1, Y: 2}
```

## Comparing structs

Structs can be compared with `==` if all their fields are comparable:

```go
type Point struct{ X, Y int }
fmt.Println(Point{1, 2} == Point{1, 2})   // true
```

Comparable structs can also be used as **map keys**:

```go
visited := map[Point]bool{}
visited[Point{0, 0}] = true
```

## Struct tags and JSON

Tags are metadata used by packages like `encoding/json`:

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

::: warning
Only **exported** (capitalised) fields are encoded to JSON. A field named `name` (lowercase) is silently ignored.
:::

## Exercises

1. Create a `Book` struct (Title, Author, Year, Pages) and a slice of 3 books. Print the oldest one.
2. Write `NewRectangle(w, h float64) Rectangle` and functions `area(r Rectangle)` and `perimeter(r Rectangle)`.
3. Convert a slice of `Book` to JSON and print it with `json.MarshalIndent`.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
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

::: details Solution 2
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

::: details Solution 3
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
