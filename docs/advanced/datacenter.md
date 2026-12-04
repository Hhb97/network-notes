---
level: 进阶
tags: [数据中心, Overlay, VXLAN, Clos, RDMA]
summary: 数据中心网络：Clos 架构、VLAN 的规模瓶颈、VXLAN Overlay 与 Underlay 的分工，以及 RDMA 对网络的新要求。
---

# 数据中心网络与 Overlay

> [!ABSTRACT] 一句话版本
> - 数据中心网络要解决的是横向流量与多租户隔离，不是简单的「能连通」。
> - Underlay 负责物理可达与快速收敛，Overlay 负责租户隔离与灵活编排。
> - VXLAN 用 UDP 封装二层帧，代价是头部开销与 MTU 下降。

## 一、为什么 VLAN 不够

- VLAN 数量上限约 4096，多租户场景不够用；
- VLAN 依赖 STP 阻塞链路，链路利用率低；
- 虚拟机迁移受二层域边界限制。

这些问题推动了 Overlay 方案。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：Overlay 负责租户隔离，Underlay 负责物理多路径转发">
<text class="ts" x="380" y="24" text-anchor="middle">Underlay 求稳，Overlay 求灵活</text>
<rect class="b1" x="25" y="66" width="130" height="44" rx="9"/>
<rect class="b2" x="180" y="66" width="130" height="44" rx="9"/>
<rect class="b3" x="335" y="66" width="130" height="44" rx="9"/>
<rect class="b5" x="490" y="66" width="120" height="44" rx="9"/>
<rect class="b1" x="635" y="66" width="100" height="44" rx="9"/>
<line class="l" x1="155" y1="88" x2="180" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="310" y1="88" x2="335" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="465" y1="88" x2="490" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="610" y1="88" x2="635" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="90" y="79" text-anchor="middle" dominant-baseline="middle">租户 A</text>
<text class="ts" x="90" y="98" text-anchor="middle" dominant-baseline="middle">VNI 100</text>
<text class="ts" x="245" y="79" text-anchor="middle" dominant-baseline="middle">VTEP</text>
<text class="ts" x="245" y="98" text-anchor="middle" dominant-baseline="middle">封装 VXLAN</text>
<text class="ts" x="400" y="79" text-anchor="middle" dominant-baseline="middle">Underlay</text>
<text class="ts" x="400" y="98" text-anchor="middle" dominant-baseline="middle">Spine-Leaf</text>
<text class="ts" x="550" y="79" text-anchor="middle" dominant-baseline="middle">ECMP</text>
<text class="ts" x="550" y="98" text-anchor="middle" dominant-baseline="middle">多路径转发</text>
<text class="ts" x="685" y="79" text-anchor="middle" dominant-baseline="middle">VTEP</text>
<text class="ts" x="685" y="98" text-anchor="middle" dominant-baseline="middle">解封装</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">VNI 24 位 · UDP 4789 · MTU 要预留封装开销</text>
</svg>
<figcaption>图 1：Overlay 负责租户隔离，Underlay 负责物理多路径转发</figcaption>
</figure>

## 二、Clos 与 Underlay

现代数据中心常用 Spine-Leaf（Clos）架构：每台 Leaf 连接所有 Spine，任意两台 Leaf 之间跳数一致。

配合 ECMP 与路由协议（如 BGP），链路利用率高、故障收敛快。

Underlay 只关心 IP 可达，不承载租户 MAC 与 VLAN。

## 三、VXLAN 封装

```text
外层以太网 | 外层 IP | UDP(4789) | VXLAN 头(VNI) | 内层以太网帧
```

VNI 24 位，支持约 1600 万个逻辑网络。VTEP 负责封装与解封装。

> [!CAUTION] MTU 要算进去
> VXLAN 增加约 50 字节开销，Underlay MTU 通常要设为 1600 或 9000（jumbo frame）。

## 四、RDMA 的新要求

RDMA（RoCEv2）把网络协议栈卸载到网卡，实现低延迟与低 CPU 占用。

它要求网络近乎无损：需要 PFC（优先级流控）、ECN 与精细的队列调度。配置不当会造成死锁或拥塞扩散。

## 例子：封装开销估算

```text
内层以太网帧 1514 B
+ VXLAN 头 8 B
+ 外层 UDP 8 B
+ 外层 IP 20 B
+ 外层以太网 14 B
= 1564 B（不含 FCS）

Underlay MTU 至少 1600，推荐 9000（jumbo）
```

## 深化：故障域不同

- Underlay 故障影响所有租户，排查优先级最高。
- Overlay 故障通常只影响单个 VNI，先查 VTEP 与映射表。
- 封装丢失时内外层都要看，不能只看租户 IP。

> [!TIP] MTU 是基础项
> 上线前把 Underlay、Overlay 与虚机接口 MTU 一起规划，避免大包在隧道里被丢。

## 进阶：ECMP 与哈希极化

ECMP 按五元组哈希选择路径。若流量特征单一（例如大量相同 IP 对、不同端口被 NAT 抹平），可能全部落到同一条链路，形成哈希极化。

对策：

- 使用更丰富的哈希字段（内层五元组、VNI）；
- 启用弹性哈希（flowlet switching）拆分大象流；
- 监控每条 Spine 链路利用率，而不只看聚合带宽。

## 常见坑

1. Underlay MTU 仍用 1500
2. 把 VNI 当 VLAN ID 配
3. 认为 VXLAN 加密
4. RDMA 网络不配流控
5. Overlay 故障却先查应用代码

## 自测题

> [!QUESTION] 为什么数据中心需要 Overlay？
> VLAN 数量有限、STP 链路利用率低、虚机迁移受限；Overlay 用封装实现大规模多租户隔离。

> [!QUESTION] VXLAN 的 VNI 有多少位？
> 24 位，支持约 1600 万个逻辑网络。

> [!QUESTION] VXLAN 对 MTU 有什么影响？
> 封装增加约 50 字节开销，Underlay 需设置更大 MTU 或 jumbo frame。

> [!QUESTION] RDMA/RoCEv2 对网络有什么特殊要求？
> 需要近乎无损的网络，通常依赖 PFC、ECN 与精细队列调度。
