# Loops

Loops repeat a block of code.

## for loops

A `for` loop goes through each item of a sequence.

```python
for fruit in ["apple", "banana", "mango"]:
    print(fruit)

for char in "abc":
    print(char)
```

## range()

`range()` produces a sequence of numbers.

```python
for i in range(5):          # 0 1 2 3 4
    print(i)

for i in range(2, 6):       # 2 3 4 5
    print(i)

for i in range(10, 0, -2):  # 10 8 6 4 2
    print(i)
```

## enumerate() — index and value together

```python
colors = ["red", "green", "blue"]
for index, color in enumerate(colors, start=1):
    print(f"{index}. {color}")
```

## zip() — loop over two lists together

```python
names = ["Aung", "Su", "Kyaw"]
scores = [85, 92, 78]
for name, score in zip(names, scores):
    print(f"{name}: {score}")
```

## while loops

A `while` loop repeats **as long as** a condition is `True`.

```python
count = 3
while count > 0:
    print(count)
    count -= 1
print("Lift off! 🚀")
```

::: warning Infinite loops
If the condition never becomes `False`, the loop runs forever. Press `Ctrl + C` to stop it.
:::

## break and continue

- `break` exits the loop immediately.
- `continue` skips to the next iteration.

```python
for n in range(1, 11):
    if n % 2 == 0:
        continue        # skip even numbers
    if n > 7:
        break           # stop after 7
    print(n)            # 1 3 5 7
```

A common pattern — keep asking until the input is valid:

```python
while True:
    answer = input("Type 'yes' to continue: ")
    if answer == "yes":
        break
    print("Try again.")
```

## for ... else

The `else` block runs only if the loop finished **without** `break`.

```python
numbers = [3, 7, 11]
for n in numbers:
    if n % 2 == 0:
        print("Found an even number")
        break
else:
    print("No even numbers")
```

## Nested loops

```python
for row in range(1, 4):
    for col in range(1, 4):
        print(row * col, end="\t")
    print()
```

```
1	2	3
2	4	6
3	6	9
```

## Exercises

1. Print the sum of all numbers from 1 to 100.
2. **FizzBuzz:** print 1 to 50, but print `Fizz` for multiples of 3, `Buzz` for multiples of 5, and `FizzBuzz` for multiples of both.
3. Write a number-guessing game: pick a secret number with `import random; secret = random.randint(1, 100)` and let the user guess until they get it, printing "too high" or "too low".
4. Print a right triangle of `*` with height `n`.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
```python
total = 0
for n in range(1, 101):
    total += n
print(total)          # 5050

print(sum(range(1, 101)))   # the built-in way
```
:::

::: details Solution 2
```python
for n in range(1, 51):
    if n % 15 == 0:          # check "both" first!
        print("FizzBuzz")
    elif n % 3 == 0:
        print("Fizz")
    elif n % 5 == 0:
        print("Buzz")
    else:
        print(n)
```
:::

::: details Solution 3
<!-- check: skip -->
```python
import random

secret = random.randint(1, 100)
tries = 0

while True:
    guess = int(input("Your guess (1-100): "))
    tries += 1
    if guess < secret:
        print("Too low")
    elif guess > secret:
        print("Too high")
    else:
        print(f"Correct! You needed {tries} tries.")
        break
```
:::

::: details Solution 4
```python
n = 4
for i in range(1, n + 1):
    print("*" * i)
# *
# **
# ***
# ****
```
:::
