---
title: "Android 后量子 TLS 迁移：X25519MLKEM768 与 P-256 公共 CA 不信任时间线"
category: "concepts"
tags: ["Android", "TLS", "后量子密码", "网络安全", "证书"]
date: "2026-12-30"
---

# Android 后量子 TLS 迁移：X25519MLKEM768 与 P-256 公共 CA 不信任时间线

> 来源：[Android Developers Blog 官方文](https://developer.android.com/blog/posts/securing-androids-network-connections-for-the-quantum-era)（2026-12-29 发布，作者 Bram Bonné、Sebastian Poreba、Shuaibo Huang）
> 编译日期：2026-12-30（Tech Radar A 级信号入队后编译）

## Fact（已核实事实）

- Android 网络栈升级为抗量子：混合后量子密钥交换 X25519MLKEM768 将成为 TLS 1.3 首选密钥交换机制，覆盖受支持的 Android 12 及以上设备，2027 年 1 月内通过 Google Play 系统更新灰度到 Conscrypt 表面（如 HttpsURLConnection、默认 TLS 配置的 OkHttp）；经典回退顺序改为 P-384 优先于 X25519、P-256（[官方文](https://developer.android.com/blog/posts/securing-androids-network-connections-for-the-quantum-era)）。
- Conscrypt 默认密钥交换顺序计划从 X25519、P-256、P-384 变为 X25519MLKEM768、P-384、X25519、P-256（2027 年 1 月，[官方文](https://developer.android.com/blog/posts/securing-androids-network-connections-for-the-quantum-era)）。
- 公共 CA 的 ECDSA P-256 根与中间证书将在 Chrome 2027 年 3 月迁移后不久被 Android 不信任；P-256 叶子证书仍被接受，但官方强烈建议一并迁移到 P-384（[官方文](https://developer.android.com/blog/posts/securing-androids-network-connections-for-the-quantum-era)）。
- 2027 年初增加私有 ML-DSA 信任锚支持，年内晚些时候推出基于 Merkle Tree Certificates（MTCs）的后量子信任库（[官方文](https://developer.android.com/blog/posts/securing-androids-network-connections-for-the-quantum-era)）。
- WebView、HttpEngine、Cronet、Chrome 已在 2024–2025 年上线 ML-KEM；本次变化主要补齐 Conscrypt/OkHttp 等嵌入式客户端表面（[官方文](https://developer.android.com/blog/posts/securing-androids-network-connections-for-the-quantum-era)）。
- 官方给开发者的动作清单：验证服务端/CDN/负载均衡/TLS 终止端点符合 RFC 9846（TLS 1.3）且正确处理多包 ClientHello 与更大的 QUIC Initial 包；服务端部署 X25519MLKEM768（需双端支持）；优先 HttpEngine 或默认 TLS 配置客户端，避免自定义 SSLSocketFactory/X509TrustManager；移除 TLS 1.2-only 的旧依赖（如 OkHttp <3.12）；2027 年 3 月前审计证书锁定（pin-set、OkHttp CertificatePinner 等），尤其链中含 P-256 者；自带 BoringSSL/OpenSSL 或裸 TLS socket 的 App 不会自动获得平台更新，需独立升级测试（[官方文](https://developer.android.com/blog/posts/securing-androids-network-connections-for-the-quantum-era)）。

## Inference（推断）

- 风险不在算法本身而在兼容性长尾：多包 ClientHello 会触发老旧防火墙、WAF/反爬与 DoS 防护设备的误杀，2027 年 1 月灰度期是线上 TLS 握手失败率的观察窗口。
- 证书锁定与自定义 TLS 栈是移动端团队的主要存量债务：锁定 P-256 链或静态根证书的 App 会在 2027 年 3 月后出现硬失败，且无法靠服务端单独修复（需发版）。

## Hypothesis（待验证）

- iOS/HarmonyOS 可能在 2027 年跟进类似的混合密钥交换与 P-256 降级时间线；跨端团队应把「证书链算法盘点」做成三端统一清单，而非只查 Android。

## 反面证据与边界

- 时间线为官方「计划/目标」表述（targeted/planned），灰度节奏可能调整；叶子 P-256 仍被接受，不必恐慌式全量换证，优先处理根/中间链与锁定配置。
- HarmonyOS/iOS 侧无对应官方时间线证据，上文跨端推测为 Hypothesis，不应当作事实排期。

## 可执行建议

1. 2027 年 1 月前：盘点 App 内证书锁定配置与自带 TLS 库版本；用 Google system services public beta 设备预测 TLS 变化。
2. 与后端/CDN 负责人确认 X25519MLKEM768 支持与证书链算法（根/中间是否含 P-256），迁移到 P-384 或 RSA 链，老设备兼容需双链时同时提供 RSA。
3. 2027 年 1–3 月监控握手失败率与证书校验失败埋点，按 Android 版本与网络环境分桶。

## 关联

- [Codex-Mobile](../entities/Codex-Mobile.md)：移动端 Agent 形态与网络栈演进的交叉背景
