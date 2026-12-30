---
title: "Hermes vs OpenClaw：学什么，不用什么"
type: synthesis
tags: ["Hermes", "OpenClaw", "Agent", "Self-Improving"]
updated: "2026-12-30"
review_by: "2027-06-30"
status: active
description: "Hermes 强在自我改进闭环，OpenClaw 强在个人助手平台；对 Ana 的价值在借鉴设计而非复活任一流水线"
---

# Hermes vs OpenClaw：学什么，不用什么

**一句话结论**：Hermes 是「让 Agent 自己学会变好」，OpenClaw 是「让 Agent 主动服务用户」；对 Ana 而言两者都不值得复活为知识库流水线，值得借鉴的是各自的设计细节。

| 维度 | Hermes Agent | OpenClaw |
|---|---|---|
| 定位 | Self-Improving Agent（Nous Research，Python） | Personal Agent Platform（TypeScript/Node.js） |
| 记忆 | MEMORY.md + USER.md，容量受限、会话内冻结快照保护 prefix cache；写入有注入/外泄安全扫描、原子写入、文件锁；可接外部记忆 provider | MEMORY.md + 每日日记 + USER.md，无硬容量限制，会话中即读即写 |
| 技能 | agentskills.io 兼容，带 create/patch/edit 工具与 9 级 fuzzy match，安装有安全扫描 | 同为 skills 体系，靠文件工具直接编辑，生态与扩展数量占优 |
| 自我改进 | Nudge Engine：每 N 轮自动审查记忆与技能并更新，不阻塞用户 | 无自动审查，靠 SOUL.md/AGENTS.md 规则约束；有 Heartbeat 定时主动检查 |
| 执行环境 | 6 种终端后端（Local/Docker/SSH/Daytona/Modal/Singularity），上下文自动压缩 | 主要本地执行；强在 subagent 委派、cron/TaskFlow、多设备 Node 连接（Android/iOS/macOS） |
| 平台 | 多消息平台适配，含钉钉/飞书/企业微信 | 渠道与扩展生态更广，人格化文件（SOUL/IDENTITY/AGENTS）成熟 |

## 裁决

- **借 Hermes 的**：Nudge 式自动审查（记忆/技能定期自检，而不是靠人记得）、冻结快照保 prefix cache（长会话 token 成本）、记忆写入安全扫描与原子写入、fuzzy find & replace 提升文件编辑成功率。
- **借 OpenClaw 的**：Heartbeat 主动检查、双文件记忆（日记与长期分离、子任务隔离加载）、subagent 委派与 session fork、人格文件三层定义。
- **都不做的**：不再用任一框架自建本地采集/编译流水线。旧知识库停摆的根源正是本地调度链太脆（关机、网关、额度任一断裂全链停）；采集与编译已迁到 Muse 定时任务 + GitHub PR 审阅，框架只作为设计参考。

## 时效说明

本页对比基于 2026-04 的源码级分析（当时 Hermes v0.11.0），2026-12-30 按 v2 规则重写时未逐项复核两项目最新版本；表中能力细节可能已变化，引用前查官方仓库。设计哲学层面的结论（自我改进 vs 主动服务）相对稳定，这也是本页保留的理由。相关页：[OpenClaw](../entities/OpenClaw.md)。

## 来源

- [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent)
- [openclaw/openclaw](https://github.com/openclaw/openclaw)
