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
<rect class="b1" x="25" y="62" width="140" height="44" rx="9"/>
<rect class="b2" x="185" y="62" width="145" height="44" rx="9"/>
<rect class="b3" x="350" y="62" width="150" height="44" rx="9"/>
<rect class="b5" x="520" y="62" width="100" height="44" rx="9"/>
<rect class="b1" x="640" y="62" width="95" height="44" rx="9"/>
<line class="l" x1="165" y1="84" x2="185" y2="84" marker-end="url(#arr)"/>
<line class="l" x1="330" y1="84" x2="350" y2="84" marker-end="url(#arr)"/>
<line class="l" x1="500" y1="84" x2="520" y2="84" marker-end="url(#arr)"/>
<line class="l" x1="620" y1="84" x2="640" y2="84" marker-end="url(#arr)"/>
<text class="ts" x="95" y="75" text-anchor="middle" dominant-baseline="middle">CLOSED</text>
<text class="ts" x="95" y="94" text-anchor="middle" dominant-baseline="middle">初始</text>
<text class="ts" x="257" y="75" text-anchor="middle" dominant-baseline="middle">SYN_SENT</text>
<text class="ts" x="257" y="94" text-anchor="middle" dominant-baseline="middle">发 SYN</text>
<text class="ts" x="425" y="75" text-anchor="middle" dominant-baseline="middle">ESTABLISHED</text>
<text class="ts" x="425" y="94" text-anchor="middle" dominant-baseline="middle">收发数据</text>
<text class="ts" x="570" y="75" text-anchor="middle" dominant-baseline="middle">FIN_WAIT</text>
<text class="ts" x="570" y="94" text-anchor="middle" dominant-baseline="middle">主动关闭</text>
<text class="ts" x="687" y="75" text-anchor="middle" dominant-baseline="middle">TIME_WAIT</text>
<text class="ts" x="687" y="94" text-anchor="middle" dominant-baseline="middle">2MSL</text>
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

TIME_WAIT 出现在**主动关闭方**，要等 2MSL 才真正释放。它解决两个问题：

**① 保证最后那个 ACK 能重传。** 如果 A 发完 ACK 就直接 CLOSED，而这个 ACK 在路上丢了，B 会重发 FIN——此时 A 已经不存在，只能回一个 RST，B 侧看到的就是异常关闭而不是正常关闭。

<figure class="fig">
<svg viewBox="0 0 760 290" class="dg" role="img" aria-label="图 2：最后一个 ACK 丢失时，B 会重发 FIN，A 必须还在 TIME_WAIT 才能响应">
<rect class="b1" x="70" y="36" width="180" height="34" rx="9"/>
<text class="tb" x="160" y="53" text-anchor="middle" dominant-baseline="middle">主动关闭方 A</text>
<rect class="b2" x="510" y="36" width="180" height="34" rx="9"/>
<text class="tb" x="600" y="53" text-anchor="middle" dominant-baseline="middle">被动关闭方 B</text>
<line class="ld" x1="160" y1="70" x2="160" y2="255"/>
<line class="ld" x1="600" y1="70" x2="600" y2="255"/>
<text class="ts" x="380" y="92" text-anchor="middle">FIN</text>
<line class="l" x1="160" y1="100" x2="600" y2="100" marker-end="url(#arr)"/>
<text class="ts" x="150" y="118" text-anchor="end">FIN_WAIT_1</text>
<text class="ts" x="380" y="132" text-anchor="middle">ACK</text>
<line class="l" x1="600" y1="140" x2="160" y2="140" marker-end="url(#arr)"/>
<text class="ts" x="150" y="158" text-anchor="end">FIN_WAIT_2</text>
<text class="ts" x="380" y="172" text-anchor="middle">FIN</text>
<line class="l" x1="600" y1="180" x2="160" y2="180" marker-end="url(#arr)"/>
<text class="ts" x="610" y="172">LAST_ACK</text>
<text class="ta" x="380" y="212" text-anchor="middle">ACK（如果这个丢了）</text>
<line class="la" x1="160" y1="220" x2="600" y2="220" marker-end="url(#arr-a)"/>
<text class="ts" x="150" y="238" text-anchor="end">TIME_WAIT 2MSL</text>
<rect class="bg" x="40" y="252" width="680" height="32" rx="9"/>
<text class="ts" x="380" y="268" text-anchor="middle" dominant-baseline="middle">B 会重发 FIN，A 必须还在才能再回一次 ACK，否则 B 收到的是 RST</text>
</svg>
<figcaption>图 2：TIME_WAIT 不是浪费，它是最后一个 ACK 的保险</figcaption>
</figure>

**② 让本次连接的旧报文在网络中失效。** 2MSL 之后，这条四元组上的所有残留报文都已超时丢弃，新连接即使复用同一个四元组也不会收到上一条连接的数据。

> [!NOTE] 大量 TIME_WAIT 不一定是故障
> 短连接高并发服务天然会有很多 TIME_WAIT——每秒 1 万条短连接、MSL 30 秒的话，稳态就是 `10000 × 60 = 60 万` 条。先确认端口范围和内存是不是真的不够，再谈调优。

## 四、半开与 SYN 洪泛

服务端收到 SYN 后分配传输控制块并回 SYN-ACK，进入 SYN_RCVD（半开）。攻击者伪造源地址发大量 SYN，这些连接永远等不到第三次握手，会把半连接队列占满，正常用户的 SYN 就被丢弃。

**SYN Cookie** 的思路是不提前分配资源：把连接信息编码进 SYN-ACK 的初始序号里，等客户端回 ACK 时再从序号反解出来重建状态。代价是放弃了一部分 TCP 选项协商。

```bash
# 半连接队列溢出会计数在这里
netstat -s | grep -i "SYNs to LISTEN"
# 开启 SYN Cookie（通常默认已开）
sysctl net.ipv4.tcp_syncookies
```

> [!WARNING] SYN_RECV 暴涨不一定是攻击
> 回程路径不通时，SYN-ACK 发得出去但 ACK 回不来，现象和 SYN 洪泛一模一样。先看源 IP 是否分散——攻击通常源地址高度随机，而路由问题的源地址是真实客户端。

## 例子：用 ss 看状态

短连接服务最常见的问题，用一条命令就能看出来：

```bash
ss -tan | awk '{print $1}' | sort | uniq -c | sort -rn
```

```text
  58234 TIME-WAIT
    412 ESTAB
     23 LISTEN
```

**五万八千个 TIME_WAIT，这个数是算得出来的：**

```text
Linux 的 2MSL 固定为 60 秒
主动关闭方每秒关 1000 条连接
TIME_WAIT 数量 ≈ 1000 × 60 = 60000
```

为什么是问题？因为本地端口有限：

```text
cat /proc/sys/net/ipv4/ip_local_port_range
32768   60999            可用端口 28232 个
```

**对同一个目标 IP 和端口，并发出站连接的上限就是 28232。** 按上面的速率，28 秒就会耗尽，之后 `connect` 直接报「地址已在使用」。

四种处理，按推荐顺序：

| 做法 | 效果 | 注意 |
| --- | --- | --- |
| **改用长连接** | 根本解决，TIME_WAIT 趋近于零 | 要连接池 |
| 扩大端口范围 | 从 28232 提到约 6 万 | 只是把时间翻倍 |
| 开 `tcp_tw_reuse` | 复用 TIME_WAIT 的端口建新连接 | **只对出站有效**，且依赖时间戳 |
| 开 `tcp_tw_recycle` | — | **已从内核移除**，在 NAT 后会丢连接 |

**第一行才是解法，后面三行都是缓解。** TIME_WAIT 存在是有理由的——它要等足够久，确保网络里不会有上一条连接的迟到包被新连接误收。粗暴关掉它，换来的是极低概率但会真实发生的数据错乱。

## 深化：四种异常状态各指向什么问题

- **CLOSE_WAIT 堆积**：本端收到 FIN 却没调用 close，是**应用代码 bug**，不是调优问题——通常是异常路径上漏了关闭。
- **SYN_RECV 堆积**：SYN 洪泛，或回程路径不通导致 ACK 回不来。看源 IP 是否分散能区分两者。
- **TIME_WAIT 堆积**：短连接负载的正常现象。只有在端口耗尽（`Cannot assign requested address`）时才需要处理。
- **FIN_WAIT_2 堆积**：对端收到 FIN 后迟迟不发自己的 FIN，通常是对端应用卡住了。

> [!TIP] 先问是哪一侧主动关闭
> TIME_WAIT 永远落在主动关闭方。短连接服务让客户端主动关闭，TIME_WAIT 就分散到了客户端。

## 进阶：同时打开与同时关闭

TIME_WAIT 为什么非要等 60 秒，看它防的那两件事：

<figure class="fig">
<svg viewBox="0 0 760 276" class="dg" role="img" aria-label="图 3：TIME_WAIT 状态防止的两种问题">
<text class="th" x="380" y="28" text-anchor="middle">TIME_WAIT 不是浪费，它在防两件事</text>
<rect class="bg" x="30" y="52" width="330" height="140" rx="10"/>
<text class="th" x="195" y="74" text-anchor="middle">防旧包串到新连接</text>
<text class="ts" x="195" y="104" text-anchor="middle">上一条连接的迟到包还在网络里</text>
<text class="ts" x="195" y="128" text-anchor="middle">同样的五元组立刻被复用</text>
<text class="ts" x="195" y="152" text-anchor="middle">新连接会收到旧数据</text>
<text class="ta" x="195" y="178" text-anchor="middle">这是数据错乱，不是丢包</text>
<rect class="bg" x="400" y="52" width="330" height="140" rx="10"/>
<text class="th" x="565" y="74" text-anchor="middle">保证对端能正常关闭</text>
<text class="ts" x="565" y="104" text-anchor="middle">最后那个 ACK 如果丢了</text>
<text class="ts" x="565" y="128" text-anchor="middle">对端会重发 FIN</text>
<text class="ts" x="565" y="152" text-anchor="middle">这边还在，才能再回一个 ACK</text>
<text class="ta" x="565" y="178" text-anchor="middle">否则对端收到 RST</text>
<text class="ta" x="380" y="216" text-anchor="middle">两件事都要求「等到网络里不可能还有旧包」，这就是 2MSL</text>
<rect class="bg" x="40" y="230" width="680" height="40" rx="9"/>
<text class="ts" x="380" y="248" text-anchor="middle" dominant-baseline="middle">谁主动关闭谁进 TIME_WAIT，所以这是个可以挪的负担</text>
<text class="ts" x="380" y="264" text-anchor="middle" dominant-baseline="middle">让客户端主动关，服务端就不会堆积</text>
</svg>
<figcaption>图 3：最后那句是实际工程里最有用的一条——负担可以转移</figcaption>
</figure>

**「谁主动关谁承担」这一条，是很多架构决策的隐藏理由。** HTTP/1.1 的 `Connection: close` 由谁发出，决定了 TIME_WAIT 堆在客户端还是服务端；Nginx 默认让客户端先关，就是为了把这个负担推出去。

两个相关的边缘情况也值得知道：

**同时打开。** 两端几乎同时发 SYN，都收到对方的 SYN 后各自回 SYN+ACK，最终建立**一条**连接（不是两条）。这在 P2P 打洞里是真实用到的技巧——双方同时向对方发 SYN，就能穿过两边的 NAT。

**同时关闭。** 两端同时发 FIN，都进入 CLOSING 状态，再各自收到对方的 ACK 后进 TIME_WAIT。**结果是两端都要等 60 秒**，比正常关闭多一个 TIME_WAIT。

这两种状态在正常业务里很罕见，但在抓包时看到 `CLOSING` 或者两端都有 TIME_WAIT，就该想到是它们——**而不是去怀疑内核有 bug**。

## 常见坑

1. **CLOSE_WAIT 当成正常状态不管** —— 它是应用没 close，调内核参数没有任何用
2. **盲目调小 TIME_WAIT** —— 先确认是不是真的端口耗尽；`tcp_tw_reuse` 在 NAT 环境有副作用
3. **认为四次挥手能合并成三次** —— 只有被动方没有待发数据时才可能合并 ACK 与 FIN
4. **只看 backlog 不看溢出计数** —— `netstat -s` 里的 SYN 丢弃计数才是实锤
5. **SYN_RECV 一涨就判定被攻击** —— 回程不通的现象完全一样

## 自测题

> [!QUESTION] 三次握手交换了什么？
> 双方的初始序号，以及 MSS、窗口扩大因子、SACK permitted、时间戳等选项，同时确认两个方向都能收发。

> [!QUESTION] 为什么挥手需要四次？什么时候可能是三次？
> TCP 全双工，每个方向要单独关闭。被动方收到 FIN 时如果已经没有待发数据，可以把 ACK 和自己的 FIN 合并成一个包，这时就是三次。

> [!QUESTION] TIME_WAIT 的两个作用是什么？出现在哪一侧？
> 保证最后一个 ACK 能重传（否则对端重发 FIN 时本端已消失，只能回 RST），以及让旧报文在网络中超时失效。它只出现在主动关闭方。

> [!QUESTION] 每秒 1 万条短连接、MSL 30 秒，稳态有多少 TIME_WAIT？
> 约 60 万条（10000 × 2 × 30）。这是正常现象，只有在端口范围耗尽时才需要处理。

> [!QUESTION] 大量 CLOSE_WAIT 说明什么？调内核参数有用吗？
> 本端收到 FIN 后没有调用 close，是应用代码问题，通常在异常路径上漏了关闭。调任何内核参数都没用。

> [!QUESTION] 怎么区分 SYN 洪泛和回程路径不通？
> 两者都表现为 SYN_RECV 堆积。看源 IP 分布：攻击的源地址高度随机且分散，回程问题的源地址是真实客户端且相对集中。
