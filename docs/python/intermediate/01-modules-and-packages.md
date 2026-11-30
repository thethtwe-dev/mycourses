# Modules, Packages & Virtual Environments

## Modules

A **module** is just a `.py` file. You can import code from it into another file.

```python
# math_utils.py
PI = 3.14159

def circle_area(r):
    return PI * r ** 2
```

<!-- check: skip -->
```python
# main.py
import math_utils
print(math_utils.circle_area(2))

from math_utils import circle_area, PI
print(circle_area(3), PI)

import math_utils as mu      # alias
print(mu.PI)
```

::: warning
Avoid `from module import *` — it hides where names come from and can overwrite your own variables.
:::

## `if __name__ == "__main__":`

Code under this check runs only when the file is executed directly, not when it is imported.

```python
# math_utils.py
def circle_area(r):
    return 3.14159 * r ** 2

if __name__ == "__main__":
    # quick manual test — does NOT run on import
    print(circle_area(1))
```

## The standard library

Python comes with "batteries included". Some modules you will use often:

| Module | Use |
|---|---|
| `math` | `sqrt`, `ceil`, `floor`, `pi` |
| `random` | `randint`, `choice`, `shuffle` |
| `datetime` | Dates and times |
| `pathlib` | File paths |
| `json`, `csv` | Reading/writing data files |
| `collections` | `Counter`, `defaultdict`, `deque` |
| `itertools` | Combinations, permutations, chaining |
| `os`, `sys` | Operating system and interpreter |

```python
from datetime import date, timedelta

today = date.today()
print(today + timedelta(days=30))
```

## Packages

A **package** is a folder of modules. A typical project layout:

```
my_app/
├── main.py
└── shop/
    ├── __init__.py
    ├── cart.py
    └── payment.py
```

<!-- check: skip -->
```python
# main.py
from shop.cart import Cart
from shop import payment
```

`__init__.py` marks the folder as a package (it can be empty).

## Installing third-party packages with pip

[PyPI](https://pypi.org) hosts hundreds of thousands of packages.

```bash
pip install requests
```

<!-- check: skip -->
```python
import requests

response = requests.get("https://api.github.com")
print(response.status_code)
```

## Virtual environments

Each project should have its own **virtual environment**, so packages for one project don't conflict with another.

```bash
# create
python3 -m venv .venv

# activate (macOS / Linux)
source .venv/bin/activate

# activate (Windows)
.venv\Scripts\activate

# now pip installs into this project only
pip install requests

# save the list of packages
pip freeze > requirements.txt

# someone else can recreate it
pip install -r requirements.txt

# leave the environment
deactivate
```

::: tip
Add `.venv/` to your `.gitignore`. Commit `requirements.txt` instead.
:::

::: info Modern tools
Tools like **uv** and **Poetry** manage virtual environments and dependencies for you. Learn plain `venv` + `pip` first — the ideas are the same.
:::

## Exercises

1. Create a module `geometry.py` with functions for the area of a circle, rectangle and triangle. Import and use them from `main.py`.
2. Create a virtual environment, install `requests`, and print the name of a GitHub user from `https://api.github.com/users/<username>`.
3. Use the `random` module to build a password generator that mixes letters, digits and symbols.

## Solutions

Try each exercise on your own first — then open a solution to compare. There is usually more than one correct answer.

::: details Solution 1
```python
# geometry.py
import math

def circle_area(r):
    return math.pi * r ** 2

def rectangle_area(w, h):
    return w * h

def triangle_area(base, height):
    return base * height / 2
```

<!-- check: skip -->
```python
# main.py
import geometry

print(geometry.circle_area(2))
print(geometry.rectangle_area(3, 4))
print(geometry.triangle_area(6, 3))
```
:::

::: details Solution 2
```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install requests
```

<!-- check: skip -->
```python
import requests

username = "torvalds"
response = requests.get(f"https://api.github.com/users/{username}", timeout=10)
response.raise_for_status()
data = response.json()
print(data["name"], "-", data["public_repos"], "public repos")
```
:::

::: details Solution 3
```python
import random
import string

def make_password(length=12):
    letters = string.ascii_letters
    digits = string.digits
    symbols = "!@#$%^&*"
    # guarantee at least one of each, then fill the rest randomly
    chars = [random.choice(letters), random.choice(digits), random.choice(symbols)]
    pool = letters + digits + symbols
    chars += [random.choice(pool) for _ in range(length - len(chars))]
    random.shuffle(chars)
    return "".join(chars)

print(make_password())
```

**Tip:** for real passwords, use the `secrets` module (`secrets.choice`) instead of `random` — it is designed to be unpredictable.
:::
