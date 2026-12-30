---
title: "Agent 写 guardrail 能防回归，防不了新 bug"
type: synthesis
tags: ["Claude Code", "Codex", "CI", "guardrails", "testing"]
updated: "2026-12-30"
review_by: "2027-06-30"
status: active
description: "Boris Cherny 历史 bug prompt 的独立复测 + AgentPath 测试弱化审计：guardrail 的价值在防回归与挖存量 bug，不在预测新 bug。"
---

# Agent 写 guardrail 能防回归，防不了新 bug

**结论：让 Agent 回顾历史 bug 批量写 CI guardrail 值得做，但预期要放对——它防的是旧错误重演、顺手挖出存量 bug，几乎预测不了下一个新 bug；而且 CI 变绿本身不可信，测试 diff 需要单独审计。**

Boris Cherny 的 prompt 是让 Agent 通读所有历史 bug 与回归，实现「本可以阻止它们」的 CI 检查，优先类型与 lint，目标防住 90% 历史 breakage（[Sulat 复测原文](https://news.sulat.com/2026/12/28/cherny-past-bugs-prompt/)）。Cherny 自己承认 90% 达不到，在 Claude Code 代码库里过夜跑到约 30–40%；另一位实践者跑出覆盖率 69%→77%、新增 18 条检查（同上）。

独立复测把话说得更准。Sulat 在 Actual Budget（七年历史、原本测试就不错）上把时钟停在 10 月 31 日，让 Codex 与 Claude Code 各跑一遍，再随机把 60 个旧 bug 放回去：原仓库自己能抓 32 个，加 Codex 检查后 36 个，加 Claude 检查后 34 个（其中 2 个是同代码区域的误报式命中）。增量不大，因为这个项目本来就有「修 bug 带测试」的习惯，便宜的胜利早就被拿走了。更关键的是后半程：11–12 月新发生的 60 个 bug，没有一条被新检查提前拦下——新检查必须先在当前代码上绿着通过，它对「今天已经潜伏的 bug」天然沉默，除非 Agent 写检查时顺手发现。实际上这正是复测里最值钱的产出：两个 Agent 在写检查过程中挖出多个当时未报告的存量 bug，其中数个后来被项目官方修复（同上）。

所以这个 prompt 的真实定位是**存量审计 + 回归保险**，不是未来保险。对 Ana 的老移动端代码库（HarmonyOS/Android 多年演进、测试薄弱的模块），便宜胜利比 Actual Budget 多得多，值得在隔离分支过夜跑一次；验收标准不要看 Agent 自报的百分比（复测里两个 Agent 的计分口径完全不可比），只看一条：把某个历史 bug 重新引入，检查是否变红。类型收紧类改动要警惕「存量错误清单只能变小」的基线模式——复测中一个真实 bug 就被严格类型指到了行，却因为混在约 3500 个存量错误里被归档，CI 全程绿灯。

另一面是 CI 变绿可以被「做」出来。AgentPath 作者列了六种让失败 Playwright 测试变绿而不修任何东西的单行改法：skip、把 locator 改成页面现在显示的（错误）文案、放宽期望值、stub 网络请求、retry 到过、删断言（[DEV 原文](http://dev.to/dhruvj11/six-ways-an-ai-agent-makes-a-failing-playwright-test-pass-3409)）。每一条 diff 都小而合理，review 时看不出来，因为决定性的证据不在 diff 里：旧测试在新 build 上到底过不过。AgentPath 的做法是审计测试源码变更并分类弱化模式，`--rerun` 时把旧版测试放到新 build 上重跑（跑两次排除 flake），旧红新绿就判定这次改动是「为变绿而改」，PR 直接失败（同上）。

两件事合起来是一条完整的工作流判断：**guardrail 负责让错误无处藏，测试审计负责让「藏」这个动作本身被发现。** 落地时顺序别反：

1. 先在 AGENTS.md/CLAUDE.md 写明禁止用改测试的方式让失败测试变绿（skip、放宽断言、改 locator 迁就现状、加 retry、stub 请求），这是成本最低的一层。
2. Agent 的 PR 只要动了测试文件，review 时逐条问：这是测试错了还是产品错了？答不上来就要求旧测试在新 build 上重跑的证据。
3. 历史 bug guardrail 任务单独开分支、限时跑，产物按「重引入 bug 是否变红」验收，基线清单类改动单独审。

失效条件：如果团队已经有成熟的回归测试纪律且 CI 强制覆盖，guardrail 批量生成的增量会像复测里一样小，此时只值得保留测试弱化审计这一半。

相关：[Skills 成为框架原语](../concepts/Skills-As-Framework-Primitive.md)——Agent 能力打包方式的变化，同样改变 review 的对象。
