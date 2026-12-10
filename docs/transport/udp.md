---
level: 基础
tags: [UDP, 端口, 校验和, DNS, QUIC]
summary: UDP 的首部、校验和与无连接语义：为什么 DNS、音视频与 QUIC 选择 UDP，以及应用层需要自己补什么。
---

# UDP：简单与适用场景

> [!ABSTRACT] 一句话版本
> - UDP 只提供端口复用与可选的校验和，不保证送达、顺序与不重复。
> - 首部仅 8 字节：源端口、目的端口、长度、校验和。
> - 低延迟和可自定义可靠策略，是 DNS、RTP、QUIC 选择 UDP 的原因。

## 一、UDP 首部

```text
源端口(2) | 目的端口(2) | 长度(2) | 校验和(2)
```

长度包括首部与数据，最小 8。校验和在 IPv4 中可选、在 IPv6 中必须计算。

> [!NOTE] UDP 不是「不可靠到不能用」
> 它只是把可靠性的决定权交给应用：要重传自己加，要顺序自己排。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：UDP 只做最小封装，可靠性由应用决定">
<text class="ts" x="380" y="24" text-anchor="middle">UDP 是「便宜的传输管道」</text>
<rect class="b1" x="25" y="66" width="130" height="44" rx="9"/>
<rect class="b2" x="180" y="66" width="130" height="44" rx="9"/>
<rect class="b3" x="335" y="66" width="130" height="44" rx="9"/>
<rect class="b5" x="490" y="66" width="120" height="44" rx="9"/>
<rect class="b1" x="635" y="66" width="100" height="44" rx="9"/>
<line class="l" x1="155" y1="88" x2="180" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="310" y1="88" x2="335" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="465" y1="88" x2="490" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="610" y1="88" x2="635" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="90" y="79" text-anchor="middle" dominant-baseline="middle">应用数据</text>
<text class="ts" x="90" y="98" text-anchor="middle" dominant-baseline="middle">DNS/RTP</text>
<text class="ts" x="245" y="79" text-anchor="middle" dominant-baseline="middle">UDP 首部</text>
<text class="ts" x="245" y="98" text-anchor="middle" dominant-baseline="middle">8 字节</text>
<text class="ts" x="400" y="79" text-anchor="middle" dominant-baseline="middle">IP 包</text>
<text class="ts" x="400" y="98" text-anchor="middle" dominant-baseline="middle">无连接发送</text>
<text class="ts" x="550" y="79" text-anchor="middle" dominant-baseline="middle">网络</text>
<text class="ts" x="550" y="98" text-anchor="middle" dominant-baseline="middle">可能丢/乱序</text>
<text class="ts" x="685" y="79" text-anchor="middle" dominant-baseline="middle">应用处理</text>
<text class="ts" x="685" y="98" text-anchor="middle" dominant-baseline="middle">自定策略</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">8 字节首部 · 无握手 · 无重传 · 无拥塞控制</text>
</svg>
<figcaption>图 1：UDP 只做最小封装，可靠性由应用决定</figcaption>
</figure>

## 二、为什么需要 UDP

- **低延迟**：没有握手、没有队头阻塞；
- **多播/广播**：DNS 查询、服务发现；
- **可定制可靠**：QUIC 在 UDP 上实现自己的拥塞与重传；
- **容忍丢包**：实时音视频丢一帧比延迟上升更好。

## 三、应用层要补什么

| 需求 | 应用层做法 |
| --- | --- |
| 可靠送达 | 序号 + ACK + 重传 |
| 顺序 | 缓冲区按序号排序 |
| 去重 | 序号窗口 |
| 拥塞控制 | 限制发送速率 |

QUIC 正是在用户态实现了这一整套机制。

## 四、UDP 的坑：分片放大丢包

最容易被低估的一条是**分片**。以太网 MTU 1500，去掉 IP 首部 20 字节，一个 UDP 数据报超过约 1472 字节就会被 IP 分片。

<figure class="fig">
<svg viewBox="0 0 760 244" class="dg" role="img" aria-label="图 2：UDP 数据报被 IP 分片后，任一分片丢失会导致整个数据报作废">
<text class="th" x="380" y="34" text-anchor="middle">IP 分片：丢一片，整个数据报作废</text>
<rect class="b2" x="40" y="56" width="180" height="44" rx="9"/>
<text class="ts" x="130" y="78" text-anchor="middle" dominant-baseline="middle">UDP 3000 字节</text>
<line class="l" x1="220" y1="78" x2="260" y2="78" marker-end="url(#arr)"/>
<rect class="b1" x="260" y="56" width="140" height="44" rx="9"/>
<text class="tm" x="330" y="78" text-anchor="middle" dominant-baseline="middle">片 1  1480B</text>
<rect class="b1" x="410" y="56" width="140" height="44" rx="9"/>
<text class="tm" x="480" y="78" text-anchor="middle" dominant-baseline="middle">片 2  1480B</text>
<rect class="b4" x="560" y="56" width="140" height="44" rx="9"/>
<text class="tm" x="630" y="78" text-anchor="middle" dominant-baseline="middle">片 3  丢失</text>
<line class="l" x1="330" y1="100" x2="400" y2="128" marker-end="url(#arr)"/>
<line class="l" x1="480" y1="100" x2="480" y2="128" marker-end="url(#arr)"/>
<line class="la" x1="630" y1="100" x2="560" y2="128" marker-end="url(#arr-a)"/>
<rect class="b4" x="260" y="130" width="440" height="44" rx="9"/>
<text class="tb" x="480" y="152" text-anchor="middle" dominant-baseline="middle">重组失败，3000 字节全部丢弃</text>
<text class="ts" x="380" y="192" text-anchor="middle">丢包率 1% 的链路，分 3 片后整包丢失率升到约 3%</text>
<rect class="bg" x="40" y="204" width="680" height="30" rx="9"/>
<text class="ts" x="380" y="219" text-anchor="middle" dominant-baseline="middle">所以 QUIC 把初始包控制在 1200 字节内，避开分片</text>
</svg>
<figcaption>图 2：分片放大了丢包的影响——片数越多，整包存活率越低</figcaption>
</figure>

**分片丢失不会单独重传**——IP 层没有重传机制，任何一片丢了，整个数据报都重组不出来，上层应用**什么都收不到**，连"收到一半"都没有。所以链路丢包率 1% 时，分成 3 片的数据报实际丢失率接近 3%。

另外两条：

- **没有拥塞控制**，滥用会加剧网络拥塞，也更容易被运营商限速；
- **NAT 映射超时短**（常见 30 秒～2 分钟，远短于 TCP），长连接必须定期发保活包。

## 例子：DNS 查询的 UDP 包

一次 DNS 查询在线上的完整样子：

```text
以太网 14 + IP 20 + UDP 8 = 42 字节头部
DNS 查询报文 example.com A 记录 ≈ 29 字节
整包 71 字节
```

对比同样的查询走 TCP：

```text
三次握手           3 个包，约 180 字节
查询 + 响应         2 个包
四次挥手           4 个包
共 9 个包，而 UDP 只要 2 个
```

**UDP 省掉的不是那 12 字节头部差，是七个包的往返。** RTT 20 ms 的链路上，UDP 查询 20 ms 完成，TCP 要 60 ms。

但 UDP 的代价也很具体：

| 问题 | UDP 的表现 | 怎么补 |
| --- | --- | --- |
| 丢包 | 查询直接失败 | 应用层自己重试，通常超时 5 秒 |
| 响应超过 512 字节 | 被截断，置 TC 标志 | 客户端改用 TCP 重查一次 |
| 伪造响应 | 只要抢在真响应前到就能骗过 | 随机源端口 + 随机大小写，或上 DNSSEC |

**第二行是 DNS 最经典的设计约束。** 512 字节这个限制来自早期对 IP 分片的保守假设，而一条带几个 A 记录加 DNSSEC 签名的响应很容易超过它。EDNS0 把上限提到 4096，但这又带来新问题——**大 UDP 包要分片，而分片在很多网络里会被丢**。

于是实践中的现象是：**DNS 响应接近 1232 字节时最容易出莫名其妙的解析失败**。这也是近年推荐把 EDNS0 缓冲区设成 1232（1280 IPv6 最小 MTU 减去头部）的原因——**宁可多走一次 TCP，也不要碰分片**。

## 深化：什么时候别用 UDP

- 需要严格可靠且顺序的文件传输，TCP 更省事。
- 企业防火墙可能限制 UDP，部署前要验证。
- 大数据报触发 IP 分片，丢包率会明显上升。

> [!TIP] MTU 与 UDP
> 控制单个 UDP 数据报小于路径 MTU，避免分片；QUIC 通常把初始包控制在 1200 字节内。

## 进阶：UDP 负载均衡与 NAT

UDP 没有连接，这让中间设备很为难：

<figure class="fig">
<svg viewBox="0 0 760 272" class="dg" role="img" aria-label="图 3：NAT 对 TCP 与 UDP 映射老化处理的差别">
<text class="th" x="380" y="28" text-anchor="middle">NAT 怎么知道一条映射还要不要留</text>
<rect class="bg" x="30" y="52" width="330" height="140" rx="10"/>
<text class="th" x="195" y="74" text-anchor="middle">TCP</text>
<text class="ts" x="195" y="104" text-anchor="middle">看得见握手和挥手</text>
<text class="ts" x="195" y="128" text-anchor="middle">FIN 或 RST 之后就能删映射</text>
<text class="ts" x="195" y="152" text-anchor="middle">空闲超时可以设得很长</text>
<text class="ta" x="195" y="178" text-anchor="middle">有明确的生命周期</text>
<rect class="bg" x="400" y="52" width="330" height="140" rx="10"/>
<text class="th" x="565" y="74" text-anchor="middle">UDP</text>
<text class="ts" x="565" y="104" text-anchor="middle">没有任何连接状态可看</text>
<text class="ts" x="565" y="128" text-anchor="middle">只能靠「多久没包了」来判断</text>
<text class="ts" x="565" y="152" text-anchor="middle">典型超时只有 30 到 120 秒</text>
<text class="ta" x="565" y="178" text-anchor="middle">只能猜</text>
<text class="ta" x="380" y="216" text-anchor="middle">所以 UDP 应用必须自己发保活包，否则映射会被悄悄回收</text>
<rect class="bg" x="40" y="230" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="247" text-anchor="middle" dominant-baseline="middle">这就是 VPN、游戏、VoIP 都要每二三十秒发一个心跳的原因</text>
</svg>
<figcaption>图 3：映射被回收之后，对端发来的包会被 NAT 直接丢掉</figcaption>
</figure>

**「映射被回收」的症状很有迷惑性**：客户端发包能收到响应，但服务端主动推送就收不到。因为客户端发包会重建映射，而服务端的包在映射不存在时直接被丢——**看起来像「单向不通」**。

负载均衡那边的麻烦类似。四层负载均衡要把同一条「连接」的包发到同一个后端：

```text
TCP  按五元组哈希，连接结束有明确信号，表项好管理
UDP  同样按五元组哈希，但不知道什么时候该清表项
     而且客户端 NAT 后的源端口可能变，哈希结果就变了
```

**QUIC 正是为了解决最后这一条，引入了连接 ID**：连接的身份不再是五元组，而是载荷里的一个 ID。这样即使客户端从 WiFi 切到蜂窝、IP 和端口全变了，连接仍然能被识别和保持——**这是 QUIC 相对 TCP 最实在的一个改进**，而它恰恰是建立在「UDP 没有连接」这个空白上的。

## 常见坑

1. 以为 UDP 不需要校验和
2. 用 UDP 传大文件却不做分片控制
3. 在受限网络里默认 UDP 可用
4. 认为 QUIC 等于「裸 UDP」
5. 忽略 NAT 超时导致长连接中断

## 自测题

> [!QUESTION] UDP 首部包含哪些字段？
> 源端口、目的端口、长度与校验和，共 8 字节。

> [!QUESTION] 为什么 QUIC 基于 UDP？
> UDP 无握手与队头阻塞，QUIC 可以在用户态自定义重传、拥塞控制与加密策略。

> [!QUESTION] UDP 应用需要自己解决哪些问题？
> 可靠送达、顺序、去重与拥塞控制，视业务需求选择实现。

> [!QUESTION] 为什么大 UDP 数据报风险高？
> 会被 IP 分片，任一分片丢失整包作废；应控制数据报小于路径 MTU。
