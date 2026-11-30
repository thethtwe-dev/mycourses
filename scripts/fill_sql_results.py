#!/usr/bin/env python3
"""
Fill in query results for the SQL course.

Write {{result}} on the line right after a ```sql block. This script runs the
lesson's SQL blocks in order against the sample shop database (exactly like
the code checker does) and replaces {{result}} with a table of the output of
the block's last statement. Re-running refreshes existing result tables.

  python3 scripts/fill_sql_results.py
"""
from __future__ import annotations

import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import csv
import io

from check_code import DOCS, SHOP_SQL, parse, postgres_available, psql, skipped  # noqa: E402

START, END = "<!-- result -->", "<!-- /result -->"
MAX_ROWS = 12


def split_statements(sql: str) -> list[str]:
    stmts, buf = [], ""
    for line in sql.splitlines(keepends=True):
        buf += line
        if sqlite3.complete_statement(buf):
            if buf.strip():
                stmts.append(buf)
            buf = ""
    if buf.strip() and not buf.strip().startswith("--"):
        stmts.append(buf)
    return stmts


def fmt(v) -> str:
    if v is None:
        return "*NULL*"
    if isinstance(v, float) and v.is_integer():
        return f"{v:.1f}"
    return str(v).replace("|", "\\|")


def table(cur: sqlite3.Cursor) -> str:
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows[:MAX_ROWS]:
        out.append("| " + " | ".join(fmt(v) for v in r) + " |")
    if len(rows) > MAX_ROWS:
        out.append(f"| … {len(rows) - MAX_ROWS} more rows |" + " |" * (len(cols) - 1))
    if not rows:
        out.append("| *(no rows)* |" + " |" * (len(cols) - 1))
    return "\n".join(out)


def pg_table(csv_text: str) -> str:
    rows = list(csv.reader(io.StringIO(csv_text)))
    if not rows:
        return ""
    cols, data = rows[0], rows[1:]
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in data[:MAX_ROWS]:
        out.append("| " + " | ".join((v.replace("|", "\\|") if v != "" else "*NULL*") for v in r) + " |")
    if len(data) > MAX_ROWS:
        out.append(f"| … {len(data) - MAX_ROWS} more rows |" + " |" * (len(cols) - 1))
    if not data:
        out.append("| *(no rows)* |" + " |" * (len(cols) - 1))
    return "\n".join(out)


def process(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    # turn previously generated tables back into placeholders, then regenerate
    text = re.sub(re.escape(START) + r".*?" + re.escape(END), "{{result}}", text, flags=re.S)
    if "{{result}}" not in text:
        return False
    path.write_text(text, encoding="utf-8")
    lines = text.split("\n")

    db = sqlite3.connect(":memory:", isolation_level=None)  # autocommit, like the sqlite3 CLI
    db.executescript(SHOP_SQL.read_text(encoding="utf-8"))
    results: dict[int, str] = {}
    blocks = parse(path)
    pg_db = None
    if any("postgres" in b.flags for b in blocks if b.lang == "sql") and postgres_available():
        pg_db = "fill_" + re.sub(r"\W", "_", path.stem)[:40]
        psql(["-c", f"DROP DATABASE IF EXISTS {pg_db}"])
        psql(["-c", f"CREATE DATABASE {pg_db}"])
        psql(["-f", str(SHOP_SQL)], db=pg_db)
    for b in blocks:
        if b.lang != "sql" or skipped(b):
            continue
        j = b.line + b.code.count("\n") + 1
        if "postgres" in b.flags:
            if pg_db is None:
                continue
            stmts = split_statements(b.code)
            if len(stmts) > 1:
                r = psql([], sql="".join(stmts[:-1]), db=pg_db)
                if r.returncode and "error" not in b.flags:
                    raise SystemExit(f"{path}:{b.line}: {r.stderr}")
            r = psql(["--csv", "-c", stmts[-1]], db=pg_db)
            if r.returncode and "error" not in b.flags:
                raise SystemExit(f"{path}:{b.line}: {r.stderr}")
            if j < len(lines) and lines[j].strip() == "{{result}}" and r.stdout.strip():
                results[j] = pg_table(r.stdout)
            continue
        stmts = split_statements(b.code)
        try:
            if len(stmts) > 1:
                db.executescript("".join(stmts[:-1]))
            cur = db.execute(stmts[-1]) if stmts else None
        except sqlite3.Error as e:
            if "error" in b.flags:
                continue
            raise SystemExit(f"{path}:{b.line}: {e}")
        if j < len(lines) and lines[j].strip() == "{{result}}" and cur is not None and cur.description:
            results[j] = table(cur)

    if pg_db:
        psql(["-c", f"DROP DATABASE IF EXISTS {pg_db}"])
    for j, tbl in results.items():
        lines[j] = f"{START}\n{tbl}\n{END}"
    left = sum(1 for l in lines if l.strip() == "{{result}}")
    if left:
        print(f"⚠️  {path.relative_to(DOCS)}: {left} placeholder(s) without a matching query")
    path.write_text("\n".join(lines), encoding="utf-8")
    return True


if __name__ == "__main__":
    for p in sorted((DOCS / "sql").rglob("*.md")):
        if process(p):
            print("filled", p.relative_to(DOCS))
