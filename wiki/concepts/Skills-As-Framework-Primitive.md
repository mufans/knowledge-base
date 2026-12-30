---
title: "Skills 成为框架原语：竞争点是信任边界，不是加载格式"
type: concept
tags: ["Skills", "MCP", "OpenAI Agents SDK", "Pydantic AI", "Agent"]
updated: "2026-12-30"
review_by: "2027-06-30"
status: active
description: "OpenAI Agents SDK 与 Pydantic AI 同期把 Skills 做成原生原语：按需加载解决上下文，脚本默认关、不可信来源需批准解决信任。"
---

# Skills 成为框架原语：竞争点是信任边界，不是加载格式

**结论：Skills 正在从「各家自己的 prompt 文件夹约定」变成 Agent 框架的原生原语，格式会趋同，真正拉开差距的是信任边界设计——谁的 skill 能跑脚本、从哪加载、要不要人批准。Ana 自己沉淀的 Skills 应按可移植资产来写：SKILL.md + 资源与脚本分离、脚本默认关、来源可 pin 版本。**

2026 年 12 月底两个框架几乎同时落地。OpenAI 的 Python Agents SDK 合并了原生 Skill/Plugin 支持（[PR #7007](https://github.com/openai/openai-agents-python/pull/7007)）：`Skill.from_file` / `Plugin.from_directory` 加载 SKILL.md，Plugin 打包 skills 与 MCP 集成；可从本地目录、ZIP、Git（可 pin revision）与 OpenAI Skills API 加载；模型默认按需发现与读取，应用也可显式选定；资源访问与脚本执行独立控制，**脚本执行默认禁用**。Pydantic AI [v2.85.0](https://github.com/pydantic/pydantic-ai/releases/tag/v2.85.0) 则把 MCP server 提供的 skills 做成 deferred capability（`MCP(include_skills=True)`，按需加载不占常驻上下文），并新增：不可信文件夹里的磁盘 sub-agents 可以被列出，但**运行必须经人批准**（同上 release notes）。

| 维度 | OpenAI Agents SDK | Pydantic AI |
|---|---|---|
| Skill 来源 | 目录/ZIP/Git/API，Plugin 打包 MCP | MCP server 动态提供，deferred 加载 |
| 加载时机 | 模型按需发现，或应用显式选定 | capability 按需激活 |
| 信任控制 | 脚本默认关，资源/脚本权限分离 | 不可信 sub-agent 运行需人工批准 |

两条路线表面不同，解决的是同一个问题：skill 本质是「别人写的程序性知识」，一旦带脚本和 MCP 连接，它就是代码供应链。加载格式（SKILL.md 长什么样）两周就能抄平；默认权限、来源 pinning、批准流才是框架要替你扛的责任。这也解释了为什么两家都不约而同把「默认关/需批准」写进 headline feature——这不是保守，是这个原语能进生产的前提。

对 Ana 的直接含义有三条。其一，自己写的 Skills 不要绑死某一家工具的私有字段，核心保持 SKILL.md + 独立资源目录，脚本与说明分离，这样 Codex、Claude Code 与未来的 SDK 运行时都能吃。其二，引入第三方 skill/plugin 时按依赖管理对待：pin 到具体 revision、看脚本清单、默认不给脚本权限——这和 npm 依赖是同一类风险，只是披着 Markdown 的皮。其三，MCP 提供的 skills 是 deferred 的，意味着「工具面常驻、知识按需」成为常态，设计自己的 MCP server 时可以把操作手册类内容做成 skill 而不是塞进 tool description，能省常驻上下文（工具面本身的演化见 [Code Mode 与工具面塌缩](Code-Mode-Tool-Surface.md)，框架内建 MCP 的鉴权坑见 [FastAPI-MCP](../entities/FastAPI-MCP.md)）。

分歧点在于 Plugin 是否会成为新的分发单位：OpenAI 把 skills+MCP 打包成 Plugin，等于承认「知识 + 工具连接」要一起版本化；Pydantic AI 走 capability 组合路线，不设打包层。如果 Plugin 路线胜出，skill 市场会长得像插件市场，审核与签名问题随之而来；如果 capability 路线胜出，分发仍是各家自己的事。六个月后复核时看这一点即可判断方向。
