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

SD-WAN 的核心是**按应用选路**，而不是只按目的地址：

```text
策略一  视频会议      → 走延迟最低的链路，丢包超过 1% 就切
策略二  文件同步      → 走带宽最大的链路，延迟无所谓
策略三  访问总部 ERP  → 必须走 MPLS 专线
策略四  其他上网流量  → 走本地宽带直接出去
```

第四条是 SD-WAN 最常见的收益来源——**本地直接上网（local breakout）**：

```text
传统做法：分支的所有流量都回总部，再统一出公网
          访问一个公有云服务：分支 → 总部（绕 30 ms）→ 云
新做法：  非内网流量在分支直接出去
          分支 → 云（5 ms）
```

**省下的不只是延迟，还有专线带宽。** 一个 100 人的分支，视频会议和云办公占了七成流量，全回总部意味着专线要按这个量买。

链路质量的度量是持续做的：

```text
每条链路上跑探测，每秒若干个包
测三个指标：延迟、抖动、丢包
按策略定义的阈值实时切换
```

**切换的粒度是「会话」还是「包」，差别很大：**

| 粒度 | 做法 | 问题 |
| --- | --- | --- |
| 按会话 | 新会话走新链路，老会话不动 | 切换慢，但不会乱序 |
| 按包 | 逐包选最优链路 | 切换快，但会乱序，TCP 性能反而下降 |

**多数实现选按会话**，并对特别重要的流量（如视频）做**双发**：同一份数据在两条链路上各发一份，接收端去重。代价是带宽翻倍，换来的是丢包几乎为零——**这在实时音视频上是划算的，在文件传输上就不是。**

## 深化：链路探测要可信

- 探针目标要覆盖真实业务路径，不能只测公网任播地址。
- 探测频率太高会增加流量，太低则故障发现慢。
- 切换要有滞后与惩罚机制，避免链路抖动导致来回切换。

> [!TIP] 专线仍不可替代
> 对确定性要求极高的业务，MPLS/专线仍比 Internet 更可控。

## 进阶：SASE 与网络边界重构

SD-WAN 解决了「分支怎么连」，但它假设用户在分支里：

<figure class="fig">
<svg viewBox="0 0 760 282" class="dg" role="img" aria-label="图 3：从以数据中心为中心到以用户为中心的网络结构变化">
<text class="th" x="380" y="28" text-anchor="middle">安全能力放在哪，跟着用户在哪走</text>
<rect class="bg" x="30" y="52" width="330" height="150" rx="10"/>
<text class="th" x="195" y="74" text-anchor="middle">以数据中心为中心</text>
<text class="ts" x="195" y="104" text-anchor="middle">所有流量回总部过安全设备</text>
<text class="ts" x="195" y="128" text-anchor="middle">远程用户要先拨 VPN 回来</text>
<text class="ts" x="195" y="152" text-anchor="middle">访问云服务要绕一大圈</text>
<text class="ta" x="195" y="180" text-anchor="middle">用户和资源都不在那里了</text>
<rect class="bg" x="400" y="52" width="330" height="150" rx="10"/>
<text class="th" x="565" y="74" text-anchor="middle">以用户为中心</text>
<text class="ts" x="565" y="104" text-anchor="middle">安全能力做成就近的云服务</text>
<text class="ts" x="565" y="128" text-anchor="middle">用户就近接入最近的节点</text>
<text class="ts" x="565" y="152" text-anchor="middle">在那里做身份验证与策略检查</text>
<text class="ta" x="565" y="180" text-anchor="middle">不用绕回总部</text>
<text class="ta" x="380" y="226" text-anchor="middle">推动这个变化的是「用户在家、应用在云」这个事实</text>
<rect class="bg" x="40" y="240" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="257" text-anchor="middle" dominant-baseline="middle">总部既不是用户所在地，也不是资源所在地，再当枢纽就不合理</text>
</svg>
<figcaption>图 3：网络结构跟着「用户和资源在哪」走，这一直是条规律</figcaption>
</figure>

把这条规律放在更长的时间线上看，结构变过三次：

```text
一、所有东西都在总部     → 网络以总部为中心，合理
二、分支增多、应用上云   → SD-WAN，让分支能就近出网
三、用户也分散了        → 安全能力也要分散，变成就近的云服务
```

**每一次变化的驱动都是同一个问题：枢纽和实际流量走向对不上。**

落地时的几个现实约束：

- **延迟。** 就近节点的覆盖密度决定体验。节点少的话，「就近」可能还是几百公里外，不见得比回总部快。
- **可见性。** 流量不回总部了，原来部署在总部的审计和日志就看不到。这部分能力必须跟着挪到云侧，否则是在用可观测性换延迟。
- **合规。** 某些数据不能出境或不能离开特定区域，这会直接限制「就近」的范围——**有时候绕回总部不是技术选择，是法规要求**。

**最后一条也提醒了一件事**：这类架构演进的阻力通常不在技术，在合规和组织。技术上把安全能力挪到云端不难，难的是说服安全团队接受「检查点不在我们机房里」。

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
