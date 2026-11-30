# 📚 My Courses

Beginner-friendly programming courses, in **English** and **Myanmar (မြန်မာ)** — every course is available in both languages.

🌐 **Site:** https://thethtwe-dev.github.io/mycourses/
🇲🇲 **မြန်မာ version:** https://thethtwe-dev.github.io/mycourses/my/

[![Deploy to GitHub Pages](https://github.com/thethtwe-dev/mycourses/actions/workflows/deploy.yml/badge.svg)](https://github.com/thethtwe-dev/mycourses/actions/workflows/deploy.yml)

## Courses

| Course | Lessons | English | မြန်မာ |
|---|---|---|---|
| 🐍 Python | 20 — basics → decorators, async, CLI project | [Read](https://thethtwe-dev.github.io/mycourses/python/) | [ဖတ်မယ်](https://thethtwe-dev.github.io/mycourses/my/python/) ✅ |
| 🐹 Go | 19 — basics → concurrency, HTTP, REST API project | [Read](https://thethtwe-dev.github.io/mycourses/go/) | [ဖတ်မယ်](https://thethtwe-dev.github.io/mycourses/my/go/) ✅ |
| 🧩 OOP | 10 — classes → SOLID, design patterns (Python + Go) | [Read](https://thethtwe-dev.github.io/mycourses/oop/) | [ဖတ်မယ်](https://thethtwe-dev.github.io/mycourses/my/oop/) ✅ |
| 🧠 DSA | 14 — Big-O → graphs, DP, backtracking (Python + Go) | [Read](https://thethtwe-dev.github.io/mycourses/dsa/) | [ဖတ်မယ်](https://thethtwe-dev.github.io/mycourses/my/dsa/) ✅ |
| 🗄️ SQL | 14 — queries, design, window functions, indexes, PostgreSQL, Python/Go | [Read](https://thethtwe-dev.github.io/mycourses/sql/) | [ဖတ်မယ်](https://thethtwe-dev.github.io/mycourses/my/sql/) ✅ |
| 🌿 Git | 13 — commits, branches, rebase, PRs, recovery, GitHub Actions | [Read](https://thethtwe-dev.github.io/mycourses/git/) | [ဖတ်မယ်](https://thethtwe-dev.github.io/mycourses/my/git/) ✅ |
| 🔌 REST APIs | 12 — HTTP, REST design, auth, caching, security, FastAPI, URL shortener project | [Read](https://thethtwe-dev.github.io/mycourses/api/) | [ဖတ်မယ်](https://thethtwe-dev.github.io/mycourses/my/api/) ✅ |
| 🐳 Docker | 12 — containers, Dockerfiles, Compose, HTTPS, CI/CD, deploying the shortener | [Read](https://thethtwe-dev.github.io/mycourses/docker/) | [ဖတ်မယ်](https://thethtwe-dev.github.io/mycourses/my/docker/) ✅ |
| 🦁 NestJS | 12 — TypeScript, DI, modules, validation, TypeORM, JWT, OpenAPI, WebSockets, Bookmarks API project | [Read](https://thethtwe-dev.github.io/mycourses/nest/) | [ဖတ်မယ်](https://thethtwe-dev.github.io/mycourses/my/nest/) ✅ |

Every course is split into **🌱 Beginner**, **🌿 Intermediate** and **🌳 Advanced** levels, and every exercise has a worked solution.

More courses are planned.

## Project structure

```
mycourses/
├── docs/
│   ├── index.md                   # English home page
│   ├── python/                    # one folder per course
│   │   ├── index.md               # course introduction + outline
│   │   ├── beginner/              # 🌱 lessons: 01-xxx.md, 02-xxx.md, ...
│   │   ├── intermediate/          # 🌿
│   │   └── advanced/              # 🌳
│   ├── go/ oop/ dsa/ sql/ git/ api/ docker/ nest/   # same layout
│   ├── public/sql/shop.sql        # sample database for the SQL course
│   ├── my/                        # Myanmar version — mirrors the layout above
│   │   ├── index.md
│   │   ├── python/beginner/...
│   │   └── go/beginner/...
│   └── .vitepress/
│       ├── config.mts             # site settings, course list, languages, sidebar
│       └── theme/                 # Myanmar font and custom styles
├── scripts/check_code.py          # runs every code example (used by CI)
├── scripts/check_translation.py   # keeps docs/my/ code identical to English (CI)
├── scripts/fill_sql_results.py    # fills in SQL result tables
├── .github/workflows/deploy.yml   # check → build → deploy to GitHub Pages
└── package.json
```

## Run locally

Requires [Node.js](https://nodejs.org) 18 or newer.

```bash
npm install
npm run dev
```

Then open http://localhost:5173/mycourses/ in your browser.

| Command | What it does |
|---|---|
| `npm run dev` | Start the local dev server (changes show instantly) |
| `npm run build` | Build the site for production |
| `npm run preview` | Preview the production build locally |

## Adding a lesson

Add a numbered markdown file to the right **level folder** of a course:

```
docs/go/intermediate/08-reflection.md        # English
docs/my/go/intermediate/08-reflection.md     # Myanmar (same path under my/)
```

Start the file with a heading such as `# Reflection`. The sidebar is built **automatically**: lessons are grouped by level (Beginner → Intermediate → Advanced) and sorted by file name, so keep the `01-`, `02-` prefixes. Also add a link to the course's `index.md` outline.

Use the **same path** under `docs/my/` for the Myanmar translation, so the language switcher links the two pages together.

Translations translate the prose only — **code blocks, `<!-- check -->` markers and relative links stay exactly as in English**. CI enforces this:

```bash
python3 scripts/check_translation.py          # every translated page
python3 scripts/check_translation.py python/  # only one course
```

### Showing Python and Go side by side

````md
::: code-group
```python [Python]
print("hi")
```

```go [Go]
fmt.Println("hi")
```
:::
````

## Adding a course

For example, a Rust course:

1. Create `docs/rust/index.md` (course introduction) and lessons in `docs/rust/beginner/`, `intermediate/`, `advanced/`
2. Add one line to the `courses` list in `docs/.vitepress/config.mts` (`group` decides which dropdown in the top menu it appears in):
   ```ts
   const courses = [
     // ...
     { dir: 'nest', text: 'NestJS', group: 'Backend' },
     { dir: 'rust', text: 'Rust', group: 'Languages' }, // 👈 new
   ]
   ```
3. Optionally add a card to `features` in `docs/index.md`

The nav bar and sidebar update automatically. When you're ready for the Myanmar version, create `docs/my/rust/` — it shows up in the Myanmar nav as soon as the folder exists.

## Checking the code examples

Every Python, Go, SQL, TypeScript, shell (Git) and YAML example is checked automatically before the site is deployed:

```bash
pip install pytest pyyaml "fastapi[standard]"
(cd scripts/nest-fixture && npm ci)      # NestJS 12, TypeScript 6, Vitest — for the NestJS course
python3 scripts/check_code.py            # everything
python3 scripts/check_code.py dsa/ go/   # only some courses
```

- **Python** blocks run in order (later blocks can use earlier definitions). Solutions use `assert`s, so they're really tested.
- **Go** blocks are compiled; complete programs are compiled exactly as written.
- **SQL** blocks run against SQLite with the sample shop database loaded; blocks marked `postgres` run on a real PostgreSQL in CI.
- **TypeScript** blocks (NestJS) are type-checked with `tsc`. Loose snippets are checked one by one ("cannot find name" is tolerated for fragments, and a relative import of a file from the same lesson's project is linked to it).
- **Shell** blocks marked `run` (the Git course) are executed in a fresh folder with their own Git identity.
- **YAML** blocks are parsed; blocks marked `compose` are validated with `docker compose config`.
- **Dockerfiles** in project lessons are built in CI (`CHECK_DOCKER=1`), started, and must answer an HTTP health check.
- **Projects** (files marked with `file=...`) run their real test suites (`pytest`, `go test`, `vitest`).

Mark intentional fragments with invisible HTML comments just before a code block:

```md
<!-- check: skip -->          don't check this block
<!-- check: error -->         this block must fail (e.g. a constraint-violation demo)
<!-- check: file=store.go --> part of a multi-file project
<!-- check: postgres -->      run this SQL on PostgreSQL
<!-- check: run -->           execute this bash block (add `, error` if it must fail)
<!-- check: compose -->       validate with docker compose config
<!-- check: file=Dockerfile, smoke=/health -->  build, run and health-check (CI)
<!-- check: file=Dockerfile, smoke=/health, docker-env=KEY=value -->  ...with an env variable
```

For SQL lessons, write `{{result}}` on the line after a query and run `python3 scripts/fill_sql_results.py` to insert the real result table.

## Markdown extras

VitePress custom containers:

```md
::: tip Title
A helpful tip
:::

::: warning
Something to watch out for
:::

::: info
A note
:::
```

## Deploy

Every push to `main` builds the site with GitHub Actions and publishes it to GitHub Pages.

## Built with

- [VitePress](https://vitepress.dev)
- [Ubuntu](https://design.ubuntu.com/font) font (Ubuntu Font Licence) via [@fontsource/ubuntu](https://fontsource.org/fonts/ubuntu)
- [Pyidaungsu](https://github.com/mcfnlp/Pyidaungsu) Myanmar font (SIL Open Font License) — self-hosted in `docs/.vitepress/theme/fonts/`
