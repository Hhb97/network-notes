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
<svg viewBox="0 0 760 250" class="dg" role="img" aria-label="图 2：gRPC 的四种调用模式，都承载在 HTTP/2 的流上">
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
<figcaption>图 2：四种模式的差别只在"哪一侧可以发多条消息"</figcaption>
</figure>

四种模式的差别只在「哪一侧可以发多条消息」。**每次调用占用一个 HTTP/2 流**，所以并发数不受 TCP 连接数限制——这正是 gRPC 不需要像 HTTP/1.1 那样开连接池的原因。

> [!NOTE] 一条连接也有上限
> HTTP/2 的 `SETTINGS_MAX_CONCURRENT_STREAMS` 限制了同时活跃的流数（服务端常见 100～250）。高并发客户端仍需要多条连接，只是数量级比 HTTP/1.1 小得多。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：gRPC 调用映射为 HTTP/2 流，Deadline 贯穿两端">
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
<figcaption>图 1：gRPC 调用映射为 HTTP/2 流，Deadline 贯穿两端</figcaption>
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

```bash
grpcurl -plaintext -d '{"name":"world"}' localhost:50051 helloworld.Greeter/SayHello

# 开启 Envoy gRPC 访问日志后可见：
# duration=35ms status=OK method=/helloworld.Greeter/SayHello
```

## 深化：流式调用的状态管理

- 长流要处理半关闭与错误终止；任一端异常都会结束整个流。
- 心跳或 keepalive 防止空闲连接被代理断开。
- 背压处理不当会导致内存暴涨，应监控队列长度。

> [!TIP] Protobuf 兼容性
> 字段编号不可复用，删除字段要 reserved；这与协议设计中的字段编号兼容原则一致。

## 进阶：负载与连接管理

gRPC 客户端通常维护长连接与连接池，HTTP/2 多路复用让单连接承载大量并发流。

注意：

- 单个连接的流上限要与应用并发匹配；
- 负载均衡若按连接分发，会导致流量倾斜，最好按请求或流感知；
- 连接漂移时，长流会中断，需要客户端重连与续传策略。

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
