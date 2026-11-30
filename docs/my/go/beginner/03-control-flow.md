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

- Condition ပတ်လည်မှာ ကွင်း မလိုပါဘူး။
- စာကြောင်းတစ်ကြောင်းတည်း ဖြစ်နေရင်တောင် ကွင်းအကောက် `{}` က **မဖြစ်မနေ** လိုပါတယ်။
- `else` ကို ပိတ်တဲ့ `}` နဲ့ စာကြောင်းတစ်ကြောင်းတည်းမှာ ရေးရပါမယ်။

### Short statement ပါတဲ့ if

Condition မစစ်ခင် statement တစ်ခုကို run လို့ရပါတယ်။ အဲဒီ variable က `if`/`else` ထဲမှာပဲ ရှိပါတယ်:

```go
if n, err := strconv.Atoi("42"); err == nil {
    fmt.Println("number:", n)
} else {
    fmt.Println("error:", err)
}
// n and err don't exist here
```

ဒီ pattern ကို Go code တိုင်းမှာ တွေ့ရပါလိမ့်မယ်။

## for — Go ရဲ့ တစ်ခုတည်းသော loop

Go မှာ loop keyword **တစ်ခုတည်း** ရှိပါတယ်: `for`။ Loop အမျိုးအစားတိုင်းကို သူက လွှမ်းခြုံပါတယ်။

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

### Collection တွေကို range နဲ့ ပတ်ခြင်း

```go
fruits := []string{"apple", "banana", "mango"}

for i, fruit := range fruits {
    fmt.Println(i, fruit)
}

for _, fruit := range fruits {   // ignore the index
    fmt.Println(fruit)
}
```

### break နဲ့ continue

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

Loop ထပ်တွေထဲကနေ ထွက်ဖို့ **label** ကို သုံးပါ:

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

C ဒါမှမဟုတ် Java နဲ့ မတူဘဲ Go ရဲ့ `switch` က နောက် case ကို **ဆက်မကျသွားပါဘူး** (no fall through) — `break` မလိုပါဘူး။

### Value မပါတဲ့ switch

ရှည်လျားတဲ့ `if/else if` တန်းတွေအတွက် သန့်ရှင်းတဲ့ အစားထိုးနည်း:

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

## လေ့ကျင့်ခန်းများ

1. **FizzBuzz** စည်းမျဉ်းအတိုင်း 1 ကနေ 100 အထိ print ထုတ်ပါ (3 ရဲ့ ဆတိုးကိန်းဆို Fizz၊ 5 ဆို Buzz၊ နှစ်ခုလုံးဆို FizzBuzz)။
2. 1×1 ကနေ 9×9 အထိ အမြှောက်ဇယား print ထုတ်ပါ။
3. `math/rand` (`math/rand/v2` က `rand.IntN(100) + 1`) နဲ့ input ဖတ်ဖို့ `fmt.Scan(&guess)` ကိုသုံးပြီး ဂဏန်းခန့်မှန်းတဲ့ game တစ်ခု ရေးပါ။
4. Value မပါတဲ့ `switch` ကိုသုံးပြီး BMI ကိန်းကို Underweight, Normal, Overweight ဒါမှမဟုတ် Obese အဖြစ် ခွဲခြားပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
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

::: details အဖြေ ၂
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

::: details အဖြေ ၃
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

::: details အဖြေ ၄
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
