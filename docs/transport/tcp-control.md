---
level: 进阶
tags: [TCP 重传, 流量控制, 拥塞控制, 滑动窗口, BBR]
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

## 三、拥塞控制的四个阶段

- **慢启动**：每收到一个 ACK，cwnd 加 1 个 MSS，效果是每个 RTT 翻一倍；
- **拥塞避免**：到达 ssthresh 后改为每个 RTT 只加 1 个 MSS，线性增长；
- **快速重传**：收到 3 个重复 ACK 就立刻重传，不等 RTO；
- **快速恢复**：ssthresh 和 cwnd 都减半，从这里继续线性增长，不回到 1。

<figure class="fig">
<svg viewBox="0 0 760 300" class="dg" role="img" aria-label="图 2：拥塞窗口随时间的变化，慢启动、拥塞避免、快速恢复与超时重置">
<text class="ts" x="40" y="48">cwnd</text>
<line class="l" x1="70" y1="230" x2="720" y2="230"/>
<line class="l" x1="70" y1="230" x2="70" y2="50"/>
<line class="ld" x1="70" y1="120" x2="720" y2="120"/>
<text class="ts" x="76" y="112">ssthresh</text>
<line class="la" x1="70" y1="230" x2="130" y2="200"/>
<line class="la" x1="130" y1="200" x2="170" y2="150"/>
<line class="la" x1="170" y1="150" x2="200" y2="120"/>
<line class="la" x1="200" y1="120" x2="360" y2="80"/>
<line class="la" x1="360" y1="80" x2="360" y2="155"/>
<line class="la" x1="360" y1="155" x2="560" y2="105"/>
<line class="la" x1="560" y1="105" x2="560" y2="228"/>
<line class="la" x1="560" y1="228" x2="620" y2="200"/>
<line class="la" x1="620" y1="200" x2="700" y2="140"/>
<text class="ta" x="400" y="66" text-anchor="middle">3 个重复 ACK → cwnd 减半</text>
<text class="ta" x="610" y="92" text-anchor="middle">超时 → cwnd 回到 1</text>
<text class="ts" x="135" y="248" text-anchor="middle">慢启动</text>
<text class="ts" x="280" y="248" text-anchor="middle">拥塞避免</text>
<text class="ts" x="460" y="248" text-anchor="middle">快速恢复</text>
<text class="ts" x="650" y="248" text-anchor="middle">重新慢启动</text>
<text class="ts" x="700" y="248">时间</text>
<rect class="bg" x="40" y="262" width="680" height="30" rx="9"/>
<text class="ts" x="380" y="277" text-anchor="middle" dominant-baseline="middle">丢包是信号不是目的——Cubic 看丢包，BBR 看带宽与最小 RTT</text>
</svg>
<figcaption>图 2：超时比三个重复 ACK 严重得多——前者把窗口打回 1，后者只是减半</figcaption>
</figure>

**两种丢包信号的严重程度差了一个数量级**：三个重复 ACK 说明后续的包还在到达，网络只是有点挤，所以窗口减半；而超时意味着连 ACK 都没了，网络可能已经断了，所以 cwnd 直接打回 1 重新慢启动。一次超时的吞吐代价远大于一次快速重传——这也是为什么 SACK 和时间戳选项值得开：它们能让发送方更准确地判断"到底丢了哪个包"，避免把乱序误判成丢包。

Cubic 以**丢包**为主要信号，在深缓冲链路上会把缓冲填满才退避（bufferbloat）；BBR 则主动测量**带宽与最小 RTT**，不等丢包就控制发送速率。

## 四、队头阻塞

TCP 保证字节流**有序**交付：一个包丢失，后续已经到达的数据只能留在内核缓冲里，不能交给应用，直到空缺被重传补齐。

```text
收到：  [1][2][ ][4][5][6]       ← 3 号丢了
交给应用：[1][2]                   ← 4/5/6 已在内核，但必须等
重传补齐：[1][2][3][4][5][6]       ← 这时才一起交付
```

代价是**一次丢包的延迟惩罚是一个 RTT**（快速重传）或一个 RTO（超时），而且这段时间内后面所有数据都在等。

> [!NOTE] HTTP/2 的队头阻塞在更高一层
> HTTP/2 在应用层把多个流复用到一条 TCP 连接上，解决了 HTTP/1.1 的请求级队头阻塞。但 TCP 这一层的阻塞依然存在——某个流的一个包丢了，**其他流的数据也会被卡住**，因为它们在同一个字节流里。这正是 HTTP/3 改用 QUIC（基于 UDP、每个流独立重传）的核心动机。

## 例子：算一次发送窗口

带宽时延积（BDP）决定了「要多大的窗口才能把管道填满」：

```text
BDP = 带宽 × RTT
```

一条 100 Mbps、RTT 100 ms 的跨地域链路：

```text
BDP = 100e6 bit/s × 0.1 s = 10e6 bit = 1.25 MB
```

**如果窗口只有默认的 64 KB：**

```text
每个 RTT 最多发 64 KB
吞吐 = 64 KB / 0.1 s = 640 KB/s = 5.1 Mbps
只有链路带宽的 5%
```

**窗口不够，再宽的管子也用不上。** 这就是「专线 100 Mbps，实测只有 5 Mbps」的最常见原因——不是线路问题，是窗口太小。

64 KB 这个数来自 TCP 头里窗口字段只有 16 位。解法是**窗口缩放选项**（RFC 1323），在握手时协商一个缩放因子：

```bash
# 确认开着（默认是开的）
cat /proc/sys/net/ipv4/tcp_window_scaling      # 应为 1

# 调大缓冲区上限，窗口才能涨上去
net.core.rmem_max = 16777216
net.ipv4.tcp_rmem = 4096 87380 16777216
```

几组常见链路的 BDP：

| 链路 | 带宽 | RTT | BDP |
| --- | --- | --- | --- |
| 同机房 | 10 Gbps | 0.2 ms | 250 KB |
| 同城 | 1 Gbps | 2 ms | 250 KB |
| 跨国 | 100 Mbps | 200 ms | 2.5 MB |
| 卫星 | 50 Mbps | 600 ms | 3.75 MB |

**RTT 越大，需要的窗口越大。** 这也解释了为什么跨国传输特别容易「带宽上不去」——而且握手时协商的缩放因子一旦定了，这条连接就改不了了。

## 深化：重传不是越多越好

- 超时重传会触发慢启动，引起吞吐骤降。
- 虚假重传（乱序导致）会浪费带宽；SACK 与时间戳能改善判断。
- 监控重传率比看带宽利用率更能反映链路质量。

> [!TIP] BBR 不是万能药
> 在高丢包或浅缓冲链路表现好；在数据中心短 RTT 场景要与 Cubic 实测对比。

## 进阶：RTT 采样与重传超时

RTO 定得不对，表现是两种完全相反的病：

<figure class="fig">
<svg viewBox="0 0 760 272" class="dg" role="img" aria-label="图 3：重传超时设置过短或过长各自的后果">
<text class="th" x="380" y="28" text-anchor="middle">重传超时两头都有坑</text>
<rect class="b4" x="40" y="62" width="190" height="38" rx="8"/>
<text class="ts" x="135" y="81" text-anchor="middle" dominant-baseline="middle">RTO 太短</text>
<text class="ta" x="250" y="86">包还在路上就重传，白白浪费带宽</text>
<rect class="b2" x="40" y="108" width="190" height="38" rx="8"/>
<text class="ts" x="135" y="127" text-anchor="middle" dominant-baseline="middle">RTO 合适</text>
<text class="ta" x="250" y="132">略大于 RTT 的波动上界</text>
<rect class="b4" x="40" y="154" width="190" height="38" rx="8"/>
<text class="ts" x="135" y="173" text-anchor="middle" dominant-baseline="middle">RTO 太长</text>
<text class="ta" x="250" y="178">真丢包了还要干等，延迟飙升</text>
<text class="ta" x="380" y="214" text-anchor="middle">所以 RTO 要跟着实测 RTT 走，还要带上它的波动幅度</text>
<rect class="bg" x="40" y="228" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="245" text-anchor="middle" dominant-baseline="middle">公式是：平滑后的 RTT，加上四倍的 RTT 偏差</text>
</svg>
<figcaption>图 3：加上「偏差」这一项，是为了让抖动大的链路有更宽的容忍</figcaption>
</figure>

具体的计算（Jacobson 算法）：

```text
SRTT    = (1 - α) × SRTT + α × 新采样        α = 1/8
RTTVAR  = (1 - β) × RTTVAR + β × |SRTT - 新采样|   β = 1/4
RTO     = SRTT + 4 × RTTVAR
```

**第二行那个「偏差」项是关键。** 两条平均 RTT 都是 50 ms 的链路，一条很稳定（±2 ms），一条抖得厉害（±40 ms）：

```text
稳定链路  RTO = 50 + 4×2  =  58 ms
抖动链路  RTO = 50 + 4×40 = 210 ms
```

抖动大的那条拿到更宽的容忍，不会因为一次正常的延迟波动就误判丢包。**只用平均值的话，抖动链路会不停地假重传**。

还有一个容易踩的细节：**重传的包不能用来采样 RTT**。收到一个 ACK 时，分不清它确认的是原始包还是重传包（Karn 问题）。解法是重传的段不参与采样，而且每次超时重传后 RTO 直接翻倍（指数退避）——**这保证了在真正拥塞时，重传压力不会雪上加霜**。

## 常见坑

1. **把 rwnd 与 cwnd 混为一谈** —— 前者是对端告诉你的，后者是本端自己估的，一个在报文里一个在内存里
2. **认为丢包一定意味着拥塞** —— 无线链路的丢包多数是误码，此时退避只会白白损失吞吐
3. **不开 SACK 和时间戳** —— 没有它们，乱序很容易被误判成丢包，触发不必要的重传
4. **窗口为 0 后不发零窗口探测** —— 对端的窗口更新通告如果丢了，连接会永久挂住
5. **只看平均 RTT 不看重传率** —— 重传率才直接反映链路质量，平均 RTT 会被正常包稀释

## 自测题

> [!QUESTION] 发送窗口由什么决定？这两个量的来源有什么不同？
> min(rwnd, cwnd)。rwnd 是对端在 TCP 首部里通告的剩余缓冲，是收到的；cwnd 是本端根据丢包和 RTT 自己估算的网络容量，只存在于本端内存里。

> [!QUESTION] 流量控制与拥塞控制分别保护谁？
> 流量控制保护**接收方**的缓冲不被淹没，靠 rwnd；拥塞控制保护**中间网络**不被塞满，靠 cwnd。

> [!QUESTION] 三个重复 ACK 和超时，为什么处理方式差别这么大？
> 三个重复 ACK 说明后续的包还在到达，网络只是有点挤，所以 cwnd 减半继续；超时说明连 ACK 都没了，网络可能已断，所以 cwnd 打回 1 重新慢启动。一次超时的吞吐代价远大于一次快速重传。

> [!QUESTION] TCP 队头阻塞指什么？HTTP/2 为什么没解决它？
> 字节流必须按序交付，一个丢包会让后续已到达的数据滞留在内核缓冲里。HTTP/2 只在应用层把多个流复用到一条 TCP 连接上，TCP 层的阻塞依然存在——一个流丢包会卡住所有流，这是 HTTP/3 改用 QUIC 的核心动机。

> [!QUESTION] SACK 和时间戳选项解决什么问题？
> 让发送方准确知道"到底丢了哪个包"而不只是"从哪里开始没收到"，从而避免重传整段窗口；时间戳还能改善 RTT 采样精度，减少虚假重传。

> [!QUESTION] Cubic 和 BBR 的信号有什么不同？
> Cubic 以丢包为主要信号，在深缓冲链路上会把缓冲填满才退避（bufferbloat）；BBR 主动测量带宽与最小 RTT，不等丢包就控制发送速率。
