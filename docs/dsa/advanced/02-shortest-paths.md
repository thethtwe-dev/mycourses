# Shortest Paths: Dijkstra

BFS finds shortest paths when every edge costs the same. When edges have **different weights** — distances, travel times, prices — we need **Dijkstra's algorithm**.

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

The direct-looking route isn't always cheapest: `A → B` costs 4, but `A → D → B` costs 2 + 1 = 3.

## The idea

Dijkstra is like BFS with a **priority queue** instead of a normal queue:

1. Start with distance 0 to the source and ∞ to everything else.
2. Repeatedly take the **unfinished node with the smallest known distance** (pop from a min-heap).
3. For each neighbour, check if going through this node is shorter. If so, update its distance and push it into the heap ("relax" the edge).

Once a node is popped, its distance is **final** — no cheaper path can appear later, because all remaining paths are already at least as long.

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

**Complexity:** O((V + E) log V) with a binary heap.

::: danger No negative weights
Dijkstra assumes adding an edge never makes a path **shorter**. With negative weights it can give wrong answers. Use **Bellman-Ford** (O(V·E)) instead, which also detects negative cycles.
:::

## Trace

Starting from `A`:

| Step | Pop | Updates | Heap afterwards |
|---|---|---|---|
| 1 | A (0) | B=4, C=1, D=2 | (1,C) (2,D) (4,B) |
| 2 | C (1) | D via C = 6 — not better | (2,D) (4,B) |
| 3 | D (2) | B via D = 3 ✅, E = 5 | (3,B) (4,B) (5,E) |
| 4 | B (3) | nothing better | (4,B) (5,E) |
| 5 | B (4) | stale — skip | (5,E) |
| 6 | E (5) | — | empty |

## Dijkstra on a grid

Moving through a grid where each cell has a cost (e.g. terrain in a game):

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

## Related algorithms

| Algorithm | Use when | Complexity |
|---|---|---|
| **BFS** | All edges have equal weight | O(V + E) |
| **Dijkstra** | Non-negative weights, one source | O((V + E) log V) |
| **Bellman-Ford** | Negative weights allowed | O(V · E) |
| **Floyd-Warshall** | Shortest paths between **all** pairs, small graphs | O(V³) |
| **A\*** | One target, with a good distance estimate (games, maps) | Often much faster than Dijkstra |

Navigation apps use Dijkstra-like algorithms with many extra optimisations.

## Exercises

1. **Network delay time:** a signal starts at node `k`. How long until every node receives it? (Max of Dijkstra distances; -1 if some node is unreachable.)
2. **Cheapest flights within K stops:** find the cheapest price from `src` to `dst` using at most `k` stops. (Hint: Bellman-Ford with k+1 rounds, or BFS with state `(node, stops)`.)
3. **Path with minimum effort:** in a height grid, minimise the **maximum** height difference along the path. (Dijkstra where the "distance" is the max, not the sum.)

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

:::: details Solution 1 — Network delay time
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

:::: details Solution 2 — Cheapest flights within K stops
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
This is Bellman-Ford limited to `k + 1` rounds. Plain Dijkstra fails here because the cheapest path might use too many stops.
::::

:::: details Solution 3 — Path with minimum effort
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
