# 📚 My Courses

Beginner-friendly programming courses, written in **English** first, with **Myanmar (မြန်မာ)** versions added afterwards.

🌐 **Site:** https://thethtwe-dev.github.io/mycourses/
🇲🇲 **မြန်မာ version:** https://thethtwe-dev.github.io/mycourses/my/

[![Deploy to GitHub Pages](https://github.com/thethtwe-dev/mycourses/actions/workflows/deploy.yml/badge.svg)](https://github.com/thethtwe-dev/mycourses/actions/workflows/deploy.yml)

## Courses

| Course | About | English | မြန်မာ |
|---|---|---|---|
| 🐍 Python | Easy to read and write — popular for AI/ML, data and automation | [Read](https://thethtwe-dev.github.io/mycourses/python/) | [ဖတ်မယ်](https://thethtwe-dev.github.io/mycourses/my/python/) |
| 🐹 Go | Fast, simple and built for concurrency — great for backends and cloud tools | [Read](https://thethtwe-dev.github.io/mycourses/go/) | [ဖတ်မယ်](https://thethtwe-dev.github.io/mycourses/my/go/) |

More courses (NestJS and others) are coming.

## Project structure

```
mycourses/
├── docs/
│   ├── index.md                   # English home page
│   ├── python/                    # Python course (English)
│   │   ├── index.md
│   │   └── 01-getting-started.md
│   ├── go/                        # Go course (English)
│   │   ├── index.md
│   │   └── 01-getting-started.md
│   ├── my/                        # Myanmar version — same layout as above
│   │   ├── index.md
│   │   ├── python/
│   │   └── go/
│   └── .vitepress/
│       ├── config.mts             # Site settings, course list, languages, sidebar
│       └── theme/                 # Myanmar font and custom styles
├── .github/workflows/deploy.yml   # Auto deploy to GitHub Pages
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

Add a numbered markdown file to the course folder:

```
docs/go/02-loops.md        # English
docs/my/go/02-loops.md     # Myanmar (same file name)
```

Start the file with a heading such as `# 2. Loops`. The sidebar is built **automatically** from these headings, sorted by file name — so keep the `01-`, `02-` prefixes.

Use the **same file name** in `docs/my/...` for the Myanmar translation, so the language switcher links the two pages together.

## Adding a course

For example, a NestJS course:

1. Create `docs/nest/index.md` (course introduction)
2. Add one line to the `courses` list in `docs/.vitepress/config.mts`:
   ```ts
   const courses = [
     { dir: 'python', text: 'Python' },
     { dir: 'go', text: 'Go' },
     { dir: 'nest', text: 'NestJS' }, // 👈 new
   ]
   ```
3. Optionally add a card to `features` in `docs/index.md`

The nav bar and sidebar update automatically. When you're ready for the Myanmar version, create `docs/my/nest/` — it shows up in the Myanmar nav as soon as the folder exists.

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
- [Noto Sans Myanmar](https://fonts.google.com/noto/specimen/Noto+Sans+Myanmar)
