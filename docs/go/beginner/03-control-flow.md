# Control Flow

## if / else

```go
score := 72

if score >= 80 {
    fmt.Println("Grade A")
} else if score >= 60 {
    fmt.Println("Grade B")
} else {
    fmt.Println("Keep practising")
}
```

- No parentheses around the condition.
- Braces `{}` are **required**, even for one line.
- `else` must be on the same line as the closing `}`.

### if with a short statement

You can run a statement before the condition. The variable only exists inside the `if`/`else`:

```go
if n, err := strconv.Atoi("42"); err == nil {
    fmt.Println("number:", n)
} else {
    fmt.Println("error:", err)
}
// n and err don't exist here
```

You will see this pattern everywhere in Go code.

## for — Go's only loop

Go has **one** loop keyword: `for`. It covers every kind of loop.

```go
// classic three-part loop
for i := 0; i < 5; i++ {
    fmt.Println(i)
}

// "while" loop
n := 3
for n > 0 {
    fmt.Println(n)
    n--
}

// infinite loop
for {
    fmt.Println("forever... until break")
    break
}

// range over an integer (Go 1.22+)
for i := range 3 {
    fmt.Println(i)   // 0 1 2
}
```

### range over collections

```go
fruits := []string{"apple", "banana", "mango"}

for i, fruit := range fruits {
    fmt.Println(i, fruit)
}

for _, fruit := range fruits {   // ignore the index
    fmt.Println(fruit)
}
```

### break and continue

```go
for i := 1; i <= 10; i++ {
    if i%2 == 0 {
        continue   // skip even numbers
    }
    if i > 7 {
        break      // stop the loop
    }
    fmt.Println(i) // 1 3 5 7
}
```

Use a **label** to break out of nested loops:

```go
outer:
    for i := 0; i < 3; i++ {
        for j := 0; j < 3; j++ {
            if i*j == 2 {
                break outer
            }
            fmt.Println(i, j)
        }
    }
```

## switch

```go
day := "sat"

switch day {
case "sat", "sun":
    fmt.Println("Weekend")
case "mon":
    fmt.Println("Back to work")
default:
    fmt.Println("Weekday")
}
```

Unlike C or Java, Go's `switch` **does not fall through** — no `break` needed.

### switch without a value

A clean replacement for long `if/else if` chains:

```go
temp := 31

switch {
case temp >= 35:
    fmt.Println("Very hot")
case temp >= 25:
    fmt.Println("Warm")
default:
    fmt.Println("Cool")
}
```

## Exercises

1. Print the numbers 1 to 100 using **FizzBuzz** rules (Fizz for multiples of 3, Buzz for 5, FizzBuzz for both).
2. Print a multiplication table from 1×1 to 9×9.
3. Write a number-guessing game using `math/rand` (`rand.IntN(100) + 1` from `math/rand/v2`) and `fmt.Scan(&guess)` to read input.
4. Use a `switch` with no value to classify a BMI number into Underweight, Normal, Overweight, or Obese.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
```go
package main

import "fmt"

func main() {
    for i := 1; i <= 100; i++ {
        switch {
        case i%15 == 0:
            fmt.Println("FizzBuzz")
        case i%3 == 0:
            fmt.Println("Fizz")
        case i%5 == 0:
            fmt.Println("Buzz")
        default:
            fmt.Println(i)
        }
    }
}
```
:::

::: details Solution 2
```go
package main

import "fmt"

func main() {
    for i := 1; i <= 9; i++ {
        for j := 1; j <= 9; j++ {
            fmt.Printf("%3d", i*j)
        }
        fmt.Println()
    }
}
```
:::

::: details Solution 3
```go
package main

import (
    "fmt"
    "math/rand/v2"
)

func main() {
    secret := rand.IntN(100) + 1
    tries := 0
    for {
        var guess int
        fmt.Print("Guess (1-100): ")
        if _, err := fmt.Scan(&guess); err != nil {
            fmt.Println("Please enter a number")
            continue
        }
        tries++
        if guess < secret {
            fmt.Println("Too low")
        } else if guess > secret {
            fmt.Println("Too high")
        } else {
            fmt.Printf("Correct! %d tries.\n", tries)
            return
        }
    }
}
```
:::

::: details Solution 4
```go
package main

import "fmt"

func classifyBMI(bmi float64) string {
    switch {
    case bmi < 18.5:
        return "Underweight"
    case bmi < 25:
        return "Normal"
    case bmi < 30:
        return "Overweight"
    default:
        return "Obese"
    }
}

func main() {
    weight, height := 68.0, 1.72 // kg, m
    bmi := weight / (height * height)
    fmt.Printf("BMI %.1f → %s\n", bmi, classifyBMI(bmi)) // BMI 23.0 → Normal
}
```
:::
