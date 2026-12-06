import { defineConfig } from 'vitepress'

const github = 'https://github.com/Sunwood-ai-labs/blender-pv-production'

export default defineConfig({
  title: 'Blender PV Production',
  description: 'A reusable Codex skill and a reproducible product-film workflow.',
  base: '/blender-pv-production/',
  lastUpdated: true,
  themeConfig: {
    socialLinks: [{ icon: 'github', link: github }],
  },
  locales: {
    root: {
      label: 'English', lang: 'en',
      themeConfig: { nav: [
        { text: 'Guide', link: '/guide' }, { text: 'Vanguard', link: '/case' },
        { text: 'Release', link: '/release' },
      ] },
    },
    ja: {
      label: '日本語', lang: 'ja',
      themeConfig: {
        outline: { label: 'このページの内容' },
        returnToTopLabel: 'ページの先頭へ',
        nav: [
          { text: '使い方', link: '/ja/guide' }, { text: 'バンガードの作例', link: '/ja/case' },
          { text: 'リリース', link: '/ja/release' },
        ],
      },
    },
  },
  srcExclude: ['vanguard.md'],
})
