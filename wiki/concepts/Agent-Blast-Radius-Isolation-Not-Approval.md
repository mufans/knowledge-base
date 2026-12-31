---
title: "Agent 的破坏半径靠隔离控制，不靠审批"
type: concept
tags: ["Agent", "sandbox", "权限", "rm -rf", "Qwen Code", "过夜任务"]
updated: "2026-12-31"
review_by: "2027-06-30"
status: active
description: "全权限过夜清理 rm -rf 事故 + Qwen Code 受控 Git 引擎：审批疲劳必然导向全开，真正的护栏是隔离、受控操作面与可回退。"
---

# Agent 的破坏半径靠隔离控制，不靠审批

**结论：逐条审批不是护栏，它是护栏的敌人——审批疲劳必然把人推向全开权限，而全开之后一次 shell 语义错误就是全损。控制 Agent 破坏半径只有三件真东西：运行隔离（它够不着什么）、受控操作面（危险动作不走自由 shell）、可回退（出事能还原）。**

事故样本很典型。2026-12-28 一位 r/ClaudeCode 用户自述：给 Agent 全权限、无审批做清理并过夜运行，前两小时正常，随后 Agent 自写清理脚本，内含 `rm -rf "$BUILD_DIR"/*`，而 `BUILD_DIR` 从未设置，展开后近似对根目录递归删除，repo 与 home 丢失（[AI Signal 对原帖的索引](https://ai-signal.ericblue.com/posts/ai-signal-2026-12-29/)；Reddit 原帖直连被拦截，细节经 digest 转述）。注意失效链的每一环都合理：不想按 200 次 yes，所以关审批；任务是「清理」，所以写删除脚本；变量名看起来没问题，所以没人检查它是否被赋值。**没有任何一环靠「更仔细审批」能拦住**——过夜时根本没人在场，醒着时人也读不出未赋值变量。

产品侧正在往同一个方向收敛。Qwen Code v0.34.0（2026-12-29）把 Git 操作从模型拼 shell 改为 Managed Git 引擎：分支/远程、preview/stage/commit、snapshot-bound patch export 都走受控接口；ACP 支持 session rewind；单 turn 默认上限 1000 次工具调用（[Qwen Code v0.34.0 release](https://github.com/QwenLM/qwen-code/releases/tag/v0.34.0)）。这三件事分别是操作面收敛、可回退、失控硬上限——没有一件是「多弹一次确认框」。这也和 Code Mode 的方向一致：权限粒度从工具名下沉到受控路由（见 [Code-Mode-Tool-Surface](Code-Mode-Tool-Surface.md)）。

落到 Ana 的过夜/长任务配置，按破坏半径从大到小排：

1. **隔离先行**：容器/VM/worktree 非 root 运行，只挂载项目目录，项目外只读或不可见。Agent 删光挂载区也只是删光一个可重建的工作区。
2. **运行前自动 snapshot**：git stash 式快照或文件系统快照，任务结束再决定保留与否。没有 snapshot 的过夜任务等于裸奔。
3. **破坏性命令 deny-list 做兜底而非主力**：hook 拦截 `rm -rf`、未引用变量展开、磁盘级命令。兜底的定位是拦低级错误，不是替代隔离。
4. **审批只留给不可逆且低频的动作**：发布、推送、付款、对外发送。高频动作要审批，等于训练自己无脑点 yes。

失效条件：如果 Agent 运行时默认提供强隔离与自动快照（如云端 sandbox 默认开启且本地目录只读挂载），第 1、2 条可由平台代劳；但「审批疲劳导向全开」这条人因规律不会消失，审批范围仍应保持低频。
