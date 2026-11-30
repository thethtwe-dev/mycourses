#!/usr/bin/env python3
"""
Check that the code examples in the course actually work.

  python3 scripts/check_code.py            # check everything
  python3 scripts/check_code.py dsa/ go/   # only paths containing these strings

What it does
------------
* Python  — every ```python block of a lesson is executed in order, in one
            shared namespace (so later blocks can use earlier definitions).
* Go      — every ```go block is compiled on its own. Missing context such as
            "undefined: x" is tolerated (blocks are often fragments), but
            syntax and type errors fail the check.
* SQL     — every ```sql block is executed in order against an in-memory
            SQLite database. Lessons under docs/sql/ start with the sample
            shop database (docs/public/sql/shop.sql) already loaded.
* TypeScript — ```ts blocks (the NestJS course). Loose snippets are type-checked
            with tsc, each as its own module; "cannot find name" errors are
            tolerated because snippets are often fragments. Needs
            `npm ci` in scripts/nest-fixture (Nest 12, TypeScript 6, Vitest).
* Projects — blocks marked with a file name are written to a folder and
            tested for real (pytest for Python, go vet + go test for Go,
            tsc + vitest for TypeScript).

Markers
-------
Put an HTML comment on the line(s) before a code block (or before a
`::: code-group`, which then applies to every block in the group).
They are invisible on the website.

  <!-- check: skip -->          don't check the next block / group
  <!-- check: skip-python -->   only skip Python blocks in the next group
  <!-- check: skip-go -->       only skip Go blocks in the next group
  <!-- check: error -->         the next block MUST fail (demonstrates an error)
  <!-- check: file=store.py --> write the next block to a project file
  <!-- check: run -->           run the next ```bash block (shell/git commands). Runnable
                                blocks of a lesson share one temporary folder and the
                                current directory carries over between blocks
  <!-- check: compose -->       validate the next YAML block with `docker compose config`
  <!-- check: smoke=/health --> (on a Dockerfile project file) when CHECK_DOCKER=1, build the
                                image, run it, and expect HTTP 200 from that path on port 8080
  <!-- check: docker-env=KEY=value --> (with smoke=) pass an environment variable to the
                                container; may be repeated
  <!-- check: postgres -->      run the next SQL block in PostgreSQL instead of SQLite
                                (needs psql and the PGHOST/PGUSER/... environment
                                variables; skipped with a warning otherwise)
"""
from __future__ import annotations

import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import textwrap
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
SHOP_SQL = DOCS / "public" / "sql" / "shop.sql"

MARKER = re.compile(r"<!--\s*check:\s*(.+?)\s*-->")
FENCE = re.compile(r"^```(\w+)")


@dataclass
class Block:
    lang: str
    code: str
    line: int
    flags: set[str] = field(default_factory=set)
    filename: str | None = None


def parse(path: Path) -> list[Block]:
    blocks: list[Block] = []
    pending: set[str] = set()
    group_flags: set[str] | None = None
    filename: str | None = None
    lines = path.read_text(encoding="utf-8").split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        m = MARKER.search(line)
        if m:
            for part in m.group(1).split(","):
                part = part.strip()
                if part.startswith("file="):
                    filename = part[5:]
                else:
                    pending.add(part)
            i += 1
            continue
        if line.startswith("::: code-group"):
            group_flags, pending = pending, set()
            i += 1
            continue
        if line.strip() == ":::" and group_flags is not None:
            group_flags = None
            i += 1
            continue
        f = FENCE.match(line)
        if f:
            fence = re.match(r"^(`{3,})", line).group(1)
            lang = f.group(1).lower()
            start = i + 1
            j = start
            while j < len(lines) and not lines[j].startswith(fence):
                j += 1
            flags = set(pending) | (group_flags or set())
            blocks.append(Block(lang, "\n".join(lines[start:j]) + "\n", start, flags, filename))
            pending, filename = set(), None
            i = j + 1
            continue
        if line.strip():
            pending, filename = set(), None  # markers must be right before a block
        i += 1
    return blocks


def skipped(b: Block) -> bool:
    return "skip" in b.flags or f"skip-{b.lang}" in b.flags


# ───────────────────────────── Python ─────────────────────────────

PY_RUNNER = r'''
import builtins, io, contextlib, json, sys, traceback, __main__
def _fake_input(prompt=""):
    p = str(prompt).lower()
    if "done" in p:
        return "done"
    if "(q" in p or "quit" in p:
        return "q"
    if "yes" in p:
        return "yes"
    return "5"
builtins.input = _fake_input
_blocks = json.load(open(sys.argv[1], encoding="utf-8"))
_failed = 0
for _b in _blocks:
    _err = None
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(_b["code"], f"line {_b['line']}", "exec"), vars(__main__))
    except BaseException as e:  # noqa: BLE001
        if isinstance(e, KeyboardInterrupt):
            raise
        _err = e
    if _b["expect_error"] and _err is None:
        print(f"  line {_b['line']}: expected an error, but the block ran fine"); _failed += 1
    elif not _b["expect_error"] and _err is not None:
        print(f"  line {_b['line']}: {type(_err).__name__}: {_err}"); _failed += 1
sys.exit(1 if _failed else 0)
'''


def check_python(path: Path, blocks: list[Block]) -> list[str]:
    import json

    todo = [
        {"code": b.code, "line": b.line, "expect_error": "error" in b.flags}
        for b in blocks
        if b.lang == "python" and not skipped(b) and not b.filename
    ]
    if not todo:
        return []
    with tempfile.TemporaryDirectory() as tmp:
        data = Path(tmp) / "blocks.json"
        data.write_text(json.dumps(todo), encoding="utf-8")
        runner = Path(tmp) / "runner.py"
        runner.write_text(PY_RUNNER, encoding="utf-8")
        work = Path(tmp) / "work"
        work.mkdir()
        try:
            r = subprocess.run(
                [sys.executable, str(runner), str(data)],
                cwd=work, capture_output=True, text=True, timeout=180,
                stdin=subprocess.DEVNULL,
            )
        except subprocess.TimeoutExpired:
            return ["  timed out after 180s"]
    if r.returncode == 0:
        return []
    out = (r.stdout + r.stderr).rstrip().splitlines()
    return out[-15:] or [f"  exit code {r.returncode}"]


# ───────────────────────────── Go ─────────────────────────────

GO_PKGS = {
    "fmt": "fmt", "errors": "errors", "strings": "strings", "strconv": "strconv",
    "os": "os", "slices": "slices", "maps": "maps", "sort": "sort", "math": "math",
    "cmp": "cmp", "time": "time", "sync": "sync", "context": "context",
    "http": "net/http", "json": "encoding/json", "log": "log", "io": "io",
    "iter": "iter", "heap": "container/heap", "list": "container/list",
    "rand": "math/rand/v2", "filepath": "path/filepath", "signal": "os/signal",
    "syscall": "syscall", "atomic": "sync/atomic", "testing": "testing",
    "httptest": "net/http/httptest", "sql": "database/sql", "bufio": "bufio",
    "bytes": "bytes", "unicode": "unicode", "utf8": "unicode/utf8",
}
EXTERNAL = ("errgroup.", "uuid.", "calc.", "pgx.", "sqlx.", "chi.", "gin.", "sqlite.")
GO_NOISE = (
    "undefined:", "declared and not used", "imported and not used", "redeclared",
    "missing return", "is not used", "too many errors", "has no field or method",
    "no new variables", "not enough arguments", "assignment mismatch",
    "invalid operation: operator ! not defined", "cannot use _ as value",
)


def go_imports(code: str) -> list[str]:
    return sorted({p for p in GO_PKGS if re.search(r"(?<![\w.])" + p + r"\.[A-Z]", code)})


def split_go(code: str) -> tuple[list[str], list[str]]:
    """Split a Go snippet into top-level declarations and loose statements."""
    lines = code.split("\n")
    decls, stmts = [], []
    i = 0
    while i < len(lines):
        line = lines[i]
        if re.match(r"^(func|type|var|const)\b", line):
            block = [line]
            if re.sub(r"\s*//.*$", "", line).rstrip().endswith(("{", "(")):
                i += 1
                while i < len(lines) and lines[i] not in ("}", ")"):
                    block.append(lines[i])
                    i += 1
                if i < len(lines):
                    block.append(lines[i])
            decls.append("\n".join(block))
        elif line.startswith("import"):
            if line.rstrip().endswith("("):
                while i < len(lines) and lines[i] != ")":
                    i += 1
        elif line.startswith("package"):
            pass
        else:
            stmts.append(line)
        i += 1
    return decls, stmts


def go_build(code: str, workdir: Path) -> list[str]:
    workdir.mkdir(parents=True, exist_ok=True)
    (workdir / "go.mod").write_text("module snippet\n\ngo 1.24\n")
    header = "package main\n\nimport (\n" + "".join(f'\t"{GO_PKGS[p]}"\n' for p in go_imports(code)) + ")\n\n"
    (workdir / "main.go").write_text(header + code)
    r = subprocess.run(["go", "build", "-o", os.devnull, "."], cwd=workdir, capture_output=True, text=True)
    return [
        l for l in (r.stdout + r.stderr).splitlines()
        if l.startswith("./main.go") and not any(n in l for n in GO_NOISE)
    ]


def go_build_exact(code: str, workdir: Path) -> list[str]:
    workdir.mkdir(parents=True, exist_ok=True)
    (workdir / "go.mod").write_text("module snippet\n\ngo 1.24\n")
    (workdir / "main.go").write_text(code)
    r = subprocess.run(["go", "vet", "."], cwd=workdir, capture_output=True, text=True)
    if r.returncode == 0:
        return []
    return [l for l in (r.stdout + r.stderr).splitlines() if not l.startswith("#")] or ["go vet failed"]


def check_go(path: Path, blocks: list[Block], tmp: Path) -> list[str]:
    errors = []
    for n, b in enumerate(blocks):
        if b.lang != "go" or skipped(b) or b.filename:
            continue
        if any(e in b.code for e in EXTERNAL):
            continue
        if re.search(r"^package main\b", b.code, re.M) and "func main()" in b.code:
            # a complete program: compile it exactly as written (strict)
            errs = go_build_exact(b.code, tmp / f"go{n}")
            if "error" in b.flags:
                if not errs:
                    errors.append(f"  line {b.line}: expected a compile error")
            else:
                errors += [f"  line {b.line}: {e}" for e in errs[:5]]
            continue
        decls, stmts = split_go(b.code)
        decls = [re.sub(r"^func main\(\)", "func main_()", d) for d in decls]
        program = "\n\n".join(decls) + "\n\nfunc main() {\n" + "\n".join(stmts) + "\n}\n"
        errs = go_build(program, tmp / f"go{n}")
        if "error" in b.flags:
            if not errs:
                errors.append(f"  line {b.line}: expected a compile error")
        else:
            errors += [f"  line {b.line}: {e.split(': ', 1)[-1]}" for e in errs[:5]]
    return errors


# ───────────────────────────── SQL ─────────────────────────────

def check_sql(path: Path, blocks: list[Block]) -> list[str]:
    todo = [b for b in blocks if b.lang == "sql" and not skipped(b) and "postgres" not in b.flags]
    if not todo:
        return []
    db = sqlite3.connect(":memory:", isolation_level=None)  # autocommit, like the sqlite3 CLI
    if "/sql/" in path.as_posix() and SHOP_SQL.exists():
        db.executescript(SHOP_SQL.read_text(encoding="utf-8"))
    errors = []
    for b in todo:
        try:
            db.executescript(b.code)
            ok = True
        except sqlite3.Error as e:
            ok = False
            msg = str(e)
        if "error" in b.flags and ok:
            errors.append(f"  line {b.line}: expected an SQL error, but it ran fine")
        elif "error" not in b.flags and not ok:
            errors.append(f"  line {b.line}: {msg}")
    return errors


# ───────────────────────────── PostgreSQL ─────────────────────────────

def postgres_available() -> bool:
    return shutil.which("psql") is not None and bool(os.environ.get("PGHOST"))


def psql(args: list[str], sql: str | None = None, db: str = "postgres") -> subprocess.CompletedProcess:
    return subprocess.run(
        ["psql", "-X", "-q", "-v", "ON_ERROR_STOP=1", "-d", db, *args],
        input=sql, capture_output=True, text=True, timeout=120,
    )


def check_postgres(path: Path, blocks: list[Block]) -> list[str]:
    todo = [b for b in blocks if b.lang == "sql" and "postgres" in b.flags and not skipped(b)]
    if not todo or not postgres_available():
        return []
    name = "check_" + re.sub(r"\W", "_", path.stem)[:40]
    psql(["-c", f"DROP DATABASE IF EXISTS {name}"])
    r = psql(["-c", f"CREATE DATABASE {name}"])
    if r.returncode:
        return [f"  could not create database: {r.stderr.strip()}"]
    errors = []
    try:
        if "/sql/" in path.as_posix():
            psql(["-f", str(SHOP_SQL)], db=name)
        for b in todo:
            r = psql([], sql=b.code, db=name)
            failed = r.returncode != 0
            if "error" in b.flags and not failed:
                errors.append(f"  line {b.line}: expected a PostgreSQL error, but it ran fine")
            elif "error" not in b.flags and failed:
                msg = next((l for l in r.stderr.splitlines() if "ERROR" in l), r.stderr.strip())
                errors.append(f"  line {b.line} (postgres): {msg}")
    finally:
        psql(["-c", f"DROP DATABASE IF EXISTS {name}"])
    return errors


# ───────────────────────────── Shell (git) ─────────────────────────────

SHELL_LANGS = ("bash", "sh", "shell")


def check_shell(path: Path, blocks: list[Block], tmp: Path) -> list[str]:
    todo = [b for b in blocks if b.lang in SHELL_LANGS and "run" in b.flags and not skipped(b)]
    if not todo:
        return []
    home = tmp / "home"
    work = tmp / "work"
    home.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    state = tmp / "cwd"
    state.write_text(str(work))
    env = {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
        "HOME": str(home),
        "TERM": "dumb",
        "LANG": "C.UTF-8",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_EDITOR": "true",          # never open an editor
        "GIT_PAGER": "cat",
        "PAGER": "cat",
        "GIT_TERMINAL_PROMPT": "0",
        "WORK": str(work),             # lessons may use $WORK as a scratch root
    }
    # a fresh git identity, like a learner who followed lesson 1
    for k, v in (("user.name", "Learner"), ("user.email", "learner@example.com"),
                 ("init.defaultBranch", "main"), ("advice.detachedHead", "false")):
        subprocess.run(["git", "config", "--global", k, v], env=env, check=True)

    errors = []
    for b in todo:
        script = (
            f'cd "$(cat {state})"\n'
            f'trap \'pwd > {state}\' EXIT\n'
            "set -eo pipefail\n" + b.code
        )
        try:
            r = subprocess.run(["bash", "-c", script], env=env, capture_output=True,
                               text=True, timeout=60, stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            errors.append(f"  line {b.line}: timed out")
            continue
        if os.environ.get("CHECK_SHOW_OUTPUT"):
            print(f"--- {path.name}:{b.line} (exit {r.returncode})\n{r.stdout}{r.stderr}", end="")
        if "error" in b.flags and r.returncode == 0:
            errors.append(f"  line {b.line}: expected the commands to fail, but they succeeded")
        elif "error" not in b.flags and r.returncode != 0:
            out = (r.stdout + r.stderr).strip().splitlines()[-6:]
            errors.append(f"  line {b.line}: exit code {r.returncode}")
            errors += ["    " + l for l in out]
    return errors


# ───────────────────────────── YAML ─────────────────────────────

def check_yaml(path: Path, blocks: list[Block]) -> list[str]:
    todo = [b for b in blocks if b.lang in ("yaml", "yml") and not skipped(b)]
    if not todo:
        return []
    try:
        import yaml  # PyYAML
    except ImportError:
        return []
    errors = []
    for b in todo:
        try:
            yaml.safe_load(b.code)
        except yaml.YAMLError as e:
            errors.append(f"  line {b.line}: invalid YAML: {str(e).splitlines()[0]}")
            continue
        if "compose" in b.flags and docker_available():
            with tempfile.TemporaryDirectory() as t:
                f = Path(t) / "compose.yaml"
                f.write_text(b.code, encoding="utf-8")
                # env files referenced by the example may not exist; create empty ones
                for envfile in re.findall(r"env_file:\s*\n?\s*-?\s*([\w./-]+)", b.code):
                    (Path(t) / envfile).parent.mkdir(parents=True, exist_ok=True)
                    (Path(t) / envfile).touch()
                r = subprocess.run(["docker", "compose", "-f", str(f), "config", "-q"],
                                   cwd=t, capture_output=True, text=True, timeout=60,
                                   env={**os.environ, "POSTGRES_PASSWORD": "x", "DB_PASSWORD": "x"})
                if r.returncode:
                    errors.append(f"  line {b.line}: docker compose config: {r.stderr.strip()[:300]}")
    return errors


def docker_available() -> bool:
    if shutil.which("docker") is None:
        return False
    return subprocess.run(["docker", "info"], capture_output=True).returncode == 0


# ───────────────────────────── Projects ─────────────────────────────

def check_projects(path: Path, blocks: list[Block], tmp: Path) -> list[str]:
    files = [b for b in blocks if b.filename and not skipped(b)]
    if not files:
        return []
    errors = []
    proj_root = tmp / "project"
    for lang in ("python", "go"):
        group = [b for b in files if b.lang == lang]
        if not group:
            continue
        proj = proj_root
        proj.mkdir(parents=True, exist_ok=True)
        for b in group + [x for x in files if x.lang not in ("python", "go")]:
            target = proj / b.filename
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(b.code, encoding="utf-8")
        if lang == "python":
            cmd = [[sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"]]
        else:
            if not (proj / "go.mod").exists():
                (proj / "go.mod").write_text("module project\n\ngo 1.24\n")
            cmd = [["go", "vet", "./..."], ["go", "test", "-race", "./..."]]
        for c in cmd:
            r = subprocess.run(c, cwd=proj, capture_output=True, text=True, timeout=300)
            if r.returncode == 5 and "pytest" in c:
                continue                      # pytest exit 5 = no tests in this project; fine
            if r.returncode != 0:
                errors.append(f"  project ({' '.join(c[:3])}) failed:")
                errors += ["    " + l for l in (r.stdout + r.stderr).strip().splitlines()[-12:]]
                break
    errors += check_docker_project(path, files, proj_root)
    return errors


def check_docker_project(path: Path, files: list[Block], proj: Path) -> list[str]:
    dockerfiles = [b for b in files if b.filename and b.filename.endswith("Dockerfile")]
    if not dockerfiles:
        return []
    if not os.environ.get("CHECK_DOCKER") or not docker_available():
        return []
    proj.mkdir(parents=True, exist_ok=True)
    for b in files:  # make sure every project file exists (non-python/go projects)
        target = proj / b.filename
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(b.code, encoding="utf-8")
    errors = []
    for d in dockerfiles:
        tag = "check-" + re.sub(r"\W", "-", path.stem).lower()
        ctx = proj / Path(d.filename).parent
        r = subprocess.run(["docker", "build", "-q", "-t", tag, "-f", str(proj / d.filename), str(ctx)],
                           capture_output=True, text=True, timeout=900)
        if r.returncode:
            errors.append(f"  line {d.line}: docker build failed:")
            errors += ["    " + l for l in (r.stdout + r.stderr).strip().splitlines()[-15:]]
            continue
        smoke = next((f.split("=", 1)[1] for f in d.flags if f.startswith("smoke=")), None)
        print(f"   🐳 built {tag}", flush=True)
        if not smoke:
            continue
        name = tag + "-run"
        subprocess.run(["docker", "rm", "-f", name], capture_output=True)
        env_args = []
        for f in sorted(d.flags):
            if f.startswith("docker-env="):
                env_args += ["-e", f.split("=", 1)[1]]
        r = subprocess.run(["docker", "run", "-d", "--name", name, "-p", "18080:8080", *env_args, tag],
                           capture_output=True, text=True)
        if r.returncode:
            errors.append(f"  line {d.line}: docker run failed: {r.stderr.strip()}")
            continue
        import time
        import urllib.request
        ok = False
        for _ in range(30):
            try:
                with urllib.request.urlopen(f"http://localhost:18080{smoke}", timeout=2) as resp:
                    ok = resp.status == 200
                    break
            except Exception:  # noqa: BLE001
                time.sleep(1)
        if ok:
            print(f"   🐳 {tag}: GET {smoke} → 200", flush=True)
        if not ok:
            logs = subprocess.run(["docker", "logs", name], capture_output=True, text=True)
            errors.append(f"  line {d.line}: container did not answer 200 on {smoke}")
            errors += ["    " + l for l in (logs.stdout + logs.stderr).strip().splitlines()[-10:]]
        subprocess.run(["docker", "rm", "-f", name], capture_output=True)
    return errors


# ───────────────────────────── TypeScript (NestJS) ─────────────────────────────

TS_LANGS = ("ts", "typescript")
NEST_FIXTURE = ROOT / "scripts" / "nest-fixture"
# Errors that only mean "this snippet is a fragment of a bigger app"
TS_NOISE = (
    "TS2304",  # Cannot find name 'X'
    "TS2552",  # Cannot find name 'X'. Did you mean 'Y'?
    "TS2503",  # Cannot find namespace 'X'
    "TS2582",  # Cannot find name 'describe' (test helpers outside a spec file)
)
TS_CONFIG = """{
  "compilerOptions": {
    "module": "nodenext",
    "moduleResolution": "nodenext",
    "resolvePackageJsonExports": true,
    "esModuleInterop": true,
    "isolatedModules": true,
    "emitDecoratorMetadata": true,
    "experimentalDecorators": true,
    "allowSyntheticDefaultImports": true,
    "target": "ES2023",
    "skipLibCheck": true,
    "strict": true,
    "strictPropertyInitialization": false,
    "types": ["vitest/globals", "node"]
  }
}
"""
VITEST_CONFIG = """import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: { globals: true, root: './', include: ['**/*.spec.ts', '**/*.e2e-spec.ts'], testTimeout: 20000 },
});
"""


def ts_tools() -> tuple[Path, Path] | None:
    bin_dir = NEST_FIXTURE / "node_modules" / ".bin"
    tsc, vitest = bin_dir / "tsc", bin_dir / "vitest"
    return (tsc, vitest) if tsc.exists() and vitest.exists() else None


def ts_prepare(folder: Path, files: dict[str, str]) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    defaults = {
        "package.json": '{ "name": "lesson", "private": true, "type": "module" }\n',
        "tsconfig.json": TS_CONFIG,
        "vitest.config.ts": VITEST_CONFIG,
    }
    for name, text in {**defaults, **files}.items():
        target = folder / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    (folder / "node_modules").symlink_to(NEST_FIXTURE / "node_modules", target_is_directory=True)


def tsc_errors(folder: Path, tsc: Path) -> list[str]:
    r = subprocess.run([str(tsc), "-p", ".", "--noEmit", "--pretty", "false"],
                       cwd=folder, capture_output=True, text=True, timeout=300)
    # keep only the first line of each diagnostic
    return [l for l in r.stdout.splitlines() if re.search(r"error TS\d+", l)]


def check_typescript(path: Path, blocks: list[Block], tmp: Path) -> list[str]:
    ts_blocks = [b for b in blocks if b.lang in TS_LANGS and not skipped(b)]
    if not ts_blocks:
        return []
    tools = ts_tools()
    if tools is None:
        return []
    tsc, vitest = tools
    errors: list[str] = []

    # 1. The project: every file= block, compiled strictly, then its tests are run
    project = {b.filename: b.code for b in blocks
               if b.filename and not skipped(b) and not b.filename.endswith("Dockerfile")}
    if any(name.endswith(".ts") for name in project):
        proj = tmp / "ts-project"
        ts_prepare(proj, project)
        errs = tsc_errors(proj, tsc)
        if errs:
            errors.append("  project (tsc) failed:")
            errors += ["    " + e for e in errs[:12]]
        elif any(re.search(r"\.(e2e-)?spec\.ts$", n) for n in project):
            r = subprocess.run([str(vitest), "run", "--reporter=dot"], cwd=proj,
                               capture_output=True, text=True, timeout=600)
            if r.returncode:
                errors.append("  project (vitest) failed:")
                errors += ["    " + l for l in (r.stdout + r.stderr).strip().splitlines()[-25:]]

    # 2. Loose snippets: each one is its own module; "missing name" errors are tolerated.
    #    A relative import that names a project file of the lesson (by file name) is
    #    pointed at that file, so the snippet is checked against the real types.
    snippets = [b for b in ts_blocks if not b.filename]
    if snippets:
        snip = tmp / "ts-snippets"
        project_ts = {n: c for n, c in project.items() if n.endswith(".ts")}

        def relink(m: re.Match) -> str:
            wanted = Path(m.group(2)).name.removesuffix(".js") + ".ts"
            hits = [n for n in project_ts if Path(n).name == wanted]
            if len(hits) != 1:
                return m.group(0)
            return f"{m.group(1)}../{hits[0].removesuffix('.ts')}.js{m.group(3)}"

        files = dict(project_ts)
        for n, b in enumerate(snippets):
            code = re.sub(r"""(from\s+['"])(\.{1,2}/[^'"]+?\.js)(['"])""", relink, b.code)
            files[f"snippets/s{n}.ts"] = code + "\nexport {};\n"
        ts_prepare(snip, files)
        found = tsc_errors(snip, tsc)
        by_file: dict[int, list[str]] = {}
        for e in found:
            m = re.match(r"snippets/s(\d+)\.ts\((\d+),\d+\): error (TS\d+): (.*)", e)
            if not m:
                if not e.startswith("snippets/"):
                    continue  # project files are checked strictly in step 1
                errors.append(f"  {e}")
                continue
            n, line, code, msg = int(m.group(1)), int(m.group(2)), m.group(3), m.group(4)
            if code in TS_NOISE:
                continue
            if code == "TS2307" and re.search(r"'\.\.?/", msg):
                continue  # a relative import of a file that is not shown in the lesson
            by_file.setdefault(n, []).append(f"{code}: {msg}  (block line +{line})")
        for n, b in enumerate(snippets):
            errs = by_file.get(n, [])
            if "error" in b.flags:
                if not errs:
                    errors.append(f"  line {b.line}: expected a TypeScript error")
            else:
                errors += [f"  line {b.line}: {e}" for e in errs[:5]]
    return errors


# ───────────────────────────── main ─────────────────────────────

def main() -> int:
    only = sys.argv[1:]
    files = sorted(p for p in DOCS.rglob("*.md") if "node_modules" not in p.parts)
    failed = 0
    checked = 0
    have_go = shutil.which("go") is not None
    for path in files:
        rel = path.relative_to(DOCS).as_posix()
        if only and not any(o in rel for o in only):
            continue
        blocks = parse(path)
        if not blocks:
            continue
        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t)
            problems = check_python(path, blocks) + check_sql(path, blocks) + check_postgres(path, blocks)
            if have_go:
                problems += check_go(path, blocks, tmp)
            problems += check_shell(path, blocks, tmp) + check_yaml(path, blocks)
            problems += check_projects(path, blocks, tmp)
            problems += check_typescript(path, blocks, tmp)
        checked += 1
        if problems:
            failed += 1
            print(f"❌ {rel}")
            print("\n".join(problems))
        else:
            print(f"✅ {rel}")
    if not have_go:
        print("⚠️  Go is not installed — Go blocks were not checked")
    if ts_tools() is None:
        print("⚠️  scripts/nest-fixture is not installed (npm ci) — TypeScript blocks were not checked")
    if not postgres_available():
        print("⚠️  PostgreSQL is not configured (PGHOST) — PostgreSQL blocks were not checked")
    print(f"\n{checked - failed}/{checked} lessons passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
