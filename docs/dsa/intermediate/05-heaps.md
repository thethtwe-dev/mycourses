# Heaps & Priority Queues

A **priority queue** always gives you the **smallest** (or largest) item next — not the oldest like a normal queue. Hospital triage, task schedulers, Dijkstra's algorithm and "top K" problems all need one.

The usual way to build a priority queue is a **binary heap**.

| Operation | Cost |
|---|---|
| Peek at min | O(1) |
| Push | O(log n) |
| Pop min | O(log n) |
| Build from n items | O(n) |

## What is a heap?

A **min-heap** is a binary tree where **every parent is ≤ its children**. So the smallest item is always at the root.

```
            1
          ╱   ╲
         3     2
        ╱ ╲   ╱
       7   4 5
```

It's stored compactly in an **array**, level by level — no pointers needed:

```
index:   0  1  2  3  4  5
value: [ 1, 3, 2, 7, 4, 5 ]

children of i: 2i+1 and 2i+2       parent of i: (i-1)//2
```

### Push: add at the end, then "bubble up"

```
push 0:  [1, 3, 2, 7, 4, 5, 0]   0 < parent 2 → swap
         [1, 3, 0, 7, 4, 5, 2]   0 < parent 1 → swap
         [0, 3, 1, 7, 4, 5, 2]   at the root, done
```

### Pop: take the root, move the last item to the root, then "sink down"

## Implementation from scratch

::: code-group
```python [Python]
class MinHeap:
    def __init__(self):
        self.data = []

    def push(self, val):
        self.data.append(val)
        i = len(self.data) - 1
        while i > 0:
            parent = (i - 1) // 2
            if self.data[i] >= self.data[parent]:
                break
            self.data[i], self.data[parent] = self.data[parent], self.data[i]
            i = parent

    def pop(self):
        data = self.data
        top = data[0]
        last = data.pop()
        if data:
            data[0] = last
            i = 0
            while True:
                smallest = i
                for child in (2 * i + 1, 2 * i + 2):
                    if child < len(data) and data[child] < data[smallest]:
                        smallest = child
                if smallest == i:
                    break
                data[i], data[smallest] = data[smallest], data[i]
                i = smallest
        return top

    def __len__(self):
        return len(self.data)


h = MinHeap()
for x in [5, 3, 8, 1, 9, 2]:
    h.push(x)
print([h.pop() for _ in range(len(h))])   # [1, 2, 3, 5, 8, 9]
```

```go [Go]
type MinHeap struct{ data []int }

func (h *MinHeap) Push(v int) {
    h.data = append(h.data, v)
    i := len(h.data) - 1
    for i > 0 {
        p := (i - 1) / 2
        if h.data[i] >= h.data[p] {
            break
        }
        h.data[i], h.data[p] = h.data[p], h.data[i]
        i = p
    }
}

func (h *MinHeap) Pop() int {
    d := h.data
    top := d[0]
    last := len(d) - 1
    d[0] = d[last]
    d = d[:last]
    i := 0
    for {
        smallest := i
        for _, c := range []int{2*i + 1, 2*i + 2} {
            if c < len(d) && d[c] < d[smallest] {
                smallest = c
            }
        }
        if smallest == i {
            break
        }
        d[i], d[smallest] = d[smallest], d[i]
        i = smallest
    }
    h.data = d
    return top
}

func (h *MinHeap) Len() int { return len(h.data) }
```
:::

## Using the standard library

::: code-group
```python [Python]
import heapq

nums = [5, 3, 8, 1, 9, 2]
heapq.heapify(nums)          # O(n), turns the list into a min-heap in place
heapq.heappush(nums, 0)
print(heapq.heappop(nums))   # 0
print(nums[0])               # 1 — peek

# max-heap trick: push negatives
max_heap = []
for x in [5, 3, 8]:
    heapq.heappush(max_heap, -x)
print(-heapq.heappop(max_heap))   # 8

# tuples compare by first item → (priority, task)
tasks = []
heapq.heappush(tasks, (2, "write tests"))
heapq.heappush(tasks, (1, "fix prod bug"))
heapq.heappush(tasks, (3, "refactor"))
print(heapq.heappop(tasks))  # (1, 'fix prod bug')
```

```go [Go]
import "container/heap"

// container/heap needs a type implementing heap.Interface
type Task struct {
    Priority int
    Name     string
}

type TaskHeap []Task

func (h TaskHeap) Len() int           { return len(h) }
func (h TaskHeap) Less(i, j int) bool { return h[i].Priority < h[j].Priority } // > for max-heap
func (h TaskHeap) Swap(i, j int)      { h[i], h[j] = h[j], h[i] }
func (h *TaskHeap) Push(x any)        { *h = append(*h, x.(Task)) }
func (h *TaskHeap) Pop() any {
    old := *h
    n := len(old)
    item := old[n-1]
    *h = old[:n-1]
    return item
}

func main() {
    h := &TaskHeap{}
    heap.Push(h, Task{2, "write tests"})
    heap.Push(h, Task{1, "fix prod bug"})
    heap.Push(h, Task{3, "refactor"})
    fmt.Println(heap.Pop(h).(Task).Name)   // fix prod bug
}
```
:::

## Classic problems

### Top K largest elements

Keep a **min-heap of size k**. If a new number is bigger than the smallest of the top-k, replace it. O(n log k) — much better than sorting when k is small.

::: code-group
```python [Python]
import heapq

def top_k(nums, k):
    heap = []
    for n in nums:
        heapq.heappush(heap, n)
        if len(heap) > k:
            heapq.heappop(heap)        # drop the smallest
    return sorted(heap, reverse=True)

print(top_k([3, 1, 5, 12, 2, 11, 9], 3))   # [12, 11, 9]
# shortcut: heapq.nlargest(3, nums)
```

```go [Go]
// using the MinHeap from above
func topK(nums []int, k int) []int {
    h := &MinHeap{}
    for _, n := range nums {
        h.Push(n)
        if h.Len() > k {
            h.Pop()
        }
    }
    out := slices.Clone(h.data)
    slices.Sort(out)
    slices.Reverse(out)
    return out
}
```
:::

### Merge K sorted lists

Push the first item of each list. Pop the smallest, then push the next item from **that** list.

```python
import heapq

def merge_k(lists):
    heap = [(lst[0], i, 0) for i, lst in enumerate(lists) if lst]
    heapq.heapify(heap)
    result = []
    while heap:
        val, li, idx = heapq.heappop(heap)
        result.append(val)
        if idx + 1 < len(lists[li]):
            heapq.heappush(heap, (lists[li][idx + 1], li, idx + 1))
    return result

print(merge_k([[1, 4, 7], [2, 5, 8], [3, 6, 9]]))   # [1, 2, ..., 9]
```

O(N log k) where N is the total number of items.

### Running median

Keep a **max-heap** for the lower half and a **min-heap** for the upper half, balanced in size. The median is at the top of one or both.

```python
import heapq

class MedianFinder:
    def __init__(self):
        self.low = []    # max-heap (negated)
        self.high = []   # min-heap

    def add(self, num):
        heapq.heappush(self.low, -num)
        heapq.heappush(self.high, -heapq.heappop(self.low))   # move the largest low → high
        if len(self.high) > len(self.low):
            heapq.heappush(self.low, -heapq.heappop(self.high))

    def median(self):
        if len(self.low) > len(self.high):
            return -self.low[0]
        return (-self.low[0] + self.high[0]) / 2

mf = MedianFinder()
for x in [5, 15, 1, 3]:
    mf.add(x)
print(mf.median())   # 4.0  (sorted: 1 3 5 15)
```

## Exercises

1. **Kth largest in a stream:** a class whose `add(val)` returns the current k-th largest value.
2. **K closest points to the origin** using a heap of size k.
3. **Top K frequent words:** count with a hash map, then use a heap.
4. **Heap sort:** sort an array using `heapify` and repeated `pop`. What's its time complexity?

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

:::: details Solution 1 — Kth largest in a stream
::: code-group
```python [Python]
import heapq

class KthLargest:
    def __init__(self, k, nums):
        self.k = k
        self.heap = []
        for n in nums:
            self.add(n)

    def add(self, val):
        heapq.heappush(self.heap, val)
        if len(self.heap) > self.k:
            heapq.heappop(self.heap)       # keep only the k largest
        return self.heap[0]                # the smallest of them = k-th largest

kl = KthLargest(3, [4, 5, 8, 2])
assert [kl.add(x) for x in [3, 5, 10, 9, 4]] == [4, 5, 5, 8, 8]
```

```go [Go]
// uses the MinHeap type from the lesson
type KthLargest struct {
    k int
    h *MinHeap
}

func (s *KthLargest) Add(val int) int {
    s.h.Push(val)
    if s.h.Len() > s.k {
        s.h.Pop()
    }
    return s.h.data[0]
}
```
:::
::::

:::: details Solution 2 — K closest points to the origin
::: code-group
```python [Python]
import heapq

def k_closest(points, k):
    heap = []                              # max-heap of size k (negated distances)
    for x, y in points:
        d = x * x + y * y                  # no need for sqrt to compare
        heapq.heappush(heap, (-d, x, y))
        if len(heap) > k:
            heapq.heappop(heap)            # drop the farthest
    return sorted([(x, y) for _, x, y in heap], key=lambda p: p[0] ** 2 + p[1] ** 2)

assert k_closest([(1, 3), (-2, 2), (5, 8), (0, 1)], 2) == [(0, 1), (-2, 2)]
```

```go [Go]
func kClosest(points [][2]int, k int) [][2]int {
    dist := func(p [2]int) int { return p[0]*p[0] + p[1]*p[1] }
    out := slices.Clone(points)
    slices.SortFunc(out, func(a, b [2]int) int { return dist(a) - dist(b) })
    return out[:k] // O(n log n); use container/heap of size k for O(n log k)
}
```
:::
::::

:::: details Solution 3 — Top K frequent words
::: code-group
```python [Python]
import heapq
from collections import Counter

def top_k_words(words, k):
    counts = Counter(words)
    # sort by count (high first), then alphabetically for ties
    return heapq.nsmallest(k, counts, key=lambda w: (-counts[w], w))

words = ["go", "py", "go", "rust", "py", "go", "c"]
assert top_k_words(words, 2) == ["go", "py"]
```

```go [Go]
func topKWords(words []string, k int) []string {
    counts := map[string]int{}
    for _, w := range words {
        counts[w]++
    }
    unique := slices.Collect(maps.Keys(counts))
    slices.SortFunc(unique, func(a, b string) int {
        if c := counts[b] - counts[a]; c != 0 {
            return c
        }
        return strings.Compare(a, b)
    })
    return unique[:min(k, len(unique))]
}
```
:::
::::

:::: details Solution 4 — Heap sort
::: code-group
```python [Python]
import heapq

def heap_sort(nums):
    heap = list(nums)
    heapq.heapify(heap)                          # O(n)
    return [heapq.heappop(heap) for _ in range(len(heap))]   # n pops × O(log n)

assert heap_sort([5, 3, 8, 1, 9, 2]) == [1, 2, 3, 5, 8, 9]
```

```go [Go]
func heapSort(nums []int) []int {
    h := &MinHeap{}
    for _, n := range nums {
        h.Push(n)
    }
    out := make([]int, 0, len(nums))
    for h.Len() > 0 {
        out = append(out, h.Pop())
    }
    return out
}
```
:::
**O(n log n)** in every case, and it can be done in place with O(1) extra memory — but it's usually slower than quick sort in practice because it jumps around memory a lot.
::::
