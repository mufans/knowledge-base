import { QuartzConfig } from "./quartz/cfg"
import * as Plugin from "./quartz/plugins"

/**
 * Quartz 4 配置（覆盖上游默认配置，CI 构建时复制到 quartz-engine/quartz.config.ts）
 *
 * 维护原则：本站只发布 wiki/ 提炼层，导航、搜索、图谱、反向链接全部由
 * Quartz 从 Markdown 自动生成，不维护任何手写清单。
 * 配置参考：https://quartz.jzhao.xyz/configuration
 */
const config: QuartzConfig = {
  configuration: {
    pageTitle: "Ana · 技术知识库",
    pageTitleSuffix: "",
    enableSPA: true,
    enablePopovers: true,
    // 原型阶段不启用 analytics；如需统计再按 Quartz 文档添加 provider。
    analytics: null,
    locale: "zh-CN",
    baseUrl: "mufans.github.io/knowledge-base",
    ignorePatterns: ["private", "templates", ".obsidian"],
    defaultDateType: "modified",
    theme: {
      fontOrigin: "googleFonts",
      cdnCaching: true,
      typography: {
        header: "Noto Sans SC",
        body: "Noto Sans SC",
        code: "IBM Plex Mono",
      },
      colors: {
        lightMode: {
          light: "#fafafa",
          lightgray: "#e6e8eb",
          gray: "#9aa4ae",
          darkgray: "#3d4752",
          dark: "#141a20",
          secondary: "#0e7c9c",
          tertiary: "#38b6cf",
          highlight: "rgba(14, 124, 156, 0.12)",
          textHighlight: "#fff3b088",
        },
        darkMode: {
          light: "#0d1117",
          lightgray: "#21262d",
          gray: "#6e7b8a",
          darkgray: "#c9d4e0",
          dark: "#e8eef4",
          secondary: "#39c5cf",
          tertiary: "#79d7e8",
          highlight: "rgba(57, 197, 207, 0.14)",
          textHighlight: "#b3aa0288",
        },
      },
    },
  },
  plugins: {
    transformers: [
      Plugin.FrontMatter(),
      Plugin.CreatedModifiedDate({
        priority: ["frontmatter", "git", "filesystem"],
      }),
      Plugin.SyntaxHighlighting({
        theme: {
          light: "github-light",
          dark: "github-dark",
        },
        keepBackground: false,
      }),
      Plugin.ObsidianFlavoredMarkdown({ enableInHtmlEmbed: false }),
      Plugin.GitHubFlavoredMarkdown(),
      Plugin.TableOfContents(),
      Plugin.CrawlLinks({ markdownLinkResolution: "shortest" }),
      Plugin.Description(),
      Plugin.Latex({ renderEngine: "katex" }),
    ],
    filters: [Plugin.RemoveDrafts()],
    emitters: [
      Plugin.AliasRedirects(),
      Plugin.ComponentResources(),
      Plugin.ContentPage(),
      Plugin.FolderPage(),
      Plugin.TagPage(),
      Plugin.ContentIndex({
        enableSiteMap: true,
        enableRSS: true,
      }),
      Plugin.Assets(),
      Plugin.Static(),
      Plugin.Favicon(),
      Plugin.NotFoundPage(),
      // 原型阶段关闭 CustomOgImages 以加快构建；需要社交分享图时再启用。
      // Plugin.CustomOgImages(),
    ],
  },
}

export default config
