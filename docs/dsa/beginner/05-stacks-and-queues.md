# Stacks & Queues

## Stack — Last In, First Out (LIFO)

Like a stack of plates: you add and remove from the **top**.

```
push 1, push 2, push 3        pop → 3
    ┌───┐
    │ 3 │ ← top                   ┌───┐
    │ 2 │                         │ 2 │ ← top
    │ 1 │                         │ 1 │
    └───┘                         └───┘
```

| Operation | Cost |
|---|---|
| `push` (add to top) | O(1) |
| `pop` (remove from top) | O(1) |
| `peek` (look at top) | O(1) |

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

Stacks are everywhere: the **call stack** (function calls), undo/redo, browser back button, parsing expressions, depth-first search.

### Valid parentheses

Every closing bracket must match the most recent unmatched opening bracket — exactly what a stack tracks.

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

### Monotonic stack: next greater element

For each number, find the next number to its right that is bigger. Keep a stack of indexes still "waiting" for a bigger number.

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

Each index is pushed and popped at most once → O(n), not O(n²). Use this pattern for "daily temperatures", "stock span" and "largest rectangle in histogram" problems.

---

## Queue — First In, First Out (FIFO)

Like a line at a shop: join at the **back**, leave from the **front**.

```
enqueue →  [ 3 | 2 | 1 ]  → dequeue (1 leaves first)
           back      front
```

::: warning Don't use `list.pop(0)` in Python
Removing from the front of a list is **O(n)** because every item shifts. Use `collections.deque`, which is O(1) at both ends.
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

Queues are used for **breadth-first search**, task scheduling, print queues, message brokers and rate limiting.

### Example: recent requests in a time window

Count requests in the last 3000 ms. Old timestamps leave from the front.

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

## Deque — both ends

A **deque** (double-ended queue) supports O(1) add/remove at **both** ends. It can act as a stack *or* a queue. A classic use is the **sliding window maximum**:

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

## Exercises

1. **Min stack:** a stack that also returns its minimum in O(1). (Hint: keep a second stack of minimums.)
2. **Queue using two stacks:** implement `enqueue` and `dequeue` with only stack operations. What is the amortised cost?
3. **Evaluate Reverse Polish Notation:** `["2", "1", "+", "3", "*"]` → 9.
4. **Daily temperatures:** for each day, how many days until a warmer temperature? (Monotonic stack.)

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

:::: details Solution 1 — Min stack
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

:::: details Solution 2 — Queue using two stacks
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
**Amortised O(1):** each item is moved from `inbox` to `outbox` at most once, so n operations cost O(n) in total — even though a single `dequeue` can occasionally take O(n).
::::

:::: details Solution 3 — Reverse Polish Notation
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

:::: details Solution 4 — Daily temperatures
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
