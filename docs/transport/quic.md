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
<svg viewBox="0 0 760 250" class="dg" role="img" aria-label="图 2：建连往返次数对比，QUIC 把传输握手与 TLS 握手合并">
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
<figcaption>图 2：省下的 RTT 在高延迟链路上最明显，跨地域尤其值</figcaption>
</figure>

跨地域场景收益最明显：RTT 50 ms 时，TCP + TLS 1.2 光握手就要 150 ms，而 QUIC 只要 50 ms。对首屏加载这种"一次性"开销，省下的 100 ms 是实打实的。

> [!NOTE] 同机房场景收益很小
> RTT 只有零点几毫秒时，省两个 RTT 等于省 1 ms，完全看不出来。QUIC 的价值随 RTT 线性放大，所以它是**面向公网和移动网络**的优化，不是通用加速。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：QUIC 把可靠流、加密与连接管理放在 UDP 之上">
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
<figcaption>图 1：QUIC 把可靠流、加密与连接管理放在 UDP 之上</figcaption>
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
curl --http3 -v https://example.com 2>&1 | grep -i "quic\|http/3"
# 或浏览器 DevTools Network 列查看 Protocol: h3
```

若看不到 h3，先确认服务端开启 QUIC、客户端支持，并确认 UDP 443 可达。

## 深化：观测是新挑战

- 传统中间设备看不到 TLS 内部，QUIC 加密范围更大。
- 服务端指标（RTT、丢包、流数）比抓包更实用。
- Wireshark 可用 SSLKEYLOGFILE 解密调试，但生产要谨慎处理密钥。

> [!TIP] 回退机制很重要
> 企业网络若封 UDP，客户端应回退 HTTP/2 over TCP。

## 进阶：丢包恢复的差异

TCP 用序号标识数据，重传包的序号与原始包相同，于是产生「重传歧义」：收到 ACK 时无法判断它确认的是原始包还是重传包，RTT 样本因此不可靠（TCP 的应对是 Karn 算法——直接丢弃重传报文的 RTT 样本）。

QUIC 使用单调递增的 Packet Number，重传数据放在新包里，并保留原 Frame 的流偏移。这样接收端能准确区分原始传输与重传，RTT 估计更可靠。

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
