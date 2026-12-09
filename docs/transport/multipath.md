---
level: 深入
tags: [MPTCP, 多路径, 无线, 链路聚合, 调度]
summary: MPTCP 与多路径传输：同时使用 Wi-Fi 和蜂窝网络，子流调度、拥塞控制耦合与切换体验。
---

# MPTCP 与多路径传输

> [!ABSTRACT] 一句话版本
> - MPTCP 允许一条 TCP 连接使用多条子流，把带宽聚合与链路切换对应用透明。
> - 子流有独立拥塞控制，但必须耦合，否则会不公平地抢占带宽。
> - 调度器决定包走哪条子流：低延迟优先、聚合带宽或冗余重传。

## 一、为什么需要多路径

手机同时有 Wi-Fi 与 4G/5G，数据中心有多条等价路径。单路径 TCP 只能选一条，切换时连接断开。

MPTCP 让多条路径同时服务一条连接，切换时可平滑迁移。

<figure class="fig">
<svg viewBox="0 0 760 230" class="dg" role="img" aria-label="图 2：一条 MPTCP 连接由 Wi-Fi 与蜂窝两条子流同时承载">
<text class="th" x="380" y="34" text-anchor="middle">一条连接，多条子流</text>
<rect class="b1" x="40" y="80" width="140" height="50" rx="9"/>
<text class="tb" x="110" y="96" text-anchor="middle" dominant-baseline="middle">手机</text>
<text class="ts" x="110" y="116" text-anchor="middle" dominant-baseline="middle">应用看到 1 条连接</text>
<line class="l" x1="180" y1="95" x2="240" y2="75" marker-end="url(#arr)"/>
<line class="l" x1="180" y1="115" x2="240" y2="135" marker-end="url(#arr)"/>
<rect class="b2" x="240" y="56" width="180" height="38" rx="8"/>
<text class="ts" x="330" y="75" text-anchor="middle" dominant-baseline="middle">子流 1：Wi-Fi</text>
<rect class="b3" x="240" y="116" width="180" height="38" rx="8"/>
<text class="ts" x="330" y="135" text-anchor="middle" dominant-baseline="middle">子流 2：5G</text>
<line class="l" x1="420" y1="75" x2="480" y2="95" marker-end="url(#arr)"/>
<line class="l" x1="420" y1="135" x2="480" y2="115" marker-end="url(#arr)"/>
<rect class="b1" x="480" y="80" width="160" height="50" rx="9"/>
<text class="tb" x="560" y="96" text-anchor="middle" dominant-baseline="middle">服务器</text>
<text class="ts" x="560" y="116" text-anchor="middle" dominant-baseline="middle">同一条连接</text>
<rect class="bg" x="40" y="166" width="680" height="46" rx="9"/>
<text class="ts" x="380" y="184" text-anchor="middle" dominant-baseline="middle">Wi-Fi 断了，流量自动切到 5G，应用层的连接不断</text>
<text class="ts" x="380" y="204" text-anchor="middle" dominant-baseline="middle">代价：中间设备可能不认识 MPTCP 选项，直接剥掉或丢弃</text>
</svg>
<figcaption>图 2：切换网络时连接不断，代价是对中间设备的兼容性要求</figcaption>
</figure>

关键在于**应用完全无感**：它看到的还是一个普通的 socket，子流的建立、调度和失效都在内核里完成。这也是 MPTCP 和应用层多连接方案最大的区别——后者要应用自己管理多条连接和数据分配。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：MPTCP 把一条连接拆成多条子流，调度器决定包去哪条路">
<text class="ts" x="380" y="24" text-anchor="middle">多路径不是简单地开两条 TCP</text>
<rect class="b1" x="25" y="66" width="130" height="44" rx="9"/>
<rect class="b2" x="180" y="66" width="130" height="44" rx="9"/>
<rect class="b3" x="335" y="66" width="130" height="44" rx="9"/>
<rect class="b5" x="490" y="66" width="120" height="44" rx="9"/>
<rect class="b1" x="635" y="66" width="100" height="44" rx="9"/>
<line class="l" x1="155" y1="88" x2="180" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="155" y1="88" x2="335" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="310" y1="88" x2="490" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="465" y1="88" x2="635" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="90" y="79" text-anchor="middle" dominant-baseline="middle">应用连接</text>
<text class="ts" x="90" y="98" text-anchor="middle" dominant-baseline="middle">MPTCP</text>
<text class="ts" x="245" y="79" text-anchor="middle" dominant-baseline="middle">子流 1</text>
<text class="ts" x="245" y="98" text-anchor="middle" dominant-baseline="middle">Wi-Fi</text>
<text class="ts" x="400" y="79" text-anchor="middle" dominant-baseline="middle">子流 2</text>
<text class="ts" x="400" y="98" text-anchor="middle" dominant-baseline="middle">5G</text>
<text class="ts" x="550" y="79" text-anchor="middle" dominant-baseline="middle">调度器</text>
<text class="ts" x="550" y="98" text-anchor="middle" dominant-baseline="middle">RTT/带宽</text>
<text class="ts" x="685" y="79" text-anchor="middle" dominant-baseline="middle">服务端</text>
<text class="ts" x="685" y="98" text-anchor="middle" dominant-baseline="middle">重组数据</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">子流独立序号 · 耦合拥塞控制 · 调度策略</text>
</svg>
<figcaption>图 1：MPTCP 把一条连接拆成多条子流，调度器决定包去哪条路</figcaption>
</figure>

## 二、子流与调度

- 连接建立时协商 `MP_CAPABLE`；
- 后续子流用 `MP_JOIN` 加入；
- 数据按调度器分配到子流；
- 每条子流有独立序号与确认。

调度策略：minRTT（低延迟优先）、round-robin（聚合带宽）、redundant（关键数据多发）。

## 三、拥塞控制耦合

若每条子流各自独立按 TCP Cubic 增长，多子流会比单流更激进，抢占更多带宽。

耦合拥塞控制（如 LIA、OLIA、Balia）保证总吞吐不超过同等条件下单流 TCP 的公平份额。

## 四、部署限制

- 需要内核与应用支持；
- 中间设备可能误判 TCP 选项；
- NAT/防火墙对多子流支持不一；
- 服务器侧要能处理多地址。

## 例子：Linux 开启 MPTCP

```bash
sysctl net.mptcp.enabled=1
ip mptcp limits set subflows 2 add_addr_accepted 2
ip mptcp endpoint add 192.168.1.20 dev wlan0 signal
ip mptcp endpoint add 10.0.0.5 dev cellular0 subflow
ss -M
```

## 深化：切换体验是关键价值

- Wi-Fi 断开后，流量可继续走蜂窝子流，应用层不感知。
- 切换瞬间仍可能有丢包与延迟抖动，关键业务要做冗余。
- 移动端省电策略可能限制多子流同时使用。

> [!TIP] 公平性不能忘
> 不耦合的拥塞控制会让多路径用户占便宜，损害单路径用户。

## 进阶：与链路聚合的区别

链路聚合（LACP）在二层把多条物理链路绑成一条逻辑链路，哈希通常按流进行，单条流不会跨链路拆分。

MPTCP 在传输层拆分**同一条流**，能更细粒度利用多路径，但也更复杂。两者可共存：数据中心内部用 LACP，终端多网卡场景用 MPTCP。

## 常见坑

1. 把多子流当多条独立 TCP 调优
2. 忽略拥塞控制耦合
3. 所有包都走最低 RTT 子流导致其他链路闲置
4. 中间设备不支持 MPTCP 却不回退
5. 忽略移动端电量消耗

## 自测题

> [!QUESTION] MPTCP 的核心价值是什么？
> 把一条连接拆成多条子流，实现带宽聚合与网络切换时的连接保持。

> [!QUESTION] 为什么要做耦合拥塞控制？
> 避免多条子流各自激进增长，占用超过公平份额的带宽。

> [!QUESTION] 常见子流调度策略有哪些？
> minRTT（低延迟优先）、round-robin（带宽聚合）与 redundant（冗余重传）。

> [!QUESTION] MPTCP 部署的主要限制是什么？
> 需要内核与应用支持，中间设备与 NAT 可能不兼容，移动端还有电量限制。
