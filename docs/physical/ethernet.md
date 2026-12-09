---
level: 基础
tags: [以太网, MAC, 交换机, VLAN, MTU]
summary: 以太网帧结构、MAC 地址与交换机转发，VLAN 如何隔离广播域，以及 MTU 不一致为什么会导致卡死。
---

# 以太网与交换机

> [!ABSTRACT] 一句话版本
> - 以太网帧以 MAC 地址寻址，同一链路内有效；跨网段要靠 IP 路由。
> - 交换机按 MAC 地址表转发，未知目的地址会泛洪。
> - VLAN 隔离广播域；MTU 不一致会导致大包被丢弃或要求分片。

## 一、以太网帧

```text
目的 MAC(6) | 源 MAC(6) | 类型(2) | 数据(46~1500) | FCS(4)
```

类型字段 `0x0800` 表示 IPv4，`0x86DD` 表示 IPv6，`0x0806` 表示 ARP。

最小帧长 64 字节是为了让冲突检测覆盖最远距离；不足 46 字节的载荷会被填充。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：交换机按 MAC 表转发，VLAN 决定广播域边界">
<text class="ts" x="380" y="24" text-anchor="middle">L2 用 MAC 寻址，L3 用 IP 寻址</text>
<rect class="b1" x="25" y="66" width="130" height="44" rx="9"/>
<rect class="b2" x="180" y="66" width="130" height="44" rx="9"/>
<rect class="b3" x="335" y="66" width="130" height="44" rx="9"/>
<rect class="b5" x="490" y="66" width="120" height="44" rx="9"/>
<rect class="b1" x="635" y="66" width="100" height="44" rx="9"/>
<line class="l" x1="155" y1="88" x2="180" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="310" y1="88" x2="335" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="465" y1="88" x2="490" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="610" y1="88" x2="635" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="90" y="79" text-anchor="middle" dominant-baseline="middle">主机 A</text>
<text class="ts" x="90" y="98" text-anchor="middle" dominant-baseline="middle">源 MAC</text>
<text class="ts" x="245" y="79" text-anchor="middle" dominant-baseline="middle">交换机</text>
<text class="ts" x="245" y="98" text-anchor="middle" dominant-baseline="middle">查 MAC 表</text>
<text class="ts" x="400" y="79" text-anchor="middle" dominant-baseline="middle">端口 3</text>
<text class="ts" x="400" y="98" text-anchor="middle" dominant-baseline="middle">命中转发</text>
<text class="ts" x="550" y="79" text-anchor="middle" dominant-baseline="middle">VLAN 10</text>
<text class="ts" x="550" y="98" text-anchor="middle" dominant-baseline="middle">隔离广播</text>
<text class="ts" x="685" y="79" text-anchor="middle" dominant-baseline="middle">主机 B</text>
<text class="ts" x="685" y="98" text-anchor="middle" dominant-baseline="middle">目的 MAC</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">未知目的泛洪 · VLAN 隔离广播 · MTU 决定最大载荷</text>
</svg>
<figcaption>图 1：交换机按 MAC 表转发，VLAN 决定广播域边界</figcaption>
</figure>

## 二、交换机转发

交换机自学习：收到帧时记录「源 MAC → 端口」；转发时查目的 MAC：

- 命中：从对应端口转发；
- 未命中：向除入口外的所有端口泛洪；
- 广播/组播：泛洪。

<figure class="fig">
<svg viewBox="0 0 760 220" class="dg" role="img" aria-label="图 2：交换机先泛洪再学习 MAC 地址，之后改为单播转发">
<text class="th" x="380" y="34" text-anchor="middle">交换机的 MAC 学习：先泛洪，后单播</text>
<rect class="b1" x="40" y="70" width="210" height="50" rx="9"/>
<text class="tb" x="145" y="86" text-anchor="middle" dominant-baseline="middle">① A 发给 B</text>
<text class="ts" x="145" y="106" text-anchor="middle" dominant-baseline="middle">表里没有 B</text>
<line class="l" x1="250" y1="95" x2="280" y2="95" marker-end="url(#arr)"/>
<rect class="b3" x="280" y="70" width="200" height="50" rx="9"/>
<text class="tb" x="380" y="86" text-anchor="middle" dominant-baseline="middle">泛洪到所有端口</text>
<text class="ts" x="380" y="106" text-anchor="middle" dominant-baseline="middle">同时学到 A 的位置</text>
<line class="la" x1="480" y1="95" x2="510" y2="95" marker-end="url(#arr-a)"/>
<rect class="b2" x="510" y="70" width="210" height="50" rx="9"/>
<text class="tb" x="615" y="86" text-anchor="middle" dominant-baseline="middle">③ B 回包</text>
<text class="ts" x="615" y="106" text-anchor="middle" dominant-baseline="middle">学到 B，之后单播</text>
<rect class="bg" x="40" y="140" width="680" height="66" rx="9"/>
<text class="ts" x="380" y="158" text-anchor="middle" dominant-baseline="middle">MAC 表是靠「收到的帧」学的，不是靠「发出的帧」</text>
<text class="ts" x="380" y="180" text-anchor="middle" dominant-baseline="middle">所以单向通信的设备可能一直学不到，表现为持续泛洪</text>
<text class="ts" x="380" y="200" text-anchor="middle" dominant-baseline="middle">表项有老化时间（常见 300 秒），长时间不通信会被清掉</text>
</svg>
<figcaption>图 2：泛洪不是故障，是还没学到——但持续泛洪就是了</figcaption>
</figure>

有一个细节值得记住：**MAC 表是靠「收到的帧」学的，不是靠「发出的帧」**。所以一个只接收不发送的设备（比如某些单向上报的工控设备），交换机永远学不到它的位置，发给它的帧会一直泛洪——表现是网段里莫名其妙的广播流量。

表项还有**老化时间**（常见 300 秒），长时间不通信会被清掉，下次通信要重新泛洪学习。

> [!NOTE] 交换机不是路由器
> 它不修改 MAC 地址，也不隔离广播域；跨网段需要路由。

## 三、VLAN 与 Trunk

VLAN 用标签把一台物理交换机划分成多个逻辑广播域。Trunk 链路用 802.1Q 标签携带 VLAN ID。

好处：隔离广播、提升安全、简化布线。代价：配置复杂度上升，跨 VLAN 仍需要路由。

## 四、MTU 与分片

以太网默认 MTU 1500 字节。路径上任意一段 MTU 更小，就会出现：

- IPv4：可由中间路由器分片（DF 位未设置时）；
- IPv4 DF / IPv6：发 ICMP Too Big，由源端重发更小包（PMTUD）。

隧道封装（VXLAN、IPSec）会减小可用 MTU，是「小包通、大包不通」的常见原因。

## 例子：MTU 探测

```bash
# IPv4: 1500 MTU 对应 ICMP payload 1472（20 IP + 8 ICMP）
ping -M do -s 1472 8.8.8.8

# 逐步减小 payload，找到可通过的最大值
ping -M do -s 1372 8.8.8.8

# Linux 查看接口 MTU
ip link show eth0
```

## 深化：MTU 问题怎么定位

- 用 `ping -s 1472 -M do <目标>` 测试 IPv4 是否可通过 1500 MTU（20 IP + 8 ICMP = 1500）。
- 若大包不通、小包通，先查隧道封装与 PMTUD 是否被防火墙拦截。
- 隧道环境可降低接口 MTU 或开启 MSS Clamping。

> [!TIP] MAC 表也会老化
> 交换机 MAC 表有老化时间；拓扑变化后短期泛洪是正常的。

## 进阶：生成树与环路

二层环路会导致广播风暴。STP/RSTP 通过阻塞冗余链路消除环路，故障时再启用备份路径。

工程要点：

- 接入层开启 STP 边缘端口，避免终端接入时等待收敛；
- 环路一旦形成，交换机会 CPU 飙升、MAC 表震荡；
- 云环境中很多二层转发被软件实现，环路危害同样存在。

## 常见坑

1. 以为交换机能隔离广播
2. 忽略 MTU 导致大包不通
3. 防火墙拦截 ICMP Too Big
4. VLAN 间未配置路由却期望互通
5. 混淆 MAC 与 IP 的作用范围

## 自测题

> [!QUESTION] 以太网帧头部有哪些关键字段？
> 目的 MAC、源 MAC、类型、载荷与 FCS；类型字段指明上层协议。

> [!QUESTION] 交换机如何处理未知目的 MAC？
> 向除入口外的所有端口泛洪；同时通过源 MAC 自学习更新 MAC 表。

> [!QUESTION] VLAN 的作用是什么？
> 隔离广播域、提升安全与管理灵活性；跨 VLAN 通信仍需路由。

> [!QUESTION] 为什么隧道环境容易出现大包不通？
> 封装增加了头部，路径有效 MTU 变小；若 PMTUD 被拦截，就会出现小包通大包不通。
