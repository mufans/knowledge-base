# Knowledge Base MCP Server

让 Codex、Claude Code、Cursor、OpenCode 等 agent 直接查询个人技术知识库
（wiki/concepts、wiki/entities、wiki/sources、wiki/syntheses）的 MCP Server。
stdio 传输，无向量数据库等重依赖。

## 工具列表

| Tool | 说明 |
|------|------|
| `search_kb` | 全文搜索（中英文多关键词 AND/OR），可按 category、tag 过滤；结果含标题/路径/分类/标签/更新日期/评分/上下文片段 |
| `get_entity` | 按 path、文件名或标题（模糊）取单页：frontmatter 元数据、正文、相关页面（共享 tags + 页内链接） |
| `list_recent` | 最近更新页面，可按 category 过滤、limit 限量 |
| `kb_status` | 各分类页数、总页数、最新页面日期、超过 180 天未更新页数、数据来源与缓存时间；远程模式可传 `refresh=true` 强制刷新 |

## 两种数据来源

### A. 本地仓库模式（默认，适合已 clone 仓库）

server 默认以自身所在目录的上两级为知识库根目录（即仓库根），
不需要再配置路径。查的是本地 checkout，记得定期 `git pull`
（或开启下面的 `KB_AUTO_PULL=1`）。

### B. 远程模式：不克隆仓库（`KB_SOURCE=github`）

不想 clone 整个仓库时，server 启动时从 GitHub 下载仓库 tarball，
只解压 `wiki/` 到本地缓存（默认 `~/.cache/knowledge-base-mcp`），
缓存 6 小时内直接复用（`KB_CACHE_TTL_HOURS` 可调）；
下载失败时回退到已有缓存，并在 `kb_status` 中标注来源与缓存时间。
`KB_SOURCE=auto`（默认）会在本地找不到 wiki 时自动切到远程模式。

远程模式只需要 `mcp_server/` 这两个文件（`server.py` + `pyproject.toml`），
可以单独下载运行：

```bash
mkdir -p ~/knowledge-mcp && cd ~/knowledge-mcp
curl -O https://raw.githubusercontent.com/mufans/knowledge-base/main/mcp_server/server.py
curl -O https://raw.githubusercontent.com/mufans/knowledge-base/main/mcp_server/pyproject.toml
KB_SOURCE=github uv run python server.py
```

> 说明：`uvx --from git+https://github.com/mufans/knowledge-base#subdirectory=mcp_server`
> 这类方式要求包提供 console entry point，本项目目前是脚本式结构，
> 因此推荐上面的「下载两个文件 + `KB_SOURCE=github`」方式，效果相同且更透明。

私有仓库：在环境变量里加只读 `GITHUB_TOKEN` 即可（不要把 token 写进任何文件提交）。

## 配置示例

以下 `/path/to/knowledge-base` 替换为你的本地仓库路径；
远程模式则把路径换成上面单独下载的目录，并加 `KB_SOURCE=github`。

### Claude Code（`~/.claude/settings.json`）

```json
{
  "mcpServers": {
    "knowledge": {
      "command": "uv",
      "args": ["run", "--directory", "/path/to/knowledge-base/mcp_server", "python", "server.py"],
      "env": { "KB_AUTO_PULL": "1" }
    }
  }
}
```

远程模式：`"args": ["run", "--directory", "/path/to/knowledge-mcp", "python", "server.py"]`，
`"env": { "KB_SOURCE": "github" }`。

> 注意：Claude Code 的 stdio MCP 不支持 `cwd` 字段，需用 `uv run --directory` 指定工作目录。

### Codex（`~/.codex/config.toml`）

```toml
[mcp_servers.knowledge]
command = "uv"
args = ["run", "--directory", "/path/to/knowledge-base/mcp_server", "python", "server.py"]
env = { KB_AUTO_PULL = "1" }
```

远程模式：

```toml
[mcp_servers.knowledge]
command = "uv"
args = ["run", "--directory", "/path/to/knowledge-mcp", "python", "server.py"]
env = { KB_SOURCE = "github" }
```

### Cursor / OpenCode

```json
{
  "mcpServers": {
    "knowledge": {
      "command": "uv",
      "args": ["run", "--directory", "/path/to/knowledge-base/mcp_server", "python", "server.py"]
    }
  }
}
```

配好后在 agent 里直接说「用 knowledge 工具搜一下 MCP 无状态协议」，
或先调 `kb_status` 看知识新鲜度。

## 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `KNOWLEDGE_BASE_PATH` | server.py 上两级目录 | 本地模式的知识库根目录 |
| `KB_SOURCE` | `auto` | `local` / `github` / `auto`（本地无 wiki 时自动远程） |
| `KB_AUTO_PULL` | 关 | `1` 时本地模式启动执行 `git pull --ff-only`（失败不阻塞）；建议配合每日编译 PR 合并后开启 |
| `KB_GITHUB_REPO` | `mufans/knowledge-base` | 远程模式仓库 `owner/name` |
| `KB_GITHUB_REF` | `main` | 远程模式分支/标签 |
| `KB_CACHE_DIR` | `~/.cache/knowledge-base-mcp` | 远程缓存目录 |
| `KB_CACHE_TTL_HOURS` | `6` | 远程缓存有效期（小时） |
| `GITHUB_TOKEN` | 无 | 私有仓库只读 token（可选） |

## 依赖

- Python 3.10+
- `mcp`（官方包，`uv run` 自动安装）
- `rg`（ripgrep，可选：有则加速候选筛选，没有自动回退 Python 内置搜索）

## 故障排查

- **查不到新页面**：本地模式先 `git pull`（或开 `KB_AUTO_PULL=1`）；
  远程模式调 `kb_status(refresh=true)` 强制刷新，或等缓存 TTL 过期。
- **路径错误 / 页数为 0**：调 `kb_status` 看 `wiki_dir` 与 `source`；
  本地模式确认 `KNOWLEDGE_BASE_PATH` 指向仓库根（其下应有 `wiki/`）。
- **没有 rg**：不用装，搜索会自动回退内置实现，只是稍慢。
- **远程下载失败**：检查网络与 `KB_GITHUB_REPO`/`KB_GITHUB_REF`；
  私有仓库确认 `GITHUB_TOKEN` 为只读且未过期。失败时 server 会用已有缓存继续服务。

## 未来方向

语义/向量检索（embedding 索引）暂未引入，避免重依赖；
当前关键词 + 标签 + 评分排序对数百页规模足够。
