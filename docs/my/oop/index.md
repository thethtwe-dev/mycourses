# Object-Oriented Programming

Object-Oriented Programming (OOP) ဆိုတာ code ကို **object** တွေပတ်လည်မှာ စီစဉ်တဲ့ နည်းလမ်းပါ — object ဆိုတာ data နဲ့ အဲဒီ data ပေါ်မှာ အလုပ်လုပ်တဲ့ အပြုအမူတွေကို စုစည်းထားတာပါ။ Application ကြီးတွေ၊ framework တွေနဲ့ game တွေ အများစုကို ဒီနည်းနဲ့ တည်ဆောက်ကြပါတယ်။

ဒီ course ထဲက ဥပမာတိုင်းကို **Python** နဲ့ **Go** နှစ်မျိုးလုံးနဲ့ ပြထားပါတယ်။ Code block တစ်ခုချင်းစီရဲ့ tab တွေကို နှိပ်ပြီး ပြောင်းကြည့်ပါ:

::: code-group
```python [Python]
class Dog:
    def __init__(self, name):
        self.name = name

    def speak(self):
        return f"{self.name} says woof"
```

```go [Go]
type Dog struct {
    Name string
}

func (d Dog) Speak() string {
    return d.Name + " says woof"
}
```
:::

Python က class အခြေခံ ဂန္ထဝင် OOP language ပါ။ Go ကတော့ class နဲ့ inheritance ကို ရည်ရွယ်ချက်ရှိရှိ ချန်ထားပြီး အဲဒီအစား **struct၊ method၊ interface နဲ့ composition** ကို သုံးပါတယ်။ နှစ်ခုကို ဘေးချင်းယှဉ်ကြည့်လိုက်ရင် ဘယ်အယူအဆတွေက OOP အတွက် *မရှိမဖြစ်* လဲ၊ ဘယ်ဟာတွေက language တစ်ခုရဲ့ လုပ်ဟန်သက်သက်လဲ ဆိုတာ မြင်ရပါလိမ့်မယ်။

## လိုအပ်ချက်

[Python](/my/python/) ဒါမှမဟုတ် [Go](/my/go/) course ရဲ့ **အခြေခံ** အဆင့် (variable၊ function၊ list/slice၊ dict/map) ကို အရင်ပြီးအောင် လုပ်ပါ။

## Course အကြမ်းဖျင်း

### 🌱 အခြေခံ

1. [OOP ဆိုတာ ဘာလဲ?](./beginner/01-what-is-oop)
2. [Class နဲ့ Object များ](./beginner/02-classes-and-objects)
3. [Encapsulation](./beginner/03-encapsulation)

### 🌿 အလယ်အလတ်

1. [Inheritance နဲ့ Composition](./intermediate/01-inheritance-and-composition)
2. [Polymorphism နဲ့ Interface များ](./intermediate/02-polymorphism-and-interfaces)
3. [Abstraction: Abstract Class နဲ့ Protocol များ](./intermediate/03-abstraction)
4. [Special Method နဲ့ Operator Overloading](./intermediate/04-special-methods)

### 🌳 အဆင့်မြင့်

1. [SOLID Principle များ](./advanced/01-solid-principles)
2. [Design Pattern များ](./advanced/02-design-patterns)
3. [Project: စာကြည့်တိုက် စီမံခန့်ခွဲမှု စနစ်](./advanced/03-project-library-system)

👉 [ပထမဆုံး သင်ခန်းစာ စမယ်](./beginner/01-what-is-oop)
