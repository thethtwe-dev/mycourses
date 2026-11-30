# Lists & Tuples

## Lists

A list is an **ordered**, **changeable** collection. It can hold any type.

```python
numbers = [10, 20, 30]
mixed = [1, "two", 3.0, True]
empty = []
```

Indexing and slicing work just like strings:

```python
fruits = ["apple", "banana", "mango", "orange"]
print(fruits[0])     # apple
print(fruits[-1])    # orange
print(fruits[1:3])   # ['banana', 'mango']
print(len(fruits))   # 4
```

### Changing a list

```python
fruits = ["apple", "banana"]

fruits.append("mango")        # add to the end   → ['apple', 'banana', 'mango']
fruits.insert(0, "kiwi")      # add at index 0   → ['kiwi', 'apple', 'banana', 'mango']
fruits[1] = "grape"           # replace          → ['kiwi', 'grape', 'banana', 'mango']
fruits.remove("banana")       # remove by value  → ['kiwi', 'grape', 'mango']
last = fruits.pop()           # remove last, returns 'mango'
fruits.extend(["lime", "fig"])  # add many
```

### Searching and sorting

```python
nums = [5, 2, 9, 1]
print(9 in nums)          # True
print(nums.index(9))      # 2
print(min(nums), max(nums), sum(nums))  # 1 9 17

nums.sort()               # sorts in place → [1, 2, 5, 9]
nums.sort(reverse=True)   # → [9, 5, 2, 1]

original = [3, 1, 2]
ordered = sorted(original)   # returns a NEW list, original unchanged
```

### Copying — a common trap

```python
a = [1, 2, 3]
b = a          # b points to the SAME list
b.append(4)
print(a)       # [1, 2, 3, 4]  😮

c = a.copy()   # a real copy (or a[:] or list(a))
c.append(5)
print(a)       # [1, 2, 3, 4]  ✅ unchanged
```

::: info Why does this happen?
Variables in Python are **names pointing to objects**. `b = a` creates a second name for the same list, not a new list.
:::

### Lists of lists

```python
grid = [
    [1, 2, 3],
    [4, 5, 6],
]
print(grid[1][2])   # 6
```

## Tuples

A tuple is like a list but **cannot be changed** (immutable). Use parentheses.

```python
point = (3, 4)
rgb = (255, 128, 0)
single = (5,)        # a one-item tuple needs a comma

print(point[0])      # 3
# point[0] = 10      # ❌ TypeError
```

Use tuples for data that belongs together and should not change: coordinates, RGB colours, database rows.

### Unpacking

```python
x, y = point
print(x, y)          # 3 4

a, b = 1, 2
a, b = b, a          # swap values in one line
print(a, b)          # 2 1

first, *rest = [1, 2, 3, 4]
print(first, rest)   # 1 [2, 3, 4]
```

## List vs tuple

| | List | Tuple |
|---|---|---|
| Syntax | `[1, 2]` | `(1, 2)` |
| Changeable | ✅ Yes | ❌ No |
| Use for | Collections that grow/shrink | Fixed groups of values |
| Can be a dict key | ❌ | ✅ |

## Exercises

1. Ask the user to enter 5 numbers, store them in a list, then print the largest, smallest and average.
2. Remove duplicates from `[3, 1, 3, 2, 1]` while keeping the original order.
3. Write a function-free program that rotates a list by `k` positions: `[1,2,3,4,5]`, `k=2` → `[4,5,1,2,3]`. (Hint: slicing.)
