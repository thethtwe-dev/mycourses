# Project: CLI Task Manager

Let's combine everything — dataclasses, enums, files, JSON, error handling, type hints and tests — into a real command-line app.

```bash
$ python tasks.py add "Learn decorators" --priority high
Added #1: Learn decorators
$ python tasks.py add "Write tests"
Added #2: Write tests
$ python tasks.py list
#1 [ ] (high)   Learn decorators
#2 [ ] (medium) Write tests
$ python tasks.py done 1
Completed #1
```

## Project layout

```
task_manager/
├── tasks.py          # command-line interface
├── store.py          # data model + saving/loading
└── test_store.py     # tests
```

## The data model — `store.py`

<!-- check: file=store.py -->
```python
from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from enum import StrEnum
from pathlib import Path


class Priority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class Task:
    id: int
    title: str
    priority: Priority = Priority.MEDIUM
    done: bool = False


class TaskNotFoundError(Exception):
    pass


class TaskStore:
    def __init__(self, path: Path):
        self.path = path
        self.tasks: list[Task] = self._load()

    def _load(self) -> list[Task]:
        if not self.path.exists():
            return []
        raw = json.loads(self.path.read_text(encoding="utf-8"))
        return [Task(**{**t, "priority": Priority(t["priority"])}) for t in raw]

    def save(self) -> None:
        data = [asdict(t) for t in self.tasks]
        self.path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    def add(self, title: str, priority: Priority = Priority.MEDIUM) -> Task:
        next_id = max((t.id for t in self.tasks), default=0) + 1
        task = Task(next_id, title, priority)
        self.tasks.append(task)
        return task

    def get(self, task_id: int) -> Task:
        for t in self.tasks:
            if t.id == task_id:
                return t
        raise TaskNotFoundError(f"No task with id {task_id}")

    def complete(self, task_id: int) -> Task:
        task = self.get(task_id)
        task.done = True
        return task

    def remove(self, task_id: int) -> Task:
        task = self.get(task_id)
        self.tasks.remove(task)
        return task

    def pending(self) -> list[Task]:
        order = {Priority.HIGH: 0, Priority.MEDIUM: 1, Priority.LOW: 2}
        return sorted((t for t in self.tasks if not t.done), key=lambda t: order[t.priority])
```

## The command line — `tasks.py`

`argparse` (standard library) parses commands and options and generates `--help` for free.

<!-- check: file=tasks.py -->
```python
import argparse
import sys
from pathlib import Path

from store import Priority, TaskNotFoundError, TaskStore

DB = Path.home() / ".tasks.json"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="A tiny task manager")
    sub = parser.add_subparsers(dest="command", required=True)

    add_p = sub.add_parser("add", help="add a task")
    add_p.add_argument("title")
    add_p.add_argument("--priority", choices=[p.value for p in Priority], default="medium")

    list_p = sub.add_parser("list", help="list tasks")
    list_p.add_argument("--all", action="store_true", help="include completed tasks")

    for name in ("done", "remove"):
        p = sub.add_parser(name)
        p.add_argument("id", type=int)

    args = parser.parse_args(argv)
    store = TaskStore(DB)

    try:
        match args.command:
            case "add":
                task = store.add(args.title, Priority(args.priority))
                print(f"Added #{task.id}: {task.title}")
            case "list":
                tasks = store.tasks if args.all else store.pending()
                if not tasks:
                    print("Nothing to do 🎉")
                for t in tasks:
                    mark = "x" if t.done else " "
                    label = f"({t.priority})"
                    print(f"#{t.id} [{mark}] {label:<8} {t.title}")
            case "done":
                print(f"Completed #{store.complete(args.id).id}")
            case "remove":
                print(f"Removed #{store.remove(args.id).id}")
    except TaskNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    store.save()
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

## Tests — `test_store.py`

<!-- check: file=test_store.py -->
```python
import pytest
from store import Priority, TaskNotFoundError, TaskStore


@pytest.fixture
def store(tmp_path):
    return TaskStore(tmp_path / "tasks.json")   # tmp_path: a fresh temp folder per test


def test_add_assigns_increasing_ids(store):
    a = store.add("A")
    b = store.add("B")
    assert (a.id, b.id) == (1, 2)


def test_pending_sorted_by_priority(store):
    store.add("low", Priority.LOW)
    store.add("high", Priority.HIGH)
    assert [t.title for t in store.pending()] == ["high", "low"]


def test_complete_unknown_id_raises(store):
    with pytest.raises(TaskNotFoundError):
        store.complete(99)


def test_save_and_reload(store):
    store.add("persist me", Priority.HIGH)
    store.save()
    reloaded = TaskStore(store.path)
    assert reloaded.tasks[0].title == "persist me"
    assert reloaded.tasks[0].priority is Priority.HIGH
```

```bash
pytest -v
```

## Ideas to extend it

1. Add a `--due` date option (use `datetime.date.fromisoformat`) and an `overdue` command.
2. Add `edit <id> <new title>`.
3. Replace the JSON file with SQLite using the built-in `sqlite3` module.
4. Make it installable as a command with a `pyproject.toml` and `[project.scripts]`.

🎉 **Congratulations — you've finished the Python course!** Next, try the **OOP** and **Data Structures & Algorithms** courses.
