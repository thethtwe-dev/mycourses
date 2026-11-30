# Trees & Binary Search Trees

A **tree** is a hierarchy of **nodes**. Each node has one parent (except the **root**) and any number of **children**. Nodes without children are **leaves**.

Trees are everywhere: folders on your disk, the HTML DOM, JSON, company org charts, database indexes, and the syntax tree a compiler builds from your code.

## Binary trees

In a **binary tree**, each node has at most **two** children: `left` and `right`.

```
          8          ← root
        ╱   ╲
       3     10
     ╱  ╲      ╲
    1    6      14
        ╱ ╲    ╱
       4   7  13     ← leaves: 1, 4, 7, 13
```

- **Depth** of a node: edges from the root to it.
- **Height** of the tree: the longest root-to-leaf path (here 3).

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

## Depth-first traversals

Recursion makes tree traversal short. The three orders differ only in **when** you visit the current node:

| Order | Visit | Result for the tree above |
|---|---|---|
| **Pre-order** | node → left → right | 8 3 1 6 4 7 10 14 13 |
| **In-order** | left → node → right | 1 3 4 6 7 8 10 13 14 ← sorted! |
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

Visit level by level using a **queue**:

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

## Classic recursive tree problems

Most tree problems follow one shape: **solve for the left subtree, solve for the right subtree, combine.**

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

## Binary Search Trees (BST)

A **BST** keeps this rule at **every** node:

> All values in the **left** subtree are **smaller**, all values in the **right** subtree are **larger**.

The tree above is a BST. That's why in-order traversal printed it sorted.

Searching works like binary search: go left if smaller, right if larger.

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

### Balanced vs unbalanced

| Operation | Balanced BST | Unbalanced (worst case) |
|---|---|---|
| Search / insert / delete | **O(log n)** | O(n) |

Inserting already-sorted data `1, 2, 3, 4, 5` creates a "tree" that is really a linked list:

```
1
 ╲
  2
   ╲
    3
     ╲
      4
```

**Self-balancing** trees (AVL trees, red-black trees, B-trees) rotate nodes to keep the height around log n. Databases use B-trees for their indexes; Java's `TreeMap` and C++'s `std::map` use red-black trees.

### Validate a BST

A common mistake is only checking each node against its direct children. Instead, pass down the allowed **range**:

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

## Exercises

1. **Path sum:** is there a root-to-leaf path whose values add up to `target`?
2. **Lowest common ancestor in a BST:** for two values, find the deepest node that has both in its subtree. (Use the BST rule!)
3. **Kth smallest in a BST:** use in-order traversal and stop at the k-th node.
4. **Diameter of a binary tree:** the longest path between any two nodes.
5. **Serialize / deserialize:** convert a tree to a string and back.
