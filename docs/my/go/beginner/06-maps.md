# Map များ

Map က **key → value** အတွဲတွေကို သိမ်းပြီး key နဲ့ မြန်မြန် ရှာလို့ရပါတယ်။

```go
ages := map[string]int{
    "Aung": 30,
    "Su":   25,
}

ages["Hla"] = 22          // add
ages["Su"] = 26           // update
delete(ages, "Aung")      // remove
fmt.Println(ages["Su"])   // 26
fmt.Println(len(ages))    // 2
```

## Key ရှိမရှိ စစ်ခြင်း

မရှိတဲ့ key ကို ဖတ်ရင် **zero value** ကို ပြန်ပေးပါတယ် — fail မဖြစ်ပါဘူး:

```go
fmt.Println(ages["Nobody"])   // 0
```

ဒါဆို "မရှိဘူး" နဲ့ "value က 0 ဖြစ်နေတယ်" ကို ဘယ်လို ခွဲခြားမလဲ? **comma ok** idiom ကို သုံးပါ:

```go
age, ok := ages["Nobody"]
if !ok {
    fmt.Println("not found")
}

if age, ok := ages["Su"]; ok {
    fmt.Println("Su is", age)
}
```

## Map ဆောက်ခြင်း

```go
m1 := map[string]int{}         // empty, ready to use
m2 := make(map[string]int)     // same
m3 := make(map[string]int, 100) // with a size hint

var m4 map[string]int          // nil map
// m4["x"] = 1                 // ❌ panic: assignment to entry in nil map
```

::: danger nil map များ
nil map ကနေ **ဖတ်** လို့တော့ ရပါတယ်၊ ဒါပေမဲ့ ရေးရင် program crash ဖြစ်ပါတယ်။ Map တွေကို `make` ဒါမှမဟုတ် literal နဲ့ အမြဲ ဆောက်ပါ။
:::

## Loop ပတ်ခြင်း

```go
prices := map[string]int{"apple": 500, "mango": 1200, "lime": 100}

for fruit, price := range prices {
    fmt.Println(fruit, price)
}
```

::: warning အစဉ်က ကျပန်းပါ
Map ကို loop ပတ်တဲ့ အစဉ်က ရည်ရွယ်ချက်ရှိရှိ **ကျပန်း** ဖြစ်ပါတယ်။ တည်ငြိမ်တဲ့ အစဉ် လိုချင်ရင် key တွေကို အရင် စီပါ:

```go
keys := slices.Sorted(maps.Keys(prices))   // Go 1.23+
for _, k := range keys {
    fmt.Println(k, prices[k])
}
```
:::

## စကားလုံး ရေတွက်ခြင်း

Map ရဲ့ ဂန္ထဝင် အသုံးပြုပုံ:

```go
text := "go is fun and go is fast"
counts := map[string]int{}
for _, word := range strings.Fields(text) {
    counts[word]++    // missing keys start at 0
}
fmt.Println(counts)   // map[and:1 fast:1 fun:1 go:2 is:2]
```

## Slice ပါတဲ့ map နဲ့ map ထဲက map

```go
// group students by class
classes := map[string][]string{}
classes["A"] = append(classes["A"], "Aung")
classes["A"] = append(classes["A"], "Su")
classes["B"] = append(classes["B"], "Hla")

// nested map — inner maps must be created first
scores := map[string]map[string]int{}
scores["Aung"] = map[string]int{}
scores["Aung"]["math"] = 90
```

## Map နဲ့ set လုပ်ခြင်း

Go မှာ built-in set type မရှိပါဘူး။ Value နေရာမှာ empty struct ထားတဲ့ map ကို သုံးပါ:

```go
seen := map[string]struct{}{}
seen["go"] = struct{}{}
seen["python"] = struct{}{}

if _, ok := seen["go"]; ok {
    fmt.Println("already seen")
}
```

`struct{}` က memory 0 byte ယူပါတယ်။ တချို့လူတွေက ဖတ်ရပိုလွယ်တဲ့ `map[string]bool` ကို အစားသုံးကြပါတယ်။

## Map တွေက reference ပါ

Map ကို function ဆီ ပေးလိုက်ရင် copy **မကူးပါဘူး** — ပြင်လိုက်တာတွေကို ခေါ်တဲ့သူဘက်ကလည်း မြင်ရပါတယ်:

```go
func addBonus(scores map[string]int) {
    for name := range scores {
        scores[name] += 5
    }
}
```

## လေ့ကျင့်ခန်းများ

1. စကားလုံးတစ်လုံးထဲမှာ စာလုံးတစ်လုံးချင်း ဘယ်နှခါ ပါလဲ ရေတွက်ပါ။
2. စကားလုံး slice တစ်ခု ပေးထားရင် ရှေ့ဆုံးစာလုံးအလိုက် `map[byte][]string` ထဲ အုပ်စုဖွဲ့ပါ။
3. String တစ်ခုထဲမှာ ထပ်မနေတဲ့ ပထမဆုံး character ကို ရှာပါ၊ ဥပမာ `"swiss"` → `'w'`။
4. `invert(m map[string]int) map[int]string` ကို ရေးပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
```go
package main

import "fmt"

func main() {
    counts := map[rune]int{}
    for _, ch := range "mississippi" {
        counts[ch]++
    }
    for ch, n := range counts {
        fmt.Printf("%c: %d\n", ch, n)
    }
}
```
:::

::: details အဖြေ ၂
```go
func groupByFirstLetter(words []string) map[byte][]string {
    groups := map[byte][]string{}
    for _, w := range words {
        if w == "" {
            continue
        }
        groups[w[0]] = append(groups[w[0]], w)
    }
    return groups
}
```
:::

::: details အဖြေ ၃
```go
func firstUnique(s string) (rune, bool) {
    counts := map[rune]int{}
    for _, ch := range s {
        counts[ch]++
    }
    for _, ch := range s { // second pass keeps the original order
        if counts[ch] == 1 {
            return ch, true
        }
    }
    return 0, false
}

// firstUnique("swiss") → 'w', true
```
:::

::: details အဖြေ ၄
```go
func invert(m map[string]int) map[int]string {
    out := make(map[int]string, len(m))
    for k, v := range m {
        out[v] = k // if two keys share a value, only one survives
    }
    return out
}
```
:::
