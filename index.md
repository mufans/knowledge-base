# 知识库索引

> AI搜索时先扫此文件，精准定位到需要深度阅读的页面。

## Wiki 概念
- [Self-RAG](Self-RAG.md) - 自反思检索增强生成框架，让 LLM 自主决定何时检索、检索结果是否相关
- [Pretext-js](Pretext-js.md) - 15KB 文本排版库，绕过 DOM reflow 实现 120FPS 布局计算
- [Context-Window-Optimization](Context-Window-Optimization.md) - AI Coding Agent 的 context 窗口优化策略，98% 工具输出压缩
- [AI Agent Self-Improving](AI Agent Self-Improving.md) - Agent系统从工作中自动学习并持续改进的能力机制
- [Memory Management](Memory Management.md) - AI系统中记忆资源的有效管理和优化策略
- [Skill Auto-Creation](Skill Auto-Creation.md) - AI Agent从工作经验中自动提炼和创建可复用技能的机制
- [Real-world AI Applications](Real-world AI Applications.md) - AI技术在实际业务场景中的成功应用案例和验证结果
- [Claude Ecosystem Tools](Claude Ecosystem Tools.md) - 围绕Claude AI开发的工具生态和开发环境
- [DeepEP](DeepEP.md) - DeepSeek开源的MoE专家并行通信库，优化分布式训练中的all-to-all通信瓶颈

## Wiki 实体
- [Hermes-Agent](Hermes-Agent.md) - Nous Research 开发的自改进 AI Agent 框架，内置 Memory/Skill/Nudge 学习闭环
- [OpenClaw](OpenClaw.md) - 多通道 AI Agent 网关平台，个人 AI 助手的运行时基础设施
- [ml-intern](ml-intern.md) - HuggingFace开源ML工程师Agent，自动化读论文→训练→部署全流程
- [claude-mem](claude-mem.md) - Claude Code持久化记忆压缩系统，Plugin+Worker+Database三层架构


## Wiki 来源摘要
- [Hermes-Agent-源码分析](Hermes-Agent-源码分析.md) - Hermes Agent v0.11.0 源码级技术分析（MemoryStore、SkillManager、NudgeEngine）
- [OpenClaw-源码分析](OpenClaw-源码分析.md) - OpenClaw v2026.4.9 源码级技术分析（Gateway、Agent Runtime、Skill、Cron、MCP、Channel）

## Wiki 来源摘要
- [推荐书单-2026年4月](推荐书单-2026年4月.md) - 针对35岁移动端开发者AI转型期的9本精选书籍深度分析

## Wiki 综合分析
- [Hermes-vs-OpenClaw对比分析](Hermes-vs-OpenClaw对比分析.md) - 架构、能力、设计哲学的全面对比


## Raw 原始采集
- [2026-04-23-晚间总结](raw/inbox/2026-04-23-晚间总结)
- [2026-04-23-Hermes Agent Self-Improving源码分析](raw/inbox/2026-04-23-Hermes Agent Self-Improving源码分析)
- [2026-04-23-GitHub项目](raw/inbox/2026-04-23-GitHub项目)
- [2026-04-22-GitHub项目](raw/inbox/2026-04-22-GitHub项目)
- [2026-04-22-技术动态](raw/inbox/2026-04-22-技术动态)
- [2026-04-22-新闻热点](raw/inbox/2026-04-22-新闻热点)
- [2026-04-22-晚间总结](raw/inbox/2026-04-22-晚间总结)
- [2026-04-22-生产力工具](raw/inbox/2026-04-22-生产力工具)
- [2026-04-22-社交媒体AI动态](raw/inbox/2026-04-22-社交媒体AI动态)

## Raw 归档日报

- [2026-03-19](raw/inbox/archive/2026-03-19)
- [2026-03-20-技术日报](raw/inbox/archive/2026-03-20-技术日报)
- [2026-03-27-技术日报](raw/inbox/archive/2026-03-27-技术日报)
- [2026-03-29-技术日报](raw/inbox/archive/2026-03-29-技术日报)
- [2026-03-30-技术日报](raw/inbox/archive/2026-03-30-技术日报)
- [2026-04-02-技术日报](raw/inbox/archive/2026-04-02-技术日报)
- [2026-04-10-技术日报](raw/inbox/archive/2026-04-10-技术日报)
- [2026-04-12-技术日报](raw/inbox/archive/2026-04-12-技术日报)
- [2026-04-13-技术日报](raw/inbox/archive/2026-04-13-技术日报)
- [2026-04-14-技术日报](raw/inbox/archive/2026-04-14-技术日报)
- [2026-04-15-技术日报](raw/inbox/archive/2026-04-15-技术日报)
- [2026-04-16-技术日报](raw/inbox/archive/2026-04-16-技术日报)
- [2026-04-17-技术日报](raw/inbox/archive/2026-04-17-技术日报)
- [2026-04-18-技术日报](raw/inbox/archive/2026-04-18-技术日报)
- [2026-04-21-技术日报](raw/inbox/archive/2026-04-21-技术日报)

## Wiki 实体

- [claude-context](wiki/entities/claude-context) - Zilliz语义代码搜索MCP工具

## Wiki 来源分析

- [claude-context-源码分析](wiki/sources/claude-context-源码分析)

## Raw 项目文档

- [career-transition-plan](raw/projects/career-transition-plan)
- [mobile-dev-agent-architecture](raw/projects/mobile-dev-agent-architecture)
- [openclaw-source-study](raw/projects/openclaw-source-study)

## Tech Radar 编译（2026-12-30）

- [FastAPI-MCP](wiki/entities/FastAPI-MCP.md) - FastAPI 0.169.0 原生 MCP 支持 app.mcp() 与鉴权隔离风险
- [Android-Post-Quantum-TLS](wiki/concepts/Android-Post-Quantum-TLS.md) - Android 后量子 TLS 迁移时间线与开发者动作清单
- [Codex-Mobile](wiki/entities/Codex-Mobile.md) - 更新：Codex Cloud iPhone/iPad 实时预览（2026-12-28）
- [Agent-Guardrails-Regression-Not-Prediction](wiki/syntheses/Agent-Guardrails-Regression-Not-Prediction.md) - Agent 写 guardrail 防回归不防新 bug，CI 变绿还要审计测试弱化
- [Skills-As-Framework-Primitive](wiki/concepts/Skills-As-Framework-Primitive.md) - Skills 成为框架原语，竞争点是信任边界
- [Code-Mode-Tool-Surface](wiki/concepts/Code-Mode-Tool-Surface.md) - 工具面塌缩进 Code Mode，权限粒度下沉到路由

## Tech Radar 编译（2026-12-31）

- [AI-Client-Trust-Boundary-Umber-Finch](wiki/syntheses/AI-Client-Trust-Boundary-Umber-Finch.md) - 两个桌面客户端之后：隐私开关不是执行机制，信任按可审计面与服务端强制分级（2027-01-01 更新：Codex 本地 diff 外发）
- [Agent-Blast-Radius-Isolation-Not-Approval](wiki/concepts/Agent-Blast-Radius-Isolation-Not-Approval.md) - Agent 破坏半径靠隔离/受控操作面/可回退，不靠逐条审批
- [Evidence-Bound-Acceptance](wiki/syntheses/Evidence-Bound-Acceptance.md) - 验收结论绑冻结 AC、源码快照与证据 hash；信任按独立反馈回路分级
