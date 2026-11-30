# Stack နဲ့ Queue များ

## Stack — နောက်ဆုံးဝင် အရင်ထွက် (LIFO)

ပန်းကန်ပြားပုံ တစ်ပုံလိုပါပဲ: **အပေါ်ဆုံး** ကနေ ထည့်ပြီး ယူပါတယ်။

```
push 1, push 2, push 3        pop → 3
    ┌───┐
    │ 3 │ ← top                   ┌───┐
    │ 2 │                         │ 2 │ ← top
    │ 1 │                         │ 1 │
    └───┘                         └───┘
```

| Operation | ကုန်ကျစရိတ် |
|---|---|
| `push` (အပေါ်ဆုံးမှာ ထည့်) | O(1) |
| `pop` (အပေါ်ဆုံးကနေ ယူ) | O(1) |
| `peek` (အပေါ်ဆုံးကို ကြည့်) | O(1) |

::: code-group
```python [Python]
stack = []
stack.append(1)        # push
stack.append(2)
stack.append(3)
print(stack[-1])       # peek → 3
print(stack.pop())     # pop  → 3
print(len(stack) == 0) # is empty? False
```

```go [Go]
stack := []int{}
stack = append(stack, 1, 2, 3)     // push
top := stack[len(stack)-1]         // peek → 3
stack = stack[:len(stack)-1]       // pop
fmt.Println(top, len(stack) == 0)  // 3 false
```
:::

Stack တွေက နေရာတိုင်းမှာ ရှိပါတယ်: **call stack** (function call များ)၊ undo/redo၊ browser ရဲ့ back ခလုတ်၊ expression တွေကို parse လုပ်ခြင်း၊ depth-first search။

### Valid parentheses

ပိတ်ကွင်း တိုင်းက မကိုက်ရသေးတဲ့ နောက်ဆုံး ဖွင့်ကွင်းနဲ့ ကိုက်ရပါမယ် — stack က မှတ်ထားတာ အတိအကျ ဒါပါပဲ။

::: code-group
```python [Python]
def is_valid(s):
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for ch in s:
        if ch in "([{":
            stack.append(ch)
        elif ch in pairs:
            if not stack or stack.pop() != pairs[ch]:
                return False
    return not stack

print(is_valid("({[]})"))   # True
print(is_valid("(]"))       # False
print(is_valid("(("))       # False
```

```go [Go]
func isValid(s string) bool {
    pairs := map[rune]rune{')': '(', ']': '[', '}': '{'}
    var stack []rune
    for _, ch := range s {
        switch ch {
        case '(', '[', '{':
            stack = append(stack, ch)
        case ')', ']', '}':
            if len(stack) == 0 || stack[len(stack)-1] != pairs[ch] {
                return false
            }
            stack = stack[:len(stack)-1]
        }
    }
    return len(stack) == 0
}
```
:::

### Monotonic stack: နောက်ထပ် ပိုကြီးတဲ့ element

ကိန်းတစ်ခုချင်းစီအတွက် သူ့ညာဘက်မှာ ရှိတဲ့ ပိုကြီးတဲ့ နောက်ကိန်းကို ရှာပါ။ ပိုကြီးတဲ့ ကိန်းကို "စောင့်နေဆဲ" index တွေကို stack ထဲ ထားပါ။

::: code-group
```python [Python]
def next_greater(nums):
    result = [-1] * len(nums)
    stack = []                         # indexes, values decreasing
    for i, n in enumerate(nums):
        while stack and nums[stack[-1]] < n:
            result[stack.pop()] = n
        stack.append(i)
    return result

print(next_greater([2, 1, 2, 4, 3]))   # [4, 2, 4, -1, -1]
```

```go [Go]
func nextGreater(nums []int) []int {
    result := make([]int, len(nums))
    for i := range result {
        result[i] = -1
    }
    var stack []int
    for i, n := range nums {
        for len(stack) > 0 && nums[stack[len(stack)-1]] < n {
            result[stack[len(stack)-1]] = n
            stack = stack[:len(stack)-1]
        }
        stack = append(stack, i)
    }
    return result
}
```
:::

Index တိုင်းကို အများဆုံး တစ်ခါ push ပြီး တစ်ခါ pop လုပ်တာမို့ → O(n²) မဟုတ်ဘဲ O(n) ပါ။ "Daily temperatures", "stock span" နဲ့ "largest rectangle in histogram" ပြဿနာတွေအတွက် ဒီ pattern ကို သုံးပါ။

---

## Queue — အရင်ဝင် အရင်ထွက် (FIFO)

ဆိုင်မှာ တန်းစီသလိုပါပဲ: **နောက်ဆုံး** မှာ ဝင်ပြီး **ရှေ့ဆုံး** ကနေ ထွက်ပါတယ်။

```
enqueue →  [ 3 | 2 | 1 ]  → dequeue (1 leaves first)
           back      front
```

::: warning Python မှာ `list.pop(0)` ကို မသုံးပါနဲ့
List ရဲ့ ရှေ့ဆုံးကနေ ဖယ်တာက item တိုင်း ရွှေ့ရလို့ **O(n)** ပါ။ အစွန်းနှစ်ဖက်လုံးမှာ O(1) ဖြစ်တဲ့ `collections.deque` ကို သုံးပါ။
:::

::: code-group
```python [Python]
from collections import deque

q = deque()
q.append(1)          # enqueue
q.append(2)
q.append(3)
print(q.popleft())   # dequeue → 1
print(q[0])          # peek → 2
```

```go [Go]
// simple slice-based queue
q := []int{}
q = append(q, 1, 2, 3)   // enqueue
front := q[0]            // dequeue
q = q[1:]
fmt.Println(front, q)    // 1 [2 3]

// for heavy use, container/list or a ring buffer avoids
// keeping the old backing array alive
```
:::

Queue တွေကို **breadth-first search**၊ task scheduling၊ print queue၊ message broker နဲ့ rate limiting တွေမှာ သုံးပါတယ်။

### ဥပမာ: အချိန်ကာလ တစ်ခုအတွင်း မကြာသေးခင်က request များ

နောက်ဆုံး 3000 ms အတွင်းက request တွေကို ရေတွက်ပါ။ Timestamp အဟောင်းတွေက ရှေ့ဆုံးကနေ ထွက်သွားပါတယ်။

::: code-group
```python [Python]
from collections import deque

class RecentCounter:
    def __init__(self):
        self.q = deque()

    def ping(self, t):
        self.q.append(t)
        while self.q[0] < t - 3000:
            self.q.popleft()
        return len(self.q)
```

```go [Go]
type RecentCounter struct{ q []int }

func (r *RecentCounter) Ping(t int) int {
    r.q = append(r.q, t)
    for r.q[0] < t-3000 {
        r.q = r.q[1:]
    }
    return len(r.q)
}
```
:::

## Deque — အစွန်းနှစ်ဖက်

**Deque** (double-ended queue) က အစွန်း **နှစ်ဖက်လုံး** မှာ O(1) ထည့်/ဖယ် လုပ်လို့ရပါတယ်။ Stack *ဒါမှမဟုတ်* queue အဖြစ် အလုပ်လုပ်နိုင်ပါတယ်။ ဂန္ထဝင် အသုံးပြုပုံက **sliding window maximum** ပါ:

```python
from collections import deque

def window_max(nums, k):
    dq, out = deque(), []          # indexes, values decreasing
    for i, n in enumerate(nums):
        while dq and nums[dq[-1]] <= n:
            dq.pop()
        dq.append(i)
        if dq[0] <= i - k:
            dq.popleft()           # left the window
        if i >= k - 1:
            out.append(nums[dq[0]])
    return out

print(window_max([1, 3, -1, -3, 5, 3, 6, 7], 3))   # [3, 3, 5, 5, 6, 7]
```

## လေ့ကျင့်ခန်းများ

1. **Min stack:** အငယ်ဆုံး value ကိုလည်း O(1) နဲ့ ပြန်ပေးနိုင်တဲ့ stack။ (အရိပ်အမြွက်: အငယ်ဆုံးတွေကို stack နောက်တစ်ခုမှာ မှတ်ထားပါ။)
2. **Stack နှစ်ခုနဲ့ queue:** stack operation တွေကိုပဲ သုံးပြီး `enqueue` နဲ့ `dequeue` ကို implement လုပ်ပါ။ Amortised ကုန်ကျစရိတ်က ဘာလဲ?
3. **Reverse Polish Notation ကို တွက်ခြင်း:** `["2", "1", "+", "3", "*"]` → 9။
4. **Daily temperatures:** နေ့တစ်နေ့ချင်းစီအတွက် ပိုပူတဲ့နေ့ ရောက်ဖို့ ဘယ်နှရက် လိုလဲ? (Monotonic stack။)

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

:::: details အဖြေ ၁ — Min stack
::: code-group
```python [Python]
class MinStack:
    def __init__(self):
        self.stack = []
        self.mins = []                     # mins[-1] is the current minimum

    def push(self, x):
        self.stack.append(x)
        self.mins.append(min(x, self.mins[-1]) if self.mins else x)

    def pop(self):
        self.mins.pop()
        return self.stack.pop()

    def get_min(self):
        return self.mins[-1]

s = MinStack()
for x in [5, 3, 7, 2]:
    s.push(x)
assert s.get_min() == 2
s.pop()
assert s.get_min() == 3
```

```go [Go]
type MinStack struct {
    stack, mins []int
}

func (s *MinStack) Push(x int) {
    s.stack = append(s.stack, x)
    if len(s.mins) > 0 {
        x = min(x, s.mins[len(s.mins)-1])
    }
    s.mins = append(s.mins, x)
}

func (s *MinStack) Pop() int {
    top := s.stack[len(s.stack)-1]
    s.stack = s.stack[:len(s.stack)-1]
    s.mins = s.mins[:len(s.mins)-1]
    return top
}

func (s *MinStack) Min() int { return s.mins[len(s.mins)-1] }
```
:::
::::

:::: details အဖြေ ၂ — Stack နှစ်ခုနဲ့ queue
::: code-group
```python [Python]
class TwoStackQueue:
    def __init__(self):
        self.inbox, self.outbox = [], []

    def enqueue(self, x):
        self.inbox.append(x)

    def dequeue(self):
        if not self.outbox:                # refill only when empty
            while self.inbox:
                self.outbox.append(self.inbox.pop())
        return self.outbox.pop()

q = TwoStackQueue()
for x in [1, 2, 3]:
    q.enqueue(x)
assert q.dequeue() == 1
q.enqueue(4)
assert [q.dequeue(), q.dequeue(), q.dequeue()] == [2, 3, 4]
```

```go [Go]
type Queue struct{ in, out []int }

func (q *Queue) Enqueue(x int) { q.in = append(q.in, x) }

func (q *Queue) Dequeue() int {
    if len(q.out) == 0 {
        for len(q.in) > 0 {
            n := len(q.in) - 1
            q.out = append(q.out, q.in[n])
            q.in = q.in[:n]
        }
    }
    n := len(q.out) - 1
    x := q.out[n]
    q.out = q.out[:n]
    return x
}
```
:::
**Amortised O(1):** item တိုင်းကို `inbox` ကနေ `outbox` ကို အများဆုံး တစ်ခါပဲ ရွှေ့တာမို့ operation n ခုက စုစုပေါင်း O(n) ပဲ ကုန်ပါတယ် — `dequeue` တစ်ခါတလေ O(n) ကြာနိုင်ပေမဲ့ပါ။
::::

:::: details အဖြေ ၃ — Reverse Polish Notation
::: code-group
```python [Python]
def eval_rpn(tokens):
    stack = []
    ops = {
        "+": lambda a, b: a + b,
        "-": lambda a, b: a - b,
        "*": lambda a, b: a * b,
        "/": lambda a, b: int(a / b),      # truncate toward zero
    }
    for tok in tokens:
        if tok in ops:
            b, a = stack.pop(), stack.pop() # note the order!
            stack.append(ops[tok](a, b))
        else:
            stack.append(int(tok))
    return stack[0]

assert eval_rpn(["2", "1", "+", "3", "*"]) == 9
assert eval_rpn(["4", "13", "5", "/", "+"]) == 6
```

```go [Go]
func evalRPN(tokens []string) int {
    var st []int
    for _, t := range tokens {
        switch t {
        case "+", "-", "*", "/":
            b, a := st[len(st)-1], st[len(st)-2]
            st = st[:len(st)-2]
            var r int
            switch t {
            case "+":
                r = a + b
            case "-":
                r = a - b
            case "*":
                r = a * b
            case "/":
                r = a / b // Go integer division already truncates toward zero
            }
            st = append(st, r)
        default:
            n, _ := strconv.Atoi(t)
            st = append(st, n)
        }
    }
    return st[0]
}
```
:::
::::

:::: details အဖြေ ၄ — Daily temperatures
::: code-group
```python [Python]
def daily_temperatures(temps):
    answer = [0] * len(temps)
    stack = []                             # indexes of days still waiting
    for i, t in enumerate(temps):
        while stack and temps[stack[-1]] < t:
            j = stack.pop()
            answer[j] = i - j
        stack.append(i)
    return answer

assert daily_temperatures([73, 74, 75, 71, 69, 72, 76, 73]) == [1, 1, 4, 2, 1, 1, 0, 0]
```

```go [Go]
func dailyTemperatures(temps []int) []int {
    answer := make([]int, len(temps))
    var stack []int
    for i, t := range temps {
        for len(stack) > 0 && temps[stack[len(stack)-1]] < t {
            j := stack[len(stack)-1]
            stack = stack[:len(stack)-1]
            answer[j] = i - j
        }
        stack = append(stack, i)
    }
    return answer
}
```
:::
::::
