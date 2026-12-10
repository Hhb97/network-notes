---
level: 进阶
tags: [WebSocket, 长连接, 推送, 心跳, 代理]
summary: WebSocket 握手、帧结构与代理兼容：为什么它从 HTTP 升级而来，以及长连接在线上遇到的实际问题。
---

# WebSocket、长连接与推送

> [!ABSTRACT] 一句话版本
> - WebSocket 通过 HTTP Upgrade 建立连接，之后使用独立的二进制帧协议。
> - 连接建立后 TCP 连接长期保持，需要心跳、重连与消息序号。
> - 反向代理必须支持 Upgrade，且要设置合理的读超时。

## 一、握手与升级

```http
GET /ws HTTP/1.1
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Key: ...
Sec-WebSocket-Version: 13
```

服务端返回 `101 Switching Protocols` 后，这条连接不再是 HTTP。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：从 HTTP 升级到 WebSocket 后，连接进入长生命周期">
<text class="ts" x="380" y="24" text-anchor="middle">WebSocket 不是 HTTP 的一种请求</text>
<rect class="b1" x="25" y="66" width="130" height="44" rx="9"/>
<rect class="b2" x="180" y="66" width="130" height="44" rx="9"/>
<rect class="b3" x="335" y="66" width="130" height="44" rx="9"/>
<rect class="b5" x="490" y="66" width="120" height="44" rx="9"/>
<rect class="b1" x="635" y="66" width="100" height="44" rx="9"/>
<line class="l" x1="155" y1="88" x2="180" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="310" y1="88" x2="335" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="465" y1="88" x2="490" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="610" y1="88" x2="635" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="90" y="79" text-anchor="middle" dominant-baseline="middle">HTTP 请求</text>
<text class="ts" x="90" y="98" text-anchor="middle" dominant-baseline="middle">Upgrade 头</text>
<text class="ts" x="245" y="79" text-anchor="middle" dominant-baseline="middle">101</text>
<text class="ts" x="245" y="98" text-anchor="middle" dominant-baseline="middle">切换协议</text>
<text class="ts" x="400" y="79" text-anchor="middle" dominant-baseline="middle">WebSocket 帧</text>
<text class="ts" x="400" y="98" text-anchor="middle" dominant-baseline="middle">文本/二进制</text>
<text class="ts" x="550" y="79" text-anchor="middle" dominant-baseline="middle">心跳</text>
<text class="ts" x="550" y="98" text-anchor="middle" dominant-baseline="middle">Ping/Pong</text>
<text class="ts" x="685" y="79" text-anchor="middle" dominant-baseline="middle">业务</text>
<text class="ts" x="685" y="98" text-anchor="middle" dominant-baseline="middle">推送/消息</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">Upgrade 握手 · 帧掩码 · 心跳与序号</text>
</svg>
<figcaption>图 1：从 HTTP 升级到 WebSocket 后，连接进入长生命周期</figcaption>
</figure>

## 二、帧结构

```text
FIN | RSV | opcode | MASK | payload len | masking key | payload
```

- opcode：0x1 文本、0x2 二进制、0x8 关闭、0x9 Ping；
- 客户端发帧必须掩码，服务端发帧不能掩码。

## 三、线上常见问题

- 代理不支持 `Upgrade`，握手直接失败（返回 200 而不是 101）；
- **反向代理读超时太短**，空闲的长连接被单方面切断；
- NAT 超时导致「假在线」——两端 TCP 状态都是 ESTABLISHED，中间早断了；
- 消息无序号，重连后无法续传，用户看到消息丢失。

<figure class="fig">
<svg viewBox="0 0 760 230" class="dg" role="img" aria-label="图 2：反向代理的读超时会单方面切断空闲的 WebSocket 长连接">
<text class="th" x="380" y="34" text-anchor="middle">最常见的 WebSocket 线上问题：代理读超时</text>
<rect class="b1" x="40" y="60" width="160" height="46" rx="9"/>
<text class="ts" x="120" y="83" text-anchor="middle" dominant-baseline="middle">客户端</text>
<line class="l" x1="200" y1="83" x2="240" y2="83" marker-end="url(#arr)"/>
<rect class="b3" x="240" y="60" width="200" height="46" rx="9"/>
<text class="tb" x="340" y="76" text-anchor="middle" dominant-baseline="middle">反向代理</text>
<text class="tm" x="340" y="96" text-anchor="middle" dominant-baseline="middle">read timeout 60s</text>
<line class="l" x1="440" y1="83" x2="490" y2="83" marker-end="url(#arr)"/>
<rect class="b2" x="490" y="60" width="160" height="46" rx="9"/>
<text class="ts" x="570" y="83" text-anchor="middle" dominant-baseline="middle">应用服务</text>
<line class="la" x1="340" y1="106" x2="340" y2="134" marker-end="url(#arr-a)"/>
<text class="ta" x="340" y="150" text-anchor="middle">60 秒没有数据就断开</text>
<rect class="bg" x="40" y="170" width="680" height="46" rx="9"/>
<text class="ts" x="380" y="188" text-anchor="middle" dominant-baseline="middle">业务空闲期超过 60 秒，代理单方面断开，两端都不知道</text>
<text class="ts" x="380" y="208" text-anchor="middle" dominant-baseline="middle">心跳间隔必须小于代理超时；同时把代理超时配到大于心跳</text>
</svg>
<figcaption>图 2：长连接断在中间，两端的 TCP 状态都还是 ESTABLISHED</figcaption>
</figure>

第二条是最常见的：Nginx 的 `proxy_read_timeout` 默认 60 秒，业务空闲超过这个时长，代理就关掉连接，而**两端的应用都不会立刻知道**。

```nginx
location /ws {
    proxy_pass http://backend;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_read_timeout 300s;        # 要大于心跳间隔
}
```

> [!NOTE] 心跳要双向，且间隔要卡在中间
> 服务端发 Ping、客户端回 Pong，同时客户端自己也要有超时检测。心跳间隔必须**小于**链路上最短的那个超时（代理、NAT、防火墙取最小值），否则等于没配。

## 四、与 HTTP 长轮询比较

| 方式 | 延迟 | 开销 |
| --- | --- | --- |
| 短轮询 | 高 | 大量空请求 |
| 长轮询 | 中 | 每次响应后重建 |
| SSE | 低 | 单向，文本 |
| WebSocket | 低 | 双向，需管理连接 |

选择依据是方向性与连接管理成本。

## 例子：Nginx 最小配置

WebSocket 反向代理最少要四行：

```nginx
location /ws {
    proxy_pass http://backend;
    proxy_http_version 1.1;                    # 必须，默认 1.0 不支持升级
    proxy_set_header Upgrade $http_upgrade;    # 透传升级请求
    proxy_set_header Connection "upgrade";     # 必须是 upgrade
    proxy_read_timeout 3600s;                  # 默认 60 秒，长连接会被切断
}
```

**四行里每一行少了都有具体症状：**

| 少了哪行 | 症状 |
| --- | --- |
| `proxy_http_version 1.1` | 握手直接失败，返回 400 |
| `Upgrade` 头 | 后端收不到升级请求，当成普通 HTTP |
| `Connection "upgrade"` | 同上，而且很多实现会静默降级 |
| **`proxy_read_timeout`** | **握手成功，但连接每 60 秒断一次** |

**最后一行最难查**，因为它不是「连不上」而是「用着用着断了」，而且时间点非常规律——**看到「正好一分钟断一次」就该想到这个默认值**。

握手本身是一次特殊的 HTTP 请求：

```text
GET /ws HTTP/1.1
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==
Sec-WebSocket-Version: 13

HTTP/1.1 101 Switching Protocols
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Accept: s3pPLMBiTxaQ9kYGzzhZRbK+xOo=
```

**101 之后这条 TCP 连接就不再是 HTTP 了**，双方按 WebSocket 帧格式收发。所以之前基于 HTTP 的那些中间件（缓存、按 URL 路由、WAF 规则）从这一刻起全部失效——**这是部署 WebSocket 时最容易被忽略的影响**。

## 深化：代理配置是高频坑

- Nginx 需设置 `proxy_http_version 1.1` 与 Upgrade 头。
- `proxy_read_timeout` 要大于心跳间隔的 2 倍。
- 负载均衡按连接哈希，重连后可能落到不同后端，状态要外部化。

> [!TIP] 消息序号用于续传
> 重连后带 lastSeq，服务端补发增量消息，比全量刷新体验更好。

## 进阶：连接状态与水平扩展

长连接把「无状态服务」这个前提打破了：

<figure class="fig">
<svg viewBox="0 0 760 282" class="dg" role="img" aria-label="图 3：长连接场景下消息推送需要跨实例路由">
<text class="th" x="380" y="28" text-anchor="middle">用户连在哪台机器上，是一份必须维护的状态</text>
<rect class="b1" x="30" y="66" width="140" height="40" rx="8"/>
<text class="ts" x="100" y="86" text-anchor="middle" dominant-baseline="middle">用户 A</text>
<line class="l" x1="170" y1="86" x2="198" y2="86" marker-end="url(#arr)"/>
<rect class="b2" x="200" y="66" width="140" height="40" rx="8"/>
<text class="ts" x="270" y="86" text-anchor="middle" dominant-baseline="middle">实例 1</text>
<rect class="b1" x="30" y="128" width="140" height="40" rx="8"/>
<text class="ts" x="100" y="148" text-anchor="middle" dominant-baseline="middle">用户 B</text>
<line class="l" x1="170" y1="148" x2="198" y2="148" marker-end="url(#arr)"/>
<rect class="b3" x="200" y="128" width="140" height="40" rx="8"/>
<text class="ts" x="270" y="148" text-anchor="middle" dominant-baseline="middle">实例 2</text>
<text class="ta" x="470" y="100" text-anchor="middle">A 要给 B 发消息</text>
<text class="ts" x="470" y="124" text-anchor="middle">实例 1 手里没有 B 的连接</text>
<line class="la" x1="340" y1="100" x2="420" y2="150" marker-end="url(#arr-a)"/>
<rect class="b5" x="430" y="156" width="290" height="40" rx="8"/>
<text class="ts" x="575" y="176" text-anchor="middle" dominant-baseline="middle">要靠消息总线转给实例 2</text>
<text class="ta" x="380" y="226" text-anchor="middle">于是多出两样东西：连接注册表，和实例之间的消息通道</text>
<rect class="bg" x="40" y="240" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="257" text-anchor="middle" dominant-baseline="middle">这两样都要和连接的建立与断开保持同步，而断开常常是静默的</text>
</svg>
<figcaption>图 3：无状态服务可以随便扩容，有连接状态的服务不行</figcaption>
</figure>

**最后那句「断开常常是静默的」是最大的麻烦。** 客户端网络切换、手机息屏、中间 NAT 回收映射，这些都不会产生 FIN——服务端以为连接还在，注册表里还写着「用户 B 在实例 2」，而实际上消息发出去石沉大海。

所以这类系统必须有三样东西：

```text
心跳       双向，通常 30 秒一次，连续两三次没响应就判定断开
注册表 TTL 注册信息自带过期时间，实例挂了也能自动清理
幂等与补偿 消息推送失败要能重试，或者落库等客户端重连后拉取
```

**第三行往往被低估。** 推送失败不可能完全避免（客户端刚好在断开的瞬间），所以「推送」不能是唯一的送达手段，必须配一个「重连后拉取未读」的兜底。**只有推送没有拉取的系统，一定会丢消息。**

容量上也要重新算账：

```text
10 万长连接，每条连接的内核缓冲加应用对象约 20 KB
→ 2 GB 内存，还没算业务数据
再加上每条连接的心跳：10 万 × 2 次/分钟 = 3333 QPS 的纯开销
```

**这就是长连接服务的基础成本**——还一条消息都没发呢。所以单实例的连接数上限通常是内存决定的，而不是 CPU。

## 常见坑

1. 反向代理不支持 Upgrade
2. 读超时短于心跳间隔
3. 客户端帧不掩码
4. 消息没有序号导致重连丢数据
5. 把 WebSocket 当普通 HTTP 请求重试

## 自测题

> [!QUESTION] WebSocket 如何建立连接？
> 通过 HTTP Upgrade 请求，服务端返回 101 Switching Protocols 后切换到 WebSocket 帧协议。

> [!QUESTION] 客户端与服务端帧的掩码规则是什么？
> 客户端发送的帧必须掩码，服务端发送的帧不能掩码。

> [!QUESTION] 反向代理需要哪些配置？
> 支持 Upgrade、使用 HTTP/1.1，并设置大于心跳间隔的读超时。

> [!QUESTION] 为什么长连接消息要有序号？
> 重连后可根据 lastSeq 补发增量，避免丢失消息或全量刷新。
