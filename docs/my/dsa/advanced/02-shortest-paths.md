# အတိုဆုံး လမ်းကြောင်း: Dijkstra

Edge တိုင်းရဲ့ ကုန်ကျစရိတ် တူရင် BFS က အတိုဆုံး လမ်းကြောင်းကို ရှာပေးပါတယ်။ Edge တွေမှာ **weight မတူ** ရင် — အကွာအဝေး၊ ခရီးသွားချိန်၊ ဈေးနှုန်း — **Dijkstra's algorithm** လိုပါတယ်။

```
            4
     A ───────── B
     │ ╲         │
   1 │   ╲ 2     │ 1
     │     ╲     │
     C ───── D ──┘
         5    ╲ 3
               E
```

တိုက်ရိုက်ပုံပေါ်တဲ့ လမ်းကြောင်းက အမြဲ အသက်သာဆုံး မဟုတ်ပါဘူး: `A → B` က 4 ကုန်ပေမဲ့ `A → D → B` က 2 + 1 = 3 ပဲ ကုန်ပါတယ်။

## အယူအဆ

Dijkstra က ရိုးရိုး queue အစား **priority queue** သုံးတဲ့ BFS နဲ့ တူပါတယ်:

1. Source ဆီ အကွာအဝေး 0၊ ကျန်တာ အားလုံးဆီ ∞ နဲ့ စပါ။
2. **သိထားတဲ့ အကွာအဝေး အငယ်ဆုံး ဖြစ်တဲ့ မပြီးသေးတဲ့ node** ကို ထပ်ခါထပ်ခါ ယူပါ (min-heap ကနေ pop)။
3. အိမ်နီးချင်းတစ်ခုချင်းစီအတွက် ဒီ node ကို ဖြတ်သွားတာ ပိုတိုလား စစ်ပါ။ တိုရင် သူ့အကွာအဝေးကို update လုပ်ပြီး heap ထဲ push လုပ်ပါ (edge ကို "relax" လုပ်တယ်လို့ ခေါ်ပါတယ်)။

Node တစ်ခုကို pop လုပ်ပြီးတာနဲ့ သူ့အကွာအဝေးက **နောက်ဆုံး** ပါ — ကျန်တဲ့ လမ်းကြောင်း အားလုံးက အနည်းဆုံး အဲဒီလောက် ရှည်နေပြီးသားမို့ နောက်ပိုင်း ပိုသက်သာတဲ့ လမ်းကြောင်း ပေါ်မလာနိုင်ပါဘူး။

## Implementation

::: code-group
```python [Python]
import heapq

def dijkstra(graph, source):
    """graph: {node: [(neighbour, weight), ...]}"""
    dist = {source: 0}
    prev = {}
    heap = [(0, source)]
    while heap:
        d, node = heapq.heappop(heap)
        if d > dist.get(node, float("inf")):
            continue                              # stale entry, skip
        for nb, w in graph.get(node, []):
            nd = d + w
            if nd < dist.get(nb, float("inf")):
                dist[nb] = nd
                prev[nb] = node
                heapq.heappush(heap, (nd, nb))
    return dist, prev

def path_to(prev, target):
    path = [target]
    while path[-1] in prev:
        path.append(prev[path[-1]])
    return path[::-1]


graph = {
    "A": [("B", 4), ("C", 1), ("D", 2)],
    "B": [("A", 4), ("D", 1)],
    "C": [("A", 1), ("D", 5)],
    "D": [("A", 2), ("B", 1), ("C", 5), ("E", 3)],
    "E": [("D", 3)],
}
dist, prev = dijkstra(graph, "A")
print(dist)                 # {'A': 0, 'B': 3, 'C': 1, 'D': 2, 'E': 5}
print(path_to(prev, "B"))   # ['A', 'D', 'B']
```

```go [Go]
import "container/heap"

type Edge struct {
    To     string
    Weight int
}

type item struct {
    node string
    dist int
}

type pq []item

func (p pq) Len() int            { return len(p) }
func (p pq) Less(i, j int) bool  { return p[i].dist < p[j].dist }
func (p pq) Swap(i, j int)       { p[i], p[j] = p[j], p[i] }
func (p *pq) Push(x any)         { *p = append(*p, x.(item)) }
func (p *pq) Pop() any {
    old := *p
    it := old[len(old)-1]
    *p = old[:len(old)-1]
    return it
}

func Dijkstra(graph map[string][]Edge, source string) (map[string]int, map[string]string) {
    dist := map[string]int{source: 0}
    prev := map[string]string{}
    h := &pq{{source, 0}}
    for h.Len() > 0 {
        cur := heap.Pop(h).(item)
        if best, ok := dist[cur.node]; ok && cur.dist > best {
            continue // stale entry
        }
        for _, e := range graph[cur.node] {
            nd := cur.dist + e.Weight
            if best, ok := dist[e.To]; !ok || nd < best {
                dist[e.To] = nd
                prev[e.To] = cur.node
                heap.Push(h, item{e.To, nd})
            }
        }
    }
    return dist, prev
}
```
:::

**Complexity:** binary heap နဲ့ဆိုရင် O((V + E) log V)။

::: danger အနုတ် weight မရှိရ
Dijkstra က edge ထပ်ထည့်တာက လမ်းကြောင်းကို ဘယ်တော့မှ **ပိုတို** မစေဘူးလို့ ယူဆပါတယ်။ အနုတ် weight တွေရှိရင် အဖြေမှားတွေ ပေးနိုင်ပါတယ်။ အဲဒီအစား အနုတ် cycle တွေကိုပါ ရှာပေးနိုင်တဲ့ **Bellman-Ford** (O(V·E)) ကို သုံးပါ။
:::

## အဆင့်ဆင့် လိုက်ကြည့်ခြင်း

`A` ကနေ စပြီး:

| အဆင့် | Pop | Update များ | ပြီးနောက် heap |
|---|---|---|---|
| 1 | A (0) | B=4, C=1, D=2 | (1,C) (2,D) (4,B) |
| 2 | C (1) | C ကနေ D = 6 — မကောင်းဘူး | (2,D) (4,B) |
| 3 | D (2) | D ကနေ B = 3 ✅, E = 5 | (3,B) (4,B) (5,E) |
| 4 | B (3) | ပိုကောင်းတာ မရှိ | (4,B) (5,E) |
| 5 | B (4) | ဟောင်းသွားပြီ — ကျော် | (5,E) |
| 6 | E (5) | — | ဗလာ |

## Grid ပေါ်မှာ Dijkstra

Cell တစ်ခုချင်းစီမှာ ကုန်ကျစရိတ်ရှိတဲ့ grid ထဲ ဖြတ်သွားခြင်း (ဥပမာ game ထဲက မြေပြင်အမျိုးအစား):

```python
import heapq

def min_path_cost(grid):
    rows, cols = len(grid), len(grid[0])
    dist = [[float("inf")] * cols for _ in range(rows)]
    dist[0][0] = grid[0][0]
    heap = [(grid[0][0], 0, 0)]
    while heap:
        d, r, c = heapq.heappop(heap)
        if (r, c) == (rows - 1, cols - 1):
            return d
        if d > dist[r][c]:
            continue
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                nd = d + grid[nr][nc]
                if nd < dist[nr][nc]:
                    dist[nr][nc] = nd
                    heapq.heappush(heap, (nd, nr, nc))

print(min_path_cost([[1, 3, 1],
                     [1, 5, 1],
                     [4, 2, 1]]))   # 7  (1→3→1→1→1)
```

## ဆက်စပ် algorithm များ

| Algorithm | ဘယ်အချိန် သုံးမလဲ | Complexity |
|---|---|---|
| **BFS** | Edge အားလုံး weight တူတယ် | O(V + E) |
| **Dijkstra** | အနုတ်မဟုတ်တဲ့ weight၊ source တစ်ခု | O((V + E) log V) |
| **Bellman-Ford** | အနုတ် weight ခွင့်ပြုတယ် | O(V · E) |
| **Floyd-Warshall** | အတွဲ **အားလုံး** ကြား အတိုဆုံး လမ်းကြောင်း၊ graph သေး | O(V³) |
| **A\*** | Target တစ်ခု၊ ကောင်းတဲ့ အကွာအဝေး ခန့်မှန်းချက် ရှိ (game၊ မြေပုံ) | Dijkstra ထက် များသောအားဖြင့် အများကြီး ပိုမြန် |

လမ်းညွှန် app တွေက optimisation အပိုတွေ အများကြီးပါတဲ့ Dijkstra လို algorithm တွေကို သုံးပါတယ်။

## လေ့ကျင့်ခန်းများ

1. **Network delay time:** signal က node `k` ကနေ စပါတယ်။ Node တိုင်း လက်ခံရဖို့ ဘယ်လောက် ကြာလဲ? (Dijkstra အကွာအဝေးတွေရဲ့ အများဆုံး၊ ရောက်လို့မရတဲ့ node ရှိရင် -1။)
2. **K stops အတွင်း အသက်သာဆုံး လေယာဉ်:** stop အများဆုံး `k` ခုသုံးပြီး `src` ကနေ `dst` ကို အသက်သာဆုံး ဈေးကို ရှာပါ။ (အရိပ်အမြွက်: k+1 ပတ်နဲ့ Bellman-Ford ဒါမှမဟုတ် state `(node, stops)` နဲ့ BFS။)
3. **အားအနည်းဆုံး စိုက်ရတဲ့ လမ်းကြောင်း:** အမြင့် grid ထဲမှာ လမ်းကြောင်းတစ်လျှောက် အမြင့်ကွာခြားချက်ရဲ့ **အများဆုံး** ကို အနည်းဆုံး ဖြစ်အောင် လုပ်ပါ။ ("အကွာအဝေး" က ပေါင်းလဒ် မဟုတ်ဘဲ အများဆုံး ဖြစ်တဲ့ Dijkstra။)

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

:::: details အဖြေ ၁ — Network delay time
::: code-group
```python [Python]
import heapq
from collections import defaultdict

def network_delay(times, n, k):
    """times: list of (u, v, w) directed edges; nodes are 1..n."""
    graph = defaultdict(list)
    for u, v, w in times:
        graph[u].append((v, w))
    dist = {}
    heap = [(0, k)]
    while heap:
        d, u = heapq.heappop(heap)
        if u in dist:
            continue                         # already finalised
        dist[u] = d
        for v, w in graph[u]:
            if v not in dist:
                heapq.heappush(heap, (d + w, v))
    return max(dist.values()) if len(dist) == n else -1

assert network_delay([(2, 1, 1), (2, 3, 1), (3, 4, 1)], 4, 2) == 2
assert network_delay([(1, 2, 1)], 2, 2) == -1
```

```go [Go]
// reuse Dijkstra() from the lesson
func networkDelay(graph map[string][]Edge, n int, k string) int {
    dist, _ := Dijkstra(graph, k)
    if len(dist) != n {
        return -1
    }
    longest := 0
    for _, d := range dist {
        longest = max(longest, d)
    }
    return longest
}
```
:::
::::

:::: details အဖြေ ၂ — K stops အတွင်း အသက်သာဆုံး လေယာဉ်
::: code-group
```python [Python]
def cheapest_price(n, flights, src, dst, k):
    INF = float("inf")
    cost = [INF] * n
    cost[src] = 0
    for _ in range(k + 1):                   # k stops = at most k + 1 flights
        new = cost[:]                        # copy, so one round uses only last round's values
        for u, v, price in flights:
            if cost[u] + price < new[v]:
                new[v] = cost[u] + price
        cost = new
    return -1 if cost[dst] == INF else cost[dst]

flights = [(0, 1, 100), (1, 2, 100), (2, 3, 100), (0, 2, 500), (1, 3, 600)]
assert cheapest_price(4, flights, 0, 3, 1) == 600   # 0 → 2 → 3
assert cheapest_price(4, flights, 0, 3, 2) == 300   # 0 → 1 → 2 → 3
```

```go [Go]
func cheapestPrice(n int, flights [][3]int, src, dst, k int) int {
    const inf = math.MaxInt / 2
    cost := make([]int, n)
    for i := range cost {
        cost[i] = inf
    }
    cost[src] = 0
    for range k + 1 {
        next := slices.Clone(cost)
        for _, f := range flights {
            u, v, p := f[0], f[1], f[2]
            if cost[u]+p < next[v] {
                next[v] = cost[u] + p
            }
        }
        cost = next
    }
    if cost[dst] == inf {
        return -1
    }
    return cost[dst]
}
```
:::
ဒါက `k + 1` ပတ်နဲ့ ကန့်သတ်ထားတဲ့ Bellman-Ford ပါ။ အသက်သာဆုံး လမ်းကြောင်းက stop အများကြီး သုံးနေနိုင်တာမို့ ရိုးရိုး Dijkstra က ဒီမှာ fail ဖြစ်ပါတယ်။
::::

:::: details အဖြေ ၃ — အားအနည်းဆုံး စိုက်ရတဲ့ လမ်းကြောင်း
::: code-group
```python [Python]
import heapq

def minimum_effort(heights):
    rows, cols = len(heights), len(heights[0])
    effort = [[float("inf")] * cols for _ in range(rows)]
    effort[0][0] = 0
    heap = [(0, 0, 0)]
    while heap:
        e, r, c = heapq.heappop(heap)
        if (r, c) == (rows - 1, cols - 1):
            return e
        if e > effort[r][c]:
            continue
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                ne = max(e, abs(heights[nr][nc] - heights[r][c]))   # max, not sum!
                if ne < effort[nr][nc]:
                    effort[nr][nc] = ne
                    heapq.heappush(heap, (ne, nr, nc))

assert minimum_effort([[1, 2, 2], [3, 8, 2], [5, 3, 5]]) == 2
```

```go [Go]
func minimumEffort(h [][]int) int {
    rows, cols := len(h), len(h[0])
    effort := make([][]int, rows)
    for i := range effort {
        effort[i] = make([]int, cols)
        for j := range effort[i] {
            effort[i][j] = math.MaxInt
        }
    }
    effort[0][0] = 0
    // simple O(V²) Dijkstra without a heap keeps the code short
    done := make([][]bool, rows)
    for i := range done {
        done[i] = make([]bool, cols)
    }
    for {
        r, c := -1, -1
        for i := range rows {
            for j := range cols {
                if !done[i][j] && (r == -1 || effort[i][j] < effort[r][c]) {
                    r, c = i, j
                }
            }
        }
        if r == rows-1 && c == cols-1 {
            return effort[r][c]
        }
        done[r][c] = true
        for _, d := range [][2]int{{1, 0}, {-1, 0}, {0, 1}, {0, -1}} {
            nr, nc := r+d[0], c+d[1]
            if nr >= 0 && nr < rows && nc >= 0 && nc < cols && !done[nr][nc] {
                diff := h[nr][nc] - h[r][c]
                if diff < 0 {
                    diff = -diff
                }
                effort[nr][nc] = min(effort[nr][nc], max(effort[r][c], diff))
            }
        }
    }
}
```
:::
::::
