---
level: 进阶
tags: [TCP, 三次握手, 四次挥手, 状态机, TIME_WAIT]
summary: TCP 连接管理与状态机：三次握手、四次挥手、TIME_WAIT 的意义，以及 SYN 洪泛与半开连接。
---

# TCP 连接管理与状态机

> [!ABSTRACT] 一句话版本
> - 三次握手交换初始序号并确认双方收发能力；四次挥手是因为 TCP 是全双工的。
> - TIME_WAIT 主动关闭方等待 2MSL，确保最后一个 ACK 到达并让旧报文失效。
> - SYN 洪泛利用半开连接占满 backlog；SYN Cookie 是常见防护。

## 一、三次握手

```text
Client → SYN(seq=x)          → Server
Client ← SYN-ACK(seq=y, ack=x+1) ← Server
Client → ACK(ack=y+1)        → Server
```

握手同时协商 MSS、窗口扩大因子、SACK  permitted 等选项。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：TCP 连接状态主干，TIME_WAIT 出现在主动关闭侧">
<text class="ts" x="380" y="24" text-anchor="middle">全双工决定了关闭要四次</text>
<rect class="b1" x="25" y="62" width="150" height="44" rx="9"/>
<rect class="b2" x="200" y="62" width="150" height="44" rx="9"/>
<rect class="b3" x="375" y="62" width="150" height="44" rx="9"/>
<rect class="b5" x="550" y="62" width="90" height="44" rx="9"/>
<rect class="b1" x="665" y="62" width="70" height="44" rx="9"/>
<line class="l" x1="175" y1="84" x2="200" y2="84" marker-end="url(#arr)"/>
<line class="l" x1="350" y1="84" x2="375" y2="84" marker-end="url(#arr)"/>
<line class="l" x1="525" y1="84" x2="550" y2="84" marker-end="url(#arr)"/>
<line class="l" x1="640" y1="84" x2="665" y2="84" marker-end="url(#arr)"/>
<text class="ts" x="100" y="75" text-anchor="middle" dominant-baseline="middle">CLOSED</text>
<text class="ts" x="100" y="94" text-anchor="middle" dominant-baseline="middle">初始</text>
<text class="ts" x="275" y="75" text-anchor="middle" dominant-baseline="middle">SYN_SENT</text>
<text class="ts" x="275" y="94" text-anchor="middle" dominant-baseline="middle">发 SYN</text>
<text class="ts" x="450" y="75" text-anchor="middle" dominant-baseline="middle">ESTABLISHED</text>
<text class="ts" x="450" y="94" text-anchor="middle" dominant-baseline="middle">收发数据</text>
<text class="ts" x="595" y="75" text-anchor="middle" dominant-baseline="middle">FIN_WAIT</text>
<text class="ts" x="595" y="94" text-anchor="middle" dominant-baseline="middle">主动关闭</text>
<text class="ts" x="700" y="75" text-anchor="middle" dominant-baseline="middle">TIME_WAIT</text>
<text class="ts" x="700" y="94" text-anchor="middle" dominant-baseline="middle">2MSL</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">2MSL 保证 ACK 可达 · SYN Cookie 防半开耗尽</text>
</svg>
<figcaption>图 1：TCP 连接状态主干，TIME_WAIT 出现在主动关闭侧</figcaption>
</figure>

## 二、四次挥手

```text
A → FIN → B        A: FIN_WAIT_1
B → ACK → A        A: FIN_WAIT_2
B → FIN → A        B: LAST_ACK
A → ACK → B        A: TIME_WAIT
```

因为每个方向要单独关闭，所以是四次而不是三次。

## 三、TIME_WAIT 为什么必须有

- 保证最后一个 ACK 能重传：若 B 没收到 ACK 会重发 FIN，A 还要能响应；
- 让本次连接的旧报文在网络中失效，避免污染新连接。

> [!NOTE] 大量 TIME_WAIT 不一定是故障
> 短连接高并发服务天然会有很多 TIME_WAIT。先看端口与内存是否耗尽，再考虑调优。

## 四、半开与 SYN 洪泛

服务端收到 SYN 后分配传输控制块并回 SYN-ACK，进入 SYN_RCVD（半开）。攻击者伪造大量 SYN 可耗尽 backlog。

防护：SYN Cookie（不提前分配资源）、限制半开队列、启用防火墙速率限制。

## 例子：用 ss 看状态

```bash
ss -tan state established | wc -l
ss -tan state time-wait | wc -l
ss -tan state close-wait | wc -l
ss -tan state syn-recv | wc -l
```

一台正常服务上 CLOSE_WAIT 应接近 0；SYN_RECV 突然暴涨要查攻击或回程路径。

## 深化：状态机是排查利器

- `ss -tanp` 看到大量 SYN_RECV，先怀疑 SYN 洪泛或背向路径不通。
- 大量 CLOSE_WAIT 表示本端应用没有正确 close，属于代码问题。
- 大量 TIME_WAIT 通常是短连接负载，先看端口范围。

> [!TIP] MSL 不是固定秒数
> 不同系统取值不同（常见 30～60 秒），TIME_WAIT 时长约为 2MSL。

## 进阶：同时打开与同时关闭

TCP 支持双方同时发起 SYN（同时打开）与同时发送 FIN（同时关闭），状态转移路径与常规不同，最终都能到 ESTABLISHED 或 CLOSED。

理解这些边界情况的意义在于：状态机是**对称性设计**，不是为某一端写死的流程。排查工具里的异常状态（如 SYN_RECV 长期停留）往往就是某一侧没有按预期推进状态。

## 常见坑

1. 把 CLOSE_WAIT 当成正常状态不管
2. 盲目调小 TIME_WAIT
3. 认为四次挥手可以合并成三次
4. 忽略 SYN backlog 大小
5. 用 netstat 而不看状态含义

## 自测题

> [!QUESTION] 三次握手交换了什么？
> 双方的初始序号与窗口、MSS、SACK 等选项，确认收发能力正常。

> [!QUESTION] 为什么挥手需要四次？
> TCP 是全双工，每个方向必须单独关闭；被动方可能还有数据要发。

> [!QUESTION] TIME_WAIT 的作用是什么？
> 确保最后 ACK 能被重传，并让旧报文在网络中失效，避免污染新连接。

> [!QUESTION] 大量 CLOSE_WAIT 通常说明什么？
> 本端应用收到 FIN 后没有调用 close，属于应用代码问题。
