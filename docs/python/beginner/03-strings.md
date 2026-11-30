# Strings

A string is a sequence of characters. Use single `'...'` or double `"..."` quotes — they are the same.

```python
greeting = "Hello"
name = 'Python'
long_text = """This string
spans multiple
lines."""
```

## Indexing and slicing

Each character has a position (index), starting from **0**. Negative indexes count from the end.

```
 P   y   t   h   o   n
 0   1   2   3   4   5
-6  -5  -4  -3  -2  -1
```

```python
word = "Python"
print(word[0])      # P
print(word[-1])     # n
print(word[0:3])    # Pyt   (start included, end excluded)
print(word[2:])     # thon
print(word[:2])     # Py
print(word[::-1])   # nohtyP  (reversed)
print(len(word))    # 6
```

::: warning Strings are immutable
You cannot change a character in place: `word[0] = "J"` raises an error. Create a new string instead: `"J" + word[1:]`.
:::

## Joining and repeating

```python
first = "Thet"
last = "Htwe"
print(first + " " + last)   # Thet Htwe
print("ha" * 3)             # hahaha
```

## Useful string methods

```python
text = "  Hello, World!  "

print(text.strip())          # "Hello, World!"   remove spaces at both ends
print(text.lower())          # "  hello, world!  "
print(text.upper())          # "  HELLO, WORLD!  "
print(text.replace("World", "Python"))
print("a,b,c".split(","))    # ['a', 'b', 'c']
print("-".join(["a", "b"]))  # a-b
print("hello".startswith("he"))   # True
print("hello".find("l"))     # 2   (index of first match, -1 if not found)
print("hello".count("l"))    # 2
print("abc123".isalnum())    # True
print("123".isdigit())       # True
```

## Checking membership

```python
print("py" in "python")       # True
print("java" not in "python") # True
```

## f-string formatting

```python
price = 1234.5678
print(f"{price:.2f}")     # 1234.57   — 2 decimal places
print(f"{price:,.2f}")    # 1,234.57  — thousands separator
print(f"{42:05d}")        # 00042     — pad with zeros
print(f"{'left':<10}|")   # left      |
print(f"{'right':>10}|")  #      right|
print(f"{7 * 6 = }")      # 7 * 6 = 42  — handy for debugging
```

## Escape characters

```python
print("Line 1\nLine 2")   # \n = new line
print("Tab\there")        # \t = tab
print("She said \"hi\"")  # \" = quote inside quotes
print(r"C:\new\folder")   # raw string: backslashes are not special
```

## Exercises

1. Ask for the user's full name and print it in uppercase, lowercase, and with the first and last name swapped.
2. Check whether a word is a **palindrome** (reads the same backwards), e.g. `level`, `racecar`.
3. Count how many vowels are in a sentence entered by the user.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
```python
full_name = input("Full name: ").strip()   # e.g. "Aung Kyaw"
print(full_name.upper())
print(full_name.lower())

parts = full_name.split()
if len(parts) >= 2:
    swapped = parts[-1] + " " + " ".join(parts[:-1])
    print(swapped)                          # "Kyaw Aung"
```
:::

::: details Solution 2
```python
word = "racecar"
cleaned = word.lower()
if cleaned == cleaned[::-1]:
    print(f"{word} is a palindrome")
else:
    print(f"{word} is not a palindrome")
```
:::

::: details Solution 3
```python
sentence = "Python is a fun language"
count = 0
for ch in sentence.lower():
    if ch in "aeiou":
        count += 1
print(count)   # 8

# shorter, using a generator expression (Intermediate level):
print(sum(1 for ch in sentence.lower() if ch in "aeiou"))
```
:::
