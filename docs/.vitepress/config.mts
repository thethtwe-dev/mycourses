import { defineConfig, type DefaultTheme } from 'vitepress'
import fs from 'node:fs'
import path from 'node:path'

// ─────────────────────────────────────────────
// Course အသစ်ထည့်ချင်ရင် ဒီ list ထဲမှာ တစ်ကြောင်းထည့်ပြီး
// docs/<dir>/ folder ဆောက်လိုက်ရုံပါပဲ။
// ─────────────────────────────────────────────
const courses = [
  { dir: 'python', text: 'Python' },
  { dir: 'go', text: 'Go' },
]

const docsDir = path.resolve(__dirname, '..')

// docs/<dir>/ ထဲက .md file တွေကို နာမည်အစဉ်လိုက်စီပြီး
// file ထဲက ပထမဆုံး "# ခေါင်းစဉ်" ကို sidebar မှာ ပြပေးတယ်
function buildSidebar(dir: string, text: string): DefaultTheme.SidebarItem[] {
  const folder = path.join(docsDir, dir)
  const files = fs.readdirSync(folder)
    .filter((f) => f.endsWith('.md') && f !== 'index.md')
    .sort()

  const titleOf = (file: string) => {
    const content = fs.readFileSync(path.join(folder, file), 'utf-8')
    const match = content.match(/^#\s+(.+)$/m)
    return match ? match[1].trim() : file.replace(/\.md$/, '')
  }

  return [
    {
      text: `${text} Course`,
      items: [
        { text: 'မိတ်ဆက်', link: `/${dir}/` },
        ...files.map((f) => ({
          text: titleOf(f),
          link: `/${dir}/${f.replace(/\.md$/, '')}`,
        })),
      ],
    },
  ]
}

export default defineConfig({
  lang: 'my',
  title: 'My Courses',
  description: 'Programming သင်ခန်းစာများ',
  base: '/mycourses/', // GitHub repo နာမည်နဲ့ ကိုက်ရမယ်
  cleanUrls: true,
  lastUpdated: true,

  head: [
    ['link', { rel: 'preconnect', href: 'https://fonts.googleapis.com' }],
    ['link', { rel: 'preconnect', href: 'https://fonts.gstatic.com', crossorigin: '' }],
    ['link', {
      rel: 'stylesheet',
      href: 'https://fonts.googleapis.com/css2?family=Noto+Sans+Myanmar:wght@400;600;700&display=swap',
    }],
  ],

  themeConfig: {
    nav: [
      { text: 'Home', link: '/' },
      ...courses.map((c) => ({ text: c.text, link: `/${c.dir}/` })),
    ],
    sidebar: Object.fromEntries(
      courses.map((c) => [`/${c.dir}/`, buildSidebar(c.dir, c.text)])
    ),
    search: { provider: 'local' },
    outline: { label: 'ဒီစာမျက်နှာမှာ' },
    docFooter: { prev: 'ရှေ့သင်ခန်းစာ', next: 'နောက်သင်ခန်းစာ' },
    lastUpdatedText: 'နောက်ဆုံးပြင်ဆင်ချိန်',
    socialLinks: [
      { icon: 'github', link: 'https://github.com/thethtwe-dev/mycourses' },
    ],
  },
})
