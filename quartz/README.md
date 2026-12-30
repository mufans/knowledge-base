# Quartz 面板

知识库的公开站点渲染层。目标：零手写清单——导航、搜索、知识图谱、反向链接全部从 `wiki/` 的 Markdown 自动生成，不再维护 `mkdocs.yml` 的手写 nav 和手写的 dashboard 数据文件。

## 架构

- **内容**：仓库 `wiki/`（concepts / entities / sources / syntheses）是唯一数据源；`raw/` 原始层不发布。
- **引擎不进仓库**：CI（`.github/workflows/quartz.yml`）构建时拉取上游 [jackyzha0/quartz](https://github.com/jackyzha0/quartz) 的 `v4` 分支，把 `wiki/` 组装为 Quartz 的 `content/`（URL 形如 `/concepts/...`），用本目录的 `quartz.config.ts` 覆盖上游配置，构建后部署到 GitHub Pages。
- **本目录只有两个文件需要维护**：`quartz.config.ts`（标题、配色、插件）和 `index.md`（首页文案）。其余全部自动。

## 日常维护

往 `wiki/` 对应目录放一个 Markdown 文件即可。push 到 `main` 后 CI 自动构建部署，页面自动出现在导航、搜索和图谱里。不需要改任何清单文件。

页面可选 frontmatter：`title`、`tags`、`created` / `modified`（日期）、`draft: true`（草稿，不发布）、`aliases`（旧链接跳转）。

## 本地预览

```bash
git clone --branch v4 https://github.com/jackyzha0/quartz.git quartz-engine
rm -rf quartz-engine/content
mkdir -p quartz-engine/content
cp quartz/index.md quartz-engine/content/index.md
cp -R wiki/. quartz-engine/content/
cp quartz/quartz.config.ts quartz-engine/quartz.config.ts
cd quartz-engine && npm ci && npx quartz build -d content --serve
# 打开 http://localhost:8080
```

## 启用 CI（手动一步）

Muse 的 GitHub App 没有 workflows 写入权限，CI 文件暂以 `quartz/deploy-workflow.yml` 形式放在本目录。启用：在 GitHub 网页把该文件复制为 `.github/workflows/quartz.yml`（或本地 `git mv` 后 push），删掉文件头注释即可。启用后 PR 自动构建验证、push main 自动部署。

## 合并后需要手动做的一步

GitHub 仓库 **Settings → Pages → Build and deployment → Source** 切到 **GitHub Actions**。切换前旧 MkDocs 站点照常工作；切换后站点地址不变，仍是 <https://mufans.github.io/knowledge-base/>，只是渲染引擎换成 Quartz。

## 回滚

MkDocs 相关文件（`mkdocs.yml`、`overrides/` 等）未做任何改动。回滚只需把 Settings → Pages 的 Source 切回原来的来源，旧站点立即恢复；Quartz 的文件留在仓库里不影响任何东西，删掉 `quartz/` 目录和 `.github/workflows/quartz.yml` 即可完全移除。

## 待确认项

- 站点标题「Ana · 技术知识库」与深色优先配色（深空灰 + 青蓝）是否合意
- analytics 原型阶段未启用；需要统计时在 `quartz.config.ts` 里添加 provider
- 社交分享图（CustomOgImages）为构建速度暂时关闭，需要时取消注释
