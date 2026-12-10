---
level: 深入
tags: [QUIC, HTTP3, 连接迁移, 0RTT, 丢包恢复]
summary: QUIC 与 HTTP/3：基于 UDP 的可靠传输、连接 ID 与独立流控，解决 TCP 队头阻塞和连接迁移问题。
---

# QUIC 与 HTTP/3

> [!ABSTRACT] 一句话版本
> - QUIC 在 UDP 上实现可靠传输、加密与多路复用，把 TCP+TLS 的能力搬到用户态。
> - 连接由 Connection ID 标识，不依赖五元组，网络切换后可以迁移。
> - 每个流独立控制，丢包只影响本流，不再有 TCP 字节流的全局队头阻塞。

## 一、为什么需要 QUIC

HTTP/2 复用一条 TCP 连接，TCP 保证字节流有序：一个丢包会阻塞所有流。QUIC 把流做成独立可靠通道，丢包只影响对应流。

另外 TCP 握手 + TLS 握手需要多个 RTT，QUIC 把两者合并，1-RTT 甚至 0-RTT 建连。

<figure class="fig">
<svg viewBox="0 0 760 250" class="dg" role="img" aria-label="图 1：建连往返次数对比，QUIC 把传输握手与 TLS 握手合并">
<text class="th" x="380" y="34" text-anchor="middle">建连要几个 RTT</text>
<text class="ts" x="40" y="69" dominant-baseline="middle">TCP + TLS 1.2</text>
<rect class="b4" x="190" y="56" width="330" height="26" rx="7"/>
<text class="tm" x="355" y="69" text-anchor="middle" dominant-baseline="middle">3 RTT</text>
<text class="ts" x="40" y="107" dominant-baseline="middle">TCP + TLS 1.3</text>
<rect class="b3" x="190" y="94" width="220" height="26" rx="7"/>
<text class="tm" x="300" y="107" text-anchor="middle" dominant-baseline="middle">2 RTT</text>
<text class="ts" x="40" y="145" dominant-baseline="middle">QUIC 首次</text>
<rect class="b2" x="190" y="132" width="110" height="26" rx="7"/>
<text class="tm" x="245" y="145" text-anchor="middle" dominant-baseline="middle">1 RTT</text>
<text class="ts" x="40" y="183" dominant-baseline="middle">QUIC 0-RTT</text>
<rect class="b2" x="190" y="170" width="30" height="26" rx="7"/>
<text class="ta" x="235" y="183" dominant-baseline="middle">0 RTT（但可被重放）</text>
<rect class="bg" x="40" y="210" width="680" height="30" rx="9"/>
<text class="ts" x="380" y="225" text-anchor="middle" dominant-baseline="middle">QUIC 把传输握手与 TLS 握手合并成一次往返</text>
</svg>
<figcaption>图 1：省下的 RTT 在高延迟链路上最明显，跨地域尤其值</figcaption>
</figure>

跨地域场景收益最明显：RTT 50 ms 时，TCP + TLS 1.2 光握手就要 150 ms，而 QUIC 只要 50 ms。对首屏加载这种"一次性"开销，省下的 100 ms 是实打实的。

> [!NOTE] 同机房场景收益很小
> RTT 只有零点几毫秒时，省两个 RTT 等于省 1 ms，完全看不出来。QUIC 的价值随 RTT 线性放大，所以它是**面向公网和移动网络**的优化，不是通用加速。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 2：QUIC 把可靠流、加密与连接管理放在 UDP 之上">
<text class="ts" x="380" y="24" text-anchor="middle">QUIC 是传输层重构，不是 HTTP 小改动</text>
<rect class="b1" x="25" y="66" width="125" height="44" rx="9"/>
<rect class="b2" x="175" y="66" width="125" height="44" rx="9"/>
<rect class="b3" x="325" y="66" width="125" height="44" rx="9"/>
<rect class="b5" x="475" y="66" width="125" height="44" rx="9"/>
<rect class="b1" x="625" y="66" width="110" height="44" rx="9"/>
<line class="l" x1="150" y1="88" x2="175" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="300" y1="88" x2="325" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="450" y1="88" x2="475" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="600" y1="88" x2="625" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="87" y="79" text-anchor="middle" dominant-baseline="middle">应用数据</text>
<text class="ts" x="87" y="98" text-anchor="middle" dominant-baseline="middle">多个流</text>
<text class="ts" x="237" y="79" text-anchor="middle" dominant-baseline="middle">QUIC 帧</text>
<text class="ts" x="237" y="98" text-anchor="middle" dominant-baseline="middle">流 ID + PN</text>
<text class="ts" x="387" y="79" text-anchor="middle" dominant-baseline="middle">UDP</text>
<text class="ts" x="387" y="98" text-anchor="middle" dominant-baseline="middle">无连接传输</text>
<text class="ts" x="537" y="79" text-anchor="middle" dominant-baseline="middle">TLS 1.3</text>
<text class="ts" x="537" y="98" text-anchor="middle" dominant-baseline="middle">内置握手</text>
<text class="ts" x="680" y="79" text-anchor="middle" dominant-baseline="middle">对端</text>
<text class="ts" x="680" y="98" text-anchor="middle" dominant-baseline="middle">独立流控</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">连接 ID · 独立流控 · 单调包号 · 0-RTT 有风险</text>
</svg>
<figcaption>图 2：QUIC 把可靠流、加密与连接管理放在 UDP 之上</figcaption>
</figure>

## 二、核心机制

- **Connection ID**：连接身份与地址解耦；
- **独立流控**：每流与连接级双层窗口；
- **Packet Number 单调递增**：重传包用新编号，避免 TCP 重传歧义；
- **内置 TLS 1.3**：握手与传输层结合；
- **连接迁移**：换网络后继续用同一连接。

## 三、0-RTT 与重放

会话恢复时客户端可在握手完成前发送数据，降低延迟。但 0-RTT 数据可能被重放，只适合幂等请求。

> [!CAUTION] 不要对非幂等操作启用 0-RTT
> 支付、下单类请求被重放会造成重复副作用。

## 四、部署现实

- UDP 443 可能被防火墙限制；
- 运营商可能对 UDP 限速；
- 负载均衡要识别 Connection ID 而不是五元组；
- 观测工具需要支持 QUIC 解密或依赖服务端指标。

## 例子：观察 HTTP/3

```bash
# 确认协商上了 HTTP/3
curl -v --http3 https://example.com/ 2>&1 | grep -E 'ALPN|HTTP/3'

# 看服务端有没有广告 HTTP/3
curl -sI https://example.com/ | grep -i alt-svc
# alt-svc: h3=":443"; ma=86400
```

**`Alt-Svc` 是 HTTP/3 的发现机制**：第一次仍然走 HTTP/2，服务端在响应头里说「我也支持 h3，端口 443，记住 24 小时」，浏览器下次才用 QUIC 连。所以**第一次访问永远不是 HTTP/3**。

抓包看到的样子和 TCP 完全不同：

```text
IP A.51234 > B.443: UDP, length 1252      ← Initial 包，里面是 TLS ClientHello
IP B.443 > A.51234: UDP, length 1252      ← 服务端的握手
IP A.51234 > B.443: UDP, length 1200      ← 已经可以带数据了
```

**没有三次握手，因为传输层握手和 TLS 握手合并了。** 这就是 QUIC 比「TCP + TLS 1.3」少一个 RTT 的来源。

那个 1252 字节也不是随便定的：

```text
IPv6 最小 MTU 1280
减 IPv6 头 40 + UDP 头 8 = 1232
QUIC 规范要求 Initial 包至少 1200 字节（防放大攻击）
实现上常见 1200 到 1252
```

**「至少 1200」是为了防反射放大**：要求客户端的第一个包足够大，服务端的响应就不会比请求大太多，攻击者没法拿它当放大器。**这是把安全要求直接写进了包大小**，很少见但很有效。

## 深化：观测是新挑战

- 传统中间设备看不到 TLS 内部，QUIC 加密范围更大。
- 服务端指标（RTT、丢包、流数）比抓包更实用。
- Wireshark 可用 SSLKEYLOGFILE 解密调试，但生产要谨慎处理密钥。

> [!TIP] 回退机制很重要
> 企业网络若封 UDP，客户端应回退 HTTP/2 over TCP。

## 进阶：丢包恢复的差异

QUIC 相对 TCP 最实在的改进，是队头阻塞的范围：

<figure class="fig">
<svg viewBox="0 0 760 282" class="dg" role="img" aria-label="图 3：一个包丢失时 TCP 与 QUIC 受影响的流数量不同">
<text class="th" x="380" y="28" text-anchor="middle">丢一个包，卡住几条流</text>
<rect class="bg" x="30" y="52" width="330" height="150" rx="10"/>
<text class="th" x="195" y="74" text-anchor="middle">HTTP/2 跑在 TCP 上</text>
<text class="ts" x="195" y="104" text-anchor="middle">多条流复用一个 TCP 字节流</text>
<text class="ts" x="195" y="128" text-anchor="middle">丢一个包，TCP 要按序交付</text>
<text class="ts" x="195" y="152" text-anchor="middle">所有流一起等那次重传</text>
<text class="ta" x="195" y="180" text-anchor="middle">50 条流全卡一个 RTT</text>
<rect class="bg" x="400" y="52" width="330" height="150" rx="10"/>
<text class="th" x="565" y="74" text-anchor="middle">HTTP/3 跑在 QUIC 上</text>
<text class="ts" x="565" y="104" text-anchor="middle">每条流独立编号和确认</text>
<text class="ts" x="565" y="128" text-anchor="middle">丢的包只属于某一条流</text>
<text class="ts" x="565" y="152" text-anchor="middle">其余流照常交付</text>
<text class="ta" x="565" y="180" text-anchor="middle">只有 1 条流卡住</text>
<text class="ta" x="380" y="226" text-anchor="middle">丢包率越高，这个差别越明显，弱网下尤其</text>
<rect class="bg" x="40" y="240" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="257" text-anchor="middle" dominant-baseline="middle">TCP 的「按序交付」是优点，但在多路复用下变成了负担</text>
</svg>
<figcaption>图 3：问题不在 TCP 做错了什么，在于它的保证比 HTTP/2 需要的更强</figcaption>
</figure>

**这是一个很典型的「抽象泄漏」**：HTTP/2 想要的是「多条独立的流」，而 TCP 提供的是「一条有序的字节流」。把前者架在后者上，TCP 的有序性就变成了跨流的强制同步。

算一下影响有多大：

```text
丢包率 1%，一个页面 50 个资源
HTTP/2：任何一个包丢了，全部 50 条流等一个 RTT
        50 个资源平均分 100 个包，丢 1 个的概率很高
HTTP/3：只有那一条流的那个资源晚到
```

弱网（丢包 2% 到 5%）下，实测首屏时间能差三四成。而在丢包接近 0 的内网里，两者几乎没区别——**这也是 HTTP/3 在公网 CDN 上收益明显、在机房内部收益很小的原因**。

QUIC 还顺带解决了另外两件事：

- **连接迁移。** 连接身份是 Connection ID 而不是五元组，手机从 WiFi 切蜂窝、IP 变了，连接不断。TCP 做不到这一点。
- **拥塞控制在用户态。** 换算法不用等内核升级，服务端自己就能部署新算法。代价是 CPU 开销比内核态 TCP 高一截——**这是 QUIC 目前最主要的成本**。

## 常见坑

1. 对非幂等请求使用 0-RTT
2. 按五元组做 QUIC 负载均衡
3. 认为 QUIC 不需要拥塞控制
4. 忽略 UDP 被限速的风险
5. 用 TCP 重传逻辑理解 QUIC 包号

## 自测题

> [!QUESTION] QUIC 如何解决 TCP 队头阻塞？
> 每个流独立可靠传输与流控，一个流丢包不会阻塞同一连接上的其他流。

> [!QUESTION] Connection ID 的作用是什么？
> 把连接身份与 IP/端口解耦，使网络切换后连接仍能迁移。

> [!QUESTION] 0-RTT 的风险是什么？
> 握手前的数据可能被攻击者重放，因此只适合幂等请求。

> [!QUESTION] QUIC 部署中常见的网络问题是什么？
> UDP 443 被防火墙限制、运营商对 UDP 限速，以及负载均衡不识别 Connection ID。
