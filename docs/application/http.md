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

```bash
curl -I https://example.com/app.js
# ETag: "abc123"
# Cache-Control: public, max-age=3600

curl -H 'If-None-Match: "abc123"' -I https://example.com/app.js
# HTTP/2 304
```

## 深化：域名分片在 HTTP/2 下是反模式

- HTTP/2 鼓励单连接多路复用，拆域名会增加 DNS/TLS 成本。
- 资源合并也要重新评估：小文件多路复用的代价更低。
- 缓存失效策略比「打包成一个大文件」更影响体验。

> [!TIP] 看协议版本要抓包
> 浏览器 DevTools 的 Protocol 列能快速确认 h2 / http/1.1。

## 进阶：HPACK 与动态表

HPACK 通过静态表、动态表与哈夫曼编码压缩头部。动态表在连接上维护，跨请求复用相同头字段。

- 大量唯一头部（如带随机 token）会污染动态表，反而降低压缩率；
- 连接复用率越高，HPACK 收益越大；
- HTTP/3 的 QPACK 针对 QUIC 乱序做了适配。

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
