---
level: 深入
tags: [SD-WAN, 专线, 组网, 策略路由, 分支互联]
summary: SD-WAN 与分支组网：用策略选择链路、Overlay 隧道与集中控制，理解它和传统专线/MPLS 的取舍。
---

# SD-WAN 与分支组网

> [!ABSTRACT] 一句话版本
> - SD-WAN 把链路选择从设备本地配置变成集中策略：按应用、延迟、成本选路径。
> - 底层仍依赖 Underlay（Internet/4G/专线）与 Overlay 隧道，不是新技术魔法。
> - 关键取舍是成本、可靠性与可观测性，而不是「能不能通」。

## 一、传统组网的痛点

- MPLS 专线贵、开通慢；
- 分支设备配置分散，策略变更要逐台改；
- 多条链路常常主备浪费，无法按应用分流。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：SD-WAN 把路径决策集中到策略层">
<text class="ts" x="380" y="24" text-anchor="middle">SD-WAN 的价值在策略与运维</text>
<rect class="b1" x="25" y="66" width="130" height="44" rx="9"/>
<rect class="b2" x="180" y="66" width="130" height="44" rx="9"/>
<rect class="b3" x="335" y="66" width="130" height="44" rx="9"/>
<rect class="b5" x="490" y="66" width="120" height="44" rx="9"/>
<rect class="b1" x="635" y="66" width="100" height="44" rx="9"/>
<line class="l" x1="155" y1="88" x2="180" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="310" y1="88" x2="335" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="465" y1="88" x2="490" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="610" y1="88" x2="635" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="90" y="79" text-anchor="middle" dominant-baseline="middle">分支 Edge</text>
<text class="ts" x="90" y="98" text-anchor="middle" dominant-baseline="middle">应用识别</text>
<text class="ts" x="245" y="79" text-anchor="middle" dominant-baseline="middle">链路探测</text>
<text class="ts" x="245" y="98" text-anchor="middle" dominant-baseline="middle">延迟/丢包</text>
<text class="ts" x="400" y="79" text-anchor="middle" dominant-baseline="middle">控制器</text>
<text class="ts" x="400" y="98" text-anchor="middle" dominant-baseline="middle">下发策略</text>
<text class="ts" x="550" y="79" text-anchor="middle" dominant-baseline="middle">路径选择</text>
<text class="ts" x="550" y="98" text-anchor="middle" dominant-baseline="middle">专线/Internet</text>
<text class="ts" x="685" y="79" text-anchor="middle" dominant-baseline="middle">数据中心</text>
<text class="ts" x="685" y="98" text-anchor="middle" dominant-baseline="middle">汇聚出口</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">应用识别 · 链路探测 · 集中控制 · 隧道加密</text>
</svg>
<figcaption>图 1：SD-WAN 把路径决策集中到策略层</figcaption>
</figure>

## 二、SD-WAN 的组成

- **Edge 设备**：建立隧道、测链路质量、执行策略；
- **控制器**：统一下发策略与密钥；
- **Orchestrator**：监控、报表与变更管理。

应用识别通常基于五元组、DPI 或 SLA 探针。

## 三、链路选择策略

| 应用 | 策略 |
| --- | --- |
| 语音/视频 | 低延迟低丢包链路优先 |
| 关键业务 | 专线优先，Internet 备份 |
| 大文件/备份 | 廉价 Internet |

<figure class="fig">
<svg viewBox="0 0 760 230" class="dg" role="img" aria-label="图 2：SD-WAN 按应用类型把流量分配到不同质量的链路">
<text class="th" x="380" y="34" text-anchor="middle">按应用选链路，而不是按主备</text>
<rect class="b1" x="40" y="95" width="150" height="50" rx="9"/>
<text class="tb" x="115" y="111" text-anchor="middle" dominant-baseline="middle">分支 Edge</text>
<text class="ts" x="115" y="131" text-anchor="middle" dominant-baseline="middle">识别应用</text>
<line class="la" x1="190" y1="110" x2="260" y2="73" marker-end="url(#arr-a)"/>
<line class="l" x1="190" y1="120" x2="260" y2="115" marker-end="url(#arr)"/>
<line class="ld" x1="190" y1="130" x2="260" y2="157"/>
<rect class="b2" x="260" y="56" width="230" height="34" rx="8"/>
<text class="ts" x="375" y="73" text-anchor="middle" dominant-baseline="middle">MPLS 专线：低延迟贵</text>
<rect class="b3" x="260" y="98" width="230" height="34" rx="8"/>
<text class="ts" x="375" y="115" text-anchor="middle" dominant-baseline="middle">Internet 1：便宜</text>
<rect class="b5" x="260" y="140" width="230" height="34" rx="8"/>
<text class="ts" x="375" y="157" text-anchor="middle" dominant-baseline="middle">Internet 2：备份</text>
<text class="ts" x="510" y="73" dominant-baseline="middle">语音 / 视频</text>
<text class="ts" x="510" y="115" dominant-baseline="middle">大文件 / 备份</text>
<text class="ts" x="510" y="157" dominant-baseline="middle">故障时接管</text>
<rect class="bg" x="40" y="186" width="680" height="32" rx="9"/>
<text class="ts" x="380" y="202" text-anchor="middle" dominant-baseline="middle">探针持续测延迟丢包，策略按应用而不是按接口</text>
</svg>
<figcaption>图 2：主备是浪费，按应用分流才用得上每条链路</figcaption>
</figure>

和传统主备最大的差别：**主备模式下备用链路平时完全闲置**，而 SD-WAN 按应用把流量分到各条链路上，每条都在干活。

> [!WARNING] 探针准确性和切换抖动是实际难点
> 探测周期太长，故障发现慢；太短，链路质量轻微波动就触发切换，反而造成抖动。实践中要加**滞后区间**——劣化到阈值才切走，恢复到明显更好才切回，和水位线是同一个道理。

## 四、风险与边界

> [!CAUTION] 别把 SD-WAN 当安全边界
> 隧道加密解决传输安全，但分支本地的访问控制、终端安全仍需独立设计。

控制器可用性也至关重要：它挂了不一定断网，但策略变更与新分支上线会受阻。

## 例子：策略示例

```text
应用=语音      → 首选 MPLS，丢包>1% 或延迟>150ms 切 Internet
应用=视频会议  → 低延迟链路优先，允许双链路并发
应用=备份      → 仅 Internet，低优先级
所有流量      → 隧道加密，集中日志
```

## 深化：链路探测要可信

- 探针目标要覆盖真实业务路径，不能只测公网任播地址。
- 探测频率太高会增加流量，太低则故障发现慢。
- 切换要有滞后与惩罚机制，避免链路抖动导致来回切换。

> [!TIP] 专线仍不可替代
> 对确定性要求极高的业务，MPLS/专线仍比 Internet 更可控。

## 进阶：SASE 与网络边界重构

SD-WAN 常与 SAFE/SASE 一起讨论：把网络与安全能力（SWG、CASB、ZTNA）放在云端边缘。

这意味着：

- 分支不再把流量全部回传总部；
- 身份与设备状态成为访问决策的核心；
- 网络团队与安全团队的职责边界重新划分。

理解 SD-WAN 是理解现代分支网络演化的第一步。

## 常见坑

1. 把 SD-WAN 当防火墙替代
2. 链路探针只测单一目标
3. 切换无滞后导致震荡
4. 忽略控制器高可用
5. 所有应用都走同一条链路

## 自测题

> [!QUESTION] SD-WAN 由哪些部分组成？
> 分支 Edge 设备、集中控制器与编排/监控平台；底层依赖 Underlay 与 Overlay 隧道。

> [!QUESTION] 链路选择策略通常按什么制定？
> 按应用类型与 SLA（延迟、丢包、成本）选择不同链路。

> [!QUESTION] SD-WAN 能否替代安全边界？
> 不能。隧道加密只保护传输；访问控制、终端与分支安全仍需独立设计。

> [!QUESTION] 链路切换为什么要加滞后？
> 避免探测抖动导致应用路径频繁切换，造成会话中断与体验波动。
