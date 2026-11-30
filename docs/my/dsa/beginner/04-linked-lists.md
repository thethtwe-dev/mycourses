# Linked List များ

**Linked list** ဆိုတာ **node** တွေရဲ့ ကွင်းဆက်ပါ။ Node တစ်ခုချင်းစီမှာ value တစ်ခုနဲ့ နောက် node ကို ညွှန်တဲ့ pointer ပါပါတယ်။

```
 head
  │
  ▼
┌───┬───┐   ┌───┬───┐   ┌───┬───┐
│ 1 │ ●─┼──▶│ 2 │ ●─┼──▶│ 3 │ ╳ │   (╳ = None / nil)
└───┴───┘   └───┴───┘   └───┴───┘
```

## Array နဲ့ linked list နှိုင်းယှဉ်ချက်

| Operation | Array | Linked list |
|---|---|---|
| `i` ခုမြောက် item ကို ယူခြင်း | **O(1)** | O(n) — head ကနေ လျှောက်ရ |
| ရှေ့ဆုံးမှာ ထည့်/ဖျက်ခြင်း | O(n) | **O(1)** |
| အလယ်မှာ ထည့်/ဖျက်ခြင်း (node ပေးထားရင်) | O(n) | **O(1)** |
| Memory | ကျစ်လစ် | Node တိုင်းမှာ pointer အပို |

နေ့စဉ် Python နဲ့ Go code မှာ linked list ဆောက်ရတာ ရှားပါတယ် — CPU caching ကြောင့် slice နဲ့ list တွေက လက်တွေ့မှာ ပိုမြန်ပါတယ်။ ဒါပေမဲ့ linked list တွေက queue၊ LRU cache၊ hash table bucket နဲ့ graph adjacency list တွေရဲ့ အခြေခံ ဖြစ်ပြီး pointer ကိုင်တွယ်ပုံကို စစ်တာမို့ interview တွေမှာ **အရမ်း** အဖြစ်များပါတယ်။

## Node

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

## အခြေခံ operation များ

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

::: tip Dummy-node လှည့်ကွက်
`head` ရှေ့မှာ node အတု တစ်ခုနဲ့ စလိုက်ရင် ပထမ node ကို ဖျက်တာက တခြား node ကို ဖျက်တာနဲ့ မကွာတော့ပါဘူး။ Edge case bug အမျိုးအစား တစ်ခုလုံးကို ဖယ်ရှားပေးပါတယ်။
:::

## ဂန္ထဝင် ပြဿနာများ

### Linked list ကို ပြောင်းပြန်လှန်ခြင်း

List ကို လျှောက်သွားရင်း `next` pointer တစ်ခုချင်းကို နောက်ပြန်လှည့်ပါ။ Pointer သုံးခု ထားပါ: `prev`, `curr`, `next`။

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

### အလယ်ကို ရှာခြင်း — မြန်တဲ့ pointer နဲ့ နှေးတဲ့ pointer

`slow` က ၁ လှမ်း၊ `fast` က ၂ လှမ်း ရွေ့ပါတယ်။ `fast` အဆုံးရောက်တဲ့အခါ `slow` က အလယ်မှာ ရှိနေပါတယ်။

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

### Cycle ကို ရှာဖွေခြင်း

List က သူ့ကိုယ်သူ ပြန်ပတ်နေရင် မြန်တဲ့ pointer က နောက်ဆုံးမှာ နှေးတဲ့ pointer ကို **တစ်ပတ်မှီ** သွားပါလိမ့်မယ် (Floyd's algorithm)။ O(n) time၊ O(1) memory။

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

### စီထားတဲ့ list နှစ်ခုကို ပေါင်းခြင်း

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

## Doubly linked list များ

Node တစ်ခုချင်းစီက **ရှေ့** node ကိုလည်း ညွှန်တာမို့ ဘယ် node ကိုမဆို O(1) နဲ့ ဖယ်လို့ရပြီး ဦးတည်ရာ နှစ်ဖက်လုံး လျှောက်လို့ ရပါတယ်။ Python ရဲ့ `collections.deque` နဲ့ Go ရဲ့ `container/list` ကို ဒီအယူအဆပေါ်မှာ တည်ဆောက်ထားပါတယ်။

```go
import "container/list"

l := list.New()
l.PushBack(1)
l.PushFront(0)
for e := l.Front(); e != nil; e = e.Next() {
    fmt.Println(e.Value)
}
```

## လေ့ကျင့်ခန်းများ

1. **နောက်ဆုံးကနေ n ခုမြောက် node ကို ဖယ်ခြင်း** ကို တစ်ပတ်တည်းနဲ့ လုပ်ပါ။ (အရိပ်အမြွက်: pointer တစ်ခုကို `n` လှမ်း အရင်ရွှေ့ထားပါ။)
2. **Palindrome linked list:** list က နှစ်ဖက်လုံးက ဖတ်ရင် တူမတူ အပို space O(1) နဲ့ စစ်ပါ။ (အလယ်ရှာ → နောက်တစ်ဝက်ကို ပြောင်းပြန်လှန် → နှိုင်းယှဉ်။)
3. **List နှစ်ခုရဲ့ ဆုံရာ:** list နှစ်ခု ဆုံသွားတဲ့ node ကို ရှာပါ။
4. **LRU cache:** `get` နဲ့ `put` နှစ်ခုလုံး O(1) ဖြစ်အောင် hash map နဲ့ doubly linked list ကို ပေါင်းပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

:::: details အဖြေ ၁ — နောက်ဆုံးကနေ n ခုမြောက် node ကို ဖယ်ခြင်း
::: code-group
```python [Python]
def remove_nth_from_end(head, n):
    dummy = Node(0, head)
    fast = slow = dummy
    for _ in range(n):                   # fast gets an n-node head start
        fast = fast.next
    while fast.next:
        fast, slow = fast.next, slow.next
    slow.next = slow.next.next           # slow is just before the target
    return dummy.next

assert to_list(remove_nth_from_end(build([1, 2, 3, 4, 5]), 2)) == [1, 2, 3, 5]
assert to_list(remove_nth_from_end(build([1]), 1)) == []
```

```go [Go]
func removeNthFromEnd(head *Node, n int) *Node {
    dummy := &Node{Next: head}
    fast, slow := dummy, dummy
    for range n {
        fast = fast.Next
    }
    for fast.Next != nil {
        fast, slow = fast.Next, slow.Next
    }
    slow.Next = slow.Next.Next
    return dummy.Next
}
```
:::
::::

:::: details အဖြေ ၂ — Palindrome linked list
::: code-group
```python [Python]
def is_palindrome_list(head):
    # 1. find the middle
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
    # 2. reverse the second half
    second = reverse(slow)
    # 3. compare both halves
    first = head
    while second:
        if first.val != second.val:
            return False
        first, second = first.next, second.next
    return True

assert is_palindrome_list(build([1, 2, 2, 1]))
assert is_palindrome_list(build([1, 2, 3, 2, 1]))
assert not is_palindrome_list(build([1, 2]))
```

```go [Go]
func isPalindromeList(head *Node) bool {
    slow, fast := head, head
    for fast != nil && fast.Next != nil {
        slow, fast = slow.Next, fast.Next.Next
    }
    second := reverse(slow)
    for first := head; second != nil; first, second = first.Next, second.Next {
        if first.Val != second.Val {
            return false
        }
    }
    return true
}
```
:::
O(n) time၊ အပို space O(1)။ (List ကို ပြင်လိုက်တာမို့ ခေါ်တဲ့သူက မူလအတိုင်း လိုရင် နောက်တစ်ဝက်ကို ပြီးမှ ပြန်လှန်ပေးပါ။)
::::

:::: details အဖြေ ၃ — List နှစ်ခုရဲ့ ဆုံရာ
::: code-group
```python [Python]
def get_intersection(a, b):
    # Walk A then B, and B then A. Both pointers travel len(A) + len(B),
    # so they meet at the intersection (or both reach None together).
    p, q = a, b
    while p is not q:
        p = p.next if p else b
        q = q.next if q else a
    return p

shared = build([8, 4, 5])
a = Node(4, Node(1, shared))
b = Node(5, Node(6, Node(1, shared)))
assert get_intersection(a, b) is shared
```

```go [Go]
func getIntersection(a, b *Node) *Node {
    p, q := a, b
    for p != q {
        if p != nil {
            p = p.Next
        } else {
            p = b
        }
        if q != nil {
            q = q.Next
        } else {
            q = a
        }
    }
    return p
}
```
:::
::::

:::: details အဖြေ ၄ — LRU cache
::: code-group
```python [Python]
class DNode:
    def __init__(self, key=0, val=0):
        self.key, self.val = key, val
        self.prev = self.next = None

class LRUCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self.map = {}                              # key → node
        self.head, self.tail = DNode(), DNode()    # sentinels: head ↔ ... ↔ tail
        self.head.next, self.tail.prev = self.tail, self.head

    def _remove(self, node):
        node.prev.next, node.next.prev = node.next, node.prev

    def _add_front(self, node):                    # most recently used = right after head
        node.prev, node.next = self.head, self.head.next
        self.head.next.prev = node
        self.head.next = node

    def get(self, key):
        if key not in self.map:
            return -1
        node = self.map[key]
        self._remove(node)
        self._add_front(node)
        return node.val

    def put(self, key, val):
        if key in self.map:
            self._remove(self.map[key])
        node = DNode(key, val)
        self.map[key] = node
        self._add_front(node)
        if len(self.map) > self.capacity:
            lru = self.tail.prev                   # least recently used
            self._remove(lru)
            del self.map[lru.key]

c = LRUCache(2)
c.put(1, 1); c.put(2, 2)
assert c.get(1) == 1        # 1 is now most recent
c.put(3, 3)                 # evicts 2
assert c.get(2) == -1 and c.get(3) == 3
```

```go [Go]
// Go's container/list is a doubly linked list
type lruEntry struct{ key, val int }

type LRUCache struct {
    cap   int
    order *list.List            // front = most recent
    items map[int]*list.Element
}

func NewLRU(capacity int) *LRUCache {
    return &LRUCache{capacity, list.New(), map[int]*list.Element{}}
}

func (c *LRUCache) Get(key int) int {
    if e, ok := c.items[key]; ok {
        c.order.MoveToFront(e)
        return e.Value.(*lruEntry).val
    }
    return -1
}

func (c *LRUCache) Put(key, val int) {
    if e, ok := c.items[key]; ok {
        e.Value.(*lruEntry).val = val
        c.order.MoveToFront(e)
        return
    }
    c.items[key] = c.order.PushFront(&lruEntry{key, val})
    if c.order.Len() > c.cap {
        last := c.order.Back()
        c.order.Remove(last)
        delete(c.items, last.Value.(*lruEntry).key)
    }
}
```
:::
Python မှာ `collections.OrderedDict` ရဲ့ `move_to_end()` နဲ့ `popitem(last=False)` ကို သုံးပြီးလည်း အလားတူ အပြုအမူ ရနိုင်ပါတယ်။
::::
