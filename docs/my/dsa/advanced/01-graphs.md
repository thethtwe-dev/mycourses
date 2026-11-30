# Graph များ: BFS နဲ့ DFS

**Graph** ဆိုတာ **edge** တွေနဲ့ ချိတ်ဆက်ထားတဲ့ **node** (vertex) တွေရဲ့ အစုအဝေးပါ။ Tree တွေက graph ရဲ့ အထူးအမျိုးအစား တစ်ခုပါ။ Graph တွေက network အမျိုးမျိုးကို model လုပ်ပါတယ်: လမ်းမြေပုံ၊ social network၊ web link၊ course ကြိုတင်လိုအပ်ချက်၊ package dependency စတာတွေပါ။

```
  A ─── B
  │   ╱ │
  │  ╱  │
  C ─── D ─── E
```

## Graph အမျိုးအစားများ

| အမျိုးအစား | အဓိပ္ပာယ် | ဥပမာ |
|---|---|---|
| **Undirected** | Edge တွေက နှစ်ဖက်သွား | Facebook သူငယ်ချင်းဆက်ဆံရေး |
| **Directed** | Edge တွေမှာ ဦးတည်ရာ ရှိ (A → B) | Twitter follow၊ web link |
| **Weighted** | Edge တွေမှာ ကုန်ကျစရိတ် ရှိ | လမ်းအကွာအဝေး |
| **Cyclic / acyclic** | ကွင်းပတ် ရှိ / မရှိ | **DAG** (directed acyclic graph) ကို task dependency တွေအတွက် သုံး |

## Graph ကို ကိုယ်စားပြုခြင်း

**Adjacency list** — node တစ်ခုချင်းကနေ သူ့အိမ်နီးချင်းတွေဆီ map — က အအသုံးအများဆုံး ရွေးချယ်မှုပါ:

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

**Adjacency matrix** (ချိတ်ဆက်ထားရင် `matrix[u][v] = 1`) က memory O(V²) သုံးတာမို့ graph သေးသေး ဒါမှမဟုတ် အရမ်းသိပ်သည်းတဲ့ graph တွေအတွက်ပဲ ကောင်းပါတယ်။

---

## Breadth-First Search (BFS)

BFS က **queue** ကိုသုံးပြီး **level အလိုက်** စူးစမ်းပါတယ်: အိမ်နီးချင်း အားလုံးကို အရင်၊ ပြီးမှ အိမ်နီးချင်းရဲ့ အိမ်နီးချင်းတွေ စသဖြင့်ပါ။

```
Start at A:
level 0: A
level 1: B, C
level 2: D
level 3: E
```

အကွာအဝေး အစဉ်အတိုင်း စူးစမ်းတာမို့ **BFS က weight မရှိတဲ့ graph ထဲမှာ အတိုဆုံး လမ်းကြောင်းကို ရှာပေးပါတယ်**။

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

::: warning Node တွေကို queue ထဲ **ထည့်တဲ့အခါ** visited လို့ မှတ်ပါ
ထုတ်တဲ့အခါမှ မှတ်ရင် node တစ်ခုတည်းကို အကြိမ်ကြိမ် ထည့်မိနိုင်ပါတယ်။
:::

---

## Depth-First Search (DFS)

DFS က နောက်ပြန်မလှည့်ခင် လမ်းကြောင်းတစ်ခုတည်းအတိုင်း **တတ်နိုင်သမျှ နက်နက်** သွားပါတယ်။ Recursion (ဒါမှမဟုတ် stack ကို ကိုယ်တိုင်) သုံးပါ။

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

### BFS နဲ့ DFS

| | BFS | DFS |
|---|---|---|
| Data structure | Queue | Stack / recursion |
| အတိုဆုံး လမ်းကြောင်း (weight မရှိ) | ✅ ရ | ❌ မရ |
| Memory | များနိုင် (level တစ်ခုလုံး) | အနက်နဲ့ အချိုးကျ |
| သင့်တော်တာ | အတိုဆုံး လမ်းကြောင်း၊ level များ၊ အနီးဆုံး X | အားလုံးကို စူးစမ်းခြင်း၊ cycle၊ connected component၊ topological sort |

နှစ်ခုလုံးက **O(V + E)** နဲ့ run ပါတယ် — vertex နဲ့ edge တိုင်းကို တစ်ခါပဲ ကိုင်တွယ်ပါတယ်။

---

## Grid တွေလည်း graph တွေပါ

ပြဿနာ အများကြီးက cell တစ်ခုချင်းစီက အိမ်နီးချင်း ၄ ခုနဲ့ ချိတ်ထားတဲ့ 2D grid ကို သုံးပါတယ်။

### ကျွန်း အရေအတွက်

ချိတ်ဆက်နေတဲ့ `1` (ကုန်းမြေ) အုပ်စုတွေကို ရေတွက်ပါ။ မရောက်ဖူးသေးတဲ့ ကုန်းမြေကို တွေ့တိုင်း DFS နဲ့ ကျွန်းတစ်ခုလုံးကို flood-fill လုပ်ပါ။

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

**DAG** မှာ topological order က edge တိုင်း စောတဲ့ node ကနေ နောက်ကျတဲ့ node ဆီ သွားအောင် node တွေကို စီပါတယ် — ဥပမာ ကြိုတင်လိုအပ်ချက် တိုင်း အရင်လာအောင် course တွေ တက်ရမယ့် အစဉ်။

**Kahn's algorithm:** ကျန်နေတဲ့ ကြိုတင်လိုအပ်ချက် မရှိတော့တဲ့ node တွေ (in-degree 0) ကို ထပ်ခါထပ်ခါ ယူပါ။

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

Build tool တွေ၊ spreadsheet formula တွေနဲ့ package manager တွေ (`go mod`, `pip`, `npm`) အားလုံးက topological sorting ကို သုံးပါတယ်။

## လေ့ကျင့်ခန်းများ

1. **Flood fill:** image grid ထဲက ချိတ်ဆက်နေတဲ့ ဒေသတစ်ခုရဲ့ အရောင်ကို ပြောင်းပါ။
2. **Rotting oranges:** တစ်မိနစ်တိုင်း ပုပ်နေတဲ့ လိမ္မော်သီးတွေက အိမ်နီးချင်းတွေကို ပုပ်စေပါတယ်။ အားလုံး ပုပ်ဖို့ ဘယ်နှမိနစ် ကြာလဲ? (Multi-source BFS။)
3. **Clone graph:** node အဟောင်း → node အသစ် map ကိုသုံးပြီး graph ကို deep-copy လုပ်ပါ။
4. Directed graph ထဲမှာ အရောင်သုံးမျိုး (မရောက်ဖူးသေး၊ လုပ်ဆဲ၊ ပြီးပြီ) နဲ့ DFS ကိုသုံးပြီး **cycle ကို ရှာပါ**။
5. **Word ladder:** dictionary စကားလုံးတွေကိုပဲ သုံးပြီး တစ်ကြိမ်မှာ စာလုံးတစ်လုံးစီ ပြောင်းကာ `"hit"` ကနေ `"cog"` ကို အတိုဆုံး ပြောင်းနည်း (BFS)။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

:::: details အဖြေ ၁ — Flood fill
::: code-group
```python [Python]
def flood_fill(image, sr, sc, new_color):
    old = image[sr][sc]
    if old == new_color:
        return image                      # nothing to do (and avoids infinite recursion)
    rows, cols = len(image), len(image[0])

    def fill(r, c):
        if 0 <= r < rows and 0 <= c < cols and image[r][c] == old:
            image[r][c] = new_color
            fill(r + 1, c); fill(r - 1, c); fill(r, c + 1); fill(r, c - 1)

    fill(sr, sc)
    return image

assert flood_fill([[1, 1, 1], [1, 1, 0], [1, 0, 1]], 1, 1, 2) == [[2, 2, 2], [2, 2, 0], [2, 0, 1]]
```

```go [Go]
func floodFill(img [][]int, sr, sc, color int) [][]int {
    old := img[sr][sc]
    if old == color {
        return img
    }
    var fill func(r, c int)
    fill = func(r, c int) {
        if r < 0 || r >= len(img) || c < 0 || c >= len(img[0]) || img[r][c] != old {
            return
        }
        img[r][c] = color
        fill(r+1, c)
        fill(r-1, c)
        fill(r, c+1)
        fill(r, c-1)
    }
    fill(sr, sc)
    return img
}
```
:::
::::

:::: details အဖြေ ၂ — Rotting oranges
::: code-group
```python [Python]
from collections import deque

def oranges_rotting(grid):
    rows, cols = len(grid), len(grid[0])
    q = deque()
    fresh = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 2:
                q.append((r, c))          # every rotten orange starts the BFS together
            elif grid[r][c] == 1:
                fresh += 1

    minutes = 0
    while q and fresh:
        for _ in range(len(q)):           # one BFS level = one minute
            r, c = q.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1:
                    grid[nr][nc] = 2
                    fresh -= 1
                    q.append((nr, nc))
        minutes += 1
    return minutes if fresh == 0 else -1

assert oranges_rotting([[2, 1, 1], [1, 1, 0], [0, 1, 1]]) == 4
assert oranges_rotting([[2, 1, 1], [0, 1, 1], [1, 0, 1]]) == -1
```

```go [Go]
func orangesRotting(grid [][]int) int {
    rows, cols := len(grid), len(grid[0])
    var q [][2]int
    fresh := 0
    for r := range rows {
        for c := range cols {
            switch grid[r][c] {
            case 2:
                q = append(q, [2]int{r, c})
            case 1:
                fresh++
            }
        }
    }
    dirs := [][2]int{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}
    minutes := 0
    for len(q) > 0 && fresh > 0 {
        var next [][2]int
        for _, p := range q {
            for _, d := range dirs {
                r, c := p[0]+d[0], p[1]+d[1]
                if r >= 0 && r < rows && c >= 0 && c < cols && grid[r][c] == 1 {
                    grid[r][c] = 2
                    fresh--
                    next = append(next, [2]int{r, c})
                }
            }
        }
        q = next
        minutes++
    }
    if fresh > 0 {
        return -1
    }
    return minutes
}
```
:::
::::

:::: details အဖြေ ၃ — Clone graph
::: code-group
```python [Python]
class GNode:
    def __init__(self, val, neighbors=None):
        self.val = val
        self.neighbors = neighbors or []

def clone_graph(node):
    copies = {}                           # original → copy (also our "visited" set)
    def dfs(n):
        if n in copies:
            return copies[n]
        copy = GNode(n.val)
        copies[n] = copy                  # register BEFORE visiting neighbours (handles cycles)
        copy.neighbors = [dfs(nb) for nb in n.neighbors]
        return copy
    return dfs(node) if node else None

a, b, c = GNode(1), GNode(2), GNode(3)
a.neighbors, b.neighbors, c.neighbors = [b, c], [a, c], [a, b]
a2 = clone_graph(a)
assert a2 is not a and a2.val == 1 and {n.val for n in a2.neighbors} == {2, 3}
assert a2.neighbors[0].neighbors[0] is a2      # the cycle is preserved in the copy
```

```go [Go]
type GNode struct {
    Val       int
    Neighbors []*GNode
}

func cloneGraph(node *GNode) *GNode {
    copies := map[*GNode]*GNode{}
    var dfs func(*GNode) *GNode
    dfs = func(n *GNode) *GNode {
        if c, ok := copies[n]; ok {
            return c
        }
        c := &GNode{Val: n.Val}
        copies[n] = c
        for _, nb := range n.Neighbors {
            c.Neighbors = append(c.Neighbors, dfs(nb))
        }
        return c
    }
    if node == nil {
        return nil
    }
    return dfs(node)
}
```
:::
::::

:::: details အဖြေ ၄ — Directed graph ထဲမှာ cycle ရှာခြင်း
::: code-group
```python [Python]
WHITE, GRAY, BLACK = 0, 1, 2        # unvisited, on the current path, finished

def has_cycle(graph):
    color = {node: WHITE for node in graph}

    def dfs(u):
        color[u] = GRAY
        for v in graph.get(u, []):
            if color.get(v, WHITE) == GRAY:
                return True                    # back edge → cycle
            if color.get(v, WHITE) == WHITE and dfs(v):
                return True
        color[u] = BLACK
        return False

    return any(color[n] == WHITE and dfs(n) for n in graph)

assert not has_cycle({"a": ["b"], "b": ["c"], "c": []})
assert has_cycle({"a": ["b"], "b": ["c"], "c": ["a"]})
```

```go [Go]
func hasCycle(graph map[string][]string) bool {
    const (
        white = iota
        gray
        black
    )
    color := map[string]int{}
    var dfs func(string) bool
    dfs = func(u string) bool {
        color[u] = gray
        for _, v := range graph[u] {
            if color[v] == gray {
                return true
            }
            if color[v] == white && dfs(v) {
                return true
            }
        }
        color[u] = black
        return false
    }
    for n := range graph {
        if color[n] == white && dfs(n) {
            return true
        }
    }
    return false
}
```
:::
**Gray** node က လက်ရှိ DFS လမ်းကြောင်းပေါ်မှာ ရှိနေဆဲပါ။ အဲဒါကို ထပ်ရောက်ရင် ပြန်ပတ်လာပြီလို့ ဆိုလိုပါတယ်။
::::

:::: details အဖြေ ၅ — Word ladder
::: code-group
```python [Python]
from collections import deque
import string

def ladder_length(begin, end, words):
    words = set(words)
    if end not in words:
        return 0
    q = deque([(begin, 1)])
    seen = {begin}
    while q:
        word, steps = q.popleft()
        if word == end:
            return steps
        for i in range(len(word)):
            for ch in string.ascii_lowercase:
                nxt = word[:i] + ch + word[i + 1:]
                if nxt in words and nxt not in seen:
                    seen.add(nxt)
                    q.append((nxt, steps + 1))
    return 0

assert ladder_length("hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"]) == 5
# hit → hot → dot → dog → cog
```

```go [Go]
func ladderLength(begin, end string, wordList []string) int {
    words := map[string]bool{}
    for _, w := range wordList {
        words[w] = true
    }
    if !words[end] {
        return 0
    }
    type state struct {
        word  string
        steps int
    }
    q := []state{{begin, 1}}
    seen := map[string]bool{begin: true}
    for len(q) > 0 {
        cur := q[0]
        q = q[1:]
        if cur.word == end {
            return cur.steps
        }
        b := []byte(cur.word)
        for i := range b {
            orig := b[i]
            for ch := byte('a'); ch <= 'z'; ch++ {
                b[i] = ch
                nxt := string(b)
                if words[nxt] && !seen[nxt] {
                    seen[nxt] = true
                    q = append(q, state{nxt, cur.steps + 1})
                }
            }
            b[i] = orig
        }
    }
    return 0
}
```
:::
စကားလုံးတိုင်းက node တစ်ခုဖြစ်ပြီး စာလုံးတစ်လုံးပဲ ကွာတဲ့ စကားလုံးတွေကို ချိတ်ထားပါတယ်။ BFS က အတိုဆုံး ကွင်းဆက်ကို ရှာပေးပါတယ်။
::::
