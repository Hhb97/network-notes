---
level: 基础
tags: [分层模型, OSI, TCP/IP, 封装, 解封装]
summary: 用一次 HTTP 请求串起分层模型：数据怎样被逐层封装成帧，又怎样在接收端逐层解封装。
---

# 计算机网络分层地图

> [!ABSTRACT] 一句话版本
> - 分层的核心价值是**职责隔离**：每层只关心自己的任务，并通过明确接口与上下层交互。
> - 发送端逐层加头部（封装），接收端逐层去头部（解封装）。
> - TCP/IP 四层是实用模型；OSI 七层用于教学与讨论术语。

## 一、两种模型对照

| OSI | TCP/IP | 典型协议 |
| --- | --- | --- |
| 应用层 / 表示层 / 会话层 | 应用层 | HTTP、DNS、TLS |
| 传输层 | 传输层 | TCP、UDP |
| 网络层 | 网际层 | IP、ICMP、路由协议 |
| 数据链路层 / 物理层 | 网络接口层 | 以太网、Wi-Fi |

面试和文档里提到「L2 交换机」「L3 路由」时，用的是 OSI 术语。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：发送端逐层封装，接收端按相反顺序解封装">
<text class="ts" x="380" y="24" text-anchor="middle">每层加自己的头，也只拆自己的头</text>
<rect class="b1" x="25" y="64" width="130" height="46" rx="9"/>
<rect class="b2" x="180" y="64" width="130" height="46" rx="9"/>
<rect class="b3" x="335" y="64" width="130" height="46" rx="9"/>
<rect class="b5" x="490" y="64" width="130" height="46" rx="9"/>
<rect class="b1" x="645" y="64" width="90" height="46" rx="9"/>
<line class="l" x1="155" y1="87" x2="180" y2="87" marker-end="url(#arr)"/>
<line class="l" x1="310" y1="87" x2="335" y2="87" marker-end="url(#arr)"/>
<line class="l" x1="465" y1="87" x2="490" y2="87" marker-end="url(#arr)"/>
<line class="l" x1="620" y1="87" x2="645" y2="87" marker-end="url(#arr)"/>
<text class="ts" x="90" y="78" text-anchor="middle" dominant-baseline="middle">应用数据</text>
<text class="ts" x="90" y="97" text-anchor="middle" dominant-baseline="middle">HTTP 报文</text>
<text class="ts" x="245" y="78" text-anchor="middle" dominant-baseline="middle">TCP 段</text>
<text class="ts" x="245" y="97" text-anchor="middle" dominant-baseline="middle">源/目的端口</text>
<text class="ts" x="400" y="78" text-anchor="middle" dominant-baseline="middle">IP 包</text>
<text class="ts" x="400" y="97" text-anchor="middle" dominant-baseline="middle">源/目的 IP</text>
<text class="ts" x="555" y="78" text-anchor="middle" dominant-baseline="middle">以太网帧</text>
<text class="ts" x="555" y="97" text-anchor="middle" dominant-baseline="middle">源/目的 MAC</text>
<text class="ts" x="690" y="78" text-anchor="middle" dominant-baseline="middle">比特流</text>
<text class="ts" x="690" y="97" text-anchor="middle" dominant-baseline="middle">物理信号</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">类型字段 / 协议号 / 端口号，是逐层拆解的路标</text>
</svg>
<figcaption>图 1：发送端逐层封装，接收端按相反顺序解封装</figcaption>
</figure>

## 二、封装过程

应用数据 → TCP 段（加端口）→ IP 包（加地址）→ 以太网帧（加 MAC）→ 比特流。

<figure class="fig">
<svg viewBox="0 0 760 240" class="dg" role="img" aria-label="图 2：数据从应用层到链路层逐层加头的封装过程">
<text class="th" x="380" y="34" text-anchor="middle">封装：每下一层加一个头</text>
<text class="ts" x="40" y="77" dominant-baseline="middle">应用层</text>
<rect class="b2" x="160" y="60" width="180" height="34" rx="7"/>
<text class="ts" x="250" y="77" text-anchor="middle" dominant-baseline="middle">数据</text>
<text class="ts" x="40" y="119" dominant-baseline="middle">传输层</text>
<rect class="b3" x="160" y="102" width="120" height="34" rx="7"/>
<text class="ts" x="220" y="119" text-anchor="middle" dominant-baseline="middle">TCP 头</text>
<rect class="b2" x="285" y="102" width="180" height="34" rx="7"/>
<text class="ts" x="375" y="119" text-anchor="middle" dominant-baseline="middle">数据</text>
<text class="ts" x="40" y="161" dominant-baseline="middle">网络层</text>
<rect class="b1" x="160" y="144" width="100" height="34" rx="7"/>
<text class="ts" x="210" y="161" text-anchor="middle" dominant-baseline="middle">IP 头</text>
<rect class="b3" x="265" y="144" width="120" height="34" rx="7"/>
<text class="ts" x="325" y="161" text-anchor="middle" dominant-baseline="middle">TCP 头</text>
<rect class="b2" x="390" y="144" width="180" height="34" rx="7"/>
<text class="ts" x="480" y="161" text-anchor="middle" dominant-baseline="middle">数据</text>
<text class="ts" x="40" y="203" dominant-baseline="middle">链路层</text>
<rect class="b5" x="160" y="186" width="110" height="34" rx="7"/>
<text class="ts" x="215" y="203" text-anchor="middle" dominant-baseline="middle">以太网头</text>
<rect class="b1" x="275" y="186" width="100" height="34" rx="7"/>
<text class="ts" x="325" y="203" text-anchor="middle" dominant-baseline="middle">IP 头</text>
<rect class="b3" x="380" y="186" width="120" height="34" rx="7"/>
<text class="ts" x="440" y="203" text-anchor="middle" dominant-baseline="middle">TCP 头</text>
<rect class="b2" x="505" y="186" width="180" height="34" rx="7"/>
<text class="ts" x="595" y="203" text-anchor="middle" dominant-baseline="middle">数据</text>
<text class="ts" x="380" y="233" text-anchor="middle">解封装是反过来：每上一层剥一个头，按字段决定交给谁</text>
</svg>
<figcaption>图 2：每层只关心自己那个头，载荷对它是不透明的</figcaption>
</figure>

每一层都只读自己关心的头部，**载荷对它是不透明的**。这就是「分层」的工程价值：换一种应用协议不用动 TCP，换 IPv4 为 IPv6 不用动应用。

这也解释了一个常见困惑——为什么 MTU 1500 能承载的应用数据不到 1500：以太网头 14、IP 头 20、TCP 头 20，加起来 54 字节的开销先被占掉，剩下约 1460 才是你的数据（即 MSS）。

## 三、解封装与复用

接收端根据以太网类型字段判断是 IPv4 还是 IPv6；根据 IP 协议号判断 TCP/UDP；根据端口号交给具体应用。

> [!NOTE] 头部里的「下一层是谁」
> 类型字段、协议号、端口号构成了逐层拆解的路标。

## 四、用分层定位故障

- 物理层：网线、链路灯、速率协商；
- 链路层：MAC 地址、VLAN、ARP；
- 网络层：IP、子网、路由；
- 传输层：端口、状态、重传；
- 应用层：DNS、证书、HTTP 状态码。

排查时自下而上或自上而下，逐层缩小范围。

## 例子：HTTP 请求的分层字段

一次 HTTP 请求在网线上的样子，从外到里剥开：

```text
以太网帧头      14 字节   目的 MAC、源 MAC、类型
IP 头           20 字节   源 IP、目的 IP、TTL、协议号
TCP 头          20 字节   源端口、目的端口、序号、确认号、窗口
                        （带时间戳等选项时是 32 字节）
HTTP 请求       约 400 字节  请求行 + 一堆头部
以太网帧尾       4 字节   FCS 校验
```

**算一下开销占比，结论很不一样：**

| 载荷大小 | 协议开销 | 开销占比 |
| --- | --- | --- |
| 一个 API 响应 100 字节 | 58 字节 | **37%** |
| 一个 HTTP 请求 400 字节 | 58 字节 | 13% |
| 一个满 MTU 的数据段 1460 字节 | 58 字节 | **4%** |

**小包是最亏的。** 加上以太网的前导码和帧间隙（20 字节），一个 100 字节载荷的包在线上要占 178 字节——**真正有用的只有 56%**。

这解释了几件常见的事：

- **为什么 API 要合并请求。** 十个 100 字节的请求是 1780 字节线上流量，合并成一个 1000 字节的批量请求只要 1078 字节，省了四成。
- **为什么高性能场景在意 PPS 而不只是带宽。** 一张万兆网卡跑满 1460 字节大包只要 81 万 PPS，跑满 64 字节小包要 1488 万 PPS——**后者是前者的 18 倍，而带宽是一样的**。CPU 是按包处理的，所以小包场景先撞到的是 PPS 上限。
- **为什么巨型帧（jumbo frame）在数据中心有用。** MTU 从 1500 提到 9000，同样的数据开销从 4% 降到 0.6%，而且包数降到六分之一。

## 深化：不要死记层数

- 理解「每层解决什么问题」比背七层名字重要。
- 关注头部里的 demux 字段：以太网 Type、IP Protocol、TCP/UDP Port。
- 抓包时看协议树，能直观看到分层结构。

> [!TIP] 分层是排查地图
> 故障定位时先确定是哪一层，再查该层的协议与配置。

## 进阶：跨层耦合的现实

「每层独立」这个假设，在性能问题上几乎总是不成立：

<figure class="fig">
<svg viewBox="0 0 760 272" class="dg" role="img" aria-label="图 3：协议开销占比随载荷大小急剧变化">
<text class="th" x="380" y="28" text-anchor="middle">同样 58 字节的头，占比差九倍</text>
<text class="ts" x="24" y="76" dominant-baseline="middle">载荷 100 字节</text>
<rect class="b4" x="190" y="62" width="180" height="28" rx="5"/>
<rect class="b2" x="370" y="62" width="104" height="28" rx="5"/>
<text class="ts" x="490" y="76" dominant-baseline="middle">头部占 37%</text>
<text class="ts" x="24" y="112" dominant-baseline="middle">载荷 400 字节</text>
<rect class="b4" x="190" y="98" width="60" height="28" rx="5"/>
<rect class="b2" x="250" y="98" width="413" height="28" rx="5"/>
<text class="ts" x="678" y="112" dominant-baseline="middle">13%</text>
<text class="ts" x="24" y="148" dominant-baseline="middle">载荷 1460 字节</text>
<rect class="b4" x="190" y="134" width="19" height="28" rx="5"/>
<rect class="b2" x="209" y="134" width="470" height="28" rx="5"/>
<text class="ts" x="690" y="148" dominant-baseline="middle">4%</text>
<text class="ta" x="380" y="186" text-anchor="middle">红色是协议头，绿色是真正有用的数据</text>
<rect class="bg" x="40" y="200" width="680" height="56" rx="9"/>
<text class="ts" x="380" y="218" text-anchor="middle" dominant-baseline="middle">万兆网卡跑满大包要 81 万 PPS，跑满 64 字节小包要 1488 万</text>
<text class="ts" x="380" y="240" text-anchor="middle" dominant-baseline="middle">带宽一样，但 CPU 是按包算的，小包先撞上处理能力的墙</text>
</svg>
<figcaption>图 3：带宽没打满但「已经跑不动了」，多半是撞上了 PPS</figcaption>
</figure>

跨层耦合的几个真实例子，每一个都让「换一层不影响别层」失效：

**一、MTU 变了，上层要跟着改。** 走 VPN 隧道时 MTU 从 1500 降到 1400 左右，如果应用层仍按 1460 发，包会被分片或被丢（DF 位置了的话）。表现是「小请求正常，大请求超时」——**这是跨层问题里最经典的一种**。

**二、TCP 的 Nagle 算法和应用的写模式打架。** 应用分两次写（先写头再写体），Nagle 会等第一个小包的 ACK 才发第二个，加上延迟确认就是 40 ms 的凭空延迟。解法要么开 `TCP_NODELAY`，要么应用层一次写完——**两层都能解决，但必须有一层动**。

**三、加密改变了可观测性。** 全站 HTTPS 之后，中间设备看不到 HTTP 头，基于 URL 的缓存、路由、限流全部失效。这不是性能问题，是能力问题——**上层的一个决定，让下层的一整类功能消失了**。

所以排查性能问题时，分层用来定位，但**不要假设问题只在一层**。「应用层慢」很可能是传输层窗口太小，而传输层窗口太小可能是因为链路层 MTU 不对。

## 常见坑

1. 把 OSI 七层当物理事实
2. 忽略封装头部中的类型字段
3. 排障时不分层随机尝试
4. 认为 TLS 属于应用层就与 HTTP 无关
5. 混淆 MAC 地址与 IP 地址的作用范围

## 自测题

> [!QUESTION] TCP/IP 四层与 OSI 七层如何对应？
> OSI 的应用/表示/会话对应 TCP/IP 应用层，传输层对应传输层，网络层对应网际层，链路/物理对应网络接口层。

> [!QUESTION] 封装与解封装分别是什么？
> 发送端逐层添加头部；接收端按头部中的类型、协议号与端口号逐层拆解并交给上层。

> [!QUESTION] 为什么需要分层？
> 职责隔离、接口明确，每层独立演进；排查问题时也能逐层定位。

> [!QUESTION] 如何用分层定位「能 ping 通但网页打不开」？
> 网络层通，问题更可能在传输层端口、TLS 证书或应用层 HTTP/DNS，继续逐层查。
