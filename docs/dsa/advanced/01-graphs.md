# Graphs: BFS & DFS

A **graph** is a set of **nodes** (vertices) connected by **edges**. Trees are a special kind of graph. Graphs model networks of all kinds: road maps, social networks, web links, course prerequisites, package dependencies.

```
  A ─── B
  │   ╱ │
  │  ╱  │
  C ─── D ─── E
```

## Kinds of graphs

| Kind | Meaning | Example |
|---|---|---|
| **Undirected** | Edges go both ways | Facebook friendships |
| **Directed** | Edges have a direction (A → B) | Twitter follows, web links |
| **Weighted** | Edges have a cost | Road distances |
| **Cyclic / acyclic** | Has / has no loops | A **DAG** (directed acyclic graph) is used for task dependencies |

## Representing a graph

The **adjacency list** — a map from each node to its neighbours — is the most common choice:

::: code-group
```python [Python]
from collections import defaultdict

edges = [("A", "B"), ("A", "C"), ("B", "C"), ("B", "D"), ("C", "D"), ("D", "E")]

graph = defaultdict(list)
for u, v in edges:
    graph[u].append(v)
    graph[v].append(u)     # remove this line for a directed graph

print(dict(graph))
# {'A': ['B', 'C'], 'B': ['A', 'C', 'D'], 'C': ['A', 'B', 'D'], 'D': ['B', 'C', 'E'], 'E': ['D']}
```

```go [Go]
edges := [][2]string{{"A", "B"}, {"A", "C"}, {"B", "C"}, {"B", "D"}, {"C", "D"}, {"D", "E"}}

graph := map[string][]string{}
for _, e := range edges {
    u, v := e[0], e[1]
    graph[u] = append(graph[u], v)
    graph[v] = append(graph[v], u) // remove for a directed graph
}
```
:::

An **adjacency matrix** (`matrix[u][v] = 1` if connected) uses O(V²) memory, so it's only good for small or very dense graphs.

---

## Breadth-First Search (BFS)

BFS explores **level by level** using a **queue**: first all neighbours, then neighbours of neighbours, and so on.

```
Start at A:
level 0: A
level 1: B, C
level 2: D
level 3: E
```

Because it explores in order of distance, **BFS finds the shortest path in an unweighted graph**.

::: code-group
```python [Python]
from collections import deque

def bfs_shortest_path(graph, start, goal):
    parent = {start: None}
    q = deque([start])
    while q:
        node = q.popleft()
        if node == goal:
            break
        for nb in graph[node]:
            if nb not in parent:          # not visited yet
                parent[nb] = node
                q.append(nb)

    if goal not in parent:
        return None
    path = []
    while goal is not None:               # walk back from goal to start
        path.append(goal)
        goal = parent[goal]
    return path[::-1]

print(bfs_shortest_path(graph, "A", "E"))   # ['A', 'B', 'D', 'E']
```

```go [Go]
func bfsShortestPath(graph map[string][]string, start, goal string) []string {
    parent := map[string]string{start: ""}
    q := []string{start}
    for len(q) > 0 {
        node := q[0]
        q = q[1:]
        if node == goal {
            break
        }
        for _, nb := range graph[node] {
            if _, seen := parent[nb]; !seen {
                parent[nb] = node
                q = append(q, nb)
            }
        }
    }
    if _, ok := parent[goal]; !ok {
        return nil
    }
    var path []string
    for n := goal; n != ""; n = parent[n] {
        path = append(path, n)
    }
    slices.Reverse(path)
    return path
}
```
:::

::: warning Mark nodes visited when you **add** them to the queue
If you mark them when you remove them, the same node can be added many times.
:::

---

## Depth-First Search (DFS)

DFS goes **as deep as possible** down one path before backtracking. Use recursion (or an explicit stack).

::: code-group
```python [Python]
def dfs(graph, node, visited=None):
    if visited is None:
        visited = set()
    visited.add(node)
    print(node, end=" ")
    for nb in graph[node]:
        if nb not in visited:
            dfs(graph, nb, visited)
    return visited

dfs(graph, "A")   # A B C D E
```

```go [Go]
func dfs(graph map[string][]string, node string, visited map[string]bool) {
    visited[node] = true
    fmt.Print(node, " ")
    for _, nb := range graph[node] {
        if !visited[nb] {
            dfs(graph, nb, visited)
        }
    }
}

// dfs(graph, "A", map[string]bool{})
```
:::

### BFS vs DFS

| | BFS | DFS |
|---|---|---|
| Data structure | Queue | Stack / recursion |
| Shortest path (unweighted) | ✅ Yes | ❌ No |
| Memory | Can be large (whole level) | Proportional to depth |
| Good for | Shortest paths, levels, nearest X | Exploring everything, cycles, connected components, topological sort |

Both run in **O(V + E)** — every vertex and edge is processed once.

---

## Grids are graphs too

Many problems use a 2D grid where each cell connects to its 4 neighbours.

### Number of islands

Count groups of connected `1`s (land). Every time you find unvisited land, flood-fill the whole island with DFS.

::: code-group
```python [Python]
def num_islands(grid):
    rows, cols = len(grid), len(grid[0])

    def sink(r, c):
        if r < 0 or r >= rows or c < 0 or c >= cols or grid[r][c] != "1":
            return
        grid[r][c] = "0"                     # mark visited by sinking it
        sink(r + 1, c); sink(r - 1, c); sink(r, c + 1); sink(r, c - 1)

    count = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "1":
                count += 1
                sink(r, c)
    return count

grid = [list("11000"), list("11000"), list("00100"), list("00011")]
print(num_islands(grid))   # 3
```

```go [Go]
func numIslands(grid [][]byte) int {
    rows, cols := len(grid), len(grid[0])
    var sink func(r, c int)
    sink = func(r, c int) {
        if r < 0 || r >= rows || c < 0 || c >= cols || grid[r][c] != '1' {
            return
        }
        grid[r][c] = '0'
        sink(r+1, c)
        sink(r-1, c)
        sink(r, c+1)
        sink(r, c-1)
    }

    count := 0
    for r := range rows {
        for c := range cols {
            if grid[r][c] == '1' {
                count++
                sink(r, c)
            }
        }
    }
    return count
}
```
:::

---

## Topological sort

In a **DAG**, a topological order lists nodes so that every edge goes from earlier to later — e.g. an order to take courses so every prerequisite comes first.

**Kahn's algorithm:** repeatedly take nodes with no remaining prerequisites (in-degree 0).

::: code-group
```python [Python]
from collections import deque, defaultdict

def course_order(n, prereqs):
    """prereqs: list of (course, required_first)."""
    graph = defaultdict(list)
    indegree = [0] * n
    for course, first in prereqs:
        graph[first].append(course)
        indegree[course] += 1

    q = deque(i for i in range(n) if indegree[i] == 0)
    order = []
    while q:
        c = q.popleft()
        order.append(c)
        for nxt in graph[c]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                q.append(nxt)

    return order if len(order) == n else None   # None → there's a cycle

print(course_order(4, [(1, 0), (2, 0), (3, 1), (3, 2)]))   # [0, 1, 2, 3]
```

```go [Go]
func courseOrder(n int, prereqs [][2]int) []int {
    graph := make([][]int, n)
    indegree := make([]int, n)
    for _, p := range prereqs {
        course, first := p[0], p[1]
        graph[first] = append(graph[first], course)
        indegree[course]++
    }

    var q, order []int
    for i := range n {
        if indegree[i] == 0 {
            q = append(q, i)
        }
    }
    for len(q) > 0 {
        c := q[0]
        q = q[1:]
        order = append(order, c)
        for _, nxt := range graph[c] {
            indegree[nxt]--
            if indegree[nxt] == 0 {
                q = append(q, nxt)
            }
        }
    }
    if len(order) != n {
        return nil // cycle
    }
    return order
}
```
:::

Build tools, spreadsheet formulas and package managers (`go mod`, `pip`, `npm`) all use topological sorting.

## Exercises

1. **Flood fill:** change the colour of a connected region in an image grid.
2. **Rotting oranges:** each minute, rotten oranges rot their neighbours. How many minutes until all are rotten? (Multi-source BFS.)
3. **Clone graph:** deep-copy a graph using a map from old node → new node.
4. **Detect a cycle** in a directed graph using DFS with three colours (unvisited, in progress, done).
5. **Word ladder:** shortest transformation from `"hit"` to `"cog"` changing one letter at a time, using only dictionary words (BFS).
