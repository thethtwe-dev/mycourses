# Linked Lists

A **linked list** is a chain of **nodes**. Each node holds a value and a pointer to the next node.

```
 head
  │
  ▼
┌───┬───┐   ┌───┬───┐   ┌───┬───┐
│ 1 │ ●─┼──▶│ 2 │ ●─┼──▶│ 3 │ ╳ │   (╳ = None / nil)
└───┴───┘   └───┴───┘   └───┴───┘
```

## Array vs linked list

| Operation | Array | Linked list |
|---|---|---|
| Access `i`-th item | **O(1)** | O(n) — walk from head |
| Insert/delete at front | O(n) | **O(1)** |
| Insert/delete in middle (given the node) | O(n) | **O(1)** |
| Memory | Compact | Extra pointer per node |

In everyday Python and Go code, you'll rarely build linked lists — slices and lists are faster in practice thanks to CPU caching. But linked lists are the basis of queues, LRU caches, hash table buckets and graph adjacency lists, and they are **very** common in interviews because they test pointer handling.

## The node

::: code-group
```python [Python]
class Node:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

def build(values):
    head = None
    for v in reversed(values):
        head = Node(v, head)
    return head

def to_list(head):
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out

head = build([1, 2, 3])
print(to_list(head))   # [1, 2, 3]
```

```go [Go]
type Node struct {
    Val  int
    Next *Node
}

func build(values []int) *Node {
    var head *Node
    for i := len(values) - 1; i >= 0; i-- {
        head = &Node{Val: values[i], Next: head}
    }
    return head
}

func toSlice(head *Node) []int {
    var out []int
    for n := head; n != nil; n = n.Next {
        out = append(out, n.Val)
    }
    return out
}
```
:::

## Basic operations

::: code-group
```python [Python]
def push_front(head, val):        # O(1)
    return Node(val, head)

def insert_after(node, val):      # O(1)
    node.next = Node(val, node.next)

def delete_value(head, val):      # O(n)
    dummy = Node(0, head)         # dummy node avoids special-casing the head
    prev = dummy
    while prev.next:
        if prev.next.val == val:
            prev.next = prev.next.next   # skip over it
            break
        prev = prev.next
    return dummy.next
```

```go [Go]
func pushFront(head *Node, val int) *Node {
    return &Node{Val: val, Next: head}
}

func insertAfter(n *Node, val int) {
    n.Next = &Node{Val: val, Next: n.Next}
}

func deleteValue(head *Node, val int) *Node {
    dummy := &Node{Next: head}
    for prev := dummy; prev.Next != nil; prev = prev.Next {
        if prev.Next.Val == val {
            prev.Next = prev.Next.Next
            break
        }
    }
    return dummy.Next
}
```
:::

::: tip The dummy-node trick
Starting with a fake node before `head` means deleting the first node is no different from deleting any other. It removes a whole class of edge-case bugs.
:::

## Classic problems

### Reverse a linked list

Walk the list, flipping each `next` pointer backwards. Keep three pointers: `prev`, `curr`, `next`.

```
before:  1 → 2 → 3 → ╳
after:   ╳ ← 1 ← 2 ← 3
```

::: code-group
```python [Python]
def reverse(head):
    prev = None
    curr = head
    while curr:
        nxt = curr.next     # remember the rest
        curr.next = prev    # flip the pointer
        prev = curr         # move forward
        curr = nxt
    return prev             # new head

print(to_list(reverse(build([1, 2, 3, 4]))))   # [4, 3, 2, 1]
```

```go [Go]
func reverse(head *Node) *Node {
    var prev *Node
    curr := head
    for curr != nil {
        next := curr.Next
        curr.Next = prev
        prev = curr
        curr = next
    }
    return prev
}
```
:::

### Find the middle — fast & slow pointers

`slow` moves 1 step, `fast` moves 2. When `fast` reaches the end, `slow` is in the middle.

::: code-group
```python [Python]
def middle(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
    return slow

print(middle(build([1, 2, 3, 4, 5])).val)   # 3
```

```go [Go]
func middle(head *Node) *Node {
    slow, fast := head, head
    for fast != nil && fast.Next != nil {
        slow = slow.Next
        fast = fast.Next.Next
    }
    return slow
}
```
:::

### Detect a cycle

If a list loops back on itself, a fast pointer will eventually **lap** the slow one (Floyd's algorithm). O(n) time, O(1) memory.

::: code-group
```python [Python]
def has_cycle(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            return True
    return False
```

```go [Go]
func hasCycle(head *Node) bool {
    slow, fast := head, head
    for fast != nil && fast.Next != nil {
        slow, fast = slow.Next, fast.Next.Next
        if slow == fast {
            return true
        }
    }
    return false
}
```
:::

### Merge two sorted lists

::: code-group
```python [Python]
def merge(a, b):
    dummy = tail = Node(0)
    while a and b:
        if a.val <= b.val:
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a or b          # attach whatever is left
    return dummy.next

print(to_list(merge(build([1, 3, 5]), build([2, 4, 6]))))   # [1, 2, 3, 4, 5, 6]
```

```go [Go]
func merge(a, b *Node) *Node {
    dummy := &Node{}
    tail := dummy
    for a != nil && b != nil {
        if a.Val <= b.Val {
            tail.Next, a = a, a.Next
        } else {
            tail.Next, b = b, b.Next
        }
        tail = tail.Next
    }
    if a != nil {
        tail.Next = a
    } else {
        tail.Next = b
    }
    return dummy.Next
}
```
:::

## Doubly linked lists

Each node also points to the **previous** node, so you can remove any node in O(1) and walk in both directions. Python's `collections.deque` and Go's `container/list` are built on this idea.

```go
import "container/list"

l := list.New()
l.PushBack(1)
l.PushFront(0)
for e := l.Front(); e != nil; e = e.Next() {
    fmt.Println(e.Value)
}
```

## Exercises

1. **Remove the n-th node from the end** in one pass. (Hint: move one pointer `n` steps ahead first.)
2. **Palindrome linked list:** check if a list reads the same both ways in O(1) extra space. (Find middle → reverse second half → compare.)
3. **Intersection of two lists:** find the node where two lists join.
4. **LRU cache:** combine a hash map and a doubly linked list so `get` and `put` are both O(1).
