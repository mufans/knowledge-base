---
title: "Context Engineering：决定成败的是上下文，不是提示词"
type: concept
tags: ["Context-Engineering", "Agent-Architecture", "Claude-Code"]
updated: "2026-12-30"
review_by: "2027-06-30"
status: active
description: "系统性设计输入给 LLM 的内容、顺序与边界；强模型时代从加约束转向删约束"
---

# Context Engineering：决定成败的是上下文，不是提示词

**一句话结论**：Agent 输出质量主要由「喂了什么上下文」决定，而不是提示词写得多精巧；模型越强，越要删掉过时约束而不是继续加。

Carta Healthcare 的临床抽象系统每年处理 22,000+ 手术病例，做到 98-99% 的 inter-rater reliability。团队复盘时说得很直白：最难的问题不是写出完美 prompt，而是 context construction——比如查体重值时，关键不是「找一个体重」，而是「找手术开始时间之前最近一次记录的体重」，术后两天的值是无效数据。每个数据点要配不同的源文档、时间窗口和上下文量，运行时动态组装，且每个结果都要能展示证据链供专家验证。这套经验对移动端同样成立：端侧 Agent 读用户数据、调系统 API 时，时间边界和数据新鲜度往往比模型选择更决定对错。

另一组证据来自用 Claude Code 创业的 YC 团队：他们把工作拆成 Research → Planning → Implementation 三阶段，每阶段独立 session、只传递精炼结论，子 Agent 并行研究代码库不同区域。原因很朴素——当输出出现意外或低质量，通常是上下文里存在互相矛盾的指令。阶段分离本质上是上下文隔离。

2026 年 7 月 Anthropic 面向 Claude 5 代模型（Opus 5、Fable 5）发布新规则，把方向推得更远：他们从 Claude Code 系统提示词中删掉 80% 以上内容，编码评估无可测量损失。审查内部记录时发现同一请求常收到冲突指令——系统提示说「适当写文档」，用户说「不要加注释」，skills 说「遵循最佳实践」——多重约束互相打架，反而束缚模型。为 Claude 3/4 时代设计的约束，在强模型上可能适得其反。`claude doctor`（`/doctor`）就是为自动扫描、删除过时或冲突约束而加的。

## 原则清单

1. **先设计 context 管道，再写 prompt**：需要什么信息、从哪来、如何过滤、以什么顺序组织。顺序和边界（时间、版本、作用域）写进组装逻辑，不靠模型猜。
2. **隔离优于堆叠**：研究、规划、实现分开 session，只传结论。长任务中上下文矛盾是质量下降的第一嫌疑犯，出现异常先查矛盾、必要时开新对话。
3. **约束要定期瘦身**：每次模型升级，逐条复审 AGENTS.md / CLAUDE.md / skills 里的约束，删掉不影响质量的就删。安全边界类约束保留，风格类约束优先删。
4. **评估先行且可归因**：能区分失败是 prompt 问题、context 问题还是 retrieval 问题，否则优化全是玄学。
5. **结果可追溯**：关键输出附证据来源（文件、时间戳、原文），让人能验证而不是只能相信。

## 判断与边界

「删约束」的前提是模型足够强且有评估兜底；没有回归评估时盲删，失去的是行为控制（安全边界、输出格式）。正确顺序是先建评估、再删约束、用评估确认无损失。弱模型、端侧小模型场景下结论相反：约束和结构化上下文仍是主要增益来源。

相关：[Multi-Agent-Systems-Design](Multi-Agent-Systems-Design.md)（上下文隔离）、[Context-Window-Optimization](Context-Window-Optimization.md)（窗口与缓存）。

## 来源

- [Carta Healthcare 临床抽象案例](https://claude.com/blog/carta-healthcare-clinical-abstractor)
- [YC 团队用 Claude Code 创业](https://claude.com/blog/building-companies-with-claude-code)
- [Claude 5 代模型 Context Engineering 新规则](https://claude.com/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models)
