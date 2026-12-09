---
level: 进阶
tags: [网络指标, 延迟, 吞吐, 丢包, 抖动]
summary: 网络性能指标：带宽、吞吐、延迟、抖动、丢包与可用性，以及如何用 iperf3、ping 与应用指标交叉验证。
---

# 网络性能指标与测量

> [!ABSTRACT] 一句话版本
> - 带宽是链路能力，吞吐是实际达成的速率；两者常被混为一谈。
> - 延迟看分布而非平均值；抖动对实时业务的影响常大于平均延迟。
> - 丢包、重传与错误率要分层看：链路层、IP 层、TCP 层与应用层。

## 一、六个核心指标

| 指标 | 含义 | 常见误区 |
| --- | --- | --- |
| 带宽 | 链路最大速率 | 当成实际吞吐 |
| 吞吐 | 单位时间成功传输量 | 只看瞬时值 |
| 延迟 | 单包或请求耗时 | 只看平均 |
| 抖动 | 延迟变化 | 忽略实时业务影响 |
| 丢包率 | 丢失包比例 | 不看丢在哪个环节 |
| 可用性 | 服务可达比例 | 不等于体验好 |

<figure class="fig">
<svg viewBox="0 0 760 230" class="dg" role="img" aria-label="图 2：延迟由传播、序列化、排队与处理四部分组成，只有排队随负载剧烈变化">
<text class="th" x="380" y="34" text-anchor="middle">一次请求的延迟由四部分组成</text>
<rect class="b1" x="40" y="60" width="160" height="46" rx="9"/>
<text class="tb" x="120" y="76" text-anchor="middle" dominant-baseline="middle">传播延迟</text>
<text class="ts" x="120" y="96" text-anchor="middle" dominant-baseline="middle">距离/光速，改不了</text>
<rect class="b2" x="215" y="60" width="160" height="46" rx="9"/>
<text class="tb" x="295" y="76" text-anchor="middle" dominant-baseline="middle">序列化延迟</text>
<text class="ts" x="295" y="96" text-anchor="middle" dominant-baseline="middle">包大小/带宽</text>
<rect class="b4" x="390" y="60" width="160" height="46" rx="9"/>
<text class="tb" x="470" y="76" text-anchor="middle" dominant-baseline="middle">排队延迟</text>
<text class="ts" x="470" y="96" text-anchor="middle" dominant-baseline="middle">拥塞时暴涨</text>
<rect class="b5" x="565" y="60" width="155" height="46" rx="9"/>
<text class="tb" x="642" y="76" text-anchor="middle" dominant-baseline="middle">处理延迟</text>
<text class="ts" x="642" y="96" text-anchor="middle" dominant-baseline="middle">设备/应用</text>
<text class="ta" x="380" y="134" text-anchor="middle">只有排队延迟会随负载剧烈变化——p99 高通常就是它</text>
<rect class="bg" x="40" y="152" width="680" height="56" rx="9"/>
<text class="ts" x="380" y="172" text-anchor="middle" dominant-baseline="middle">平均延迟看不出排队：少数请求排了很久，会被大量快请求稀释</text>
<text class="ts" x="380" y="194" text-anchor="middle" dominant-baseline="middle">所以要看 p99/p999，并和基线 RTT 对比</text>
</svg>
<figcaption>图 2：四项里只有一项会随负载变化，排障时先盯它</figcaption>
</figure>

把延迟拆成四部分，排障时就知道该动哪里：传播延迟由物理距离决定，**改不了**，只能换机房或上 CDN；序列化延迟由包大小和带宽决定，调帧大小有用；处理延迟是设备和应用自己的事；**只有排队延迟会随负载剧烈变化**，所以 p99 突然变差时，先怀疑它。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：指标分层采集，用户体感是最终检验">
<text class="ts" x="380" y="24" text-anchor="middle">网络慢要拆成可测的量</text>
<rect class="b1" x="25" y="66" width="125" height="44" rx="9"/>
<rect class="b2" x="175" y="66" width="125" height="44" rx="9"/>
<rect class="b3" x="325" y="66" width="125" height="44" rx="9"/>
<rect class="b5" x="475" y="66" width="125" height="44" rx="9"/>
<rect class="b1" x="625" y="66" width="110" height="44" rx="9"/>
<line class="l" x1="150" y1="88" x2="175" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="300" y1="88" x2="325" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="450" y1="88" x2="475" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="600" y1="88" x2="625" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="87" y="79" text-anchor="middle" dominant-baseline="middle">链路层</text>
<text class="ts" x="87" y="98" text-anchor="middle" dominant-baseline="middle">错误/丢包</text>
<text class="ts" x="237" y="79" text-anchor="middle" dominant-baseline="middle">IP 层</text>
<text class="ts" x="237" y="98" text-anchor="middle" dominant-baseline="middle">TTL/分片</text>
<text class="ts" x="387" y="79" text-anchor="middle" dominant-baseline="middle">TCP 层</text>
<text class="ts" x="387" y="98" text-anchor="middle" dominant-baseline="middle">重传/窗口</text>
<text class="ts" x="537" y="79" text-anchor="middle" dominant-baseline="middle">应用层</text>
<text class="ts" x="537" y="98" text-anchor="middle" dominant-baseline="middle">TTFB/P99</text>
<text class="ts" x="680" y="79" text-anchor="middle" dominant-baseline="middle">用户体验</text>
<text class="ts" x="680" y="98" text-anchor="middle" dominant-baseline="middle">可用性</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">带宽≠吞吐 · 延迟看 P99 · 丢包分层看</text>
</svg>
<figcaption>图 1：指标分层采集，用户体感是最终检验</figcaption>
</figure>

## 二、测量工具

```bash
iperf3 -s                      # 服务端
iperf3 -c host -t 10 -P 4      # 4 条并发流
ping -c 100 host               # 延迟与丢包
curl -w "%{time_connect} %{time_total}\n" https://host
```

iperf3 测的是 TCP/UDP 承载能力；curl 的时间分解更贴近用户体验。

## 三、应用层指标

- 首字节时间（TTFB）；
- 请求完成时间的 P50/P95/P99；
- 错误率与重试率；
- 连接建立失败率。

> [!TIP] 网络指标要与应用指标对齐
> 网络 P99 正常但业务 P99 高，说明瓶颈在应用或下游。

## 四、测量误差

测量工具本身会占 CPU；跨公网测量受路径与拥塞影响；短时突发无法用平均值描述。

每次测量记录时间、并发数、包大小与路径，结果才可比较。

## 例子：一次综合测量

```bash
# 1. 路径吞吐
iperf3 -c 10.0.0.5 -t 10 -P 4

# 2. 延迟分布（看 min/avg/max/mdev）
ping -c 100 10.0.0.5

# 3. 应用耗时分解
curl -w 'dns=%{time_namelookup} connect=%{time_connect} ttfb=%{time_starttransfer} total=%{time_total}\n' \
     -o /dev/null -s https://example.com
```

## 深化：不要只信一个工具

- ping 的 ICMP 可能被限速；iperf3 测的是路径上限；curl 才接近真实请求。
- 多工具结果不一致时，先确认测试路径和时间点是否一致。
- 生产指标与压测指标要分开，压测环境通常过于理想。

> [!TIP] 平均值会骗人
> 把 P99 和最大值一起看，才能发现偶发长尾。

## 进阶：主动测量与被动观测

iperf3/ping 是主动测量，会往网络注入流量；被动观测（抓包、连接跟踪、应用日志）不打扰系统但覆盖面有限。

成熟方案是两者结合：

- 被动指标发现异常；
- 主动测量复现和定位；
- 合成监控（synthetic monitoring）从用户视角定期探测关键链路。

## 常见坑

1. 把带宽当吞吐
2. 只看平均延迟
3. 忽略抖动对实时业务影响
4. 公网测量不做多次取分布
5. 网络指标正常就断言应用没问题

## 自测题

> [!QUESTION] 带宽与吞吐的区别是什么？
> 带宽是链路理论能力，吞吐是实际成功传输速率；后者受协议、拥塞与应用影响。

> [!QUESTION] 为什么延迟要看 P99？
> 平均值会被大量快速请求稀释，尾部延迟才决定超时率与用户体验。

> [!QUESTION] iperf3 与 curl 测量的差异是什么？
> iperf3 测路径承载上限，curl 的 time_connect/time_total 更接近真实业务请求体验。

> [!QUESTION] 为什么指标要分层采集？
> 只有分层才能定位丢包、重传或应用处理各自的问题，避免把锅甩给网络。
