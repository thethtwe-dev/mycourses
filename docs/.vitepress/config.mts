import { defineConfig, type DefaultTheme } from 'vitepress'
import fs from 'node:fs'
import path from 'node:path'

// ─────────────────────────────────────────────
// Courses
// To add a new course: add one line here and create docs/<dir>/.
// For the Myanmar version, create docs/my/<dir>/ — it appears
// in the Myanmar nav automatically once the folder exists.
// ─────────────────────────────────────────────
const courses = [
  { dir: 'python', text: 'Python', group: 'Languages' },
  { dir: 'go', text: 'Go', group: 'Languages' },
  { dir: 'oop', text: 'OOP', group: 'Fundamentals' },
  { dir: 'dsa', text: 'Data Structures & Algorithms', group: 'Fundamentals' },
  { dir: 'git', text: 'Git & GitHub', group: 'Fundamentals' },
  { dir: 'sql', text: 'Databases & SQL', group: 'Backend' },
  { dir: 'api', text: 'HTTP & REST APIs', group: 'Backend' },
  { dir: 'docker', text: 'Docker & Deployment', group: 'Backend' },
  { dir: 'nest', text: 'NestJS', group: 'Backend' },
]

// Top navigation: one dropdown per group (in this order)
const navGroups = ['Languages', 'Fundamentals', 'Backend']

// Lessons inside a course are grouped by level folder, in this order:
// docs/<course>/beginner/01-xxx.md, docs/<course>/intermediate/..., ...
const levels = ['beginner', 'intermediate', 'advanced'] as const

const docsDir = path.resolve(__dirname, '..')

type Locale = {
  prefix: string // '' for English (root), 'my' for Myanmar
  introLabel: string
  levelLabels: Record<(typeof levels)[number], string>
}

const en: Locale = {
  prefix: '',
  introLabel: 'Introduction',
  levelLabels: { beginner: '🌱 Beginner', intermediate: '🌿 Intermediate', advanced: '🌳 Advanced' },
}
const my: Locale = {
  prefix: 'my',
  introLabel: 'မိတ်ဆက်',
  levelLabels: { beginner: '🌱 အခြေခံ', intermediate: '🌿 အလယ်အလတ်', advanced: '🌳 အဆင့်မြင့်' },
}

const urlBase = (loc: Locale) => (loc.prefix ? `/${loc.prefix}` : '')
const courseFolder = (loc: Locale, dir: string) => path.join(docsDir, loc.prefix, dir)
const availableCourses = (loc: Locale) =>
  courses.filter((c) => fs.existsSync(courseFolder(loc, c.dir)))

// Lists the lessons (.md files except index.md) in a folder, sorted by
// file name (01-, 02-, ...). The first "# Heading" of each file is used
// as the sidebar title.
function lessonItems(folder: string, urlPrefix: string): DefaultTheme.SidebarItem[] {
  if (!fs.existsSync(folder)) return []
  return fs
    .readdirSync(folder)
    .filter((f) => f.endsWith('.md') && f !== 'index.md')
    .sort()
    .map((f) => {
      const content = fs.readFileSync(path.join(folder, f), 'utf-8')
      const match = content.match(/^#\s+(.+)$/m)
      return {
        text: match ? match[1].trim() : f.replace(/\.md$/, ''),
        link: `${urlPrefix}/${f.replace(/\.md$/, '')}`,
      }
    })
}

function buildSidebar(loc: Locale, dir: string, text: string): DefaultTheme.SidebarItem[] {
  const folder = courseFolder(loc, dir)
  const base = `${urlBase(loc)}/${dir}`

  const groups: DefaultTheme.SidebarItem[] = [
    {
      text: `${text}`,
      items: [{ text: loc.introLabel, link: `${base}/` }, ...lessonItems(folder, base)],
    },
  ]

  for (const level of levels) {
    const items = lessonItems(path.join(folder, level), `${base}/${level}`)
    if (items.length) {
      groups.push({ text: loc.levelLabels[level], collapsed: false, items })
    }
  }
  return groups
}

function nav(loc: Locale, homeText: string): DefaultTheme.NavItem[] {
  const available = availableCourses(loc)
  const groups = navGroups
    .map((group) => ({
      text: group,
      items: available
        .filter((c) => c.group === group)
        .map((c) => ({ text: c.text, link: `${urlBase(loc)}/${c.dir}/`, activeMatch: `^${urlBase(loc)}/${c.dir}/` })),
    }))
    .filter((g) => g.items.length > 0)
  return [{ text: homeText, link: `${urlBase(loc)}/` }, ...groups]
}

function sidebar(loc: Locale): DefaultTheme.Sidebar {
  return Object.fromEntries(
    availableCourses(loc).map((c) => [`${urlBase(loc)}/${c.dir}/`, buildSidebar(loc, c.dir, c.text)])
  )
}

export default defineConfig({
  title: 'My Courses',
  base: '/mycourses/', // must match the GitHub repo name
  cleanUrls: true,
  ignoreDeadLinks: [/\.sql$/], // downloadable files in docs/public, not pages
  lastUpdated: true,

  locales: {
    root: {
      label: 'English',
      lang: 'en',
      description: 'Programming courses',
      themeConfig: {
        nav: nav(en, 'Home'),
        sidebar: sidebar(en),
      },
    },
    my: {
      label: 'မြန်မာ',
      lang: 'my',
      link: '/my/',
      description: 'Programming သင်ခန်းစာများ',
      themeConfig: {
        nav: nav(my, 'ပင်မ'),
        sidebar: sidebar(my),
        outline: { label: 'ဒီစာမျက်နှာမှာ' },
        docFooter: { prev: 'ရှေ့သင်ခန်းစာ', next: 'နောက်သင်ခန်းစာ' },
        lastUpdatedText: 'နောက်ဆုံးပြင်ဆင်ချိန်',
      },
    },
  },

  themeConfig: {
    search: { provider: 'local' },
    socialLinks: [{ icon: 'github', link: 'https://github.com/thethtwe-dev/mycourses' }],
  },
})
