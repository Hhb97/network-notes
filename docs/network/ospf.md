---
level: 深入
tags: [OSPF, IGP, 链路状态, 区域, LSA]
summary: OSPF 的链路状态思想：邻居建立、LSA 泛洪、SPF 计算与区域划分，理解为什么Area 0 是骨干。
---

# OSPF 与链路状态路由

> [!ABSTRACT] 一句话版本
> - OSPF 让每台路由器掌握整个区域的链路状态，再本地运行 SPF 算出最短路径。
> - 邻居建立要经历 Down → Init → 2-Way → ExStart → Exchange → Loading → Full。
> - 区域划分减少 LSA 泛洪与路由表规模；所有非骨干区域必须连接 Area 0。

## 一、链路状态 vs 距离矢量

距离矢量（RIP）只知道「到某网络距离多少、下一跳是谁」；链路状态（OSPF）知道「区域内每条链路的状态」，自己算路径。

优势：收敛快、无环路（在区域内）；代价：协议复杂、资源消耗更大。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：OSPF 从邻居建立到 SPF 计算的流程">
<text class="ts" x="380" y="24" text-anchor="middle">每台路由器都有一张区域地图</text>
<rect class="b1" x="25" y="66" width="125" height="44" rx="9"/>
<rect class="b2" x="175" y="66" width="125" height="44" rx="9"/>
<rect class="b3" x="325" y="66" width="125" height="44" rx="9"/>
<rect class="b5" x="475" y="66" width="125" height="44" rx="9"/>
<rect class="b1" x="625" y="66" width="110" height="44" rx="9"/>
<line class="l" x1="150" y1="88" x2="175" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="300" y1="88" x2="325" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="450" y1="88" x2="475" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="600" y1="88" x2="625" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="87" y="79" text-anchor="middle" dominant-baseline="middle">Hello</text>
<text class="ts" x="87" y="98" text-anchor="middle" dominant-baseline="middle">发现邻居</text>
<text class="ts" x="237" y="79" text-anchor="middle" dominant-baseline="middle">DBD</text>
<text class="ts" x="237" y="98" text-anchor="middle" dominant-baseline="middle">数据库摘要</text>
<text class="ts" x="387" y="79" text-anchor="middle" dominant-baseline="middle">LSA 泛洪</text>
<text class="ts" x="387" y="98" text-anchor="middle" dominant-baseline="middle">同步链路状态</text>
<text class="ts" x="537" y="79" text-anchor="middle" dominant-baseline="middle">SPF</text>
<text class="ts" x="537" y="98" text-anchor="middle" dominant-baseline="middle">计算最短路</text>
<text class="ts" x="680" y="79" text-anchor="middle" dominant-baseline="middle">路由表</text>
<text class="ts" x="680" y="98" text-anchor="middle" dominant-baseline="middle">安装条目</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">Area 0 是骨干 · MTU 一致 · LSA 决定规模</text>
</svg>
<figcaption>图 1：OSPF 从邻居建立到 SPF 计算的流程</figcaption>
</figure>

## 二、邻居建立

Hello 包发现邻居 → 协商参数（Area ID、Hello/Dead 时间、认证）→ 选举 DR/BDR → 数据库同步 → Full。

> [!CAUTION] MTU 不一致会卡在 ExStart
> DBD 报文交换时 MTU 不匹配会导致邻居无法进入 Full。

## 三、LSA 与区域

| LSA 类型 | 产生者 | 作用 |
| --- | --- | --- |
| Type 1 | 每台路由器 | 区域内链路状态 |
| Type 2 | DR | 广播网络 |
| Type 3 | ABR | 区域间路由 |
| Type 5 | ASBR | 外部路由 |

ABR 连接多个区域，负责在区域间汇总与传递信息。

## 四、Cost 与等价路由

OSPF cost 默认基于接口带宽（参考带宽 / 实际带宽），可手工设置。多条相同 cost 的路径可做 ECMP。

设计时要避免把 slow link 设为低 cost 导致流量绕行。

## 例子：查看邻居与路由

```bash
# Cisco 风格
show ip ospf neighbor
show ip route ospf

# FRR / Linux
vtysh -c 'show ip ospf neighbor'
vtysh -c 'show ip route ospf'
```

邻居状态长期不是 Full 时，先查 Hello 参数、MTU、区域号与认证。

## 深化：区域设计很重要

- 单区域简单，但路由器多时 LSA 泛洪开销大。
- 多区域要避免区域间路径绕行骨干；虚链路是补救不是常规设计。
- Stub/Totally Stubby 区域能显著减少 LSA 数量。

> [!TIP] 收敛时间可测
> 用 `show ip ospf neighbor` 与链路 down/up 事件测实际收敛，不要只看理论值。

## 进阶：LSA 数量与网络稳定性

频繁 flap 的接口会产生大量 LSA，导致整个区域 SPF 重算，CPU 升高。

缓解手段：

- 接口 flap damping；
- 合理划分区域，限制 LSA 泛洪范围；
- 使用 Stub 区域减少外部 LSA；
- 监控 LSA 数量与 SPF 次数，而不是只看邻居状态。

## 常见坑

1. 非骨干区域不连 Area 0
2. 邻居 MTU 不一致却期待 Full
3. 把所有接口 cost 设成相同
4. 不设认证
5. 区域划分过碎导致 ABR 压力过大

## 自测题

> [!QUESTION] OSPF 与距离矢量协议的核心区别是什么？
> OSPF 让每台路由器掌握完整链路状态并本地运行 SPF；距离矢量只知道距离与下一跳。

> [!QUESTION] 邻居卡在 ExStart 常见原因是什么？
> 接口 MTU 不一致导致 DBD 交换失败。

> [!QUESTION] Area 0 的作用是什么？
> 作为骨干区域，负责在多个非骨干区域之间传递路由。

> [!QUESTION] OSPF cost 如何决定？
> 默认由参考带宽除以接口带宽得出，也可手工设置；相同 cost 的路径可形成 ECMP。
