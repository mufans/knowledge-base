---
title: "Code Mode 与工具面塌缩：权限粒度从工具名下沉到路由"
type: concept
tags: ["OpenCode", "Code Mode", "Agent", "权限", "工具设计"]
updated: "2026-12-30"
review_by: "2027-06-30"
status: active
description: "OpenCode v2.7.0 把 webfetch 并入 Code Mode 并新增 opencode_api 路由级权限：工具在减少，单次执行的爆炸半径在变大，权限设计必须跟着下沉。"
---

# Code Mode 与工具面塌缩：权限粒度从工具名下沉到路由

**结论：Agent 的工具面正在塌缩进代码执行——独立工具一个个被并进 Code Mode 里的一次 `fetch()`/脚本调用，常驻上下文变小、组合能力变强；代价是单次执行的爆炸半径变大，权限粒度必须从「允许哪个工具」下沉到「允许哪条路由、哪个目录」。配置自定义 Agent 时还按工具名做权限划分，会越来越对不上实际风险。**

OpenCode [v2.7.0](https://github.com/anomalyco/opencode/releases/tag/v2.7.0) 是这条趋势的一个清晰样本：独立的 `webfetch` 工具被移除，网页抓取改为 Code Mode 内的 `fetch()`（仍受 `webfetch` 权限门控），内置 `explore` agent 默认开启 `execute`；同时脚本可以用 `fetch("opencode:///api/...")` 调用白名单内的 OpenCode 自身 API 路由，由新增的 `opencode_api` 权限控制——保存的批准按具体路由模式匹配，`plan` agent 默认拒绝该权限，跨目录请求另查 `external_directory`（同上 release notes）。

注意权限设计的变化方向：旧模型是「这个 agent 能不能用 webfetch 工具」，新模型是「这段脚本能打哪条 API 路由、能不能跨出当前目录」。这是必然的：当工具塌缩成代码执行后，「允许 execute」等于允许一切，工具名级别的开关失去区分度，只能把检查点放进执行内部——路由白名单、目录边界、批准按模式记忆。谁设计 Agent 运行时，谁就要在执行层内建这套能力级权限，而不是在工具注册表上贴标签。

对 Ana 的实际影响在配置层。如果你维护自定义 agent（OpenCode 或同类工具的锁定配置），升级到这类版本时要逐项核对：原来 deny `execute` 的自定义 agent 现在抓不了 URL（需要显式放行）；原来靠限制 `shell` 来防 Agent 自我调用的配置，现在要补 `opencode_api` 规则，否则脚本能绕过 shell 直接打内部 API 创建 session（同上升级说明）。这类「权限语义迁移」在 release notes 的 Upgrade notes 里通常只有三五行，但漏掉就是权限模型悄悄变宽。

反面也要说清：Code Mode 不是所有工具的归宿。破坏性、不可逆的操作（删除、发布、付款、对外发送）恰恰应该保留为独立工具，因为独立工具才有清晰的批准点和审计记录；把它们也塌缩进脚本，等于把批准粒度一起塌缩掉。判断标准很简单：**可组合的读操作进 Code Mode，不可逆的写操作留独立工具。** 这条线划在哪，是未来一年各家 Agent 运行时真正的设计分歧（知识侧的对应变化见 [Skills 成为框架原语](Skills-As-Framework-Primitive.md)）。

时间线：
- 2026-12-30 前后：OpenCode v2.7.0 发布，webfetch 并入 Code Mode，新增 `opencode_api` 路由级权限（[release](https://github.com/anomalyco/opencode/releases/tag/v2.7.0)）。
