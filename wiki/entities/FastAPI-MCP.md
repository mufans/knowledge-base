---
title: "FastAPI 原生 MCP 支持（0.169.0）：app.mcp() 与鉴权隔离"
category: "entities"
tags: ["FastAPI", "MCP", "FastMCP", "AI-Agent", "后端"]
date: "2026-12-30"
---

# FastAPI 原生 MCP 支持（0.169.0）：app.mcp() 与鉴权隔离

> 来源：[FastAPI 0.169.0 Release](https://github.com/fastapi/fastapi/releases/tag/0.169.0)（2026-12-27 发布）；交叉核对 [CodeBeast 分析](https://www.codebeast.ai/blog/fastapi-mcp)、[smarterthanus.ai 分析](https://smarterthanus.ai/fastapi-mcp-server-app-mcp-fastmcp/)
> 编译日期：2026-12-30（Tech Radar S 级信号入队后编译）

## Fact（已核实事实）

- FastAPI [0.169.0](https://github.com/fastapi/fastapi/releases/tag/0.169.0) 新增 MCP 支持：`app.mcp()` 在 FastAPI 应用内挂载 FastMCP server（PR #17036，作者 tiangolo）。Release 原文仅一行 feature 说明，细节见官方 MCP tutorial（经二手分析引用核对）。
- 安装 `mcp` extra 后，`mcp = app.mcp()` 默认在 `/mcp` 提供 Streamable HTTP MCP server，`@mcp.tool` 注册工具；工具描述来自 docstring、参数 schema 来自类型标注，与 FastAPI 生成 OpenAPI 的方式同构（[CodeBeast](https://www.codebeast.ai/blog/fastapi-mcp)）。
- **鉴权隔离（关键风险）**：官方文档明确警告，默认任何能到达 MCP server 的人都能调用其工具；FastAPI 的 dependencies（含全局依赖）不作用于 MCP 工具，REST 端点上的登录鉴权不保护同名工具；仅用 FastAPI `Depends()` 声明的参数可能被暴露为 MCP 客户端可传入的普通工具参数（[CodeBeast](https://www.codebeast.ai/blog/fastapi-mcp)、[smarterthanus.ai](https://smarterthanus.ai/fastapi-mcp-server-app-mcp-fastmcp/)）。
- 正确做法：创建时传入 FastMCP 鉴权 provider（`app.mcp(auth=...)`）；双侧共享依赖需同时使用 FastMCP 自己的 `Depends`（`fastmcp.dependencies.Depends`）与 FastAPI `Depends` 组合在同一 `Annotated` 类型中（[CodeBeast](https://www.codebeast.ai/blog/fastapi-mcp)）。
- 公网部署时需设置 `FASTAPI_PUBLIC_URL`，否则 FastMCP 可能拒绝非预期 Host 的请求（[CodeBeast](https://www.codebeast.ai/blog/fastapi-mcp)）。

## Inference（推断）

- MCP 正从「独立 server 进程」下沉为「Web 框架内建能力」：后端 API 与 Agent 工具面同进程、同类型系统维护，移动端 BFF/网关层可直接把精选接口暴露为工具，供 Codex/Claude Code 等 Agent 调用调试与运维。
- 鉴权隔离是框架内建 MCP 的普遍陷阱模式：HTTP 中间件/依赖注入的保护边界不自动延伸到工具面，任何框架的 MCP 集成都应默认假设工具面裸奔并单独审计。

## Hypothesis（待验证）

- 后续主流后端框架（Django、Spring、NestJS）可能跟进内建 MCP，工具面鉴权将成为框架级标准件；移动端团队的接口契约可能从 OpenAPI 单轨演进为 OpenAPI + MCP 双轨。

## 反面证据与边界

- `app.mcp()` 只暴露显式标记的函数，不自动转换全部 REST 端点；自动转换是 FastMCP `from_fastapi()` 的路线，且不转发 MCP 客户端的 Authorization 头（[smarterthanus.ai](https://smarterthanus.ai/fastapi-mcp-server-app-mcp-fastmcp/)）。全量自动暴露 CRUD 接口会放大攻击面，不宜用于生产。
- 本页细节主要来自 Release 原文 + 二手分析对官方 tutorial 的引用，未逐行核对官方 tutorial 全文；落地前应以官方文档为准。

## 可执行建议

1. 给内部 FastAPI 服务加 `app.mcp()` 时，先配 `auth=` 再注册工具；用未授权请求验证 `/mcp` 确实拒绝调用。
2. 审计所有 `@mcp.tool` 函数签名，确认没有仅靠 FastAPI `Depends()` 注入的敏感参数被暴露为工具入参。
3. 工具面只放只读/低风险操作，写操作单独走审批或独立鉴权。

## 关联

- [Stork-MCP](Stork-MCP.md)：MCP server 发现与生态规模
- [Codex-Mobile](Codex-Mobile.md)：Agent 工具面的消费端形态
