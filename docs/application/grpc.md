---
level: 深入
tags: [gRPC, HTTP2, Protobuf, 流控, 截止时间]
summary: gRPC 的传输基础：HTTP/2 流与帧、Protobuf 序列化、截止时间与取消传播，以及为什么重试必须幂等。
---

# gRPC 与 HTTP/2 流控

> [!ABSTRACT] 一句话版本
> - gRPC 把 RPC 映射到 HTTP/2 流：一元调用占用一个流，流式调用长期占用流。
> - HTTP/2 有连接级与流级窗口，接收慢会反压发送方。
> - Deadline 与 Cancel 必须端到端传播，否则服务端会继续做无用功。

## 一、调用映射

| 调用类型 | HTTP/2 表现 |
| --- | --- |
| Unary | 一个请求帧 + 一个响应帧 |
| Server streaming | 一个请求，多个响应帧 |
| Client streaming | 多个请求帧，一个响应 |
| Bidirectional | 双方持续发送帧 |

路径形如 `/package.Service/Method`，metadata 对应 HTTP/2 header。

<figure class="fig">
<svg viewBox="0 0 760 250" class="dg" role="img" aria-label="图 1：gRPC 的四种调用模式，都承载在 HTTP/2 的流上">
<text class="th" x="380" y="34" text-anchor="middle">四种调用模式，都跑在 HTTP/2 的流上</text>
<rect class="b1" x="40" y="56" width="330" height="60" rx="9"/>
<text class="tb" x="205" y="76" text-anchor="middle" dominant-baseline="middle">一元 Unary</text>
<text class="ts" x="205" y="96" text-anchor="middle" dominant-baseline="middle">请求 1 → 响应 1</text>
<rect class="b2" x="390" y="56" width="330" height="60" rx="9"/>
<text class="tb" x="555" y="76" text-anchor="middle" dominant-baseline="middle">服务端流</text>
<text class="ts" x="555" y="96" text-anchor="middle" dominant-baseline="middle">请求 1 → 响应 N</text>
<rect class="b3" x="40" y="128" width="330" height="60" rx="9"/>
<text class="tb" x="205" y="148" text-anchor="middle" dominant-baseline="middle">客户端流</text>
<text class="ts" x="205" y="168" text-anchor="middle" dominant-baseline="middle">请求 N → 响应 1</text>
<rect class="b5" x="390" y="128" width="330" height="60" rx="9"/>
<text class="tb" x="555" y="148" text-anchor="middle" dominant-baseline="middle">双向流</text>
<text class="ts" x="555" y="168" text-anchor="middle" dominant-baseline="middle">请求 N ↔ 响应 N，互不等待</text>
<rect class="bg" x="40" y="200" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="217" text-anchor="middle" dominant-baseline="middle">每次调用占用一个 HTTP/2 流，所以并发不受 TCP 连接数限制</text>
</svg>
<figcaption>图 1：四种模式的差别只在"哪一侧可以发多条消息"</figcaption>
</figure>

四种模式的差别只在「哪一侧可以发多条消息」。**每次调用占用一个 HTTP/2 流**，所以并发数不受 TCP 连接数限制——这正是 gRPC 不需要像 HTTP/1.1 那样开连接池的原因。

> [!NOTE] 一条连接也有上限
> HTTP/2 的 `SETTINGS_MAX_CONCURRENT_STREAMS` 限制了同时活跃的流数（服务端常见 100～250）。高并发客户端仍需要多条连接，只是数量级比 HTTP/1.1 小得多。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 2：gRPC 调用映射为 HTTP/2 流，Deadline 贯穿两端">
<text class="ts" x="380" y="24" text-anchor="middle">gRPC 依赖 HTTP/2，不只是 Protobuf</text>
<rect class="b1" x="25" y="66" width="125" height="44" rx="9"/>
<rect class="b2" x="175" y="66" width="125" height="44" rx="9"/>
<rect class="b3" x="325" y="66" width="125" height="44" rx="9"/>
<rect class="b5" x="475" y="66" width="125" height="44" rx="9"/>
<rect class="b1" x="625" y="66" width="110" height="44" rx="9"/>
<line class="l" x1="150" y1="88" x2="175" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="300" y1="88" x2="325" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="450" y1="88" x2="475" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="600" y1="88" x2="625" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="87" y="79" text-anchor="middle" dominant-baseline="middle">客户端 Stub</text>
<text class="ts" x="87" y="98" text-anchor="middle" dominant-baseline="middle">生成请求</text>
<text class="ts" x="237" y="79" text-anchor="middle" dominant-baseline="middle">HTTP/2 流</text>
<text class="ts" x="237" y="98" text-anchor="middle" dominant-baseline="middle">帧与窗口</text>
<text class="ts" x="387" y="79" text-anchor="middle" dominant-baseline="middle">服务端</text>
<text class="ts" x="387" y="98" text-anchor="middle" dominant-baseline="middle">处理 RPC</text>
<text class="ts" x="537" y="79" text-anchor="middle" dominant-baseline="middle">Deadline</text>
<text class="ts" x="537" y="98" text-anchor="middle" dominant-baseline="middle">取消传播</text>
<text class="ts" x="680" y="79" text-anchor="middle" dominant-baseline="middle">响应</text>
<text class="ts" x="680" y="98" text-anchor="middle" dominant-baseline="middle">流式/一元</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">流级窗口 · 取消传播 · 幂等重试</text>
</svg>
<figcaption>图 2：gRPC 调用映射为 HTTP/2 流，Deadline 贯穿两端</figcaption>
</figure>

## 二、流控与背压

HTTP/2 的 `WINDOW_UPDATE` 控制发送窗口。gRPC 客户端接收慢时，窗口不更新，服务端发送会被阻塞。

> [!NOTE] 应用级背压
> gRPC 库通常会把流控映射到应用层背压；业务 handler 要正确处理取消，否则消息会在缓冲区堆积。

## 三、Deadline 与取消

Deadline 随 metadata 传播到服务端；超时后客户端取消流，服务端应收到 cancel 信号并停止处理。

如果服务端忽略取消，计算与数据库查询仍会继续，浪费资源。

## 四、重试与幂等

gRPC 的重试策略由 service config 定义。安全重试需要：

- 请求带幂等键；
- 服务端去重；
- 服务端明确声明哪些状态码可重试。

不能对所有非幂等方法盲目重试。

## 例子：查看 gRPC 调用链

gRPC 跑在 HTTP/2 上，所以可以直接用 HTTP/2 的工具看：

```bash
# 列出服务（需要服务端开了反射）
grpcurl -plaintext localhost:50051 list

# 调一次，看完整的请求与响应
grpcurl -plaintext -d '{"id":"1024"}' \
  localhost:50051 order.OrderService/GetOrder

# 抓包看 HTTP/2 帧（明文时）
tcpdump -ni any port 50051 -X
```

一次 gRPC 调用在 HTTP/2 上的样子：

```text
HEADERS 帧
  :method POST
  :path /order.OrderService/GetOrder
  content-type application/grpc
DATA 帧
  [1 字节压缩标志][4 字节长度][protobuf 消息体]
HEADERS 帧（trailer）
  grpc-status: 0
  grpc-message:
```

**三个和普通 HTTP 不一样的地方：**

- **状态码在 trailer 里，不在 header 里。** HTTP 的 `:status` 永远是 200，真正的结果在最后那个 `grpc-status`。所以**只看 HTTP 状态码监控 gRPC，会把所有失败都统计成成功**——这是接入监控时最常见的错误。
- **消息体是 protobuf，不可读。** 要看内容必须有 `.proto` 文件，或者开服务端反射让 `grpcurl` 自己拉。
- **那 5 字节的前缀是 gRPC 自己加的分帧。** 因为 HTTP/2 的 DATA 帧边界和消息边界不一定对齐，需要显式长度。

流式调用在抓包里也很好认：

```text
一元调用     一个请求 HEADERS + 一个 DATA + trailer
服务端流式   一个请求，多个响应 DATA 帧，最后才 trailer
双向流式     两个方向的 DATA 帧交错出现，连接长期保持
```

**最后一种在排查时最麻烦**，因为一条连接上可能同时有几十个流在跑——`-X` 抓出来是混在一起的，要靠 HTTP/2 的 Stream ID 才能分开。

## 深化：流式调用的状态管理

- 长流要处理半关闭与错误终止；任一端异常都会结束整个流。
- 心跳或 keepalive 防止空闲连接被代理断开。
- 背压处理不当会导致内存暴涨，应监控队列长度。

> [!TIP] Protobuf 兼容性
> 字段编号不可复用，删除字段要 reserved；这与协议设计中的字段编号兼容原则一致。

## 进阶：负载与连接管理

gRPC 用长连接 + 多路复用，这让四层负载均衡失效：

<figure class="fig">
<svg viewBox="0 0 760 282" class="dg" role="img" aria-label="图 3：四层负载均衡下 gRPC 长连接导致后端负载不均">
<text class="th" x="380" y="28" text-anchor="middle">连接只建一次，之后请求再多也不换后端</text>
<rect class="b1" x="30" y="66" width="140" height="40" rx="8"/>
<text class="ts" x="100" y="86" text-anchor="middle" dominant-baseline="middle">客户端</text>
<line class="l" x1="170" y1="86" x2="198" y2="86" marker-end="url(#arr)"/>
<rect class="b3" x="200" y="66" width="160" height="40" rx="8"/>
<text class="ts" x="280" y="86" text-anchor="middle" dominant-baseline="middle">四层负载均衡</text>
<line class="la" x1="360" y1="86" x2="458" y2="76" marker-end="url(#arr-a)"/>
<rect class="b4" x="460" y="56" width="140" height="40" rx="8"/>
<text class="ts" x="530" y="76" text-anchor="middle" dominant-baseline="middle">后端 1</text>
<text class="ta" x="660" y="76" text-anchor="middle">全部流量</text>
<rect class="bg" x="460" y="106" width="140" height="36" rx="8"/>
<text class="ts" x="530" y="124" text-anchor="middle" dominant-baseline="middle">后端 2</text>
<text class="ts" x="650" y="124" text-anchor="middle">闲着</text>
<rect class="bg" x="460" y="150" width="140" height="36" rx="8"/>
<text class="ts" x="530" y="168" text-anchor="middle" dominant-baseline="middle">后端 3</text>
<text class="ts" x="650" y="168" text-anchor="middle">闲着</text>
<text class="ta" x="380" y="216" text-anchor="middle">四层只在建连时选一次后端，而这条连接可能跑一整天</text>
<rect class="bg" x="40" y="230" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="248" text-anchor="middle" dominant-baseline="middle">HTTP/1.1 短连接时四层够用，因为每个请求都是一次新选择</text>
<text class="ts" x="380" y="266" text-anchor="middle" dominant-baseline="middle">换成长连接多路复用，同一个机制就彻底失效了</text>
</svg>
<figcaption>图 3：问题不是负载均衡器坏了，是它的工作粒度和协议对不上了</figcaption>
</figure>

三种解法，复杂度递增：

**一、七层负载均衡。** 代理理解 HTTP/2，按**请求**而不是按连接分发。Envoy、Nginx（配 `grpc_pass`）都能做。代价是代理要解析和重组 HTTP/2 帧，CPU 开销明显，而且多一跳延迟。

**二、客户端负载均衡。** 客户端自己拿到后端列表（通过服务发现），和每个后端各建一条连接，自己按轮询或最少请求数挑。gRPC 官方的 `round_robin` 策略就是这个。

```text
优点：没有中间代理，延迟最低
缺点：客户端要能拿到后端列表，要处理后端上下线
      每个客户端都和所有后端建连，连接数是 M × N
```

**三、服务网格。** 本质是第二种的变体——把客户端负载均衡挪到 sidecar 里，应用无感知。

**还有一个常被忽略的兜底：连接最大存活时间。**

```text
服务端设置 MAX_CONNECTION_AGE，比如 30 分钟
到期后发 GOAWAY，客户端平滑重连
→ 每隔 30 分钟，负载就重新分布一次
```

**这一条很便宜，而且对扩容特别有用**：新加的后端不用等客户端重启，半小时内自然会分到流量。不配的话，扩容出来的实例可能永远是空的。

## 常见坑

1. 忽略 Deadline 传播
2. 对所有 RPC 盲目重试
3. 流式 handler 不处理背压
4. 把 HTTP/1.1 代理直接接 gRPC
5. 复用已删除的 Protobuf 字段编号

## 自测题

> [!QUESTION] gRPC 如何映射到 HTTP/2？
> RPC 映射为 HTTP/2 流，metadata 是 header，一元/流式调用决定帧的数量与方向。

> [!QUESTION] HTTP/2 流控对 gRPC 有什么影响？
> 窗口不足会阻塞发送，形成背压；应用要正确处理取消，避免消息堆积。

> [!QUESTION] Deadline 为什么要传播到服务端？
> 让服务端在客户端放弃后停止计算与查询，避免资源浪费。

> [!QUESTION] gRPC 重试的前提是什么？
> 请求幂等、服务端去重，且只对明确可重试的状态码重试。
