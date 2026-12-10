---
level: 进阶
tags: [HTTP, HTTP2, 队头阻塞, 多路复用, 缓存]
summary: HTTP/1.1 与 HTTP/2：连接复用、队头阻塞、二进制帧与多路复用，以及缓存头部的正确用法。
---

# HTTP/1.1 与 HTTP/2

> [!ABSTRACT] 一句话版本
> - HTTP/1.1 用文本协议与长连接；管线化因队头阻塞基本没被用好。
> - HTTP/2 用二进制帧与流 ID 实现多路复用，但仍受 TCP 队头阻塞影响。
> - 缓存头决定内容能被缓存多久、由谁缓存，是性能与正确性的交汇点。

## 一、HTTP/1.1 的瓶颈

- 每域名浏览器连接数有限（常见 6 个）；
- 管线化要求响应严格按序，前一个慢会堵住后面；
- 头部重复且未压缩，小请求开销大。

于是出现域名分片、资源合并等「变通方案」。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：HTTP/2 解决了应用层队头阻塞，但 TCP 层的队头阻塞仍在">
<text class="ts" x="380" y="24" text-anchor="middle">HTTP/2 把多个请求放进一条连接</text>
<rect class="b1" x="25" y="66" width="130" height="44" rx="9"/>
<rect class="b2" x="180" y="66" width="130" height="44" rx="9"/>
<rect class="b3" x="335" y="66" width="130" height="44" rx="9"/>
<rect class="b5" x="490" y="66" width="120" height="44" rx="9"/>
<rect class="b1" x="635" y="66" width="100" height="44" rx="9"/>
<line class="l" x1="155" y1="88" x2="180" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="310" y1="88" x2="335" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="465" y1="88" x2="490" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="610" y1="88" x2="635" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="90" y="79" text-anchor="middle" dominant-baseline="middle">HTTP/1.1</text>
<text class="ts" x="90" y="98" text-anchor="middle" dominant-baseline="middle">单连接串行</text>
<text class="ts" x="245" y="79" text-anchor="middle" dominant-baseline="middle">连接数限制</text>
<text class="ts" x="245" y="98" text-anchor="middle" dominant-baseline="middle">每域名 6 条</text>
<text class="ts" x="400" y="79" text-anchor="middle" dominant-baseline="middle">HTTP/2 帧</text>
<text class="ts" x="400" y="98" text-anchor="middle" dominant-baseline="middle">流 ID 标记</text>
<text class="ts" x="550" y="79" text-anchor="middle" dominant-baseline="middle">多路复用</text>
<text class="ts" x="550" y="98" text-anchor="middle" dominant-baseline="middle">交错发送</text>
<text class="ts" x="685" y="79" text-anchor="middle" dominant-baseline="middle">TCP 层</text>
<text class="ts" x="685" y="98" text-anchor="middle" dominant-baseline="middle">仍可能 HOL</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">二进制帧 · HPACK · 流 ID · TCP HOL 依旧存在</text>
</svg>
<figcaption>图 1：HTTP/2 解决了应用层队头阻塞，但 TCP 层的队头阻塞仍在</figcaption>
</figure>

## 二、HTTP/2 的关键机制

- **二进制帧**：LEN / TYPE / FLAGS / STREAM ID / 载荷；
- **多路复用**：同一连接上多个流交错发送；
- **HPACK**：压缩头部；
- **服务器推送**：可主动发资源（实际使用有限）。

<figure class="fig">
<svg viewBox="0 0 760 260" class="dg" role="img" aria-label="图 2：HTTP/1.1 串行、HTTP/2 多路复用、HTTP/3 独立流的队头阻塞差异">
<text class="ts" x="40" y="58" dominant-baseline="middle">HTTP/1.1</text>
<rect class="b1" x="150" y="40" width="130" height="30" rx="7"/>
<text class="ts" x="215" y="55" text-anchor="middle" dominant-baseline="middle">请求 1</text>
<rect class="b1" x="290" y="40" width="130" height="30" rx="7"/>
<text class="ts" x="355" y="55" text-anchor="middle" dominant-baseline="middle">请求 2</text>
<rect class="b1" x="430" y="40" width="130" height="30" rx="7"/>
<text class="ts" x="495" y="55" text-anchor="middle" dominant-baseline="middle">请求 3</text>
<text class="ts" x="575" y="55" dominant-baseline="middle">串行，前一个堵后面</text>
<text class="ts" x="40" y="116" dominant-baseline="middle">HTTP/2</text>
<rect class="bg" x="150" y="96" width="410" height="40" rx="8"/>
<rect class="b2" x="160" y="104" width="120" height="24" rx="6"/>
<text class="ts" x="220" y="116" text-anchor="middle" dominant-baseline="middle">流 1</text>
<rect class="b2" x="290" y="104" width="120" height="24" rx="6"/>
<text class="ts" x="350" y="116" text-anchor="middle" dominant-baseline="middle">流 2</text>
<rect class="b2" x="420" y="104" width="130" height="24" rx="6"/>
<text class="ts" x="485" y="116" text-anchor="middle" dominant-baseline="middle">流 3</text>
<text class="ts" x="575" y="116" dominant-baseline="middle">一条 TCP，丢包全堵</text>
<text class="ts" x="40" y="171" dominant-baseline="middle">HTTP/3</text>
<rect class="b3" x="150" y="156" width="130" height="30" rx="7"/>
<text class="ts" x="215" y="171" text-anchor="middle" dominant-baseline="middle">流 1</text>
<rect class="b3" x="290" y="156" width="130" height="30" rx="7"/>
<text class="ts" x="355" y="171" text-anchor="middle" dominant-baseline="middle">流 2</text>
<rect class="b4" x="430" y="156" width="130" height="30" rx="7"/>
<text class="ts" x="495" y="171" text-anchor="middle" dominant-baseline="middle">流 3 丢包</text>
<text class="ts" x="575" y="171" dominant-baseline="middle">只堵自己那条流</text>
<rect class="bg" x="40" y="200" width="680" height="46" rx="9"/>
<text class="ts" x="380" y="218" text-anchor="middle" dominant-baseline="middle">HTTP/2 解决的是应用层队头阻塞，TCP 层的依然存在</text>
<text class="ts" x="380" y="238" text-anchor="middle" dominant-baseline="middle">QUIC 让每条流独立重传，这才是 HTTP/3 的核心</text>
</svg>
<figcaption>图 2：队头阻塞被搬了一层，直到 HTTP/3 才真正消除</figcaption>
</figure>

> [!NOTE] HTTP/2 仍有队头阻塞，只是换了一层
> HTTP/1.1 的阻塞在**请求级**：一条连接上前一个响应没回完，后面排队。HTTP/2 用流解决了它。
> 但多个流跑在**同一条 TCP 连接**上，而 TCP 保证字节流有序——某个流丢了一个包，其他流已经到达的数据也要跟着等。所以丢包率高的网络上，HTTP/2 有时反而不如多条 HTTP/1.1 连接。
> HTTP/3 把传输层换成 QUIC，每条流独立重传，才真正消除了这一层。

## 三、缓存头部

| 头部 | 作用 |
| --- | --- |
| `Cache-Control: max-age=3600` | 浏览器/CDN 缓存时长 |
| `ETag` / `If-None-Match` | 条件请求，命中返回 304 |
| `Last-Modified` | 时间维度校验 |
| `no-cache` | 需校验后才能用缓存 |
| `no-store` | 完全不缓存 |

`no-cache` 不等于 `no-store`，这是常见误解。

## 四、状态码与幂等

GET/HEAD/OPTIONS 是安全且幂等的；PUT/DELETE 幂等但不安全；POST 通常既不安全也不幂等。

重试策略应基于方法与状态码，不能对所有请求一刀切重发。

## 例子：条件请求

浏览器第二次请求同一个资源时，带上条件头就能省掉整个响应体：

```text
第一次响应
  HTTP/1.1 200 OK
  ETag: "33a64df5"
  Last-Modified: Wed, 01 Jan 2025 10:00:00 GMT
  Cache-Control: max-age=60
  Content-Length: 148293

第二次请求（60 秒后，缓存已过期）
  GET /app.js HTTP/1.1
  If-None-Match: "33a64df5"

第二次响应
  HTTP/1.1 304 Not Modified
  Content-Length: 0          ← 省掉了 148 KB
```

**省下的是流量，但没省下往返。** 304 仍然要一个完整的 RTT。所以三种缓存策略的实际效果差别很大：

| 策略 | 第二次请求 | 耗时（RTT 50 ms） |
| --- | --- | --- |
| 无缓存头 | 完整下载 148 KB | 50 ms + 传输时间 |
| `max-age` 未过期 | **不发请求** | **0 ms** |
| `max-age` 过期 + ETag | 发请求，收 304 | 50 ms |

**第二行才是真正的优化。** 所以静态资源的正确做法是：

```text
带哈希的文件名（app.33a64df5.js）
  → Cache-Control: max-age=31536000, immutable
  → 一年内永远不再请求，内容变了文件名也变

HTML 入口文件
  → Cache-Control: no-cache
  → 每次都验证，但通常拿到 304，只花一个 RTT
```

`no-cache` 这个名字很有误导性：**它不是「不缓存」，是「缓存了但每次都要验证」**。真正的不缓存是 `no-store`。

两个配合起来，一次回访的开销就是：一个 304（HTML）加零个请求（所有静态资源）——**而不是几十个 304**。

## 深化：域名分片在 HTTP/2 下是反模式

- HTTP/2 鼓励单连接多路复用，拆域名会增加 DNS/TLS 成本。
- 资源合并也要重新评估：小文件多路复用的代价更低。
- 缓存失效策略比「打包成一个大文件」更影响体验。

> [!TIP] 看协议版本要抓包
> 浏览器 DevTools 的 Protocol 列能快速确认 h2 / http/1.1。

## 进阶：HPACK 与动态表

HTTP/2 的头部压缩省掉的量，比大多数人估计的多：

<figure class="fig">
<svg viewBox="0 0 760 272" class="dg" role="img" aria-label="图 3：HTTP 头部在多次请求中被动态表压缩的效果">
<text class="th" x="380" y="28" text-anchor="middle">同样的头，发第二次只要几个字节</text>
<text class="ts" x="24" y="76" dominant-baseline="middle">HTTP/1.1 每次</text>
<rect class="b4" x="190" y="62" width="500" height="28" rx="5"/>
<text class="ts" x="440" y="76" text-anchor="middle" dominant-baseline="middle">约 800 字节，Cookie 和 User-Agent 每次重发</text>
<text class="ts" x="24" y="112" dominant-baseline="middle">HTTP/2 第一次</text>
<rect class="b3" x="190" y="98" width="300" height="28" rx="5"/>
<text class="ts" x="340" y="112" text-anchor="middle" dominant-baseline="middle">约 480 字节，静态表加哈夫曼编码</text>
<text class="ts" x="24" y="148" dominant-baseline="middle">HTTP/2 之后每次</text>
<rect class="b2" x="190" y="134" width="30" height="28" rx="5"/>
<text class="ts" x="232" y="148" dominant-baseline="middle">约 20 字节，只发索引号</text>
<text class="ta" x="380" y="186" text-anchor="middle">一个页面上百个请求，省下的是几十 KB 的上行流量</text>
<rect class="bg" x="40" y="200" width="680" height="56" rx="9"/>
<text class="ts" x="380" y="218" text-anchor="middle" dominant-baseline="middle">上行带宽通常比下行小得多，这几十 KB 的影响被低估了</text>
<text class="ts" x="380" y="240" text-anchor="middle" dominant-baseline="middle">代价：两端要各维护一份动态表，而且必须严格同步</text>
</svg>
<figcaption>图 3：第三行那个 20 字节里，大部分是索引号而不是内容</figcaption>
</figure>

HPACK 的三层机制叠在一起：

```text
静态表      61 个预定义的常见头，比如 :method GET 就是索引 2
动态表      本连接出现过的头，按出现顺序编号，双方各存一份
哈夫曼编码  对确实要传的字面值做压缩，中文和长 URL 上效果明显
```

**动态表必须严格同步，这带来一个重要约束：HPACK 的状态是连接级的。** 所以：

- **连接断了，压缩状态全部丢失**，重连后第一批请求又要发完整头部。这是「连接复用」在 HTTP/2 下更重要的原因之一。
- **中间代理如果要改头部，必须完整解压再重新压缩**，不能像 HTTP/1.1 那样直接改一行文本。这让七层代理的开销变大了。

**HTTP/3 换成了 QPACK，原因正在这里。** QUIC 的多个流之间不保证顺序，而 HPACK 要求严格按序更新动态表——顺序乱了两边的表就对不上。QPACK 把动态表的更新放到独立的单向流上，并允许请求流「引用还未确认的表项时降级为字面值」，**用一点压缩率换来了不被队头阻塞**。

这是个很典型的取舍：**上层协议换了底层，原来的优化就得跟着重新设计**。

## 常见坑

1. 认为 HTTP/2 完全没有队头阻塞
2. 把 no-cache 当 no-store 用
3. 对非幂等 POST 盲目重试
4. HTTP/2 时代仍做大量域名分片
5. 忽略 CDN 对缓存头的影响

## 自测题

> [!QUESTION] HTTP/1.1 的主要瓶颈是什么？
> 连接数受限、管线化队头阻塞与重复未压缩头部。

> [!QUESTION] HTTP/2 如何解决多路复用？
> 把请求/响应拆成带流 ID 的二进制帧，在同一连接上交错传输。

> [!QUESTION] no-cache 与 no-store 有什么区别？
> no-cache 允许缓存但使用前必须校验；no-store 完全禁止存储。

> [!QUESTION] HTTP/2 为什么仍有队头阻塞？
> 它复用一条 TCP 连接，TCP 保证字节流有序，丢包会阻塞该连接上的所有流。
