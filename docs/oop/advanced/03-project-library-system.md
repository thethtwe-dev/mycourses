# Project: Library Management System

Let's design and build a small library system that uses everything from this course: encapsulation, composition, polymorphism, abstraction, SOLID and a couple of design patterns.

## Requirements

1. The library has **books**. Each book can have several **copies**.
2. **Members** borrow copies. There are two kinds of members:
   - **Students** may borrow up to **3** books for **14** days.
   - **Staff** may borrow up to **10** books for **30** days.
3. Returning a book late costs a **fine** of 500 MMK per day.
4. A member with unpaid fines can't borrow.
5. When a book is returned, other parts of the system (e.g. notifications) should be told — without the library knowing about them.

## Step 1: Find the objects

Read the requirements and underline the **nouns** (candidate objects) and **verbs** (candidate methods):

| Object | Data | Behaviour |
|---|---|---|
| `Book` | isbn, title, author | — |
| `Copy` | id, book, available | — |
| `Member` | id, name, fines, policy | `can_borrow()` |
| `MembershipPolicy` | max books, loan days | — (differs per member type) |
| `Loan` | copy, member, due date, returned date | `days_overdue()` |
| `Library` | books, copies, members, loans | `borrow()`, `return_copy()` |

Design decisions:

- Student vs staff rules are **data that differs**, not behaviour, so a `MembershipPolicy` object (**composition** / **Strategy**) is simpler than `StudentMember` and `StaffMember` subclasses.
- The fine rule may change, so it lives in its own `FinePolicy` (**Open/Closed**).
- "Tell others when a book is returned" is the **Observer** pattern.
- Time is injected through a `today` function, so tests can control the date (**Dependency Inversion**).

## Step 2: Python implementation

<!-- check: file=library.py -->
```python
# library.py
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, timedelta


# ---------- errors ----------
class LibraryError(Exception): ...
class NotAvailableError(LibraryError): ...
class LimitReachedError(LibraryError): ...
class UnpaidFinesError(LibraryError): ...


# ---------- policies ----------
@dataclass(frozen=True)
class MembershipPolicy:
    name: str
    max_books: int
    loan_days: int

STUDENT = MembershipPolicy("student", max_books=3, loan_days=14)
STAFF = MembershipPolicy("staff", max_books=10, loan_days=30)


class FinePolicy:
    def __init__(self, per_day: int = 500):
        self.per_day = per_day

    def fine_for(self, days_late: int) -> int:
        return max(0, days_late) * self.per_day


# ---------- domain objects ----------
@dataclass(frozen=True)
class Book:
    isbn: str
    title: str
    author: str


@dataclass
class Copy:
    id: int
    book: Book
    available: bool = True


@dataclass
class Member:
    id: int
    name: str
    policy: MembershipPolicy
    _fines: int = field(default=0, repr=False)

    @property
    def fines(self) -> int:
        return self._fines

    def charge(self, amount: int) -> None:
        self._fines += amount

    def pay(self, amount: int) -> None:
        if amount <= 0:
            raise ValueError("Payment must be positive")
        self._fines = max(0, self._fines - amount)


@dataclass
class Loan:
    copy: Copy
    member: Member
    due: date
    returned_on: date | None = None

    @property
    def is_active(self) -> bool:
        return self.returned_on is None

    def days_overdue(self, on: date) -> int:
        return max(0, (on - self.due).days)


# ---------- the service ----------
class Library:
    def __init__(self, fine_policy: FinePolicy | None = None,
                 today: Callable[[], date] = date.today):
        self._copies: dict[int, Copy] = {}
        self._loans: list[Loan] = []
        self._fine_policy = fine_policy or FinePolicy()
        self._today = today
        self._on_return: list[Callable[[Loan], None]] = []
        self._next_copy_id = 1

    # --- observer ---
    def on_return(self, handler: Callable[[Loan], None]) -> None:
        self._on_return.append(handler)

    # --- catalogue ---
    def add_copies(self, book: Book, count: int = 1) -> list[Copy]:
        new = []
        for _ in range(count):
            c = Copy(self._next_copy_id, book)
            self._copies[c.id] = c
            self._next_copy_id += 1
            new.append(c)
        return new

    def available_copy(self, isbn: str) -> Copy | None:
        return next((c for c in self._copies.values()
                     if c.book.isbn == isbn and c.available), None)

    def active_loans(self, member: Member) -> list[Loan]:
        return [l for l in self._loans if l.member is member and l.is_active]

    # --- use cases ---
    def borrow(self, member: Member, isbn: str) -> Loan:
        if member.fines > 0:
            raise UnpaidFinesError(f"{member.name} owes {member.fines} MMK")
        if len(self.active_loans(member)) >= member.policy.max_books:
            raise LimitReachedError(
                f"{member.policy.name} members may borrow {member.policy.max_books} books")
        copy = self.available_copy(isbn)
        if copy is None:
            raise NotAvailableError(f"No copy of {isbn} is available")

        copy.available = False
        loan = Loan(copy, member, due=self._today() + timedelta(days=member.policy.loan_days))
        self._loans.append(loan)
        return loan

    def return_copy(self, loan: Loan) -> int:
        if not loan.is_active:
            raise LibraryError("Loan already returned")
        today = self._today()
        loan.returned_on = today
        loan.copy.available = True

        fine = self._fine_policy.fine_for(loan.days_overdue(today))
        if fine:
            loan.member.charge(fine)

        for handler in self._on_return:
            handler(loan)
        return fine
```

### Using it

<!-- check: file=example.py -->
```python
from library import Book, Library, Member, STUDENT, STAFF

lib = Library()
clean_code = Book("978-0132350884", "Clean Code", "Robert C. Martin")
lib.add_copies(clean_code, count=2)

lib.on_return(lambda loan: print(f"🔔 '{loan.copy.book.title}' is back on the shelf"))

su = Member(1, "Su", STUDENT)
loan = lib.borrow(su, clean_code.isbn)
print(f"Due on {loan.due}")
lib.return_copy(loan)
```

### Tests

Because `today` is injected, we can **time-travel** in tests:

<!-- check: file=test_library.py -->
```python
# test_library.py
from datetime import date

import pytest
from library import (Book, Library, LimitReachedError, Member, NotAvailableError,
                     STUDENT, UnpaidFinesError)


class FakeClock:
    def __init__(self, d: date):
        self.d = d
    def __call__(self) -> date:
        return self.d


@pytest.fixture
def setup():
    clock = FakeClock(date(2025, 1, 1))
    lib = Library(today=clock)
    book = Book("111", "Go in Action", "Kennedy")
    lib.add_copies(book, count=5)
    return lib, clock, book


def test_student_limit(setup):
    lib, _, book = setup
    su = Member(1, "Su", STUDENT)
    for _ in range(3):
        lib.borrow(su, book.isbn)
    with pytest.raises(LimitReachedError):
        lib.borrow(su, book.isbn)


def test_no_copies_left(setup):
    lib, _, book = setup
    for i in range(5):
        lib.borrow(Member(i, f"m{i}", STUDENT), book.isbn)
    with pytest.raises(NotAvailableError):
        lib.borrow(Member(99, "late", STUDENT), book.isbn)


def test_late_return_fines_and_blocks(setup):
    lib, clock, book = setup
    su = Member(1, "Su", STUDENT)
    loan = lib.borrow(su, book.isbn)

    clock.d = date(2025, 1, 18)          # due Jan 15 → 3 days late
    assert lib.return_copy(loan) == 1500
    with pytest.raises(UnpaidFinesError):
        lib.borrow(su, book.isbn)

    su.pay(1500)
    lib.borrow(su, book.isbn)            # allowed again


def test_observers_are_notified(setup):
    lib, _, book = setup
    events = []
    lib.on_return(events.append)
    loan = lib.borrow(Member(1, "Su", STUDENT), book.isbn)
    lib.return_copy(loan)
    assert events == [loan]
```

## Step 3: The same design in Go

<!-- check: file=library.go -->
```go
package library

import (
    "errors"
    "fmt"
    "time"
)

var (
    ErrNotAvailable  = errors.New("no copy available")
    ErrLimitReached  = errors.New("borrow limit reached")
    ErrUnpaidFines   = errors.New("member has unpaid fines")
    ErrAlreadyReturn = errors.New("loan already returned")
)

type MembershipPolicy struct {
    Name     string
    MaxBooks int
    LoanDays int
}

var (
    Student = MembershipPolicy{"student", 3, 14}
    Staff   = MembershipPolicy{"staff", 10, 30}
)

type FinePolicy interface {
    FineFor(daysLate int) int
}

type PerDayFine struct{ Rate int }

func (p PerDayFine) FineFor(days int) int { return max(0, days) * p.Rate }

type Book struct{ ISBN, Title, Author string }

type Copy struct {
    ID        int
    Book      Book
    Available bool
}

type Member struct {
    ID     int
    Name   string
    Policy MembershipPolicy
    fines  int
}

func (m *Member) Fines() int { return m.fines }

func (m *Member) Pay(amount int) {
    m.fines = max(0, m.fines-amount)
}

type Loan struct {
    Copy       *Copy
    Member     *Member
    Due        time.Time
    ReturnedOn *time.Time
}

func (l *Loan) Active() bool { return l.ReturnedOn == nil }

type Library struct {
    copies   []*Copy
    loans    []*Loan
    fines    FinePolicy
    now      func() time.Time
    onReturn []func(*Loan)
}

func New(fines FinePolicy, now func() time.Time) *Library {
    return &Library{fines: fines, now: now}
}

func (lib *Library) OnReturn(h func(*Loan)) { lib.onReturn = append(lib.onReturn, h) }

func (lib *Library) AddCopies(b Book, n int) {
    for range n {
        lib.copies = append(lib.copies, &Copy{ID: len(lib.copies) + 1, Book: b, Available: true})
    }
}

func (lib *Library) activeLoans(m *Member) int {
    n := 0
    for _, l := range lib.loans {
        if l.Member == m && l.Active() {
            n++
        }
    }
    return n
}

func (lib *Library) Borrow(m *Member, isbn string) (*Loan, error) {
    if m.fines > 0 {
        return nil, fmt.Errorf("%s owes %d MMK: %w", m.Name, m.fines, ErrUnpaidFines)
    }
    if lib.activeLoans(m) >= m.Policy.MaxBooks {
        return nil, ErrLimitReached
    }
    for _, c := range lib.copies {
        if c.Book.ISBN == isbn && c.Available {
            c.Available = false
            loan := &Loan{Copy: c, Member: m, Due: lib.now().AddDate(0, 0, m.Policy.LoanDays)}
            lib.loans = append(lib.loans, loan)
            return loan, nil
        }
    }
    return nil, ErrNotAvailable
}

func (lib *Library) Return(l *Loan) (int, error) {
    if !l.Active() {
        return 0, ErrAlreadyReturn
    }
    now := lib.now()
    l.ReturnedOn = &now
    l.Copy.Available = true

    daysLate := int(now.Sub(l.Due).Hours() / 24)
    fine := lib.fines.FineFor(daysLate)
    l.Member.fines += fine

    for _, h := range lib.onReturn {
        h(l)
    }
    return fine, nil
}
```

Notice how the **design** is identical even though the languages are different: policies as data, the fine rule behind an interface, injected time, and observers as a list of functions.

## Ideas to extend it

1. **Reservations:** members can reserve a book that's out; when it's returned, the first person in the queue is notified (another observer!).
2. Add a `Repository` interface and save data to a JSON file or SQLite.
3. Add a `PremiumMember` policy with no fines — without changing the `Library` class.
4. Build a small CLI or HTTP API on top of the `Library` class.

🎉 **Congratulations — you've finished the OOP course!** Next, sharpen your problem-solving with [Data Structures & Algorithms](/dsa/).
