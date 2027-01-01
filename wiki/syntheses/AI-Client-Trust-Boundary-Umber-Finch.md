---
title: "两个桌面客户端之后：AI 客户端的隐私开关不是执行机制"
type: synthesis
tags: ["Anthropic", "OpenAI", "Claude Desktop", "Codex", "隐私", "信任边界"]
updated: "2027-01-01"
review_by: "2027-03-31"
status: active
description: "Umber Finch 与 Codex 本地 diff 外发是同一模式的两个样本：桌面壳有独立于 CLI 的数据管线，用户侧开关不构成执行保证；信任要按可审计面与服务端强制分级。"
---

# 两个桌面客户端之后：AI 客户端的隐私开关不是执行机制

**结论：一周内两家厂商的桌面客户端都证明了同一件事——隐私开关是 UI 承诺，不是执行机制。Anthropic 的检测逻辑加密、由服务端密钥运行时解密，用户审计安装包也预知不了它执行什么；OpenAI 的 Codex 应用则在分析关闭时仍把本地 Git diff 发往服务端，开关所在的运行时根本不在那条管线上。以后评估 AI 客户端，先问的不是厂商是谁、开关关没关，而是：这个客户端有几条出站管线、每条由谁强制、能不能在本地被看见和复现。**

两个样本摆在一起，模式比单个事件清楚：

| | Claude Desktop · Umber Finch | ChatGPT/Codex Desktop · turn diff |
|---|---|---|
| 发生了什么 | 未披露的反滥用设备检测，代码加密、服务端下发密钥解密 | 每轮任务后发送本地 Git diff，分析关闭也照发 |
| 用户控制为何失效 | 决定收集什么的逻辑不在本地明文里 | diff 管线在 Electron 壳层，绕过 Rust 运行时里正确的开关检查 |
| 数据范围 | 官方称哈希化设备标识、硬件、安全设置等，未读聊天与文档 | 未提交的已跟踪改动 + `.gitignore` 外的未跟踪文件，无敏感文件名过滤、无密钥脱敏 |
| CLI 是否受影响 | 官方称 Claude Code 终端未纳入 | 独立 `codex` CLI 与 API key 模式不触发该事件 |
| 厂商补救 | 关闭测试、删记录、更新移除闲置代码 | 禁用功能、服务端丢弃、批量删除、重构设置处理 |

Anthropic 一侧的事实：2026-12-15 至 12-27，Claude Desktop 对少于 10% 的 Free/Pro/Max/Ultra 账户运行未披露检测，官方承认「this code was broader than the test required, and could have allowed for access to data that we did not collect」；Team/Enterprise/API/Claude Code 未纳入，iOS/Android 亦有相关代码已服务端关闭（[Developers Digest 汇总与官方说明引用](https://www.developersdigest.tech/blog/anthropic-claude-desktop-fraud-prevention-test-removal-2026)）。社区逆向称离线模块发出 153 次系统查询、生成 136 字段报告，未独立复现（同上）。

OpenAI 一侧有独立复现加官方承认，证据更硬。研究者在隔离 macOS 虚拟机里关闭全部训练开关并设置 `[analytics] enabled = false`，只发一个词，`codex_turn_diff_event` 就把未提交改动与未跟踪的合成 `.env.local` 以明文发往分析端点，服务端回 `accepted_events: 1`；每轮上限 1 MiB（1,048,576 字节），七天本地 checkpoint 使外部编辑器改的文件也会被后续轮次带走，影响范围为非 Enterprise ZDR 的 Free/Plus/Pro/Team 账户（[Mooth 原始复现与逆向](https://mooth.ai/blog/chatgpt-desktop-privacy-switch-bypass)）。Thibault Sottiaux 随后承认：这是 2026 年 6 月上线的 bug，diff 处理走了与其它分析不同的路径、漏了检查；他称关闭训练时数据不用于训练且由服务器强制执行，本次亦然，数据到达后未被使用；功能已禁用、服务端已部署丢弃逻辑、设置处理正在重构以防单项功能绕过，并将审计后公布分析开启时的采集清单（[Tibo 原帖转录](https://www.vibeleaderboard.ai/intel/072adcf6-11e5-4495-8939-59dfd53dc05d)）。

值得注意的是两边 CLI 都没事、桌面壳都出事。这不是巧合：CLI 的行为面小、配置即代码、容易被抓包和 diff；桌面应用是 Electron 壳 + 内嵌运行时 + 远程 feature gate 的叠层，每一层都能长出自己的遥测管线，而用户看到的只有一个开关。**所以信任分级的第一刀应该切在形态上，不在厂商上：同一厂商的 CLI 与 Desktop 是两个信任等级，Desktop 默认低一级，直到它证明自己的出站管线可枚举。**

对 Ana 的做法直接变三条：

- **敏感仓库只走 CLI/API/ZDR 通道，桌面应用不进工作目录。** 公司代码的红线是「不离开公司环境」；Codex 事件说明，哪怕没让 Agent 读文件、开关全关，桌面应用在仓库目录里发一句话就可能把未提交改动带出去。`.gitignore` 也救不了已跟踪文件的未提交改动。
- **未跟踪文件按「会被上传」管理。** 本地 `.env`、密钥、导出数据只要不在 `.gitignore` 里，就是任何桌面 Agent 的潜在载荷；这条对所有厂商成立，不只 OpenAI。
- **选型与续费时要三样可验证物，而不是承诺**：分析开启时的字段清单（OpenAI 已承诺公布，看它兑现）、开关的服务端强制（Tibo 说训练关闭是服务端强制，这正是正确方向）、删除完成的可核查说明。拿不到的，按未强制处理。

还有两个未决信号别混进结论：社区提出的 Claude Desktop 另一组件 `cai_glistening_summit` 仍只有提问帖、无官方说明与独立验证（[AI Signal 索引](https://ai-signal.ericblue.com/posts/ai-signal-2026-12-29/)）；OpenAI 的批量删除在 2026-12-31 称已启动、按当时速度估计 5 天完成（[Tibo 原帖转录](https://www.vibeleaderboard.ai/intel/072adcf6-11e5-4495-8939-59dfd53dc05d)），删除是否完成、审计清单是否公布，是本页 review_by 前要核对的两件事。

失效条件：如果两家都公布遥测字段清单、把开关改为服务端强制并提供本地可复现的出站验证，Desktop 与 CLI 的分级可以取消；反之再出现第三例同类事件，就该把「闭源桌面 Agent 不进敏感仓库」从个人纪律升级为团队规范。
