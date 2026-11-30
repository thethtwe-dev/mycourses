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
