# Module၊ Package နဲ့ Virtual Environment များ

## Module များ

**Module** ဆိုတာ `.py` file တစ်ခုပါပဲ။ အဲဒီ file ထဲက code ကို တခြား file ကနေ import လုပ်ပြီး သုံးလို့ ရပါတယ်။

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

::: warning သတိပြုရန်
`from module import *` ကို ရှောင်ပါ — နာမည်တွေ ဘယ်ကလာလဲ မသိရတော့သလို ကိုယ့် variable တွေကိုလည်း ထပ်ရေးသွားနိုင်ပါတယ်။
:::

## `if __name__ == "__main__":`

ဒီ check အောက်က code က file ကို တိုက်ရိုက် run မှသာ အလုပ်လုပ်ပါတယ်၊ import လုပ်တဲ့အခါ မ run ပါဘူး။

```python
# math_utils.py
def circle_area(r):
    return 3.14159 * r ** 2

if __name__ == "__main__":
    # quick manual test — does NOT run on import
    print(circle_area(1))
```

## Standard library

Python မှာ "battery တွေ အသင့်ပါပြီးသား" ပါ။ မကြာခဏ သုံးရမယ့် module တချို့:

| Module | အသုံး |
|---|---|
| `math` | `sqrt`, `ceil`, `floor`, `pi` |
| `random` | `randint`, `choice`, `shuffle` |
| `datetime` | ရက်စွဲနဲ့ အချိန် |
| `pathlib` | File path များ |
| `json`, `csv` | Data file တွေ ဖတ်/ရေးခြင်း |
| `collections` | `Counter`, `defaultdict`, `deque` |
| `itertools` | Combination၊ permutation၊ ဆက်စပ်ခြင်း |
| `os`, `sys` | Operating system နဲ့ interpreter |

```python
from datetime import date, timedelta

today = date.today()
print(today + timedelta(days=30))
```

## Package များ

**Package** ဆိုတာ module တွေ ပါတဲ့ folder တစ်ခုပါ။ ပုံမှန် project ပုံစံ:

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

`__init__.py` က folder ကို package အဖြစ် သတ်မှတ်ပေးပါတယ် (ဗလာ ဖြစ်နေလည်း ရပါတယ်)။

## pip နဲ့ third-party package တွေ install လုပ်ခြင်း

[PyPI](https://pypi.org) မှာ package သိန်းပေါင်းများစွာ ရှိပါတယ်။

```bash
pip install requests
```

<!-- check: skip -->
```python
import requests

response = requests.get("https://api.github.com")
print(response.status_code)
```

## Virtual environment များ

Project တစ်ခုချင်းစီမှာ ကိုယ်ပိုင် **virtual environment** ရှိသင့်ပါတယ်။ ဒါမှ project တစ်ခုရဲ့ package တွေက နောက် project တစ်ခုနဲ့ မငြိမှာပါ။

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

::: tip အကြံပြုချက်
`.venv/` ကို `.gitignore` ထဲ ထည့်ပါ။ အဲဒီအစား `requirements.txt` ကို commit လုပ်ပါ။
:::

::: info ခေတ်မီ tool များ
**uv** နဲ့ **Poetry** လို tool တွေက virtual environment နဲ့ dependency တွေကို စီမံပေးပါတယ်။ ရိုးရိုး `venv` + `pip` ကို အရင်သင်ပါ — အယူအဆက အတူတူပါပဲ။
:::

## လေ့ကျင့်ခန်းများ

1. စက်ဝိုင်း၊ ထောင့်မှန်စတုဂံနဲ့ တြိဂံ ဧရိယာ တွက်တဲ့ function တွေပါတဲ့ `geometry.py` module တစ်ခု ဆောက်ပါ။ `main.py` ကနေ import လုပ်ပြီး သုံးပါ။
2. Virtual environment တစ်ခု ဆောက်ပြီး `requests` ကို install လုပ်ပါ။ ပြီးရင် `https://api.github.com/users/<username>` ကနေ GitHub user တစ်ယောက်ရဲ့ နာမည်ကို print ထုတ်ပါ။
3. `random` module ကိုသုံးပြီး စာလုံး၊ ဂဏန်းနဲ့ သင်္ကေတတွေ ရောထားတဲ့ password ထုတ်ပေးတဲ့ program ရေးပါ။

## အဖြေများ

လေ့ကျင့်ခန်းတိုင်းကို ကိုယ်တိုင် အရင်ကြိုးစားကြည့်ပါ — ပြီးမှ အဖြေကို ဖွင့်ပြီး တိုက်ကြည့်ပါ။ အဖြေမှန် တစ်ခုထက်ပိုပြီး ရှိတတ်ပါတယ်။

::: details အဖြေ ၁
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

::: details အဖြေ ၂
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

::: details အဖြေ ၃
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

**အကြံပြုချက်:** တကယ်သုံးမယ့် password တွေအတွက် `random` အစား `secrets` module (`secrets.choice`) ကို သုံးပါ — သူက ခန့်မှန်းလို့ မရအောင် ဒီဇိုင်းထုတ်ထားတာပါ။
:::
