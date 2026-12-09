---
level: 深入
tags: [QoS, 队列调度, PFC, ECN, 拥塞]
summary: QoS 与队列调度：分类、标记、整形与拥塞管理，理解为什么「带宽够」仍会出现关键业务卡顿。
---

# QoS 与队列调度

> [!ABSTRACT] 一句话版本
> - QoS 解决的是「谁先走、谁被丢」，不是「凭空增加带宽」。
> - 分类与标记（DSCP/802.1p）决定报文进入哪个队列；调度器决定出队顺序。
> - 拥塞管理要在延迟与吞吐之间取舍，过度排队就是 bufferbloat。

## 一、四个环节

1. **分类**：按五元组、端口或应用识别流量；
2. **标记**：写 DSCP（IP 头）或 802.1p（VLAN 标签）；
3. **整形/监管**：限制速率（shaping 排队，policing 直接丢）；
4. **拥塞管理**：队列调度与主动丢弃。

<figure class="fig">
<svg viewBox="0 0 760 230" class="dg" role="img" aria-label="图 2：整形把超额流量排队，监管把超额流量直接丢弃">
<text class="th" x="380" y="34" text-anchor="middle">整形 vs 监管：一个排队，一个直接丢</text>
<rect class="bg" x="40" y="56" width="330" height="110" rx="10"/>
<text class="th" x="205" y="76" text-anchor="middle">Shaping 整形</text>
<rect class="b2" x="60" y="90" width="290" height="30" rx="7"/>
<text class="ts" x="205" y="105" text-anchor="middle" dominant-baseline="middle">超出的包进队列等</text>
<rect class="b2" x="60" y="128" width="290" height="30" rx="7"/>
<text class="ts" x="205" y="143" text-anchor="middle" dominant-baseline="middle">延迟上升，不丢包</text>
<rect class="bg" x="390" y="56" width="330" height="110" rx="10"/>
<text class="th" x="555" y="76" text-anchor="middle">Policing 监管</text>
<rect class="b4" x="410" y="90" width="290" height="30" rx="7"/>
<text class="ts" x="555" y="105" text-anchor="middle" dominant-baseline="middle">超出的包直接丢</text>
<rect class="b4" x="410" y="128" width="290" height="30" rx="7"/>
<text class="ts" x="555" y="143" text-anchor="middle" dominant-baseline="middle">延迟不变，丢包率升</text>
<rect class="bg" x="40" y="178" width="680" height="46" rx="9"/>
<text class="ts" x="380" y="196" text-anchor="middle" dominant-baseline="middle">对 TCP：整形让它自然降速，监管会触发重传甚至超时</text>
<text class="ts" x="380" y="216" text-anchor="middle" dominant-baseline="middle">入向只能监管（包已经到了），出向两者都可以</text>
</svg>
<figcaption>图 2：选哪个，取决于你愿意付延迟还是付丢包</figcaption>
</figure>

第 3 步里这两个最容易混：**整形**把超额的包排进队列慢慢发，代价是延迟上升；**监管**直接把超额的包丢掉，延迟不变但丢包率升。

对 TCP 来说差别很大——整形让发送方因为 RTT 变长而自然降速，比较温和；监管制造的丢包会触发重传甚至超时重置窗口，吞吐波动更剧烈。另外**入方向只能监管**（包已经到了，排队也没用），出方向两者都可以。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：QoS 从分类到出队的完整链路">
<text class="ts" x="380" y="24" text-anchor="middle">QoS 是资源分配策略</text>
<rect class="b1" x="25" y="66" width="125" height="44" rx="9"/>
<rect class="b2" x="175" y="66" width="125" height="44" rx="9"/>
<rect class="b3" x="325" y="66" width="125" height="44" rx="9"/>
<rect class="b5" x="475" y="66" width="125" height="44" rx="9"/>
<rect class="b1" x="625" y="66" width="110" height="44" rx="9"/>
<line class="l" x1="150" y1="88" x2="175" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="300" y1="88" x2="325" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="450" y1="88" x2="475" y2="88" marker-end="url(#arr)"/>
<line class="l" x1="600" y1="88" x2="625" y2="88" marker-end="url(#arr)"/>
<text class="ts" x="87" y="79" text-anchor="middle" dominant-baseline="middle">流量分类</text>
<text class="ts" x="87" y="98" text-anchor="middle" dominant-baseline="middle">五元组/端口</text>
<text class="ts" x="237" y="79" text-anchor="middle" dominant-baseline="middle">标记 DSCP</text>
<text class="ts" x="237" y="98" text-anchor="middle" dominant-baseline="middle">写入头字段</text>
<text class="ts" x="387" y="79" text-anchor="middle" dominant-baseline="middle">队列调度</text>
<text class="ts" x="387" y="98" text-anchor="middle" dominant-baseline="middle">PQ/WFQ</text>
<text class="ts" x="537" y="79" text-anchor="middle" dominant-baseline="middle">拥塞管理</text>
<text class="ts" x="537" y="98" text-anchor="middle" dominant-baseline="middle">WRED/ECN</text>
<text class="ts" x="680" y="79" text-anchor="middle" dominant-baseline="middle">出接口</text>
<text class="ts" x="680" y="98" text-anchor="middle" dominant-baseline="middle">按策略发送</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">标记可被重写 · 调度会饿死低优先级 · ECN 控制队列</text>
</svg>
<figcaption>图 1：QoS 从分类到出队的完整链路</figcaption>
</figure>

## 二、调度算法

| 算法 | 特点 |
| --- | --- |
| FIFO | 简单，无区分 |
| PQ | 高优先级绝对优先，可能饿死低优先级 |
| WFQ | 按权重公平分配 |
| WRED | 按队列长度概率丢弃，防全局同步 |

数据中心常用 ECN + PFC 实现近乎无损网络。

## 三、DSCP 的信任边界

如果直接信任客户端标记的 DSCP，用户就能给自己打高优先级。通常在接入边界重写标记。

> [!CAUTION] QoS 不跨运营商生效
> 公网上的 DSCP 常被重置或忽略，端到端 QoS 只能在自己可控域内保证。

## 四、适用场景

- 语音/视频：低延迟队列 + 严格优先级；
- 数据库/RDMA：PFC + ECN，避免丢包；
- 批量任务：低权重，允许被限速；
- 默认流量：保证基本公平。

## 例子：查看队列

```bash
tc -s qdisc show dev eth0
# 看 backlog、dropped、overlimits

cat /proc/net/psched
```

队列持续有 backlog 且 dropped 增长，说明整形与拥塞策略需要调整。

## 深化：QoS 不是安全机制

- QoS 能限制某类流量的体验，但不能阻止未授权访问。
- 过度复杂策略会带来运维成本，先从少数关键业务开始。
- 监控每队列深度与丢弃数，而不是只看接口总带宽。

> [!TIP] PFC 有风险
> PFC 可能引发死锁与拥塞扩散，必须配合 ECN 和监控。

## 进阶：ECN 与 PFC 的配合

ECN 在 IP 头标记「经历拥塞」而不丢包，TCP 接收方通过 ACK 回传，发送方降速。

PFC 在二层按优先级暂停流量，实现无损，但：

- 暂停可能向上游传播，造成拥塞树；
- 某些场景会形成死锁（PFC deadlock）；
- 需要 ECN 提前降速，减少 PFC 触发频率。

RDMA/RoCE 网络必须同时设计两者。

## 常见坑

1. 信任用户自定义 DSCP
2. 把所有流量放严格优先级队列
3. 认为公网会尊重 QoS 标记
4. 忽略队列饥饿
5. PFC 不配 ECN

## 自测题

> [!QUESTION] QoS 解决什么问题？
> 在有限带宽下决定不同流量的优先级、带宽份额与丢弃策略；它不增加物理带宽。

> [!QUESTION] 分类、标记、整形与监管的区别是什么？
> 分类识别流量，标记写入 DSCP/802.1p，整形通过排队平滑速率，监管直接丢弃超额流量。

> [!QUESTION] 为什么接入边界要重写 DSCP？
> 防止用户自行标记高优先级， QoS 策略应由网络管理员控制。

> [!QUESTION] 为什么 QoS 在公网端到端不可靠？
> 运营商常重置或忽略 DSCP；QoS 通常只在自己可控的网络域内生效。
