---
level: 深入
tags: [BGP, AS, 路由策略, 前缀, 对等体]
summary: BGP 与自治系统：路由如何跨运营商传播，Local Preference、MED、AS Path 与路由策略怎么影响选路。
---

# BGP 与自治系统

> [!ABSTRACT] 一句话版本
> - BGP 是自治系统之间的路由协议，交换的是「可达前缀 + 路径属性」，不只是下一跳。
> - BGP 选路是策略驱动的：Local Preference 管出口，MED 管入口，AS Path 长度只是其中一环。
> - 路由泄露与劫持往往来自错误的策略配置，而不是协议 bug。

## 一、AS 与前缀

互联网由 thousands 个自治系统（AS）组成。每个 AS 宣告自己的前缀（如 `203.0.113.0/24`），并通过 eBGP 传给邻居 AS。

BGP 路由表条目包含：NLRI（前缀）与路径属性（AS_PATH、NEXT_HOP、LOCAL_PREF、MED、Community）。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：BGP 路由从宣告到进入路由表的链路">
<text class="ts" x="380" y="24" text-anchor="middle">BGP 交换的是路径与策略</text>
<rect class="b1" x="25" y="66" width="125" height="44" rx="9"/>
<rect class="b2" x="175" y="66" width="125" height="44" rx="9"/>
<rect class="b3" x="325" y="66" width="125" height="44" rx="9"/>
<rect class="b5" x="475" y="66" width="125" height="44" rx="9"/>
<rect class="b1" x="625" y="66" width="110" height="44" rx="9"/>
<line class="l" x1="150" y1="88" x2="175" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="300" y1="88" x2="325" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="450" y1="88" x2="475" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="600" y1="88" x2="625" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="87" y="79" text-anchor="middle" dominant-baseline="middle">AS 100</text>
<text class="ts" x="87" y="98" text-anchor="middle" dominant-baseline="middle">宣告前缀</text>
<text class="ts" x="237" y="79" text-anchor="middle" dominant-baseline="middle">eBGP</text>
<text class="ts" x="237" y="98" text-anchor="middle" dominant-baseline="middle">交换路径</text>
<text class="ts" x="387" y="79" text-anchor="middle" dominant-baseline="middle">策略过滤</text>
<text class="ts" x="387" y="98" text-anchor="middle" dominant-baseline="middle">前缀/属性</text>
<text class="ts" x="537" y="79" text-anchor="middle" dominant-baseline="middle">选路</text>
<text class="ts" x="537" y="98" text-anchor="middle" dominant-baseline="middle">LocalPref/MED</text>
<text class="ts" x="680" y="79" text-anchor="middle" dominant-baseline="middle">路由表</text>
<text class="ts" x="680" y="98" text-anchor="middle" dominant-baseline="middle">安装最优</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">LocalPref 管出口 · MED 管入口 · 前缀过滤是底线</text>
</svg>
<figcaption>图 1：BGP 路由从宣告到进入路由表的链路</figcaption>
</figure>

## 二、选路顺序（简化）

1. NEXT_HOP 可达；
2. Local Preference 高者优先（AS 内）；
3. 本地起源优先；
4. AS Path 短者优先；
5. Origin 类型；
6. MED 小者优先（同一邻居 AS）；
7. eBGP 优于 iBGP；
8. IGP metric 小者优先。

> [!NOTE] 策略比算法重要
> BGP 的「最优」由运营策略定义，不是最短路径那么简单。

## 三、常见属性用途

| 属性 | 方向 | 用途 |
| --- | --- | --- |
| Local Preference | 出方向 | 选择本 AS 的出口 |
| MED | 入方向 | 影响对端进入本 AS 的路径 |
| AS Path Prepend | 出方向 | 让路径看起来更长，降低优先级 |
| Community | 双向 | 标记路由，统一应用策略 |

## 四、路由泄露与劫持

- 泄露：把从 A 学来的路由宣告给 B，导致自己成为中转；
- 劫持：宣告不属于自己的前缀，吸引流量；
- 防护：RPKI 验证前缀来源、前缀列表过滤、Max Prefix 限制。

## 例子：一条策略示例

```text
route-map SET_LOCAL_PREF permit 10
  match community 100
  set local-preference 200
!
router bgp 65001
  neighbor 203.0.113.1 route-map SET_LOCAL_PREF in
```

给带有 Community 100 的路由提高本地优先级，使其成为首选出口。

## 深化：多线接入不是双活

- 两条运营商线路若没有策略与health check，故障切换可能依赖 BGP 收敛，耗时分钟级。
- 出口流量可用 Local Preference 控制，入口流量要靠 MED/Prepend/Anycast。
- 监控邻居状态与路由数量突变，比只看接口 up/down 更有效。

> [!TIP] RPKI 逐渐普及
> 前缀来源验证能挡住大部分误宣告与劫持，部署时要确认上游支持。

## 进阶：BGP 收敛与 GR

BGP 故障收敛可能很慢，因为要撤销并重新计算大量前缀。缓解手段：

- BFD 快速检测链路故障，避免等待 BGP hold timer；
- Graceful Restart 在控制面重启时保留转发；
- Add-Path 与多路广告提升路径多样性；
- 路由反射器分层减少 iBGP 全互联规模。

设计时要权衡收敛速度与路由表规模。

## 常见坑

1. 把 BGP 当 IGP 调
2. 不过滤前缀就直接重分发
3. 忽略 NEXT_HOP 可达性
4. 用 LocalPref 去影响对端入口
5. 不设 Max Prefix 上限

## 自测题

> [!QUESTION] BGP 交换的核心信息是什么？
> 可达前缀（NLRI）与路径属性，如 AS_PATH、NEXT_HOP、LOCAL_PREF 与 MED。

> [!QUESTION] Local Preference 与 MED 分别影响什么方向？
> Local Preference 影响本 AS 选哪个出口；MED 影响对端 AS 进入本 AS 的入口。

> [!QUESTION] 为什么 BGP 选路不是最简单的最短路径？
> BGP 是策略驱动，运营目标（成本、容量、合规）优先于路径长度。

> [!QUESTION] 路由泄露与劫持怎么防护？
> 使用前缀列表过滤、Max Prefix 限制、RPKI 验证来源，并监控路由数量突变。
