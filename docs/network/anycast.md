---
level: 深入
tags: [Anycast, CDN, BGP, DNS 调度, 就近接入]
summary: Anycast 与 CDN：同一个 IP 在多个位置宣告，BGP 如何把用户带到最近节点，以及故障切换的真实过程。
---

# Anycast、CDN 与 DNS 调度

> [!ABSTRACT] 一句话版本
> - Anycast 是「同一 IP 前缀在多个位置同时宣告」，网络层自动选择近的路径。
> - DNS 调度在应用层按地域/延迟返回不同 IP；Anycast 在网络层完成就近接入。
> - Anycast 的故障切换依赖 BGP 撤销宣告，通常比 DNS TTL 更快。

## 一、Anycast 原理

多个数据中心宣告相同前缀（例如 `198.51.100.0/24`），互联网路由按最短 AS Path 选择最近节点。

典型用途：DNS 根服务器、CDN 边缘、公共 DNS。

<figure class="fig">
<svg viewBox="0 0 760 230" class="dg" role="img" aria-label="图 1：多个节点宣告同一前缀，用户按 BGP 最短路径到达最近节点">
<text class="th" x="380" y="34" text-anchor="middle">同一个前缀，多地同时宣告</text>
<rect class="b1" x="40" y="86" width="160" height="34" rx="8"/>
<text class="ts" x="120" y="103" text-anchor="middle" dominant-baseline="middle">亚洲用户</text>
<rect class="b1" x="40" y="142" width="160" height="34" rx="8"/>
<text class="ts" x="120" y="159" text-anchor="middle" dominant-baseline="middle">欧洲用户</text>
<line class="la" x1="200" y1="103" x2="290" y2="107" marker-end="url(#arr-a)"/>
<line class="la" x1="200" y1="159" x2="290" y2="149" marker-end="url(#arr-a)"/>
<rect class="bg" x="280" y="56" width="200" height="120" rx="10"/>
<text class="th" x="380" y="76" text-anchor="middle">198.51.100.0/24</text>
<rect class="b2" x="296" y="90" width="168" height="34" rx="7"/>
<text class="ts" x="380" y="107" text-anchor="middle" dominant-baseline="middle">东京节点宣告</text>
<rect class="b2" x="296" y="132" width="168" height="34" rx="7"/>
<text class="ts" x="380" y="149" text-anchor="middle" dominant-baseline="middle">法兰克福宣告</text>
<text class="ts" x="500" y="107" dominant-baseline="middle">BGP 选最短 AS Path</text>
<text class="ts" x="500" y="149" dominant-baseline="middle">各自命中最近的节点</text>
<rect class="bg" x="40" y="190" width="680" height="32" rx="9"/>
<text class="ts" x="380" y="206" text-anchor="middle" dominant-baseline="middle">同一个 IP，不同用户到达不同机房——靠路由而不是 DNS</text>
</svg>
<figcaption>图 1：调度发生在路由层，客户端完全无感</figcaption>
</figure>

和 DNS 调度最大的区别是**调度发生在路由层**：客户端拿到的始终是同一个 IP，到底落到哪个机房由 BGP 决定，客户端完全无感，也绕不开。这带来两个特性——**生效快**（路由收敛是秒级，不受 DNS 缓存影响）、**抗 DDoS**（攻击流量被天然分散到各节点）。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 2：DNS 调度与 Anycast 在 CDN 中分工协作">
<text class="ts" x="380" y="24" text-anchor="middle">就近不是魔法，是路由与调度的结果</text>
<rect class="b1" x="25" y="66" width="130" height="44" rx="9"/>
<rect class="b2" x="180" y="66" width="130" height="44" rx="9"/>
<rect class="b3" x="335" y="66" width="130" height="44" rx="9"/>
<rect class="b5" x="490" y="66" width="120" height="44" rx="9"/>
<rect class="b1" x="635" y="66" width="100" height="44" rx="9"/>
<line class="l" x1="155" y1="88" x2="180" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="310" y1="88" x2="335" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="465" y1="88" x2="490" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="610" y1="88" x2="635" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="90" y="79" text-anchor="middle" dominant-baseline="middle">用户</text>
<text class="ts" x="90" y="98" text-anchor="middle" dominant-baseline="middle">解析/发包</text>
<text class="ts" x="245" y="79" text-anchor="middle" dominant-baseline="middle">DNS 调度</text>
<text class="ts" x="245" y="98" text-anchor="middle" dominant-baseline="middle">粗粒度地域</text>
<text class="ts" x="400" y="79" text-anchor="middle" dominant-baseline="middle">Anycast IP</text>
<text class="ts" x="400" y="98" text-anchor="middle" dominant-baseline="middle">多节点宣告</text>
<text class="ts" x="550" y="79" text-anchor="middle" dominant-baseline="middle">BGP</text>
<text class="ts" x="550" y="98" text-anchor="middle" dominant-baseline="middle">选近路径</text>
<text class="ts" x="685" y="79" text-anchor="middle" dominant-baseline="middle">边缘节点</text>
<text class="ts" x="685" y="98" text-anchor="middle" dominant-baseline="middle">缓存内容</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">Anycast 切换快 · DNS 保持强 · 长连接需谨慎</text>
</svg>
<figcaption>图 2：DNS 调度与 Anycast 在 CDN 中分工协作</figcaption>
</figure>

## 二、与 DNS 调度比较

| 维度 | Anycast | DNS 调度 |
| --- | --- | --- |
| 决策层 | 网络层 | 应用层 |
| 粒度 | IP 前缀 | 域名解析结果 |
| 故障切换 | BGP 撤销，秒级 | 受 TTL 限制 |
| 会话保持 | 弱（路由变化会换节点） | 强（可固定解析结果） |

> [!NOTE] TCP 长连接要小心
> Anycast 路由变化时，同一 TCP 连接可能被送到另一个节点而中断。DNS/QUIC 短会话更合适。

## 三、部署要点

- 每个节点都要有健康检查和自动撤销宣告的能力；
- 前缀粒度影响调度精度与路由表规模；
- 状态服务要避免跨节点共享会话，或改用连接 ID 路由。

## 四、CDN 的组合拳

实际 CDN 常组合使用：DNS 做粗粒度调度 → Anycast 做就近接入 → 应用层再做缓存命中与负载决策。

单一机制都无法兼顾精度、速度与可用性。

## 例子：观察 Anycast 路径

同一个 IP 在全球多地宣告，不同位置访问会落到不同节点：

```bash
# 从本地看走到哪
mtr -r -c 10 1.1.1.1 | tail -3

# 很多 Anycast 服务提供自报位置的接口
curl -s https://1.1.1.1/cdn-cgi/trace | grep -E 'colo|loc'
# colo=HKG      ← 落在香港节点
```

**换一个地方测，结果完全不同：**

```bash
# 借助公共探测点，从不同地区看同一个 IP
dig @1.1.1.1 +short id.server ch txt      # 有些服务直接返回节点标识
```

Anycast 的关键性质是**它不保证任何东西**：

| 性质 | 实际情况 |
| --- | --- |
| 会落到地理最近的节点吗 | **不一定**，落到 BGP 路径最短的，而 BGP 不懂地理 |
| 同一客户端总落同一节点吗 | **不一定**，路由一变就换 |
| 一条 TCP 连接中途会换节点吗 | **可能会**，如果路由在连接期间变了 |

**第三行是 Anycast 最大的限制。** 路由切换时，正在进行的 TCP 连接会突然被发到另一个节点，而那个节点上没有这条连接的状态——直接 RST。

所以 Anycast 的典型用法是有条件的：

```text
很适合：DNS（UDP、单次请求、无状态）
适合：  HTTP 短连接、CDN 边缘（连接断了重连代价小）
不适合：长连接、有状态会话、大文件下载
```

**要用在 TCP 上，通常配一个「落地后切换到单播 IP」的设计**：Anycast 只负责把用户引导到最近的入口，真正的长连接建在那个入口的单播地址上。这样路由抖动最多影响新连接的引导，不会打断已有连接。

## 深化：Anycast 不是负载均衡

- BGP 按路径选节点，不考虑节点当前负载。
- 节点过载时需要主动撤销宣告或降低优先级。
- 监控要按节点看，聚合指标会掩盖单点异常。

> [!TIP] 健康检查是前提
> 节点不健康却仍宣告前缀，会把用户引向故障点。

## 进阶：BGP 撤销与收敛时间

Anycast 的故障转移靠撤销 BGP 宣告，而这个过程有个不短的窗口：

<figure class="fig">
<svg viewBox="0 0 760 272" class="dg" role="img" aria-label="图 3：Anycast 节点故障后流量切走所经历的各段时间">
<text class="th" x="380" y="28" text-anchor="middle">节点挂了，流量多久才不再发过来</text>
<text class="ts" x="24" y="76" dominant-baseline="middle">① 健康检查发现</text>
<rect class="b1" x="200" y="62" width="60" height="26" rx="5"/>
<text class="ts" x="272" y="76" dominant-baseline="middle">几秒，本地检查可以很快</text>
<text class="ts" x="24" y="112" dominant-baseline="middle">② 撤销 BGP 宣告</text>
<rect class="b2" x="200" y="98" width="25" height="26" rx="5"/>
<text class="ts" x="237" y="112" dominant-baseline="middle">立即</text>
<text class="ts" x="24" y="148" dominant-baseline="middle">③ 撤销传遍上游</text>
<rect class="b4" x="200" y="134" width="420" height="26" rx="5"/>
<text class="ts" x="632" y="148" dominant-baseline="middle">几十秒到几分钟</text>
<text class="ts" x="24" y="184" dominant-baseline="middle">④ 这期间的流量</text>
<rect class="b4" x="200" y="170" width="420" height="26" rx="5"/>
<text class="ts" x="632" y="184" dominant-baseline="middle">全部进黑洞</text>
<text class="ta" x="380" y="220" text-anchor="middle">第三段不受你控制，取决于上游各级路由器的通告节奏</text>
<rect class="bg" x="40" y="234" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="251" text-anchor="middle" dominant-baseline="middle">所以要做的不是「加快撤销」，是「让节点不要整个挂掉」</text>
</svg>
<figcaption>图 3：撤销很快，传播很慢——而黑洞发生在传播这段</figcaption>
</figure>

**「让节点不要整个挂掉」具体怎么做？** 三条，都是在避免触发撤销：

```text
一、节点内部多实例冗余
    一台服务器挂了，节点仍然健康，不撤销宣告
二、优雅降级而不是下线
    后端挂了就返回缓存内容或静态页，也比撤销宣告好
三、计划内维护提前撤销
    先撤销，等几分钟流量自然走空，再动手维护
```

**第三条是运维上最有价值的一条**：计划内的操作完全可以避开那个黑洞窗口，而很多团队直接「停服务再说」，白白制造了几分钟的不可用。

反过来，**也有需要快速撤销的场景**——节点被 DDoS 打瘫时，撤销宣告能把流量引到其他节点，相当于一个自动的流量调度。这时候那几分钟的传播时间反而显得太慢了。

**这两个需求是矛盾的，所以现实中的做法是分层：**

```text
Anycast 层   只做粗粒度的区域引导，变化很少
DNS 层       做中等粒度的调度，分钟级可调
应用层       做细粒度的故障转移，秒级甚至更快
```

每一层的调整频率和它的收敛速度匹配——**这和前面「DNS 不适合做秒级故障转移」是同一条原则：不要让一个慢机制去承担快需求。**

## 常见坑

1. 把 Anycast 用于有状态长连接
2. 节点故障却继续宣告前缀
3. 以为 Anycast 会按负载分配
4. DNS TTL 与 Anycast 混用却不理解各自职责
5. 前缀宣告粒度太粗导致调度不准

## 自测题

> [!QUESTION] Anycast 的原理是什么？
> 同一 IP 前缀在多个位置宣告，互联网路由自然选择路径最近或代价最低的节点。

> [!QUESTION] Anycast 与 DNS 调度的区别是什么？
> Anycast 在网络层就近接入、切换快；DNS 调度在应用层返回不同 IP、会话保持更强但受 TTL 限制。

> [!QUESTION] 为什么 Anycast 对 TCP 长连接不友好？
> 路由变化可能让同一连接的包被送到不同节点，导致连接中断。

> [!QUESTION] CDN 为什么组合使用多种调度？
> DNS 做粗粒度地域调度，Anycast 做就近接入，应用层再按缓存和负载决策，兼顾精度与可用性。
