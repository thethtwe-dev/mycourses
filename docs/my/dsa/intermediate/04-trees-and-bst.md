# Tree နဲ့ Binary Search Tree များ

**Tree** ဆိုတာ **node** တွေရဲ့ အဆင့်ဆင့် ဖွဲ့စည်းပုံပါ။ Node တိုင်းမှာ parent တစ်ခု ရှိပြီး (**root** ကလွဲရင်) **child** ဘယ်နှခုမဆို ရှိနိုင်ပါတယ်။ Child မရှိတဲ့ node တွေက **leaf** တွေပါ။

Tree တွေက နေရာတိုင်းမှာ ရှိပါတယ်: disk ပေါ်က folder တွေ၊ HTML DOM၊ JSON၊ ကုမ္ပဏီ ဖွဲ့စည်းပုံဇယား၊ database index တွေနဲ့ compiler က ကိုယ့် code ကနေ ဆောက်တဲ့ syntax tree တွေပါ။

## Binary tree များ

**Binary tree** မှာ node တိုင်းမှာ child အများဆုံး **နှစ်ခု** ရှိပါတယ်: `left` နဲ့ `right`။

```
          8          ← root
        ╱   ╲
       3     10
     ╱  ╲      ╲
    1    6      14
        ╱ ╲    ╱
       4   7  13     ← leaves: 1, 4, 7, 13
```

- Node ရဲ့ **depth**: root ကနေ အဲဒီ node အထိ edge အရေအတွက်။
- Tree ရဲ့ **height**: root ကနေ leaf အထိ အရှည်ဆုံး လမ်းကြောင်း (ဒီမှာ 3)။

::: code-group
```python [Python]
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

root = TreeNode(8,
    TreeNode(3, TreeNode(1), TreeNode(6, TreeNode(4), TreeNode(7))),
    TreeNode(10, None, TreeNode(14, TreeNode(13))),
)
```

```go [Go]
type TreeNode struct {
    Val         int
    Left, Right *TreeNode
}

root := &TreeNode{Val: 8,
    Left: &TreeNode{Val: 3,
        Left:  &TreeNode{Val: 1},
        Right: &TreeNode{Val: 6, Left: &TreeNode{Val: 4}, Right: &TreeNode{Val: 7}},
    },
    Right: &TreeNode{Val: 10,
        Right: &TreeNode{Val: 14, Left: &TreeNode{Val: 13}},
    },
}
```
:::

## Depth-first traversal များ

Recursion က tree traversal ကို တိုစေပါတယ်။ အစဉ် သုံးမျိုးက လက်ရှိ node ကို **ဘယ်အချိန်** ဝင်ကြည့်လဲ ဆိုတာမှာပဲ ကွာပါတယ်:

| အစဉ် | ဝင်ကြည့်ပုံ | အပေါ်က tree အတွက် ရလဒ် |
|---|---|---|
| **Pre-order** | node → left → right | 8 3 1 6 4 7 10 14 13 |
| **In-order** | left → node → right | 1 3 4 6 7 8 10 13 14 ← စီပြီးသား! |
| **Post-order** | left → right → node | 1 4 7 6 3 13 14 10 8 |

::: code-group
```python [Python]
def inorder(node, out):
    if node is None:
        return
    inorder(node.left, out)
    out.append(node.val)
    inorder(node.right, out)

result = []
inorder(root, result)
print(result)   # [1, 3, 4, 6, 7, 8, 10, 13, 14]
```

```go [Go]
func inorder(n *TreeNode, out *[]int) {
    if n == nil {
        return
    }
    inorder(n.Left, out)
    *out = append(*out, n.Val)
    inorder(n.Right, out)
}

var result []int
inorder(root, &result)
```
:::

## Breadth-first traversal (level order)

**Queue** ကိုသုံးပြီး level တစ်ခုချင်းစီ ဝင်ကြည့်ပါ:

::: code-group
```python [Python]
from collections import deque

def level_order(root):
    if not root:
        return []
    levels, q = [], deque([root])
    while q:
        level = []
        for _ in range(len(q)):          # everything currently in q is one level
            node = q.popleft()
            level.append(node.val)
            if node.left:
                q.append(node.left)
            if node.right:
                q.append(node.right)
        levels.append(level)
    return levels

print(level_order(root))   # [[8], [3, 10], [1, 6, 14], [4, 7, 13]]
```

```go [Go]
func levelOrder(root *TreeNode) [][]int {
    if root == nil {
        return nil
    }
    var levels [][]int
    q := []*TreeNode{root}
    for len(q) > 0 {
        var level []int
        size := len(q)
        for range size {
            n := q[0]
            q = q[1:]
            level = append(level, n.Val)
            if n.Left != nil {
                q = append(q, n.Left)
            }
            if n.Right != nil {
                q = append(q, n.Right)
            }
        }
        levels = append(levels, level)
    }
    return levels
}
```
:::

## ဂန္ထဝင် recursive tree ပြဿနာများ

Tree ပြဿနာ အများစုက ပုံစံ တစ်ခုတည်းကို လိုက်ပါတယ်: **ဘယ် subtree အတွက် ဖြေ၊ ညာ subtree အတွက် ဖြေ၊ ပေါင်း။**

::: code-group
```python [Python]
def height(node):            # number of NODES on the longest path (4 for our tree)
    if node is None:
        return 0
    return 1 + max(height(node.left), height(node.right))

def count_nodes(node):
    if node is None:
        return 0
    return 1 + count_nodes(node.left) + count_nodes(node.right)

def invert(node):                      # mirror the tree
    if node:
        node.left, node.right = invert(node.right), invert(node.left)
    return node

def is_same(a, b):
    if not a or not b:
        return a is b
    return a.val == b.val and is_same(a.left, b.left) and is_same(a.right, b.right)
```

```go [Go]
func height(n *TreeNode) int {
    if n == nil {
        return 0
    }
    return 1 + max(height(n.Left), height(n.Right))
}

func countNodes(n *TreeNode) int {
    if n == nil {
        return 0
    }
    return 1 + countNodes(n.Left) + countNodes(n.Right)
}

func invert(n *TreeNode) *TreeNode {
    if n != nil {
        n.Left, n.Right = invert(n.Right), invert(n.Left)
    }
    return n
}
```
:::

---

## Binary Search Tree (BST) များ

**BST** က node **တိုင်း** မှာ ဒီစည်းမျဉ်းကို ထိန်းထားပါတယ်:

> **ဘယ်** subtree ထဲက value အားလုံးက **ပိုသေး** ပြီး **ညာ** subtree ထဲက value အားလုံးက **ပိုကြီး** ပါတယ်။

အပေါ်က tree က BST ပါ။ ဒါကြောင့် in-order traversal က စီပြီးသား ထုတ်ပေးတာပါ။

ရှာတာက binary search လိုပဲ အလုပ်လုပ်ပါတယ်: ပိုသေးရင် ဘယ်ကို၊ ပိုကြီးရင် ညာကို သွားပါ။

::: code-group
```python [Python]
class BST:
    def __init__(self):
        self.root = None

    def insert(self, val):
        self.root = self._insert(self.root, val)

    def _insert(self, node, val):
        if node is None:
            return TreeNode(val)
        if val < node.val:
            node.left = self._insert(node.left, val)
        elif val > node.val:
            node.right = self._insert(node.right, val)
        return node                       # duplicates ignored

    def contains(self, val):
        node = self.root
        while node:
            if val == node.val:
                return True
            node = node.left if val < node.val else node.right
        return False

    def min(self):
        node = self.root
        while node.left:
            node = node.left
        return node.val


t = BST()
for v in [8, 3, 10, 1, 6, 14, 4, 7, 13]:
    t.insert(v)
print(t.contains(6), t.contains(5), t.min())   # True False 1
```

```go [Go]
type BST struct{ root *TreeNode }

func (t *BST) Insert(val int) { t.root = insert(t.root, val) }

func insert(n *TreeNode, val int) *TreeNode {
    if n == nil {
        return &TreeNode{Val: val}
    }
    if val < n.Val {
        n.Left = insert(n.Left, val)
    } else if val > n.Val {
        n.Right = insert(n.Right, val)
    }
    return n
}

func (t *BST) Contains(val int) bool {
    for n := t.root; n != nil; {
        switch {
        case val == n.Val:
            return true
        case val < n.Val:
            n = n.Left
        default:
            n = n.Right
        }
    }
    return false
}
```
:::

### Balanced နဲ့ unbalanced

| Operation | Balanced BST | Unbalanced (အဆိုးဆုံး) |
|---|---|---|
| ရှာ / ထည့် / ဖျက် | **O(log n)** | O(n) |

စီပြီးသား data `1, 2, 3, 4, 5` ကို ထည့်ရင် တကယ်တော့ linked list ဖြစ်နေတဲ့ "tree" တစ်ခု ရပါတယ်:

```
1
 ╲
  2
   ╲
    3
     ╲
      4
```

**Self-balancing** tree တွေ (AVL tree၊ red-black tree၊ B-tree) က height ကို log n လောက်မှာ ထိန်းထားဖို့ node တွေကို လှည့် (rotate) ပါတယ်။ Database တွေက index တွေအတွက် B-tree ကို သုံးပြီး Java ရဲ့ `TreeMap` နဲ့ C++ ရဲ့ `std::map` က red-black tree ကို သုံးပါတယ်။

### BST ကို validate လုပ်ခြင်း

အဖြစ်များတဲ့ အမှားက node တစ်ခုချင်းကို သူ့ တိုက်ရိုက် child တွေနဲ့ပဲ စစ်တာပါ။ အဲဒီအစား ခွင့်ပြုထားတဲ့ **အပိုင်းအခြား** ကို အောက်ကို ပေးပို့ပါ:

::: code-group
```python [Python]
def is_valid_bst(node, low=float("-inf"), high=float("inf")):
    if node is None:
        return True
    if not (low < node.val < high):
        return False
    return (is_valid_bst(node.left, low, node.val) and
            is_valid_bst(node.right, node.val, high))
```

```go [Go]
func isValidBST(n *TreeNode, low, high int) bool {
    if n == nil {
        return true
    }
    if n.Val <= low || n.Val >= high {
        return false
    }
    return isValidBST(n.Left, low, n.Val) && isValidBST(n.Right, n.Val, high)
}

// isValidBST(root, math.MinInt, math.MaxInt)
```
:::

## လေ့ကျင့်ခန်းများ

1. **Path sum:** value တွေ ပေါင်းလိုက်ရင် `target` ရတဲ့ root-to-leaf လမ်းကြောင်း ရှိလား?
2. **BST ထဲက lowest common ancestor:** value နှစ်ခုအတွက် နှစ်ခုလုံးကို သူ့ subtree ထဲမှာ ပါတဲ့ အနက်ဆုံး node ကို ရှာပါ။ (BST စည်းမျဉ်းကို သုံးပါ!)
3. **BST ထဲက k ခုမြောက် အငယ်ဆုံး:** in-order traversal ကိုသုံးပြီး k ခုမြောက် node မှာ ရပ်ပါ။
4. **Binary tree ရဲ့ diameter:** ဘယ် node နှစ်ခုကြားမဆို အရှည်ဆုံး လမ်းကြောင်း။
5. **Serialize / deserialize:** tree ကို string အဖြစ် ပြောင်းပြီး ပြန်ပြောင်းပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

:::: details အဖြေ ၁ — Path sum
::: code-group
```python [Python]
def has_path_sum(node, target):
    if node is None:
        return False
    if node.left is None and node.right is None:       # leaf
        return node.val == target
    remaining = target - node.val
    return has_path_sum(node.left, remaining) or has_path_sum(node.right, remaining)

assert has_path_sum(root, 8 + 3 + 6 + 7)       # 24
assert not has_path_sum(root, 100)
```

```go [Go]
func hasPathSum(n *TreeNode, target int) bool {
    if n == nil {
        return false
    }
    if n.Left == nil && n.Right == nil {
        return n.Val == target
    }
    rest := target - n.Val
    return hasPathSum(n.Left, rest) || hasPathSum(n.Right, rest)
}
```
:::
::::

:::: details အဖြေ ၂ — BST ထဲက lowest common ancestor
::: code-group
```python [Python]
def lca_bst(node, a, b):
    while node:
        if a < node.val and b < node.val:
            node = node.left          # both are on the left
        elif a > node.val and b > node.val:
            node = node.right         # both are on the right
        else:
            return node               # they split here (or one of them IS this node)

assert lca_bst(root, 4, 7).val == 6
assert lca_bst(root, 1, 13).val == 8
```

```go [Go]
func lcaBST(n *TreeNode, a, b int) *TreeNode {
    for n != nil {
        switch {
        case a < n.Val && b < n.Val:
            n = n.Left
        case a > n.Val && b > n.Val:
            n = n.Right
        default:
            return n
        }
    }
    return nil
}
```
:::
O(height) — tree တစ်ခုလုံးကို ရှာစရာ မလိုပါဘူး။
::::

:::: details အဖြေ ၃ — BST ထဲက k ခုမြောက် အငယ်ဆုံး
::: code-group
```python [Python]
def kth_smallest(root, k):
    stack, node = [], root
    while stack or node:
        while node:                   # go as far left as possible
            stack.append(node)
            node = node.left
        node = stack.pop()
        k -= 1
        if k == 0:
            return node.val           # stop early — no need to visit everything
        node = node.right

assert kth_smallest(root, 1) == 1
assert kth_smallest(root, 4) == 6
```

```go [Go]
func kthSmallest(root *TreeNode, k int) int {
    var stack []*TreeNode
    n := root
    for n != nil || len(stack) > 0 {
        for n != nil {
            stack = append(stack, n)
            n = n.Left
        }
        n = stack[len(stack)-1]
        stack = stack[:len(stack)-1]
        k--
        if k == 0 {
            return n.Val
        }
        n = n.Right
    }
    return -1
}
```
:::
::::

:::: details အဖြေ ၄ — Binary tree ရဲ့ diameter
::: code-group
```python [Python]
def diameter(root):
    best = 0
    def depth(node):                  # returns height in nodes
        nonlocal best
        if node is None:
            return 0
        left, right = depth(node.left), depth(node.right)
        best = max(best, left + right)   # longest path THROUGH this node, in edges
        return 1 + max(left, right)
    depth(root)
    return best

assert diameter(root) == 6            # 4 → 6 → 3 → 8 → 10 → 14 → 13
```

```go [Go]
func diameter(root *TreeNode) int {
    best := 0
    var depth func(*TreeNode) int
    depth = func(n *TreeNode) int {
        if n == nil {
            return 0
        }
        l, r := depth(n.Left), depth(n.Right)
        best = max(best, l+r)
        return 1 + max(l, r)
    }
    depth(root)
    return best
}
```
:::
::::

:::: details အဖြေ ၅ — Serialize / deserialize
::: code-group
```python [Python]
def serialize(node):
    if node is None:
        return "#"
    return f"{node.val},{serialize(node.left)},{serialize(node.right)}"   # pre-order

def deserialize(data):
    values = iter(data.split(","))
    def build():
        v = next(values)
        if v == "#":
            return None
        return TreeNode(int(v), build(), build())
    return build()

s = serialize(root)
assert serialize(deserialize(s)) == s
```

```go [Go]
func serialize(n *TreeNode) string {
    if n == nil {
        return "#"
    }
    return fmt.Sprintf("%d,%s,%s", n.Val, serialize(n.Left), serialize(n.Right))
}

func deserialize(data string) *TreeNode {
    vals := strings.Split(data, ",")
    i := 0
    var build func() *TreeNode
    build = func() *TreeNode {
        v := vals[i]
        i++
        if v == "#" {
            return nil
        }
        n, _ := strconv.Atoi(v)
        return &TreeNode{Val: n, Left: build(), Right: build()}
    }
    return build()
}
```
:::
ဗလာ child တွေအတွက် `#` အမှတ်အသားတွေက pre-order string ကို အဓိပ္ပာယ် တစ်မျိုးတည်းပဲ ထွက်အောင် လုပ်ပေးပါတယ်။
::::
