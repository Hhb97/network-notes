---
level: 进阶
tags: [BDP, 缓冲膨胀, 带宽时延积, 队列, 延迟]
summary: 带宽时延积与缓冲膨胀：为什么大缓冲会带来高延迟，如何估算合理窗口与队列长度。
---

# 带宽时延积与缓冲膨胀

> [!ABSTRACT] 一句话版本
> - BDP = 带宽 × RTT，表示「在等 ACK 之前需要填满管道的数据量」。
> - 发送窗口小于 BDP 时吞吐上不去；缓冲过大则形成 bufferbloat，延迟飙升。
> - 解决办法是合理缓冲 + AQM（如 CoDel/fq_codel）+ BBR 等拥塞控制。

## 一、算一个 BDP

```text
带宽 100 Mbps = 12.5 MB/s
RTT 50 ms = 0.05 s
BDP = 12.5 MB/s × 0.05 s ≈ 0.625 MB
```

发送窗口至少要能达到 0.625 MB 才能填满管道。这也是高带宽长距离链路需要窗口扩大因子的原因。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：BDP 决定窗口需求，缓冲大小决定延迟上限">
<text class="ts" x="380" y="24" text-anchor="middle">管道要填满，但队列不能排满</text>
<rect class="b1" x="25" y="68" width="130" height="46" rx="9"/>
<rect class="b2" x="185" y="68" width="130" height="46" rx="9"/>
<rect class="b3" x="345" y="68" width="130" height="46" rx="9"/>
<rect class="b5" x="505" y="68" width="100" height="46" rx="9"/>
<rect class="b1" x="630" y="68" width="105" height="46" rx="9"/>
<line class="l" x1="155" y1="91" x2="185" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="320" y1="91" x2="345" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="480" y1="91" x2="505" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="605" y1="91" x2="630" y2="91" marker-end="url(#arr)"/>
<text class="ts" x="90" y="82" text-anchor="middle" dominant-baseline="middle">链路带宽</text>
<text class="ts" x="90" y="101" text-anchor="middle" dominant-baseline="middle">100 Mbps</text>
<text class="ts" x="250" y="82" text-anchor="middle" dominant-baseline="middle">RTT</text>
<text class="ts" x="250" y="101" text-anchor="middle" dominant-baseline="middle">50 ms</text>
<text class="ts" x="410" y="82" text-anchor="middle" dominant-baseline="middle">BDP</text>
<text class="ts" x="410" y="101" text-anchor="middle" dominant-baseline="middle">625 KB</text>
<text class="ts" x="555" y="82" text-anchor="middle" dominant-baseline="middle">窗口偏小</text>
<text class="ts" x="555" y="101" text-anchor="middle" dominant-baseline="middle">吞吐受限</text>
<text class="ts" x="682" y="82" text-anchor="middle" dominant-baseline="middle">缓冲过大</text>
<text class="ts" x="682" y="101" text-anchor="middle" dominant-baseline="middle">延迟上升</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">BDP=带宽×RTT · AQM 控队列 · BBR 建模发送</text>
</svg>
<figcaption>图 1：BDP 决定窗口需求，缓冲大小决定延迟上限</figcaption>
</figure>

## 二、bufferbloat

路由器缓冲为了吸收突发而做大，但在**持续**拥塞时队列长期不空，包在队列里一等就是几百毫秒。

<figure class="fig">
<svg viewBox="0 0 760 240" class="dg" role="img" aria-label="图 2：满速下载时 ping 从 20 毫秒涨到 500 毫秒，带宽正常但延迟崩溃">
<text class="th" x="380" y="34" text-anchor="middle">bufferbloat：带宽没问题，延迟塌了</text>
<text class="ts" x="40" y="77" dominant-baseline="middle">空闲时</text>
<rect class="b2" x="150" y="60" width="200" height="34" rx="8"/>
<text class="tm" x="250" y="77" text-anchor="middle" dominant-baseline="middle">ping 20 ms</text>
<text class="ts" x="370" y="77" dominant-baseline="middle">正常</text>
<text class="ts" x="40" y="137" dominant-baseline="middle">满速下载时</text>
<rect class="b4" x="150" y="120" width="440" height="34" rx="8"/>
<text class="tm" x="370" y="137" text-anchor="middle" dominant-baseline="middle">ping 500 ms</text>
<text class="ta" x="610" y="137" dominant-baseline="middle">涨了 25 倍</text>
<text class="ts" x="380" y="180" text-anchor="middle">带宽跑满了，但包在路由器队列里排了 480 ms</text>
<rect class="bg" x="40" y="196" width="680" height="32" rx="9"/>
<text class="ts" x="380" y="212" text-anchor="middle" dominant-baseline="middle">用 AQM（fq_codel / CAKE），或把发送速率限到略低于链路带宽</text>
</svg>
<figcaption>图 2：队列很深不是好事——它把丢包换成了延迟</figcaption>
</figure>

**带宽测出来很好看，体验却很差**——这正是 bufferbloat 的典型特征。深队列把本该发生的丢包变成了延迟，而 TCP 靠丢包判断拥塞，于是发送方迟迟不降速，队列越积越长。

判断方法很简单：**一边满速下载，一边 ping 网关**。延迟涨到基线的数倍就基本可以确认。

## 三、缓解手段

- **AQM**：主动丢标记，让发送方尽早降速（CoDel / fq_codel）；
- **CAKE**：结合排队与调度，家用路由器效果好；
- **BBR**：基于带宽与 RTT 建模，不把队列填满作为探测手段；
- **限速整形**：把发送速率限制在略低于链路带宽。

## 四、判断方法

在持续下载时测 ping：若延迟涨幅超过基线的数倍，基本可判定 bufferbloat。

> [!NOTE] 不是所有高延迟都是缓冲问题
> 无线链路重传、路由绕行与服务处理慢也会抬高延迟，先抓包定位。

## 例子：验证 bufferbloat

```bash
# 终端 1：打满上行/下行
iperf3 -c server -t 30

# 终端 2：同时看延迟
ping -c 30 8.8.8.8
```

若空闲 RTT 20 ms，负载期间升到 300 ms 以上，说明队列管理需要优化。

## 深化：数据中心里的 BDP

- 短 RTT（<1 ms）下 BDP 很小，瓶颈更可能是 CPU 与系统调用。
- 跨地域（RTT 30～200 ms）时 BDP 很大，窗口与丢包恢复成为关键。
- 同一条链路在不同 RTT 下需要不同调参。

> [!TIP] 调大缓冲不是万能的
> 缓冲只能吸收短突发，持续过载最终仍要降速。

## 进阶：队列管理与公平性

单一 FIFO 队列会让大流挤占小流。fq_codel 等方案先按流分类，再对每流用 CoDel 控制延迟：

- 短流（DNS、ACK）不会被长流拖住；
- 延迟超阈值时主动丢包，促使发送方降速；
- 对交互式业务体验提升明显。

这也是现代路由器默认启用 SQM/fq_codel 的原因。

## 常见坑

1. 把带宽当成唯一指标
2. 持续下载时不测 ping 延迟
3. 盲目调大路由器缓冲
4. 窗口小于 BDP 却怪服务器慢
5. 用公网 BDP 推算数据中心链路

## 自测题

> [!QUESTION] BDP 如何计算？
> 带宽 × RTT；100 Mbps、50 ms RTT 的 BDP 约 625 KB。

> [!QUESTION] bufferbloat 的表现是什么？
> 持续下载时延迟大幅上升，带宽看起来很高但交互卡顿。

> [!QUESTION] 缓解 bufferbloat 的手段有哪些？
> AQM（CoDel/fq_codel）、CAKE、BBR 拥塞控制与适当限速整形。

> [!QUESTION] 为什么数据中心短 RTT 场景 BDP 很小？
> RTT 极低时带宽×RTT 很小，瓶颈通常在 CPU 与系统调用而不是窗口。
