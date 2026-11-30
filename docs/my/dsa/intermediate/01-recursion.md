# Recursion

**Recursive** function တစ်ခုက ပြဿနာတစ်ခုကို အဲဒီပြဿနာရဲ့ ပိုသေးတဲ့ version ပေါ်မှာ **ကိုယ့်ကိုယ်ကို** ပြန်ခေါ်ပြီး ဖြေရှင်းပါတယ်။

Recursive function တိုင်းမှာ အပိုင်း နှစ်ခု လိုပါတယ်:

1. **Base case** — တိုက်ရိုက် ဖြေလို့ရတဲ့ အသေးဆုံး input (recursion ကို ရပ်ပေးပါတယ်)။
2. **Recursive case** — ပြဿနာကို ခွဲပြီး ပိုသေးတဲ့ အပိုင်းပေါ်မှာ ကိုယ့်ကိုယ်ကို ပြန်ခေါ်ပါ။

## Factorial

`5! = 5 × 4 × 3 × 2 × 1` ဖြစ်ပြီး `5! = 5 × 4!` ဆိုတာ သတိပြုပါ။

::: code-group
```python [Python]
def factorial(n):
    if n <= 1:              # base case
        return 1
    return n * factorial(n - 1)   # recursive case

print(factorial(5))   # 120
```

```go [Go]
func factorial(n int) int {
    if n <= 1 { // base case
        return 1
    }
    return n * factorial(n-1) // recursive case
}
```
:::

## Call stack

Call တစ်ခုချင်းစီက သူ့အောက်က call ပြီးတာကို စောင့်ပါတယ်:

```
factorial(4)
└─ 4 * factorial(3)
       └─ 3 * factorial(2)
              └─ 2 * factorial(1)
                     └─ 1            ← base case, start returning
              └─ 2 * 1 = 2
       └─ 3 * 2 = 6
└─ 4 * 6 = 24
```

စောင့်နေတဲ့ call တိုင်းက **call stack** ပေါ်မှာ memory သုံးပါတယ်။ Base case မရှိရင် (ဒါမှမဟုတ် recursion အရမ်းနက်ရင်) memory ကုန်သွားပါတယ်:

- Python: `RecursionError: maximum recursion depth exceeded` (default ကန့်သတ်ချက် ~1000)
- Go: goroutine stack တွေက လိုသလို ကြီးထွားပေမဲ့ အဆုံးမရှိတဲ့ recursion က နောက်ဆုံးမှာ `stack overflow` နဲ့ crash ဖြစ်ပါတယ်

## Recursive ပုံစံ တွေးခြင်း

Call တိုင်းကို ခေါင်းထဲမှာ လိုက်မကြည့်ပါနဲ့။ အဲဒီအစား:

1. Function က ပိုသေးတဲ့ input တွေအတွက် အလုပ်လုပ်တယ်လို့ **ယုံကြည်** ပါ။
2. "ပိုသေးတဲ့ ပြဿနာရဲ့ အဖြေ ရှိရင် ဒီပြဿနာရဲ့ အဖြေကို ဘယ်လို တည်ဆောက်မလဲ?" လို့ မေးပါ။

### List ရဲ့ ပေါင်းလဒ်

```
sum([3, 1, 4]) = 3 + sum([1, 4])
```

::: code-group
```python [Python]
def total(nums):
    if not nums:
        return 0
    return nums[0] + total(nums[1:])
```

```go [Go]
func total(nums []int) int {
    if len(nums) == 0 {
        return 0
    }
    return nums[0] + total(nums[1:])
}
```
:::

### String ကို ပြောင်းပြန်လှန်ခြင်း

```
reverse("abc") = reverse("bc") + "a"
```

```python
def reverse(s):
    if len(s) <= 1:
        return s
    return reverse(s[1:]) + s[0]
```

### O(log n) နဲ့ power တွက်ခြင်း

`xⁿ = (x^(n/2))²` — တစ်ခါတိုင်း ပြဿနာကို ထက်ဝက် ခွဲပါ:

::: code-group
```python [Python]
def power(x, n):
    if n == 0:
        return 1
    half = power(x, n // 2)
    if n % 2 == 0:
        return half * half
    return half * half * x

print(power(2, 30))   # 1073741824 — only ~5 levels of recursion
```

```go [Go]
func power(x float64, n int) float64 {
    if n == 0 {
        return 1
    }
    half := power(x, n/2)
    if n%2 == 0 {
        return half * half
    }
    return half * half * x
}
```
:::

## Fibonacci နဲ့ အလုပ်ထပ်လုပ်ရခြင်းရဲ့ အန္တရာယ်

```
fib(n) = fib(n-1) + fib(n-2),   fib(0) = 0, fib(1) = 1
```

ရိုးရိုး version က **O(2ⁿ)** ပါ — value တူတွေကို ထပ်ခါထပ်ခါ ပြန်တွက်နေပါတယ်:

```
                 fib(5)
            ╱              ╲
       fib(4)              fib(3)
      ╱      ╲            ╱     ╲
  fib(3)    fib(2)    fib(2)   fib(1)
  ╱    ╲    ...        ...
fib(2) fib(1)                       ← fib(3) computed twice, fib(2) three times...
```

**Memoization** က အဖြေတစ်ခုချင်းကို ပထမဆုံးအကြိမ်မှာ သိမ်းထားပြီး O(n) ဖြစ်အောင် လုပ်ပေးပါတယ်:

::: code-group
```python [Python]
from functools import cache

@cache
def fib(n):
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)

print(fib(90))   # 2880067194370816120 — instant
```

```go [Go]
func fib(n int, memo map[int]int) int {
    if n < 2 {
        return n
    }
    if v, ok := memo[n]; ok {
        return v
    }
    memo[n] = fib(n-1, memo) + fib(n-2, memo)
    return memo[n]
}

// fib(90, map[int]int{})
```
:::

ဒီအယူအဆ — recursion + အဖြေတွေကို မှတ်ထားခြင်း — က **dynamic programming** (အဆင့်မြင့်) ရဲ့ နှလုံးသားပါ။

## အထပ်ထပ် structure တွေပေါ်မှာ recursion

Data က မသိတဲ့ အနက်အထိ **အထပ်ထပ်** ဖြစ်နေတဲ့အခါ recursion က ထွန်းလင်းပါတယ်:

::: code-group
```python [Python]
def flatten(items):
    result = []
    for item in items:
        if isinstance(item, list):
            result.extend(flatten(item))   # recurse into sublists
        else:
            result.append(item)
    return result

print(flatten([1, [2, [3, [4]], 5]]))   # [1, 2, 3, 4, 5]
```

```go [Go]
// walk a folder tree recursively
func countFiles(dir string) (int, error) {
    entries, err := os.ReadDir(dir)
    if err != nil {
        return 0, err
    }
    count := 0
    for _, e := range entries {
        if e.IsDir() {
            n, err := countFiles(filepath.Join(dir, e.Name()))
            if err != nil {
                return 0, err
            }
            count += n
        } else {
            count++
        }
    }
    return count, nil
}
```
:::

Tree၊ file system၊ JSON၊ HTML နဲ့ graph တွေ အားလုံးက သဘာဝအရ recursive ဖြစ်ပါတယ် — နောက်ပိုင်း သင်ခန်းစာတိုင်းမှာ ဒါကို သုံးရပါလိမ့်မယ်။

## Recursion နဲ့ iteration

ဘယ် recursion ကိုမဆို loop အဖြစ် ပြန်ရေးလို့ ရပါတယ် (များသောအားဖြင့် stack ကို ကိုယ်တိုင် သုံးပြီး)။

| Recursion | Iteration |
|---|---|
| Tree၊ အထပ်ထပ် data၊ divide & conquer အတွက် ပိုတိုပြီး ပိုရှင်း | များသောအားဖြင့် ပိုမြန်၊ stack အနက် ကန့်သတ်ချက် မရှိ |
| နက်တဲ့ input မှာ stack overflow ဖြစ်နိုင် | စာရင်းကိုင် code ပိုများ |

## လေ့ကျင့်ခန်းများ

1. `count_digits(n)` ကို recursive ရေးပါ။
2. `is_palindrome(s)` ကို recursive ရေးပါ: ပထမနဲ့ နောက်ဆုံး character ကို နှိုင်းယှဉ်ပြီး အလယ်ပိုင်းပေါ်မှာ recurse လုပ်ပါ။
3. `n` ရဲ့ binary string ကို ပြန်ပေးတဲ့ `binary(n)` ကို ရေးပါ (`binary(10)` → `"1010"`)။
4. **Tower of Hanoi:** disk `n` ခုကို peg A ကနေ peg C ကို ရွှေ့ဖို့ ရွှေ့ကွက်တွေကို print ထုတ်ပါ။ Disk `n` ခုအတွက် ဘယ်နှကွက် လိုလဲ?
5. `"abc"` ရဲ့ permutation အားလုံးကို recursive နဲ့ ထုတ်ပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

:::: details အဖြေ ၁–၃
::: code-group
```python [Python]
def count_digits(n):
    n = abs(n)
    if n < 10:
        return 1
    return 1 + count_digits(n // 10)

def is_palindrome_rec(s):
    if len(s) <= 1:
        return True
    return s[0] == s[-1] and is_palindrome_rec(s[1:-1])

def binary(n):
    if n < 2:
        return str(n)
    return binary(n // 2) + str(n % 2)

assert count_digits(4821) == 4 and count_digits(0) == 1
assert is_palindrome_rec("racecar") and not is_palindrome_rec("abca")
assert binary(10) == "1010" and binary(0) == "0"
```

```go [Go]
func countDigits(n int) int {
    if n < 0 {
        n = -n
    }
    if n < 10 {
        return 1
    }
    return 1 + countDigits(n/10)
}

func isPalindromeRec(s string) bool {
    if len(s) <= 1 {
        return true
    }
    return s[0] == s[len(s)-1] && isPalindromeRec(s[1:len(s)-1])
}

func binary(n int) string {
    if n < 2 {
        return strconv.Itoa(n)
    }
    return binary(n/2) + strconv.Itoa(n%2)
}
```
:::
::::

:::: details အဖြေ ၄ — Tower of Hanoi
::: code-group
```python [Python]
def hanoi(n, source="A", target="C", spare="B", moves=None):
    if moves is None:
        moves = []
    if n == 0:
        return moves
    hanoi(n - 1, source, spare, target, moves)   # move n-1 disks out of the way
    moves.append(f"disk {n}: {source} → {target}")  # move the biggest disk
    hanoi(n - 1, spare, target, source, moves)   # put the n-1 disks on top of it
    return moves

for m in hanoi(3):
    print(m)
assert len(hanoi(10)) == 2 ** 10 - 1
```

```go [Go]
func hanoi(n int, src, dst, spare string) {
    if n == 0 {
        return
    }
    hanoi(n-1, src, spare, dst)
    fmt.Printf("disk %d: %s → %s\n", n, src, dst)
    hanoi(n-1, spare, dst, src)
}

// hanoi(3, "A", "C", "B")
```
:::
**2ⁿ − 1 ကွက်။** `moves(n) = 2 × moves(n−1) + 1` ဖြစ်လို့ တစ်ခါတိုင်း နှစ်ဆ တိုးပါတယ်။ Disk ၆၄ ခုဆိုရင် တစ်စက္ကန့် တစ်ကွက်နဲ့ နှစ်ပေါင်း ဘီလီယံ ၅၈၄ ကျော် ကြာပါလိမ့်မယ်!
::::

:::: details အဖြေ ၅ — Permutation များ
::: code-group
```python [Python]
def permutations(s):
    if len(s) <= 1:
        return [s]
    result = []
    for i, ch in enumerate(s):
        for rest in permutations(s[:i] + s[i + 1:]):   # everything except ch
            result.append(ch + rest)
    return result

assert permutations("abc") == ["abc", "acb", "bac", "bca", "cab", "cba"]
```

```go [Go]
func permutations(s string) []string {
    if len(s) <= 1 {
        return []string{s}
    }
    var result []string
    for i := range len(s) {
        for _, rest := range permutations(s[:i] + s[i+1:]) {
            result = append(result, string(s[i])+rest)
        }
    }
    return result
}
```
:::
Permutation n! ခု ရှိတာမို့ ဒါက O(n · n!) ပါ — string တိုတိုတွေအတွက်ပဲ အဆင်ပြေပါတယ်။
::::
