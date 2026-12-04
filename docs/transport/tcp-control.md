---
level: 进阶
tags: [TCP重传, 流量控制, 拥塞控制, 滑动窗口, BBR]
summary: TCP 可靠传输机制：序号与确认、滑动窗口、快速重传、慢启动与拥塞避免，以及 Cubic/BBR 的差异。
---

# TCP 可靠传输、流量控制与拥塞控制

> [!ABSTRACT] 一句话版本
> - 可靠传输靠序号、ACK、重传与校验；流量控制保护接收方，拥塞控制保护网络。
> - 滑动窗口决定在途未确认数据量；接收窗口来自对端，拥塞窗口由本端根据网络状况调整。
> - 发送窗口 = min(接收窗口, 拥塞窗口)。

## 一、序号与确认

每个字节都有序号；ACK 表示「期望收到的下一个字节」。丢包靠重传恢复，乱序靠序号重组。

SACK 选项允许接收方告知已收到的非连续块，避免重传整段窗口。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：发送窗口由接收能力与网络容量共同决定">
<text class="ts" x="380" y="24" text-anchor="middle">流量控制管两端，拥塞控制管中间</text>
<rect class="b1" x="25" y="68" width="135" height="46" rx="9"/>
<rect class="b2" x="185" y="68" width="135" height="46" rx="9"/>
<rect class="b3" x="345" y="68" width="135" height="46" rx="9"/>
<rect class="b5" x="505" y="68" width="100" height="46" rx="9"/>
<rect class="b1" x="630" y="68" width="105" height="46" rx="9"/>
<line class="l" x1="160" y1="91" x2="185" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="320" y1="91" x2="345" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="480" y1="91" x2="505" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="605" y1="91" x2="630" y2="91" marker-end="url(#arr)"/>
<text class="ts" x="92" y="82" text-anchor="middle" dominant-baseline="middle">序号/ACK</text>
<text class="ts" x="92" y="101" text-anchor="middle" dominant-baseline="middle">可靠交付</text>
<text class="ts" x="252" y="82" text-anchor="middle" dominant-baseline="middle">rwnd</text>
<text class="ts" x="252" y="101" text-anchor="middle" dominant-baseline="middle">接收方缓冲</text>
<text class="ts" x="412" y="82" text-anchor="middle" dominant-baseline="middle">cwnd</text>
<text class="ts" x="412" y="101" text-anchor="middle" dominant-baseline="middle">网络容量</text>
<text class="ts" x="555" y="82" text-anchor="middle" dominant-baseline="middle">发送窗口</text>
<text class="ts" x="555" y="101" text-anchor="middle" dominant-baseline="middle">取较小值</text>
<text class="ts" x="682" y="82" text-anchor="middle" dominant-baseline="middle">数据在途</text>
<text class="ts" x="682" y="101" text-anchor="middle" dominant-baseline="middle">滑动前进</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">swnd = min(rwnd, cwnd) · SACK 减少无效重传</text>
</svg>
<figcaption>图 1：发送窗口由接收能力与网络容量共同决定</figcaption>
</figure>

## 二、滑动窗口

```text
发送窗口 = min(rwnd, cwnd)
```

- **rwnd**：接收方通告的剩余缓冲；
- **cwnd**：发送方根据丢包/RTT 估计的网络容量。

窗口为 0 时发送方停止，靠零窗口探测恢复。

## 三、拥塞控制阶段

- **慢启动**：cwnd 按 RTT 翻倍；
- **拥塞避免**：线性增长；
- **快速重传**：收到 3 个重复 ACK 就重传；
- **快速恢复**：跳过慢启动，从阈值附近继续。

Cubic 以丢包为主要信号；BBR 以带宽与 RTT 建模，能更好地利用高 BDP 链路。

## 四、队头阻塞

TCP 保证字节流有序：一个包丢失会让后续已到达的数据无法交给应用，直到空缺补齐。

> [!NOTE] HTTP/2 的队头阻塞
> 多个流复用一条 TCP 连接时，一个流的丢包会阻塞其他流，这正是 HTTP/3 改用 QUIC 的动机之一。

## 例子：算一次发送窗口

```text
接收方通告 rwnd = 64 KB
本端 cwnd = 32 KB
MSS = 1460 B

发送窗口 = 32 KB → 最多约 22 个 MSS 在途未确认
若 ACK 正常返回，窗口向右滑动，可继续发送
```

## 深化：重传不是越多越好

- 超时重传会触发慢启动，引起吞吐骤降。
- 虚假重传（乱序导致）会浪费带宽；SACK 与时间戳能改善判断。
- 监控重传率比看带宽利用率更能反映链路质量。

> [!TIP] BBR 不是万能药
> 在高丢包或浅缓冲链路表现好；在数据中心短 RTT 场景要与 Cubic 实测对比。

## 进阶：RTT 采样与重传超时

RTO 基于平滑 RTT 与抖动计算（Jacobson 算法），不能简单设成固定值。

- RTT 采样受延迟 ACK 影响，时间戳选项能改善；
- 重传报文的 RTT 样本不能与原始数据混算（Karn 算法）；
- RTO 太小会造成虚假重传，太大则丢包恢复慢。

BBR 的变化在于：它主动测量带宽与最小 RTT，用模型而不是丢包来驱动发送速率。

## 常见坑

1. 把 rwnd 与 cwnd 混为一谈
2. 认为丢包一定意味着拥塞
3. 忽略 SACK 的作用
4. 窗口为 0 时不处理零窗口探测
5. 只看平均 RTT 不看重传率

## 自测题

> [!QUESTION] 发送窗口由什么决定？
> min(接收窗口 rwnd, 拥塞窗口 cwnd)；前者来自对端，后者由本端估计网络状况。

> [!QUESTION] 流量控制与拥塞控制的区别是什么？
> 流量控制保护接收方缓冲不被淹没；拥塞控制避免把网络塞满。

> [!QUESTION] 快速重传的触发条件是什么？
> 通常收到 3 个重复 ACK，就认为对应报文丢失并重传，而不必等重传超时。

> [!QUESTION] TCP 队头阻塞指什么？
> 字节流必须按序交付，一个丢失包会阻塞后续已到达数据；HTTP/2 多流共用连接时也会受影响。
