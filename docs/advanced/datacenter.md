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

<figure class="fig">
<svg viewBox="0 0 760 230" class="dg" role="img" aria-label="图 2：Spine-Leaf 架构，每台 Leaf 连接所有 Spine">
<text class="th" x="380" y="34" text-anchor="middle">Spine-Leaf：任意两台 Leaf 之间跳数相同</text>
<rect class="b3" x="220" y="60" width="140" height="38" rx="8"/>
<text class="ts" x="290" y="79" text-anchor="middle" dominant-baseline="middle">Spine 1</text>
<rect class="b3" x="420" y="60" width="140" height="38" rx="8"/>
<text class="ts" x="490" y="79" text-anchor="middle" dominant-baseline="middle">Spine 2</text>
<line class="l" x1="165" y1="150" x2="290" y2="98"/>
<line class="l" x1="165" y1="150" x2="490" y2="98"/>
<line class="l" x1="380" y1="150" x2="290" y2="98"/>
<line class="l" x1="380" y1="150" x2="490" y2="98"/>
<line class="l" x1="595" y1="150" x2="290" y2="98"/>
<line class="l" x1="595" y1="150" x2="490" y2="98"/>
<rect class="b2" x="100" y="150" width="130" height="38" rx="8"/>
<text class="ts" x="165" y="169" text-anchor="middle" dominant-baseline="middle">Leaf 1</text>
<rect class="b2" x="315" y="150" width="130" height="38" rx="8"/>
<text class="ts" x="380" y="169" text-anchor="middle" dominant-baseline="middle">Leaf 2</text>
<rect class="b2" x="530" y="150" width="130" height="38" rx="8"/>
<text class="ts" x="595" y="169" text-anchor="middle" dominant-baseline="middle">Leaf 3</text>
<rect class="bg" x="40" y="196" width="680" height="30" rx="9"/>
<text class="ts" x="380" y="211" text-anchor="middle" dominant-baseline="middle">任意 Leaf 到 Leaf 都是 2 跳，配合 ECMP 所有链路同时在用</text>
</svg>
<figcaption>图 2：没有"核心—汇聚—接入"的层级，东西向流量跳数恒定</figcaption>
</figure>

和传统「核心—汇聚—接入」三层架构的关键差别是**跳数恒定**：任意两台 Leaf 之间永远是 2 跳，所以东西向流量的延迟可预期。配合 ECMP，所有上行链路**同时在用**，不像 STP 那样把一半链路阻塞掉。

扩容方式也变了：加 Spine 就能等比例提升跨 Leaf 带宽，加 Leaf 就能接入更多服务器，两个维度互相独立。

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

VXLAN 在原始以太帧外面再套一层，开销是固定的 50 字节：

```text
外层以太头      14
外层 IP 头      20
外层 UDP 头      8
VXLAN 头         8
                --
合计            50
```

所以物理 MTU 1500 时，虚拟机里能用的 MTU 只剩 1450：

```text
物理 MTU               1500
减 VXLAN 封装           -50
虚拟机 MTU             1450
再减 IP 20 + TCP 20     -40
应用可用 MSS           1410
```

**很多云环境的虚拟机默认 MTU 是 1450 而不是 1500，原因就在这里。**

有效载荷比例随包大小变化很剧烈：

| 内层包大小 | 加封装后 | 开销占比 |
| --- | --- | --- |
| 1450 字节（大包） | 1500 | **3.3%** |
| 512 字节 | 562 | 8.9% |
| **64 字节（小包）** | 114 | **44%** |

**小包场景下封装开销接近一半**——这就是 overlay 网络在「大量小包」的负载（高频 RPC、游戏服务器、监控上报）上表现明显变差的原因。

**两个解决方向：**

```bash
# 一、底层网络用巨帧，让内层能跑满 1500
ip link set eth0 mtu 9000       # 物理网卡
# 虚拟机里就可以用标准 1500，封装后 1550，底层撑得住

# 二、确认网卡卸载开着，让硬件做封装解封装
ethtool -k eth0 | grep -E 'tx-udp_tnl|rx-udp_tnl'
# tx-udp_tnl-segmentation: on      ← 要是 off，CPU 开销高很多
```

**第二条经常被忽略。** 卸载没开的话，每个包的封装都由 CPU 做，10G 以上的流量会吃掉好几个核——**而症状只是「软中断 CPU 莫名其妙很高」，很难联想到 overlay 封装。**

## 深化：故障域不同

- Underlay 故障影响所有租户，排查优先级最高。
- Overlay 故障通常只影响单个 VNI，先查 VTEP 与映射表。
- 封装丢失时内外层都要看，不能只看租户 IP。

> [!TIP] MTU 是基础项
> 上线前把 Underlay、Overlay 与虚机接口 MTU 一起规划，避免大包在隧道里被丢。

## 进阶：ECMP 与哈希极化

多路径的流量分布，可能因为哈希函数的选择而完全失衡：

<figure class="fig">
<svg viewBox="0 0 760 282" class="dg" role="img" aria-label="图 3：多级 ECMP 使用相同哈希函数导致流量集中">
<text class="th" x="380" y="28" text-anchor="middle">两级都用同一个哈希，第二级就失效了</text>
<rect class="b1" x="30" y="70" width="120" height="40" rx="8"/>
<text class="ts" x="90" y="90" text-anchor="middle" dominant-baseline="middle">入口</text>
<line class="l" x1="150" y1="84" x2="188" y2="70" marker-end="url(#arr)"/>
<line class="l" x1="150" y1="96" x2="188" y2="124" marker-end="url(#arr)"/>
<rect class="b2" x="190" y="50" width="130" height="38" rx="8"/>
<text class="ts" x="255" y="69" text-anchor="middle" dominant-baseline="middle">一级 A</text>
<rect class="b2" x="190" y="106" width="130" height="38" rx="8"/>
<text class="ts" x="255" y="125" text-anchor="middle" dominant-baseline="middle">一级 B</text>
<line class="l" x1="320" y1="69" x2="388" y2="69" marker-end="url(#arr)"/>
<line class="l" x1="320" y1="125" x2="388" y2="125" marker-end="url(#arr)"/>
<rect class="b4" x="390" y="50" width="130" height="38" rx="8"/>
<text class="ts" x="455" y="69" text-anchor="middle" dominant-baseline="middle">二级 C 全满</text>
<rect class="bg" x="390" y="106" width="130" height="38" rx="8"/>
<text class="ts" x="455" y="125" text-anchor="middle" dominant-baseline="middle">二级 D 全空</text>
<text class="ta" x="620" y="69" text-anchor="middle">同一批流再算一次</text>
<text class="ts" x="620" y="93" text-anchor="middle">哈希结果和上一级一样</text>
<text class="ts" x="620" y="125" text-anchor="middle">于是全挤到同一条</text>
<text class="ta" x="380" y="186" text-anchor="middle">每一级单独看都是均匀的，叠在一起就极化了</text>
<rect class="bg" x="40" y="200" width="680" height="76" rx="9"/>
<text class="th" x="380" y="220" text-anchor="middle">两个解法</text>
<text class="ts" x="380" y="244" text-anchor="middle">每一级用不同的哈希种子，让同一批流在下一级重新打散</text>
<text class="ts" x="380" y="266" text-anchor="middle">或者扩大哈希输入，比如把隧道外层源端口也算进去</text>
</svg>
<figcaption>图 3：这是个纯粹的数学问题，排查时很容易误判成链路故障</figcaption>
</figure>

**ECMP 的第二个问题是大象流。** 哈希按流做，一条流无论多大都只走一条路径：

```text
10 条流，其中 1 条占了 80% 的流量
ECMP 分到 4 条链路 → 那条大流独占一条并把它打满
                     另外 3 条基本空闲
整体带宽利用率约 30%，但已经有一条在丢包
```

症状是「总带宽没跑满，却在丢包」——**和哈希极化的症状很像，但原因完全不同**。区分办法是看流量分布：极化是所有流挤在一条，大象流是一条流占满一条。

几种改进：

| 做法 | 粒度 | 代价 |
| --- | --- | --- |
| 标准 ECMP | 按流 | 有大象流问题 |
| 动态负载均衡 | 按流，但会重新分配 | 要交换机支持，可能乱序 |
| **flowlet 交换** | **按流内的突发间隙** | **乱序风险很小** |
| 逐包轮询 | 按包 | 乱序严重，TCP 性能反而下降 |

**flowlet 是其中最巧妙的。** TCP 发送天然一阵一阵，两阵之间有间隙；如果间隙大于两条路径的延迟差，就可以在间隙处切换而不造成乱序。**它拿到了接近逐包的均衡度，又几乎没有乱序代价**——前提是路径间延迟差足够小，这在数据中心内部成立，在广域网上就不成立了。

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
