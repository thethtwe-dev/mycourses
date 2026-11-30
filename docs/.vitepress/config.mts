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
  { dir: 'python', text: 'Python' },
  { dir: 'go', text: 'Go' },
]

const docsDir = path.resolve(__dirname, '..')

type Locale = {
  prefix: string // '' for English (root), 'my' for Myanmar
  courseLabel: string
  introLabel: string
}

const en: Locale = { prefix: '', courseLabel: 'Course', introLabel: 'Introduction' }
const my: Locale = { prefix: 'my', courseLabel: 'Course', introLabel: 'မိတ်ဆက်' }

const urlBase = (loc: Locale) => (loc.prefix ? `/${loc.prefix}` : '')
const courseFolder = (loc: Locale, dir: string) => path.join(docsDir, loc.prefix, dir)
const availableCourses = (loc: Locale) =>
  courses.filter((c) => fs.existsSync(courseFolder(loc, c.dir)))

// Builds a sidebar from the .md files in a course folder, sorted by
// file name (01-, 02-, ...). The first "# Heading" of each file is
// used as the sidebar title.
function buildSidebar(loc: Locale, dir: string, text: string): DefaultTheme.SidebarItem[] {
  const folder = courseFolder(loc, dir)
  const files = fs
    .readdirSync(folder)
    .filter((f) => f.endsWith('.md') && f !== 'index.md')
    .sort()

  const titleOf = (file: string) => {
    const content = fs.readFileSync(path.join(folder, file), 'utf-8')
    const match = content.match(/^#\s+(.+)$/m)
    return match ? match[1].trim() : file.replace(/\.md$/, '')
  }

  return [
    {
      text: `${text} ${loc.courseLabel}`,
      items: [
        { text: loc.introLabel, link: `${urlBase(loc)}/${dir}/` },
        ...files.map((f) => ({
          text: titleOf(f),
          link: `${urlBase(loc)}/${dir}/${f.replace(/\.md$/, '')}`,
        })),
      ],
    },
  ]
}

function nav(loc: Locale, homeText: string): DefaultTheme.NavItem[] {
  return [
    { text: homeText, link: `${urlBase(loc)}/` },
    ...availableCourses(loc).map((c) => ({ text: c.text, link: `${urlBase(loc)}/${c.dir}/` })),
  ]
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
  lastUpdated: true,

  head: [
    ['link', { rel: 'preconnect', href: 'https://fonts.googleapis.com' }],
    ['link', { rel: 'preconnect', href: 'https://fonts.gstatic.com', crossorigin: '' }],
    [
      'link',
      {
        rel: 'stylesheet',
        href: 'https://fonts.googleapis.com/css2?family=Noto+Sans+Myanmar:wght@400;600;700&display=swap',
      },
    ],
  ],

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
