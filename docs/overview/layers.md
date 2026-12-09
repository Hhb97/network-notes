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

```text
HTTP:  GET /index.html HTTP/1.1
TCP:   src port 51234, dst port 443, seq, ack, flags
IP:    src 192.168.1.10, dst 93.184.216.34, TTL 64
Ethernet: src MAC aa:bb:..., dst MAC 网关 MAC, Type 0x0800
```

## 深化：不要死记层数

- 理解「每层解决什么问题」比背七层名字重要。
- 关注头部里的 demux 字段：以太网 Type、IP Protocol、TCP/UDP Port。
- 抓包时看协议树，能直观看到分层结构。

> [!TIP] 分层是排查地图
> 故障定位时先确定是哪一层，再查该层的协议与配置。

## 进阶：跨层耦合的现实

严格分层在现实中并不总是成立：

- TLS 位于 TCP 与应用之间，但会改变记录大小与时序；
- ECN 是 IP 层标记，却由 TCP 拥塞控制响应；
- NAT 改写了传输层端口与网络层地址。

因此遇到复杂问题时，要结合多层信息看抓包，而不是只盯着某一层。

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
