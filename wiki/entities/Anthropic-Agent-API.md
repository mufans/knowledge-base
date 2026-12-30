---
title: "Anthropic Agent API 与 Managed Agents"
type: entity
tags: ["Anthropic", "Agent", "MCP", "Managed-Agents"]
updated: "2026-12-30"
review_by: "2027-03-30"
status: active
description: "Anthropic 把 Agent 基础设施（执行、MCP、文件、缓存、记忆、调度）逐层平台化；自建 loop 只在需要完全自定义时值得"
---

# Anthropic Agent API 与 Managed Agents

**一句话结论**：Anthropic 的路线是把 Agent 的 harness 与基础设施全部平台化——可预测的工作负载用 Managed Agents，只有需要完全自定义控制流时才自建 loop。

Agent 架构演进分三阶段：简单 API（2023，token 进出、用户决定下一步）→ 自建 Loop（2024-2025，开发者自建 ask→tool→result 循环、状态、权限）→ Managed Agents（2026，平台提供编排、状态、基础设施与观测性，开发者只定义行为）。Anthropic 的判断是：原型到生产的鸿沟不在模型，而在安全、状态管理、权限配置和 harness 调优这些基础设施活上（[Building with Claude Managed Agents](https://claude.com/blog/building-with-claude-managed-agents)）。

## 能力拼图（截至 2026-12-30 整理）

| 能力 | 解决什么 | 对 Ana 的用法 |
|---|---|---|
| Code Execution Tool | 沙箱内直接执行 Python，不再只输出代码片段 | 数据分析类 Agent 不必自建沙箱 |
| MCP Connector | API 层自动连接远程 MCP、发现工具、管理认证 | 替代自写 MCP client harness；与本地 stdio MCP 互补 |
| Files API | 上传一次、跨会话引用，与代码执行打通 | 知识库/文档类大文件场景 |
| Extended Prompt Caching | 长 TTL 缓存降本降延迟 | 长流程 Agent 的成本主杠杆，见 [Context-Window-Optimization](../concepts/Context-Window-Optimization.md) |
| Built-in Memory | 跨会话记忆以文件形式持久化、可导出审查 | 记忆策略可自控，不被固定格式锁死，见 [AI-Memory-Systems](../concepts/AI-Memory-Systems.md) |
| Self-Hosted Sandboxes + MCP Tunnels | 工具执行留在企业边界内，连接私有 MCP 不暴露公网 | 涉及公司代码/数据时的合规路径 |
| Scheduled Deployments + Vaults | Cron 调度与凭据加密注入 | 定时 Agent 任务不必自建调度器 |
| Dreaming | 定时审查会话与记忆、提取模式更新记忆 | 自我改进的官方实现，更新可人工审核 |
| Enterprise-Managed Auth | IdP 集中配置 MCP 连接器授权 | 企业部署时消除授权碎片化 |

## 怎么选

- 工作负载可预测、复杂度低（定时任务、数据处理、标准工具调用）：Managed Agents，避免随模型演进反复调 harness。
- 需要完全自定义控制流、深度嵌入自有系统：自建 loop，接受维护成本。
- 数据不能出企业边界：自托管沙箱 + MCP Tunnels，编排在 Anthropic、执行在本地。
- 注意计费与可用范围变化快（多项能力仍为 beta/research preview），选型前查官方文档当前状态，不要按本页时间线数字做预算。

## 时间线

- 2025-05：API 推出 Code Execution、MCP Connector、Files API、Extended Prompt Caching（当时额度：每组织每天 50 小时免费代码执行，超额 $0.05/hr/container；缓存 TTL 5 分钟→1 小时）（[官方博客](https://claude.com/blog/agent-capabilities-api)）
- 2026-04-23：Managed Agents 内置记忆层 public beta
- 2026-05-11：Claude Platform on AWS GA（Anthropic 运营、AWS 账单结算；与 Bedrock 的区别在数据边界）
- 2026-05-19：Self-Hosted Sandboxes（public beta）+ MCP Tunnels（research preview）；Dreaming（research preview）
- 2026-06-09：Scheduled Deployments + Vaults public beta（[官方博客](https://claude.com/blog/whats-new-in-claude-managed-agents)）
- 2026-06-18：Enterprise-Managed Auth for MCP Connectors，首个 IdP 为 Okta，Team/Enterprise beta

## 来源

- [New capabilities for building agents on the Anthropic API](https://claude.com/blog/agent-capabilities-api)
- [Building with Claude Managed Agents](https://claude.com/blog/building-with-claude-managed-agents)
- [New in Claude Managed Agents: schedule + vaults](https://claude.com/blog/whats-new-in-claude-managed-agents)
