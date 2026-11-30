# Object-Oriented Programming

Object-Oriented Programming (OOP) is a way of organising code around **objects** — bundles of data and the behaviour that works on that data. It's how most large applications, frameworks and games are structured.

Every example in this course is shown in **Python** and **Go**. Use the tabs on each code block to switch:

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

Python is a classic class-based OOP language. Go deliberately leaves out classes and inheritance and uses **structs, methods, interfaces and composition** instead. Seeing both side by side shows you which ideas are *essential* to OOP and which are just one language's way of doing it.

## Requirements

Finish the **Beginner** level of the [Python](/python/) or [Go](/go/) course first (variables, functions, lists/slices, dicts/maps).

## Course outline

### 🌱 Beginner

1. [What is OOP?](./beginner/01-what-is-oop)
2. [Classes & Objects](./beginner/02-classes-and-objects)
3. [Encapsulation](./beginner/03-encapsulation)

### 🌿 Intermediate

1. [Inheritance & Composition](./intermediate/01-inheritance-and-composition)
2. [Polymorphism & Interfaces](./intermediate/02-polymorphism-and-interfaces)
3. [Abstraction: Abstract Classes & Protocols](./intermediate/03-abstraction)
4. [Special Methods & Operator Overloading](./intermediate/04-special-methods)

### 🌳 Advanced

1. [SOLID Principles](./advanced/01-solid-principles)
2. [Design Patterns](./advanced/02-design-patterns)
3. [Project: Library Management System](./advanced/03-project-library-system)

👉 [Start the first lesson](./beginner/01-what-is-oop)
